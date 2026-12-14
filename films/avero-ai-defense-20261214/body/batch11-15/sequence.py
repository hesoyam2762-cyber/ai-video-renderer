import bpy, math, sys
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def rgb(h):
    s=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in s)
def mat(name,h,rough=.52,grain=.0):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*rgb(h),1)
    n=m.node_tree.nodes; b=n.get('Principled BSDF');b.inputs['Base Color'].default_value=m.diffuse_color;b.inputs['Roughness'].default_value=rough
    if grain:
        t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=145;t.inputs['Detail'].default_value=2
        k=n.new('ShaderNodeBump');k.inputs['Distance'].default_value=.028;k.inputs['Strength'].default_value=grain
        m.node_tree.links.new(t.outputs['Fac'],k.inputs['Height']);m.node_tree.links.new(k.outputs['Normal'],b.inputs['Normal'])
    return m
def box(name,xyz,size,m,edge=.025):
    bpy.ops.mesh.primitive_cube_add(size=1,location=xyz);o=bpy.context.object;o.name=name;o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if edge:
        mod=o.modifiers.new('machined edge','BEVEL');mod.width=edge;mod.segments=3
        mod=o.modifiers.new('normals','WEIGHTED_NORMAL')
    o.data.materials.append(m);return o
def label(name,xyz,size,m,weight='Medium',flat=False,extrude=.0):
    c=bpy.data.curves.new(name,'FONT');c.body=name;c.size=size;c.extrude=extrude;c.resolution_u=16
    c.font=bpy.data.fonts.load(str(ROOT/'fonts'/f'{weight}.ttf'),check_existing=True)
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.location=xyz
    o.rotation_euler.x=0 if flat else math.pi/2;c.materials.append(m);return o
def aim(obj,p):
    obj.rotation_euler=(Vector(p)-obj.location).to_track_quat('-Z','Y').to_euler()
def lamp(name,xyz,p,energy,size,color):
    d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size;d.color=color
    o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=xyz;aim(o,p)
def camera(xyz,p,lens):
    bpy.ops.object.camera_add(location=xyz);o=bpy.context.object;aim(o,p);o.data.lens=lens;bpy.context.scene.camera=o
lilac=mat('lilac mineral','BDB1F4',.51,.19);cobalt=mat('cobalt ceramic','3658EE',.37,.11)
ink=mat('ink textile','171625',.62,.25);paper=mat('warm paper','F7F1E7',.78,.16)
white=mat('cool porcelain','F0F5FF',.51,.11);lime=mat('lime enamel','E1F05B',.51)
muted=mat('muted purple print','544D73',.64);soft=mat('paper edge','D8D0C6',.72)

import os,json,math,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
FIRST,LAST=int(args[0]),int(args[1])
SCHED=json.loads(Path(args[2]).read_text())
OUT=Path(os.environ['AVERO_FRAMES']);OUT.mkdir(parents=True,exist_ok=True)
MEDIA=Path(os.environ.get('AVERO_MEDIA',ROOT/'assets'))
def drop():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def roundish(name,xyz,r,depth,m,verts=128):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=xyz)
    o=bpy.context.object;o.name=name;o.data.materials.append(m)
    mod=o.modifiers.new('highlight edge','BEVEL');mod.width=.027;mod.segments=3
    return o
def cardframe(path,xy=(0,0),z=0,w=16,h=9):
    bpy.ops.mesh.primitive_plane_add(size=2,location=(*xy,z))
    o=bpy.context.object;o.name='Documented physical plate';o.scale=(w/2,h/2,1)
    m=bpy.data.materials.new(path.name);m.use_nodes=True;g=m.node_tree;g.nodes.clear()
    im=g.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(path),check_existing=True)
    em=g.nodes.new('ShaderNodeEmission');out=g.nodes.new('ShaderNodeOutputMaterial')
    g.links.new(im.outputs['Color'],em.inputs['Color']);g.links.new(em.outputs[0],out.inputs[0]);o.data.materials.append(m)
    return o,im
def flatcam(z=17,scale=16):
    camera((0,0,z),(0,0,0),37);c=bpy.context.scene.camera;c.data.type='ORTHO';c.data.ortho_scale=scale;c.rotation_euler=(0,0,0)
def lights(warm=False):
    lamp('window',(-4.4,-3.3,7),(0,0,0),1570,4.0,(1,.86,.73) if warm else (.87,.94,1))
    lamp('wall bounce',(5,2.4,4),(0,0,1),820,4.2,(.81,.93,1) if warm else (1,.81,.65))
def ease(x):
    x=max(0,min(1,x));return x*x*(3-2*x)
def floor(m):
    box('Contact surface',(0,0,-.17),(160,160,.28),m,0)
warm=mat('terracotta fired clay','E5573F',.64,.13)
teal=mat('teal rubber inlay','007D82',.56,.14)
mint=mat('mint ceramic glaze','A9E9CC',.45,.12)
violet=mat('deep aubergine','2A132A',.61,.12)


def plane_caption(s, x,y,z, size, material, weight='SemiBold'):
    return label(s,(x,y,z),size,material,weight,True)
def title(s,x,y,z,size,material):
    return label(s,(x,y,z),size,material,'SemiBold',True,.012)
def emissive(name, h):
    m=bpy.data.materials.new(name);m.use_nodes=True
    g=m.node_tree;g.nodes.clear()
    e=g.nodes.new('ShaderNodeEmission');e.inputs['Color'].default_value=(*rgb(h),1)
    o=g.nodes.new('ShaderNodeOutputMaterial');g.links.new(e.outputs[0],o.inputs['Surface'])
    return m
plate_ink=emissive('Video label ink','171625')
plate_white=emissive('Video label ivory','F0F5FF')


def scene_for(k,row):
    drop()
    sc=bpy.context.scene
    sc.view_settings.view_transform='AgX'; sc.world.color=(.055,.055,.065)
    o={'moves':[],'reveal':[]}
    if k.startswith('live'):
        sc.view_settings.view_transform='Standard'
        flatcam(scale=16)
        pic, o['node']=cardframe(MEDIA/f'{k}-000001.jpg')
        box('Location and editorial illustration caption',(-3.85,-3.87,.035),(8.3,.62,.05),plate_ink,.008)
        plane_caption(row['credit'],-7.53,-4.00,.075,.39,plate_white)
    elif k=='paperRisk':
        floor(ink); lights(True);camera((0,-5.7,12.4),(0,0,.22),42)
        box('Pigmented folder',(-.22,.04,.16),(10.35,5.4,.28),warm,.04)
        sheet=box('Unprinted matte document',(-.22,.04,.35),(9.63,4.91,.11),paper,.01)
        title('A DOCUMENT',-4.45,.81,.422,.83,ink)
        title('IS NOT AUTHORITY.',-4.45,-.29,.422,.78,ink)
        plane_caption('ILLUSTRATION  /  GENERIC DOCUMENT',-4.40,-1.47,.424,.31,muted,'Medium')
        lip=box('Corner that catches light',(4.16,1.42,.51),(.65,1.4,.14),soft,.035)
        o['moves'].append((lip,.07,0,.11))
    elif k=='orgCount':
        floor(lilac);lights();flatcam(scale=15)
        for j in range(7):
            box('Raised sculptural stack, not a counted mark',(3.95,.27,.12+j*.10),(4.5,3.54,.08),cobalt if j%2 else soft,.025)
        title('90+',-6.25,.04,.08,2.13,cobalt)
        plane_caption('ORGANIZATIONS',-6.23,-.83,.08,.51,ink)
        plane_caption('ABUSE OF LEGITIMATE GENAI TOOLS REPORTED',-6.21,-1.55,.08,.32,ink,'Medium')
        plane_caption('CROWDSTRIKE  /  2026 GLOBAL THREAT REPORT',-6.21,-2.14,.08,.29,muted,'Medium')
    elif k=='perm':
        floor(teal);lights();camera((.36,-6.2,12.1),(0,0,.2),40)
        box('Read permission plane',(-3,.18,.24),(4.71,3.52,.40),mint,.05)
        p=box('Act permission plane',(2.92,-.13,.37),(4.71,3.52,.63),violet,.046)
        title('READ',-4.72,-.16,.45,.97,ink)
        t=title('ACT',1.45,-.30,.70,1.06,white)
        o['moves'] += [(p,.33,0,.18),(t,.33,0,.18)]
        plane_caption('SEPARATE PERMISSIONS',-4.53,-2.08,.065,.37,white,'Medium')
    elif k=='send':
        floor(paper);lights(True);flatcam(scale=15)
        box('Left practice envelope',(-3.45,.13,.16),(5.5,3.22,.24),lilac,.04)
        box('Right secure outbox slot',(3.47,.13,.28),(5.6,3.22,.52),ink,.04)
        title('DRAFT',-5.06,-.17,.302,.86,ink)
        title('SEND',1.94,-.17,.554,.86,white)
        o['moves'].append((box('Separate action barrier',(0,.13,.34),(.115,4.04,.61),warm,.01),0,0,.18))
        plane_caption('A DRAFT DOES NOT AUTHORIZE SENDING.',-6.22,-2.27,.064,.35,ink)
    elif k=='authority':
        floor(violet);lights(True);camera((-.45,-5.7,11.9),(0,0,.20),41)
        box('Document folio',(-3.30,.09,.16),(4.97,3.94,.27),paper,.018)
        title('THE LETTER',-5.18,-.21,.31,.52,ink)
        token=roundish('Separate approval token',(3.20,.10,.41),1.81,.47,lime)
        t=title('AUTHORITY',1.78,-.14,.652,.48,ink)
        o['moves'] += [(token,0,.10,.11),(t,0,.10,.11)]
        plane_caption('ONE DOES NOT CONFER THE OTHER.',-4.82,-2.23,.085,.38,white,'Medium')
    elif k=='guard':
        floor(ink);lights();flatcam(scale=15)
        plane_caption('SOME ACTIONS NEED THEIR OWN REVIEW',-6.59,2.41,.054,.46,white)
        for j,(col,title_text) in enumerate([(teal,'MONEY'),(violet,'SENSITIVE DATA'),(cobalt,'ACCESS')]):
            x=(j-1)*4.33
            g=box('Separate approval slab',(x,.11,.21),(3.91,2.42,.36),col,.04)
            tx=plane_caption(title_text,x-1.65,.00,.404,.37,white)
            o['reveal'] += [(g,12+j*32),(tx,12+j*32)]
    elif k=='research':
        floor(paper);lights(True);camera((.12,-6.2,12.4),(0,.03,.20),42)
        left=box('September report edition',(-2.87,.39,.20),(5.45,3.96,.29),lilac,.026)
        right=box('November report edition',(2.87,-.27,.34),(5.45,3.96,.46),teal,.027)
        title('SEP 8',-4.91,.52,.36,.89,ink)
        plane_caption('2026',-4.90,-.35,.36,.44,ink)
        title('NOV 16',.76,-.10,.58,.87,white)
        plane_caption('2026',.81,-.95,.58,.44,white)
        plane_caption('GOOGLE THREAT INTELLIGENCE GROUP',-4.91,-2.24,.058,.38,ink,'Medium')
    elif k=='reliability':
        floor(cobalt);lights();flatcam(scale=15)
        title('FAST',-6.05,.41,.071,1.32,white)
        title('RELIABLE',.58,.41,.071,1.12,white)
        title('≠',-.86,.41,.073,1.15,lime)
        box('Fast rail',(-3.72,-1.04,.07),(4.43,.15,.095),ink,.017)
        o['moves'].append((roundish('Rail follower',(-5.65,-1.03,.185),.15,.22,lime),3.93,0,0))
        plane_caption('CAPABILITY IS NOT CONSISTENT SUCCESS.',-6.01,-2.06,.08,.37,white,'Medium')
    elif k=='priorities':
        floor(lilac);lights();flatcam(scale=15)
        for j,(label_text,shade) in enumerate([('KNOW WHO OWNS IT',cobalt),('PRIORITIZE UPDATES',teal),('KEEP SECRETS OUT OF CODE',violet)]):
            y=1.86-j*1.83
            card=box('Service marker',(0,y,.19),(10.42,1.37,.32),shade,.036)
            t=plane_caption(label_text,-4.77,y-.12,.367,.47,white)
            o['reveal'] += [(card,j*47),(t,j*47)]
    elif k=='rotate':
        floor(paper);lights(True);camera((.12,-6.0,12.0),(0,0,.27),42)
        box('Credential holder, abstract',(0,-.05,.16),(10.2,4.78,.27),ink,.048)
        disabled=roundish('Disabled marker',(-3.2,.06,.36),.79,.16,warm)
        o['moves'].append((disabled,-.45,0,.06))
        o['moves'].append((roundish('Replacement marker',(2.85,.06,.36),.79,.16,teal),-.22,0,.19))
        title('REVOKE OR ROTATE',-4.38,1.17,.32,.61,white)
        plane_caption('THEN REVIEW WHERE IT WAS USED.',-4.34,-1.19,.32,.39,white,'Medium')
    else:
        raise ValueError(k)
    o['camera']=tuple(sc.camera.location)
    o['origin']=[tuple(a.location) for a,*_ in o['moves']]
    return o
sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.use_denoising=True
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
sc.render.fps=30;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.render.threads_mode='FIXED';sc.render.threads=4
mode=None
for i in range(FIRST,LAST+1):
    row=next(x for x in SCHED['scenes'] if x['start']<=i<x['stop']); k=row['id']; f=i-row['start']
    if mode!=k: mode=k; info=scene_for(mode,row)
    p=ease(f/max(1,row['stop']-row['start']-1))

    if os.environ.get('AVERO_GEOMETRY_CHECK')=='1':
        if f==0:
            from bpy_extras.object_utils import world_to_camera_view
            bpy.context.view_layer.update()
            for obj in bpy.context.scene.objects:
                if obj.type!='FONT':continue
                bounds=[world_to_camera_view(sc,sc.camera,obj.matrix_world@Vector(v)) for v in obj.bound_box]
                x=[v.x for v in bounds];y=[v.y for v in bounds]
                assert .02<=min(x) and max(x)<=.98 and .035<=min(y) and max(y)<=.965, (mode,obj.data.body,x,y)
                print('TITLE_BOUNDS',mode,repr(obj.data.body),min(x),max(x),min(y),max(y),flush=True)
        continue
    if mode.startswith('live'):
        node=info['node'];old=node.image
        path=MEDIA/f"{mode}-{f+1:06d}.jpg"
        if not path.is_file():raise FileNotFoundError(path)
        node.image=bpy.data.images.load(str(path),check_existing=True)
        if old!=node.image and old.users==0:bpy.data.images.remove(old)
    else:
        for (ob,dx,dy,dz),(x,y,z) in zip(info['moves'],info['origin']):
            ob.location=(x+p*dx,y+p*dy,z+p*dz)
        for ob,mark in info['reveal']:ob.hide_render=f<mark
        cam=sc.camera
        if cam.data.type=='PERSP':
            x,y,z=info['camera'];cam.location=(x+.15*p,y+.15*p,z-.18*p)
    sc.render.filepath=str(OUT/f'f{i:06d}.png')
    bpy.ops.render.render(write_still=True)
    print(f'AVERO frame {i} {mode}',flush=True)
