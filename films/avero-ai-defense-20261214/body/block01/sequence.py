import bpy, math, sys
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]/'opening'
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
"""First approved-continuity body block: original editorial reconstructions, not attack evidence."""
amber=mat('amber enamel','FFBC45',.43,.05)

def body01(k):
    drop()
    sc=bpy.context.scene
    sc.view_settings.view_transform='AgX'; sc.world.color=(.043,.038,.053)
    out={}
    if k=='pivot':
        floor(violet); lights()
        box('Folded edge - foreground',(-4.9,-1.8,.20),(2.0,5.1,.42),ink,.03)
        for j in range(4):
            box('Edge of paper %d'%j,(.30+j*.09,.3+j*.08,.05+j*.11),(9.8,4.76,.14),soft if j<3 else paper,.016)
        label('THE ECONOMICS',(-3.85,1.30,.483),.76,ink,'SemiBold',True,.012)
        label('REUTERS REPORTING  /  OCT 19, 2026',(-3.86,-1.20,.483),.29,muted,'Medium',True)
        out['bar']=box('Amber underline',(-2.20,-.77,.488),(3.33,.047,.027),amber,.002)
        camera((-.7,-5.7,13.3),(0,0,.26),42)
    elif k=='scale':
        floor(ink); lights()
        for row in range(5):
            for col in range(9):
                x=-.6+col*.57;y=-1.42+row*.68;ht=.13+.12*((row+2*col)%4)
                box('Abstract group — no unit scale',(x,y,ht/2),(.42,.41,ht),lilac if row<2 else cobalt,.011)
        box('Full-size printed claim',(-2.45,.13,.06),(5.4,6.20,.22),paper,.012)
        label('REUTERS  /  OCT 19, 2026',(-4.69,2.50,.174),.29,muted,'Medium',True)
        out['hero']=label('100+',(-4.72,-.54,.174),1.37,cobalt,'SemiBold',True,.031)
        label('COMPANIES',(-4.69,-1.51,.174),.43,ink,'SemiBold',True)
        label('SITES REPORTED AFFECTED',(-4.69,-2.14,.174),.28,ink,'Medium',True)
        camera((.82,-4.5,13.0),(0,0,.23),43)
    elif k=='limits':
        floor(paper);lights(True);flatcam(scale=13.7)
        label('WHAT THE NUMBER DOES NOT SHOW',(-5.96,2.55,.03),.36,ink,'SemiBold',True)
        a=label('CORPORATE NETWORKS BREACHED',(-5.18,1.0,.03),.52,ink,'SemiBold',True)
        b=label('DATABASES STOLEN',(-5.18,-.25,.03),.52,ink,'SemiBold',True)
        d=label('CUSTOMERS AFFECTED',(-5.18,-1.50,.03),.52,ink,'SemiBold',True)
        marks=[]
        for j,y in enumerate((1.10,-.15,-1.40)):
            o=box('Not inferred %d'%j,(-5.67,y,.012),(.38,.063,.05),warm,.006);marks.append(o)
        out['terms']=[(a,marks[0]),(b,marks[1]),(d,marks[2])]
    elif k=='meaning':
        floor(violet);lights(True)
        box('Printed result',(.3,.04,.16),(9.7,4.8,.26),cobalt,.025)
        label('REPORTED REACH',(-3.98,.17,.296),.8,white,'SemiBold',True,.012)
        label('ONE CAMPAIGN',(-3.96,-1.07,.296),.36,amber,'Medium',True)
        out['crease']=box('Exposed paper edge',(4.92,0,.303),(.048,4.40,.028),lilac,.003)
        camera((.16,-5.10,13.7),(.1,.1,.22),45)
    out['cam']=tuple(sc.camera.location)
    return out

def body01_advance(mode,info,t,l,n,i):
    cam=bpy.context.scene.camera
    x,y,z=info['cam']
    if mode=='pivot':
        cam.location=(x+.12*ease(l),y+.38*ease(l),z-.36*ease(l))
        info['bar'].scale.x=max(.005,ease((i-1810)/24))
    elif mode=='scale':
        cam.location=(x-.46*ease(l),y+.19*ease(l),z-.37*ease(l))
        info['hero'].hide_render=i < 2037
    elif mode=='limits':
        for pair,mark in zip(info['terms'],[2096,2195,2270]):
            for o in pair:o.hide_render=i<mark
    elif mode=='meaning':
        cam.location=(x+.28*ease(l),y+.34*ease(l),z-.28*ease(l))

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
        info=body01(mode)
    body01_advance(mode,info,(i-row["start"])/30,(i-row["start"])/max(1,row["stop"]-row["start"]-1),row,i)
    sc.render.filepath=str(OUT/f"f{i:06d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"AVERO frame {i} {mode}",flush=True)
