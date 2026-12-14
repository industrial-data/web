"""Save a copy of the production scene with localized props and two review timelines."""
import json
from pathlib import Path
import sys
import bpy

ROOT = Path(__file__).resolve().parent
PROJECT = Path(bpy.data.filepath)
film = ['three-points','ten-high','the-fourth-point'].index(PROJECT.parent.name)+1
master = bpy.context.scene
folders = sorted((ROOT/'films').glob('0*-*'))
maps = {node:node.image for material in bpy.data.materials if material.node_tree
        for node in material.node_tree.nodes if node.type=='TEX_IMAGE' and node.image and node.image.size[0]==3072}
assert maps

def timeline(folder,code,home,short):
    name=folder.name
    stem=f'{name[3:]}.{code}'
    cues=json.loads((home/'edit'/name/'cues.json').read_text())
    scene=bpy.data.scenes.new(f'{code.upper()} · {name}')
    scene.use_fake_user=True
    scene.render.fps=24
    scene.render.fps_base=1
    scene.frame_start=1
    scene.render.resolution_percentage=100
    scene.render.resolution_x,scene.render.resolution_y=(1080,1920) if short else (1920,1080)
    scene.view_settings.view_transform='Standard'
    scene.render.use_sequencer=True
    scene.sync_mode='AUDIO_SYNC'
    strips=scene.sequence_editor_create().strips
    video=strips.new_movie('Localized picture and open captions',str(home/f'{name}.{code}.mp4'),2,1)
    sound=strips.new_sound('Original dub '+code,str(ROOT/'media'/name/(stem+'.m4a')),1,1)
    scene.frame_end=video.content_duration
    assert abs(video.content_duration-sound.content_duration)<=1
    scene['language']=code
    scene['source_scene']=master.name
    scene['title']=(folder/(stem+'.txt')).read_text().splitlines()[0]
    scene['captions']='Burned into the review picture. See the SRT text block for original timing.'
    for j,cue in enumerate(cues,1):
        scene.timeline_markers.new(str(j)+' · '+cue['message'],frame=cue['a']+1)
    scene.frame_set(cues[0]['a']+10)
    text=bpy.data.texts.new(stem+'.srt')
    text.write((folder/(stem+'.srt')).read_text())
    text.use_fake_user=True
    return scene,text,sound.sound

bpy.context.preferences.filepaths.save_version=0
for code in sys.argv[sys.argv.index('--')+1:]:
    home=ROOT/'media/localized'/code
    atlas=home/'sets'/str(film)
    images={image:bpy.data.images.load(str(atlas/image.name)) for image in set(maps.values())}
    for translated in images.values():translated.pack()
    for node,image in maps.items():node.image=images[image]
    reviews=[timeline(folders[film-1+offset],code,home,offset!=0) for offset in (0,3)]
    bpy.context.window.scene=reviews[0][0]
    dest=home/f'{PROJECT.stem} - {code}.blend'
    assert dest!=PROJECT
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=True,copy=True)
    bpy.context.window.scene=master
    for scene,txt,sound in reviews:
        bpy.data.scenes.remove(scene)
        bpy.data.texts.remove(txt)
        if not sound.users:bpy.data.sounds.remove(sound)
    for node,image in maps.items():node.image=image
    for image in images.values():bpy.data.images.remove(image)
    print('Saved edition',dest,flush=True)
