"""Common Blender driver; twenty integer-exact ranges, no local delivery substitution.
Use 'validate' to build/evaluate boards without output frames. Hosted jobs may use 'render'.
"""
import bisect
import importlib.util
import json
import os
import sys
from pathlib import Path
import bpy

root=Path(__file__).resolve().parent
def read(name):return json.loads((root/name).read_text())
def load(name):
    sp=importlib.util.spec_from_file_location(name,root/(name+'.py'))
    m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
argv=sys.argv[sys.argv.index('--')+1:]
assert len(argv)==5,'validate|render / chapter01|all / assets / prepared footage JSON / shard'
mode,edition,assets,foot_path,shard=argv
assert mode in ('validate','render') and edition in ('chapter01','all')
assert 1<=int(shard)<=20
assets=Path(assets).resolve()
pack=read('timed-edit-all.json')
frames=pack['scenes']
if edition=='chapter01': frames=[x for x in frames if 900<=x['start_frame']<6276]
else: frames=[x for x in frames if x['start_frame']>=900]
lo,hi=frames[0]['start_frame'],frames[-1]['end_frame_exclusive']
assert lo==900
if edition=='chapter01': assert hi==6276 and len(frames)==30
else: assert hi==28533 and len(frames)==119
timecodes={x['id']:x for x in frames}
st=[x['start_frame'] for x in frames]
fs=json.loads(Path(foot_path).read_text())
placements=[x for x in fs['placements'] if x['id'] in timecodes]
moving={}
for x in placements:
    shot=timecodes[x['id']]
    offset=int(x.get('start_offset_frames',0));begin=shot['start_frame']+offset
    end=begin+int(x.get('duration_frames',shot['end_frame_exclusive']-begin))
    assert shot['start_frame']<=begin<end<=shot['end_frame_exclusive'],x['id']
    moving[x['id']]=(begin,end)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.max_bounces=2;s.cycles.use_denoising=False
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.fps=30;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
s.view_settings.view_transform='Standard'
bpy.ops.object.camera_add(location=(0,0,18)); cam=bpy.context.object
cam.rotation_euler=(0,0,0);cam.data.type='ORTHO';cam.data.ortho_scale=16;s.camera=cam
tone,style=load('chapter01-motion').build(assets,return_style=True)
evidence=load('chapter01-evidence-motion').build(assets,style)
draw_footage=load('footage-motion').build(assets,style,placements,timecodes)
selectors=[tone,evidence]
closing=None
if edition=='all':
    federal=load('federal-motion-insert').build(assets,style)
    selectors.append(load('chapter02-motion').build(assets,style,federal))
    selectors.append(load('chapter03-motion').build(assets,style))
    selectors.append(load('chapter04-evidence-motion').build(assets,style))
    selectors.append(load('chapter05-characters-motion').build(assets,style))
    selectors.append(load('chapter06-bridges-motion').build(assets,style))
    start=timecodes['117_follow_up']['start_frame']; stop=timecodes['118_end']['end_frame_exclusive']
    closing=load('closing-two-cases').build(assets,style,(start,stop),fs['counts']['phone-946147'])
def choose(key,amount):
    if closing is not None and closing(key,s.frame_current-1):
        for select in selectors:select('',amount)
        draw_footage('',amount)
        return
    f=s.frame_current-1
    if key in moving and moving[key][0]<=f<moving[key][1]:
        for select in selectors:select('',amount)
        assert draw_footage(key,amount),key
    else:
        draw_footage('',amount)
        found=sum(select(key,amount) is True for select in selectors)
        if found!=1: raise ValueError(f'Exact authored composition required: {key!r}, found {found}')
for x in frames:
    first=x['start_frame']
    # Select both extremes and the middle to catch missing sources and endpoints without writing video.
    testframes={first,first+(x['end_frame_exclusive']-first)//2,x['end_frame_exclusive']-1}
    if x['id'] in moving:
        h,j=moving[x['id']];testframes.update((h,j-1))
        if h>first: testframes.add(h-1)
        if j<x['end_frame_exclusive']:testframes.add(j)
    for frame in sorted(testframes):
        s.frame_set(frame+1);choose(x['id'],(frame-first)/max(1,x['end_frame_exclusive']-first-1))
if mode=='validate':
    print('SCENES WITH EXACT GATES',len(frames),'BODY FRAMES',hi-lo,'MOVING PLATES',len(placements));sys.exit(0)
idx=int(shard)-1
window=os.getenv('AVERO_PATCH_WINDOW')
if window:
    p0,p1=map(int,window.split(':'))
    assert lo<=p0<p1<=hi and p1-p0>=20
    lo,hi=p0,p1
r0=lo+(hi-lo)*idx//20;r1=lo+(hi-lo)*(idx+1)//20
assert r0<r1
out=Path('frames').resolve();out.mkdir(exist_ok=True)
for f in range(r0,r1):
    x=frames[bisect.bisect_right(st,f)-1]
    p=(f-x['start_frame'])/max(1,x['end_frame_exclusive']-1-x['start_frame'])
    s.frame_set(f+1);choose(x['id'],p)
    s.render.filepath=str(out/f'f{f:05d}.jpg')
    bpy.ops.render.render(write_still=True)
    if f%30==0:print('PERSHOT_PROGRESS',f,x['id'],flush=True)
(out/'coverage.json').write_text(json.dumps({'shard':int(shard),'start':r0,'end_exclusive':r1,'count':r1-r0})+'\n')
