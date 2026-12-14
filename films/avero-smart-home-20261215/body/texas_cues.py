"""Original 2.5D explanatory scenes. DCC geometry check by default; render only on Actions."""
import bpy, math, sys, os, json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

args=sys.argv[sys.argv.index('--')+1:]
root=Path(__file__).parent
manifest=json.loads((root/'texas-ring.json').read_text())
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
if key=='texas-orient':
    from mathutils.geometry import tessellate_polygon
    room('paper')
    geo=json.loads((root/'usa-albers-map.json').read_text())
    # Census Albers continental projection; use one uniform display scale.
    points=[p for polys in geo['regions'].values() for poly in polys for p in poly]
    xmin,xmax=min(x for x,y in points),max(x for x,y in points)
    ymin,ymax=min(y for x,y in points),max(y for x,y in points)
    scale=10.4/(xmax-xmin)
    for name,p in geo['regions'].items():
        for j,r in enumerate(p):
            ring=[((x-(xmin+xmax)/2)*scale-1.6,(y-(ymin+ymax)/2)*scale-.18) for x,y in r]
            pts=[Vector((x,y,.0)) for x,y in ring]
            ix={tuple(v):i for i,v in enumerate(pts)}
            tr=[tuple((v if isinstance(v,int) else ix[tuple(v)]) for v in face) for face in tessellate_polygon([pts])]
            m=bpy.data.meshes.new(name+' Albers');m.from_pydata(pts,[],tr);m.update()
            o=bpy.data.objects.new(name+str(j),m);s.collection.objects.link(o);o.data.materials.append(mat('cobalt' if name=='TX' else 'lilac'))
            so=o.modifiers.new('Physical survey relief','SOLIDIFY');so.thickness=.06 if name=='TX' else .025
            p_edge=[(x,y,.032) for x,y in ring]+[(*ring[0],.032)]
            outline=line(name+' boundary',p_edge,'ink',.014)
            if name=='TX':
                for p_obj in (o,outline):
                    p_obj.location.z=.003;p_obj.keyframe_insert('location',frame=cue['TEXAS / DECEMBER 2025']+1)
                    p_obj.location.z=.19;p_obj.keyframe_insert('location',frame=cue['TEXAS / DECEMBER 2025']+22)
    title_panel('TEXAS',(-6.91,3.04),.91,'ink','TEXAS / DECEMBER 2025')
    title_panel('DECEMBER 2025',(.08,3.18),.61,'ink','TEXAS / DECEMBER 2025')
    title_panel('FIVE LAWSUITS',(3.68,-2.62),.56,'ink','FIVE LAWSUITS')
    sign('State boundaries: U.S. Census Bureau',(-6.93,-3.76,.62),.46,'ink',True)
elif key=='texas-agreement-different':
    room('paper','mint')
    # Two distinct case milestones. Neither is wholesale disposition of Texas litigation.
    line('Chronology rail',[(-6.97,.11,.08),(6.86,.11,.08)],'ink',.032)
    for label,x,col,y in [('Samsung / Feb. 2026',-4.34,'cobalt',1.45),('LG / May 2026',1.64,'teal',-.84)]:
        sign(label,(x,y+.83,.57),.48,'ink')
        tooth=slab('One agreement milestone',(x+.49,y,.02),(4.13,.91,.29),col,.075)
        enter(tooth,label,delta=(0,.54,0))
        reveal_path('Chronology contact '+label,[(x+.53,.13,.32),(x+.53,y,.32)],col,cue[label],14)
    title_panel('SEPARATE AGREEMENTS',(-7.07,3.12),.74,'ink','SEPARATE AGREEMENTS')
    sign('Texas customers / Texas Attorney General',(-7.02,-3.76,.52),.48,'ink',True)
elif key=='menu-depth':
    room('aub','ice')
    for i,depth in enumerate([.21,.43,.70,.99]):
        x=-4.80+i*2.35; y=1.26-i*.43
        o=plate('Illustrative menu level '+str(i+1),x,y,3.08,2.60,'lilac' if i%2==0 else 'cobalt',depth)
        o.rotation_euler.z=.12-i*.035
        txt=sign(str(i+1),(x-1.0,y-.48,depth+.34),1.01,'ink' if i%2==0 else 'white')
        for s_obj in (o,txt):enter(s_obj,frame=cue['4+ SEPARATE MENUS']+i*7,delta=(1.03,-.35,0),length=12)
    title_panel('TEXAS ALLEGES',(-6.97,3.14),.68,'white','TEXAS ALLEGES')
    title_panel('4+ SEPARATE MENUS',(-6.88,-2.93),.80,'ice','4+ SEPARATE MENUS')
    sign('Conceptual reconstruction / not a brand interface',(-6.97,-3.74,.61),.49,'white',True)
elif key=='reading-effort':
    room('paper')
    for i in range(12):
        z=-.43+(i*.045)
        x=-4.92+(i*.08)
        o=slab('Paper stack effect',(x,.18,z),(3.36,4.36,.035),'lilac' if i<11 else 'white',.017)
        enter(o,frame=cue['TO READ DISCLOSURES']+i*3,delta=(.40,-.4,0),length=10)
    title_panel('200+ CLICKS',(-.81,.42),.91,'cobalt','200+ CLICKS')
    title_panel('TO READ DISCLOSURES',(-.80,-.69),.59,'ink','TO READ DISCLOSURES')
    sign('TEXAS ALLEGATION / HISENSE COMPLAINT p. 14',(-6.96,-3.79,.65),.50,'ink')
elif key=='no-causal-arrow':
    room('aub','ice')
    plate('First observed date job',-3.85,.13,5.51,3.08,'cobalt',.05)
    plate('Second observed date job',3.84,.13,5.61,3.08,'teal',.05)
    sign('SEARCH PARTY AD',(-6.20,.14,.53),.60)
    sign('PARTNERSHIP ENDED',(1.35,.14,.53),.60)
    title_panel('NO STATED CAUSAL LINK',(-6.92,-2.99),.71,'ice','NO STATED CAUSAL LINK')
elif key=='ring-broad-access':
    room('pine','mint')
    plate('The source camera body',-4.77,.25,3.61,3.03,'teal',-.07)
    cap=slab('Frosted camera opening',(-4.77,.33,.32),(3.27,2.67,.2),'pine',.16)
    for j,(label,y,col) in enumerate([('EMPLOYEES',1.51,'mint'),('CONTRACTORS',-.92,'lilac')]):
        title_panel(label,(2.25,y+.46),.62,'white',label)
        reveal_path('Separate role '+label,[(-3.17,.23,.48),(-.74,.23,.48),(.47,y,.48),(5.93,y,.48)],col,cue[label],14)
    title_panel('FTC ALLEGATION',(-6.90,3.04),.73,'white','FTC ALLEGATION')
    title_panel('BROAD ACCESS',(-6.86,-2.94),.65,'mint','BROAD ACCESS')
    sign('Conceptual reconstruction / no customer footage',(-6.83,-3.69,.75),.46,'white')
elif key=='alexa-retention-order':
    room('paper')
    plate('Retention lane',-.29,.54,12.76,1.56,'cobalt')
    plate('Formal deletion-marker bracket',-1.75,.54,.30,2.15,'pink',.13)
    title_panel('RETENTION',(-6.23,.43),.64,'white','CHILD VOICE RECORDINGS')
    title_panel('DELETION REQUESTS',(-5.96,-1.23),.60,'ink','DELETION REQUESTS')
    title_panel('$25 MILLION',(1.13,-2.56),.88,'ink','$25 MILLION')
    sign('SEPARATE ALEXA CASE / FTC + DOJ',(-6.94,3.05,.61),.57,'ink')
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
