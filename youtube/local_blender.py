"""Render readable in-scene inserts with translated materials in the original .blend."""
import bpy
import sys
import json
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
PROJECT = Path(bpy.data.filepath).parent
sys.path.insert(0,str(PROJECT))
film = ['three-points','ten-high','the-fourth-point'].index(PROJECT.name)+1
if film == 1:
    from conform import wide, vertical, handle, bounds
    middle = lambda shot: sum(bounds(wide, shot))//2
else:
    from plan import middle
s = bpy.context.scene
r = s.render
r.use_sequencer = False
r.use_persistent_data = True
r.resolution_percentage = 100
r.image_settings.file_format='JPEG'
r.image_settings.quality=98
s.cycles.samples=10
s.cycles.use_denoising=True
s.cycles.max_bounces=3
gpu = bpy.context.preferences.addons['cycles'].preferences
if sys.platform == 'darwin':
    gpu.compute_device_type='METAL'
    gpu.refresh_devices()
    for dev in gpu.devices:
        dev.use = dev.type=='METAL'
    if any(d.use for d in gpu.devices):
        s.cycles.device='GPU'
        s.cycles.denoising_use_gpu=True
print('Cycles',s.cycles.device,flush=True)
camera=s.camera
if film==1:
    portrait=bpy.data.objects.new('Localized 9:16',bpy.data.cameras.new('Short'))
    s.collection.objects.link(portrait)
    # Same close-up lenses and set origin as portrait.py.
    lenses={2:((-.023,-.54,1.399),(0,-1.57,1.29),26,5),
            4:((.061,-.601,1.298),(0,-.896,.993),28,8),
            26:((.04,-.61,1.408),(0,-1.57,1.31),26,6),
            27:((.06,-.55,1.31),(0,-1.57,1.32),26,6),
            28:((-.087,-.64,1.258),(0,-.893,.993),23,8)}
    portrait.data.dof.use_dof=True
    portrait.data.clip_start=.006
    portrait.data.clip_end=560
    portrait.data.dof.aperture_blades=9
    for mark in s.timeline_markers:
        mark.camera=None
original={node:node.image.name for m in bpy.data.materials if m.node_tree
          for node in m.node_tree.nodes if node.type=='TEX_IMAGE' and node.image and node.image.size[0]==3072}
assert original
for code in sys.argv[sys.argv.index('--')+1:]:
    folder=ROOT/'media/localized'/code/'sets'/str(film)
    images={n:bpy.data.images.load(str(folder/n)) for n in set(original.values())}
    for node,n in original.items():
        node.image=images[n]
    jobs={1:[2,4,26,27,28],2:[],3:[]}[film]
    for short,shots in [(True,jobs),(False,{1:[2,9,12,50,52,49],2:[0,7,10,59,65,5,17],3:[9,10,21,35,69,70,81,86]}[film])]:
        for shot in shots:
            dest=folder/(('short-' if short else 'wide-')+str(shot)+'.jpg')
            if dest.exists():continue
            if short:
                a,b=handle(shot)
                s.frame_set((a+b)//2)
                pos,target,lens,aperture=lenses[shot]
                direction=Vector(target)-Vector(pos)
                portrait.location=Vector((360,0,0))+Vector(pos)
                portrait.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
                portrait.data.lens=lens
                portrait.data.dof.focus_distance=direction.length
                portrait.data.dof.aperture_fstop=aperture
                s.camera=portrait
                r.resolution_x,r.resolution_y=1080,1920
            else:
                s.camera=camera
                s.frame_set(middle(shot))
                r.resolution_x,r.resolution_y=2112,891
            r.filepath=str(dest)
            print('Insert',dest,flush=True)
            bpy.ops.render.render(write_still=True)
    for im in images.values():bpy.data.images.remove(im)
