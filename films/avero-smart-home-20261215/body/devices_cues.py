"""Original 2.5D explanatory scenes. DCC geometry check by default; render only on Actions."""
import bpy, math, sys, os, json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

args=sys.argv[sys.argv.index('--')+1:]
root=Path(__file__).parent
manifest={'scenes':json.loads((root/'roomba-echo.json').read_text())['scenes']+json.loads((root/'finale.json').read_text())['scenes']}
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
key=args[0]
if key=='trial-image-departs':
    room('paper')
    # No semblance of real trial hardware or footage. A model shows the data boundary only.
    slab('Empty baseboard behind sock',(-2.87,1.67,-.39),(8.48,.24,.84),'lilac',.07)
    cylinder('Illustrative test robot outer shell',(-3.76,-.07),2.02,.52,'pine',.06)
    cylinder('Illustrative sensor cap',(-3.76,.67),.36,.17,'mint',.40)
    slab('Sensor slot',(-2.08,-.05,.34),(.55,.18,.11),'mint',.033)
    # First reveal shows a neutral "thumbnail", not supposed evidence. The
    # intermediate contractor role is disclosed in its own later shot.
    card=plate('Neutral illustrated test image',-.88,.05,2.52,1.88,'white',.24)
    floor=slab('Thumbnail wall',(-.88,-.15,.54),(2.24,1.20,.06),'lilac',.022)
    line('Floor seam',[(-1.91,-.21,.68),(.15,-.21,.68)],'teal',.02)
    line('Recognizable harmless sock',[(-1.52,-.12,.69),(-1.29,-.40,.69),(-.42,-.45,.69),(-.30,-.27,.69),(-.71,-.07,.69),(-.92,.28,.69)],'pine',.071)
    title_panel('DEVELOPMENT UNITS',(-7.11,3.01),.65,'ink','DEVELOPMENT UNITS')
    title_panel('TEST IMAGE',(-1.91,-1.34),.51,'ink','DEVELOPMENT UNITS')
    reveal_path('Camera direction not an actual capture', [(-2.06,-.07,.46),(-1.96,-.07,.46)],'teal',cue['DEVELOPMENT UNITS'],16)
    group=plate('Separate online-group destination',4.55,.18,4.49,3.64,'lilac',.14)
    enter(group,'PRIVATE ONLINE GROUPS',delta=(1.03,0,0))
    title_panel('PRIVATE ONLINE',(2.77,1.30),.55,'ink','PRIVATE ONLINE GROUPS')
    title_panel('GROUPS',(2.81,.61),.56,'ink','PRIVATE ONLINE GROUPS')
    when=cue['PRIVATE ONLINE GROUPS']
    reveal_path('A visible copy, not the physical device',[(.49,.02,.71),(1.78,.02,.71),(2.47,-.66,.71),(3.24,-.66,.71)],'teal',when,12)
    arrow=line('Destination arrow',[(2.92,-.51,.71),(3.24,-.66,.71),(2.92,-.82,.71)],'teal',.032)
    enter(arrow,frame=when+12,delta=(-.07,0,0))
    copy=plate('Copy of the neutral image',4.70,-.70,2.24,1.27,'white',.39)
    enter(copy,frame=when+8,delta=(-2.62,0,0),length=14)
    title_panel('COPY',(3.91,-.87),.47,'ink','PRIVATE ONLINE GROUPS')
    foot('Illustration / no leaked photographs')
elif key=='labeling-sock-workflow':
    room('aub','ice')
    frame=plate('Floor photo prop with no private content',-.81,-.32,10.76,5.51,'pine',.12)
    for i in range(5):line('Separate floorboard '+str(i),[(-5.96,-2.61+i*.99,.43),(4.33,-2.61+i*.99,.43)],'teal',.013)
    fabric=[(-1.24,-.77,.52),(-.97,-1.13,.52),(.04,-1.14,.52),(.35,-.65,.52),(.14,.02,.52),(-.55,-.03,.52)]
    line('Original illustration object',fabric,'pink',.20)
    title_panel('EXTERNAL CONTRACTOR',(-6.87,3.1),.68,'white','EXTERNAL CONTRACTOR')
    title_panel('LABELING',(4.01,2.25),.57,'ice','LABELING')
    enter(brace((-1.71,.35),(-.92,1.00),'ice'),'SOCK',delta=(0,.12,0))
    title_panel('SOCK',(-1.53,1.44),.56,'ice','SOCK')
    foot('Illustration / no private images','white')
elif key=='copy-leaves-chain':
    room('paper','mint')
    # Two distinct elevations: the source remains; only an illustrated copy moves.
    base=plate('Physical review bench',-.05,-.21,13.33,4.40,'lilac',-.20)
    original=plate('Original stays',-3.54,.40,4.18,2.92,'pine',.17)
    copy=plate('Copy on different plane',-3.54,.40,4.18,2.92,'mint',.43)
    copy.keyframe_insert('location',frame=cue['SOME WORKERS SHARED IMAGES']+1)
    copy.location=(3.42,-.45,.49);copy.keyframe_insert('location',frame=cue['SOME WORKERS SHARED IMAGES']+23)
    sign('ORIGINAL',(-5.18,1.03,.83),.54)
    title_panel('COPY / SHARED',(.88,.02),.62,'ink','SOME WORKERS SHARED IMAGES')
    title_panel('REACHED REPORTERS',(.94,-2.12),.51,'ink','REACHED REPORTERS')
    foot('Illustration / no private images')
elif key=='old-local-loop':
    room('pine','mint')
    cylinder('Unbranded cloth test speaker',(1.37,.12),2.12,.87,'ink',.07)
    cylinder('Shallow pale upper membrane',(1.37,.12),1.87,.15,'lilac',.59)
    for j in range(24):
        ang=math.tau*j/24
        cylinder('Speaker cloth pore',(1.37+1.38*math.cos(ang),.12+1.38*math.sin(ang)),.05,.025,'teal',.69)
    reveal_path('Local processing loop',[(.61,.14,.81),(.10,.51,.81),(.44,1.11,.81),(1.24,1.39,.81),
     (2.03,1.00,.81),(2.10,.19,.81),(1.33,-.18,.81),(.61,.14,.81)],'lime',cue['ON-DEVICE PROCESSING'],20)
    title_panel('ON-DEVICE',(-6.99,2.53),.74,'white','ON-DEVICE PROCESSING')
    title_panel('PROCESSING',(-6.99,1.48),.74,'white','ON-DEVICE PROCESSING')
    title_panel('3 COMPATIBLE MODELS',(-6.99,-1.21),.55,'mint','3 COMPATIBLE MODELS')
    title_panel('U.S. CUSTOMERS / ENGLISH',(-6.99,-2.35),.47,'white','U.S. CUSTOMERS USING ENGLISH')
    foot('Former Echo feature / unbranded illustration','white')
elif key=='retain-not-process':
    room('aub','ice')
    plate('Cloud processing path in section',-.13,1.71,12.58,1.44,'cobalt',.01)
    sign('CLOUD PROCESSING',(-6.05,1.57,.52),.63,'white')
    plate('Different surface for stored copy',-.14,-1.53,12.59,1.67,'ink',.06)
    d=slab('One storage choice blocker',(-.48,-1.51,.59),(.38,1.62,.50),'mint',.045)
    d.keyframe_insert('location',frame=cue['DO NOT SAVE']+1)
    d.location.y=-2.25;d.keyframe_insert('location',frame=cue['DO NOT SAVE']+18)
    chip=slab('Potential saved voice recording',(3.80,-1.44,.37),(3.25,.78,.28),'lilac',.055)
    chip.hide_render=False;chip.keyframe_insert('hide_render',frame=cue['DELETED AFTER PROCESSING'])
    chip.hide_render=True;chip.keyframe_insert('hide_render',frame=cue['DELETED AFTER PROCESSING']+1)
    title_panel('STORAGE CHOICE',(-6.06,-1.56),.60,'white','STILL A STORAGE CHOICE')
    title_panel('DO NOT SAVE',(1.25,-.68),.54,'ice','DO NOT SAVE')
    title_panel('DELETED AFTER PROCESSING',(.64,-2.85),.48,'white','DELETED AFTER PROCESSING')
    foot('Conceptual illustration / Amazon’s description','white')
elif key=='combine-day-pattern':
    room('paper','lilac')
    t=cue['TOGETHER']
    palette=['teal','teal','teal','teal','teal']
    for i,(n,height) in enumerate(zip(['Thermostat','Lamp','TV','Doorbell','Speaker'],[1.46,2.02,1.45,2.21,1.65])):
        x=-5.85+i*2.85
        pl=slab('One anonymized device signal',(x,height,-.04),(2.57,1.08,.40),palette[i],.069)
        p=sign(n,(x-1.10,height-.14,.36),.45,'white')
        xx=[-5.06,-4.59,-1.11,2.05,3.74][i]
        reveal_path('Hypothetical chart contribution '+n,[(x,height-.55,.56),(x,.19,.56),(xx,-.43,.56),(xx,-1.29,.56)],'teal',t+i*6,20)
    slab('Separate fictional time-axis plate',(0,-2.14,-.16),(14.05,2.48,.26),'lilac',.08)
    reveal_path('One hypothetical day',[(-6.60,-1.29,.54),(6.54,-1.29,.54)],'cobalt',t,23)
    for txt,x in [('06:00',-6.57),('09:00',-3.63),('12:00',-.56),('15:00',2.52),('18:00',5.49)]:
        line('Illustrative clock tick',[(x,-1.31,.57),(x,-1.48,.57)],'ink',.023)
        sign(txt,(x,-1.94,.58),.41,'ink',True)
    for k,x in [('WAKES UP',-6.12),('LEAVES',-2.70),('VISITORS',2.46)]:
        title_panel(k,(x,-2.91),.49,'ink',k)
    sign('POSSIBLE DAILY PATTERN',(-7.01,3.11,.72),.71,'ink')
    foot('Fictional times / not household records')
elif key=='fix-separate-controls':
    room('pine','mint')
    plate('Separated privacy control tracks',0,1.42,13.2,1.60,'mint')
    plate('Separate streaming module',0,-1.35,13.2,1.80,'teal')
    sign('VIEWING RECOGNITION',(-6.08,1.22,.56),.66,'ink')
    sign('STREAMING APPS',(-6.08,-1.47,.56),.68,'white')
    for y,pal in [(1.44,'pine'),(-1.33,'pine')]:
        plate('Switch recess',4.71,y,2.16,.85,pal,.13)
    for up in (True,False):
        y=1.44 if up else -1.33
        c=cylinder('Illustrative movable switch',(5.24,y),.34,.22,'lime' if up else 'mint',.48)
        if up:
            c.keyframe_insert('location',frame=cue['TURN OFF UNWANTED SETTINGS']+1)
            c.location.x=4.14;c.keyframe_insert('location',frame=cue['TURN OFF UNWANTED SETTINGS']+18)
    title_panel('NAMES VARY BY BRAND',(-6.9,3.12),.67,'white','NAMES VARY BY BRAND')
    foot('Reconstruction / not a brand interface','white')
elif key=='final-small-trades':
    room('paper','lilac')
    plate('Conceptual home boundary',-.69,.04,12.68,4.29,'lilac',-.21)
    slab('The dividing frame',(0,.04,.47),(.19,4.99,.61),'cobalt',.046)
    for i in range(4):
        y=1.35-i*.88
        card=slab('A small optional choice',(-3.87,y,.33),(3.10,.61,.20),'white',.045)
        f=cue['ONE SETUP SCREEN AT A TIME']+i*7
        card.keyframe_insert('location',frame=f+1)
        card.location.x=2.75;card.keyframe_insert('location',frame=f+15)
    title_panel('ONE SETUP SCREEN AT A TIME',(-6.97,3.11),.64,'ink','ONE SETUP SCREEN AT A TIME')
    title_panel('A LITTLE PRIVACY',(-6.09,-3.10),.55,'ink','A LITTLE PRIVACY')
    title_panel('FOR CONVENIENCE',(1.42,-3.10),.53,'ink','FOR CONVENIENCE')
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
if len(args)>1 and args[1]=='--still':
    assert os.environ.get('GITHUB_ACTIONS')=='true','Color frames are rendered on GitHub only'
    s.frame_set(scene['stop']-7)
    s.render.filepath=str(Path(args[2]).resolve())
    bpy.ops.render.render(write_still=True)
elif len(args)>1:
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
