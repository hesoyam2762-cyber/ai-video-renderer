import bpy,sys
from pathlib import Path
folder=Path(sys.argv[sys.argv.index('--')+1]); start=int(sys.argv[sys.argv.index('--')+2]); stop=int(sys.argv[sys.argv.index('--')+3])
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=False
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=30
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=11
s.view_settings.view_transform='Standard'
s.frame_start=start+1;s.frame_end=stop+1
for i,typ in enumerate(('bg','fg'),1):
    names=sorted((folder/typ).glob('*.png'))
    assert len(names)==stop-start+1
    ed=s.sequence_editor_create()
    coll=getattr(ed,'strips',None) or ed.sequences
    strip=coll.new_image(typ,str(names[0]),channel=i,frame_start=start+1)
    for f in names[1:]: strip.elements.append(f.name)
    strip.frame_final_duration=len(names)
    strip.blend_type='ALPHA_OVER' if i==2 else 'REPLACE'
s.render.use_sequencer=True
s.render.filepath=str(folder/'render')+'/'
bpy.ops.render.render(animation=True)
