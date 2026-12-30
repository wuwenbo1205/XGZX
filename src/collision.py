"""Bake a compact ground navigation surface from the meshes generated in this project.

The array runs from west to east, starting at its southernmost row. Each byte
encodes an absolute walking height in 4 cm units, except 255 (no passage).
The collision envelope already includes 26 cm of horizontal clearance.
"""
from math import ceil, floor, sqrt
from pathlib import Path
from time import perf_counter
import bpy
import numpy as np


META = dict(x=-220, y=-445, step=.2, w=2801, h=3551)
ORIGIN = np.array([META['x'], META['y']])
STEP = META['step']
RADIUS = .26 / STEP
HEIGHT = .04
SHAPE = META['h'], META['w']


def _hull(points):
    """Convex projected silhouette of one solid, e.g. a pillar, not a whole building."""
    def chain(seq):
        out = []
        for x, y in seq:
            while len(out) >= 2:
                a,b = out[-2]
                c,d = out[-1]
                if (c-a)*(y-b) > (d-b)*(x-a):
                    break
                out.pop()
            out.append((x,y))
        return out[:-1]
    pts = sorted(set(map(tuple, points)))
    if len(pts) < 3:
        return pts
    return chain(pts) + chain(reversed(pts))


def _rows(a, poly, value, margin=0):
    """Even-odd scan conversion. Nonconvex yards and the site edge keep their shape."""
    if len(poly) < 3:
        return
    scan = {}
    x0, y0 = poly[-1]
    for x1, y1 in poly:
        if y1 != y0:
            k = (x1-x0)/(y1-y0)
            for y in range(max(0,ceil(min(y0,y1))), min(a.shape[0],ceil(max(y0,y1)))):
                scan.setdefault(y,[]).append(x0+(y-y0)*k)
        x0,y0=x1,y1
    for y,xs in scan.items():
        xs.sort()
        for left,right in zip(xs[::2],xs[1::2]):
            i=max(0,ceil(left-margin))
            j=min(a.shape[1],floor(right+margin)+1)
            if j<=i:
                continue
            if value==255 or a.dtype==np.bool_:
                a[y,i:j]=value
            else:
                sub=a[y,i:j]
                np.maximum(sub,value,out=sub)


def _paint(a, p, value, lo, hi):
    pad = RADIUS if value==255 else 0
    x0,y0=lo
    x1,y1=hi
    i,j=max(0,ceil(x0-pad)),min(a.shape[1],floor(x1+pad)+1)
    k,l=max(0,ceil(y0-pad)),min(a.shape[0],floor(y1+pad)+1)
    if j<=i or l<=k:
        return
    # Most solids are orthogonal or smaller than a grid cell. An array slice
    # handles those with no point-by-point Python loop.
    delta=np.minimum(p-lo,hi-p)
    if j-i<=4 or l-k<=4 or np.max(delta)<.0005:
        if value==255:
            a[k:l,i:j]=255
        else:
            sub=a[k:l,i:j]
            np.maximum(sub,value,out=sub)
        return
    if pad:
        # Pad in y here and expand x during span filling. The overlap keeps
        # very thin rails and rotated fence bars continuous on a 20 cm grid.
        p=np.concatenate((p+(0,pad),p-(0,pad)))
    _rows(a,_hull(p.tolist()),value,pad)


def _trunk(a,o):
    x,y=(np.array(o.matrix_world.translation[:2])-ORIGIN)/STEP
    radius=RADIUS+max(.11, min(.26, o.scale.z*.026))/STEP
    if '灌木' in o.name:
        radius=RADIUS+min(.69, o.scale.z*.47)/STEP
    for j in range(max(0,ceil(y-radius)),min(len(a),floor(y+radius)+1)):
        d=sqrt(max(0,radius**2-(j-y)**2))
        a[j,max(0,ceil(x-d)):max(0,floor(x+d)+1)]=255


def _parts(o):
    """Find the contiguous solids appended by core.Batch without bpy edit operators."""
    m=o.data
    n=len(m.vertices)
    p=np.empty(n*3,np.float32)
    m.vertices.foreach_get('co',p)
    t=np.asarray(o.matrix_world,dtype=np.float64)
    p=p.reshape(-1,3)@t[:3,:3].T + t[:3,3]
    p[:,:2]=(p[:,:2]-ORIGIN)/STEP
    # Skip decoration well above head level.
    if p[:,2].min()>6.5:
        return
    edges=np.empty(len(m.edges)*2,np.int32)
    m.edges.foreach_get('vertices',edges)
    edges=edges.reshape(-1,2)
    opens=np.bincount(edges.min(axis=1),minlength=n)
    closes=np.bincount(edges.max(axis=1),minlength=n)
    ends=np.flatnonzero(np.cumsum(opens-closes)==0)+1
    starts=np.r_[0,ends[:-1]]
    lo=np.minimum.reduceat(p,starts,axis=0)
    hi=np.maximum.reduceat(p,starts,axis=0)
    # Only the stands carry walkable terraces above the first storey.
    limit=6.5 if '看台' in o.name or '主席台' in o.name else 2.24
    for i in np.flatnonzero((lo[:,2]<limit)&(hi[:,2]>-.01)):
        yield p[starts[i]:ends[i]],lo[i],hi[i]


def _component(a, name, p, lo, hi):
    z=hi[2]
    up=.525
    if '环形楼' in name or '钟塔' in name or '旗台' in name:
        up=.96
    elif '看台' in name or '主席台' in name:
        # Active seating, steps and lower decks only. Keep the back rail,
        # high wall and canopy supports impassable.
        up=6.26
    elif '三联大台阶' in name or '体育馆 ｜ 主体及围护' in name:
        up=4.33
    elif name.startswith('样板教室 | 讲台'):
        up=.71
    elif name.startswith('样板教室 | 围护') and z<.51 and z-lo[2]<.01:
        # Ignore the 4 mm grout strips. They straddle a quantisation boundary
        # and would otherwise add a 4 cm bump at every tile crossing.
        return
    elif '围网骨架' in name:
        # Lower and upper bars enclose the courts, with actual gaps at entries.
        up=.20
    if z>up or ('停车区与休憩' in name and z>.45):
        _paint(a,p[:,:2],255,lo[:2],hi[:2])
        return
    if z<.018:
        return
    # Preserve authored top boundaries for large non-convex pavement patches.
    top=p[p[:,2]>=z-.0001,:2]
    if len(top)<3:
        return
    value=round(z/HEIGHT)
    if len(top)>4:
        _rows(a,top.tolist(),value)
    else:
        _paint(a,top,value,lo[:2],hi[:2])


def _connected(a):
    """Discard inaccessible islands, e.g. ledges behind rails and sealed yards.

    Label horizontal runs instead of individual pixels, joining adjacent rows
    wherever a single step fits the walker's 52 cm climb and descent limit.
    """
    limit=round(.52/HEIGHT)
    parent=[]
    rows=[]
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i

    for y,row in enumerate(a):
        open_cell=row!=255
        cuts=np.abs(np.diff(row.astype(np.int16)))>limit
        left=np.flatnonzero(open_cell & np.r_[True,~open_cell[:-1]|cuts])
        right=np.flatnonzero(open_cell & np.r_[~open_cell[1:]|cuts,True])
        prev=rows[-1] if rows else []
        at=0
        spans=[]
        for x0,x1 in zip(left.tolist(),right.tolist()):
            idx=len(parent)
            parent.append(idx)
            spans.append((x0,x1,idx))
            while at<len(prev) and prev[at][1]<x0:
                at+=1
            pos=at
            while pos<len(prev) and prev[pos][0]<=x1:
                q0,q1,q=prev[pos]
                pos+=1
                l=max(x0,q0)
                r=min(x1,q1)+1
                if abs(int(row[l])-int(a[y-1,l]))>limit:
                    if not np.any(np.abs(row[l:r].astype(np.int16)-a[y-1,l:r])<=limit):
                        continue
                parent[root(q)]=root(idx)
        rows.append(spans)
    # Anchor in the open middle lane of the main entrance.
    x,y=np.rint((np.array([69,-403])-ORIGIN)/STEP).astype(int)
    start=next((root(i) for l,r,i in rows[y] if l<=x<=r),None)
    if start is None:
        raise ValueError('No walkable ground at the south entrance.')
    for y,spans in enumerate(rows):
        for l,r,i in spans:
            if root(i)!=start:
                a[y,l:r+1]=255


def bake(path):
    """Write one byte per walkable sample for the browser and return world metadata."""
    start=perf_counter()
    bpy.context.view_layer.update()
    a=np.zeros(SHAPE,dtype=np.uint8)
    extent=np.zeros(SHAPE,dtype=np.bool_)
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or o.hide_render or o.name.startswith(('铭文','背景台')):
            continue
        if any(c.name.startswith('07 林木') for c in o.users_collection):
            _trunk(a,o)
            continue
        for p,lo,hi in _parts(o):
            if o.name.startswith('等高切片'):
                if hi[2]>-.01:
                    top=p[p[:,2]>-.01,:2]
                    if len(top)>4:
                        _rows(extent,top.tolist(),True)
                continue
            _component(a,o.name,p,lo,hi)
    if not extent.any():
        raise ValueError('No campus footprint. Bake before removing the site mesh.')
    # A one-metre buffer at the cut edge prevents stepping off the model.
    safe=extent.copy()
    for dy,dx in ((0,5),(5,0),(4,4),(-4,4)):
        for s in (-1,1):
            safe &= np.roll(extent,(dy*s,dx*s),axis=(0,1))
    a[~safe]=255
    _connected(a)
    Path(path).write_bytes(a.tobytes())
    print('Walkable surface',META,round(perf_counter()-start,2),'s',flush=True)
    return META.copy()
