"""AVERO 09 | market close | stage coordinates in hundredths of a metre"""
import bpy as b, sys, os, math, random
from pathlib import Path
from math import sin,cos,pi,radians
A=Path(__file__).resolve().parent/'assets'
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene; R=S.render
R.engine='CYCLES';S.cycles.samples=6;S.cycles.use_denoising=False;S.cycles.use_adaptive_sampling=False
S.cycles.max_bounces=1;S.cycles.transparent_max_bounces=14
S.cycles.filter_width=1.2
R.resolution_x=1920;R.resolution_y=1080;R.resolution_percentage=100;R.fps=30
R.image_settings.file_format='JPEG';R.image_settings.quality=99
S.view_settings.view_transform='Standard'
S.world=b.data.worlds.new("Night");S.world.color=(.002,.005,.012)
b.ops.object.camera_add(location=(0,0,30))
cam=S.camera=b.context.object;cam.data.lens=56.25;cam.data.sensor_width=36
cam.data.sensor_fit='HORIZONTAL';cam.data.clip_start=.01
blue='07101B';shade='273D51';silver='7795AC';pearl='F1F4F6';amber='FFB16A'
def rgb(h):
 return tuple(((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in (int(h[i:i+2],16)/255 for i in [0,2,4]))+(1,)
def make(n,data=None,p=None):
 o=b.data.objects.new(n,data);S.collection.objects.link(o);o.parent=p;return o
def rig(x=960,y=540,z=0,scale=1,rot=(0,0,0),p=None):
 o=make('Stage',None,p);o.location=((x-(0 if p else 960))/100,((0 if p else 540)-y)/100,z/100)
 o.scale=[scale*(1 if p else (1-z/3000))]*3;o.rotation_euler=tuple(map(radians,rot));return o
def mat(base,over=(),power=1,alpha=False,sheen=None):
 key=str((base,over,power,alpha,sheen))
 if key in M:return M[key]
 m=M[key]=b.data.materials.new(str(base));m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
 def node(t):return nt.nodes.new('ShaderNode'+t)
 def bind(n,i,v):
  if isinstance(v,b.types.NodeSocket):nt.links.new(v,n.inputs[i])
  else:n.inputs[i].default_value=v
 def op(t,x,y):
  n=node('Math');n.operation=t;bind(n,0,x);bind(n,1,y);return n.outputs[0]
 def mix(v,x,y):
  n=node('MixRGB');bind(n,0,v);bind(n,1,x);bind(n,2,y);return n.outputs[0]
 def image(src):
  n=node('TexImage');n.image=b.data.images.load(str(A/src),check_existing=True);n.extension='EXTEND';return n.outputs
 if '.' in str(base):t=image(base);c=t[0]
 else:c=rgb(base)
 for src,k in over:
  if k<=0:continue
  t=image(src);c=mix(op('MULTIPLY',t[1],k),c,t[0])
 if sheen:
  pos,width,strength,slope=sheen
  uv=node('TexCoord');sep=node('SeparateXYZ');bind(sep,0,uv.outputs['UV'])
  d=op('SUBTRACT',op('ADD',sep.outputs[0],op('MULTIPLY',sep.outputs[1],slope)),pos)
  fall=op('MAXIMUM',0,op('SUBTRACT',1,op('MULTIPLY',op('ABSOLUTE',d,0),1/width)))
  c=mix(op('MULTIPLY',strength,op('MULTIPLY',fall,fall)),c,rgb('CCE5F9'))
 e=node('Emission');bind(e,0,c);bind(e,1,power);out=e.outputs[0]
 if alpha:
  q=node('MixShader');bind(q,0,t[1]);bind(q,1,node('BsdfTransparent').outputs[0]);bind(q,2,out);out=q.outputs[0]
 bind(node('OutputMaterial'),0,out);return m
def mesh(p,m,points,faces,uv):
 me=b.data.meshes.new('Surface');me.from_pydata([(x/100,-y/100,z/100) for x,y,z in points],[],faces);me.update()
 u=me.uv_layers.new()
 for l in me.loops:
  x,y=uv[l.vertex_index];u.data[l.index].uv=(x,1-y)
 ob=make('Detail',me,p);ob.data.materials.append(m);return ob
def quad(p,m,x,y,w,h,z=0,uv=(0,0,1,1)):
 l,t,r,d=uv
 return mesh(p,m,[(x+i*w,y+j*h,z) for i,j in [(0,0),(0,1),(1,1),(1,0)]],[(0,1,2,3)],[(l,t),(l,d),(r,d),(r,t)])
def rect(p,c,*args):return quad(p,mat(c),*args)
def ink(p,file,x,y,w,h,z=0,k=1):
 if k>.001:quad(p,mat(file+'.png',alpha=True),x,y,w*k,h,z,(0,0,k,1))
def line(p,c,x,y,X,Y,r,z):
 a=math.atan2(Y-y,X-x);u=sin(a)*r/2;v=cos(a)*r/2
 mesh(p,mat(c),[(x+u,y-v,z),(x-u,y+v,z),(X-u,Y+v,z),(X+u,Y-v,z)],[(0,1,2,3)],[(0,0)]*4)
def circle(p,m,x,y,r,z,inside=0,a=0,d=2*pi,zoom=1,dx=0,dy=0):
 if r<=0 or d<=a:return
 n=max(20,int((d-a)*min(48,r/2)));pts=[];uv=[];fs=[]
 for i in range(n+1):
  theta=a+(d-a)*i/n
  for s in (inside,r):
   u=s*cos(theta);v=s*sin(theta)
   pts.append((x+u,y+v,z));uv.append((.5+dx+u/(2*r*zoom),.5+dy+v/(2*r*zoom)))
  j=i*2
  if i:fs.append((j-2,j,j+1,j-1))
 mesh(p,m,pts,fs,uv)
def lens(p,file,x,y,r,z,zoom,arc=1):
 if r<6:return
 circle(p,mat(blue),x+3,y+7,r+9,z-2)
 circle(p,mat(silver),x,y,r+3,z-1)
 circle(p,mat(file),x,y,r,z,zoom=zoom)
 circle(p,mat(pearl),x,y,r+9,z+1,r+7,-2.8,-1.34)
 circle(p,mat(amber),x,y,r+10,z+2,r+5,-1.34,-1.34+.85*arc)
def screen(p,m):quad(p,m,-960,-540,1920,1080)
def market(src,day,panel,x,y,r,zoom,path,loss):
 screen(rig(z=-140),mat(src,[('foot.png',1),('date.png',day),('panel.png',panel*1.065)]))
 p=rig(0,0,20);rect(p,blue,75,60,449,66,0);ink(p,'archive',80,53,600,82,1)
 lens(p,'tower.jpg',x,y,r,3,zoom,loss)
 if r>310:
  rect(p,blue,x-322,y+r+20,644,68,4)
  ink(p,'naslabel',x-320,y+r+20,640,72,5)
 vals=[24129.50,24479.21,24800.05,24689.01,24773.02,24186.78]
 xy=[(948+163.5*i,762-(v-24100)*186/700) for i,v in enumerate(vals)]
 for i,((u,v),(U,V)) in enumerate(zip(xy,xy[1:])):
  if path<=i:break
  k=min(path-i,1);col=amber if i==4 else 'B1CCDE'
  line(p,col,u,v,u+(U-u)*k,v+(V-v)*k,8 if i==4 else 5,2)
  circle(p,mat(col),u,v,7,3)
  if i==4:circle(p,mat(amber),u+(U-u)*k,v+(V-v)*k,12,4)
 ink(p,'loss',929,363,1021,181,3,loss)
def desk():
 screen(rig(z=-1200),mat('desk.jpg'))
def leaves(p,w,h,depth):
 for x,y,d,c in [(20,27,depth+5,'050B11'),(3,3,depth,'151A20')]:
  rect(p,c,-w/2+x,-h/2+y,w,h,-d)
 for j in range(depth,0,-2):
  col=['A59C90','706D67','857D74','B1A799','DBCEBA'][j%5]
  rect(p,col,-w/2+3,-h/2+3,w-6,h-6,-j)
def ledger(x,y,sc,angle,light,k,bar,dig=False):
 desk();p=rig(x,y,50,sc,angle)
 leaves(p,2520,1560,102)
 for i,c in enumerate(['091421','1C3043','30485C','48677B','7992A2','537085','334B62','233B50','1B2A38','0F1D2D','07101B']):
  rect(p,c,-1260+7*i,-780,7.2,1560,2+6*sin(pi*i/10))
 for yy in (-634,-586,567,617):
  rect(p,'B28C62',-1260,yy,77,6,9)
 rect(p,'08101C',-1184,-780,8,1560,2)
 rect(p,shade,-1264,-784,2528,1568,-1)
 quad(p,mat('book.jpg',sheen=(light,.29,.036,-.32)),-1260,-780,2520,1560)
 rect(p,'B4CBD9',-1259,-780,2518,2,1)
 rect(p,blue,-1200,-777,5,1554,1);rect(p,'567282',-1194,-777,2,1554,1)
 ink(p,'digits' if dig else 'money',-1075,-200,2100,528,2,k)
 if bar>0:
  rect(p,amber,-1105,364,2180*bar,6,3)

def document(x,y,sc,angle,rent,default):
 desk();p=rig(x,y,30,sc,angle)
 leaves(p,2900,1750,26)
 quad(p,mat('fine.jpg'),-1450,-875,2900,1750)
 for u,v,w,k in [(1012,961,1095,rent),(992,619,926,default)]:
  if k>0:
   rect(p,amber,u-1450,v-875+53,w*k,13,1)
   rect(p,'A75D22',u-1450,v-875+65,w*k,2,1.1)
 q=rig(192,108,600)
 rect(q,blue,0,832,936,249,0)
 rect(q,amber,87,864,5,159,1)
 ink(q,'excerpt',109,862,975,81,1)
 ink(q,'conditional',109,920,1008,109,1)
def clear():
 global M
 M={}
 for o in list(b.data.objects):
  if o!=cam:b.data.objects.remove(o,do_unlink=True)
 for group in (b.data.meshes,b.data.materials,b.data.images):
  for obj in list(group):
   if not obj.users:group.remove(obj)
def save(file):
 R.filepath=str(file);b.ops.render.render(write_still=True)
def controls():
 for n,fn in [('live',lambda:market('/tmp/mat/city/0002.jpg',0,1,463,488,341,1.14,5,1)),('explanation',lambda:ledger(970,491,.61,(-22,8,3),.19,1,1)),('document',lambda:document(927,492,.98,(-17,-5,4),1,1))]:
  clear();fn();save('/workspace/proof/'+n+'.jpg')
if '--' not in sys.argv:controls()

def ease(t,a,d):
 k=max(0,min(1,(t-a)/(d-a)))
 return k*k*(3-2*k)
def news(src,arrive):
 screen(rig(z=-300),mat(src,[('newsc.png',1.31)]))
 p=rig(0,0,0);rect(p,blue,75,60,449,66);ink(p,'archive',80,53,600,82,1)
 sheet=rig(961,499+817*(1-arrive),54,.735,(-4,1,1+6*(1-arrive)))
 rect(sheet,'070E16',-1050,-249,2126,536,-13)
 rect(sheet,'655F57',-1059,-262,2120,535,-3)
 # The small curl raises the cut edge towards the light.
 pts=[];uv=[];fs=[];rng=random.Random(332)
 for i in range(161):
  u=i/160
  for v in (0,1):
   pts.append(((u-.5)*2120,(v-.5)*535+rng.uniform(-2.2,2.2),19*math.exp(-u*30)+6*u*u))
   uv.append((u,v))
  j=i*2
  if i:fs.append((j-2,j-1,j+1,j))
 mesh(sheet,mat('headline.jpg'),pts,fs,uv)
 rect(sheet,blue,-1060,295,648,86,1)
 ink(sheet,'hlcredit',-1040,303,800,70,2)
def handset(t):
 u=ease(t,7.63,8.17);q=ease(t,7.68,10.57)
 if t<8.17:news(nyc(round(t*30)),1)
 else:desk()
 p=rig(580+25*q,724+(1-u)*1580-44*q,530,.73+.091*q,(-16+9*q,-24+13*q,-16+12*q))
 # Machined rim and chamfered side controls
 for i in range(38,0,-1):
  tint=['101725','233744','364858','7490A4','ADBFCD','435369','1B2A38'][min(6,i//5)]
  rect(p,tint,-504,-961,1008,1922,-i*2)
 for y,L in [(-528,136),(-340,138)]:
  for i in range(6):rect(p,['ADB7CA','62778C','374C61'][i%3],-520,y,23,L,-23-i*4)
 quad(p,mat('device.jpg',sheen=(-.29+.99*q,.173,.102,-.4)),-492,-949,984,1898,0,(.09,.059,.91,.941))
 if t>=8.17:
  r=rig(0,0,0)
  ink(r,'openlabel',1194,385,980,275,2,ease(t,8.16,8.57))
  rect(r,amber,1212,715,98*max(.001,ease(t,8.38,8.9)),4)
  ink(r,'illus',1329,681,420,76,1)
def cover(t):
 desk();k=(t-16.3)/3.12;u=ease(t,16.3,17.41);m=ease(t,17.82,18.75)
 p=rig(1070-76*u+52*m,1033-287*u+58*m,42,.94-.15*u+.105*m,(-18+5*u,10-5*u,-7+4*u))
 leaves(p,2240,1640,44)
 quad(p,mat('cover.jpg',sheen=(-.1+.94*k,.4,.047,-.36)),-1120,-820,2240,1640)
 if m:rect(p,amber,-982,-157,1390*m,9,1)
 quad(p,mat('filed.jpg'),-1000,63,1288,129,2)
 # travelling shadow of an upper sheet leaving the stack
 if t<16.8:
  f=rig(1000,510-1510*ease(t,16.30,16.8),900,1.05,(-8,-6,9))
  rect(f,'342E2D',-1180,-785,2320,1625,-55)
  quad(f,mat('stock.jpg'),-1180,-790,2320,1625)
def ohio(t):
 k=ease(t,25.32,31.14);a=ease(t,26.42,27.28);e=ease(t,28.50,29.34)
 p=rig(960-35*k,540,0,1)
 m=mat('ports.jpg',[('ohiotag.png',1.101*(1-ease(t,28.46,28.84))),('end.png',1.093*e)])
 tex=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.name.startswith('ports'))
 nt=m.node_tree;uv=nt.nodes.new('ShaderNodeTexCoord');vec=nt.nodes.new('ShaderNodeMapping')
 sx=.758+.222*k;sy=sx*.6771;vec.inputs[3].default_value=(sx,sy,1)
 vec.inputs[1].default_value=(.51-sx/2,.48-sy/2,0)
 nt.links.new(uv.outputs['UV'],vec.inputs[0]);nt.links.new(vec.outputs[0],tex.inputs[0])
 quad(p,m,-1000,-562.5,2000,1125)
 r=rig(0,0,10)
 lens(r,'map.jpg',1338-851*e,528,455*a-57*e,1,1.16+.04*e,a)
 if e>.24:ink(r,'endlabel',942,230,960,620,2,ease(t,29.29,29.64))
def nyc(f):return '/tmp/NYC%04d.jpg'%f
def picture(f):
 t=f/30
 if f<154:
  u=ease(t,1.69,2.22)
  market(nyc(f),1-ease(t,1.54,1.91),ease(t,1.74,2.07),645-182*u,604-116*u,341*u,1.04+.18*ease(t,1.71,5.25),4*ease(t,1.94,2.48)+ease(t,2.48,3.04),ease(t,2.79,3.32))
 elif t<7.64:news(nyc(f),ease(t,5.1,5.47))
 elif t<10.5:handset(t)
 elif t<16.3:
  q=ease(t,10.5,14.23);dig=t>=14.23
  if dig:
   k=ease(t,14.23,16.68)
   ledger(983-22*k,491,.702+.024*k,(-9,2,1.4),.33+.36*k,1,1,True)
  else:
   ledger(973-9*q,493,.594+.031*q,(-23+1.6*q,9-2*q,3.8-q),-.14+.56*q,ease(t,11.59,12.25),ease(t,11.61,12.56))
 elif t<19.4:cover(t)
 elif t<21.5:screen(rig(),mat('/tmp/GPU%04d.jpg'%(f-582+9),[('chiptag.png',1.1)]))
 elif t<25.34:
  u=ease(t,21.5,23.36);v=ease(t,23.34,24.49);k=ease(t,21.5,25.7)
  document(1032-110*u+41*v,410-53*u+186*v,.912+.076*k,(-18+3*k,-5,4.7-1.6*k),ease(t,22.26,23.11),ease(t,23.62,24.44))
 else:ohio(t)
if '--' in sys.argv:
 args=sys.argv[sys.argv.index('--')+1:]
 if args[0]=='still':
  for n in args[1:]:
   clear();picture(int(n));save('/workspace/proof/frame'+n+'.jpg')
 else:
  assert os.getenv('GITHUB_ACTIONS')=='true'
  for f in range(*map(int,args)):
   clear();picture(f);save('/tmp/shot%04d.jpg'%f)
