"""Frame-exact Blender sequencer for prepared real footage and stills."""
import bpy, json, os, sys
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
root=Path(__file__).parent
manifest=json.loads((root/'texas-ring-picture-contract.json').read_text())
scene=next(p for p in manifest['scenes'] if p['id']==args[0])
assert scene['kind'] in {'still','live'}
media=Path(args[1]).resolve()
s=bpy.context.scene
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.fps=30;s.view_settings.view_transform='Standard'
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=11
ed=s.sequence_editor_create()
coll=getattr(ed,'strips',None)
if coll is None:coll=ed.sequences
a,b=scene['start']+1,scene['stop']+1
if 'AVERO_PART_FIRST' in os.environ:
    a=int(os.environ['AVERO_PART_FIRST'])+1
    b=int(os.environ['AVERO_PART_LAST'])+2
if scene['kind']=='still':
    clip=coll.new_image(name=scene['asset'],filepath=str(media),channel=1,frame_start=a)
    clip.frame_final_end=b
else:
    clip=coll.new_movie(name=scene['asset'],filepath=str(media),channel=1,frame_start=a)
    assert clip.frame_final_duration>=b-a, (len(args),clip.frame_final_duration,b-a)
    clip.frame_final_end=b
font=bpy.data.fonts.load(os.environ['AVERO_STUDY_FONT'])
# On reviewed stills, keep attribution and scope lines clear of the timed caption.
caption_y=.12
if scene['kind']=='still':
    if scene['id'] in {'txr-18','txr-27'}:caption_y=.932
    elif scene['id'] in {'txr-05','txr-07','txr-12','txr-20','txr-25','txr-32','txr-35','txr-38'}:caption_y=.212
coords={'lowerleft':(.057,caption_y,'LEFT',53)}
for n,i in enumerate(scene['cues']):
    i['text']=i['label']
    slot='lowerleft'
    assert slot in coords,i
    x,y,al,size=coords[slot]
    if i['at']>=b-1:continue
    till=min(b,scene['cues'][n+1]['at']+1) if n+1<len(scene['cues']) else b
    if till<=a:continue
    txt=coll.new_effect(name=i['text'],type='TEXT',channel=2+n,frame_start=max(a,i['at']+1),frame_end=till)
    txt.text=i['text'];txt.font=font;txt.font_size=size;txt.location=(x,y);txt.align_x=al
    txt.color=(.96,.97,1.,1.)
    txt.use_box=True;txt.box_color=(.026,.018,.036,.89);txt.box_margin=.018
    txt.use_shadow=False
if scene['kind']=='live' and scene.get('display'):
    label=coll.new_effect(name='Editorial source disclosure',type='TEXT',channel=9,frame_start=a,frame_end=b)
    label.text=scene['display'];label.font=font;label.font_size=42;label.location=(.05,.94);label.align_x='LEFT'
    label.color=(.96,.97,1.,1.);label.use_box=True;label.box_color=(.026,.018,.036,.89);label.box_margin=.018
print(scene['id'],'Blender media strip checked',clip.frame_final_duration,'frames')
if len(args)>2:
    assert os.environ.get('GITHUB_ACTIONS')=='true','Video frames are rendered on GitHub only'
    first,last,dest=int(args[2]),int(args[3]),Path(args[4]).resolve()
    assert a-1<=first<=last<b-1
    dest.mkdir(parents=True,exist_ok=True)
    for frame in range(first,last+1):
        p=dest/(f'f{frame:06}.png')
        if p.exists():continue
        s.frame_set(frame+1)
        s.render.filepath=str(p)+'.part'
        s.render.use_file_extension=False
        bpy.ops.render.render(write_still=True)
        Path(s.render.filepath).replace(p)
