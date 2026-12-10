import os, sys, json, glob, math
from pathlib import Path
import bpy
from mathutils import Vector
D=Path.cwd()
sys.path.insert(0,str(D))
FW,FH=1920,1080
PAL={
 'blue':(.017,.108,.54),'cobalt':(.025,.146,.75),'navy':(.010,.027,.085),'black':(.010,.016,.026),
 'white':(.96,.98,1),'paper':(.74,.67,.57),'steel':(.34,.44,.55),'mint':(.05,.70,.38),
 'orange':(1.0,.22,.022),'copper':(.65,.20,.045),'ice':(.44,.77,1.0),'grey':(.19,.23,.30)}
font=None
for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf'):
 if os.path.exists(p):
  font=bpy.data.fonts.load(p); break

def color(v): return PAL.get(v,PAL['white']) if isinstance(v,str) else tuple(v[:3])
def material(v, emission=False):
 rgb=color(v)
 k='avero-'+str(v)+str(emission)
 old=bpy.data.materials.get(k)
 if old: return old
 m=bpy.data.materials.new(k);m.diffuse_color=(*rgb,1);m.use_nodes=True
 n=m.node_tree.nodes.get('Principled BSDF')
 n.inputs['Base Color'].default_value=(*rgb,1)
 n.inputs['Metallic'].default_value=.65 if v in ('steel','copper') else .18 if v in ('blue','cobalt') else .03
 n.inputs['Roughness'].default_value=.32 if v not in ('paper','white') else .58
 if emission:
  n.inputs['Emission Color'].default_value=(*rgb,1)
  n.inputs['Emission Strength'].default_value=.65
 return m

def font_material(v):
 rgb=color(v)
 k='avero-font-'+str(v)
 old=bpy.data.materials.get(k)
 if old: return old
 m=bpy.data.materials.new(k);m.use_nodes=True
 n=m.node_tree.nodes;n.clear()
 e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*rgb,1)
 e.inputs[1].default_value=1.65 if max(rgb)>.27 else 1.0
 out=n.new('ShaderNodeOutputMaterial')
 m.node_tree.links.new(e.outputs[0],out.inputs[0])
 return m

class Graphics:
 palette=PAL
 def __init__(self,shot):
  self.shot=shot; self.start=shot['start']+1; self.duration=shot['end']-shot['start']
  self.s=bpy.context.scene
  self.cam((0,-10,17),scale=16)
  self.plate=False
  self.bg('navy')
 def apply(self,o,c,e=False):
  o.data.materials.append(material(c,e)); return o
 def box(self,name,loc,dimensions,color='blue',bevel=.08):
  bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
  o=bpy.context.object;o.name=name;o.dimensions=dimensions
  bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  if bevel:
   b=o.modifiers.new('Soft machined edges','BEVEL');b.width=min(bevel,min(dimensions)*.38);b.segments=3
   o.modifiers.new('Clean face normals','WEIGHTED_NORMAL')
  return self.apply(o,color)
 def cyl(self,name,loc,radius,depth,color='steel',rotation=None):
  bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=radius,depth=depth,location=loc,rotation=rotation or (0,0,0))
  o=bpy.context.object;o.name=name
  b=o.modifiers.new('Machined edge','BEVEL');b.width=min(.045,radius*.14,depth*.20);b.segments=3
  o.modifiers.new('Clean face normals','WEIGHTED_NORMAL')
  return self.apply(o,color)
 def line(self,name,coords,radius,color):
  cv=bpy.data.curves.new(name,'CURVE');cv.dimensions='3D';cv.bevel_depth=radius;cv.bevel_resolution=2;cv.use_fill_caps=True
  sp=cv.splines.new('POLY');sp.points.add(len(coords)-1)
  for p,xyz in zip(sp.points,coords):p.co=(*xyz,1)
  ob=bpy.data.objects.new(name,cv);self.s.collection.objects.link(ob)
  return self.apply(ob,color,color in ('mint','orange'))
 def txt(self,text,loc,size,color='white',align='LEFT',face=True):
  cv=bpy.data.curves.new(text[:60],'FONT');cv.body=text;cv.size=size;cv.align_x=align;cv.align_y='CENTER';cv.space_line=.89
  if font: cv.font=font
  ob=bpy.data.objects.new(text[:60],cv);self.s.collection.objects.link(ob);ob.location=loc
  if face:ob.rotation_euler=self.s.camera.rotation_euler
  ob.data.materials.append(font_material(color))
  return ob
 def label(self,text,x,y,size,color='white'):
  c=self.s.camera; q=c.rotation_euler.to_quaternion(); ds=c.data.ortho_scale/16
  pos=c.location+q@Vector((x*ds,y*ds,-3))
  if isinstance(color,str) and color in ('black','navy','grey','steel','copper'): color='ice'
  usable=max(.40,7.65-x)
  size=min(size*(1.18 if size<.48 else 1.06),usable/max(1,len(text)*.54))
  shadow=c.location+q@Vector(((x+.015)*ds,(y-.026)*ds,-3.015))
  self.txt(text,shadow,size*ds,'black',face=True)
  return self.txt(text,pos,size*ds,color,face=True)
 def time(self,p):return self.start+min(self.duration-1,max(0,round(p*(self.duration-1))))
 def anim(self,o,attr,keys):
  for t,v in keys:
   setattr(o,attr,v);o.keyframe_insert(data_path=attr,frame=self.time(t))
  return o
 def move(self,o,keys):return self.anim(o,'location',keys)
 def scale(self,o,keys):return self.anim(o,'scale',keys)
 def rotate(self,o,keys):return self.anim(o,'rotation_euler',keys)
 def cam(self,loc,target=(0,0,0),scale=16):
  c=self.s.camera
  if not c:
   d=bpy.data.cameras.new('AVERO camera');c=bpy.data.objects.new('AVERO camera',d);self.s.collection.objects.link(c);self.s.camera=c
  c.location=loc
  direction=Vector(target)-c.location
  c.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
  c.data.type='ORTHO';c.data.ortho_scale=scale;c.data.clip_end=160
  return c
 def bg(self,v):
  if self.s.world is None: self.s.world=bpy.data.worlds.new('Cool studio ambience')
  w=self.s.world;w.use_nodes=True
  b=w.node_tree.nodes.get('Background');b.inputs[0].default_value=(*color(v),1);b.inputs[1].default_value=.39
  self.background=v
 def footage(self):
  self.plate=True
 def setup_ground(self):
  if self.plate and self.shot['asset']!='0':
   return
  o=self.box('Studio cyclorama', (0,0,-.8),(200,200,.25),self.background,0)
 def video(self,path,sequence_start,duration):
  c=self.s.camera; ds=c.data.ortho_scale;q=c.rotation_euler.to_quaternion()
  bpy.ops.mesh.primitive_plane_add(size=1,location=c.location+q@Vector((0,0,-66)))
  p=bpy.context.object;p.name='Documentary plate';p.rotation_euler=c.rotation_euler;p.scale=(ds*1.001,ds*FH/FW*1.001,1)
  m=bpy.data.materials.new('Exact decoded source');m.use_nodes=True
  nodes=m.node_tree.nodes;nodes.clear()
  out=nodes.new('ShaderNodeOutputMaterial');e=nodes.new('ShaderNodeEmission')
  image=nodes.new('ShaderNodeTexImage');image.image=bpy.data.images.load(str(path));image.image.source='SEQUENCE'
  image.image_user.frame_duration=duration;image.image_user.frame_start=sequence_start;image.image_user.use_auto_refresh=True
  m.node_tree.links.new(image.outputs['Color'],e.inputs['Color']);m.node_tree.links.new(e.outputs[0],out.inputs[0])
  p.data.materials.append(m)

def init():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 s=bpy.context.scene
 try:s.render.engine='BLENDER_EEVEE_NEXT'
 except TypeError:s.render.engine='BLENDER_EEVEE'
 s.render.resolution_x=FW;s.render.resolution_y=FH
 s.render.resolution_percentage=int(os.getenv('AVERO_RESOLUTION','100'))
 s.render.fps=30
 s.render.film_transparent=False
 try:s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
 except:pass
 if hasattr(s,'eevee'):
  for a in ('taa_render_samples','taa_samples'):
   if hasattr(s.eevee,a):setattr(s.eevee,a,8)
 s.render.image_settings.file_format='FFMPEG';s.render.ffmpeg.format='MPEG4'
 s.render.ffmpeg.codec='H264';s.render.ffmpeg.constant_rate_factor='HIGH'
 s.render.ffmpeg.ffmpeg_preset='GOOD';s.render.ffmpeg.gopsize=30;s.render.ffmpeg.audio_codec='NONE'
 for title,xyz,energy,c,size in [
   ('Neutral key',(-4,-6,10),1550,(.88,.94,1),7),
   ('Blue soft fill',(5,-1,6),610,(.35,.61,1),8),
   ('Warm separation',(1,5,7),1050,(1,.74,.54),6)]:
  data=bpy.data.lights.new(title,'AREA');data.energy=energy;data.color=c;data.shape='DISK';data.size=size
  ob=bpy.data.objects.new(title,data);s.collection.objects.link(ob);ob.location=xyz;ob.rotation_euler=(-ob.location).to_track_quat('-Z','Y').to_euler()
 return s
if __name__=='__main__':
 import part1_art,part2_art,part3_art,final_art
 idx=int(sys.argv[sys.argv.index('--')+1]); tim=json.loads(Path('timing.json').read_text())
 count=tim['frames']; first=count*(idx-1)//20; end=count*idx//20
 sample=os.getenv('AVERO_SAMPLE')=='1'
 if sample:
  first=int(tim['samples'][idx-1]);end=first+1
 repair=os.getenv("AVERO_REPAIR")=="1"
 baseline=Path("baseline")
 from shutil import copy2
 audit=[]
 for shot in tim['scene_plan']:
  lo=max(first,shot['start']); hi=min(end,shot['end'])
  if hi<=lo: continue
  mode=shot['mode']
  if repair and mode not in final_art.MODES:
   old=json.loads((baseline/'index.json').read_text())
   for a,b,_,_ in [v for v in old if v[2]==shot['id']]:
    os.makedirs('parts',exist_ok=True)
    name=f"{a:07d}_{b:07d}.mp4"
    copy2(baseline/name,Path('parts')/name)
    audit.append([a,b,shot['id'],mode])
   continue
  # Real hardware first; use a geometrically related standalone model, not a floating board on a photograph.
  real_fraction={'reserve':.42,'transformer':.35,'sites':.29,'racks':.25,'cancel':.34,'crane':.43,'localmap':.36,'delivery':.42,'forces':.65,'shared':.26,'questions':.27}.get(mode)
  intervals=[(lo,hi,'model' if mode=='bill' else 'legacy')]
  if real_fraction is not None:
   switch=shot['start']+round((shot['end']-shot['start'])*real_fraction)
   intervals=[(lo,min(hi,switch),'real'),(max(lo,switch),hi,'model')]
  path=Path(f"media/shot-{shot['id']:02d}/f00001.jpg")
  for a,b,phase in intervals:
   if b<=a:continue
   s=init();g=Graphics(shot)
   if phase=='real':
    if not path.exists():raise RuntimeError('Missing rights-checked source plate '+str(path))
    g.cam((0,0,20),scale=16);g.footage();g.video(path,lo+1,hi-lo)
   else:
    module=(part1_art if shot['id']<16 else part2_art if shot['id']<29 else part3_art)
    if mode in final_art.MODES:
     final_art.build(g,mode)
    else:
     module.build(g,mode,shot['start']+1,shot['end'])
    if phase=='model':
     g.plate=False
    elif shot['asset']!='0' and path.exists():
     g.footage();g.video(path,lo+1,hi-lo)
    g.setup_ground()
   s.frame_start=a+1;s.frame_end=b
   s.frame_set(a+1)
   key=f"{a:07d}_{b:07d}"
   s.render.use_file_extension=False
   os.makedirs('parts',exist_ok=True)
   s.render.filepath=str(D/'parts'/f'{key}.mp4')
   print(f'AVERO {key}: {mode} / {phase}',flush=True)
   if sample:
    s.render.image_settings.file_format='PNG';s.render.filepath=str(D/'parts'/f'{idx:02d}-{mode}.png')
    bpy.ops.render.render(write_still=True)
   else:
    bpy.ops.render.render(animation=True)
    target=D/'parts'/f'{key}.mp4'
    if not target.is_file():
     patterns=[p for p in (D/'parts').glob(key+'*') if p.is_file()]
     if len(patterns)!=1: raise RuntimeError(f'Unexpected Blender movie filenames: {patterns}')
     patterns[0].replace(target)
   audit.append([a,b,shot['id'],mode])
 Path('parts/index.json').write_text(json.dumps(audit))
