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
    elif k=='least':
        floor(ink); lights();camera((.52,-5.7,12.5),(0,0,.24),43)
        box('Broad surrounding clearance',(.2,-.08,.14),(10.2,5.6,.24),violet,.065)
        box('Narrower clearance',(.2,-.08,.35),(7.7,3.8,.22),teal,.052)
        top=box('Small required scope',(.2,-.08,.57),(5.4,1.9,.26),mint,.035)
        text=title('ONLY WHAT IS NEEDED',-2.23,-.24,.711,.44,ink)
        o['moves'] += [(top,0,0,.14),(text,0,0,.14)]
    elif k=='drill':
        floor(paper);lights(True);flatcam(scale=15)
        ring=roundish('Readiness ring',(-3.7,.06,.15),2.3,.23,cobalt)
        roundish('Center blank',(-3.7,.06,.28),1.87,.036,paper)
        mark=box('Ready pointer',(-4.83,1.38,.33),(.60,.17,.08),warm,.012)
        o['moves'].append((mark,.99,.47,0))
        title('PRACTICE',-.25,.57,.07,.87,ink)
        title('THE RESPONSE.',-.25,-.54,.07,.76,ink)
    elif k=='summary':
        floor(lilac);lights();camera((0,-5.9,12.0),(0,0,.25),41)
        for j in range(5):
            item=box('Anonymous activity signal',(-3.5+(j%2)*1.06,1.58-j*.66,.16+j*.07),(1.96,.52,.21),cobalt if j%2 else soft,.03)
            o['moves'].append((item,.90-(j%2)*.70,-.17,.13))
        box('Summary sheet',(3.11,.12,.19),(4.55,3.68,.22),paper,.019)
        title('SUMMARY',1.31,.02,.312,.57,ink)
        plane_caption('ASSISTANCE, NOT A VERDICT',.95,-.80,.317,.32,ink,'Medium')
    elif k=='evidence':
        floor(violet);lights(True);flatcam(scale=15)
        p=box('Untouched evidence specimen',(0,.17,.17),(10.9,4.35,.27),paper,.023)
        band=box('Annotation strip, separate and removable',(2.30,-.04,.36),(4.88,2.14,.11),mint,.021)
        o['moves'].append((band,.43,0,.05))
        title('KEEP THE',-4.91,.54,.317,.63,ink)
        title('ORIGINAL',-4.91,-.32,.317,.69,ink)
        plane_caption('VERIFY AGAINST THE ACTUAL RECORDS.',-5.31,-2.62,.054,.36,white)
    elif k=='personal':
        floor(teal);lights();camera((.21,-5.8,12.6),(0,0,.25),40)
        box('Textured slate',(0,0,.12),(10.18,5.14,.22),ink,.05)
        for j,(word,col) in enumerate([('PASSWORD MANAGER',mint),('STRONG TWO-FACTOR SIGN-IN',white)]):
            y=1.1-1.6*j
            title(word,-4.50,y,.241,.53,col)
            b=box('Physical reading cue',(-4.48,y-.34,.245),(.44,.07,.027),col,.004)
            o['moves'].append((b,1.2+.65*j,0,0))
    elif k=='verify':
        floor(paper);lights(True);flatcam(scale=15)
        box('Unprinted mock envelope',(-3.5,.77,.13),(4.87,2.7,.21),lilac,.038)
        title('REQUEST',-5.4,.51,.245,.63,ink)
        circle=roundish('Second source, independent',(.82,-.62,.20),1.83,.34,teal)
        o['moves'].append((circle,.40,0,.08))
        title('CHECK',3.04,-.35,.076,.78,ink)
        plane_caption('USE A SEPARATE, TRUSTED CHANNEL.',-5.30,-2.56,.058,.38,ink,'Medium')
    elif k=='window':
        floor(ink);lights();camera((.2,-6.0,12.2),(0,0,.24),42)
        box('Lit inner window',(0,.09,.19),(10.55,3.79,.15),cobalt,.021)
        o['moves'].append((box('Left shutter',(-6.34,.09,.36),(5.21,4.17,.30),violet,.03),1.66,0,.04))
        o['moves'].append((box('Right shutter',(6.34,.09,.36),(5.21,4.17,.30),violet,.03),-1.66,0,.04))
        title('LESS WARNING',-3.98,.06,.301,.85,white)
        plane_caption('MORE PRESSURE ON THE SAME SYSTEMS.',-4.19,-1.34,.274,.32,white,'Medium')
    elif k=='response':
        floor(lilac);lights();flatcam(scale=15)
        for j,(name,shade) in enumerate([('LIMIT ACCESS',cobalt),('ENABLE A FAST RESPONSE',teal),('VERIFY THE FACTS',violet)]):
            y=1.93-j*1.83
            z=.18+j*.03
            if j==2:
                p=box('Editorial check slab',(.19,y,z),(11.3,1.25,.25),shade,.036)
            else:
                p=box('Separate response principle',(-.25+j*.25,y,z),(10.68+j*.30,1.25,.25),shade,.043)
            t=plane_caption(name,-4.97,y-.11,z+.137,.47,white)
            o['reveal'] += [(p,j*95),(t,j*95)]
    elif k=='question':
        floor(paper);lights(True);camera((0,-5.55,12.3),(0,0,.22),42)
        box('Closing question paper',(.11,0,.12),(10.12,5.12,.22),paper,.023)
        title('WHAT DID',-4.15,1.09,.25,.68,ink)
        title('INVESTIGATORS',-4.15,.18,.25,.67,ink)
        title('ACTUALLY OBSERVE?',-4.15,-.74,.25,.73,cobalt)
        o['moves'].append((box('Editorial emphasis',(-3.08,-1.03,.256),(2.14,.055,.011),warm,.004),1.33,0,0))
    elif k=='outTitle':
        floor(violet);lights(True);flatcam(scale=15)
        title('MORE TIME',-5.36,.63,.054,1.05,white)
        title('OR LESS?',-5.36,-.63,.055,1.05,lilac)
        plane_caption('AVERO',-5.29,-2.49,.052,.39,white,'Medium')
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
