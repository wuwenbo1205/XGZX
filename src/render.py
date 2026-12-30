import bpy,sys,os,time
from pathlib import Path
sc=bpy.context.scene
root=Path(bpy.data.filepath).parent
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type='OPTIX'
    prefs.get_devices()
    for d in prefs.devices:d.use=d.type=='OPTIX'
    if any(d.use for d in prefs.devices):sc.cycles.device='GPU'
except Exception as err:print(err)
params=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['all','2560','40','views']
ids,width,samples,folder=params[:4]
(root/folder).mkdir(exist_ok=True,parents=True)
sc.cycles.samples=int(samples);sc.cycles.use_denoising=True
sc.cycles.max_bounces=4
sc.render.use_persistent_data=True
for ix in (ids.split(',') if ids!='all' else [str(n) for n in range(1,14)]):
    n=int(ix);key='%02d'%n
    sc.camera=next(c for c in sc.objects if c.type=='CAMERA' and c.name.startswith(key))
    w=int(width);h=int(round(w*.625))
    if n==2:w,h=int(w*.8),w
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=str(root/folder/(key+'.png'))
    print('SHOT',n,w,h,flush=True)
    t=time.time()
    bpy.ops.render.render(write_still=True)
    print('RENDERED',n,round(time.time()-t,1),flush=True)

