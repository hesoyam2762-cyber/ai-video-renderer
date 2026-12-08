import bpy, math, sys
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[-1]);p.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(n,c,rough=.6,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=rough;s.inputs['Metallic'].default_value=metal;return m
dark=mat("Oxidized aluminum",(.105,.099,.085),.49,.62);tread=mat("Traction ribs",(.21,.185,.146),.44,.44);hub=mat("Machined hub",(.39,.30,.21),.39,.65)
def place(target,loc):
 target.location=loc
 target.rotation_euler=(-target.location).to_track_quat('-Z','Y').to_euler()
def cylinder(r,depth,loc,mt):
 bpy.ops.mesh.primitive_cylinder_add(vertices=80,radius=r,depth=depth,location=loc,rotation=(math.pi/2,0,0));o=bpy.context.object;o.data.materials.append(mt);m=o.modifiers.new('Machined edges','BEVEL');m.width=.026;m.segments=3;o.modifiers.new('Normals','WEIGHTED_NORMAL');return o
cylinder(1.02,.52,(0,0,0),dark);cylinder(.78,.1,(0,-.31,0),dark);cylinder(.48,.11,(0,-.38,0),hub);cylinder(.22,.15,(0,-.43,0),tread)
for i in range(34):
 a=i*math.tau/34
 bpy.ops.mesh.primitive_cube_add(size=1,location=(1.017*math.sin(a),0,1.017*math.cos(a)),rotation=(0,a,0));o=bpy.context.object;o.scale=(.048,.58,.085);o.data.materials.append(tread)
for i in range(10):
 a=i*math.tau/10;cylinder(.039,.055,(.64*math.sin(a),-.4,.64*math.cos(a)),hub)
scene=bpy.context.scene
bpy.ops.object.camera_add();c=bpy.context.object;place(c,(1.6,-6.8,1.05));c.data.type='ORTHO';c.data.ortho_scale=2.91;scene.camera=c
for loc,energy,sz,col in [((-3,-4,5),430,4,(1,.72,.48)),((4,1,1.8),360,3,(.8,.85,1)),((0,-4,1),75,4,(1,.9,.72))]:
 bpy.ops.object.light_add(type='AREA');l=bpy.context.object;place(l,loc);l.data.energy=energy;l.data.size=sz;l.data.color=col
scene.render.engine='CYCLES';scene.cycles.samples=20;scene.cycles.use_denoising=False;scene.render.film_transparent=True
scene.render.resolution_x=850;scene.render.resolution_y=850;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.filepath=str(p/'wheel.png')
bpy.ops.render.render(write_still=True)
