import bpy, math, sys, json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
dst=Path(sys.argv[sys.argv.index('--')+1]);dst.mkdir(exist_ok=True,parents=True)
W,H=1920,1080
def rgb(v): return tuple(k/255 for k in v)
def mat(name,c,rough=.44,met=.0):
    m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*rgb(c),1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=met
    return m
def cube(name,where,scale,material,bevel=.04):
    bpy.ops.mesh.primitive_cube_add(size=1,location=where);o=bpy.context.object;o.name=name;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material)
    if bevel:
        m=o.modifiers.new('machined edge','BEVEL');m.width=bevel;m.segments=3;m=o.modifiers.new('weighted normals','WEIGHTED_NORMAL')
    return o
def cylinder(name,where,r,dep,material,kind='flat'):
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=dep,location=where,rotation=(math.pi/2,0,0) if kind=='upright' else (0,0,0))
    o=bpy.context.object;o.name=name;o.data.materials.append(material);m=o.modifiers.new('edge','BEVEL');m.width=.035;m.segments=3
    return o
def init():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.world=bpy.data.worlds.new('Studio');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.24,.34,.44,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.31
    s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=False;s.render.resolution_x=W;s.render.resolution_y=H;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=11
    s.view_settings.view_transform='AgX';s.render.film_transparent=False
    return s
def aim(o,to):o.rotation_euler=(Vector(to)-o.location).to_track_quat('-Z','Y').to_euler()
def camera(s,loc,to,scale):
    bpy.ops.object.camera_add(location=loc);c=bpy.context.object;aim(c,to);c.data.type='ORTHO';c.data.ortho_scale=scale;s.camera=c;return c
def light(name,where,to,power,size,color):
    bpy.ops.object.light_add(type='AREA',location=where);o=bpy.context.object;o.name=name;aim(o,to);o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color
def render(s,name):
    s.render.filepath=str(dst/(name+'.png'));bpy.ops.render.render(write_still=True)
def points(s,coords):
    bpy.context.view_layer.update()
    return [[round(p.x*W,3),round((1-p.y)*H,3)] for p in (world_to_camera_view(s,s.camera,Vector(w)) for w in coords)]
s=init(); c=camera(s,(.3,-6.8,12.4),(0,.2,0),12.8)
stone=mat('Warm uncoated stock',(193,169,135),.51);navy=mat('Anodized midnight blue',(13,39,76),.32,.30);blue=mat('Translucent lacquer cobalt',(24,71,157),.27,.20);slot=mat('Aperture blackened navy',(8,23,48),.43);brass=mat('Contact brass',(152,103,37),.29,.49)
cube('main warm surface',(0,0,-.17),(21,15,.34),stone,.08)
cube('count tray',(1.72,.10,.12),(6.1,4.2,.23),navy,.14)
pos=[]
for j in range(3):
 for i in range(5):
    x=-.53+1.12*i;y=1.35-1.30*j
    cube('seat '+str(i+j*5),(x,y,.238),(.95,.91,.05),slot,.075)
    cube('weight '+str(i+j*5),(x,y,.33),(.76,.67,.22),blue,.12)
    cube('light window '+str(i+j*5),(x-.19,y-.15,.445),(.15,.06,.012),brass,.012)
    pos.append((x-.19,y-.15,.45))
light('warm broad window',(-5,1,7),(0,0,0),1650,7,(1,.83,.62));light('blue accent',(5,-1,5),(2,0,0),680,4,(.46,.65,1))
render(s,'count'); meta={'count':points(s,pos)}
s=init();c=camera(s,(7,-9,4.3),(0,0,1.58),9.2)
wall=mat('Dark blue wall',(12,34,61),.65);floor=mat('Coated studio floor',(15,33,55),.40);metal=mat('Satin navy enamel',(16,51,86),.25,.57);rim=mat('Cobalt machined band',(20,55,111),.31,.47);amber=mat('Brass witness edge',(158,107,39),.28,.6)
cube('floor',(0,0,-.16),(30,28,.32),floor,.02)
cube('front wall',(0,.79,3.8),(15,.85,7.6),wall,.10)
cylinder('architectural surround',(.25,.16,2.38),2.27,.36,rim,'upright')
cylinder('symbolic vault face',(.25,-.11,2.38),1.99,.29,metal,'upright')
cylinder('inset face',(.25,-.275,2.38),1.75,.08,rim,'upright')
cube('warm bevel witness',(-1.43,-.315,2.38),(.040,.034,1.79),amber,.009)
light('key',(-3,-5,7),(0,0,2.5),1700,5,(.63,.8,1))
light('warm rim',(4,-4,4),(1,0,2),960,3,(1,.68,.38))
render(s,'vault')
meta['vault']=points(s,[(-1.43,-.33,1.48),(-1.43,-.33,3.27)])
(dst/'physical.json').write_text(json.dumps(meta,indent=2))
