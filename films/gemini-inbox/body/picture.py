"""Detailed original Blender scenes for the approved AVERO Gemini look.
The camera never rolls in the body. Travel is orthogonal and motivated.
"""
from pathlib import Path
import bpy, math, sys, json, os, bisect
from mathutils import Vector
from math import sin,cos,pi
a=sys.argv[sys.argv.index('--')+1:]; root=Path(a[0]).resolve(); lo,hi=map(int,a[1:3])
still=len(a)>3 and a[3]=='stills'
out=root/'frames';out.mkdir(exist_ok=True)
data=json.loads((root/'timeline.json').read_text()); shots=data['shots']; bounds=[x['frame'] for x in shots]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version >= (4,2,0) else 'BLENDER_EEVEE'
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=60 if still else 100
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
def arranged(q):
 mode=q['mode']; tags=q['items']; a,b,c=(tags+['','',''])[:3]; n=len(tags)
 flight='live'==mode
 if flight:
  tag=text(q['title'],-6.60,-3.02,.52,.33,cool,False,12)
  w=max(2.9,min(10.3,tag.dimensions.x+.7))
  box('Recessed caption plate',-6.70+w/2,-2.88,.42,w,.57,.07,nav,.12)
  box('Caption copper edge',-6.67,-2.89,.48,.03,.35,.03,amber,.013)
  return
 title(q)
 if mode in ('desk','schedule'):
  p=paper(-3.13,.37,4.62,3.62,'SOURCE 01',[a,''],cyan)
  if b:
   r=paper(1.59,-.13,4.58,3.9,'SOURCE 02',[b,''],amber,mode=='schedule')
   for o in r:move(o,.10,.53,(.70,.30,0),from_offset=True)
  if c:
   r=paper(4.33,-1.69,4.43,1.90,'STATUS',[c],cyan,True)
   for o in r:move(o,.51,.28,(-.8,0,0),from_offset=True)
  box('Desk inlay',-.29,-2.79,-.08,12.58,.11,.08,steel2,.025)
 elif mode in ('evidence','credits'):
  y=.25; p=paper(-1.32,y,9.25,4.9,'AVERO' if mode=='credits' else 'SOURCE SUMMARY',[a,b],cyan)
  q2=paper(4.48,-.70,3.93,2.52,'CONTEXT',[c] if c else ['See source notes'],ochre,True)
  for o in q2:move(o,.42,.45,(-.4,.37,0),from_offset=True)
  box('Source anchor',-6.05,y,.22,.102,4.55,.11,cyan,.027)
 elif mode in ('compare','quote','vault'):
  for j,word in enumerate(tags):
   x=(-3.23,3.23)[j%2]
   if mode=='quote':
    import re
    amount=re.match(r'(\$[0-9,]+) (.*)',word); headline,label=amount.groups()
    pp=paper(x,-.03,5.57,4.56,label.upper(),[],cyan if j==0 else amber,j==1)
    text(headline,x,-.32,.37,.92,cool if j==1 else ink,True,4.8,True)
   elif mode=='vault':
    pp=paper(x,-.12,5.62,4.2,('TEAM AGENT CHATS & DATA' if j==0 else 'TEAM AGENT DATA'),[word],cyan if j==0 else amber,j==1)
   elif q['title']=='GRADUAL ROLLOUT' and j==1:
    pp=paper(x,-.12,5.62,4.2,'INITIAL ROLLOUT',['Business Starter','Standalone only','Web and mobile'],amber,True)
   else:pp=paper(x,-.12,5.62,4.2,('01','02')[j],[word],cyan if j==0 else amber,j==1)
   spine=box('Independent condition',x,-2.59,.19,4.16,.085,.08,cyan if j==0 else amber,.022)
   move(spine,.16+j*.15,.38,(.22,0,0),from_offset=True)
  box('No shared axis drift',0,-.2,.10,.07,4.68,.06,steel2,.022)
 elif mode=='draft':
  paper(-.71,.19,9.98,5.12,'UNSENT  /  REVIEW',[a,b],cyan)
  if c:
   p=paper(4.56,-1.2,4.03,2.00,'SCOPE',[c],amber,True)
   for o in p:move(o,.47,.40,(.60,-.34,0),from_offset=True)
  else:
   box('Protected document key',4.49,-1.45,.42,2.08,.88,.42,glass,.22)
   text('REVIEW',4.49,-1.56,.68,.30,cool,True,1.8,True)
  box('Draft underline',-2.37,-1.86,.24,3.87,.04,.05,ochre,.014)
 elif mode in ('three','callout'):
  if mode=='three':
   # Three physical tools on a single line of work, not three identical panels.
   rail=box('Desk pencil tray',0,-1.47,-.10,11.86,.34,.21,steel,.10)
   disk('Search lens bevel',-4.1,.10,.38,1.08,.46,steel2)
   disk('Search lens inset',-4.1,.10,.65,.90,.15,nav)
   ring('Search lens',-4.1,.10,.77,.71,.065,cyan)
   handle=box('Magnifier grip',-4.95,-.71,.53,1.38,.26,.23,glass,.11);handle.rotation_euler.z=.72
   pp=paper(-.16,.19,2.95,2.12,'CUSTOMER',[],cyan)
   path('Embossed envelope seam',[(-1.41,.73,.36),(-.17,-.08,.36),(1.05,.73,.36)],steel,.02,False)
   box('Calendar body',4.01,.26,.34,2.40,2.34,.51,glass,.17)
   for xx in (3.3,4.7):
    disk('Calendar binding',xx,1.2,.68,.132,.18,steel2)
   for j in range(3):
    for k in range(3):disk('Calendar grid dot',3.43+k*.56,.75-j*.53,.63,.079,.12,ochre if (j,k)==(2,1) else cyan)
   for j,(xx,tag) in enumerate(zip((-4.08,0,4.08),tags)):
    text(tag,xx,-2.16,.40,.52,cool,False,3.8,True)
    move(disk('Task alignment target',xx,-1.48,.20,.12,.17,amber),.11+.17*j,.37,(.56,0,0),from_offset=True)
  else:
   box('Wide console face',0,-.17,.07,11.6,4.5,.20,steel,.20)
   path('Two sides of the action',[(-3.9,.46,.39),(0,.46,.39),(3.9,.46,.39)],cyan,.050,False)
   for j,t in enumerate(tags):
    x=(-3.38,3.38)[j];disk('Question cap',x,.45,.52,.86,.27,glass);ring('Question outline',x,.45,.70,.74,.048,amber if j else cyan)
    text(t,x,-1.12,.36,.48,cool,False,5.3,True)
 elif mode in ('flow','tabs','gates','toggle'):
  xs=[-4.45,0,4.45] if n==3 else [-3.24,3.24]
  if mode=='toggle':
   for j,tag in enumerate(tags):
    y=1.53-j*1.48
    box('Toggle body',-4.9,y,.26,2.40,.74,.28,glass,.25)
    disk('Switch inset',-5.34,y,.45,.27,.12,nav)
    pin=disk('Switch state',-5.34,y,.55,.19,.16,[steel2,cyan,ochre][j])
    if j:move(pin,.18+j*.12,.34,(.66,0,0))
    text(tag,-3.11,y-.135,.43,.48,cool,False,9.8)
  elif mode=='tabs':
   for j,(x,tag) in enumerate(zip(xs,tags)):
    pp=paper(x,.57+(j%2)*.36,3.55,3.16,'WORKSPACE',[tag],cyan,True)
    for tL in (-.58,-.94):box('Etched tab indent',x,tL,.25,1.72,.035,.01,steel2,.005)
    move(addbar(x,-1.28,1.55,amber),.12+j*.18,.4,(.65,0,0),from_offset=True)
  elif mode in ('gates','flow'):
   start=xs[0];end=xs[-1];path('Carried path',[(start-.8,-.4,.42),(start+1,-.4,.42),(0,-.80,.42),(end-.85,-.7,.42),(end+.55,-.38,.42)],cyan,.047)
   for j,(x,t) in enumerate(zip(xs,tags)):
    if mode=='gates':
     latch=box('Vertical barrier',x,-.55,.61,.135,1.15,.84,ochre,.03)
     if q['title']=='TWO CHECKS':holds.append((latch,None,j))
     disk('Ground hub',x,-.55,.08,.56,.14,steel)
     text(t,x,1.1,.28,.40,cool,False,5.48,True)
    else:anc(x,-.43,t,cyan if j==0 else (amber if j==n-1 else cool))
   q0=disk('Single moving workpiece',start-.48,-.45,.62,.20,.14,amber)
   if q['title']=='TWO CHECKS':
    holds.append((q0,start,end))
   else:move(q0,.18,.38,(end-start-(.76 if mode=='gates' else .23),-.16,0))
  else:
   for j,(x,tag) in enumerate(zip(xs,tags)):
    shape=anc(x,-.12,tag,cyan if j==0 else amber)
    tick=box('Twin scale index',x,.98,.15,1.89,.07,.08,cyan if j==0 else amber,.03)
    move(tick,.23+j*.17,.32,(.25,0,.03),from_offset=True)
 elif mode in ('rack','chip','scope'):
  chassis=box('Structured chassis',0,.08,0,11.76,4.78,.44,steel,.26)
  box('Anodized recess',0,.08,.25,11.3,4.28,.15,nav,.24)
  for j,t in enumerate(tags):
   x=[-3.68,0,3.68][j] if n==3 else [-2.7,2.7][j]
   pp=paper(x,.52,3.21,2.55,('FIXED' if not j and mode=='chip' else ('INPUT' if not j else 'DETAIL')),[t],amber if j else cyan,True)
   for k in range(6):box('Metal contact',x-.67+k*.27,-1.23,.52,.075,.27,.075,ochre if j else steel2,.014)
   if j and mode!='scope':
    for o in pp:move(o,.21+.17*j,.44,(0,1.04,0),from_offset=True)
  if mode=='scope':
   leaf=box('Scope aperture',3.24,.15,.65,2.85,3.47,.12,steel,.18)
   move(leaf,.23,.42,(1.8,0,0))
 elif mode in ('scale','timer','rotor','beacon'):
  if mode=='scale':
   disk('Fulcrum',0,-.15,.23,.82,.22,glass)
   lever=box('Single lever',0,-.11,.42,8.2,.36,.25,steel2,.11)
   move(lever,.2,.53,(0,0,0),.14)
   for j,t in enumerate(tags):
    x=([-.0,-4,4] if n==3 else [-3.6,3.6])[j]
    ring('Measured condition',x,-.13,.55,.48,.035,amber if j else cyan)
    text(t,x,-1.37,.46,.43,cool,False,3.92,True)
  elif mode=='timer':
   for j,t in enumerate(tags):
    x=-3.14+j*6.28;r=1.35
    disk('Timing clock',x,.05,.22,r+.10,.35,glass);ring('Same clock scale',x,.05,.47,r,.049,cyan if not j else amber)
    for k in range(12):
     th=k*pi/6;disk('Tick',x+1.12*cos(th),.05+1.12*sin(th),.47,.035,.025,cool)
    hand=path('Clock hand',[(0,0,.54),(0,.93,.54)],amber if j else cyan,.055,False);hand.location=(x,.05,0)
    move(hand,.24,.49,(0,0,0),-1.6*pi)
    text(t,x,-2.0,.38,.46,cool,False,5.95,True)
  elif mode=='rotor':
   disk('Weekly report wheel',0,.15,.22,2.06,.36,steel)
   ring('Calendar ring',0,.15,.5,1.88,.05,cyan)
   spinner=path('Return pointer',[(0,0,.62),(.15,1.66,.62)],amber,.065,False);spinner.location.y=.15
   move(spinner,.16,.60,(0,0,0),1.6*pi)
   for j,t in enumerate(tags):
    x=5.15*cos(pi*(.17+.67*j));y=1.4-1.44*j
    text(t,x,y,.47,.41,cool,False,3.9,True)
  else:
   for j,t in enumerate(tags):
    x=[-4.6,0,4.6][j] if n==3 else [-3.4,3.4][j]
    disk('Status dome',x,.56,.36,.76,.62,glass)
    ring('Indicator guard',x,.56,.71,.64,.037,cyan if j else amber)
    lamp=disk('Indicator',x,.56,.74,.22,.15,green if t=='Ready' else amber if not j else steel2)
    move(lamp,.25+.16*j,.34,(0,0,.25))
    text(t,x,-.94,.39,.42,cool,False,4.3,True)
 else: raise ValueError(mode)

stage=box('Continuous stage',0,0,-.96,32,28,.26,nav,.1)
per.clear()
for name,loc,level,color,size in [('Fill',(-5,3,8),1360,(.59,.76,1),7),('Key',(-5,4,10),2350,(.93,.96,1),8),('Rim',(8,4,6),1150,(1,.66,.42),5),('Bounce',(-4,-6,5),550,(.51,.71,1),5)]:
 d=bpy.data.lights.new(name,'AREA');d.energy=level;d.color=color;d.shape='DISK';d.size=size
 o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.lens=48;s.camera=cam
plate=box('Real licensed live plate',0,0,-.5,18.48,10.395,.04,nav,0);per.clear();plate.hide_render=True
m=bpy.data.materials.new('Real live plate');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();im=nt.nodes.new('ShaderNodeTexImage');em=nt.nodes.new('ShaderNodeEmission');oo=nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(im.outputs['Color'],em.inputs[0]);nt.links.new(em.outputs[0],oo.inputs[0]);plate.data.materials.clear();plate.data.materials.append(m)
for p in plate.data.polygons:
 if p.normal.z>.9:
  for i in p.loop_indices:
   co=plate.data.vertices[plate.data.loops[i].vertex_index].co;plate.data.uv_layers.active.data[i].uv=(co.x/18.48+.5,co.y/10.395+.5)
catalog=json.loads((root/'plate-index.json').read_text()) if (root/'plate-index.json').exists() else {}
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
last=-1; prev_image=None
range_frames=range(lo,hi) if not still else [min(shots[i]['frame']+int(shots[i]['frames']*.72),data['frames']-1) for i in range(lo,hi)]
for f in range_frames:
 idx=bisect.bisect_right(bounds,f)-1;q=shots[idx]
 assert q['mode']!='approved'
 if idx!=last:
  for o in per:bpy.data.objects.remove(o,do_unlink=True)
  per=[];moves=[];holds=[];arranged(q);last=idx
 u=(f-q['frame'])/q['frames']; v=ease(u)
 motion=q['motion'];mode=q['mode']
 cam.rotation_euler=(0,0,0);x=y=0;z=21.4
 if motion=='lateral':x=.60*(2*v-1);z=22.2
 elif motion=='push':z=23.1-1.7*v
 elif motion=='pull':z=21.3+1.9*v
 elif motion=='vertical':y=.62*(2*v-1);z=22.0
 elif motion=='macro':z=21.2;y=-.2
 elif motion=='hard':z=21.5 if u<.56 else 20.85
 elif motion=='plate':
  z=20.12 if u<.63 or q['frames']<350 else 19.3
 if mode in ('gates','rack','scale','chip'):
  tilt=.138
  cam.rotation_euler=(tilt,0,0);y-=math.tan(tilt)*z
 cam.location=(x,y,z)
 for o,start,dur,delta,base,spin,rot,back in moves:
  anchor=(q.get('action_frame',q['frame']+.30*q['frames'])-q['frame'])/q['frames']
  delay=max(.02,min(.88-dur*.25,start+(anchor-.30)*.75))
  value=ease((u-delay)/dur)
  if back:value-=1
  o.location=base+delta*value;o.rotation_euler.z=rot+spin*value
 for obj, first, second in holds:
  if first is None:
   val=ease((u-(.28 if second==0 else .75))/.11);obj.location.y=-.55+.70*val;obj.location.z=.61+.22*val;continue
  # Dispatch never occurs on this beat: stop before each actual latch.
  x0=first-.86; a0=first-.29; b0=second-.30; c0=second+.39
  obj.location.x=x0+(a0-x0)*ease((u-.04)/.14)+(b0-a0)*ease((u-.35)/.29)+(c0-b0)*ease((u-.81)/.10)
  obj.location.y=-.43-.13*ease((u-.35)/.29)
 plate.hide_render=mode!='live'
 if mode=='live':
  key,offset,requested=q['items'];start=round(float(offset)*25);lenf=catalog.get(key,0)
  assert lenf>1,key
  available=max(1,lenf-start-1)
  playback=min(1.,available/(q['frames']*25/30))
  sf=min(lenf-1,start+math.floor((f-q['frame'])*25/30*playback))
  ip=root/'plates'/key/f'p{sf:05d}.jpg';new=bpy.data.images.load(str(ip),check_existing=True)
  im.image=new
  if prev_image is not None and prev_image!=new and prev_image.users==0:bpy.data.images.remove(prev_image)
  prev_image=new
 s.frame_set(f+1);s.render.filepath=str(out/f'f{f:05d}.jpg')
 bpy.ops.render.render(write_still=True)
