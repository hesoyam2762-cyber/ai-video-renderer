"""Original 2.5D explanatory scenes. DCC geometry check by default; render only on Actions."""
import bpy, math, sys, os, json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

args=sys.argv[sys.argv.index('--')+1:]
root=Path(__file__).parent
manifest=json.loads((root/'television.json').read_text())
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

key=args[0]
if key=='survey-takeaway':
    room('paper')
    sign('UK ICO  /  JUNE 2026  /  n=2,080',(-7.04,3.54,.46),.46,'ink',True)
    for row,(y,n,l,k) in enumerate([(1.32,97,'Own a smart device','cobalt'),(-1.25,14,'Clearly understand data use','pink')]):
        sign(l,(-7.04,y+.57,.55),.55,'ink')
        sign(f'{n}%',(4.09,y-.38,.55),1.43,'ink')
        for i in range(10):
            x=-7.02+1.052*i
            fill=max(0,min(10,n-10*i))/10
            slab('Fixed survey track',(x+.475,y-.21,-.19),(.95,.83,.49),'lilac',.045)
            if fill:
                o=slab('Observed fraction',(x+.475*fill,y-.21,.06),(.95*fill,.81,.31),k,.033)
                if row==1:
                    o.location.z=.06;o.keyframe_insert('location',frame=cue['14%']+1)
                    o.location.z=.25;o.keyframe_insert('location',frame=cue['14%']+20)
    sign('Same 0–100 scale / separate responses',(-7.04,-3.69,.55),.44,'ink',True)
elif key=='one-in-seven':
    room('aub','ice')
    for i in range(7):
        x=-5.85+i*1.95
        c='ice' if i==0 else 'plum'
        p=slab('One visible person-sized unit',(x,-.15,-.12),(1.72,2.52,.62),c,.12)
        sign(str(i+1),(x-.32,-.4,.31),.68,'ink' if i==0 else 'lilac')
        if i==0:
            floor=slab('Evidence marker',(x,-1.80,.05),(1.70,.29,.12),'amber',.05)
            enter(floor,'ABOUT 1 IN 7',delta=(0,-.52,0))
    head('ABOUT 1 IN 7',(-6.98,2.88,.70),'ABOUT 1 IN 7',size=.88)
    sign('Say they clearly understand data use',(-6.94,-3.30,.65),.47,'white',True)
elif key=='price-receipt':
    room('paper','lilac')
    plate('Receipt printer mostly out of frame',0,2.64,13.2,1.56,'ink')
    paper=slab('The trailing receipt is a physical sheet',(-.4,.73,-.03),(8.2,2.83,.08),'white',.03)
    paper.location.y=2.31;paper.keyframe_insert('location',frame=scene['start']+1)
    paper.location.y=.39;paper.keyframe_insert('location',frame=cue['AFTER THE SALE']+10)
    txt=title_panel('AFTER THE SALE',(-4.37,.52),.85,'ink','AFTER THE SALE')
    title_panel('Hardware payment is not the whole model',(-5.65,-2.61),.42,'ink','AFTER THE SALE')
    slab('Printed statement underline',(-.27,-.28,.17),(7.94,.075,.05),'pink',.012)
elif key=='data-routes':
    room('pine','mint')
    # A television and three spatial levels; the traces carry information, not power.
    plate('TV case, rounded painted shell',-3.54,.38,6.6,4.0,'ink',.11)
    plate('TV face matte',-3.54,.48,6.16,3.47,'teal',.31)
    plate('TV screen lamp',-3.56,.54,5.63,2.89,'pine',.51)
    for i in range(3):
        slab('TV window texture',(-5.45+i*.96,.55,.81),(.10,2.77,.035),'teal',.018)
    slab('Rubber centered stand',(-3.54,-2.03,-.05),(3.36,.42,.45),'ink',.12)
    start=(1.03,.44,.47)
    reveal_path('Isolated viewing data', [(-.62,.44,.56),start], 'mint',cue['VIEWING HISTORY'],13)
    for k,y,col in [('AD TARGETING',1.73,'mint'),('PARTNERS',-1.11,'ice')]:
        f=cue[k]
        reveal_path('Branch for '+k, [start,(1.89,.44,.47),(2.65,y,.47),(6.22,y,.47)],col,f,15)
        title_panel(k,(3.0,y+.38),.49,'white',k)
    sign('Possible uses, not every TV',(-6.83,-3.64,.77),.45,'white',True)
    title_panel('VIEWING HISTORY',(-6.22,2.98),.59,'white','VIEWING HISTORY')
elif key=='screen-sampling':
    room('aub','ice')
    plate('TV hardware profile',-3.23,.14,6.66,4.55,'ink',-.04)
    plate('Screen photograph plane, graphic reconstruction',-3.22,.19,6.2,3.98,'cobalt',.24)
    wave=[(-5.73,-.65,.53),(-4.87,-.22,.53),(-4.35,-.84,.53),(-3.56,.98,.53),(-2.87,.36,.53),(-1.83,.91,.53),(-.74,-.31,.53)]
    line('Example screen illumination',wave,'ice',.061)
    for i in range(3):
        x=1.96+i*1.68;y=.55+i*.26
        for o in (plate('Physical sample '+str(i),x,y,1.36,2.03,'teal',-.11+i*.09),sign(str(i)+'s',(x-.45,y-.12,.62),.56,'white')):
            enter(o,frame=cue['SECOND-BY-SECOND']+i*30,delta=(-.67,.2,0),length=12)
    title_panel('SECOND-BY-SECOND',(.6,2.96),.55,'ice','SECOND-BY-SECOND')
    title_panel('11 MILLION TVS',(.7,-2.19),.84,'white','11 MILLION TVS')
    sign('2017 FTC complaint / illustration',(-7.08,-3.72,.52),.46,'white',True)
elif key=='ip-zip-association':
    room('paper')
    base=plate('Folder pressboard',-.38,.07,12.76,3.92,'ink')
    title_panel('FTC COMPLAINT',(-6.48,2.85),.69,'ink','FTC COMPLAINT')
    for msg,position,col in [('IP ADDRESS',-5.31,'mint'),('ZIP CODE',.89,'lilac')]:
        chip=slab(msg+' physical chip',(position+2.16,.65,.16),(4.38,1.45,.23),col,.055)
        ink=sign(msg,(position,.51,.49),.57,'ink')
        for o in (chip,ink):enter(o,msg,delta=(0,1.22,0))
    title_panel('SHARED WITH COMPANIES',(-5.31,-.77),.54,'white','SHARED WITH COMPANIES')
    reveal_path('Transfer rail',[(-5.29,-1.18,.49),(4.22,-1.18,.49)],'lilac',cue['SHARED WITH COMPANIES'],18)
    sign('The complaint’s description / example identifiers only',(-6.68,-3.47,.53),.43,'ink',True)
elif key=='settlement-vizio':
    room('paper','ice')
    plate('Grounded left hand plate',-3.06,.02,8.52,3.5,'cobalt')
    plate('Second plate for nonmonetary condition',3.65,-.08,5.16,3.04,'mint',.06)
    title_panel('$2.2 MILLION',(-7.08,-.29),1.05,'white','$2.2 MILLION')
    title_panel('CLEARER',(1.35,.30),.57,'ink','CLEARER CONSENT')
    title_panel('CONSENT',(1.35,-.59),.57,'ink','CLEARER CONSENT')
    sign('2017 settlement / Vizio, FTC and New Jersey',(-6.97,2.92,.68),.47,'ink',True)
elif key in ('acr-name','acr-inputs'):
    room('ink','ice')
    plate('Protective outer shell',-3.25,.44,7.88,4.64,'cobalt',.07)
    plate('Front glass',-3.26,.51,7.62,4.39,'aub',.32)
    plate('Illumination of LCD panel',-3.30,.57,7.14,3.98,'ink',.52)
    line('Visible frame watermark',[(-6.29,-.13,.77),(-5.34,1.45,.77),(-4.65,.28,.77),(-3.48,.81,.77),(-1.56,-.92,.77),(-.39,.31,.77)],'ice',.066)
    if key=='acr-name':
        sign('Reconstructed display',(-6.78,-3.7,.76),.44,'ice',True)
        t=cue['AUTOMATIC CONTENT RECOGNITION']
        for i,name in enumerate(('AUTOMATIC','CONTENT','RECOGNITION')):
            o=sign(name,(1.19,1.83-i*.89,.64),.64,'white')
            enter(o,frame=t+i*15,delta=(.49,0,0))
        title_panel('ACR',(1.14,-1.98),1.21,'ice','ACR')
    else:
        title_panel('MATCH AT THE TV',(-6.83,3.14),.60,'ice','MATCH AT THE TV')
        for i,(tag,col) in enumerate((('CABLE BOX','lilac'),('GAME CONSOLE','mint'),('STREAMING STICK','ice'))):
            y=1.87-i*1.57
            reveal_path('Only cable representation '+tag,[(.42,.51,.57),(1.16,.51,.57),(2.03,y,.57),(6.57,y,.57)],col,cue[tag],13)
            title_panel(tag,(2.21,y+.27),.46,'white',tag)
        sign('Conceptual diagram / not a product interface',(-6.81,-3.81,.78),.44,'ice',True)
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
