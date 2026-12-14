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
def scene_for(k):
    drop()
    sc=bpy.context.scene
    sc.view_settings.view_transform='AgX'; sc.world.color=(.055,.055,.065)
    o={'moves':[],'reveal':[]}
    if k.startswith('live'):
        sc.view_settings.view_transform='Standard'
        flatcam(scale=16)
        pic, o['node']=cardframe(MEDIA/f'{k}-000001.jpg')
        box('Lower third',(-4.39,-3.87,.035),(7.23,.58,.05),plate_ink,.008)
        plane_caption('ILLUSTRATION  /  DC3 LAB FOOTAGE',-7.53,-4.00,.075,.43,plate_white)
    elif k=='direction':
        floor(ink); lights(); camera((-.9,-6.8,11.3),(0,0,.24),39)
        for j in range(10):
            box('Desk rib',(-5.4+j*1.1,1.22,-.018),(.09,3.8,.08),muted,.009)
        box('Physical direction console',(-.4,.15,.44),(7.7,3.7,.73),cobalt,.10)
        box('Recessed face',(-.4,.26,.81),(7.42,3.22,.13),lilac,.043)
        title('HUMAN',-3.54,.48,.89,.92,ink)
        title('DIRECTION',-3.54,-.58,.89,.92,ink)
        o['moves'].append((roundish('Pressure dial',(2.75,.15,.97),.46,.21,lime),0,0,.10))
    elif k=='separate':
        floor(paper);lights(True);flatcam(scale=15)
        plane_caption('WHAT THE REPORT DOES NOT ESTABLISH',-6.57,2.52,.012,.39,ink)
        box('Report square',(-3.41,.03,.24),(5.62,3.64,.40),lilac,.036)
        disk=roundish('Proof disc',(3.67,.03,.23),2.02,.37,teal)
        o['moves'].append((disk,0,0,.16))
        plane_caption('REPORTED',-5.48,.29,.45,.53,ink)
        plane_caption('FINDING',-5.48,-.41,.45,.53,ink)
        plane_caption('VERIFIED',2.30,.29,.59,.48,white)
        plane_caption('FACT',2.30,-.41,.59,.48,white)
    elif k=='source':
        floor(violet);lights(True);camera((0,-4.8,11.8),(0,0,.13),40)
        box('Report first folio',(.05,.13,.17),(10.05,5.25,.25),paper,.012)
        wing=box('Lifted cover edge',(4.62,.16,.54),(1.17,5.19,.15),lilac,.02)
        wing.rotation_euler.y=-.39; o['moves'].append((wing,.13,0,.18))
        title('ANTHROPIC',-4.2,.37,.31,.89,ink)
        plane_caption('INCIDENT REPORT  /  NOVEMBER 2025',-4.12,-.79,.31,.34,muted,'Medium')
    elif k=='count':
        floor(lilac);lights();flatcam(scale=15)
        title('~30',-6.27,-.55,.09,2.08,cobalt)
        plane_caption('ORGANIZATIONS TARGETED',-6.23,-1.48,.09,.38,ink)
        plane_caption('ANTHROPIC  /  REPORTED FIGURE',-6.21,-2.36,.09,.28,muted,'Medium')
        for q in range(30):
            x=1.28+.85*(q%6);y=1.67-.79*(q//6)
            block=box('Approximate count marker',(x,y,.17),(.57,.53,.30),cobalt,.032)
            o['reveal'].append((block,5+2*q))
    elif k=='subset':
        floor(violet);lights(True);camera((.26,-5.7,12.0),(0,0,.1),40)
        box('Matte chart body',(0,.05,.20),(11.6,4.78,.30),ink,.035)
        o['moves'].append((box('Amber edge lit rule',(0,1.69,.363),(10.44,.073,.018),warm,.006),0,.13,0))
        title('A SMALL NUMBER',-5.05,.17,.367,.79,white)
        plane_caption('SUCCESSFUL INTRUSIONS REPORTED BY ANTHROPIC',-4.97,-1.02,.37,.33,white,'Medium')
    elif k=='assessment':
        floor(paper);lights(True);flatcam(scale=15)
        plane_caption('THE COMPANY’S ATTRIBUTION',-6.10,2.4,.075,.35,ink)
        w=box('Raised attribution band',(0,.34,.21),(12.48,1.66,.35),teal,.027)
        label_o=title('ANTHROPIC’S ASSESSMENT',-5.55,.15,.395,.72,white)
        o['moves'] += [(w,.51,0,0),(label_o,.51,0,0)]
        plane_caption('NOT AN INDEPENDENTLY VERIFIED IDENTITY',-6.1,-1.4,.056,.38,ink,'Medium')
    elif k=='distinct':
        floor(cobalt);lights();flatcam(scale=15)
        title('TARGETS',-6.48,.3,.085,1.12,white)
        title('BREACHES',.25,.3,.085,1.12,white)
        v=title('≠',-.96,.31,.085,1.07,lime);o['reveal'].append((v,8))
        plane_caption('ABOUT 30 WAS THE NUMBER TARGETED.',-6.42,-.96,.07,.35,white,'Medium')
    elif k in ('memo','public'):
        floor(ink);lights(True);camera((-.24,-5.15,11.12),(0,0,.2),38)
        box('Paper prop',(.04,.04,.16),(9.72,5.60,.27),paper,.018)
        for j in range(6):
            box('Meaningless print line',(-.4,1.39-.47*j,.302),(6.05-.23*j,.040,.011),soft,.002)
        plane_caption('ILLUSTRATION  /  RECONSTRUCTED PROP',-4.11,1.91,.307,.30,ink,'Medium')
        if k=='memo':
            o['moves'].append((box('Blank acetate cover',(.23,.18,.36),(6.99,2.83,.07),mint,.021),0,.24,.14))
        else:
            title('PUBLIC',-2.67,-.39,.31,1.34,teal)
    elif k=='confidence':
        floor(ink);lights();camera((.25,-5.7,12.4),(0,0,.18),39)
        title('CONFIDENCE',-5.45,1.18,.08,1.10,lilac)
        box('Occluding wall',(.31,.43,.63),(10.61,.11,1.19),violet,.018)
        title('IS NOT EVIDENCE',-5.47,-.74,.10,.95,white)
    elif k=='check':
        floor(paper);lights(True);flatcam(scale=15)
        plane_caption('A HUMAN STILL HAS TO CHECK.',-6.45,2.38,.05,.48,ink)
        for x,m,line in [(-3.46,teal,'CHECK THE EVIDENCE'),(3.41,cobalt,'ESCALATE IF VERIFIED')]:
            slab=box('Independent review strip',(x,.05,.17),(5.93,2.07,.27),m,.035)
            t=plane_caption(line,x-2.41,-.09,.316,.38,white,'Medium')
            o['moves'] += [(slab,0,.19,0),(t,0,.19,0)]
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
    if mode!=k: mode=k; info=scene_for(mode)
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
