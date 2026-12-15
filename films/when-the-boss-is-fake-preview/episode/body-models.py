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
# Light passes, physical verification tiles, and a purchase boundary. These are editorial metaphors.
def set_stage(key):
 s=init();c=camera(s,(.3,-8.6,13),(0,.3,0),12.65)
 field=mat('Warm matte paper',(183,168,139),.57)
 deep=mat('Ceramic midnight',(17,42,71),.37)
 blue=mat('Ice-coated ceramic',(46,114,169),.29,.19)
 edge=mat('Contact brass',(131,89,32),.34,.33)
 cube('neutral stage',(0,0,-.18),(24,17,.36),field,.12)
 light('warm key',(-4,-2,7),(0,0,0),1740,6,(1,.85,.67))
 light('soft blue fill',(5,2,6),(0,0,0),720,5,(.63,.8,1))
 return s,deep,blue,edge
def tiles():
 s,n,b,e=set_stage('overview')
 for j in range(3):
  x=1.35+j*1.72;y=1.21-j*.39
  cube('ceramic tile',(x,y,.30),(1.54,2.2,.51),n,.12)
  cylinder('status marker',(x,y,.61),.38,.13,b)
  for k in range(3):
   cube('type channel',(x,y-.55-.15*k,.562),(1.06-.22*k,.030,.016),e,.014)
 render(s,'native-checks')
 return points(s,[(1.35+j*1.72,1.21-j*.39,.69) for j in range(3)])
def boundaries():
 s,n,b,e=set_stage('permissions')
 cube('base',(2.30,.3,.2),(6.1,4.0,.38),n,.15)
 cube('funding plane',(2.3,.3,.60),(4.9,3.02,.37),b,.16)
 cube('gate',(3.4,.3,1.0),(.17,4.1,.22),e,.065)
 render(s,'native-boundary');return points(s,[(.6,.32,.82),(3.44,.32,1.12),(5.14,.32,.46)])
def dual():
 s,n,b,e=set_stage('contrast')
 cube('data object',(1.0,1.2,.25),(2.3,1.6,.49),b,.12)
 cube('money object',(3.6,-.6,.26),(2.3,1.6,.52),n,.12)
 for x,y in [(1.0,1.2),(3.6,-.6)]:
  for j in range(4):cube('etched line',(x,y-.30+j*.19,.525),(1.50-.16*j,.04,.018),e,.016)
 render(s,'native-dual');return points(s,[(1,1.2,.53),(3.6,-.6,.53)])
P={'checks':tiles(),'boundary':boundaries(),'dual':dual()}
(dst/'body-physical.json').write_text(json.dumps(P,indent=2))
