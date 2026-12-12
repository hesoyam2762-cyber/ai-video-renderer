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
box('Deep studio stage',0,0,-.7,30,22,.20,nav,.08);per.clear()
for name,loc,level,co,size in [('Cool key',(-4.4,4,8),1570,(.59,.77,1),6),('Blue fill',(-5,-4,4),510,(.57,.79,1),5),('Copper rim',(7,2,6),1300,(1,.63,.36),3.7),('Silver fill',(1,-4,9),560,(.84,.93,1),7)]:
 d=bpy.data.lights.new(name,'AREA');d.energy=level;d.color=co;d.shape='DISK';d.size=size
 o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0,0,20));cam=bpy.context.object;cam.rotation_euler=(0,0,0);cam.data.type='ORTHO';cam.data.ortho_scale=16;s.camera=cam
previous=None; inode=None; ctx={}; active=None
def build(k):
 ctx={}
 if k=='inside':
  ctx['tex']=tex('Waymo interior in Los Angeles',-.95,.28,-.02,13.3,7.36,(.0,1,.28,.69))
  tag('WAYMO INTERIOR  /  LOS ANGELES',-6.92,-3.72)
  box('Recessed contrast behind headline',-4.25,3.50,.74,5.87,.69,.038,nav,.12)
  text('No one at the wheel.',-6.79,3.34,.83,.53,cool,False,5.15)
  ctx['light']=box('Amber interruption cue',-6.70,2.99,.53,.2,.04,.05,amber,.015)
 elif k=='map':
  box('Original evidence mounted on machined paper',0,-.22,.02,11.50,7.12,.14,white,.08)
  im=tex('NTSB diagram unchanged with overlay adjacent',0,-.22,.17,11.2,6.90)
  im.image=bpy.data.images.load(str(root/'map.png'),check_existing=True)
  tag('AUSTIN, TX  /  NTSB DIAGRAM',-6.99,3.62)
  tag('JANUARY 12, 2026  /  PRELIMINARY',-6.99,-4.04)
  mark=ring('Paper-locked position, school bus',.27,1.14,.30,.42,.033,amber)
  y=ring('Paper-locked position, Waymo',-2.0,.38,.30,.40,.033,cyan)
  ctx['pulse']=(mark,y)
 elif k=='diagram':
  box('Lower sculpted steel plate',0,-.62,-.09,15.2,5.55,.47,steel,.24)
  box('Road with true contact shadows',0,-.60,.07,14.55,4.73,.19,road,.18)
  for yy in (-.19,-.30):box('Center stripe',0,yy,.17,13.8,.032,.018,ochre,.011)
  for x in range(-6,7,2):box('Lane divider dash',x,-1.65,.18,.67,.031,.018,steel2,.011)
  box('Roadside anchor socket',5.38,1.93,.36,1.55,1.02,.44,glass,.14)
  ring('Answer socket lip',5.38,1.93,.61,.32,.045,steel2)
  bus();ctx['car']=car(-4.9,-1.0)
  tag('SCHEMATIC RECONSTRUCTION',-6.96,-3.88)
  text('Remote assistance',2.93,3.2,.37,.45,cool,False,5.0)
  ctx['question']=text('ACTIVE SCHOOL BUS?',-6.95,3.2,.37,.46,cool,False,8)
  ctx['outcome']=text('NO CRASH REPORTED IN AUSTIN',-6.96,-3.02,.92,.35,cool,True,9)
  ctx['stopline']=box('Short stop-state mark on the road',-3.63,-1.0,.185,.05,.97,.028,cyan,.013)
  ctx['answer']=text('NO',5.38,1.79,.70,.57,cool,True,1.0,True)
  ctx['signal']=disk('Moving copper request',-4.9,-1,.88,.13,.06,amber)
  path('Direct signal path, no steering indicated',[(-4.95,-.91,.73),(-3.9,1.78,.74),(.70,2.67,.75),(5.38,1.93,.73)],ochre,.035,True)
 elif k=='highway':
  ctx['tex']=tex('Stock traffic moving',0,0,-.02,16,9)
  tag('ILLUSTRATIVE HIGHWAY FOOTAGE',-6.96,-3.88)
  ctx['words']=tag('FROM ONE INCIDENT TO MILLIONS OF MILES',-6.94,3.15)
 elif k=='study':
  im=tex('School bus photo, not Austin evidence',4.08,.14,.08,6.76,7.43,(0,1,.12,.94)); im.image=bpy.data.images.load(str(root/'bus.jpg'),check_existing=True)
  tag('ILLUSTRATIVE PHOTO',1.18,-3.20)
  text('THE INSURANCE DATA',-7.06,3.2,.45,.44,cool,True,7.3)
  text('95.2% fewer',-7.02,1.66,.52,.79,cool,False,7.0)
  text('Bodily injury liability claims',-7.02,.75,.49,.39,cool,False,7.0)
  text('per mile vs. human benchmark',-7.02,.15,.49,.36,cool,False,7.0)
  box('Deep machined rail backing',-3.85,-1.57,.19,6.34,1.82,.28,steel,.21)
  text('HUMAN BENCHMARK',-6.83,-1.05,.51,.28,cool,True,5.8)
  text('WAYMO',-6.83,-1.82,.51,.28,cool,True,2.1)
  box('Human benchmark full track',-3.85,-1.33,.36,5.96,.14,.07,steel2,.045)
  ctx['rail']=box('Waymo relative claim rate gold track',-3.85,-2.14,.36,5.96,.13,.08,amber,.04)
  text('SWISS RE  /  DEC 10, 2026',-6.99,-3.22,.50,.28,cool,True,7.0)
 return ctx
def anchor(k,lo,end,frac):return min(end-3,max(lo+1,data['anchors'].get(k,round(lo+(end-lo)*frac))))
frames=([round(q['lo']+(q['end']-q['lo'])*.72)+1 for q in shots if q['key'] in ('inside','diagram','study')] if still else range(lo,hi))
for frame in frames:
 f=frame-1;kidx=bisect.bisect_right(bounds,f)-1;q=shots[kidx];k=q['key'];a0,e0=q['lo'],q['end'];u=(f-a0)/max(1,e0-a0-1)
 if k!=active:
  for o in per:bpy.data.objects.remove(o,do_unlink=True)
  per=[];ctx=build(k);active=k;previous=None
 cam.location=(0,0,20);cam.data.ortho_scale=16
 if k=='inside':
  t=smooth((f-anchor('stopped',a0,e0,.45))/15.);ctx['light'].scale.x=1+11*t
  ctx['light'].location.x=-6.7+1.1*t
 elif k=='map':
  for j,o in enumerate(ctx['pulse']):o.scale=(1+.09*sin(u*5+j),)*3
 elif k=='diagram':
  ask=anchor('asked',a0,e0,.10);no=anchor('wrong',a0,e0,.52);go=anchor('drove',a0,e0,.67)
  qpos=smooth(max(0,(f-ask))/max(9,no-ask))
  if f>=no:qpos=1-smooth((f-no)/max(9,go-no))
  z=ctx['signal'];z.location=( -4.95+10.33*qpos, -.91+2.84*qpos+2.20*sin(pi*qpos),.85)
  ctx['answer'].hide_render=f<no
  ctx['outcome'].hide_render=f<anchor('nobody',a0,e0,.75)
  ctx['stopline'].hide_render=f>=go
  z.hide_render=f>=go+7
  moveby=9.6*smooth((f-go)/max(18,anchor('flashing',a0,e0,.72)-go+16))
  for ob,x in ctx['car']:ob.location.x=x+moveby
  red.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=1.6 if (f//10)%2==0 else .30
  cam.location.x=.22*smooth((f-go)/30)
 elif k=='study':
  t=smooth((f-anchor('fewer',a0,e0,.14))/20.);scale=1-.952*t
  ctx['rail'].scale.x=scale;ctx['rail'].location.x=-6.83+2.98*scale
 if 'tex' in ctx:
  ix=min(275,max(0,f-a0+12))
  im=bpy.data.images.load(str(root/k/f'p{ix:04d}.jpg'),check_existing=True);ctx['tex'].image=im
  if previous is not None and previous!=im and previous.users==0:bpy.data.images.remove(previous)
  previous=im
 s.frame_set(frame);s.render.filepath=str(out/f'f{frame:05d}.jpg');bpy.ops.render.render(write_still=True)
