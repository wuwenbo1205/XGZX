import bpy,os,math,sys
from mathutils import Vector
s=bpy.context.scene
base=next(o for o in s.objects if o.name.startswith('等高切片'))
ext=[tuple((base.matrix_world@v.co).xy) for v in base.data.vertices if (base.matrix_world@v.co).z>-.01]
ext=list(dict.fromkeys(ext))
print('outline',len(ext),'nodes')
problems=[]
def inside(x,y):
    return sum((ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax for (ax,ay),(bx,by) in zip(ext,ext[1:]+ext[:1]))%2
print('FILE',s.name, len(s.objects),'objects',len(bpy.data.meshes),'meshes', len(bpy.data.materials),'materials')
print('external files',bpy.utils.blend_paths())
print('camera',s.camera.name)
for c in sorted(bpy.data.collections,key=lambda k:k.name):
    print('GROUP',c.name,len(c.objects))
    if c.name.startswith('07'):
        trees=[o for o in c.objects if not inside(o.location.x,o.location.y)]
        print('trees outside',len(trees));problems+=trees
    elif not c.name.startswith(('09','10','00')):
        for o in c.objects:
            if o.type!='MESH':continue
            x=[o.matrix_world@v.co for j,v in enumerate(o.data.vertices) if j%4==0]
            outside=[(round(v.x),round(v.y)) for v in x if not inside(v.x,v.y)]
            if outside:print('OVER',o.name,len(outside),min(outside),max(outside));problems.append(o)
print('links',[(o.name,o.type) for o in s.objects if not o.users_collection][:10])
print('faces',sum(len(m.polygons) for m in bpy.data.meshes))
empty=[m.name for m in bpy.data.meshes if len(m.polygons)==0]
bad=[m.name for m in bpy.data.meshes if m.validate(verbose=False)]
print('empty meshes',empty,'invalid',bad)
print('collections',len(bpy.data.collections),'cameras',len(bpy.data.cameras))
assert not empty and not bad and not problems and not bpy.utils.blend_paths()
print('CHECK PASS')

