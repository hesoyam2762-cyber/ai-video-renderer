from pathlib import Path
import bpy, math, sys, json, os, bisect
from mathutils import Vector
from math import sin,cos,pi
a=sys.argv[sys.argv.index('--')+1:]; root=Path(a[0]).resolve(); lo,hi=map(int,a[1:3])
still=len(a)>3 and a[3]=='stills'
out=root/('stills' if still else 'frames');out.mkdir(exist_ok=True)
data=json.loads((root/'preview-timeline.json').read_text()); shots=data['shots']; bounds=[x['lo'] for x in shots]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version >= (4,2,0) else 'BLENDER_EEVEE'
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.fps=30;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
s.view_settings.view_transform='AgX';s.world.color=(.08,.105,.15)
if hasattr(s,'eevee') and hasattr(s.eevee,'taa_render_samples'):s.eevee.taa_render_samples=12
def paint(n,c,m=0,r=.41,e=0):
 u=bpy.data.materials.new(n);u.use_nodes=True;p=u.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=r
 p.inputs['Emission Color' if 'Emission Color' in p.inputs else 'Emission'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=e
 u.diffuse_color=(*c,1);return u
nav=paint('Midnight navy',(.009,.019,.037),.05,.60)
steel=paint('Anodized blue',(.030,.115,.240),.49,.34)
glass=paint('Cobalt glaze',(.025,.077,.165),.36,.34)
steel2=paint('Warm satin aluminium',(.345,.456,.59),.63,.37)
ochre=paint('Copper contact',(.69,.234,.049),.63,.27)
amber=paint('Active amber signal',(.95,.29,.039),.13,.37,.31)
cyan=paint('Blue trusted path',(.077,.39,.73),.10,.4,.24)
cool=paint('Frosted silver lettering',(.58,.73,.86),0,.46,.17)
muted=paint('Secondary silver lettering',(.28,.44,.60),0,.49,.11)
white=paint('Matte archival stock',(.78,.80,.79),0,.76)
ink=paint('Dense letterpress ink',(.012,.024,.044),0,.70)
warn=paint('Copper ink',(.355,.068,.017),0,.69)
green=paint('Status green',(.040,.45,.135),.13,.29,.28)
graphite=paint('Brushed dark titanium',(.060,.088,.128),.81,.32)
steel2=paint('Cold satin silver',(.37,.45,.54),.76,.29)
copper=paint('Satin copper reflector',(.81,.344,.117),.67,.28)
warm=paint('Pearl typography',(.91,.83,.68),0,.46,.58)
spark=paint('Signal hot core',(1,.35,.055),.10,.29,1.9)
back=paint('Backdrop slate',(.012,.024,.044),.21,.34)
# Lettering is an editorial overlay and never throws a ghost onto the evidence.
nt=warm.node_tree; outm=nt.nodes.get('Material Output'); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(.94,.83,.66,1); em.inputs[1].default_value=1.30; lp=nt.nodes.new('ShaderNodeLightPath');tr=nt.nodes.new('ShaderNodeBsdfTransparent');mix=nt.nodes.new('ShaderNodeMixShader');nt.links.new(lp.outputs['Is Shadow Ray'],mix.inputs[0]);nt.links.new(em.outputs[0],mix.inputs[1]);nt.links.new(tr.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],outm.inputs['Surface'])
if hasattr(warm,'shadow_method'): warm.shadow_method='NONE'
if hasattr(warm,'use_transparent_shadow'): warm.use_transparent_shadow=True
fonts=[bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf')]
per=[]; moves=[]; holds=[]
def keep(o):per.append(o);return o
def geom(n,op,pos,dim,m,b):
 op(location=pos);o=keep(bpy.context.object);o.name=n
 if dim:o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.data.materials.append(m)
 if b:
  mod=o.modifiers.new('Soft machined radius','BEVEL');mod.width=b;mod.segments=4
  o.modifiers.new('Balanced surface normals','WEIGHTED_NORMAL')
 return o
def box(n,x,y,z,w,h,d,m=steel,b=.10):
 return geom(n,bpy.ops.mesh.primitive_cube_add,(x,y,z),(w,h,d),m,b)
def disk(n,x,y,z,r,h,m=steel):
 return geom(n,lambda location:bpy.ops.mesh.primitive_cylinder_add(vertices=64,location=location),(x,y,z),(r*2,r*2,h),m,.055)
def ring(n,x,y,z,r,w=.035,m=ochre):
 o=geom(n,lambda location:bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=12,major_radius=r,minor_radius=w,location=location),(x,y,z),None,m,0)
 for p in o.data.polygons:p.use_smooth=True
 return o
def text(n,x,y,z,sz=.45,m=cool,mono=False,fit=12.5,center=False):
 c=bpy.data.curves.new(n,'FONT');c.body=n;c.size=sz;c.font=fonts[int(mono)];c.align_x='CENTER' if center else 'LEFT';c.extrude=.002 if sz>.42 else 0
 o=keep(bpy.data.objects.new(n,c));s.collection.objects.link(o);o.location=(x,y,z);c.materials.append(m)
 bpy.context.view_layer.update()
 if o.dimensions.x>fit:c.size*=fit/o.dimensions.x
 return o
def path(n,coords,m=cyan,width=.026,bezier=True):
 c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.resolution_u=16;c.bevel_depth=width;c.bevel_resolution=4
 b=c.splines.new('BEZIER' if bezier else 'POLY')
 if bezier:
  b.bezier_points.add(len(coords)-1)
  for p,co in zip(b.bezier_points,coords):p.co=co;p.handle_left_type=p.handle_right_type='AUTO'
 else:
  b.points.add(len(coords)-1)
  for p,co in zip(b.points,coords):p.co=(*co,1)
 o=keep(bpy.data.objects.new(n,c));s.collection.objects.link(o);c.materials.append(m);return o
def move(obj,start,duration,v=(0,0,0),spin=0,from_offset=False):
 moves.append((obj,start,duration,Vector(v),obj.location.copy(),spin,obj.rotation_euler.z,from_offset))
def addbar(x,y,w,m):
 return box('Precise rule',x,y,.28,w,.043,.024,m,.013)
def paper(x,y,W,H,cap,content,accent=cyan,metal=False):
 m=glass if metal else white; t=cool if metal else ink
 b=box('Anodized display' if metal else 'Matte document',x,y,.10,W,H,.22,m,.17);xx=x-W/2+.38;top=y+H/2
 q=[b,text(cap,xx,top-.64,.24,.38,t,True,W-.68),box('Edge marker',xx+.33,top-.83,.26,.68,.038,.027,accent,.014)]
 for j,line in enumerate(content):
  q.append(text(line,xx,top-1.42-.66*j,.24,.60,t,False,W-.77))
 return q
def anc(x,y,name,m=cyan):
 q=[disk('Machine socket',x,y,.30,.62,.22,glass),ring('Machine socket lip',x,y,.48,.55,.031,m),disk('Signal',x,y,.5,.13,.09,m),text(name,x,y-1.06,.38,.43,cool,False,4.15,True)]
 return q
def title(q,foot=None):
 text(q['title'],-6.76,3.55,.5,.51,cool,False,13.50)
 box('Header trimmed rule',-6.35,3.22,.25,.85,.042,.026,ochre,.015)
 if foot:text(foot,-6.76,-3.63,.64,.24,muted,True,13.5)
def smooth(x):
 x=min(1.,max(0.,x)); return x*x*(3-2*x)
def tex(name,x,y,z,w,h,uv=(0.,1.,0.,1.)):
 bpy.ops.mesh.primitive_plane_add(size=2,location=(x,y,z));o=keep(bpy.context.object);o.name=name
 o.scale=(w/2,h/2,1.);u0,u1,v0,v1=uv
 for loop in o.data.uv_layers.active.data:
  u,v=loop.uv;loop.uv=(u0+(u1-u0)*u,v0+(v1-v0)*v)
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
 itt=nt.nodes.new('ShaderNodeTexImage');itt.interpolation='Linear'
 e=nt.nodes.new('ShaderNodeEmission');outm=nt.nodes.new('ShaderNodeOutputMaterial')
 nt.links.new(itt.outputs[0],e.inputs[0]);nt.links.new(e.outputs[0],outm.inputs[0]);o.data.materials.append(m)
 return itt
def edge_grade(texture):
 # Diffuse optical falloff behind text only at the frame edges, never a plate.
 nt=texture.id_data
 pos=nt.nodes.new('ShaderNodeNewGeometry')
 sep=nt.nodes.new('ShaderNodeSeparateXYZ')
 nt.links.new(pos.outputs['Position'],sep.inputs[0])
 ab=nt.nodes.new('ShaderNodeMath');ab.operation='ABSOLUTE'
 nt.links.new(sep.outputs['Y'],ab.inputs[0])
 ramp=nt.nodes.new('ShaderNodeMapRange');ramp.clamp=True;ramp.interpolation_type='SMOOTHERSTEP'
 nt.links.new(ab.outputs[0],ramp.inputs['Value'])
 for n,v in [('From Min',2.45),('From Max',4.60),('To Min',1.),('To Max',.26)]:ramp.inputs[n].default_value=v
 nt.links.new(ramp.outputs[0],next(n for n in nt.nodes if n.type=='EMISSION').inputs['Strength'])
def tag(string,x,y,z=.9):
 w=max(2.4,.15*len(string))
 box('Source tag base',x+w/2-.14,y+.11,z-.04,w,.52,.06,nav,.12)
 return text(string,x,y,z,.30,cool,True,w-.13)
def wheel(x,y):
 group=[]
 for xx in (-.69,.67):
  for yy in (-.42,.42):
   group.append(disk('Rubber wheel',x+xx,y+yy,.16,.22,.21,nav))
 return group
def car(x,y):
 g=wheel(x,y);g.append(box('White ceramic robotaxi lower hull',x,y,.26,2.25,1.08,.40,white,.19))
 g.append(box('Blue-black glass greenhouse',x-.15,y,.55,1.15,.84,.21,glass,.11))
 g.append(disk('LiDAR pedestal',x-.10,y,.74,.19,.16,steel2))
 g.append(disk('LiDAR upper lens',x-.1,y,.83,.145,.045,cyan))
 for yy in (-.30,.30):g.append(box('Running light',x+1.00,y+yy,.36,.15,.19,.07,cool,.035))
 return [(o,o.location.x) for o in g]
def bus():
 x,y=.30,1.02
 for xx in (-1.20,1.56):
  for yy in (-.70,.70):disk('School bus tire',x+xx,y+yy,.15,.26,.23,nav)
 box('Bus underbody',x,y,.24,4.35,1.38,.35,nav,.14)
 box('School bus yellow shell',x,y,.49,4.36,1.38,.53,paint('Amber enamel',(.77,.42,.043),.26,.28),.19)
 box('Roof pressed steel',x+.05,y,.83,3.98,1.30,.24,ochre,.12)
 for xx in (-1.59,-1.05,-.51,.03,.57,1.11,1.65):
  box('Window in dark rubber gasket',x+xx,y-.67,.62,.43,.075,.22,glass,.025)
 tip=box('Deployed stop arm',x-.74,y-1.0,.38,.12,.76,.10,steel2,.03)
 sign=disk('STOP arm in lane edge',x-.74,y-1.36,.44,.30,.055,red)
 text('STOP',x-.74,y-1.44,.50,.16,cool,False,.48,True)
 for xx in (-1.86,1.86):disk('Active red school-bus lens',x+xx,y-.54,.93,.12,.05,red)
 return tip
red=paint('Active school bus red lens',(.8,.028,.02),.12,.25,1.35)
road=paint('Fine graphite asphalt',(.031,.040,.054),.02,.87)
p=road.node_tree.nodes.get('Principled BSDF');nt=road.node_tree
noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=140
bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.23;bp.inputs['Distance'].default_value=.06
nt.links.new(noise.outputs['Fac'],bp.inputs['Height']);nt.links.new(bp.outputs[0],p.inputs['Normal'])
# Soft, physical lighting using separate cool and copper reflectors (Macro 02/04).
box('Continuous studio sweep',0,0,-.55,55,32,.23,back,.08);per.clear()
lights=[]
for name,loc,level,co,size in [('Silver overhead',(-3,6,9),2150,(.72,.87,1),8.0),('Blue grazing fill',(-5,-4,4),720,(.38,.67,1),6.2),('Amber edge', (7,2,4),1220,(1,.46,.19),4.4),('Coherent high white strip',(0,-3,8),800,(.94,.97,1),6.8)]:
 d=bpy.data.lights.new(name,'AREA');d.energy=level;d.color=co;d.shape='RECTANGLE';d.size=size;d.size_y=size*.42
 o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
 lights.append(o)
bpy.ops.object.camera_add(location=(0,0,20));cam=bpy.context.object;cam.rotation_euler=(0,0,0);cam.data.type='ORTHO';cam.data.ortho_scale=16;s.camera=cam
previous=None; inode=None; ctx={}; active=None
def look(pos,target,scale):
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
def tline(n,x,y,z=.96,sz=.27,fit=12):
 o=text(n,x,y,z,sz,warm,False,fit);o.data.space_character=1.08;o.data.extrude=0;return o
def eyebrow(n,x,y,z=.96,sz=.25):
 o=tline(n,x,y,z,sz);o.data.space_character=1.39;return o
def ribbon(n,coords,wide,mat):
 # A real ribbon surface, not a thick drawn stroke. Width changes across the sweep.
 vs=[]
 for i,(x,y,z) in enumerate(coords):
  c0=coords[max(0,i-1)];c1=coords[min(len(coords)-1,i+1)]
  dx,dy=c1[0]-c0[0],c1[1]-c0[1];m=max(.001,math.hypot(dx,dy))
  w=wide*(.30+.70*sin(pi*i/(len(coords)-1))**.61)
  for side in (-1,1):vs.append((x-side*dy*w/m,y+side*dx*w/m,z+side*w*.17))
 faces=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(coords)-1)]
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],faces);me.update()
 ob=keep(bpy.data.objects.new(n,me));s.collection.objects.link(ob);me.materials.append(mat)
 for p in me.polygons:p.use_smooth=True
 st=ob.modifiers.new('Metal thickness','SOLIDIFY');st.thickness=.045
 return ob
def build(k):
 ctx={}
 if k=='inside':
  ctx['tex']=tex('Original Waymo cabin / full bleed',0,0,-.23,16.15,9.12,(.03,.96,.20,.72))
  edge_grade(ctx['tex'])
  eyebrow('A V E R O    /    M A C R O',-7.15,3.75,.02,.35)
  tline('WAYMO INTERIOR / LOS ANGELES',-7.16,-3.87,.02,.34)
  # Thin open curve, no container; enters on the stopping cue.
  ctx['open']=path('Short open copper orbit',[(2.48,-3.39,.02),(3.30,-3.37,.02),(4.24,-3.12,.02),(4.93,-2.66,.02)],spark,.025)
 elif k=='map':
  box('Tactile paper thickness',.35,-.18,.11,12.05,7.50,.12,white,.09)
  im=tex('Official NTSB source, no invented geometry',.35,-.18,.18,11.86,7.30)
  im.image=bpy.data.images.load(str(root/'map.png'),check_existing=True)
  eyebrow('THE SOURCE',-7.15,3.77,.25,.25)
  tline('NTSB / PRELIMINARY / AUSTIN, TX',-7.15,-3.85,.29,.33)
  ctx['open']=path('Fine evidence transition arc',[(-5.95,-3.7,.28),(-4.75,-3.39,.30),(-2.44,-1.09,.34),(.34,1.19,.32)],copper,.020)
 elif k=='diagram':
  # No slab around the drawing: the road is the studio surface, with real grounding.
  box('Asphalt cutaway surface',0,-.46,-.12,29,6.20,.28,road,.12)
  for yy in (-.12,-.23):box('Center stripe',0,yy,.035,26,.025,.020,ochre,.01)
  for x in range(-13,15,2):box('Perspective lane dash',x,-1.85,.034,.61,.024,.016,steel2,.006)
  bus();ctx['car']=car(-4.82,-1.00)
  # Machined receptor with a narrow copper edge, inset rather than on a panel.
  disk('Receiver footing',5.49,2.50,.05,.53,.27,graphite)
  ring('Receiver machined copper lip',5.49,2.50,.22,.46,.033,copper)
  disk('Recessed receiver glass',5.49,2.50,.17,.42,.12,glass)
  ctx['led']=disk('Receiver signal indicator',5.49,2.50,.263,.105,.04,spark)
  eyebrow('AUSTIN / JAN 12, 2026',-7.12,3.96,.30,.23)
  tline('Schematic reconstruction',-7.07,-3.22,.35,.34)
  tline('Remote assistance',3.65,3.62,.5,.34)
  ctx['question']=tline('Active school bus?',-7.01,2.65,.42,.56,6)
  ctx['outcome']=tline('No crash reported',-7.03,-2.66,.35,.47)
  ctx['answer']=tline('NO',5.12,1.71,.32,.49,1.05)
  # Macro 03/05/06: attached copper route of the request/response, with a second
  # softer filament at a different depth. It stops before the autonomous car moves.
  ctx['points']=[(-4.92+10.41*i/72,-.99+3.49*i/72+1.50*sin(pi*i/72),.86-.48*i/72+.35*sin(pi*i/72)) for i in range(73)]
  ctx['arc']=path('Copper optical request',ctx['points'],copper,.019,False)
  ctx['halo']=path('Cool edge along copper request',[(x,y+.055*sin(pi*i/72),z-.041) for i,(x,y,z) in enumerate(ctx['points'])],steel2,.008,False)
  ctx['signal']=disk('Traveling copper signal bead',-4.92,-.99,.86,.093,.076,spark)
  ctx['stopline']=path('Physical contact stop marker',[(-3.53,-1.52,.04),(-3.53,-.90,.04),(-3.53,-.61,.04)],steel2,.018)
 elif k=='highway':
  ctx['tex']=tex('Licensed running traffic footage, not Austin evidence',0,0,-.22,16.15,9.10)
  edge_grade(ctx['tex'])
  eyebrow('FROM ONE STOP TO MILLIONS OF MILES',-7.12,3.73,.02,.30)
  tline('Illustrative highway footage',-7.12,-3.84,.01,.34)
 elif k=='study':
  # Macro 07: actual evidence image is physical paper, with no glass card floating.
  ctx['paper']=box('Thick matte archival photo stock',4.24,.57,.10,6.66,7.13,.14,white,.06)
  im=tex('Original photo on evidence paper',4.24,.67,.176,6.43,6.68,(0,1,.12,.94)); im.image=bpy.data.images.load(str(root/'bus.jpg'),check_existing=True)
  text('Illustrative school bus photo',1.22,-2.90,.20,.23,ink,False,5.90)
  eyebrow('SWISS RE   /   INSURANCE STUDY',-7.04,3.36,-.334,.27)
  ctx['value']=tline('95.2% fewer',-7.07,1.83,-.334,1.08,7.7)
  ctx['qual']=tline('Bodily injury liability claims',-7.04,.98,-.334,.36,7.2)
  ctx['den']=tline('per mile vs. human benchmark',-7.04,.46,-.334,.35,7.1)
  tline('DEC 10, 2026',-7.04,-3.64,.42,.25)
  # Macro 01/08: physical fluted rails on the surface, cut into one dark
  # extrusion; amber contracts to the 4.8% endpoint, not an arbitrary size.
  vals=[(-6.97+7.61*i/48,-2.85+.22*(i/48)**2,.16+.15*i/48) for i in range(49)]
  ribbon('Machined lower fin',vals,.37,graphite)
  ribbon('Machined upper fin',[(x,y+1.00,z+.030) for x,y,z in vals],.40,graphite)
  path('Human comparison rail',[(-6.83,-1.44,.27),(-2.87,-1.40,.29),(.38,-1.33,.34)],steel2,.044)
  ctx['rail']=path('Waymo machined copper rail',[(-6.83,-2.42,.26),(-2.87,-2.37,.30),(.38,-2.24,.36)],copper,.044)
  ctx['head']=disk('Traveling rate endpoint',.38,-2.24,.365,.061,.049,spark)
  tline('HUMAN BENCHMARK',-6.98,-1.12,.40,.27)
  tline('WAYMO',-6.98,-2.04,.40,.27)
 return ctx
def anchor(k,lo,end,frac):return min(end-3,max(lo+1,data['anchors'].get(k,round(lo+(end-lo)*frac))))
frames=([round(q['lo']+(q['end']-q['lo'])*({'inside':.75,'diagram':.31,'study':.50}[q['key']]))+1 for q in shots if q['key'] in ('inside','diagram','study')] if still else range(lo,hi))
for frame in frames:
 f=frame-1;kidx=bisect.bisect_right(bounds,f)-1;q=shots[kidx];k=q['key'];a0,e0=q['lo'],q['end'];u=(f-a0)/max(1,e0-a0-1)
 if k!=active:
  for o in per:bpy.data.objects.remove(o,do_unlink=True)
  per=[];ctx=build(k);active=k;previous=None
 look((0,0,20),(0,0,0),16)
 if k=='inside':
  ctx['open'].data.bevel_factor_end=smooth((f-anchor('stopped',a0,e0,.45))/13.)
 elif k=='map':
  look((.17,-.55,19),(.17,.04,0),15.85)
  ctx['open'].data.bevel_factor_end=smooth(u)
 elif k=='diagram':
  # Fixed lens with one shallow lateral track after departure, never an orbit.
  ask=anchor('asked',a0,e0,.10);no=anchor('wrong',a0,e0,.52);go=anchor('drove',a0,e0,.67)
  dolly=.26*smooth((f-go)/38)
  look((dolly,-6.4,18),(dolly,.28,.05),16.6)
  prog=smooth((f-ask)/max(10,no-ask))
  if f>=no:prog=1-smooth((f-no)/max(10,go-no))
  idx=prog*72;offset=min(71,int(idx));fr=idx-offset
  ctx['signal'].location=Vector(ctx['points'][offset]).lerp(Vector(ctx['points'][offset+1]),fr)
  ctx['signal'].hide_render=not ask<=f<go
  drawn=smooth((f-ask)/max(10,no-ask))
  for ob in (ctx['arc'],ctx['halo']):ob.data.bevel_factor_end=drawn;ob.hide_render=f>=go or f<ask
  ctx['question'].hide_render=f<ask or f>=go
  ctx['led'].hide_render=f<no or f>=go
  ctx['answer'].hide_render=f<no or f>=go+9
  ctx['outcome'].hide_render=f<anchor('nobody',a0,e0,.75)
  ctx['stopline'].hide_render=f>=go
  slide=10.4*smooth((f-go)/max(18,anchor('flashing',a0,e0,.72)-go+12))
  for ob,x in ctx['car']:ob.location.x=x+slide
  red.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=1.5 if (f//9)%2==0 else .30
 elif k=='study':
  look((-.22,-2.35,20),(-.22,.31,0),16.12)
  t=smooth((f-anchor('fewer',a0,e0,.14))/23.);rel=1-.952*t
  ctx['rail'].data.bevel_factor_end=rel
  ctx['head'].location=(-6.83+7.21*rel,-2.42+.18*rel,.26+.10*rel)
  ctx['value'].hide_render=t<.69
 if 'tex' in ctx:
  ix=min(275,max(0,f-a0+12))
  im=bpy.data.images.load(str(root/k/f'p{ix:04d}.jpg'),check_existing=True);ctx['tex'].image=im
  if previous is not None and previous!=im and previous.users==0:bpy.data.images.remove(previous)
  previous=im
 s.frame_set(frame);s.render.filepath=str(out/f'f{frame:05d}.jpg');bpy.ops.render.render(write_still=True)
