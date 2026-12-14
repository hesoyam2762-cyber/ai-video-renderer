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
        box('Lower third',(-3.85,-3.87,.035),(8.3,.62,.05),plate_ink,.008)
        plane_caption(row['credit'],-7.53,-4.00,.075,.39,plate_white)
    elif k=='unitSource':
        floor(ink); lights(True);camera((.6,-6.0,12.2),(0,0,.1),40)
        box('Stiff source jacket',(0,0,.15),(10.9,5.05,.26),cobalt,.055)
        folio=box('Raised cotton study sheet',(.33,0,.47),(8.3,4.55,.14),paper,.012)
        folio.rotation_euler.z=-.036
        title('UNIT 42',-3.42,.61,.56,1.22,ink)
        plane_caption('PALO ALTO NETWORKS',-3.42,-.49,.56,.45,ink)
        plane_caption('CASE REPORT  /  EDITORIAL SUMMARY',-3.42,-1.23,.56,.30,muted,'Medium')
    elif k=='caseClock':
        floor(paper);lights(True);flatcam(scale=15)
        divider=box('Comparison separator',(0,0,.035),(.059,4.7,.03),warm,.003)
        title('WEEKS',-6.02,.08,.08,.92,ink)
        plane_caption('INVESTIGATORS’ COMPARISON',-6.01,-.74,.07,.29,ink)
        right=title('<10 HOURS',.6,.08,.08,.86,teal)
        cap=plane_caption('TIME IN THIS CASE',.64,-.74,.07,.29,ink)
        o['reveal'] += [(right,65),(cap,65)]
        plane_caption('UNIT 42  /  ONE CASE, NOT A GENERAL DEADLINE',-5.99,-2.16,.057,.33,ink,'Medium')
    elif k=='report':
        floor(lilac);lights();camera((.4,-5.7,12.1),(.1,0,.32),41)
        for j in range(20):
            p=box('Representational group of paper sheets',(2.43,.26,.09+j*.043),(4.1,3.8,.038),paper if j%3 else soft,.006)
            if j>15:o['moves'].append((p,0,.17,.10))
        n=title('80',-4.9,.05,.06,2.14,cobalt);o['reveal'].append((n,63))
        z=plane_caption('PAGES, PER UNIT 42',-4.89,-.95,.067,.40,ink);o['reveal'].append((z,63))
        plane_caption('ILLUSTRATION  /  CONTENTS NOT SHOWN',-4.89,-1.62,.067,.31,ink,'Medium')
    elif k=='defensePair':
        floor(violet); lights(True);flatcam(scale=15)
        for x,m,word in [(-3.4,teal,'DETECT CHANGE'),(3.4,cobalt,'LIMIT IMPACT')]:
            disc=roundish('Distinct defensive objective',(x,.05,.14),2.15,.22,m)
            t=plane_caption(word,x-1.63,-.12,.265,.36,white)
            o['moves'] += [(disc,0,.22,0),(t,0,.22,0)]
        plane_caption('WHAT THE RESPONSE TEAM NEEDS TO DO',-6.40,-2.70,.05,.35,white)
    elif k=='own':
        floor(paper); lights(True);camera((.40,-5.2,12.1),(0,0,.28),42)
        for j,(col,word) in enumerate([(teal,'LIMIT ACCESS'),(violet,'ASSIGN AN OWNER')]):
            x=.10+(.25 if j else -.23); y=1.18-2.02*j; z=.30+j*.16
            key=box('Physical ownership layer',(x,y,z),(9.63,1.53,.39),col,.045)
            t=title(word,-4.15,y-.19,z+.208,.56,white)
            o['moves'] += [(key,.30 if j else -.20,0,.06),(t,.30 if j else -.20,0,.06)]
    elif k=='extreme':
        floor(ink);lights();flatcam(scale=15)
        roundish('Dial insert',(-2.20,.10,.17),3.12,.25,violet)
        title('27',-3.98,-.31,.31,2.30,white)
        plane_caption('SECONDS',.99,.64,.06,.64,lime)
        plane_caption('FASTEST OBSERVED',.99,-.26,.06,.48,white)
        plane_caption('CROWDSTRIKE  /  2026 GLOBAL THREAT REPORT',.99,-1.10,.06,.26,white,'Medium')
    elif k=='average':
        floor(lilac);lights();flatcam(scale=15)
        box('Minute comparison channel',(-.18,-.79,.188),(11.3,.115,.10),ink,.012)
        p=box('Physical marker',(-5.4,-.79,.277),(.28,.65,.14),teal,.027)
        o['moves'].append((p,5.35,0,0))
        title('29 MIN',-5.50,.54,.08,1.31,cobalt)
        plane_caption('AVERAGE BREAKOUT TIME',-5.41,-1.59,.08,.42,ink)
        plane_caption('CROWDSTRIKE  /  2026 GLOBAL THREAT REPORT',-5.41,-2.15,.08,.27,ink,'Medium')
    elif k=='yearGrowth':
        floor(teal);lights();camera((0,-5.6,12.6),(0,0,.19),39)
        box('Pressed statistic rail',(.15,.16,.13),(10.55,5.43,.23),paper,.04)
        title('+89%',-4.36,.40,.265,1.44,ink)
        plane_caption('OBSERVED ACTIVITY BY AI-ENABLED ACTORS',-4.29,-.89,.27,.39,ink)
        plane_caption('YEAR OVER YEAR  /  CROWDSTRIKE REPORT',-4.29,-1.56,.27,.29,ink,'Medium')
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
