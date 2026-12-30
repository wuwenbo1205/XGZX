"""Blender 5.3 | 1 unit = 1 metre. Each batch stays one editable mesh."""
from math import *
from mathutils import Vector
import bpy, os
def col(s):
    c=bpy.data.collections.get(s)
    if c is None:
        c=bpy.data.collections.new(s)
        bpy.context.scene.collection.children.link(c)
    return c

def rgb(h):
    v=[int(h.lstrip('#')[k:k+2],16)/255 for k in (0,2,4)]
    return tuple(x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in v)+(1.0,)
def mat(name,hex,rough=.68,metal=0,grain=0,freq=.7,em=0):
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name)
    c=rgb(hex)
    m.diffuse_color=c
    m.use_nodes=True
    nt=m.node_tree
    p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=c
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if em:
        p.inputs['Emission Color'].default_value=c
        p.inputs['Emission Strength'].default_value=em
    if grain:
        def new(t,x,y):
            a=nt.nodes.new(t);a.location=(x,y);return a
        uv=new('ShaderNodeTexCoord',-980,130)
        noise=new('ShaderNodeTexNoise',-740,145)
        noise.inputs['Scale'].default_value=freq
        noise.inputs['Detail'].default_value=4
        nt.links.new(uv.outputs['Object'],noise.inputs[0])
        mix=new('ShaderNodeValToRGB',-460,150)
        for e,d in zip(mix.color_ramp.elements,(-1,1)):
            e.position=.5+d*.22
            e.color=tuple(max(0,min(1,a*(1+d*grain))) for a in c[:3])+(1,)
        nt.links.new(noise.outputs['Fac'],mix.inputs[0])
        nt.links.new(mix.outputs[0],p.inputs['Base Color'])
    return m
class Batch:
    def __init__(self,name,group,loc=(0,0,0),yaw=0):
        self.name,self.group,self.loc,self.yaw=name,group,loc,yaw
        self.v=[];self.f=[];self.mi=[];self.ms={}
    def mesh(self,verts,faces,m):
        ix=len(self.v)
        self.v.extend(verts)
        self.f.extend(tuple(ix+a for a in f) for f in faces)
        self.mi.extend([self.ms.setdefault(m,len(self.ms))]*(len(self.f)-len(self.mi)))
    def poly(self,pts,m):
        i=len(self.v);self.v.extend(pts);self.f.append(tuple(range(i,len(self.v))))
        self.mi.append(self.ms.setdefault(m,len(self.ms)))
    def slab(self,path,z,h,m,top=None):
        if sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(path,path[1:]+path[:1]))<0:path=path[::-1]
        n=len(path)
        self.mesh([(x,y,d) for d in (z,z+h) for x,y in path],[tuple(reversed(range(n)))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+([] if top else [tuple(range(n,2*n))]),m)
        if top:self.poly([(x,y,z+h) for x,y in path],top)
    def box(self,x,y,z,w,d,h,m,angle=0):
        c=cos(angle);s=sin(angle)
        a,b=c*w*.5,s*w*.5;f,g=-s*d*.5,c*d*.5
        self.mesh([(u,v,k) for k in (z-h*.5,z+h*.5) for u,v in ((x-a-f,y-b-g),(x+a-f,y+b-g),(x+a+f,y+b+g),(x-a+f,y-b+g))],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def line(self,p,q,z,w,h,m):
        x,y=p;u,v=q
        self.box((u+x)/2,(v+y)/2,z,hypot(u-x,v-y),w,h,m,atan2(v-y,u-x))
    def beam(self,p,q,r,m,n=8,r2=None):
        a,b=Vector(p),Vector(q);axis=(b-a).normalized()
        t=axis.orthogonal().normalized()
        u=axis.cross(t)
        self.mesh([tuple(center+(t*cos(i*tau/n)+u*sin(i*tau/n))*rad) for center,rad in [(a,r),(b,r if r2 is None else r2)] for i in range(n)], [tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
    def disk(self,x,y,z,r,h,m,n=40):
        self.beam((x,y,z),(x,y,z+h),r,m,n)
    def arc(self,x,y,z,r,w,h,m,a=0,b=tau,n=64):
        v=[]
        for i in range(n+1):
            j=a+(b-a)*i/n
            v.extend((x+rad*cos(j),y+rad*sin(j),k) for rad,k in [(r-w/2,z),(r+w/2,z),(r+w/2,z+h),(r-w/2,z+h)])
        f=[(i*4+k,i*4+(k+1)%4,i*4+(k+1)%4+4,i*4+k+4) for i in range(n) for k in range(4)]
        if b-a<tau-.001:f.extend([(0,3,2,1),tuple(range(n*4,n*4+4))])
        self.mesh(v,f,m)
    def finish(self,bev=0):
        me=bpy.data.meshes.new(self.name)
        me.from_pydata(self.v,[],self.f)
        for m in self.ms:me.materials.append(m)
        me.polygons.foreach_set('material_index',self.mi)
        me.update()
        ob=bpy.data.objects.new(self.name,me)
        col(self.group).objects.link(ob);ob.location=self.loc;ob.rotation_euler.z=self.yaw
        if bev:
            mod=ob.modifiers.new('柔化边缘','BEVEL');mod.width=bev;mod.segments=2;mod.limit_method='ANGLE';mod.harden_normals=True
        return ob
def label(text,pos,w,h,m,group,yaw=0,font='simkai.ttf',depth=.045):
    c=bpy.data.curves.new('字模','FONT');c.body=text;c.align_x='CENTER';c.align_y='CENTER'
    path=os.path.join(os.environ.get('WINDIR','C:/Windows'),'Fonts',font)
    c.font=bpy.data.fonts.load(path,check_existing=True)
    c.extrude=.025;c.bevel_depth=.003;c.bevel_resolution=1;c.resolution_u=8
    o=bpy.data.objects.new(text,c);col(group).objects.link(o)
    c.materials.append(m)
    ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me=bpy.data.meshes.new_from_object(ob)
    o2=bpy.data.objects.new('铭文 · '+text,me);col(group).objects.link(o2)
    bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(c)
    xs,ys,zs=zip(*(tuple(v.co) for v in me.vertices))
    dims=[(min(l)+max(l))/2 for l in (xs,ys,zs)]
    scales=[d/(max(l)-min(l)) for l,d in zip((xs,ys,zs),(w,h,depth))]
    for v in me.vertices:v.co=tuple((p-u)*s for p,u,s in zip(v.co,dims,scales))
    me.update();o2.location=pos;o2.rotation_euler=(pi/2,0,yaw)
    return o2

