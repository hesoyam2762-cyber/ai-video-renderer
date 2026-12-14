"""Original 2.5D explanatory scenes. DCC geometry check by default; render only on Actions."""
import bpy, math, sys, os, json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

args=sys.argv[sys.argv.index('--')+1:]
root=Path(__file__).parent
manifest=json.loads((root/'opening.json').read_text())
scene=next(s for s in manifest['scenes'] if s['asset']==args[0])
cue={i['text']:i['at'] for i in scene['cues']}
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
   'aub':'2A132A','ice':'A4E8F0','teal':'007D82'}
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

which='which'
if args[0]==which:
    room('paper')
    # A shallow folded setup screen stays closed until apps are named.
    slab('Ivory diary cover',(-2.51,-.08,-.24),(8.85,4.52,.5),'lilac',.105)
    slab('Dark spine crease',(-6.43,-.08,.04),(.16,4.15,.095),'ink',.015)
    enter(sign('2023',(-6.02,1.25,.25),1.22,'ink'),'2023',delta=(0,.35,0))
    enter(sign('Which?',(-6.02,-.52,.31),1.24,'ink'),'WHICH?',delta=(1.15,0,0))
    enter(sign('UK consumer investigation',(-5.96,-1.69,.31),.44,'ink',True),'WHICH?')
    phone=slab('Separate software layer',(4.42,-.01,-.16),(4.20,6.38,.54),'ink',.3)
    screen=slab('Matte screen inset',(4.42,-.01,.14),(3.93,6.04,.10),'cobalt',.24)
    for o in (phone,screen,sign('SMART DEVICE',(2.69,.24,.31),.48),sign('APPS',(2.70,-.92,.32),1.01,'lime')):
        enter(o,'SMART-DEVICE APPS',delta=(1.45,-.18,0),length=15)
elif args[0]=='permissions':
    room('pine','mint')
    # Mandatory item and other data fields physically diverge from one handset.
    slab('Phone handset separate from appliance',(-4.88,.07,-.16),(4.17,6.64,.52),'ink',.21)
    slab('Screen matte',(-4.88,.07,.17),(3.9,6.2,.09),'mint',.19)
    slab('Mandatory field inset',(-4.88,.30,.28),(3.72,1.16,.11),'pink',.065)
    sign('APP SETUP',(-6.52,2.24,.39),.52,'ink')
    sign('DATE OF BIRTH',(-6.51,.14,.42),.40)
    sign('Required in the test',(-6.50,-.94,.39),.41,'ink',True)
    sign('RECONSTRUCTION',(-6.60,-3.93,.55),.47)
    enter(sign('OTHER REQUESTS',(-.25,2.86,.52),.60),'OTHER REQUESTS')
    names=['NAME','EMAIL','PHONE NUMBER','PRECISE LOCATION','PHONE CONTACTS']
    for i,name in enumerate(names):
        y=1.84-i*1.04
        path=line(name+' trace',[(-2.89,.30,.26),(-1.69,.30,.26),(-.98,y,.26),(.14,y,.26)],'mint')
        leaf=slab('Request '+name,(3.41,y,-.15),(6.09,.73,.32),'mint',.038)
        txt=sign(name,(.71,y-.17,.24),.50,'ink')
        for o in [path,leaf,txt]:enter(o,name,delta=(-.51,0,0))
    enter(sign('App setup, not the drum',(.63,-3.83,.56),.48,'white',True),'APP SETUP, NOT THE DRUM')
elif args[0]=='house':
    room('aub','ice')
    head('WHAT DO THEY KNOW?',(-6.98,3.27,.23),'WHAT DO THEY KNOW?',size=.74)
    # A cutaway with staggered structural floors: loft, door, living, low floor.
    for i,(x,y) in enumerate([(-2.13,1.05),(2.14,1.05),(-2.13,-1.51),(2.14,-1.51)]):
        base=slab('Architectural bay floor',(x,y,-.63),(4.07,2.31,.45),'lilac',.065)
        back=slab('Back wall',(x,y+.9,.33),(4.06,.12,1.69),'cobalt',.025)
        prop=slab(['Entry slab','Screen casing','Counter plan','Floor dock'][i],(x+.23,y,.04),(1.6,.68,.38),['amber','ink','paper','teal'][i],.10)
        for o in (base,back,prop):enter(o,frame=scene['start']+i*7,delta=(0,-.64,-.10),length=15)
    rafters=line('Cutaway roof',[(-4.4,2.24,.49),(0,3.15,.49),(4.4,2.24,.49)],'ice',.032)
    enter(rafters,frame=scene['start']+2,delta=(0,-.25,0))
elif args[0]=='camera':
    room('pine','mint')
    # Scene contains a stylized visible diagram only, no personal interior image.
    slab('Interior floor',(1.0,-.44,-.58),(8.47,5.28,.45),'mint',.14)
    slab('Interior rear wall',(1.0,1.83,-.06),(8.45,.49,1.04),'paper',.058)
    slab('Boundary wall',(5.02,-.23,-.03),(.44,3.80,1.04),'paper',.05)
    slab('Lens camera housing',(-3.75,.01,.16),(2.04,1.21,.56),'ink',.20)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=.41,location=(-3.20,.04,.48));shade(bpy.context.object,'ice')
    a=(-3.16,0,.49);b=(4.61,1.35,.49);c=(4.61,-2.16,.49)
    for o in (line('Upper field limit',[a,b],'teal',.042),line('Lower field limit',[a,c],'teal',.042),line('Look direction',[a,(4.61,-.41,.49)],'teal',.027)):
        enter(o,'INDOOR CAMERA',delta=(-1.6,0,0),length=18)
    head('FTC SETTLEMENT',(-7.09,3.16,.40),'FTC SETTLEMENT',size=.64)
    sign('RECONSTRUCTION / NO CUSTOMER FOOTAGE',(-7.13,-3.83,.40),.44)
elif args[0]=='five':
    room('paper')
    head('5 PRIVACY CHECKS',(-7.08,3.05,.46),'5 PRIVACY CHECKS','ink')
    for i in range(5):
        x=-5.79+i*2.85
        cell=slab('Working counter '+str(i+1),(x,-.15,-.21),(2.55,2.21,.63),
           'cobalt' if i==0 else 'lilac',.11)
        mark=sign(f'{i+1:02}',(x-.78,-.60,.31),.90,'white' if i==0 else 'ink')
        for o in (cell,mark):enter(o,frame=cue['5 PRIVACY CHECKS']+i*6,delta=(0,-.86,0),length=9)
    enter(sign('ABOUT 10 MINUTES',(-7.08,-3.16,.46),.62,'ink'),'ABOUT 10 MINUTES')
elif args[0]=='scope':
    room('aub','ice')
    slab('One wall of the factual method',(-.06,.13,-.26),(13.98,5.16,.31),'ink',.10)
    for i,(h,k,l) in enumerate([('ALLEGATION','amber','What the complaint claims'),('COMPANY RESPONSE','ice','The position the company gave')]):
        y=1.17-i*2.01
        backing=slab(h+' edge',(-.06,y-.02,.34),(13.46,1.58,.65),'aub',.075)
        pin=slab(h+' separate index',(-6.54,y,.71),(.13,1.32,.08),k,.012)
        for o in (backing,pin,sign(h,(-6.17,y-.14,.78),.63,k),sign(l,(.9,y-.12,.78),.40,'white',True)):
            enter(o,h,delta=(2.3 if i else -2.3,0,0))
elif args[0]=='ico':
    room('paper')
    slab('Underlay survey case study',(-.11,-.03,-.22),(13.44,6.0,.62),'cobalt',.12)
    head('UK ICO RESEARCH',(-6.12,1.28,.41),'UK ICO RESEARCH','white',.84)
    enter(sign('JUNE 2026  /  2,080 ADULTS',(-6.11,-.18,.41),.58),'JUNE 2026  /  2,080 ADULTS')
    sign('Smart device ownership and data use',(-6.10,-1.48,.41),.48,'white',True)
elif args[0]=='survey':
    room('paper')
    slab('Ink on source tab',(-3.06,3.56,-.32),(8.51,.82,.59),'ink',.055)
    sign('UK ICO  /  JUNE 2026  /  n=2,080',(-7.08,3.42,.09),.47,'white',True)
    for y,k,name,num,col in [(1.26,97,'Own a smart device','97%','cobalt'),(-1.34,14,'Clearly understand data use','14%','pink')]:
        moment=cue[num]
        enter(sign(name,(-6.95,y+.62,.54),.59,'ink'),num,length=10,delta=(0,.18,0))
        enter(sign(num,(4.16,y-.31,.58),1.42,'ink'),num,length=10,delta=(0,.28,0))
        for i in range(10):
            x=-7.02+1.062*i
            ratio=max(0,min(10,k-10*i))/10
            slab(name+' unfilled interval',(x+.475,y-.24,-.24),(.97,.82,.55),'lilac',.042)
            if ratio:
                fill=.97*ratio
                o=slab(name+' measured interval',(x+fill/2,y-.24,.08),(fill,.82,.36),col,.034)
                # Scale along the cell left edge, never change the sample's axis or endpoint.
                for v in o.data.vertices:v.co.x+=fill/2
                o.location.x-=fill/2
                start_gate(o,moment)
                o.scale.x=.0001;o.keyframe_insert('scale',frame=moment+1+round(i*30/k*5))
                o.scale.x=1;o.keyframe_insert('scale',frame=moment+15+round(i*30/k*5))
    slab('Separate response label rail',(-1.96,-3.63,-.35),(10.58,.87,.60),'ink',.07)
    sign('Same 0–100 scale / separate responses',(-7.01,-3.78,.09),.46,'white',True)
else: raise SystemExit('Not a motion scene')
s.frame_set(scene['stop'])
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type=='FONT':
        for co in o.bound_box:
            p=world_to_camera_view(s,s.camera,o.matrix_world@Vector(co))
            assert .025<p.x<.978 and .025<p.y<.978,(o.name,tuple(p))
print(args[0],'geometry checked;',sum(o.type=='FONT' for o in bpy.data.objects),'text objects;',
  len(cue),'aligned required cues')
if len(args)>1:
    assert os.environ.get('GITHUB_ACTIONS')=='true','Video frames are rendered on GitHub only'
    first,last,dest=int(args[1]),int(args[2]),Path(args[3]).resolve()
    assert scene['start']<=first<=last<scene['stop']
    dest.mkdir(parents=True,exist_ok=True)
    # frame 1 in Blender = absolute frame 0; last frames survive via periodic uploader.
    for frame in range(first,last+1):
        p=dest/(f'f{frame:06}.png')
        if p.exists():continue
        s.frame_set(frame+1)
        s.render.filepath=str(p)+'.part'
        s.render.use_file_extension=False
        bpy.ops.render.render(write_still=True)
        Path(s.render.filepath).replace(p)
