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

def surface(art,xy,z,w,h):
    return cardframe(MEDIA/art,xy,z,w,h)[0]
def made_row(txt,x,y,z,size,m=ink):
    return label(txt,(x,y,z),size,m,'SemiBold',True)
def build_case(k):
    drop(); sc=bpy.context.scene
    sc.view_settings.view_transform='Standard'
    sc.world.color=(.075,.07,.08)
    o={}
    if k=='bridge':
        floor(ink);lights();flatcam(scale=13.7)
        made_row('THREE RESPONSES',-5.73,1.05,.05,1.07,white)
        made_row('ONE REUTERS REPORT',-5.65,-.04,.05,.33,lilac)
        box('Source guide',(-4.3,-.59,.05),(2.62,.038,.03),lime,.004)
    elif k=='deere':
        floor(paper);lights(True);flatcam(scale=13.7)
        o['photo']=surface('deere.jpg',(-2.70,.03),.035,7.36,5.52)
        box('Deere response strip',(3.91,.15,.07),(4.59,6.12,.10),ink,.008)
        made_row('DEERE',1.97,1.66,.14,.66,white)
        made_row('NO INDICATION',1.99,.52,.14,.39,mint)
        label('of sensitive data access',(1.99,-.10,.14),.29,white,'Medium',True)
        label('Product photo, not incident footage',(-6.19,-3.40,.10),.43,read_ink,'SemiBold',True)
        label('JoachimKohler-HB / CC BY-SA 4.0',(-6.19,-2.94,.10),.37,read_ink,'Medium',True)
    elif k=='shark':
        floor(mint);lights();flatcam(scale=13.7)
        box('Brand paper on table',(0,1.03,.04),(10.9,3.55,.14),white,.018)
        surface('sharkninja.png',(-.01,1.03),.12,8.00,1.87)
        made_row('STANDALONE SUPPORT PAGE',-5.26,-1.47,.05,.59,ink)
        label('Company says the threat was contained.',(-5.23,-2.22,.05),.43,read_ink,'Medium',True)
    elif k=='cummins':
        floor(violet);lights(True);flatcam(scale=13.7)
        o['photo']=surface('cummins.jpg',(3.09,.51),.045,6.87,4.36)
        made_row('CUMMINS',-6.02,1.91,.10,.65,white)
        made_row('POTENTIAL',-6.00,.55,.10,.46,lime)
        made_row('THIRD-PARTY SITE',-6.00,-.05,.10,.42,white)
        label('Company said it was investigating.',(-6.00,-.68,.10),.292,white,'Regular',True)
        label('Corporate exhibit, not incident footage',(-.24,-2.36,.10),.43,read_white,'SemiBold',True)
        label('Photo: Jeff Hart / CC BY 2.0',(-.24,-2.88,.10),.37,read_white,'Medium',True)
    elif k=='out':
        floor(ink);lights();flatcam(scale=13.7)
        made_row('DIFFERENT SCOPES',-5.99,2.50,.11,.73,white)
        for j,(n,t,m) in enumerate((
            ('DEERE','No indication of sensitive data access',mint),
            ('SHARKNINJA','Standalone support page',lilac),
            ('CUMMINS','Potential incident on third-party site',lime))):
            y=1.1-j*1.1
            box('Dividing rule',(0,y-.44,.01),(11.84,.020,.023),muted,.002)
            made_row(n,-5.89,y,.06,.37,m)
            label(t,(-2.62,y,.06),.365,white,'Medium',True)
        label('Company statements reported by Reuters / 19 Oct 2026',(-5.88,-2.48,.06),.256,lilac,'Regular',True)
    return o

def animate_case(k,info,i,r):
    cam=bpy.context.scene.camera
    c=ease((i-r['start'])/max(1,r['stop']-r['start']-1))
    cam.data.ortho_scale=13.7-(.13 if k in ('bridge','out','shark') else .24)*c
    if 'photo' in info:
        info['photo'].location.y=(.03 if k=='deere' else .51)+.06*c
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
        info=build_case(mode)
    animate_case(mode,info,i,row)
    sc.render.filepath=str(OUT/f"f{i:06d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"AVERO frame {i} {mode}",flush=True)
