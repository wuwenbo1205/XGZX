"""Run in a NEW background Blender process. See the project notes."""
import bpy,sys,os,time,math
from mathutils import Vector
from pathlib import Path
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
root=src.parent
os.chdir(root)
if not bpy.app.background:raise RuntimeError('Use a separate background Blender process.')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
from palette import *
import buildings,landmarks,gym,sitework,athletics,details
promenade=[]
if (src/'streetlife.py').exists():
    import streetlife
    promenade.append(streetlife)
sc=bpy.context.scene;sc.name='新干中学 · 城南校园'
sc.unit_settings.system='METRIC'
sc.unit_settings.length_unit='METERS'
for task in (buildings,landmarks,gym,athletics,sitework,details,*promenade):
    t=time.time();task.build();print(task.__name__,round(time.time()-t,2),flush=True)
# Keep trunks and branch clusters clear of building footprints and play areas.
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
blocks=[]
for grp in (A,D,R,G,W,'06A 县体育馆'):
    for ob in col(grp).objects:
        if ob.type!='MESH' or ob.name.startswith('铭文'):continue
        w=ob.matrix_world
        p=[w@Vector(c) for c in ob.bound_box]
        if max(v.z for v in p)<4:continue
        blocks.append((min(v.x for v in p),max(v.x for v in p),min(v.y for v in p),max(v.y for v in p),w.inverted(),BVHTree.FromObject(ob,deps)))
for o in list(col('07 林木').objects):
    x,y=o.location[:2]
    over=(249<x<286 and -212<y<-192) or (-60<x<36 and -347<y<-259)
    for x0,x1,y0,y1,inv,bvh in blocks:
        if x0-1<x<x1+1 and y0-1<y<y1+1 and any(bvh.ray_cast(inv@Vector((x+dx,y+dy,1.45)),Vector((0,0,1)),25.)[0] is not None for dx,dy in [(0,0),(1,0),(-1,0),(0,1),(0,-1)]):
            over=True;break
    if over:bpy.data.objects.remove(o,do_unlink=True)
# object origins for site-wide meshes that were built in shared coordinates
for o in list(sc.objects):
    if o.type!='MESH' or o.data.users!=1 or o.location.length>.001 or not len(o.data.vertices):continue
    from mathutils import Matrix
    lo=Vector(tuple(min(v.co[i] for v in o.data.vertices) for i in range(3)))
    hi=Vector(tuple(max(v.co[i] for v in o.data.vertices) for i in range(3)))
    mid=(lo+hi)/2
    o.data.transform(Matrix.Translation(-mid));o.location=mid
studio='10 展示环境'
b=Batch('背景台 · 校园边界以外',studio)
b.box(0,0,-10.36,18000,18000,1.42,mat('底纸 · 暖石灰色','d8ddd6'))
table=b.finish()
table.hide_select=True
world=sc.world=bpy.data.worlds.new('晴空 · 环境补光')
nt=world.node_tree
bg=next(n for n in nt.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.73,.862,1,1);bg.inputs[1].default_value=.78
# A camera-only summer sky leaves the studio lighting stable across views.
def node(ty,x,y):
    n=nt.nodes.new(ty);n.location=(x,y);return n
out=next(n for n in nt.nodes if n.type=='OUTPUT_WORLD')
tc=node('ShaderNodeTexCoord',-1150,320)
sep=node('ShaderNodeSeparateXYZ',-923,350)
mr=node('ShaderNodeMapRange',-712,355)
sky=node('ShaderNodeValToRGB',-465,338)
mr.inputs[1].default_value=0;mr.inputs[2].default_value=-.36;mr.clamp=True
sky.color_ramp.elements[0].color=(.96,1.27,1.61,1)
sky.color_ramp.elements[1].color=(.19,.53,1.07,1)
sb=node('ShaderNodeBackground',-147,328)
lp=node('ShaderNodeLightPath',-260,830)
mix=node('ShaderNodeMixShader',108,214)
out.location=(380,130)
for a,v in [(tc.outputs['Normal'],sep.inputs[0]),(sep.outputs[2],mr.inputs[0]),(mr.outputs[0],sky.inputs[0]),(sky.outputs[0],sb.inputs[0]),(bg.outputs[0],mix.inputs[1]),(sb.outputs[0],mix.inputs[2]),(lp.outputs[0],mix.inputs[0]),(mix.outputs[0],out.inputs[0])]:nt.links.new(a,v)
bg.inputs[1].default_value=.65
def light(name,loc,energy,color,angle):
    d=bpy.data.lights.new(name,'SUN');d.energy=energy;d.angle=angle;d.color=color
    o=bpy.data.objects.new(name,d);col(studio).objects.link(o);o.location=loc
    o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
light('日光 · 西南',( -385,-490,741),3.95,(1.0,.884,.702),.086)
sc.render.engine='CYCLES'
sc.cycles.samples=48;sc.cycles.use_denoising=True
sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=3;sc.cycles.glossy_bounces=2
sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.02
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.view_settings.view_transform='AgX'
try:sc.view_settings.look='AgX - Medium High Contrast'
except:pass
sc.view_settings.exposure=.1
sc.render.resolution_percentage=100;sc.render.resolution_x=2560;sc.render.resolution_y=1600
bounds=[Vector((x,y,z)) for x,y in [(-212,41),(3,258),(228,216),(239,78),(261,35),(303,16),(337,-54),(335,-107),(316,-168),(284,-212),(238,-245),(181,-276),(110,-297),(99,-306),(93,-437),(-117,-406),(-117,-362),(-95,-305),(-84,-205),(-79,-153),(-104,-99),(-137,-62),(-192,-34),(-212,-29)] for z in [-10,7]]
def cam(name,loc,target,opt,auto=0):
    d=bpy.data.cameras.new(name)
    o=bpy.data.objects.new(name,d);col('00 镜头').objects.link(o)
    o.location=loc;d.clip_end=16000;d.clip_start=.1
    q=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y')
    o.rotation_euler=q.to_euler()
    if opt>110 or auto:
        d.type='ORTHO';d.ortho_scale=opt
        if auto:
            p=[q.inverted()@(v-o.location) for v in bounds]
            x=[v.x for v in p];y=[v.y for v in p]
            o.location+=q@Vector(((max(x)+min(x))/2,(max(y)+min(y))/2,0))
            d.ortho_scale=max((max(x)-min(x)),(max(y)-min(y))*auto)*1.092/min(1,auto)
    else:d.lens=opt
    d.passepartout_alpha=1
    return o
sc.camera=cam('01 · 全景沙盘',(1020,-610,870),(47,-83,0),800,1.6)
cam('02 · 正北总平',(60,-75,1200),(60,-75,0),800,.8).data.sensor_fit='VERTICAL'
cam('03 · 南门与钟塔',(61,-417,5.3),(70,-375,4.6),37)
cam('04 · 环楼与教学区',(-208,175,196),(8,-48,7),49)
cam('05 · 南运动场',(-175,-439,123),(3,-298,4),39)
cam('06 · 西北校门',(-99,139.5,4.8),(-65,116,3.4),37)
cam('07 · 教学楼连廊',(-55,-56,9),(-7,-81,10),29)
cam('08 · 西侧鸟瞰',(-820,-500,620),(55,-80,0),800,1.6)
cam('09 · 升旗广场',(-40,76,36),(-45,-44,9),26)
cam('10 · 钟塔近景',(32,-326,30),(90,-249,12),46)
cam('11 · 县体育馆与田径场',(143,328,146),(104,118,0),36)
cam('12 · 东南高空',(612,-553,503),(48,-103,4),36)
cam('13 · 从西看台望钟塔',(-63,-321,8.9),(82,-228,6.3),35)
sc.render.filepath='//views/01.png'
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            s=a.spaces.active;s.clip_end=10000;s.clip_start=.13
            s.overlay.show_overlays=False;s.shading.type='SOLID';s.shading.color_type='MATERIAL'
            s.shading.light='STUDIO';s.shading.studio_light='paint.sl'
            s.shading.show_cavity=True;s.shading.cavity_type='WORLD'
            s.shading.show_specular_highlight=False;s.shading.show_shadows=True
            v=s.region_3d;v.view_distance=650;v.view_location=(47,-83,0);v.view_perspective='CAMERA';v.view_camera_zoom=7
sc['建模依据']='高德影像定位，2026 年军训照片与 2025 年校园视频校正。无测绘尺寸。'
sc['相邻设施']='06A、06B 为县级场馆，保留以交代校园周边环境。'
notes=root/'说明.md'
if notes.exists():
    txt=bpy.data.texts.new('请先阅读 · 还原范围与来源');txt.write(notes.read_text(encoding='utf-8'))
for k in list(bpy.data.fonts):
    if k.filepath!='<builtin>':bpy.data.fonts.remove(k,do_unlink=True)
cam('14 · 学生视角进校',(67,-403,1.71),(70,-380,3),26)
cam('15 · 样板教室',(-20.92,-95.52,2.1),(-29.4,-95.52,1.85),22)
sc['近景说明']='教室、指路牌与生活小品为示意性补建。'
bpy.ops.wm.save_as_mainfile(filepath=str(root/'新干中学-漫游版.blend'),compress=True)
print('DONE',len(sc.objects),len(bpy.data.meshes),flush=True)

