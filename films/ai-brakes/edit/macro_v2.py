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
world.node_tree.nodes['Background'].inputs[0].default_value=(.035,.058,.10,1);world.node_tree.nodes['Background'].inputs[1].default_value=.12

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

slate=mat('Satin blue grey slab',(.013,.025,.048),.63,.43,grain=.035)
dark=mat('Blackened steel',(.021,.042,.07),.80,.29,grain=.082)
steel=mat('Brushed nickel',(.15,.23,.33),.88,.27,grain=.07)
black=mat('Rubber stop',(.017,.020,.023),.06,.53,grain=.11)
paper=mat('Natural paper fibre',(.72,.67,.56),0,.68,grain=.21)
ink=mat('Dark pigment',(.012,.02,.031),0,.56)
al=mat('Faint gold',(.93,.43,.09),.55,.29)
glow=mat('Physical amber emitter',(1,.17,.009),.18,.24,1.8)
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
 return o

def pipe(name,pts,d,m):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=16;c.bevel_depth=d;c.bevel_resolution=4
 s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
 for p,co in zip(s.bezier_points,pts):p.co=co;p.handle_left_type=p.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,c);sc.collection.objects.link(o);return put(o,name,m)

def tube(name,p,r,depth,m,vert=48):
 bpy.ops.mesh.primitive_cylinder_add(vertices=vert,radius=r,depth=depth,location=p);o=put(bpy.context.object,name,m)
 for poly in o.data.polygons: poly.use_smooth=len(poly.vertices)==4
 return o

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


# All faces meet at their actual geometric edges: no edge-rounding modifiers.
# Curved panels below are full-radius, designed surfaces, not rounded corners.
def parent(o,p):
 o.parent=p;return o
def rig(name,loc,rx=0,rz=0):
 o=bpy.data.objects.new(name,None);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(rx,0,rz);return o
def obj(name,verts,faces,m,smo=False):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
 for poly in mesh.polygons:poly.use_smooth=smo
 o=bpy.data.objects.new(name,mesh);sc.collection.objects.link(o);return put(o,name,m)
def slabcurve(name,cx,pts,thick,width,m):
 # Thick, continuous extruded section: broad smooth top; end faces have sharp edges.
 v=[];n=len(pts)
 for x,z in pts:
  v.extend([(cx+x,-width/2,z),(cx+x,width/2,z),(cx+x,-width/2,z-thick),(cx+x,width/2,z-thick)])
 f=[]
 for i in range(n-1):
  a=i*4;b=a+4;f.extend([(a,b,b+1,a+1),(a+2,a+3,b+3,b+2),(a,a+2,b+2,b),(a+1,b+1,b+3,a+3)])
 f.extend([(0,1,3,2),(4*n-4,4*n-2,4*n-1,4*n-3)])
 o=obj(name,v,f,m)
 for i,p in enumerate(o.data.polygons):p.use_smooth=i<4*(n-1) and i%4==0
 return o
def screenlabel(name,txt,camera,x,y,size,mat=pale,bold=False,center=False):
 o=label(name,txt,(x,y,-2.5),size,mat,bold,center);return parent(o,camera)
def backlit(name,filepath,p,dim,level=1.0,lit=False):
 bpy.ops.mesh.primitive_plane_add(size=1,location=p)
 o=bpy.context.object;o.scale=(dim[0],dim[1],1)
 a=bpy.data.materials.new(name);a.use_nodes=True;nt=a.node_tree;n=nt.nodes;l=nt.links
 q=n.new('ShaderNodeTexImage');q.image=bpy.data.images.load(filepath,check_existing=True)
 p=n.get('Principled BSDF');e=n.new('ShaderNodeEmission')
 l.new(q.outputs['Color'],e.inputs[0]);e.inputs[1].default_value=level
 if lit:
  l.new(q.outputs['Color'],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.78
  mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.68;l.new(e.outputs[0],mix.inputs[1]);l.new(p.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],n.get('Material Output').inputs[0])
 else:l.new(e.outputs[0],n.get('Material Output').inputs[0])
 return put(o,name,a),q
def lift_sheet(name,fp,p,sz,rx,rz,e=.28):
 r=rig(name,p,rx,rz)
 b=block(name+' paper stock',(0,0,0),(sz[0],sz[1],.049),paper,0);parent(b,r)
 if os.path.isfile(fp):
  q,_=backlit(name+' actual filing crop',fp,(0,.04,.025),(sz[0]-.21,sz[1]-.22),e,True);parent(q,r)
 return r

for ob in list(sc.objects):
 if ob.type=='LIGHT':bpy.data.objects.remove(ob,do_unlink=True)
for x in (0,25,50,75):
 area('Narrow cool primary strip',(x-4,-2,6),(x,0,0),590,2.4,(.57,.72,1.0))
 area('Long edge reflector',(x+2,4.6,4),(x,.0,0),780,3.8,(.40,.61,1))
 area('Soft low-angle neutral fill',(x-5,-3,1.8),(x,0,0),105,4.5,(.63,.72,1))
# Restrained optical halation, not an all-frame haze.
sc.use_nodes=True
ct=sc.node_tree;ct.nodes.clear()
rl=ct.nodes.new('CompositorNodeRLayers');ga=ct.nodes.new('CompositorNodeGlare')
ga.glare_type='FOG_GLOW';ga.quality='MEDIUM'
try:ga.threshold=1.5;ga.size=7;ga.mix=-.83
except Exception:pass
co=ct.nodes.new('CompositorNodeComposite');ct.links.new(rl.outputs['Image'],ga.inputs['Image']);ct.links.new(ga.outputs['Image'],co.inputs['Image'])
Fed='assets/federal.png'; State='assets/state.png'

# OPENING. Wide, low view of one cropped paper. It is not an interface window.
a=cam('01 | low evidence macro',(-1.6,-7.2,5.25),(.7,.19,.15),0,44)
a2=cam('01b | narrow paper detail',(2.35,-4.32,3.75),(1.6,.15,.25),0,55)
support=[(-5.3+10.6*i/44,.17+.75*math.exp(-(((-5.3+10.6*i/44)+4.2)/2.15)**2)) for i in range(45)]
slabcurve('Near cut steel spline',0,support,.20,.79,steel).location.y=-2.45
blk=block('Recess in desk',(.26,.26,-.04),(12,6,.21),black,0)
federal=lift_sheet('Federal source sheet',Fed,(.92,.22,.11),(7.7,3.93),.13,-.11,.34)
mark=parent(block('Rectangular amber edge mark',(.84,-1.01,.050),(.73,.027,.016),glow,0),federal)
tracer=area('Localized light revealing print',(-1.45,-1.2,1.55),(1.2,.3,.1),85,.45,(1,.56,.25))
# A solid forward blade intermittently covers the bottom edge of the document.
blade=block('Foreground dark interruption',(-2.0,-2.28,.26),(4.5,.23,.53),dark,0)
h0=screenlabel('First shot heading','WHO GETS TO SLOW AI DOWN?',a,-.87,.416,.094,pale,True)
d0=screenlabel('Federal label','FEDERAL COMPLAINT   /   SEP 18, 2026',a,-.87,-.391,.044,goldtext,True)
h2=screenlabel('Key claim focus','THE SUBSCRIBERS’ CLAIM',a2,-.7,-.292,.051,goldtext,True)
d2=screenlabel('Key claim','A DEAL TO SLOW DOWN?',a2,-.7,-.365,.074,pale,True)

# ARCHIVAL CITY. The earlier picture stays visible around a full-bleed physical evidence layer.
b=cam('02 | fixed street context',(25,0,10),(25,0,0),10.40)
cityfile='assets/city.jpg'
cityob,citytex=backlit('Actual archival panorama',cityfile,(25,0,.026),(10.45,5.88),.88) if os.path.isfile(cityfile) else (None,None)
if cityob and os.path.isfile('assets/city-seq/c-0001.jpg'):
 citytex.image=bpy.data.images.load('assets/city-seq/c-0001.jpg');citytex.image.source='SEQUENCE'
 citytex.image_user.frame_duration=600;citytex.image_user.use_auto_refresh=True
statecity=lift_sheet('State filing crossing the foreground',State,(29.4,-1.16,.30),(6.13,3.10),.12,-.17,.40)
strip=parent(block('Local amber source marker',(-2.83,-1.19,.041),(.025,.33,.013),glow,0),statecity)
citywarm=area('Warm edge of foreground evidence',(28.3,-1.3,1.8),(28.13,-.2,.2),90,.7,(1,.54,.24))
s0=screenlabel('Archive place','SAN FRANCISCO',b,-4.58,2.18,.24,pale,True)
s1=screenlabel('Archive context','ARCHIVAL CITY VIEW',b,-4.58,1.85,.13,pale)
s2=screenlabel('State date','NOV 12, 2026  /  STATE COMPLAINT',b,-4.58,-2.36,.16,goldtext,True)

# TWO DOCUMENTS. Keep same paper stock and typography. Different elevation produces shadows.
c=cam('03 | still diagonal legal comparison',(49.78,-4.4,8.2),(50,0,.27),0,39)
l=lift_sheet('Federal evidence left',Fed,(47.7,.50,.115),(4.24,2.36),.065,.13,.34)
r=lift_sheet('State evidence dominant',State,(52.14,.36,.26),(4.47,2.48),.16,-.145,.34)
ltrim=parent(block('Federal small active ink rule',(-1.2,-1.06,.04),(.92,.032,.018),glow,0),l)
rtrim=parent(block('State small active ink rule',(-1.1,-1.10,.04),(.92,.032,.018),glow,0),r)
arc=slabcurve('Foreground machined reading plane',50,[(-6.5+.25*i,.12+.46*(1-((i-24)/30)**2)) for i in range(53)],.20,.38,steel);arc.location.y=-2.45
cspot=area('Point the eye at an active source',(47.5,-1.1,2.7),(47.5,.1,0),188,.84,(1,.61,.31))
cc0=screenlabel('Comparison label','TWO COMPLAINTS',c,-.89,.469,.074,pale,True)
cc1=screenlabel('Federal date and allegation','SEP 18  /  FEDERAL',c,-.82,-.322,.051,pale,True)
cc2=screenlabel('State date and request','NOV 12  /  STATE',c,.14,-.322,.051,pale,True)
lc=screenlabel('Federal request caption','ALLEGES A DEAL TO SLOW DOWN',c,-.82,-.388,.041,goldtext,True)
rc=screenlabel('State request caption','ASKS COURT TO HALT ADVANCES',c,.14,-.388,.041,goldtext,True)
clar=screenlabel('Court caveat','CLAIMS AND REQUESTS, NOT COURT FINDINGS',c,0,-.500,.047,pale,True,True)

# MECHANICAL METAPHOR. Low cropped macro inside a large cavity, not atop a display tray.
d0cam=cam('04 | slow approach inside brake housing',(73.1,-5.75,3.55),(75.58,-.0,.48),0,44)
profile=[(-7.2+.22*i,.55+.76*math.exp(-(((-7.2+.22*i)-1.65)/2.0)**2)) for i in range(66)]
for y,thick,wide,m in [(.94,.38,1.49,steel),(-.98,.49,.79,dark)]:
 pnts=profile if y>0 else [(x,.40+(z-.55)*.32) for x,z in profile]
 layer=slabcurve('Sharp cut transmission y '+str(y),75,pnts,thick,wide,m);layer.location.y=y
block('Machined recess wall',(75.5,.21,.10),(15.40,2.56,.36),black,0)
block('Recess guide face',(75.55,-.16,.342),(13.20,.55,.13),dark,0)
block('Always dim physical alignment strip',(74.67,-.17,.415),(11.64,.030,.025),cyan,0)
stopper=block('Deep stop with planar edge',(77.13,-.18,.56),(.22,.62,.48),steel,0)
pad=block('Visible dark contact seat',(76.995,-.18,.56),(.075,.52,.33),black,0)
sled=rig('Moving internal carriage',(71.6,-.18,.50))
parent(block('Internal carriage metal',(0,0,0),(.71,.47,.29),dark,0),sled)
parent(block('Ampoule in the actual carriage recess',(0,-.016,.158),(.55,.17,.024),glow,0),sled)
parent(block('Tiny copper face',(0,-.252,.032),(.46,.018,.091),al,0),sled)
spl=area('Amber contact spill',(71.6,-.11,.81),(71.6,-.65,.42),26,.44,(1,.39,.09))
if hasattr(spl.data,'use_shadow_jitter'): spl.data.use_shadow_jitter=False
for i in range(20):
 block('Fine scale cut',(72.1+i*.265,-.47,.412),(.013,.066 if i%5 else .112,.009),steel,0)
shaft=tube('Pedal shaft bearing',(77.38,.22,.62),.19,.32,dark,48)
pedalbar=block('Cut-through pedal arm',(77.47,.25,1.03),(.20,.48,1.26),steel,0);pedalbar.rotation_euler.y=.28
headline=screenlabel('Final question','WHO CONTROLS THE BRAKE?',d0cam,-.825,-.366,.091,pale,True)
ill=screenlabel('Illustrative qualifier','ILLUSTRATIVE MODEL',d0cam,-.825,-.458,.038,goldtext)
av=screenlabel('AVERO small mark','A V E R O',d0cam,.61,.398,.041,pale,True)

info=json.load(open('words.json')) if os.path.exists('words.json') else {}
ws=[(re.sub('[^a-z]','',w['word'].lower()),w.get('start')) for w in info.get('words',[])]
def cue(word,n,default):
 a=[v for t,v in ws if t==word and v is not None];return float(a[n]) if len(a)>n else default
allege=cue('allegedly',0,2.74); detail=cue('because',1,7.50);weeks=cue('weeks',0,10.08);stop=cue('stop',0,11.9)
one=cue('one',0,15.84);other=cue('other',0,18.0);neither=cue('neither',0,20.2);who=cue('who',0,24.02);pedal=cue('pedal',0,24.84)
def smooth(x):
 x=min(1.,max(0.,x));return x*x*(3-2*x)
def update(frame):
 t=(frame-1)/30;sc.frame_set(frame)
 h0.hide_render=d0.hide_render=not t<detail
 h2.hide_render=d2.hide_render=not detail<=t<weeks
 if t<weeks:
  sc.camera=a if t<detail else a2
  u=smooth((t-.18)/2.5)
  aim(a,(-1.6+.81*u,-7.2+.46*u,5.25-.52*u),(.7,.19,.15))
  mark.location.x=-2.58+3.45*smooth((t-allege+.2)/1.52)
  mark.hide_render=t<allege-.12
  tracer.location.x=-1.52+3.45*smooth((t-allege)/2.2);tracer.data.energy=48+36*smooth((t-allege)/.72)
  blade.location.x=-2.5+.48*u
  # The causal accent is locked to the actual allegation, not the camera movement.
 elif t<one:
  sc.camera=b
  if cityob and os.path.isfile('assets/city-seq/c-0001.jpg'):
   citytex.image_user.frame_offset=-round(weeks*30)
  u=smooth((t-stop+.05)/.88);statecity.location.x=34.55+(27.0-34.55)*u
  statecity.location.y=-.83+(.46*u);s2.hide_render=t<stop+.42
 elif t<who:
  sc.camera=c
  q=smooth((t-one+.14)/.6);r.location.y=.36-(1-q)*.56
  cspot.location.x=47.5+4.40*smooth((t-other)/.64)
  for ob in (rtrim,rc):ob.hide_render=t<other
  for ob in (ltrim,lc):ob.hide_render=t<one+.16
  clar.hide_render=t<neither
 else:
  sc.camera=d0cam
  u=smooth((t-who)/max(.21,pedal-who+.045))
  x=71.6+(76.60-71.6)*u;sled.location.x=x;spl.location.x=x
  pedalbar.rotation_euler.y=.28-.43*smooth((t-pedal+.04)/.28)
  q=smooth((t-pedal-.16)/3.35)
  aim(d0cam,(73.1+1.54*q,-5.75+.41*q,3.55+.48*q),(75.58+.93*q,-.0,.48))
  spl.data.energy=40+24*math.exp(-((t-pedal)/.21)**2)
  headline.hide_render=t<pedal+.24

if mode=='range':
 seg=int(args[1]); chunk=int(os.environ.get('CHUNK','45'));frames=range(1+(seg-1)*chunk,1+seg*chunk);dest='frames'
else:
 frames=[int(v) for v in args[1:]] or [105,255,424,622,790];dest='preflight-v2'
os.makedirs(dest,exist_ok=True)
for f in frames:
 update(f);sc.render.filepath=f'{os.getcwd()}/{dest}/f{f:04d}.jpg';bpy.ops.render.render(write_still=True)

