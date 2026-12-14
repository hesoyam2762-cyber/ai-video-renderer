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


def emit_caption(name,h):
    m=bpy.data.materials.new(name);m.use_nodes=True
    g=m.node_tree;g.nodes.clear()
    e=g.nodes.new('ShaderNodeEmission');e.inputs['Color'].default_value=(*rgb(h),1)
    o=g.nodes.new('ShaderNodeOutputMaterial');g.links.new(e.outputs[0],o.inputs['Surface'])
    return m
read_white=emit_caption('Fixed contrast caption white','F0F5FF')
read_ink=emit_caption('Fixed contrast caption ink','171625')

def workbench(k):
    drop(); sc=bpy.context.scene; sc.view_settings.view_transform='AgX'; sc.world.color=(.05,.05,.06)
    o={}
    if k.startswith('live'):
        sc.view_settings.view_transform='Standard'
        flatcam(scale=16)
        pic,node=cardframe(MEDIA/f'{k}-000001.jpg',(0,0),0,16,9)
        o['node']=node
        box('Source lower third',(-4.28,-3.93,.035),(7.23,.62,.055),read_ink,.008)
        label('ILLUSTRATION  /  DC3 LAB FOOTAGE',(-7.52,-4.02,.075),.43,read_white,'SemiBold',True)
    elif k=='scale':
        floor(paper);lights(True)
        box('Heavy open work tray',(0,.10,.10),(10.9,5.2,.23),violet,.055)
        box('Small demand token',(-3.8,.30,.265),(1.72,.92,.35),teal,.052)
        label('ONE TRY',(-4.48,.19,.46),.29,white,'SemiBold',True)
        o['rows']=[]
        for j in range(5):
            item=box('Review stack layer %d'%j,(2.3,.16,.28+j*.14),(3.25,2.50,.11),cobalt if j%2 else lilac,.022)
            o['rows'].append(item)
        label('SOMEONE HAS TO LOOK',(-3.49,-1.7,.245),.47,white,'SemiBold',True)
        camera((.5,-5.7,12.4),(0,.1,.24),43)
    elif k=='queue':
        floor(ink);lights();flatcam(scale=14.7)
        label('MONDAY MORNING',(-6.51,2.38,.05),.51,white,'SemiBold',True)
        label('REVIEW QUEUE',(-6.49,1.66,.05),.28,lilac,'Medium',True)
        o['tabs']=[]
        for j in range(8):
            x=-5.90+j*1.54
            tab=box('Editorial nonnumeric queue slot',(x,.12,.19),(1.17,1.8,.33),paper if j<5 else lilac,.020)
            box('Tray slot',(x,.12,.022),(1.23,1.86,.084),violet,.014)
            o['tabs'].append(tab)
        label('Even a false alarm takes time to check.',(-6.49,-2.36,.05),.35,white,'Regular',True)
    elif k=='bill':
        floor(violet);lights(True)
        box('Paper end-on',(.14,.02,.17),(10.1,5.8,.29),paper,.023)
        o['firstBeat']=label('THE COST OF SCALE',(-4.45,.12,.322),.68,ink,'SemiBold',True,.008)
        o['extra']=label('MORE WORK FOR EVERYONE ELSE',(-4.45,.12,.322),.50,ink,'SemiBold',True,.008)
        o['question1']=label('WHO PAYS FOR',(-4.45,1.05,.322),.73,ink,'SemiBold',True,.012)
        o['question2']=label('UNCERTAINTY?',(-4.45,-.03,.322),.94,cobalt,'SemiBold',True,.018)
        o['rule']=box('Amber underline',(-2.51,-.47,.34),(3.86,.06,.018),warm,.006)
        camera((.0,-5.2,12.0),(.05,0,.24),41)
    o['cam']=tuple(sc.camera.location)
    return o

def move_workbench(mode,info,t,l,n,i):
    cam=bpy.context.scene.camera
    x,y,z=info['cam']
    if mode.startswith('live'):
        node=info['node']; old=node.image
        path=MEDIA/f"{mode}-{i-n['start']+1:06d}.jpg"
        if not path.is_file(): raise FileNotFoundError(path)
        node.image=bpy.data.images.load(str(path),check_existing=True)
        if old!=node.image and old.users==0: bpy.data.images.remove(old)
    if mode=='scale':
        cam.location=(x-.33*ease(l),y+.34*ease(l),z-.39*ease(l))
        for j,o in enumerate(info['rows']):
            o.hide_render=t<.30+j*.25
    if mode=='queue':
        for j,o in enumerate(info['tabs']):
            o.hide_render=i<n['start']+8*j
    if mode=='bill':
        cam.location=(x+.2*ease(l),y+.18*ease(l),z-.24*ease(l))
        info['firstBeat'].hide_render=i>=4063
        info['extra'].hide_render=not 4063<=i<4228
        info['question1'].hide_render=i<4228
        info['question2'].hide_render=i<4228
        info['rule'].hide_render=i<4267
        info['rule'].scale.x=max(.01,ease((i-4267)/16))
sc=bpy.context.scene
sc.render.engine="CYCLES"
sc.cycles.samples=6
sc.cycles.use_denoising=True
sc.render.resolution_x=1920
sc.render.resolution_y=1080
sc.render.resolution_percentage=100
sc.render.fps=30
sc.render.image_settings.file_format="PNG"
sc.render.image_settings.color_mode="RGB"
sc.render.threads_mode="FIXED"
sc.render.threads=4
mode=None
for i in range(FIRST,LAST+1):
    row=next(x for x in SCHED["scenes"] if x["start"]<=i<x["stop"])
    if mode!=row["id"]:
        mode=row["id"]
        info=workbench(mode)
    move_workbench(mode,info,(i-row["start"])/30,(i-row["start"])/max(1,row["stop"]-row["start"]-1),row,i)
    sc.render.filepath=str(OUT/f"f{i:06d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"AVERO frame {i} {mode}",flush=True)
