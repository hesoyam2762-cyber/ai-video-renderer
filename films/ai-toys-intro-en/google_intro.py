import bpy, math, sys, os, json
from pathlib import Path
from mathutils import Vector
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
try: s.render.engine='BLENDER_EEVEE_NEXT'
except TypeError: s.render.engine='BLENDER_EEVEE'
s.eevee.taa_render_samples=6
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=30
s.render.image_settings.file_format='PNG';s.frame_start=1;s.frame_end=900
s.view_settings.view_transform='AgX'
root=Path(os.environ.get("AVERO_ROOT",str(Path(__file__).resolve().parent)))
asset=root/'assets'
def rgb(h):
 vals=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in vals)
def mat(name,h,rough=.75,emiss=False,texture=None):
 m=bpy.data.materials.new(name);m.use_nodes=True
 n=m.node_tree.nodes; l=m.node_tree.links; p=n.get('Principled BSDF');r=rgb(h)
 p.inputs['Base Color'].default_value=(*r,1);p.inputs['Roughness'].default_value=rough
 if emiss:
  p.inputs['Emission Color'].default_value=(*r,1);p.inputs['Emission Strength'].default_value=.85
 if texture:
  q=n.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(asset/texture),check_existing=True)
  l.new(q.outputs['Color'],p.inputs['Base Color']);l.new(q.outputs['Color'],p.inputs['Emission Color'])
  p.inputs['Emission Strength'].default_value=1
 return m
def fine(m,scale=180,dist=.012):
 n=m.node_tree.nodes;l=m.node_tree.links;t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=2
 b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.22;b.inputs['Distance'].default_value=dist;l.new(t.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],n.get('Principled BSDF').inputs['Normal'])
paper=mat('Uncoated ivory paper','f0dfc8');fine(paper);ink=mat('Ink','122f38',emiss=True);lightink=mat('Letter cream','fff0d3',emiss=True)
cyan=mat('Petrol cyan','007a82');fine(cyan,120);tealtext=mat('Teal lettering','005158',emiss=True)
red=mat('Coral annotation','e05c37',emiss=True);gold=mat('Warm brass','7a3d20',.4);wall=mat('Petrol wall','174552');fine(wall,85)
wood=mat('Warm walnut','583420');fine(wood,65)
fonts={}
for k,n in [('sans','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),('serif','/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'),('mono','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf')]:
 fonts[k]=bpy.data.fonts.load(n)
def rect(name,x,y,z,w,h,d,m,bevel=.025,parent=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object;o.name=name;o.dimensions=(w,h,d)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:
  mod=o.modifiers.new('Physical edge','BEVEL');mod.width=bevel;mod.segments=3
 if parent:o.parent=parent
 return o
def photo(name,file,x,y,z,w,h,panx=.5,pany=.5,zoom=1,parent=None):
 m=mat(name,'ffffff',.9,True,file)
 bpy.ops.mesh.primitive_plane_add(size=2,location=(x,y,z));o=bpy.context.object;o.name=name
 o.scale=(w/2,h/2,1);o.data.materials.append(m)
 ratio=m.node_tree.nodes.get('Image Texture').image.size[0]/m.node_tree.nodes.get('Image Texture').image.size[1]
 a=w/h; u=min(1,a/ratio)/zoom;v=min(1,ratio/a)/zoom
 for loop in o.data.uv_layers.active.data:
  loop.uv.x=(panx*(1-u))+loop.uv.x*u
  loop.uv.y=(pany*(1-v))+loop.uv.y*v
 if parent:o.parent=parent
 return o
def text(name,string,x,y,z,size,m,k='sans',parent=None):
 d=bpy.data.curves.new(name,'FONT');d.body=string;d.font=fonts[k];d.size=size;d.space_line=1.12;d.materials.append(m)
 o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=(x,y,z)
 if parent:o.parent=parent
 return o
def group(name,x,y,z):
 o=bpy.data.objects.new(name,None);s.collection.objects.link(o);o.location=(x,y,z);return o
def key(o,path,values):
 for frame,value in values:
  setattr(o,path,value);o.keyframe_insert(path,frame=frame)
def lamp(name,xyz,target,power,color,size):
 bpy.ops.object.light_add(type='AREA',location=xyz);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def camera(name,x,y,z,lens=53):
 bpy.ops.object.camera_add(location=(x,y,z));o=bpy.context.object;o.name=name;o.data.lens=lens;o.data.clip_end=160;return o
def mark(n,f,o):
 m=s.timeline_markers.new(n,frame=f);m.camera=o
tts=root/'voice'/'beats.json'
beats=json.loads(tts.read_text())
s.frame_end=int(beats['total_frames'])
def frame(n,default):return round(beats.get(n,default)*30)+1
# Each plane is physically placed on a separate set rather than stacked in the same image.
World=bpy.data.worlds.new('Cool editorial fill');World.use_nodes=True;World.node_tree.nodes['Background'].inputs[0].default_value=(.24,.34,.46,1);World.node_tree.nodes['Background'].inputs[1].default_value=.26;s.world=World
# Scene 1: monochrome-free live-material anchor, optical camera creep, label stays within safe margins.
c1=camera('A — bedroom portrait',0,0,10.8,48)
key(c1,'location',[(1,(0,0,10.8)),(200,(.35,.20,10.25))])
photo('Bed photograph / illustrative','28917809.jpg',0,0,0,11.8,6.7,.66,.55)
rect('Title shade',-2.18,-1.58,.025,2.52,.40,.02,ink)
text('Illustration label','ILLUSTRATIVE IMAGE',-3.28,-1.64,.07,.153,lightink,'mono')
t=text('First spoken quote','“I love you.”',-3.28,.65,.10,.55,lightink,'serif')
q=frame('love',2.2);key(t,'location',[(1,(-15,.65,.1)),(q-3,(-5,.61,.1)),(q+4,(-3.28,.65,.1))])
# Scene 2: tactile printed research excerpt with restrained underline and a separate speaker cue.
c2=camera('B — physical paper',24,0,11.1,49)
rect('Desk grain',24,0,-.55,14,9,.20,wood)
doc=group('Research excerpt',24,-.08,-.05)
doc.rotation_euler.z=math.radians(-6)
rect('Paper with rounded edges',0,0,0,8.0,4.6,.022,paper,parent=doc)
rect('Petrol index at edge',-3.63,0,.033,.08,4.12,.025,cyan,parent=doc)
text('Source name','UNIVERSITY OF CAMBRIDGE',-3.35,1.56,.04,.22,tealtext,'mono',doc)
text('Excerpt label','OBSERVED EXCHANGE',-3.35,1.13,.04,.17,ink,'mono',doc)
text('Child speaker','CHILD',-3.35,.51,.04,.17,tealtext,'mono',doc)
text('First line','“I love you.”',-3.35,-.06,.04,.50,ink,'serif',doc)
text('Toy speaker','TOY',-3.35,-.60,.04,.17,tealtext,'mono',doc)
text('Response','Please follow the guidelines.',-3.35,-1.16,.045,.36,ink,'sans',doc)
text('Paraphrase marker','RESPONSE PARAPHRASED',-3.35,-1.69,.041,.14,tealtext,'mono',doc)
und=rect('Underlining the response',-1.10,-1.29,.041,4.45,.052,.022,red,parent=doc)
g=frame('guidelines',5.15);key(und,'scale',[(1,(.001,1,1)),(g-2,(.001,1,1)),(g+10,(1,1,1))])
key(c2,'location',[(1,(24,.02,11.4)),(440,(24.25,-.13,10.4))])
lamp('Warm desk practical',(20.1,3.8,5.6),(24,0,0),930,(1,.71,.47),4.6)
lamp('Window fill',(29,-3,6),(24,0,0),490,(.56,.78,1),5.2)
# Scene 3: printed shop surfaces, illustrative, separate from the Cambridge story.
c3=camera('C — store policy',48,0,11.6,49)
rect('Retail petrol surface',48,0,-.48,15,9,.28,wall)
text('Disambiguation','SEPARATE INVESTIGATIONS',44.3,1.76,.12,.17,lightink,'mono')
headline=text('Store policy','Listings pulled.',44.3,1.14,.12,.48,lightink,'serif')
ht=frame('pulling',19.14)
key(headline,'scale',[(1,(0,0,0)),(ht-1,(0,0,0)),(ht+6,(1,1,1))])
sub=text('Review introduction','Seller preapproval required.',44.3,.66,.12,.26,lightink)
st=frame('approval',21.14)
key(sub,'scale',[(1,(0,0,0)),(st-1,(0,0,0)),(st+6,(1,1,1))])
for i,(file,xx) in enumerate([('12912513.jpg',45.45),('14425900.jpg',48),('14425901.jpg',50.55)]):
 card=group('Illustrative catalog object '+str(i),xx,-.74,0)
 card.rotation_euler.z=math.radians((-5,0,5)[i])
 rect('Physical paper card',0,0,0,1.95,2.1,.07,paper,parent=card)
 photo('Example product image',file,0,.18,.055,1.70,1.43,.5,.5,parent=card)
 text('Non-branded catalog label','EXAMPLE LISTING',-.77,-.80,.06,.113,ink,'mono',card)
 if i==1:
  m=frame('pulling',21.2)
  key(card,'location',[(1,(xx,-.74,0)),(m,(xx,-.74,0)),(m+18,(xx,-1.1,.65)),(m+35,(xx,-4.8,.85))])
text('Retail date','AMAZON POLICY UPDATE   /   DECEMBER 2026',44.3,-2.14,.17,.143,lightink,'mono')
lamp('Catalog side light',(43,3.9,5),(48,0,0),1000,(.72,.88,1),5)
lamp('Catalog edge practical',(52.4,-3.6,6),(48,0,0),510,(1,.68,.38),3)
key(c3,'location',[(1,(47.88,.1,11.8)),(730,(48.25,-.14,11.18))])
# Scene 4: same bedroom photo, different scale, maintains the unresolved gaze.
c4=camera('D — empty bedside',72,.1,11.5,47)
photo('Return to the bedroom photograph','28917809.jpg',72,0,0,11.8,6.8,.57,.53,1.02)
text('End question','Who’s talking\nto your kid?',68.82,.46,.075,.46,lightink,'serif')
text('Illustration label repeated','ILLUSTRATIVE IMAGE',68.88,-1.67,.07,.145,lightink,'mono')
key(c4,'location',[(1,(71.93,.12,11.55)),(900,(72.22,.19,11.10))])
mark('Question / illustrative footage',1,c1)
mark('Reported dialogue',max(67,frame('guidelines',5.15)-32),c2)
mark('Independent retailer investigations',frame('december',14.3),c3)
mark('Return to the bedside',frame('who',25.3)-7,c4)
s.camera=c1
s.render.filepath=str(root/'frames'/'frame_')
s.frame_set(1)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'avero-ai-toy-intro.blend'))
