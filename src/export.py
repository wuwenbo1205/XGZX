"""Batch campus geometry by cell and retain high-resolution shared foliage."""
from pathlib import Path
import bpy, numpy as np, os, math, json, time, sys
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'src'))
out=D/'data'
out.mkdir(exist_ok=True)
start=time.time()
sc=bpy.context.scene
def attr(s):
    if '玻璃' in s or '门窗' in s or '采光带' in s:return 1
    if s.startswith(('瓷面','暖灰','横向腰','白色喷','体育馆 · 灰米','南门 · 米','古铜陶','楼梯间')):return 2
    if '草坪划线' in s:return 11
    if ('草皮' in s or '草坪' in s or '草地' in s or '麦冬' in s):return 3
    if s.startswith(('浅灰蓝铺地','路缘','广场石','赤陶铺地','深灰石材','花岗岩')):return 4
    if '沥青' in s:return 5
    if s.startswith('叶 ·'):return 7
    if '枝干' in s:return 8
    if '鎏金' in s or '灯字' in s:return 9
    if '塑胶' in s or '缓冲带' in s or '球场 ·' in s and '面' in s:return 10
    if '道线' in s or '标线' in s:return 11
    if '银' in s or '金属' in s or '铝合金' in s:return 12
    if '灯光' in s or '日光灯' in s:return 13
    if '木' in s:return 6
    return 0
def tone(m):
    c=np.array(m.diffuse_color[:3])
    c=np.where(c<.0031308,c*12.92,1.055*c**(1/2.4)-.055)
    return list(np.round(np.clip(c*255,0,255)).astype(int))+[attr(m.name)]
def data(o,tree=False):
    me=o.data
    me.calc_loop_triangles()
    vs=np.empty(len(me.vertices)*3,np.float32)
    me.vertices.foreach_get('co',vs)
    vs=vs.reshape(-1,3)
    if not tree:
        mat=np.array(o.matrix_world,dtype=np.float32)
        vs=vs@mat[:3,:3].T+mat[:3,3]
    ts=np.empty(len(me.loop_triangles)*3,np.int32)
    me.loop_triangles.foreach_get('vertices',ts)
    ms=np.empty(len(me.loop_triangles),np.int32)
    me.loop_triangles.foreach_get('material_index',ms)
    tones=np.array([tone(m) for m in me.materials],np.uint8)
    if tree:
        return vs,ts.reshape(-1,3),tones[ms]
    return np.round(vs,4),ts.reshape(-1,3),tones[ms]
sections=[];forest=[];buf=bytearray()
def write(v,t,c,name,plant=False):
    # Reindex at material boundaries. Alpha stores the shader surface category.
    key,idx=np.unique(t.flatten().astype(np.int64)+(c.view('<u4').ravel().repeat(3).astype(np.int64)<<32),return_inverse=True)
    q=v[key.astype(np.uint32)]
    rgba=(key>>32).astype('<u4').view(np.uint8).reshape(-1,4)
    idx=idx.astype('<u4').reshape(-1,3)
    tr=q[idx]
    area=np.linalg.norm(np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]),axis=1)
    if plant:
        keep=np.arange(len(idx));far=len(idx)
    else:
        # Distant shots omit sub-centimetre fittings and tiny letter bevels.
        big=(area>.12)|((c[:,3]==11)&(area>.003))
        keep=np.r_[np.where(big)[0],np.where((~big)&(area>1e-7))[0]]
        far=int(big.sum())
    e=dict(n=len(q),t=len(keep),far=far,offset=len(buf),name=name,box=np.round(np.r_[q.min(axis=0),q.max(axis=0)].astype(float),3).tolist())
    buf.extend(np.ascontiguousarray(q).tobytes())
    buf.extend(rgba.tobytes())
    buf.extend(idx[keep].tobytes())
    return e
def simplify(v,t,c):
    # Spatial clustering retains the characteristic crown and trunk of each cultivar.
    verts,inv=np.unique(np.round(v*5.6),axis=0,return_inverse=True)
    inv=inv.flatten()
    ix=inv[t]
    a,b,d=ix.T
    use=(a!=b)&(b!=d)&(a!=d)
    ix=ix[use];c=c[use]
    _,unique=np.unique(np.sort(ix,axis=1),axis=0,return_index=True)
    verts=np.array([np.bincount(inv,weights=v[:,k])/np.bincount(inv) for k in range(3)]).T.astype(np.float32)
    return verts,ix[unique],c[unique]
batches={};trees={}
for o in sc.objects:
    if o.type!='MESH' or o.hide_render or o.name.startswith('背景台'):continue
    if o.users_collection[0].name.startswith('07 '):
        trees.setdefault(o.data,[]).append(o);continue
    v,t,c=data(o)
    if not len(t):continue
    mid=v[t].mean(axis=1)
    ids=np.floor(mid[:,0]/56)*100+np.floor(mid[:,1]/56)
    extent=np.ptp(v[t][:,:,:2],axis=1).max(axis=1)
    ids[extent>58]=9999
    for k in np.unique(ids):
        active=ids==k
        sub=t[active];vi,ii=np.unique(sub.flatten(),return_inverse=True)
        batches.setdefault(int(k),[]).append((v[vi],ii.reshape(-1,3),c[active]))
for ident,pairs in batches.items():
    count=0;faces=[]
    for v,t,c in pairs: faces.append(t+count);count+=len(v)
    sections.append(write(np.vstack([p[0] for p in pairs]),np.vstack(faces),np.vstack([p[2] for p in pairs]),str(ident)))
for mesh,objs in trees.items():
    v,t,c=data(objs[0],True)
    hi=write(v,t,c,mesh.name,True);lo=write(*simplify(v,t,c),mesh.name,True)
    instances=[]
    for o in objs:
        m=o.matrix_world
        instances.append([round(float(x),5) for x in (m[0][3],m[1][3],m[2][3],m[0][0],m[1][0],m[0][1],m[1][1],m[2][2])])
    forest.append(dict(hi=hi,lo=lo,poses=instances))
print('GEO',len(buf),'tris',sum(s['t'] for s in sections),'far',sum(s['far'] for s in sections),'forest low',sum(f['lo']['t']*len(f['poses']) for f in forest),'s',time.time()-start,flush=True)
(out/'scene.bin').write_bytes(buf)
(out/'layout.json').write_text(json.dumps(dict(sections=sections,forest=forest),separators=(',',':')),encoding='utf8')
if '--floor' in sys.argv:
    import collision
    collision_data=collision.bake(str(out/'walk.bin'))
    (out/'grid.json').write_text(json.dumps(collision_data),encoding='utf8')
print('WEB ASSETS READY',time.time()-start)

