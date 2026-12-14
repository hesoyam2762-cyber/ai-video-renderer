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
elif key=='missing-private-image':
    room('aub','ice')
    # No figures, no private image; deliberate evidence withholding, not mock leaked footage.
    plate('Empty illustrative thumbnail frame',0,.32,10.8,5.87,'ink',.07)
    for x,y in [(-4.83,2.77),(4.15,2.77),(-4.83,-2.16),(4.15,-2.16)]:
        line('File corner opening',[(x,y,.54),(x+.46,y,.54),(x+.46,y-.42,.54)],'ice',.023)
    title_panel('PRIVATE PHOTOS',(-4.09,.75),.99,'white','PRIVATE PHOTOS NOT SHOWN')
    title_panel('NOT SHOWN',(-3.52,-.65),1.01,'ice','PRIVATE PHOTOS NOT SHOWN')
elif key=='data-physical-drum':
    room('paper')
    plate('Synthetic sample inlet',-3.93,.77,5.04,3.54,'lilac',-.01)
    plate('Model training example housing',3.13,.77,5.31,4.42,'teal',.01)
    for i in range(7):
        a=slab('One illustrated data swatch',(-5.65+i*.62,.58,.47),(0.52,1.14,.20),'cobalt' if i%2 else 'mint',.052)
        f=cue['TRAINING DATA']+i*4
        a.keyframe_insert('location',frame=f+1)
        a.location.x+=6.12; a.location.z=.83;a.keyframe_insert('location',frame=f+27)
    title_panel('TRAINING DATA',(-6.97,3.16),.69,'ink','TRAINING DATA')
    title_panel('HUMAN CONTEXT',(-6.87,-2.99),.63,'ink','HUMAN CONTEXT')
    foot('Conceptual illustration / no private media')
elif key=='looked-at-copy':
    room('aub','ice')
    plate('Authorized working surface',-3.03,.22,6.51,4.21,'pine',.03)
    plate('A visibly separate location',4.38,.22,4.94,4.21,'ink',.08)
    copy=plate('Synthetic image placeholder',-3.0,.62,3.31,2.03,'lilac',.50)
    f=cue['A PHOTO NOT MEANT FOR THEM']
    copy.keyframe_insert('location',frame=f+1);copy.location.x=4.48;copy.keyframe_insert('location',frame=f+19)
    title_panel('SUPPLY CHAIN',(-6.90,3.02),.72,'white','SUPPLY CHAIN')
    title_panel('COPY OUTSIDE INTENDED USE',(-6.87,-3.39),.52,'ice','A PHOTO NOT MEANT FOR THEM')
elif key=='house-to-server-view':
    room('paper','teal')
    for i,(tag,col) in enumerate([('MAKER','cobalt'),('SERVER','teal'),('OUTSIDE CHAIN','pink')]):
        x=-4.53+i*4.54
        o=slab('A different part of the depicted relationship',(x,.21,-.19),(4.03,4.01,.57),col,.13)
        enter(o,tag,delta=(0,.34,0),length=12)
        title_panel(tag,(x-1.74,.07),.51,'white',tag)
    title_panel('NOT JUST THE DEVICE',(-6.95,3.21),.68,'ink','MAKER')
    foot('Conceptual supplier roles / no company infrastructure pictured')
elif key=='small-use-cloud':
    room('pine','mint')
    plate('Measured use claim separate from argument',-3.58,.53,6.38,4.02,'ink',.10)
    plate('Separate cloud role',3.57,.54,6.12,3.38,'teal',.06)
    tag='FEWER THAN 0.03% USED IT, AMAZON SAID'
    title_panel('<0.03%',(-6.57,.44),1.19,'mint',tag)
    title_panel('USAGE / AMAZON SAID',(-6.56,-.88),.51,'white',tag)
    title_panel('CLOUD PROCESSING',(.88,.31),.63,'white','CLOUD PROCESSING')
    title_panel('FORMER ECHO SETTING',(-7.02,3.15),.62,'white',tag)
    foot('Company explanation / March 2025','white')
elif key=='cloud-choice-two-views':
    room('paper','lilac')
    plate('Cloud advantages are real but separate',-3.41,.63,6.51,4.06,'teal',.02)
    plate('Remaining choice goes on own surface',3.61,.14,6.16,4.77,'cobalt',-.13)
    for n,(tag,x,y) in enumerate([('MORE CAPABILITY',-6.49,1.27),('MORE CLOUD',-6.41,-.16),('FEWER CHOICES',.86,.02)]):
        title_panel(tag,(x,y),.66,'white',tag)
    sign('TWO THINGS CAN BE TRUE',(-6.85,3.15,.66),.68,'ink')
    foot('Interpretation / not a measured pairing')
elif key=='data-geography-uk-china':
    from mathutils.geometry import tessellate_polygon
    room('paper','lilac')
    data=json.loads((root/'uk-china-110m.json').read_text())
    for name in ('GBR','CHN'):
        polys=data['regions'][name]
        xx=[p[0] for ring in polys for p in ring];yy=[p[1] for ring in polys for p in ring]
        midx=(max(xx)+min(xx))/2;midy=(max(yy)+min(yy))/2
        scale= .46 if name=='GBR' else .155
        xc=-3.9 if name=='GBR' else 3.8
        color='teal' if name=='GBR' else 'cobalt'
        for i,ring in enumerate(polys):
            v=[Vector(((x-midx)*scale+xc,(y-midy)*scale+.46,0)) for x,y in ring]
            ix={tuple(p):i for i,p in enumerate(v)}
            faces=[tuple(j if isinstance(j,int) else ix[tuple(j)] for j in face) for face in tessellate_polygon([v])]
            m=bpy.data.meshes.new(name+' official boundary');m.from_pydata(v,[],faces);m.update()
            o=bpy.data.objects.new(name+str(i),m);s.collection.objects.link(o);o.data.materials.append(mat(color))
            so=o.modifiers.new('Thin map relief','SOLIDIFY');so.thickness=.045
        sign('UK TEST' if name=='GBR' else 'CHINA',(-5.3 if name=='GBR' else 2.19,2.95,.59),.64,'ink')
    title_panel('TWO TESTED BRANDS',(-6.88,-1.89),.61,'ink','TWO TESTED BRANDS')
    title_panel('SERVERS IN CHINA',(1.06,-2.17),.61,'ink','SERVERS IN CHINA')
    title_panel('DISCLOSED IN PRIVACY NOTICES',(-6.87,-3.04),.53,'ink','DISCLOSED IN PRIVACY NOTICES')
    foot('Which? / 2024 test. Country boundaries: Natural Earth.')
elif key=='tracker-sample-bounds':
    room('ink','ice')
    band=plate('Tested set scope',-.06,1.18,13.83,1.91,'cobalt',.04)
    title_panel('GOOGLE',(-6.69,.99),.91,'white','GOOGLE / ALL ASSESSED BRANDS')
    title_panel('ALL ASSESSED BRANDS',(-.81,.94),.56,'white','GOOGLE / ALL ASSESSED BRANDS')
    foot('Cameras and doorbells in the Which? sample','white')
    title_panel('SOME DEVICES',(-6.66,-1.52),.68,'ice','SOME DEVICES')
    title_panel('META',(.22,-1.50),.66,'white','META')
    title_panel('TIKTOK',(3.67,-1.51),.66,'white','TIKTOK')
    slab('Subset divider',(-.05,-.65,.24),(13.10,.046,.09),'ice',.018)
elif key=='purpose-vs-data':
    room('paper','lilac')
    plate('Appliance task, nearest scope',-3.73,.54,5.89,4.38,'cobalt',-.03)
    plate('Remote request',3.55,.23,5.98,3.22,'lilac',.03)
    sign('WHAT IT DOES',(-5.85,.29,.57),.67,'white')
    sign('WHAT IT ASKS',(.91,.21,.56),.66,'ink')
    edge=slab('Deliberate gap becomes visible',(-.02,.37,.09),(.33,4.78,.41),'teal',.06)
    enter(edge,'DOES THE REQUEST MATCH THE JOB?',delta=(0,.76,0))
    title_panel('DOES THE REQUEST MATCH THE JOB?',(-6.89,-3.42),.63,'ink','DOES THE REQUEST MATCH THE JOB?')
elif key=='life-type-behind-wall':
    room('pine','mint')
    plate('Room wall opens from shadow',0,.22,13.89,6.66,'teal',-.22)
    title_panel('PATTERN OF LIFE',(-6.66,-.42),1.27,'white','PATTERN OF LIFE')
    wall=slab('Foreground jamb occludes the words',(-6.83,.21,1.30),(2.62,8.35,.41),'ink',.07)
    q=cue['PATTERN OF LIFE']
    wall.keyframe_insert('location',frame=q+1);wall.location.x=-8.55;wall.keyframe_insert('location',frame=q+26)
elif key=='marks-to-paper-diary':
    room('paper','lilac')
    base=plate('Blank non-private flat diary page',-.14,.30,10.22,5.52,'lilac',-.03)
    stripe=slab('Overlapping real-shaped folded page corner',(3.08,.97,.45),(2.7,3.2,.10),'white',.046)
    stripe.rotation_euler.z=-.13
    for i in range(7):
        ln=line('Only fictional ruled abstract marks',[(-4.75,1.80-.52*i,.39),(2.61,1.80-.52*i,.39)],'cobalt',.024)
        enter(ln,frame=cue['SMALL CLUES']+3*i,delta=(-.43,0,0),length=7)
    title_panel('SMALL CLUES',(-6.96,3.18),.58,'ink','SMALL CLUES')
    title_panel('A DIARY',(-6.96,-3.42),.72,'ink','A DIARY')
elif key=='retained-vs-uncollected':
    room('aub','ice')
    plate('Stored folder left survives',-3.61,.13,6.36,4.53,'cobalt',.04)
    plate('Empty storage turned into comparison',3.62,.13,6.28,4.53,'ink',.04)
    title_panel('RETAINED DATA',(-6.44,2.06),.62,'ice','RETAINED DATA')
    title_panel('NEVER COLLECTED',(.95,2.06),.58,'ice','NEVER COLLECTED')
    fx=slab('Anonymous stored copy detaches left',(-3.6,.02,.46),(4.43,1.41,.20),'lilac',.079)
    t=cue['COULD BE EXPOSED']
    fx.keyframe_insert('location',frame=t+1);fx.location.y=-1.87;fx.keyframe_insert('location',frame=t+21)
    title_panel('COULD BE EXPOSED',(-6.40,-3.12),.55,'white','COULD BE EXPOSED')
    title_panel('NOT THERE TO LEAK',(.95,-3.12),.55,'white','NEVER COLLECTED')
elif key=='five-checks-physical-map':
    room('paper','mint')
    for i,tag in enumerate(('TV','ACCOUNTS','CAMERAS','SECURITY','SHOPPING')):
        x=-5.79+i*2.88
        card=slab('Separate check visible from different angles',(x,.17,-.14),(2.61,3.40,.38),'cobalt' if i%2 else 'teal',.09)
        card.rotation_euler.z=(-.035+i*.016)
        reveal=cue['FIVE CHECKS / ABOUT TEN MINUTES']+4*i
        enter(card,frame=reveal,delta=(0,-.58,0),length=10)
        num=sign(str(i+1),(x-.64,.52,.79),.91,'white')
        txt=sign(tag,(x-1.05,-.62,.77),.43,'white')
        enter(num,frame=reveal); enter(txt,frame=reveal)
    sign('FIVE CHECKS',(-6.95,3.08,.63),.88,'ink')
    foot('About ten minutes to start')
elif key=='fix-optional-skip':
    room('aub','ice')
    plate('Permission sample panel without brand',.12,.36,12.41,4.45,'ink',.05)
    title_panel('DOES THE DEVICE NEED IT?',(-6.74,2.97),.69,'white','DOES THE DEVICE NEED IT?')
    title_panel('OPTIONAL',(-5.65,.83),.73,'ice','OPTIONAL')
    wedge=slab('Optional row slides off along groove',(.38,-.22,.27),(10.17,1.19,.25),'lilac',.09)
    t=cue['SKIP IF OPTIONAL'];wedge.keyframe_insert('location',frame=t+1)
    wedge.location.x=2.04;wedge.location.z=-.81;wedge.keyframe_insert('location',frame=t+17)
    title_panel('SKIP IF OPTIONAL',(-5.55,-2.52),.60,'white','SKIP IF OPTIONAL')
elif key=='fix-camera-optional-controls':
    room('paper','mint')
    names=['OPTIONAL CLOUD FEATURES','FACE RECOGNITION','UNUSED AI FEATURES']
    for i,k in enumerate(names):
        y=2.23-i*1.72
        plate('Separate configurable facility',-.12,y,13.13,1.11,'teal' if i!=1 else 'cobalt',.02)
        title_panel(k,(-6.24,y-.16),.57,'white',k)
        c=cylinder('One illustrated optional state',(5.73,y),.31,.24,'lime',.48)
        f=cue[k];c.keyframe_insert('location',frame=f+1);c.location.x=4.64;c.keyframe_insert('location',frame=f+13)
    foot('Reconstruction / optional controls vary by camera')
elif key=='fix-camera-retention-clock':
    room('pine','mint')
    for i in range(9):
        x=-4.83+.93*i
        bar=slab('One generic interval mark',(x,.94,-.03),(.51,2.18,.39),'lilac' if i<4 else 'teal',.05)
        if i>=4:
            t=cue['SHORTER RETENTION, IF AVAILABLE']+(i-4)*5
            bar.keyframe_insert('scale',frame=t+1);bar.scale.y=.21;bar.keyframe_insert('scale',frame=t+15)
    title_panel('SHORTER RETENTION',(-6.88,-1.52),.88,'white','SHORTER RETENTION, IF AVAILABLE')
    sign('IF THE SETTING IS AVAILABLE',(-6.82,-2.82,.81),.57,'mint')
    foot('No universal retention time / no real camera interface','white')
elif key=='fix-distinct-key-factors':
    room('paper','lilac')
    for x,col,tag in [(-3.52,'cobalt','UNIQUE PASSWORDS'),(3.83,'teal','TWO-FACTOR AUTHENTICATION')]:
        pl=plate('Independent account protection',x,.41,6.20,3.98,col,.07)
        enter(pl,tag,delta=(0,.70,0),length=10)
    title_panel('UNIQUE PASSWORDS',(-6.39,.16),.64,'white','UNIQUE PASSWORDS')
    title_panel('TWO-FACTOR',(.89,.82),.59,'white','TWO-FACTOR AUTHENTICATION')
    title_panel('AUTHENTICATION',(.86,-.04),.59,'white','TWO-FACTOR AUTHENTICATION')
    foot('Defensive examples / no real account details')
elif key=='fix-password-reuse':
    room('aub','ice')
    plate('Example password-reuse path',0,.09,13.26,3.11,'ink',.03)
    for i in range(3):
        x=-4.76+i*4.57
        d=slab('Reused placeholder abstract key shaft',(x,.66,.30),(2.51,.34,.19),'amber',.055)
        tooth=slab('Same key shape',(x+.62,.36,.33),(.62,.44,.17),'amber',.051)
        for o in (d,tooth):enter(o,frame=cue['PASSWORD REUSE']+7*i,delta=(.73,0,0),length=9)
    title_panel('PASSWORD REUSE',(-6.90,-2.88),.84,'ice','PASSWORD REUSE')
    foot('Conceptual analogy / no real passwords or attack steps','white')
elif key=='fix-mailing-address-gag':
    room('paper','lilac')
    plate('Toaster enamel outer shell',-.10,.40,9.42,4.43,'teal',.01)
    plate('Dark two-slot top silhouette',-.10,2.05,8.36,.63,'ink',.30)
    pointer=slab('Fictional mailing label',(.03,.16,.53),(5.83,1.38,.04),'white',.06)
    enter(pointer,'A MAILING ADDRESS',delta=(-3.15,.39,0),length=13)
    title_panel('A MAILING ADDRESS',(-2.51,.01),.61,'ink','A MAILING ADDRESS')
    sign('THE TOASTER JOKE',(-6.93,3.18,.65),.65,'ink')
elif key=='final-choice-not-default':
    room('pine','mint')
    plate('One accessible privacy control',.01,.60,8.88,2.44,'mint',.01)
    o=cylinder('Choice control',(1.77,.60),.90,.45,'teal',.46)
    q=cue['A CHOICE'];o.keyframe_insert('location',frame=q+1)
    o.location.x=-1.79;o.keyframe_insert('location',frame=q+14)
    title_panel('A CHOICE',(-6.77,3.04),.84,'white','A CHOICE')
    title_panel('NOT A DEFAULT',(-6.75,-2.96),.80,'mint','NOT A DEFAULT')
elif key=='invite-check-tv':
    room('paper','ice')
    plate('One actionable choice surface',.04,.01,12.73,4.16,'cobalt',.02)
    title_panel('CHECK MY TV',(-5.85,1.03),1.13,'white','CHECK MY TV SETTINGS')
    title_panel('SETTINGS',(-5.80,-.71),1.13,'ice','CHECK MY TV SETTINGS')
    foot('Your next step / privacy or advertising menu')
elif key=='outro-tactile-setup':
    room('ink','lilac')
    plate('Plain conceptual phone shell',-2.42,.09,6.33,6.32,'teal',-.05)
    btn=slab('Illustrated acceptance button',(-2.48,-.64,.34),(4.98,1.31,.21),'lilac',.075)
    t=cue['ACCEPT'];btn.keyframe_insert('location',frame=t+1);btn.location.z=.14;btn.keyframe_insert('location',frame=t+10)
    title_panel('ACCEPT',(-4.38,-.85),.86,'ink','ACCEPT')
    title_panel('SUBSCRIBE',(2.28,.52),.79,'white','SUBSCRIBE')
    foot('Reconstruction / no actual setup screen','white')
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
