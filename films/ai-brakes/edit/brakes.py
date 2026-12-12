import os, sys, json, math, re, bpy
from mathutils import Vector
from math import sin, cos, pi
from pathlib import Path
from functools import lru_cache

args=sys.argv[sys.argv.index('--')+1:]
mode=args[0]
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene
try: sc.render.engine='BLENDER_EEVEE_NEXT'
except: sc.render.engine='BLENDER_EEVEE'
if hasattr(sc,'eevee'): sc.eevee.taa_render_samples=12
sc.render.resolution_x=1920;sc.render.resolution_y=1080
sc.render.resolution_percentage=100 if mode=='range' else 45
sc.render.fps=30
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=93
sc.view_settings.view_transform='AgX' if 'AgX' in [x.identifier for x in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
try: sc.view_settings.view_transform='AgX'
except: pass
world=bpy.data.worlds.new('Slate ambient');sc.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.14,.20,.27,1);world.node_tree.nodes['Background'].inputs[1].default_value=.32

def mat(name,c,m=0,r=.4,e=0,grain=0):
 a=bpy.data.materials.new(name); a.use_nodes=True
 n=a.node_tree.nodes; l=a.node_tree.links; p=n.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=r
 if e:
  key='Emission Color' if 'Emission Color' in p.inputs else 'Emission'
  p.inputs[key].default_value=(*c,1);p.inputs['Emission Strength'].default_value=e
 if grain:
  coord=n.new('ShaderNodeTexCoord');vec=n.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(6,260,32)
  l.new(coord.outputs['Generated'],vec.inputs[0]);tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=6;l.new(vec.outputs[0],tex.inputs[0])
  bum=n.new('ShaderNodeBump');bum.inputs['Strength'].default_value=grain;bum.inputs['Distance'].default_value=.025
  l.new(tex.outputs['Fac'],bum.inputs['Height']);l.new(bum.outputs[0],p.inputs['Normal'])
 return a

slate=mat('Satin blue grey slab',(.031,.052,.082),.52,.38,grain=.06)
dark=mat('Blackened steel',(.053,.081,.12),.76,.31,grain=.16)
steel=mat('Brushed nickel',(.23,.36,.48),.82,.31,grain=.09)
black=mat('Rubber stop',(.017,.020,.023),.06,.53,grain=.11)
paper=mat('Natural paper fibre',(.72,.67,.56),0,.68,grain=.21)
ink=mat('Dark pigment',(.012,.02,.031),0,.56)
al=mat('Faint gold',(.93,.43,.09),.55,.29)
glow=mat('Physical amber emitter',(1,.21,.019),.26,.24,1.48)
cyan=mat('Inactive reflected steel blue',(.145,.4,.51),.52,.30,.15)
pale=mat('White lettering',(.72,.82,.92),.0,.38,.55)
goldtext=mat('Amber lettering',(1,.56,.18),.0,.42,.8)

def put(obj,name,m):
 obj.name=name
 if m: obj.data.materials.append(m)
 return obj

def block(name,p,sz,m,bevel=.07):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=put(bpy.context.object,name,m);o.dimensions=sz
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if bevel:
  b=o.modifiers.new('Machined soft edge','BEVEL');b.width=bevel;b.segments=4
  b=o.modifiers.new('Face normals','WEIGHTED_NORMAL')
 return o

def pipe(name,pts,d,m):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=16;c.bevel_depth=d;c.bevel_resolution=4
 s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
 for p,co in zip(s.bezier_points,pts):p.co=co;p.handle_left_type=p.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,c);sc.collection.objects.link(o);return put(o,name,m)

def tube(name,p,r,depth,m,vert=48):
 bpy.ops.mesh.primitive_cylinder_add(vertices=vert,radius=r,depth=depth,location=p);o=put(bpy.context.object,name,m)
 b=o.modifiers.new('Rim','BEVEL');b.width=min(.035,depth*.21);b.segments=3
 b=o.modifiers.new('Face normals','WEIGHTED_NORMAL');return o

def area(name,p,target,power,size,col):
 d=bpy.data.lights.new(name,'AREA'); d.energy=power;d.shape='DISK';d.size=size;d.color=col
 o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=p
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 return o

@lru_cache(maxsize=4)
def font(bold):
 p='/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf'
 return bpy.data.fonts.load(p) if os.path.exists(p) else bpy.data.fonts.get('Bfont')

def label(name,body,p,size,m=pale,bold=False,center=False):
 d=bpy.data.curves.new(name,'FONT');d.body=body;d.font=font(bold);d.size=size;d.align_x='CENTER' if center else 'LEFT';d.align_y='CENTER'
 o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=p;return put(o,name,m)

def cam(name,p,target,ortho=0,lens=45):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);sc.collection.objects.link(o)
 aim(o,p,target)
 if ortho:d.type='ORTHO';d.ortho_scale=ortho
 else:d.lens=lens
 return o

def aim(o,p,target):
 o.location=p;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()

def stage(x):
 block('Slab',(x,0,-.31),(24,17,.6),slate,.24)
 area('Large pale side softbox',(x-4,2.5,7),(x,0,0),1200,5.5,(.63,.8,1))
 area('Amber rim',(x+5,3.8,5.5),(x,0,0),870,4.2,(1,.57,.29))
 area('Low key fill',(x+1,-6,3),(x,0,0),520,5,(.62,.76,1))
for x in (0,25,50,75):stage(x)

def imageplane(name,file,p,dim,lit=True):
 bpy.ops.mesh.primitive_plane_add(size=1,location=p);o=bpy.context.object;o.scale=(dim[0],dim[1],1)
 a=bpy.data.materials.new(name);a.use_nodes=True;nt=a.node_tree
 n=nt.nodes; l=nt.links;p=n.get('Principled BSDF');t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(file,check_existing=True)
 p.inputs['Roughness'].default_value=.7
 if lit:
  e=n.new('ShaderNodeEmission');l.new(t.outputs['Color'],e.inputs[0]);e.inputs[1].default_value=.49
  mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.24
  l.new(t.outputs['Color'],p.inputs['Base Color']);l.new(e.outputs[0],mix.inputs[1]);l.new(p.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],n.get('Material Output').inputs[0])
 else:
  e=n.new('ShaderNodeEmission'); l.new(t.outputs['Color'],e.inputs[0]); e.inputs[1].default_value=.78;l.new(e.outputs[0],n.get('Material Output').inputs[0])
 return put(o,name,a),t

def sheet(name,p,photo,size=(4.8,2.62)):
 x,y,z=p; b=block(name,p,(size[0],size[1],.047),paper,.022)
 if os.path.isfile(photo):
  o,_=imageplane(name+' original cropped exhibit',photo,(x,y+.10,z+.027),(size[0]-.34,size[1]-.40))
 else:
  o=label('Pending crop','PUBLIC COURT FILING',(x-size[0]/2+.22,y,z+.03),.17,ink,True)
 return b,o

def hide(o,b):
 o.hide_render=b

# Distinct constructions: oblique document detail; fixed city ingress with graphic;
# evidentiary overhead two-up; low view of a physical mechanism.
first=cam('01 | motion inside live desk',(0,-3.15,8.35),(0,0,.0),10.75)
city=cam('02 | San Francisco',(25,0,12),(25,0,0),11)
compare=cam('03 | fixed comparison',(50,0,11.9),(50,0,0),10.6)
mech=cam('04 | slidable stop',(75,-6.8,6.6),(75,.12,.17),10.05)

Fed='assets/federal.png'; State='assets/state.png'
fed=sheet('Original federal exhibit',(.48,.04,.11),Fed,(6.4,3.24))
block('Dark binding under filing',(.48,.02,.016),(6.58,3.41,.045),dark,.03)
label('Federal title','WHO GETS TO SLOW AI DOWN?',(-4.75,2.35,.04),.36,pale,True)
label('Federal filed','FEDERAL COMPLAINT   /   SEP 18, 2026',(-4.75,-1.97,.039),.27,goldtext,True)
fline=pipe('Brass underliner',[(-4.72,-1.53,.042),(-3.13,-1.53,.042),(-1.85,-1.53,.042)],.014,glow)
light1=area('Desk tracking light',(-2,-.4,3),(0,0,0),155,2,(1,.66,.29))
tabs=[]
for i in range(4):
 x=-2.44+i*.50; tabs.append(block('Separate plaintiffs index',(x,1.36,.20),(.37,.54,.07),al,.07))

city_obj=None
cityfile='assets/city.jpg'
if os.path.isfile(cityfile):
 city_obj,citytex=imageplane('San Francisco archive time lapse',cityfile,(25,0,.085),(11.08,6.25),False)
 if os.path.isfile('assets/city-seq/c-0001.jpg'):
  citytex.image=bpy.data.images.load('assets/city-seq/c-0001.jpg');citytex.image.source='SEQUENCE'
  citytex.image_user.frame_duration=600; citytex.image_user.use_auto_refresh=True
else:
 label('Footage missing','SAN FRANCISCO',(25,1,.25),.42,pale,True,True)
label('Geographic label','SAN FRANCISCO',(20.12,2.34,.235),.34,pale,True)
label('Archival context label','ARCHIVAL CITY VIEW',(20.12,1.99,.23),.19,goldtext,True)
plate=block('Evidence dock with shallow edge',(27.69,-1.49,.18),(4.36,2.2,.18),slate,.19)
statecity=sheet('State filing crop over city',(27.69,-1.53,.29),State,(3.93,1.78))
placelabel=label('State case date','STATE COMPLAINT   /   NOV 12, 2026',(25.84,-2.17,.325),.20,ink,True)

left=sheet('Federal file at shared scale',(47.53,.32,.11),Fed,(4.41,2.45))
right=sheet('State file at shared scale',(52.46,.32,.11),State,(4.41,2.45))
label('Same scale comparison','TWO COMPLAINTS.  TWO DIRECTIONS.',(50,2.23,.12),.37,pale,True,True)
label('Left caption','SEP 18  /  FEDERAL',(47.53,-1.19,.14),.25,pale,True,True)
label('Right caption','NOV 12  /  STATE',(52.46,-1.19,.14),.25,pale,True,True)
leftclaim=label('Claim wording','ALLEGES A DEAL TO SLOW DOWN',(47.53,-1.72,.14),.227,goldtext,True,True)
rightclaim=label('Requested outcome','ASKS COURT TO HALT ADVANCES',(52.46,-1.72,.14),.227,goldtext,True,True)
notruling=label('Court caveat','CLAIMS AND REQUESTS, NOT COURT FINDINGS',(50,-2.34,.13),.245,pale,True,True)
comparison=area('Moving narrow glint',(46,-1.8,3),(47.53,0,0),210,2,(1,.63,.24))
lrule=pipe('Federal underline',[(45.67,-1.98,.14),(47.55,-1.98,.14),(49.40,-1.98,.14)],.015,glow)
rrule=pipe('State underline',[(50.61,-1.98,.14),(52.45,-1.98,.14),(54.26,-1.98,.14)],.015,glow)

base=block('Concave anodized actuator housing',(75,-.10,.144),(8.2,2.4,.34),dark,.25)
for side in (-1,1):
 y=side*.52
 pipe('Curved guide machined into housing',[(71.2,y-.29,.38),(72.32,y-.13,.39),(74.2,y,.39),(76.0,y,.39),(77.85,y,.39),(78.65,y+.26,.33)],.098,steel)
 for q in (-3.55,-2.40,-1.15,0,1.15,2.4,3.55):
  tube('Counterbored socket',(75+q,y*2.00,.315),.09,.025,black,24)
block('Rear fixed stop casting',(77.13,0,.50),(.28,1.24,.63),steel,.11)
stopface=block('Rubber stop face',(76.945,0,.52),(.11,1.02,.37),black,.04)
car=block('Translating brake carriage',(72.1,0,.54),(.87,1.05,.47),steel,.14)
em=block('Protected instrument strip',(72.1,0,.783),(.51,.09,.05),glow,.03)
screw=tube('Retaining screw',(72.1,.30,.788),.07,.021,dark)
bar=block('Pedal lever',(77.55,.44,.59),(.26,1.93,.21),steel,.09);bar.rotation_euler.x=.45
tube('Bearing',(77.55,0,.45),.23,.30,dark)
ml=area('Amber contact spill',(72.4,.08,1.2),(73,0,.4),140,1.2,(1,.46,.12))
for i in range(21):
 size=.26 if i%5==0 else .13
 block('Scale engraving',(71.66+i*.28,-1.31,.028),(.014,size,.018),cyan,.003)
label('Illustrative qualifier','ILLUSTRATIVE MODEL',(71.07,1.57,.026),.27,goldtext,True)
question=label('Central question','WHO CONTROLS THE BRAKE?',(75,-1.942,.07),.45,pale,True,True)
label('AVERO field mark','A V E R O',(78.79,1.63,.031),.18,pale,True,True)

d=json.load(open('words.json')) if os.path.exists('words.json') else {}
ws=[(re.sub('[^a-z]','',w['word'].lower()),w.get('start')) for w in d.get('words',[])]
def cue(word,n,default):
 a=[v for t,v in ws if t==word and v is not None];return float(a[n]) if len(a)>n else default
allege=cue('allegedly',0,3.1)
weeks=cue('weeks',0,6.1)
stop=cue('stop',0,10.6)
one=cue('one',0,14.4)
other=cue('other',0,18.3)
neither=cue('neither',0,21.1)
who=cue('who',0,26.2)
pedal=cue('pedal',0,29.0)
if ws: assert 1<allege<weeks<stop<one<other<neither<who<pedal<35
def smooth(x):
 x=min(1.,max(0.,x));return x*x*(3-2*x)
def update(frame):
 t=(frame-1)/30
 sc.frame_set(frame)
 if t<weeks:
  sc.camera=first
  aim(first,(-.36+.7*smooth(t/5),-3.15,8.35),(.11,0,0))
  light1.location.x=-3.0+4.4*smooth((t-allege)/1.8)
  for i,tab in enumerate(tabs):
   tab.location.y=1.36+.39*(1-smooth((t-.35-i*.11)/.34))
   tab.hide_render=t<.18+i*.11
 elif t<one:
  sc.camera=city
  if city_obj and os.path.isfile('assets/city-seq/c-0001.jpg'):
   citytex.image_user.frame_offset=-round(weeks*30)
  u=smooth((t-stop+.05)/.48)
  plate.location.y=-1.49-(1-u)*2.5
  for i,o in enumerate(statecity):o.location.y=(-1.53+[0,.10][i])-(1-u)*2.5
  placelabel.location.y=-2.17-(1-u)*2.5
 elif t<who:
  sc.camera=compare
  comparison.location.x=47.0+5.8*smooth((t-other)/.80)
  for o in (leftclaim,lrule):hide(o,t<one+.22)
  for o in (rightclaim,rrule):hide(o,t<other)
  hide(notruling,t<neither)
 else:
  sc.camera=mech
  u=smooth((t-who)/max(.4,pedal-who+.03))
  x=72.1+4.34*u
  for o in (car,em,screw):o.location.x=x
  bar.rotation_euler.x=.45-.60*smooth((t-pedal+.18)/.32)
  ml.location.x=x+.2
  aim(mech,(75.24,-6.8,6.6),(75,.12,.17))
  question.hide_render=t<who+.12

if mode=='range':
 seg=int(args[1]); chunk=int(os.environ.get('CHUNK','45')); frames=range(1+(seg-1)*chunk,1+seg*chunk);dest='frames'
else:
 frames=[int(v) for v in args[1:]] or [112,350,582,882];dest='preflight'
os.makedirs(dest,exist_ok=True)
for f in frames:
 update(f);sc.render.filepath=f'{os.getcwd()}/{dest}/f{f:04d}.jpg';bpy.ops.render.render(write_still=True)
