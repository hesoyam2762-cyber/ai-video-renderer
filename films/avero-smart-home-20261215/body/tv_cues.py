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

def example_photo(path, center, max_width=1.52, max_height=.91):
    img=bpy.data.images.load(str(path),check_existing=True)
    w0,h0=img.size
    assert w0>0 and h0>0,path
    fac=min(max_width/w0,max_height/h0)
    bpy.ops.mesh.primitive_plane_add(size=2,location=center)
    o=bpy.context.object;o.name=path.stem+' / actual licensed device photo'
    o.scale=(w0*fac/2,h0*fac/2,1)
    mat_=bpy.data.materials.new(o.name)
    mat_.use_nodes=True
    nd=mat_.node_tree.nodes;nd.clear()
    tex=nd.new('ShaderNodeTexImage');tex.image=img
    em=nd.new('ShaderNodeEmission');out=nd.new('ShaderNodeOutputMaterial')
    mat_.node_tree.links.new(tex.outputs['Color'],em.inputs['Color'])
    mat_.node_tree.links.new(em.outputs[0],out.inputs['Surface'])
    o.data.materials.append(mat_)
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
    slab('Recessed right decoder contact',(-.45,.44,.53),(.47,.32,.15),'mint',.05)
    sign('POSSIBLE USES / NOT EVERY TV',(-7.02,-3.61,.77),.61,'white')
    title_panel('VIEWING HISTORY',(-6.22,2.98),.59,'white','VIEWING HISTORY')
elif key=='screen-sampling':
    room('aub','ice')
    plate('TV hardware profile',-3.23,.14,6.66,4.55,'ink',-.04)
    plate('Screen photograph plane, graphic reconstruction',-3.22,.19,6.2,3.98,'cobalt',.24)
    def mock_landscape(x,y,sx,sy,z,moment=None,si=0):
        sky=slab('Fictional broadcast sky',(x,y,z),(sx,sy,.06),'lilac',.028)
        ground=slab('Fictional broadcast ground',(x,y-sy*.29,z+.05),(sx,sy*.41,.05),'teal',.03)
        bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=min(sx,sy)*.157,depth=.044,
          location=(x-sx*.26+sx*.245*si,y+sy*.14,z+.084))
        sun=shade(bpy.context.object,'amber')
        door=slab('Illustrated building',(x+sx*.22,y-sy*.15,z+.082),(sx*.24,sy*.40,.04),'aub',.012)
        for o in (sky,ground,sun,door):
            if moment is not None:enter(o,frame=moment,delta=(-.62,.08,0),length=12)
        return sun
    sun=mock_landscape(-3.23,.24,5.86,3.67,.51)
    for i in range(3):
        at=cue['SECOND-BY-SECOND']+i*30
        sun.keyframe_insert('location',frame=at+1)
        sun.location.x+=1.02
        x=1.77+i*1.79
        mock_landscape(x,.73,1.58,1.20,.46,moment=at,si=i)
        enter(sign(str(i)+'s',(x-.46,-.30,.62),.56,'white'),frame=at,delta=(-.62,0,0))
    title_panel('SECOND-BY-SECOND',(.71,2.88),.61,'ice','SECOND-BY-SECOND')
    title_panel('ABOUT 11 MILLION',(.66,-1.80),.65,'white','11 MILLION TVS')
    title_panel('TVS',(.67,-2.62),.67,'white','11 MILLION TVS')
    sign('2017 FTC COMPLAINT / ILLUSTRATION',(-7.10,-3.81,.59),.56,'white')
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
elif key=='acr-name':
    room('pine','mint')
    plate('Protective outer shell',-3.34,.46,7.77,4.62,'teal',.07)
    plate('Front glass',-3.35,.55,7.50,4.18,'ink',.35)
    slab('Cold pale visible plane',(-3.35,.57,.67),(7.02,3.91,.04),'pine',.044)
    for n in range(3):
        slab('Separated panel depth segment',(-5.71+n*1.74,.56,.81),(1.6,2.4,.08),
             ['cobalt','lilac','teal'][n],.09)
    sign('CONCEPTUAL DISPLAY',(-6.78,-3.7,.76),.56,'ice')
    t=cue['AUTOMATIC CONTENT RECOGNITION']
    for i,name in enumerate(('AUTOMATIC','CONTENT','RECOGNITION')):
        o=sign(name,(1.02,1.78-i*.82,.64),.64,'white')
        enter(o,frame=t+i*15,delta=(.49,0,0))
    title_panel('ACR',(1.0,-2.02),1.21,'ice','ACR')
elif key=='acr-inputs':
    room('paper','lilac')
    plate('Micro-textured display housing',3.76,.14,5.72,4.36,'ink',-.08)
    plate('Backlit matte display',3.76,.24,5.34,3.89,'lilac',.23)
    slab('Printed panel arch cutout',(3.53,.38,.50),(3.24,2.34,.14),'cobalt',.20)
    slab('Inset optical aperture',(1.05,.34,.65),(.49,.39,.2),'pine',.055)
    sign('CONCEPTUAL DIAGRAM',(-6.89,-3.83,.77),.55,'ink')
    title_panel('MATCH AT THE TV',(1.36,3.06),.61,'ink','MATCH AT THE TV')
    for i,(tag,col) in enumerate((('CABLE BOX','cobalt'),('GAME CONSOLE','pink'),('STREAMING STICK','teal'))):
        y=1.87-i*1.66
        media=os.environ.get('AVERO_TV_MEDIA')
        photo_name=('exact-cable-box.jpg','real-game-console.jpg','exact-streaming-stick.jpg')[i]
        if media:
            # Hash-pinned source photos, not photos of devices involved in a case.
            box=plate(tag+' photo mount',-6.1,y,1.66,1.08,col,.02)
            photo=example_photo(Path(media)/photo_name,(-6.1,y,.33))
            enter(photo,tag,delta=(-.46,0,0))
        else:
            box=slab(tag+' different connector shell',(-6.11,y,.19),(1.69,.55+.13*i,.31),col,.07)
        enter(box,tag,delta=(-.46,0,0))
        title_panel(tag,(-5.10,y+.35),.52,'ink',tag)
        pts=[(-5.25,y,.66),(-1.16,y,.66),(.04,.34,.66),(.88,.34,.66)]
        reveal_path('Direction to screen '+tag,pts,col,cue[tag],12)
        marker=line('Arrow to display '+tag,[(.42,.51,.73),(.77,.34,.73),(.42,.17,.73)],col,.038)
        enter(marker,frame=cue[tag]+10,delta=(-.17,0,0))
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
