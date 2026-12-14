"""AVERO PJM opening, native Blender shot authoring. All lengths are in scene units."""
import bpy, math, os, sys
from pathlib import Path
from mathutils import Vector
from math import radians as rad

MEDIA = Path(os.environ['PJM_MEDIA'])
RGB = {'white':'F3F4F8','ink':'171625','cobalt':'3658EE','lavender':'BDB1F4',
       'lime':'E1F05B','paper':'F7F1E7','coral':'E5573F','mint':'A9E9CC','pine':'14342E'}

def rgb(code):
    value = RGB.get(code,code)
    def lin(i):
        v=int(value[i:i+2],16)/255
        return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
    return tuple(lin(i) for i in (0,2,4))+(1,)

def mat(name,color,rough=.46,grain=0):
    m=bpy.data.materials.new(name);m.diffuse_color=rgb(color);m.use_nodes=True
    tree=m.node_tree;p=tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=rgb(color);p.inputs['Roughness'].default_value=rough
    if grain:
        noise=tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=185
        bump=tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=grain;bump.inputs['Distance'].default_value=.018
        tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);tree.links.new(bump.outputs['Normal'],p.inputs['Normal'])
    return m

def emit(name,color):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;n=t.nodes.new('ShaderNodeEmission')
    n.inputs['Color'].default_value=rgb(color);t.links.new(n.outputs[0],t.nodes.get('Material Output').inputs[0]);return m

def slab(name,xyz,size,m,rounding=.03):
    bpy.ops.mesh.primitive_cube_add(size=1,location=xyz);o=bpy.context.object;o.name=name
    o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if rounding:
        b=o.modifiers.new('Light catching edge','BEVEL');b.width=rounding;b.segments=4
        o.modifiers.new('Face-weighted normals','WEIGHTED_NORMAL')
    o.data.materials.append(m);return o

def text(value, xyz, size,m, weight='SemiBold',angle=0,center=False,extrude=0):
    c=bpy.data.curves.new(value,'FONT');c.body=value;c.size=size;c.font=bpy.data.fonts.load(str(MEDIA/(weight+'.ttf')),check_existing=True)
    c.align_x='CENTER' if center else 'LEFT';c.extrude=extrude;c.bevel_depth=min(extrude*.18,.003)
    o=bpy.data.objects.new(value,c);bpy.context.collection.objects.link(o);o.location=xyz;o.rotation_euler.z=rad(angle);o.data.materials.append(m);return o

def line(pts,m,width=.014):
    c=bpy.data.curves.new('Detail leader','CURVE');c.dimensions='3D';c.bevel_depth=width;c.bevel_resolution=3
    a=c.splines.new('POLY');a.points.add(len(pts)-1)
    for p,v in zip(a.points,pts):p.co=(*v,1)
    o=bpy.data.objects.new('Detail leader',c);bpy.context.collection.objects.link(o);o.data.materials.append(m);return o

def plane_image(path,width,center=(0,0,0),crop=None):
    img=bpy.data.images.load(str(path),check_existing=True);m=bpy.data.materials.new(path.name);m.use_nodes=True
    t=m.node_tree;texture=t.nodes.new('ShaderNodeTexImage');texture.image=img
    em=t.nodes.new('ShaderNodeEmission');t.links.new(texture.outputs['Color'],em.inputs[0]);t.links.new(em.outputs[0],t.nodes.get('Material Output').inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1,location=center);o=bpy.context.object;o.name=path.stem;o.scale=(width,width*img.size[1]/img.size[0],1);o.data.materials.append(m)
    return o

def light(name,xyz,energy,size,target):
    d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size
    o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=xyz;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()

def camera(xyz,target,width):
    d=bpy.data.cameras.new('AVERO');o=bpy.data.objects.new('AVERO',d);bpy.context.collection.objects.link(o);o.location=xyz
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=width;bpy.context.scene.camera=o;return o

def rack():
    camera((0,0,12),(0,0,0),14)
    plane_image(MEDIA/'rack.jpg',14.2,center=(0,-.18,0))
    # Position the leader on the upper-left rail; route along the opening and away from the face.
    plate=mat('Carbon fiber housing','pine');cream=emit('Mint lettering','mint')
    slab('Inset annotation',(-4.76,2.91,.1),(3.76,.69,.04),plate,.04)
    text('RACK CABLING',(-6.40,2.78,.15),.49,cream,'Medium')
    line([(-3,2.8,.15),(-2.62,2.63,.15),(-3.05,1.83,.15)],cream,.015)
    text('Illustration  /  JITC, Fort Huachuca',(-6.5,-3.50,.11),.23,emit('Annotation white','white'),'Medium')

def paper():
    camera((.35,-2.7,12),(0,0,0),13.2)
    ink=mat('Offset printing','ink',.9);cobalt=mat('Cobalt ink','cobalt',.84)
    slab('Lavender worktop',(0,0,-.29),(30,25,.48),mat('Satin lavender','lavender',.55,.08),.08)
    sheet=mat('Warm cotton paper','paper',.9,.42)
    for i in range(4):slab('Sheet edge',(-.22+i*.035,.17+i*.012,-.035+i*.036),(15.6,8.4,.032),sheet,.014)
    text('PJM INTERCONNECTION',(-5.9,2.68,.12),.34,ink,'Medium')
    text('Capacity auction',(-5.9,1.42,.12),1.09,ink)
    text('Bidding window',(-5.85,.57,.12),.54,ink,'Regular')
    text('DEC 09',(-5.87,-.80,.13),1.28,cobalt)
    text('DEC 15',(.44,-.80,.13),1.28,cobalt)
    line([(-2.08,-.47,.16),(-.02,-.47,.16)],ink,.018)
    text('Opened',(-5.83,-1.55,.12),.47,ink,'Regular')
    text('Deadline',(.48,-1.55,.12),.47,ink,'Regular')
    text('Source: PJM Inside Lines, December 9, 2026',(-5.85,-2.76,.12),.34,ink,'Regular')
    # Frosted acetate tab with a returning lip and localized contact shadow.
    tab=mat('Translucent coral acetate','FF694F',.20);p=tab.node_tree.nodes.get('Principled BSDF')
    p.inputs['Transmission Weight'].default_value=.62;p.inputs['IOR'].default_value=1.43
    # Folded acetate has two skins, a free leading edge and a shadow under its curl.
    xs=[-.72,-.42,.05,.70,1.40,2.15,2.72,3.0,3.18]
    zs=[.128,.129,.133,.14,.15,.19,.26,.38,.55]
    verts=[(x+.86,y-.99,z) for x,z in zip(xs,zs) for y in (-.10,.11)]
    mesh=bpy.data.meshes.new('Acetate foil');mesh.from_pydata(verts,[],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(xs)-1)])
    foil=bpy.data.objects.new('Translucent peeled proof strip',mesh);bpy.context.collection.objects.link(foil);foil.data.materials.append(tab)
    solid=foil.modifiers.new('Acetate thickness','SOLIDIFY');solid.thickness=.024
    edge=foil.modifiers.new('Rounded lip','BEVEL');edge.width=.015;edge.segments=3
    line([(-5.88,2.43,.13),(5.66,2.43,.13)],mat('Inked fine rule','B1ADC0'),.012)
    light('Soft box',(-4,5,8),1050,6,(0,0,0));light('Bounce',(5,1,7),480,8,(0,0,0))

def relief():
    camera((.34,-4.5,14),(0,.02,.15),14.1)
    floor=mat('Inked plum ground','272037',.69,.2);lilac=mat('Lilac pigment','lavender',.63,.22);blue=mat('Cobalt pigment','cobalt',.38,.20)
    slab('Floor',(0,0,-.29),(40,30,.4),floor,.04)
    text('Delivery begins',(-5.77,2.56,.01),.52,mat('Printed lavender','lavender'),'Medium')
    text('JUNE 2029',(-5.87,.79,.01),1.72,mat('Raised type','white'),extrude=.054)
    # Twelve stepped plates represent the actual months of one delivery year.
    for j in range(12):
        x=-5.18+j*.92
        slab('Delivery month '+str(j+1),(x,-.87,.16),(.81,1.11,.42),blue if j<7 else lilac,.065)
        line([(x-.28,-1.15,.38),(x+.26,-.66,.38)],mat('Fine impressed rule '+str(j),'8F94CE' if j<7 else 'D7CEF8'),.012)
    ink=mat('Small legend lettering','white')
    text('JUN',(-5.59,-2.11,.02),.44,ink,'Medium')
    text('2029',(-2.65,-2.10,.02),.48,mat('Violet label','lavender'),'Regular')
    text('2030', (2.25,-2.10,.02),.48,mat('Violet label 2','lavender'),'Regular')
    text('MAY',(4.43,-2.11,.02),.44,ink,'Medium')
    text('Each block = one calendar month',(-5.58,-2.89,.02),.37,ink,'Regular')
    light('Left soft daylight',(-5,2.5,7),1200,5,(0,0,.2));light('Rear violet highlight',(3.4,4.2,4.5),550,4,(0,0,.2))

def prepare():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=False
    w=bpy.data.worlds.new('Studio');w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=rgb('D7DCEB');w.node_tree.nodes['Background'].inputs[1].default_value=.26;s.world=w
    s.view_settings.view_transform='Standard';s.render.resolution_x=1920;s.render.resolution_y=1080
    s.render.resolution_percentage=int(os.environ.get('PJM_PERCENT','100'));s.render.image_settings.file_format='PNG';return s

if __name__=='__main__':
    s=prepare()
    scene_name=os.environ['PJM_ART']
    {'rack':rack,'paper':paper,'relief':relief}[scene_name]()
    s.render.filepath=os.environ['PJM_OUTPUT']
    bpy.ops.render.render(write_still=True)
