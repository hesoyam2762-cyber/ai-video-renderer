import bpy, math, sys, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import json
from math import sin,cos,pi
out=os.environ.get('AVERO_OUTPUT','/tmp/avero-blender')
os.makedirs(out,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(n,c,rough=.4,metal=0,trans=0):
 m=bpy.data.materials.new(n);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 k=p.inputs.get('Transmission Weight') or p.inputs.get('Transmission')
 if k:k.default_value=trans
 return m
def cube(n,l,size,m,r=.06):
 bpy.ops.mesh.primitive_cube_add(size=1,location=l);o=bpy.context.object;o.name=n;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 b=o.modifiers.new('Soft manufactured edge','BEVEL');b.width=r;b.segments=4;o.modifiers.new('Surface normals','WEIGHTED_NORMAL')
 return o
def sphere(n,l,d,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=1,location=l);o=bpy.context.object;o.name=n;o.scale=d;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def light(n,pos,power,col,size,target):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=col
 o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def view(cam,pos,target,frame):
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.keyframe_insert('location',frame=frame);cam.keyframe_insert('rotation_euler',frame=frame)
def shape(n,loc,rx,ry,z,material):
 v=[(x*rx*.5,y*ry*.5,h*z) for h in (0,1) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
 fs=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(v,[],fs);mesh.update()
 ob=bpy.data.objects.new(n,mesh);bpy.context.collection.objects.link(ob);ob.location=loc
 ob.data.materials.append(material);bb=ob.modifiers.new('Rounded meniscus','BEVEL');bb.width=min(z*.27,.10);bb.segments=5;ob.modifiers.new('Normals','WEIGHTED_NORMAL');return ob
glass=mat('Clear acrylic',(.76,.92,1),.065,0,1)
water=mat('Amber liquid',(.65,.23,.053),.18,0,.37)
metal=mat('Brushed dark anodized aluminum',(.065,.083,.093),.31,.72)
ground=mat('Blue slate studio',(.037,.061,.084),.46,.06)
cube('Cyclorama',(0,0,-.24),(200,200,.42),ground,.03)
cube('Catch tray base',(0,0,.06),(5.4,3.8,.18),metal,.11)
for x in (-2.62,2.62):cube('Tray side',(x,0,.24),(.13,3.75,.28),metal,.041)
for y in (-1.83,1.83):cube('Tray side',(0,y,.24),(5.31,.13,.28),metal,.041)
for x in (-.96,.96):cube('Glass side',(x-.56,0,.94),(.12,1.78,1.5),glass,.042)
for y in (-.87,.87):cube('Glass side',(-.56,y,.94),(1.98,.12,1.5),glass,.042)
cube('Glass base',(-.56,0,.22),(1.98,1.83,.15),glass,.05)

v=shape('Surface inside the tank',(-.56,0,.26),1.78,1.61,1.37,water)
def key(o,path,rows):
 for fr,val in rows:
  setattr(o,path,val);o.keyframe_insert(path,frame=fr)
def smooth(q):
 q=max(0,min(1,q));return q*q*(3-2*q)
def mesh(n,vs,fs,m):
 md=bpy.data.meshes.new(n);md.from_pydata(vs,[],fs);md.update()
 ob=bpy.data.objects.new(n,md);bpy.context.collection.objects.link(ob);ob.data.materials.append(m)
 for p in md.polygons:p.use_smooth=True
 return ob
N,R=72,16
tube_faces=[(j*R+k,j*R+(k+1)%R,(j+1)*R+(k+1)%R,(j+1)*R+k) for j in range(N-1) for k in range(R)]
tube_faces += [tuple(reversed(range(R))),tuple((N-1)*R+k for k in range(R))]
stream=mesh('Single continuous liquid sheet',[(0,0,0)]*(N*R),tube_faces,water)
PN,PR=92,9
puddle_faces=[(0,1+(i+1)%PN,1+i) for i in range(PN)]
for j in range(PR-1):
 for k in range(PN):
  z=1+j*PN+k;a=1+j*PN+(k+1)%PN;puddle_faces.append((z,a,a+PN,z+PN))
puddle=mesh('Pool expanding along the tray',[(0,0,0)]*(PN*PR+1),puddle_faces,water)
def stream_shape(f):
 t=(f-1)/24
 head=smooth((t-2.04)/.77)
 gate=smooth((t-2.05)/.85)*(1-.91*smooth((t-8.10)/1.70))
 v.scale=(1,1,.83+.198*smooth((t-.05)/2.64)-.013*smooth((t-8.51)/1.48))
 stream.hide_render=t<2.08 or t>10.9
 for j in range(N):
  u=(j/(N-1))*max(.001,head)
  # Acceleration down the face, with a continuous upper lip and a softened base.
  x=.412+.70*u+.09*sin(pi*u);y=.017*sin(6*u-3.1*t)*u
  z=1.665+.031*sin(4*pi*u)*(1-u)**3-1.465*u**1.65
  dx=.70+.09*pi*cos(pi*u);dz=-1.465*1.65*max(.0001,u)**.65
  ln=math.hypot(dx,dz);norm_x=-dz/ln;norm_z=dx/ln
  w=(.41+.09*sin(pi*u)-.22*u)*gate
  thick=(.024+.013*sin(pi*u)+.027*u**8)*(gate+.25)
  taper=max(.06,min(1,(N-j)/5)) if head<.999 else 1
  for k in range(R):
   phi=2*pi*k/R
   c=thick*cos(phi)*taper
   stream.data.vertices[j*R+k].co=(x+c*norm_x,y+w*sin(phi)*taper,z+c*norm_z)
 stream.data.update()
 g=smooth((t-2.64)/5.78)
 puddle.hide_render=g<.004
 pc=(1.03+.29*g,0,.155)
 puddle.data.vertices[0].co=(pc[0],pc[1],pc[2]+.025)
 for j in range(PR):
  a=(j+1)/PR
  for k in range(PN):
   ph=2*pi*k/PN
   radius=1+.065*sin(3*ph+.4)+.04*sin(7*ph-.4)+.027*sin(11*ph+2)
   r=a*radius
   zz=.02*(1-a**8)+.0035*sin(29*a-8*t)*math.exp(-a*3.1)
   puddle.data.vertices[1+j*PN+k].co=(pc[0]+r*cos(ph)*(.12+1.00*g),pc[1]+r*sin(ph)*(.12+.82*g),pc[2]+zz)
 puddle.data.update()
# Graphic annotations will be composited only when there is a spoken event.
light('Softbox key',(1,-4,6),750,(.76,.86,1),5.5,(0,0,.8))
light('Warm shape rim',(-3,4,4),620,(1,.70,.49),4,(0,0,.8))
light('Glass strip',(-4,-.7,3.9),430,(.55,.77,1),1.6,(.1,0,1))
light('Soft fill',(4,1.3,3.2),335,(.69,.86,1),4,(0,0,.8))
world=bpy.data.worlds.new('Studio fill');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.092,.14,.20,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.31
scene=bpy.context.scene;scene.world=world
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.lens=55;scene.camera=cam
view(cam,(6.8,-9.6,6.1),(.2,0,.72),1)
view(cam,(5.2,-8.4,4.7),(.50,0,.79),90)
view(cam,(5.65,-8.95,6.23),(.62,0,.57),197)
view(cam,(5.85,-9.3,6.4),(.53,0,.62),282)

scene.render.engine='CYCLES';scene.cycles.device='CPU'
scene.cycles.samples=int(os.environ.get('AVERO_SAMPLES','20'));scene.cycles.use_denoising=True
scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
scene.cycles.denoising_prefilter='ACCURATE'
if hasattr(scene.cycles,'denoising_use_gpu'):scene.cycles.denoising_use_gpu=False
scene.cycles.adaptive_threshold=.045;scene.cycles.adaptive_min_samples=16;scene.cycles.max_bounces=6;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=3;scene.cycles.transmission_bounces=5
scene.render.resolution_x=960;scene.render.resolution_y=540;scene.render.resolution_percentage=100
scene.render.fps=24;scene.frame_start=1;scene.frame_end=282
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
try:scene.view_settings.view_transform='AgX'
except TypeError:pass
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if args and args[0]=='smoke':
 scene.render.resolution_percentage=60;scene.cycles.samples=18
 todo=[20,84,157,251]; folder='proof'
else:
 start,end=tuple(map(int,args[:2])) if len(args)>=2 else (1,282)
 todo=range(start,end+1);folder='frames'
os.makedirs(f'{out}/{folder}',exist_ok=True)
if folder=='proof':
 scene.frame_set(100);stream_shape(100)
 bpy.ops.wm.save_as_mainfile(filepath=out+'/overflow-trial.blend')
for f in todo:
 fn=f'{out}/{folder}/f_{f:04}.png'
 if not os.path.exists(fn):
  scene.frame_set(f);stream_shape(f)
  scene.render.filepath=fn
  bpy.ops.render.render(write_still=True)
 p0=world_to_camera_view(scene,cam,Vector((.44,-.13,1.69)))
 p1=world_to_camera_view(scene,cam,Vector((1.28,-.38,.19)))
 with open(f'{out}/{folder}/a_{f:04}.json','w') as stream_json:
  json.dump([[p0.x,1-p0.y],[p1.x,1-p1.y]],stream_json)
 print('FRAME_OK',f,flush=True)
