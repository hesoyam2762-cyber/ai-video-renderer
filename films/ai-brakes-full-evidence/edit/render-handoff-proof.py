"""Render global frames 900..1059 only; approved intro is external and untouched."""
import importlib.util
import json
import sys
from pathlib import Path
import bpy

root=Path(__file__).resolve().parent
timed=json.loads((root/'ch01-beats.json').read_text())
b=timed['shots'][0]
assert (b['id'],b['start_frame'])==('01_statement_pair',900) and b['end_frame_exclusive']>=1060
seg=int(sys.argv[sys.argv.index('--')+1]);assert 1<=seg<=20
lo=900+(seg-1)*8
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.max_bounces=2;s.cycles.use_denoising=False
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.fps=30;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
s.view_settings.view_transform='Standard'
bpy.ops.object.camera_add(location=(0,0,18)); cam=bpy.context.object
cam.rotation_euler=(0,0,0);cam.data.type='ORTHO';cam.data.ortho_scale=16;s.camera=cam
spec=importlib.util.spec_from_file_location('motion',root/'chapter01-motion.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);choose=m.build('assets')
out=Path('frames').resolve();out.mkdir(exist_ok=True)
for f in range(lo,lo+8):
    assert choose('01_statement_pair',(f-900)/(b['end_frame_exclusive']-900-1))
    s.render.filepath=str(out/f'f{f:05d}.jpg')
    bpy.ops.render.render(write_still=True)
print('SUCCESS GLOBAL FRAMES',lo,lo+7)
