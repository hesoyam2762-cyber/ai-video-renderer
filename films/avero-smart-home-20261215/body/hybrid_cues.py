"""Original 2.5D explanatory scenes. DCC geometry check by default; render only on Actions."""
import bpy, math, sys, os, json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

args=sys.argv[sys.argv.index('--')+1:]
root=Path(__file__).parent
manifest=json.loads((root/'devices-hybrid-contract.json').read_text())
scene=next(s for s in manifest['scenes'] if s['asset']==args[0])
cue={i['label']:i['at'] for i in scene['cues']}
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=False
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.fps=30;s.view_settings.view_transform='AgX'
s.world.color=(.058,.061,.096)
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=11
font=bpy.data.fonts.load(os.environ['AVERO_STUDY_FONT'])
regular=bpy.data.fonts.load(os.environ['AVERO_STUDY_FONT_REG'])
P={'ink':'171625','lilac':'BDB1F4','cobalt':'3658EE','white':'F3F4F8','pine':'14342E',
   'mint':'A9E9CC','pink':'C92F65','paper':'F7F1E7','amber':'FFBC45','lime':'E1F05B',
   'aub':'2A132A','plum':'2C233A','ice':'A4E8F0','teal':'007D82'}
def rgb(k):
    z=P.get(k,k)
    def conv(x): return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
    return tuple(conv(int(z[i:i+2],16)/255) for i in (0,2,4))
def mat(k,lit=True):
    n=k+(' ceramic' if lit else ' solid ink')
    m=bpy.data.materials.get(n)
    if m: return m
    m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*rgb(k),1)
    nd=m.node_tree.nodes
    if lit:
        n=nd.get('Principled BSDF');n.inputs['Base Color'].default_value=(*rgb(k),1)
        n.inputs['Roughness'].default_value=.55
    else:
        nd.clear(); n=nd.new('ShaderNodeEmission');n.inputs[0].default_value=(*rgb(k),1)
        m.node_tree.links.new(n.outputs[0],nd.new('ShaderNodeOutputMaterial').inputs[0])
    return m
def shade(o,k):
    o.data.materials.append(mat(k))
    return o
def slab(name,center,dims,k,edge=.04):
    bpy.ops.mesh.primitive_cube_add(size=1,location=center)
    o=bpy.context.object;o.name=name;o.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if edge:
        b=o.modifiers.new('Deburr real edge','BEVEL');b.width=edge;b.segments=2
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return shade(o,k)
def sign(msg,at,size,k='white',reg=False):
    d=bpy.data.curves.new(msg,'FONT');d.body=msg;d.size=size;d.font=regular if reg else font
    o=bpy.data.objects.new(msg,d);s.collection.objects.link(o);o.location=at
    o.data.materials.append(mat(k,False));return o
def line(name,coords,k,thickness=.025):
    d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=thickness;d.resolution_u=1
    seg=d.splines.new('POLY');seg.points.add(len(coords)-1)
    for p,co in zip(seg.points,coords):p.co=(*co,1)
    o=bpy.data.objects.new(name,d);s.collection.objects.link(o);return shade(o,k)
def start_gate(o,f):
    # Discrete visibility: cannot leak claim before aligned narration starts.
    o.hide_render=True;o.keyframe_insert('hide_render',frame=f)
    o.hide_render=False;o.keyframe_insert('hide_render',frame=f+1)
def enter(o,word=None,frame=None,delta=(0,.36,0),length=12):
    f=cue[word] if word is not None else frame
    dest=o.location.copy()
    start_gate(o,f)
    o.location=dest+Vector(delta);o.keyframe_insert('location',frame=f+1)
    o.location=dest;o.keyframe_insert('location',frame=f+1+length)
def camera():
    bpy.ops.object.camera_add(location=(0,0,20));o=bpy.context.object
    o.data.type='ORTHO';o.data.ortho_scale=16;s.camera=o
def softlight(k,loc,power,size):
    d=bpy.data.lights.new('Soft box '+k,'AREA');d.color=rgb(k);d.energy=power;d.shape='DISK';d.size=size
    o=bpy.data.objects.new('Soft box '+k,d);s.collection.objects.link(o);o.location=loc
    o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
def room(key='ink',fill='lilac'):
    camera();slab('Ground ceramic',(0,0,-.96),(30,24,.4),key,.1)
    softlight('white',(-4.3,4,8),1200,7);softlight(fill,(6,-4,5),430,4)
def head(body,at=None,moment=None,col='white',size=.74):
    o=sign(body,at or (-7.15,3.16,1.30),size,col)
    if moment:enter(o,moment)
    return o

def plate(name,x,y,width,height,k='ink',z=-.20):
    return slab(name,(x,y,z),(width,height,.45),k,.095)
def obj_parent(name,objects):
    p=bpy.data.objects.new(name,None);s.collection.objects.link(p)
    for o in objects:o.parent=p
    return p
def title_panel(msg,xy,size,k,words=None):
    x,y=xy
    o=sign(msg,(x,y,.85),size,k)
    if words: enter(o,words)
    return o
def shiftcam(pos,scale,frame):
    o=s.camera;o.location=pos;o.data.ortho_scale=scale
    o.keyframe_insert('location',frame=frame+1);o.data.keyframe_insert('ortho_scale',frame=frame+1)
def reveal_path(name,coords,k,f,length):
    o=line(name,coords,k,.045)
    o.data.bevel_factor_end=0
    o.data.keyframe_insert('bevel_factor_end',frame=f+1)
    o.data.bevel_factor_end=1;o.data.keyframe_insert('bevel_factor_end',frame=f+1+length)
    return o

def cylinder(name,xy,r,h,k,z=.02):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=h,location=(*xy,z))
    p=bpy.context.object;p.name=name
    for f in p.data.polygons:f.use_smooth=True
    b=p.modifiers.new('Circular rim','BEVEL');b.width=min(.07,h*.2);b.segments=3
    return shade(p,k)
def brace(start,end,k,ground=.72):
    return line('Physical corner indexes',[(start[0],start[1],ground),(start[0],end[1],ground),(end[0],end[1],ground)],k,.037)
def reveal_kind(o,key):
    enter(o,key,delta=(0,.48,0),length=15)
def foot(msg,k='ink'):
    return sign(msg,(-7.09,-3.76,.81),.50,k,True)
# Blender VSE isn't used for these shots because the small visible annotations
# move in depth and shadow. The vetted real source, silent and frame-pinned,
# remains the full-frame primary carrier beneath the secondary geometry.
import textwrap

assert scene['kind'] in {'hybrid_live','hybrid_still'}
source=Path(args[1]).resolve();treatment=scene['treatment']
a=int(os.environ.get('AVERO_PART_FIRST',scene['start']))
b=int(os.environ.get('AVERO_PART_LAST',scene['stop']-1))
s.view_settings.view_transform='Standard'
s.render.image_settings.compression=20
s.world.color=(.09,.09,.11)
camera()
bg_img=bpy.data.images.load(str(source),check_existing=True)
assert bg_img.size[0]>0 and bg_img.size[1]>0,source
if scene['kind']=='hybrid_live':assert bg_img.source=='MOVIE'
bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,-1.02))
base=bpy.context.object;base.name='Full-frame cleared visual host';base.scale=(8,4.5,1)
m=bpy.data.materials.new('Primary footage / no sound')
m.use_nodes=True;nds=m.node_tree.nodes;nds.clear()
tex=nds.new('ShaderNodeTexImage');tex.image=bg_img
if bg_img.source=='MOVIE':
    tex.image_user.use_auto_refresh=True
    tex.image_user.frame_duration=b-a+1
    tex.image_user.frame_start=a+1
    tex.image_user.frame_offset=0
em=nds.new('ShaderNodeEmission');out=nds.new('ShaderNodeOutputMaterial')
m.node_tree.links.new(tex.outputs['Color'],em.inputs['Color'])
m.node_tree.links.new(em.outputs[0],out.inputs['Surface'])
base.data.materials.append(m)
softlight('white',(-4.3,4,8),1080,6);softlight('lilac',(6,-4,5),250,5)
# These boxes are localized to one 30% x 35% safe zone rather than replacing
# the primary visual. Choose sides manually per image and check phone preview.
x0,y0={
  'right':(2.07,1.31),'left':(-7.23,1.31),
  'upperleft':(-7.23,3.54),'lowerleft':(-7.23,-.81)
}[scene['anchor']]
styles={
 'withhold':('aub','ice','notice'), 'label':('pine','mint','tag'), 'copy':('ink','ice','double'),
 'sample':('pine','mint','series'), 'chain':('ink','ice','chain'), 'channel':('pine','lime','loop'),
 'measure':('cobalt','white','measure'), 'storage':('aub','ice','decision'),
 'dual':('ink','lime','double'), 'which':('pine','mint','chain'), 'scoped':('cobalt','white','subset'),
 'purpose':('ink','lime','double'), 'spatial':('cobalt','ice','type'), 'diary':('aub','ice','page'),
 'retain':('ink','ice','double'), 'controls':('pine','mint','decision'),
 'optional':('cobalt','white','decision'), 'retention':('aub','ice','clock'),
 'factors':('pine','lime','double'), 'reuse':('ink','amber','series'),
 'joke':('aub','amber','tag'), 'choice':('ink','ice','series'),
 'switch':('pine','lime','decision'), 'invite':('cobalt','white','tag'), 'outro':('ink','ice','decision'),
}
back,accent,shape=styles[treatment]
def row_text(msg,x,y,width=5.56,sz=.52,reg=False):
    arr=textwrap.wrap(msg,width=19 if sz>.47 else 24,break_long_words=False,break_on_hyphens=False)
    assert len(arr)<=3,msg
    nodes=[]
    for n,chunk in enumerate(arr):
        nodes.append(sign(chunk,(x,y-.53*n,.81),sz,'white',reg))
    return nodes
def level(name,pos,dims,col,edge=.035):
    return slab(name,pos,dims,col,edge)
def at_cue(nodes,f,delta=(0,.18,0),length=12):
    for o in nodes:enter(o,frame=f,delta=delta,length=length)
def timed_hide(o,f):
    o.hide_render=False;o.keyframe_insert('hide_render',frame=f)
    o.hide_render=True;o.keyframe_insert('hide_render',frame=f+1)
def opening_glyph(i,f):
    xx=x0+.42
    yy=y0-.23
    if shape in ('tag','notice','type'):
        g=brace_card=level('One localized depth anchor',(xx+.21,yy,.48),(.40,.26,.10),accent,.018)
        at_cue([g],f,delta=(.22,0,0))
    elif shape in ('series','measure'):
        for j in range(3 if shape=='series' else 1):
            o=level('Concrete separately revealed unit',(xx+.19+j*.31,yy,.48),(.26,.26,.13),accent,.018)
            at_cue([o],f+j*3,delta=(.0,.22,0))
    elif shape in ('double','chain','subset','loop','page'):
        xy=[(xx,yy,.56),(xx+.24,yy+.12,.56),(xx+.49,yy+.02,.56),(xx+.73,yy+.02,.56)]
        if shape=='loop':xy+=[(xx+.72,yy-.20,.56),(xx+.21,yy-.24,.56),(xx,yy,.56)]
        reveal_path('Editorial link '+str(i),xy,accent,f,14)
    elif shape in ('decision','clock'):
        plate('Short secondary state rail',xx+.41,yy,.71,.20,back,.14)
        dim=level('Named secondary state token '+str(i),(xx+.22,yy,.48),(.27,.27,.11),accent,.025)
        dim.keyframe_insert('location',frame=f+1)
        dim.location.x+=.42
        dim.keyframe_insert('location',frame=f+13)
# Single physically offset slab; tiny identifying source tag not a repeated intro.
plate('Local shallow overlay plane',x0+2.55,y0-1.13,5.63,3.04,back,.12)
cues=scene['cues']
for i,c in enumerate(cues):
    f=c['at']
    title=row_text(c['label'],x0+.2,y0-.71)
    at_cue(title,f,delta=(.24,0,.0),length=11)
    opening_glyph(i,f)
    if i+1<len(cues):
        for o in title:timed_hide(o,cues[i+1]['at'])
# This disclosure is not burned-in subtitles; it scopes any visual example.
short={
 'withhold':'Illustration / no private photos','label':'Illustration / not the test image',
 'copy':'Illustration / no private data','sample':'Routine example / not case footage',
 'chain':'Conceptual sample / not case hardware','channel':'Illustration / historical feature',
 'measure':'Manufacturer statement / example model','storage':'Conceptual setting only',
 'dual':'Conceptual comparison / source scoped','which':'Category example / not a tested brand',
 'scoped':'Generic camera / scoped Which? sample','purpose':'Appliance example',
 'spatial':'Generic household routine','diary':'Illustration / fictional record',
 'retain':'Illustration / not a real incident','controls':'Reconstruction / not a product menu',
 'optional':'Reconstruction / optional controls vary','retention':'Reconstruction / settings vary',
 'factors':'Conceptual example / no account data','reuse':'Conceptual analogy',
 'joke':'Deliberate illustration','choice':'Example / no personal data',
 'switch':'Conceptual analogy','invite':'Television example','outro':'Reconstruction / generic screen'}
if scene.get('scope'):
    msg=scene['scope']
    # Always present on the first frame; geometrically stable, separate from the timed claim.
    z=.97
    proof=sign(msg,(-7.31,-3.63,z),.46,'white')
    bpy.context.view_layer.update()
    xs=[co[0] for co in proof.bound_box]
    width=max(xs)-min(xs)+.46
    assert width<13.9,(msg,width)
    bar=slab('Permanent explicitly scoped source banner',(-7.31+width/2-.23,-3.49,.62),(width,.66,.13),'ink',.07)
    bar.data.materials.clear();bar.data.materials.append(mat('ink',False))
else:
    for n,ch in enumerate(textwrap.wrap(short[treatment],width=27,break_long_words=False)):
        sign(ch,(x0+.17,y0-2.07-.38*n,.83),.37,'lilac',True)
s.frame_set(b+1);bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type=='FONT':
        for co in o.bound_box:
            p=world_to_camera_view(s,s.camera,o.matrix_world@Vector(co))
            assert .016<p.x<.986 and .016<p.y<.986,(o.name,tuple(p))
print(scene['id'],'hybrid typed-cue and source checked',len(cues), source.name)
if len(args)>2:
    assert os.environ.get('GITHUB_ACTIONS')=='true','Video frames are rendered on GitHub only'
    first,last,dest=int(args[2]),int(args[3]),Path(args[4]).resolve()
    assert a<=first<=last<=b
    dest.mkdir(parents=True,exist_ok=True)
    for frame in range(first,last+1):
        p=dest/(f'f{frame:06}.png')
        if p.exists():continue
        s.frame_set(frame+1)
        s.render.filepath=str(p)+'.part'
        s.render.use_file_extension=False
        bpy.ops.render.render(write_still=True)
        Path(s.render.filepath).replace(p)
