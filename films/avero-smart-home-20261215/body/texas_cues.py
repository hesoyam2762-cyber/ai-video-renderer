"""Original 2.5D explanatory scenes. DCC geometry check by default; render only on Actions."""
import bpy, math, sys, os, json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

args=sys.argv[sys.argv.index('--')+1:]
root=Path(__file__).parent
manifest=json.loads((root/'texas-ring-picture-contract.json').read_text())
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

def remote_photo(path,x,y):
    img=bpy.data.images.load(str(path),check_existing=True)
    wi,he=img.size
    fac=min(2.42/wi,3.0/he)
    bpy.ops.mesh.primitive_plane_add(size=2,location=(x,y,.54))
    o=bpy.context.object;o.name=path.stem+' / licensed example'
    o.scale=(wi*fac/2,he*fac/2,1)
    mat_=bpy.data.materials.new(o.name); mat_.use_nodes=True
    nd=mat_.node_tree.nodes;nd.clear()
    tex=nd.new('ShaderNodeTexImage');tex.image=img
    em=nd.new('ShaderNodeEmission');out=nd.new('ShaderNodeOutputMaterial')
    mat_.node_tree.links.new(tex.outputs['Color'],em.inputs['Color'])
    mat_.node_tree.links.new(em.outputs[0],out.inputs['Surface'])
    o.data.materials.append(mat_)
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
elif key=='five-brands-separate':
    room('paper','lilac')
    media=Path(os.environ['AVERO_TXR_MEDIA'])
    sign('FIVE TEXAS LAWSUITS / DECEMBER 2025',(-6.91,3.07,.75),.60,'ink')
    for n,(name,f) in enumerate(zip(('Samsung','LG','Sony','Hisense','TCL'),scene['remotes'])):
        x=-5.85+n*2.88
        card=slab('Separate filing scale for '+name,(x,.39,-.07),(2.71,3.96,.28),'lilac',.07)
        o=remote_photo(media/(f+'.jpg'),x,.55)
        txt=sign(name,(x-1.10,-2.16,.65),.57,'ink')
        for q in (card,o,txt):enter(q,name,delta=(0,.34,0),length=9)
    sign('BRAND EXAMPLES / NOT TESTED OR CASE UNITS',(-6.83,-3.65,.58),.50,'ink')
elif key=='texas-agreement-different':
    room('paper','mint')
    # Two distinct case milestones. Neither is wholesale disposition of Texas litigation.
    line('Chronology rail',[(-6.97,.11,.08),(6.86,.11,.08)],'ink',.032)
    for label,x,col,y in [('Samsung / Feb. 2026',-4.34,'cobalt',1.45),('LG / May 2026',1.64,'teal',-.84)]:
        sign(label,(x,y+.83 if y>0 else y-.95,.57),.59,'ink')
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
elif key=='agreement-lanes':
    room('paper','mint')
    # The other three remain independent, not visually adjudicated or counted as denied.
    for i,(tag,col) in enumerate([('Samsung','cobalt'),('LG','teal'),('Other cases','lilac')]):
        y=2.16-i*1.72
        pl=plate(tag+' separate case lane',-.23,y,13.3,1.24,col)
        if i<2:
            enter(pl,tag,delta=(-.90,0,0))
            title_panel(tag,(-6.20,y-.17),.61,'white',tag)
            title_panel('Agreement',(2.30,y-.17),.49,'white',tag)
        else:
            title_panel('Other cases',( -6.20,y-.17),.60,'ink','TEXAS AGREEMENTS')
            title_panel('Not decided by these agreements',(-.74,y-.15),.40,'ink','TEXAS AGREEMENTS')
    sign('TEXAS / SEPARATE AGREEMENTS',(-7.02,-3.70,.57),.48,'ink')
elif key=='lens-edge-match':
    room('aub','ice')
    # Geometry is original and deliberately not depicted as a recording.
    for x,k,y in [(-3.48,'cobalt',.12),(3.48,'pine',.12)]:
        plate('Black device edge',x,y,5.63,4.0,'ink',.11)
        plate('Distinct observation frame',x,y,5.22,3.54,k,.24)
    plate('TV screen',-3.48,.21,4.77,3.14,'lilac',.37)
    plate('Interior door jamb',3.49,.21,3.82,3.14,'paper',.36)
    slab('Opaque moving doorway frame',(4.87,.22,.57),(.49,3.29,.35),'ink',.04)
    title_panel('WHAT YOU WATCH',(-6.05,2.77),.57,'ice','WHAT YOU WATCH')
    title_panel('WHAT YOU DO',(1.12,-2.62),.59,'ice','WHAT YOU DO')
elif key=='ring-one-employee':
    room('pine','mint')
    plate('Limited observation role',-3.86,.42,4.88,3.6,'teal')
    slab('Access token without identity',(-3.96,.21,.23),(3.83,1.42,.23),'mint',.05)
    title_panel('ONE EMPLOYEE',(-5.65,.11),.57,'ink','ONE EMPLOYEE')
    for i in range(10):
        xx=1.55+(i%5)*1.02; yy=1.76-(i//5)*1.06
        shade_=slab('Anonymous window, no person depicted',(xx,yy,.09),(.80,.82,.22),'lilac',.06)
        enter(shade_,'MORE THAN 80 WOMEN / FTC ALLEGATION',delta=(-.48,0,0),length=15)
    title_panel('MORE THAN 80 WOMEN',(.53,-.90),.62,'white','MORE THAN 80 WOMEN / FTC ALLEGATION')
    title_panel('FTC ALLEGATION',(.56,-1.82),.57,'mint','MORE THAN 80 WOMEN / FTC ALLEGATION')
    sign('Conceptual illustration / no customer images',(-6.97,-3.75,.67),.49)
elif key=='ring-penalty-and-deletion':
    room('paper','ice')
    plate('Settlement amount surface',-3.62,.21,6.42,3.12,'cobalt')
    plate('Separate retention condition surface',3.50,.19,6.27,3.18,'teal')
    title_panel('$5.8 MILLION',(-6.57,.14),.90,'white','$5.8 MILLION')
    title_panel('DELETE CERTAIN DATA',(1.04,-.83),.54,'white','DELETE CERTAIN DATA')
    for i in range(3):
        file=slab('Anonymous conceptual file',(1.63+i*1.89,.59,.19),(1.59,1.11,.22),'lilac',.06)
        file.keyframe_insert('location',frame=cue['DELETE CERTAIN DATA']+i*3+1)
        file.location.z=-.42;file.keyframe_insert('location',frame=cue['DELETE CERTAIN DATA']+i*3+16)
    sign('RING / FTC SETTLEMENT',(-7.01,3.05,.65),.74,'ink')
elif key=='unauthorized-view-meaning':
    room('aub','ice')
    plate('Empty conceptual private home floor',.26,.33,12.9,5.3,'ink')
    plate('Opaque internal door',.82,.31,1.09,4.80,'lilac',.22)
    slab('Room edge',(-.31,-.77,.27),(9.65,.31,.52),'cobalt',.07)
    cage=plate('Illustrative camera housing',-5.01,1.44,2.18,1.39,'pine',.26)
    reveal_path('Why camera placement matters',[(-4.18,1.44,.68),(-1.90,1.44,.68),(1.31,.10,.68),(4.36,.10,.68)],'ice',cue['UNINVITED ACCESS / FTC ALLEGATION'],18)
    title_panel('INDOOR CAMERA',(-7.01,3.20),.67,'white','INDOOR CAMERA')
    title_panel('UNINVITED ACCESS / FTC ALLEGATION',(-6.96,-3.69),.51,'ice','UNINVITED ACCESS / FTC ALLEGATION')
elif key=='neighborhood-view-perspective':
    room('paper','teal')
    # This generic neighborhood model must not depict real street addresses.
    plate('Street without identifiers',.03,-.12,12.17,2.13,'lilac',-.20)
    for i,(x,y) in enumerate([(-4.12,1.77),(-.11,2.01),(4.34,1.54),(-3.11,-2.32),(2.92,-2.21)]):
        col='teal' if i in (0,1,3) else 'cobalt'
        plate('Generic home, no actual plan',x,y,2.3,1.4,col,.03)
        which=cue['HOME CAMERAS']+i*6
        reveal_path('Illustration of perspective '+str(i),[(x,y,.51),(x-.39,y*.52,.51),(x-.79,y*.31,.51)],col,which,10)
    title_panel('HOME CAMERAS',(-6.97,3.12),.76,'ink','HOME CAMERAS')
    title_panel('ILLUSTRATION',(-6.93,-3.83),.56,'ink','ILLUSTRATION')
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
