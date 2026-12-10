#!/usr/bin/env python3
"""Authored 2.5D reconstruction of the Voice Box 2, for scene 02's contact test."""
import bpy, math, sys, os, time
from mathutils import Vector
from pathlib import Path
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
try:s.render.engine="BLENDER_EEVEE_NEXT"
except TypeError:s.render.engine="BLENDER_EEVEE"
s.eevee.taa_render_samples=int(os.getenv("SAMPLES",2))
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=30
s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX';s.frame_start=1;s.frame_end=898
s.world=bpy.data.worlds.new("Soft warm fill"); s.world.use_nodes=True;s.world.node_tree.nodes["Background"].inputs[0].default_value=(.19,.25,.29,1);s.world.node_tree.nodes["Background"].inputs[1].default_value=.27
def rgb(x):
 a=[int(x[i:i+2],16)/255 for i in (0,2,4)]
 return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in a)
def mat(name,h,rough=.75,emiss=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb(h),1);p.inputs['Roughness'].default_value=rough
 if emiss:
  p.inputs['Emission Color'].default_value=(*rgb(h),1);p.inputs['Emission Strength'].default_value=emiss
 return m
bg=mat("Petrol wall","143943",emiss=.23); cream=mat("Warm readable ink","fff0d9",emiss=.71); body=mat("Matte ivory shell","ebe6d9",.68); dot=mat("Speaker hole","0d1d23",.84);red=mat("Fabric loop","ba4836",.84); blue=mat("Indicator blue","6da6de",.51,.45); amber=mat("Amber marker","ffbb58",.54,.68)
soft=mat("Fake soft light contact","14343a")
n=soft.node_tree.nodes;l=soft.node_tree.links;n.clear()
o=n.new('ShaderNodeOutputMaterial');a=n.new('ShaderNodeMixShader');tr=n.new('ShaderNodeBsdfTransparent');em=n.new('ShaderNodeEmission');em.inputs['Color'].default_value=(*rgb('041519'),1);tex=n.new('ShaderNodeTexCoord');dist=n.new('ShaderNodeVectorMath');dist.operation='DISTANCE';dist.inputs[1].default_value=(.5,.5,0);ramp=n.new('ShaderNodeMapRange');ramp.inputs['From Min'].default_value=.05;ramp.inputs['From Max'].default_value=.5;ramp.inputs['To Min'].default_value=.58;ramp.inputs['To Max'].default_value=0;ramp.interpolation_type='SMOOTHERSTEP';l.new(tex.outputs['UV'],dist.inputs[0]);l.new(dist.outputs['Value'],ramp.inputs['Value']);l.new(ramp.outputs['Result'],a.inputs[0]);l.new(tr.outputs[0],a.inputs[1]);l.new(em.outputs[0],a.inputs[2]);l.new(a.outputs[0],o.inputs[0])
try:soft.surface_render_method='DITHERED'
except AttributeError:pass
def rect(name,x,y,z,w,h,d,m,bevel=.02,parent=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object;o.name=name;o.dimensions=(w,h,d)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:
  mod=o.modifiers.new('Physical edge','BEVEL');mod.width=bevel;mod.segments=4
  o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 if parent:o.parent=parent
 return o
def plane(name,x,y,z,w,h,m):
 bpy.ops.mesh.primitive_plane_add(size=2,location=(x,y,z));ob=bpy.context.object;ob.name=name;ob.scale=(w/2,h/2,1);ob.data.materials.append(m);return ob
fonts={k:bpy.data.fonts.load(v) for k,v in {'serif':'/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf','sans':'/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','mono':'/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'}.items()}
def txt(name,body,x,y,z,size,m=cream,k='sans'):
 d=bpy.data.curves.new(name,'FONT');d.body=body;d.font=fonts[k];d.size=size;d.space_line=1.18;d.materials.append(m)
 o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=(x,y,z);return o
def lamp(x,y,z,target,power,color,size):
 bpy.ops.object.light_add(type='AREA',location=(x,y,z));ob=bpy.context.object;ob.data.energy=power;ob.data.shape='DISK';ob.data.size=size;ob.data.color=color
 ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
 if hasattr(ob.data,'use_shadow'): ob.data.use_shadow=False
def key(obj,prop,items):
 for f,v in items: setattr(obj,prop,v);obj.keyframe_insert(data_path=prop,frame=f)
def anim_on(obj,frame,size):
 key(obj,'scale',[(1,(0,0,0)),(max(1,frame-1),(0,0,0)),(frame+8,(size,size,size))])
plane('Petrol table',0,0,-.7,14,9,bg)
plane('Shifted contact shadow',2.2,-.4,-.01,5.1,5.8,soft)
g=bpy.data.objects.new('White Voice Box 2 / reconstructed',None);s.collection.objects.link(g);g.location=(2,.15,.13)
shell=rect('Ivory shell and microphone grille',0,0,0,2.4,2.7,.58,body,.16,g)
rect('Red woven pull loop',1.22,.73,-.03,.47,.30,.15,red,.04,g)
# One merged well mesh, not a cloud of separate objects.
verts=[];faces=[]
for y in range(-4,5):
 for x in range(-4,5):
  if x*x+y*y>18:continue
  cx=x*.139+(y%2)*.07;cy=-.34+y*.125;i=len(verts)
  verts.extend([(cx+.029*math.cos(j*math.tau/8),cy+.029*math.sin(j*math.tau/8),.297) for j in range(8)])
  faces.append(tuple(range(i,i+8)))
mesh=bpy.data.meshes.new('actual circular aperture pattern reconstruction');mesh.from_pydata(verts,[],faces);mesh.materials.append(dot);gr=bpy.data.objects.new('Speaker-hole array',mesh);s.collection.objects.link(gr);gr.parent=g
for j in range(5):rect('Five battery indicators',-.32+j*.16,.88,.304,.075,.034,.02,blue,.01,g)
lamp(-3,4,6,(2,0,0),690,(1,.72,.48),5.5);lamp(5,-3,6,(2,0,0),410,(.55,.76,1),6)
txt('Small evidence label','DEVICE RECONSTRUCTION  /  CURIO',-3.85,1.71,.13,.17,cream,'mono')
txt('Main title','Voice Box 2',-3.85,.61,.13,.57,cream,'serif')
txt('Model qualifier','GABBO GEN 2',-3.82,.12,.13,.23,amber,'mono')
r=txt('Observed claim','A removable voice module.',-3.82,-.55,.13,.26)
anim_on(r,115,1)
txt('Method caveat','Not the device version identified\nby the Cambridge study.',-3.82,-1.47,.13,.155,cream,'mono')
key(g,'rotation_euler',[(1,(.11,-.16,-.15)),(170,(.10,-.08,-.035)),(460,(.12,.14,.08)),(898,(.09,.18,.13))])
bpy.ops.object.camera_add(location=(0,0,12));c=bpy.context.object;s.camera=c;c.data.lens=48
key(c,'location',[(1,(0,0,12.2)),(250,(.10,.15,11.8)),(630,(.14,.04,11.75)),(898,(.18,.05,12.08))])
out=Path(os.environ["OUTPUT"]);out.mkdir(parents=True,exist_ok=True)
for f in (12,160,770):
 s.frame_set(f);s.render.filepath=str(out/f"voicebox-{f:04d}");t=time.monotonic();bpy.ops.render.render(write_still=True);print(f"AVERO_FRAME_SECONDS frame={f} seconds={time.monotonic()-t:.4f}",flush=True)
