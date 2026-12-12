import bpy, math, sys, os, json
from pathlib import Path
from mathutils import Vector
A=Path('assets').resolve()
DARK='#07101B'; MID='#273D51'; EDGE='#7795AC'; PAPER='#C6B9A5'; WHITE='#F1F4F6'; AMBER='#FFB16A'
def lin(x): return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
def rgba(h): return tuple(lin(int(h.lstrip('#')[i:i+2],16)/255) for i in (0,2,4))+(1,)
def emit(color=None,img=None,diffuse=False):
 m=bpy.data.materials.new(str(color or img));m.use_nodes=True
 n=m.node_tree.nodes;n.clear();o=n.new('ShaderNodeOutputMaterial')
 e=n.new('ShaderNodeEmission')
 if color: e.inputs['Color'].default_value=rgba(color)
 if img:
  tx=n.new('ShaderNodeTexImage'); tx.image=bpy.data.images.load(str(A/(img+'.jpg')),check_existing=True)
  m.node_tree.links.new(tx.outputs['Color'],e.inputs['Color'])
 if diffuse:
  p=n.new('ShaderNodeBsdfPrincipled');p.inputs['Roughness'].default_value=.82
  m.node_tree.links.new(tx.outputs['Color'],p.inputs['Base Color'])
  mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.61
  m.node_tree.links.new(p.outputs[0],mix.inputs[1]);m.node_tree.links.new(e.outputs[0],mix.inputs[2])
  m.node_tree.links.new(mix.outputs[0],o.inputs[0])
 else: m.node_tree.links.new(e.outputs[0],o.inputs[0])
 return m
def plane(name,w,h,x=0,y=0,z=0,m=None,group=None):
 bpy.ops.mesh.primitive_plane_add(size=2,location=(x,y,z));o=bpy.context.object;o.name=name;o.scale=(w/2,h/2,1)
 if m:o.data.materials.append(m)
 if group:o.parent=group
 return o
def empty(name):
 o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);return o
def show(o,v): o.hide_render=not v
def line(name,x1,y1,x2,y2,z,mat,width=.025,g=None):
 o=plane(name,math.hypot(x2-x1,y2-y1),width,(x1+x2)/2,(y1+y2)/2,z,mat,g)
 o.rotation_euler.z=math.atan2(y2-y1,x2-x1);return o
def dot(x,y,z,ma,r=.048,g=None):
 bpy.ops.mesh.primitive_circle_add(vertices=32,radius=r,fill_type='NGON',location=(x,y,z))
 o=bpy.context.object;o.data.materials.append(ma)
 if g:o.parent=g
 return o
def put(body,x,y,size,mat,font='s',g=None,z=1.5,spacing=1.0,align='LEFT'):
 c=bpy.data.curves.new(body[:42],'FONT');c.body=body;c.font=fonts[font];c.size=size;c.space_character=spacing;c.align_x=align;c.space_line=1.02
 o=bpy.data.objects.new(body[:42],c);bpy.context.collection.objects.link(o);o.location=(x,y,z);o.data.materials.append(mat)
 if g:o.parent=g
 return o
def paper(name,w,x,y,z,g,turn=0):
 mat=imgs[name];h=w*mat.node_tree.nodes.get('Image Texture').image.size[1]/mat.node_tree.nodes.get('Image Texture').image.size[0]
 em=empty(name+' / plane and shadow');em.parent=g;em.location=(x,y,z);em.rotation_euler.z=turn
 for i in range(13,0,-1):
  o=plane('ambient contact penumbra',w+.012*i,h+.011*i,.025+.003*i,-.042-.003*i,-.014-i*.008,shadow[i-1],em)
 plane('matte page underside',w,h,0,0,-.013,ms['paper'],em)
 plane('actual filed document crop',w,h,0,0,0,mat,em)
 return em,h
def endpoint(x,y,g,material=None):
 return dot(x,y,1.3,material or ms['edge'],.036,g)
def area(name,loc,at,energy,sz,col):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=sz;d.color=col
 o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler();return o
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
try: s.render.engine='BLENDER_EEVEE_NEXT'
except TypeError: s.render.engine='BLENDER_EEVEE'
if hasattr(s,'eevee'): s.eevee.taa_render_samples=8
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.fps=30;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
s.view_settings.view_transform='Standard'
s.world.color=(.10,.10,.10)
bpy.ops.object.camera_add(location=(0,0,18));cam=bpy.context.object;cam.rotation_euler=(0,0,0);cam.data.type='ORTHO';cam.data.ortho_scale=16;s.camera=cam
ms={k:emit(v) for k,v in {'dark':DARK,'mid':MID,'edge':EDGE,'paper':PAPER,'white':WHITE,'amber':AMBER,'muted':'#91AABB','black':'#152431'}.items()}
shadow=[emit('#%02X%02X%02X'%(8+i,16+i,26+i)) for i in range(13)]
imgs={n:emit(img=n,diffuse=n.startswith(('federal','state'))) for n in ('ink_atmosphere','federal_title','federal_open','federal_caution','federal_open_mark','state_title','state_title_mark','state_open','courthouse')}
fonts={k:bpy.data.fonts.load(str(A/('IBMPlexSans-'+v+'.ttf'))) for k,v in [('s','SemiBold'),('m','Medium'),('r','Regular')]}
plane('printed ink blue falloff',17.2,9.7,0,0,-.6,imgs['ink_atmosphere'])
key=area('soft window over document',(-4.3,3.8,6),(0,0,0),280,6,(.78,.87,1))
rim=area('raking tungsten', (6,3,4),(2,0,0),175,4,(1,.72,.48))
# A / the filed cover is the principal object, labels outside the sheet
G1=empty('01—federal complaint real page')
put('01   /   FEDERAL COURT',-7.15,3.65,.23,ms['edge'],'m',G1,spacing=1.2)
put('Buist v. Anthropic',-7.19,2.50,.68,ms['white'],'s',G1)
put('September 18, 2026',-7.14,1.94,.28,ms['paper'],'r',G1)
put('Four AI subscribers',-7.15,.88,.36,ms['white'],'m',G1)
put('Anthropic   ·   OpenAI\nGoogle   ·   SpaceXAI',-7.15,-.34,.40,ms['white'],'s',G1)
put('Original filing  /  Page 1',.03,-3.65,.22,ms['edge'],'m',G1)
p1,h1=paper('federal_title',8.4,3.1,-.05,.42,G1,.065)
l1=line('names locator',-1.10,-1.45,.96,-1.45,1.30,ms['amber'],.016,G1);endpoint(-1.10,-1.45,G1,ms['amber'])
# A2 / new scale; physical diagram on evidence range, not a fictional interface
G2=empty('02—federal allegations excerpt')
put('01   /   WHAT THE SUBSCRIBERS ALLEGE',-7.12,3.60,.23,ms['edge'],'m',G2,spacing=1.12)
put('An agreement\nto slow down',-7.12,2.45,.75,ms['white'],'s',G2)
put('An allegation, not a finding.',-7.10,-2.14,.33,ms['paper'],'r',G2)
put('Complaint  /  Introduction',.03,-3.53,.22,ms['edge'],'m',G2)
p2,h2=paper('federal_open',8.2,3.04,.24,.46,G2,-.04)
p2m,_=paper('federal_open_mark',8.2,3.04,.24,.46,G2,-.04)
p2b,h2b=paper('federal_caution',8.2,3.04,.24,.43,G2,-.04)
u2=line('short underline locator',-6.99,.53,-4.7,.53,1.5,ms['amber'],.024,G2);endpoint(-7.10,.53,G2,ms['amber'])
# B / real photo stays subordinate to state complaint, with separate location caption
G3=empty('03—superior court and filed caption')
pic=plane('San Francisco Superior Courthouse exact location',6.9,8.70,4.52,.40,-.24,imgs['courthouse'],G3)
put('02   /   CALIFORNIA SUPERIOR COURT',-7.14,3.63,.24,ms['edge'],'m',G3,spacing=1.08)
put('Four nonprofits\nask the court to halt\nmore powerful models',-7.14,2.71,.56,ms['white'],'s',G3)
put('November 12, 2026',-7.13,.37,.31,ms['paper'],'r',G3)
p3,h3=paper('state_title',5.65,-4.28,-1.65,.34,G3,.040)
p3m,_=paper('state_title_mark',5.65,-4.28,-1.65,.34,G3,.040)
put('Civic Center Courthouse  /  Location photograph',1.33,-4.03,.228,ms['white'],'m',G3)
place_box=line('place marker keeps close to photo edge',1.16,-3.68,1.95,-3.68,1.35,ms['amber'],.028,G3)
meta=put('Meta is also named',-7.12,-3.99,.29,ms['amber'],'s',G3)
# C / pinned pages stay when the two arguments change; not a quantitative chart
G4=empty('04—two real filings comparison')
put('TWO COMPLAINTS',-7.08,3.62,.28,ms['white'],'s',G4,spacing=1.18)
put('01   /   FEDERAL',-7.05,2.83,.23,ms['edge'],'m',G4,spacing=1.10)
put('02   /   STATE',.63,2.83,.23,ms['edge'],'m',G4,spacing=1.10)
pn1,_=paper('federal_open',6.30,-3.91,.54,.30,G4,.05)
pn2,_=paper('state_open',6.35,3.88,.54,.31,G4,-.04)
line('center seam',0,-2.53,0,2.85,.89,ms['mid'],.019,G4)
v1=put('Alleges an agreement\nto slow down',-7.07,-1.40,.53,ms['white'],'s',G4)
v2=put('Asks the court to halt\nmore powerful models',.63,-1.40,.53,ms['white'],'s',G4)
k1=line('left speaking state',-7.05,2.48,-5.27,2.48,1.3,ms['amber'],.022,G4)
k2=line('right speaking state',.63,2.48,2.41,2.48,1.3,ms['amber'],.022,G4)
caveat=put('ALLEGATIONS AND REQUESTS  /  NOT RULINGS',-7.05,-3.65,.26,ms['amber'],'m',G4,spacing=1.08)
# D / return both sides to source level; the material itself is the transition
G5=empty('05—question held between warm paper edges')
end1,_=paper('federal_title',10.1,-6.20,-3.7,.19,G5,-.17)
end2,_=paper('state_title',10.0,6.37,-3.80,.24,G5,.16)
put('AVERO',-7.1,3.64,.25,ms['edge'],'s',G5,spacing=1.25)
t5a=put('Who sets',0,1.90,1.14,ms['white'],'s',G5,align='CENTER')
t5b=put('the pace?',0,.62,1.14,ms['white'],'s',G5,align='CENTER')
gleam=line('localized amber finish',-.75,.20,.75,.20,1.6,ms['amber'],.021,G5)
def clamp(v): return max(0,min(1,v))
def ease(v):
 v=clamp(v);return v*v*(3-2*v)
def visible_tree(o,yes):
 show(o,yes)
 for c in o.children:visible_tree(c,yes)
def frame(i):
 t=(i-1)/30
 selected= G1 if t<2.74 else G2 if t<10.08 else G3 if t<15.84 else G4 if t<24.02 else G5
 for g in (G1,G2,G3,G4,G5):visible_tree(g,g==selected)
 cam.location.x=0;cam.location.y=0;cam.data.ortho_scale=16
 key.location.x=-4.3+1.6*ease(t/8)
 if selected==G1:
  u=ease(t/1.35);p1.location.x=3.10+1.16*(1-u);p1.rotation_euler.z=.065+.03*(1-u)
  p1.location.y=-.05-.35*(1-u)
  l1.scale.x=.03+1.017*ease((t-1.24)/.55)
 elif selected==G2:
  u=ease((t-2.74)/.60); cam.location.x=.22*(1-u);cam.data.ortho_scale=16-.45*(1-u)
  u2.scale.x=1.145*(.08+.92*ease((t-2.74)/.84))
  visible_tree(p2,False)
  visible_tree(p2m,t<5.02 or t>=7.26)
  visible_tree(p2b,5.02<=t<7.26)
 elif selected==G3:
  u=ease((t-10.08)/5.76);pic.location.x=4.72-.23*u;pic.location.y=.4+.11*u
  p3.location.y=p3m.location.y=-1.65-.78*(1-ease((t-11.32)/.64))
  visible_tree(p3,11.32<=t<13);visible_tree(p3m,t>=13);show(meta,t>=13.0);show(place_box,t>=10.76)
 elif selected==G4:
  u=ease((t-15.84)/.80);pn1.location.x=-3.91-.58*(1-u);pn2.location.x=3.88+.58*(1-u)
  show(v2,t>=18.0);show(k2,t>=18.0);show(k1,t<18.0 or t>=20.2);show(caveat,t>=20.2)
 elif selected==G5:
  u=ease((t-24.02)/1.52);end1.location.x=-6.2-1.32*u;end2.location.x=6.37+1.32*u
  show(t5b,t>=24.83);show(gleam,t>=24.83);gleam.scale.x=.75*(.01+.99*ease((t-24.83)/1.05))
 bpy.context.view_layer.update()
arg=sys.argv[sys.argv.index('--')+1:]
if arg[0]=='still':
 s.render.resolution_percentage=50
 jobs=[(int(f),'stills') for f in arg[1:]]
else:
 ix=int(arg[1]);chunk=int(os.environ.get('CHUNK','45'))
 jobs=[(f,'frames') for f in range((ix-1)*chunk+1,ix*chunk+1)]
for f,out in jobs:
 Path(out).mkdir(exist_ok=True)
 s.frame_set(f);frame(f);s.render.filepath=str(Path(out).resolve()/f'f{f:04d}.jpg')
 bpy.ops.render.render(write_still=True)
 print(f'DOC_FRAME_OK {f}',flush=True)
