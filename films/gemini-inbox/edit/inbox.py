"""Original shot geometry for the AVERO Gemini editorial introduction."""
from pathlib import Path
import bpy, math, sys, json, os
from mathutils import Vector
from math import sin,pi
a=sys.argv[sys.argv.index('--')+1:]
root=Path(a[0]).resolve(); lo,hi=map(int,a[1:3])
still=len(a)>3 and a[3]=='stills'
d=json.loads((root/'intro-cues.json').read_text())
t={k:v['start'] for k,v in d['anchors'].items()}
def word(w):
 return next(x['start'] for x in d['opening'] if x['word']==w and x['start'] is not None)
def cut(x,l=0,h=1): return max(l,min(h,x))
def ease(x):
 x=cut(x); return x*x*(3-2*x)
def ramp(start,length,tm): return ease((tm-start)/length)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version >= (4,2,0) else 'BLENDER_EEVEE'
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=60 if still else 100
s.render.fps=30;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
s.view_settings.view_transform='AgX'
s.world.color=(.09,.11,.14)
if hasattr(s,'eevee'):
 if hasattr(s.eevee,'taa_render_samples'):s.eevee.taa_render_samples=24
 def ignore():pass
def mat(n,c,met=0,rough=.4,emis=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=met;p.inputs['Roughness'].default_value=rough
 if emis:
  p.inputs['Emission Color' if 'Emission Color' in p.inputs else 'Emission'].default_value=(*c,1)
  p.inputs['Emission Strength'].default_value=emis
 return m
bg=mat('Midnight navy',(.009,.018,.034),.21,.56)
br=mat('Anodized cobalt',(.035,.117,.255),.56,.32)
bl=mat('Slate enamel',(.065,.14,.245),.23,.38)
soft=mat('Icy inset',(.16,.29,.45),.23,.44)
silver=mat('Satin titanium',(.37,.54,.67),.62,.29)
white=mat('Ice-white type',(.57,.74,.91),.05,.48,.22)
gray=mat('Secondary ink',(.22,.38,.55),.09,.5,.16)
amber=mat('Amber enamel',(.95,.36,.065),.16,.27,.25)
copper=mat('Polished copper',(.82,.31,.067),.7,.3)
paper=mat('Cotton paper',(.72,.80,.85),0,.8)
ink=mat('Oil-black ink',(.012,.024,.044),0,.67)
blue=mat('Azure edge',(.09,.46,.88),.12,.33,.32)
g={}
fn='/usr/share/fonts/truetype/dejavu'
fonts=[bpy.data.fonts.load(fn+'/DejaVuSans-Bold.ttf'),bpy.data.fonts.load(fn+'/DejaVuSansMono.ttf')]
def obj(n,op,loc,dimensions,m,bevel=.08):
 op(location=loc);o=bpy.context.object;o.name=n;o.dimensions=dimensions
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.data.materials.append(m)
 if bevel:
  b=o.modifiers.new('Machined soft edge','BEVEL');b.width=bevel;b.segments=4
  b=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 g.setdefault(group,[]).append(o);return o
def box(n,x,y,z,w,h,d,m,b=.08):return obj(n,bpy.ops.mesh.primitive_cube_add,(x,y,z),(w,h,d),m,b)
def cyl(n,x,y,z,r,h,m):return obj(n,lambda location:bpy.ops.mesh.primitive_cylinder_add(vertices=72,location=location),(x,y,z),(r*2,r*2,h),m,.055)
def ring(n,x,y,z,r,width,m):
 o=obj(n,lambda location:bpy.ops.mesh.primitive_torus_add(major_segments=80,minor_segments=16,major_radius=r,minor_radius=width,location=location),(x,y,z),(2*(r+width),2*(r+width),2*width),m,0)
 for p in o.data.polygons:p.use_smooth=True
 return o
def txt(n,x,y,z,size,m=white,mono=False):
 c=bpy.data.curves.new(n,'FONT');c.body=n;c.size=size;c.font=fonts[int(mono)];c.extrude=.003 if size>.25 else 0
 o=bpy.data.objects.new(n,c);s.collection.objects.link(o);o.location=(x,y,z);o.data.materials.append(m);g.setdefault(group,[]).append(o);return o
def line(n,coords,m,thick=.03):
 c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.resolution_u=18;c.bevel_depth=thick;c.bevel_resolution=4
 b=c.splines.new('BEZIER');b.bezier_points.add(len(coords)-1)
 for p,pos in zip(b.bezier_points,coords):
  p.co=pos;p.handle_left_type=p.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,c);s.collection.objects.link(o);o.data.materials.append(m);g.setdefault(group,[]).append(o);return o
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for name,pos,power,color,size in [('soft cold',(0,-3,10),1400,(.58,.72,1),8),('window',(-6,4,8),2500,(.88,.94,1),7),('warm cut',(7,3,5),1350,(1,.63,.36),5),('bounce',(-4,-6,6),430,(.46,.75,1),5)]:
 data=bpy.data.lights.new(name,'AREA');data.energy=power;data.color=color;data.shape='DISK';data.size=size
 o=bpy.data.objects.new(name,data);s.collection.objects.link(o);o.location=pos;aim(o,(0,0,0))
group='fixed';box('Stage',0,0,-.8,80,60,.2,bg,0)
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.lens=48;s.camera=cam
group='live'
# Images remain input plates, with media compression only in Actions setup.
plate=box('Live-action plate',0,0,-.2,17.92,10.08,.04,bg,0)
media=bpy.data.materials.new('Camera footage');media.use_nodes=True
nodes=media.node_tree.nodes;nodes.clear();im=nodes.new('ShaderNodeTexImage'); em=nodes.new('ShaderNodeEmission');out=nodes.new('ShaderNodeOutputMaterial')
media.node_tree.links.new(im.outputs['Color'],em.inputs[0]);media.node_tree.links.new(em.outputs[0],out.inputs[0])
plate.data.materials.clear();plate.data.materials.append(media)
for p in plate.data.polygons:
 if p.normal.z>.9:
  for i in p.loop_indices:
   co=plate.data.vertices[plate.data.loops[i].vertex_index].co
   plate.data.uv_layers.active.data[i].uv=(co.x/17.92+.5,co.y/10.08+.5)
box('Editorial overlay',-2.78,-1.62,.22,7.70,1.56,.11,ink,.16)
box('Live slate accent',-6.25,-1.62,.30,.045,1.13,.025,blue,.015)
txt('HYPOTHETICAL SCENARIO',-6.03,-1.30,.31,.27,white,True)
txt('When will my order ship?',-6.03,-1.91,.31,.50,white)

group='sheet'
box('Enclosure',-.24,.08,0,13,6.64,.52,br,.26)
box('Inset display',-.23,.08,.28,12.58,6.22,.10,bg,.15)
box('Sheet toolbar',-.23,2.38,.35,12.35,.93,.12,bl,.12)
txt('Order tracker',-5.94,2.20,.46,.49)
txt('ARCHIVED COPY',2.50,2.24,.46,.36,white,True)
for y in (1.51,.64,-.23,-1.10,-1.97,-2.62):
 box('Horizontal rule',-.27,y,.35,11.8,.019,.016,soft,.003)
for x in (-5.85,-1.85,1.72,5.63):
 box('Vertical rule',x,-.60,.35,.017,4.2,.017,soft,.003)
for x,y,n in [(-5.59,1.08,'ORDER'),(-1.60,1.08,'SHIP DATE'),(1.94,1.08,'STATUS'),(-5.6,.18,'1047'),(-5.6,-.68,'1051'),(-5.6,-1.55,'1052'),(-1.6,-.68,'Pending'),(-1.6,-1.55,'Pending'),(1.96,.18,'Estimate')]:
 txt(n,x,y,.43,.24,gray,True)
car=box('Lifted old estimate',-.12,.20,.43,3.35,.66,.095,copper,.10)
val=txt('OLD ESTIMATE',-1.53,.08,.50,.35,white,True)
line('Potential edge routing',[(-.15,.20,.37),(1.6,.20,.37),(2.2,-.37,.37),(4.9,-.37,.37)],amber,.04)

group='draft'
box('Matte email draft',-.80,.10,.01,9.85,6.15,.27,paper,.24)
box('Draft cap',-.80,2.58,.15,9.66,.74,.10,bl,.12)
txt('DRAFT REPLY',-5.1,2.46,.25,.28,white,True)
txt('To: Customer',-5.09,1.62,.19,.27,ink,True)
txt('We can ship by',-5.09,.39,.19,.56,ink)
txt('the old estimate.',-5.09,-.42,.19,.56,ink)
under=box('Same estimate color becomes underline',-2.56,-.52,.23,4.62,.055,.05,amber,.015)
tag=box('Carried old estimate chip',.14,.42,.48,3.30,.66,.10,copper,.10)
tagt=txt('OLD ESTIMATE',-1.40,.31,.57,.35,white,True)
box('Guard rail mount',4.70,-.82,.21,2.38,1.55,.31,br,.38)
box('Send key',4.70,-.79,.44,1.79,1.00,.24,bg,.27)
txt('SEND',4.12,-.91,.60,.36,white,True)
stop0=box('Guard bumper',3.60,-.81,.38,.13,1.19,.47,copper,.035)

group='proof'
box('Paper evidence raised',-.65,.20,.03,10.5,6.15,.16,paper,.14)
box('Paper spine',-5.63,.19,.15,.13,5.69,.035,blue,.032)
txt('GOOGLE WORKSPACE',-4.98,2.20,.15,.45,ink,True)
txt('DECEMBER 9, 2026',.02,2.20,.15,.39,ink,True)
txt('Gemini in the',-5.15,.88,.15,.72,ink)
txt('office apps',-5.15,-.08,.15,1.02,ink)
box('Source underline',-3.62,-.52,.16,3.10,.055,.035,blue,.02)
txt('PRODUCT ANNOUNCEMENT',-4.98,-1.96,.15,.37,ink,True)
txt('SOURCE SUMMARY',.85,-1.96,.15,.35,ink,True)
for i,n in enumerate(['MAIL','DOCS','SHEETS']):
 x=5.56
 box('Separate app tile',x,1.63-i*1.35,.32,2.36,1.09,.20,bl,.18)
 txt(n,x-.73,1.52-i*1.35,.48,.27,white,True)

group='switch'
box('Selector chassis',0,.02,0,13.3,6.4,.48,br,.39)
box('Selector inset',0,.02,.28,12.64,5.78,.11,bg,.24)
txt('CHOICE FOR ELIGIBLE BUSINESSES',-5.63,2.35,.44,.29,gray,True)
txt('Gemini',-5.63,.90,.48,.68)
txt('Claude',2.45,.90,.48,.68)
txt('ANTHROPIC',2.48,.24,.48,.25,gray,True)
txt('OPT-IN',3.15,-1.84,.50,.30,white,True)
line('Output route A',[(-5.2,-.42,.51),(-4,-.78,.55),(-2.2,-.79,.55),(-1.04,-.25,.55)],blue,.045)
line('Output route B',[(1,-.25,.55),(2.22,-.78,.55),(3.1,-.78,.55),(4.58,-.78,.55)],copper,.045)
cyl('Opt-in well',4.8,-.79,.46,.58,.13,br)
ring('Opt-in ring',4.8,-.79,.56,.52,.039,copper)
pin=cyl('Signal selecting separate route',.03,-.23,.60,.19,.18,amber)
cyl('Center pivot',-.04,-.24,.48,.75,.22,bl)
ring('Etched pivot ring',-.04,-.24,.60,.63,.04,silver)
txt('NOT AUTOMATIC',-5.60,-1.84,.47,.23,gray,True)

group='send'
box('Final control housing',.42,-.34,0,12.7,6.05,.57,br,.41)
box('Matte lid',.42,-.34,.32,12.11,5.55,.10,bg,.24)
txt('UNSENT DRAFT',-5.01,1.77,.47,.30,gray,True)
txt('Who gets to',-5.01,.35,.48,.79)
txt('hit Send?',-5.01,-.61,.48,.93)
line('Closed channel',[(-4.99,-1.62,.49),(-1.7,-1.62,.49),(.2,-1.13,.49),(1.62,-1.13,.49)],blue,.04)
cyl('Recess',3.21,-.19,.55,1.42,.30,bl)
knob=cyl('Send cap released',3.21,-.19,.82,1.12,.37,br)
ring('Authorisation lip',3.21,-.19,.80,1.20,.055,copper)
txt('SEND',2.56,-.35,1.03,.39,white,True)
tip=cyl('Signal stops on near side',.84,-1.13,.64,.14,.19,amber)
box('Physical gate',1.54,-1.13,.56,.10,.50,.30,copper,.025)

group='epilogue'
clock=box('Desk clock casing',-3.54,-1.28,.53,5.75,2.52,.40,br,.33)
box('Clock recess',-3.54,-1.28,.77,5.51,2.30,.11,bg,.25)
txt('4:50',-5.73,-1.59,.88,1.14,white,True)
day=txt('FRIDAY',-5.70,-2.16,.88,.36,white,True)
box('Desk clock amber standby',-1.42,-.57,.82,.39,.075,.08,amber,.022)
txt('ILLUSTRATIVE SCENARIO',-5.70,-.58,.88,.23,gray,True)
outp=root/'frames';outp.mkdir(exist_ok=True)
P=lambda *p:tuple(p)
def look(pos,target):cam.location=pos;aim(cam,target)
sh0=max(.8,t['spreadsheet']-.52)
sh1=max(sh0+1,t['promise']-.70)
sh2=t['hypothetical']+.57
sh3=max(sh2+2,t['rival']-.72)
sh4=max(sh3+1.9,t['send']-2.15)
last=d['intro_end']
for f in range(lo,hi):
 tm=(f-1)/30
 if still:
  tm=[min(.9,sh0*.5),sh0+.74,sh2+1.16][f-lo]
 if tm<sh0:
  shot='live';j=round(30*(1+tm*.92)); file=root/'plate'/f'p{j:04d}.jpg'
  im.image=bpy.data.images.load(str(file),check_existing=True)
  look((0,0,21.8-.12*tm),(0,0,0))
 elif tm<sh1:
  shot='sheet';v=ramp(t['spreadsheet']-.07,.60,tm);car.location.z=.43+.42*v;val.location.z=.50+.42*v
  look((-.55+1.0*v,-3.1+.77*v,18.7-.98*v),(-.32,.08,0))
 elif tm<sh2:
  shot='draft';p=ramp(t['promise']-.23,.75,tm);tag.location.x=.14-1.50*p;tag.location.z=.48-.23*p;tagt.location.x=-1.40-1.50*p;tagt.location.z=.57-.23*p
  tag.location.y=.42-.05*p;tagt.location.y=.31-.05*p; under.scale.x=.03+.97*p
  look((1.15-.67*p,-2.12,18.55-.35*p),(.52,.20,0))
 elif tm<sh3:
  shot='proof';p=ramp(t['december']-.25,1.04,tm)
  look((-.6+.78*p,-1.72+.65*p,18.25-.64*p),(0,.2,0))
  for j,o in enumerate(g['proof'][-6:]):
   z=ramp(t['announced']+.45*(j//2),.48,tm);o.location.x=(5.56 if j%2==0 else 4.83)+1.55*(1-z)
 elif tm<sh4:
  shot='switch';p=ramp(t['anthropic']-.33,.98,tm);pin.location.x=.03+4.77*p;pin.location.y=-.23-.56*p
  look((1.03-.82*p,-2.45+.73*p,19.1-.48*p),(0,.22,0))
 elif tm<t['epilogue']-.18:
  shot='send';p=ramp(t['send']-.65,.66,tm);tip.location.x=.68+.62*p
  look((.70+.39*p,-2.55,18.6-.47*p),(.15,.33,0))
 else:
  shot='epilogue';j=round(30*(4.15+(tm-t['epilogue'])*.87));file=root/'plate'/f'p{j:04d}.jpg'
  im.image=bpy.data.images.load(str(file),check_existing=True)
  glow=ramp(t['friday']-.35,.55,tm);day.location.y=-2.16-.05*(1-glow);day.hide_viewport=False
  look((.18,0,20.7),(0,0,0))
 for gn,objs in g.items():
  visible=gn in ('fixed',shot) or (shot=='epilogue' and gn=='live')
  for o in objs:o.hide_render=not visible or (shot=='epilogue' and gn=='live' and o is not plate)
 s.frame_set(f);s.render.filepath=str(outp/f'f{f:05d}.jpg')
 bpy.ops.render.render(write_still=True)
 if shot in ('live','epilogue') and im.image.users <= 1:
  old=im.image;im.image=None;bpy.data.images.remove(old)
