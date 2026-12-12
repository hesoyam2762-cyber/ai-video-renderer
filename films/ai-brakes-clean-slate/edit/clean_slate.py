import os,sys,math,json,re
from pathlib import Path
from functools import lru_cache
import bpy
args=sys.argv[sys.argv.index('--')+1:]; mode=args[0]
sc=bpy.context.scene
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
try:sc.render.engine='BLENDER_EEVEE_NEXT'
except:sc.render.engine='BLENDER_EEVEE'
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100 if mode=='range' else 45
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94;sc.render.fps=30
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=0;sc.view_settings.gamma=1
if hasattr(sc,'eevee'):sc.eevee.taa_render_samples=12
for color in [0]:
 world=bpy.data.worlds.new('AVERO black');world.color=(0,0,0);sc.world=world
W,H=1920,1080
BASE=[0,4500,9000,13500]
def lin(x):x=x/255;return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def color(c):return tuple(lin(int(c[i:i+2],16)) for i in (0,2,4))+(1.,)
@lru_cache(maxsize=32)
def matte(c,energy=1.):
 m=bpy.data.materials.new(c);m.use_nodes=True;n=m.node_tree.nodes;n.clear();o=n.new('ShaderNodeOutputMaterial');e=n.new('ShaderNodeEmission');e.inputs[0].default_value=color(c);e.inputs[1].default_value=energy;m.node_tree.links.new(e.outputs[0],o.inputs[0]);return m
ink=matte('26252A'); white=matte('F1F4F6'); ice=matte('C6D9E7'); steel=matte('7795AC'); dim=matte('46657D'); warm=matte('FFB16A'); pale=matte('FFD8A9')
deep=matte('07101B'); navy=matte('101F2C'); tiny=matte('2D465B')
def group(name):
 ob=bpy.data.objects.new(name,None);sc.collection.objects.link(ob);return ob
def attach(o,g):
 if g is not None:o.parent=g
 return o
def pt(x,y,z=0):return (x-W/2,H/2-y,z)
def obj(name,verts,faces,mat,g=None):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o)
 if mat:o.data.materials.append(mat)
 return attach(o,g)
def rect(g,x,y,w,h,z,mat,n='Shape'):
 return obj(n,[pt(x,y+h,z),pt(x+w,y+h,z),pt(x+w,y,z),pt(x,y,z)],[(0,1,2,3)],mat,g)
def line(g,xy,z,mat,width=2,n='Leader'):
 vs=[];fs=[]
 for (x,y),(xx,yy) in zip(xy,xy[1:]):
  dx,dy=xx-x,yy-y;l=math.hypot(dx,dy)
  if l<.0001:continue
  dx,dy=-dy/l*width*.5,dx/l*width*.5
  idx=len(vs); vs.extend([pt(x+dx,y+dy,z),pt(xx+dx,yy+dy,z),pt(xx-dx,yy-dy,z),pt(x-dx,y-dy,z)])
  fs.append((idx,idx+1,idx+2,idx+3))
 return obj(n,vs,fs,mat,g)
def circle(g,x,y,r,z,mat,n='Point'):
 v=[pt(x,y,z)]+[pt(x+r*math.cos(2*math.pi*i/32),y+r*math.sin(2*math.pi*i/32),z) for i in range(32)]
 return obj(n,v,[(0,i+1,(i+1)%32+1) for i in range(32)],mat,g)
def ends(g,x,y,w,h,z,mat,which=(0,2),s=42,width=3):
 shapes=[[(x,y+s),(x,y),(x+s,y)],[(x+w-s,y),(x+w,y),(x+w,y+s)],[(x+w,y+h-s),(x+w,y+h),(x+w-s,y+h)],[(x+s,y+h),(x,y+h),(x,y+h-s)]]
 return [line(g,shapes[i],z,mat,width,'Open corner') for i in which]
@lru_cache(maxsize=8)
def fonts(k):
 kind={400:'Regular',500:'Medium',600:'SemiBold'}[k]
 return bpy.data.fonts.load('assets/IBMPlexSans-'+kind+'.ttf',check_existing=True)
def txt(g,name,s,x,y,z,size,mat=white,k=500,side='LEFT',rz=0):
 f=bpy.data.curves.new(name,'FONT');f.body=s;f.size=size;f.font=fonts(k);f.align_x=side
 o=bpy.data.objects.new(name,f);sc.collection.objects.link(o);o.data.materials.append(mat);o.location=pt(x,y,z);o.rotation_euler.z=math.radians(rz)
 return attach(o,g)
def typ(g,name,s,x,y,size,mat=white,k=500,side='LEFT'):return txt(g,name,s,x,y,60,size,mat,k,side)
def tech(g,s,x,y,size=28,c=ice):return typ(g,s,s,x,y,size,c,500)
def mov(o,dx=0,dy=0):
 o.location.x=dx;o.location.y=dy
def hide(o,x=True):o.hide_render=x
def reflect(g,n,xy,z,col,base=0):
 c=matte(col);return obj(n,[pt(x,y,z) for x,y in xy],[tuple(range(len(xy)))],c,g)
def photo(g,name,filename,x=0,y=0,w=W,h=H,z=0,seq=None,alpha=False,uv=None,dimmer=1.):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear()
 o=n.new('ShaderNodeOutputMaterial');e=n.new('ShaderNodeEmission');im=n.new('ShaderNodeTexImage');im.image=bpy.data.images.load(filename,check_existing=True)
 im.extension='EXTEND';e.inputs[1].default_value=dimmer
 link=m.node_tree.links.new;link(im.outputs['Color'],e.inputs[0])
 if seq:
  im.image.source='SEQUENCE';im.image_user.frame_duration=seq;im.image_user.use_auto_refresh=True
 if alpha:
  a=n.new('ShaderNodeMath');a.operation='GREATER_THAN';a.inputs[1].default_value=.45
  tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader')
  link(im.outputs['Alpha'],a.inputs[0]);link(a.outputs[0],mix.inputs[0]);link(tr.outputs[0],mix.inputs[1]);link(e.outputs[0],mix.inputs[2]);link(mix.outputs[0],o.inputs[0])
  try:m.blend_method='CLIP'
  except:pass
  try:m.surface_render_method='DITHERED'
  except:pass
 else:link(e.outputs[0],o.inputs[0])
 p=rect(g,x,y,w,h,z,m,name)
 layer=p.data.uv_layers.new(name='main uv')
 coords=uv or ((0,0),(1,0),(1,1),(0,1))
 for f in p.data.polygons:
  for i in f.loop_indices:layer.data[i].uv=coords[p.data.loops[i].vertex_index]
 return p,im
def cam(name,x):
 c=bpy.data.cameras.new(name);c.type='ORTHO';c.ortho_scale=1920;c.clip_end=16000
 o=bpy.data.objects.new(name,c);sc.collection.objects.link(o);o.location=(x,0,700)
 return o
def scene(i):
 g=group('Stage '+str(i));g.location.x=BASE[i]
 return g,cam('Stage camera '+str(i),BASE[i])
# 01. Real legal excerpt set into an optically scanned matte paper surface.
# From The Source + Layout 03: warm datum and real paper, clear dark left margin.
g0,c0=scene(0)
scan_g=attach(group('Full bleed original illustration, not evidence'),g0)
photo(scan_g,'Macro optical scanner','assets/scanner.jpg',-66,-37,2052,1154,0,dimmer=.97)
paper_ink=attach(group('Case excerpt physically registered to paper'),scan_g)
txt(paper_ink,'Exact quote line 1','to slow the pace at which each',866,793,22,44,ink,500,rz=-2.6)
txt(paper_ink,'Exact quote line 2','company improves the competing',832,851,22,44,ink,500,rz=-2.6)
txt(paper_ink,'Exact quote line 3','products it sells to consumers',795,909,22,44,ink,500,rz=-2.6)
paperline=attach(group('Moving light aligned to paper excerpt'),scan_g)
line(paperline,[(839,814),(1168,831),(1365,842)],31,matte('BB541D'),5,'Localized scan trace')
line(paperline,[(839,813),(1217,833),(1365,841)],32,warm,2,'Hot center')
mpt=circle(paperline,1365,841,8,33,pale,'Scan center')
typ(g0,'Reading','A V E R O   /   C A S E   F I L E',95,121,34,white,600)
tech(g0,'SEP 18, 2026  /  FEDERAL COMPLAINT',98,941,31,ice)
leadseg=attach(group('Evidence overlay with separate tempo'),g0)
ends(leadseg,98,291,609,437,55,dim,(0,3),44,3)
lead1=typ(leadseg,'Opening hook 1','Sued for',123,418,98,white,600)
lead2=typ(leadseg,'Opening hook 2','slowing down.',123,535,98,white,600)
rule1=line(leadseg,[(122,319),(239,319)],61,warm,4)
hook2=attach(group('Second statement no accidental reflow'),g0)
typ(hook2,'Subhead contrast','THE SUBSCRIBERS’ ALLEGATION',100,414,32,ice,500)
typ(hook2,'Kinetic key phrase','TOO SLOW.',92,575,133,white,600)
short=rect(hook2,98,616,164,5,62,warm)

# 02. New authentic archival street. The projected brackets are flat on asphalt;
# exact per-frame moving-pixel cutout returns real vehicles on top of them.
g1,c1=scene(1)
_,street=photo(g1,'Actual SF street motion','assets/street/s0001.jpg',0,0,W,H,0,dimmer=.86)
car=attach(group('Projected asphalt anchor'),g1)
road=[line(car,[(868,722),(824,832),(915,831)],21,warm,5),
      line(car,[(1073,720),(1190,720),(1270,824)],21,warm,5),
      line(car,[(1207,876),(1313,875),(1290,835)],21,warm,5),
      line(car,[(800,876),(791,897),(896,895)],21,warm,5)]
dot=circle(car,1012,782,9,22,pale)
# Restore only moving pixels over the projected marker; no mask touches source overlay.
_,foreground=photo(g1,'Vehicle occlusion matte','assets/foreground/m0001.png',539*1.5,442*1.5,436*1.5,251*1.5,30,alpha=True,dimmer=.86)
cap=attach(group('Separate locked location and filing caption'),g1)
rect(cap,96,79,560,136,42,matte('0B1A28'),'Open source strip backing')
rule=line(cap,[(97,78),(162,78)],55,warm,4)
tech(cap,'SAN FRANCISCO',118,139,46,white);tech(cap,'ARCHIVAL STREET VIEW  /  2011',118,184,30,ice)
state=attach(group('Dated state filing identifier'),g1)
rect(state,1047,846,777,132,42,matte('0B1A28'),'Datum strip backing')
ends(state,1047,846,777,132,48,steel,(0,2),31,3)
typ(state,'Date heading','NOV 12, 2026',1091,900,55,white,600)
tech(state,'STATE COMPLAINT  /  SAN FRANCISCO',1091,948,33,ice)

# 03. Comparison without invented quantitative data. The same dot and open corner
# migrate from the street into a fixed double exit. Animated arrows are legal positions.
g2,c2=scene(2)
rect(g2,0,0,W,H,0,deep)
# True shaded field from the left dark portion of the plate, not a copied reference.
photo(g2,'Original slate reflection cropped','assets/aperture.jpg',0,0,W,H,1,uv=((.00,.24),(.22,.24),(.22,.99),(.00,.99)),dimmer=.92)
# A single shallow display surface, shaped and shaded rather than a stack of cards.
reflect(g2,'Physical display contact under the lower edge',[(99,298),(1811,285),(1750,878),(161,916)],2,'070C12')
reflect(g2,'Sharp cold lower metal edge',[(77,274),(1844,258),(1776,865),(145,903)],3,'2E4759')
reflect(g2,'Satin surround measured as one piece',[(77,274),(1844,258),(1766,841),(139,876)],4,'182D3E')
reflect(g2,'Inset active glass with readable dark field',[(99,296),(1816,281),(1747,819),(157,853)],5,'0D1D2B')
line(g2,[(100,294),(707,287),(1230,282)],6,matte('496678'),3,'Raking highlight across glass edge')
split=attach(group('Legal positions comparison, not metrics'),g2)
typ(split,'Lock headline','TWO CASES. TWO DIRECTIONS.',96,172,78,white,600)
tech(split,'WHAT THE PLAINTIFFS SAY',100,230,33,ice)
ends(split,99,276,1721,475,42,dim,(0,2),55,3)
for y in [379,469,559,649]:line(split,[(173,y),(1745,y)],20,tiny,1,'Alignment tracks')
line(split,[(960,352),(960,675)],21,steel,2,'Common center')
line(split,[(285,524),(1635,524)],20,dim,3,'Same comparison scale; no quantities')
gl=circle(split,960,524,11,45,pale,'Same framing point')
leftg=attach(group('Federal allegation appears on One'),split)
rightg=attach(group('State request appears on Other'),split)
tech(leftg,'FEDERAL  /  SEP 18',143,349,38,ice)
typ(leftg,'Federal claim','ALLEGES A DEAL',144,714,49,white,600)
typ(leftg,'Federal direction','TO SLOW DOWN',144,777,58,white,600)
tech(rightg,'STATE  /  NOV 12',1775,349,38,ice)
rightg.children[-1].data.align_x='RIGHT'
typ(rightg,'State request','ASKS COURT TO HALT',1778,714,49,white,600,'RIGHT')
typ(rightg,'State direction','MORE POWERFUL MODELS',1778,777,53,white,600,'RIGHT')
p1=attach(group('Left demand moves outwards'),leftg); p2=attach(group('Right demand moves outwards'),rightg)
line(p1,[(0,519),(246,519)],27,ice,5,'Cool motion stem');line(p1,[(0,519),(24,501)],27,ice,5);line(p1,[(0,519),(24,537)],27,ice,5)
line(p2,[(1674,529),(1920,529)],27,warm,5,'Amber motion stem');line(p2,[(1920,529),(1895,509)],27,warm,5);line(p2,[(1920,529),(1895,549)],27,warm,5)
ca=attach(group('Not rulings, held after cue'),g2)
rule=line(ca,[(96,894),(1824,894)],57,dim,2)
typ(ca,'Legal boundary','CLAIMS AND REQUESTS  /  NOT COURT FINDINGS',960,966,47,white,600,'CENTER')

# 04. An original aperture sits within the mechanism. Same comparison point becomes
# the first light on the physical channel; a touch wave narrows into that actual gap.
g3,c3=scene(3)
hero=attach(group('Macro optical aperture plate'),g3)
photo(hero,'Original aperture cutaway','assets/aperture.jpg',-18,-10,1956,1100,0)
pulse=attach(group('Pulse behind pressure blade'),hero)
line(pulse,[(1030,651),(1074,651)],42,matte('C56C30'),8,'Amber straight channel from source')
line(pulse,[(1032,651),(1073,651)],43,pale,3,'Pulse core')
circle(pulse,1076,651,7,44,warm,'Pulse point')
# Real photo pixels from the pressure blade move as a foreground layer and occlude
# the new pulse. The underlying matte is the original related still, not a prior cut.
bladeg=attach(group('Pressure edge foreground with restrained parallax'),hero)
photo(bladeg,'Actual reflected steel crop','assets/aperture.jpg',1351,484,568,169,54,uv=((.703,.396),(.999,.396),(.999,.552),(.703,.552)),dimmer=1.)
endtext=attach(group('Final question and illustration context'),g3)
tech(endtext,'ILLUSTRATIVE MODEL',100,900,33,ice)
typ(endtext,'Question','WHO SETS',99,524,107,white,600)
typ(endtext,'Question continued','THE SPEED?',99,646,107,white,600)
line(endtext,[(100,692),(254,692)],60,warm,4)
mar=typ(g3,'Brand identifier','A V E R O',99,210,35,ice,600)

d=json.load(open('words.json'));ws=[(re.sub('[^a-z]','',w['word'].lower()),w.get('start')) for w in d.get('words',[])]
def cue(key,n=0):
 v=[t for k,t in ws if k==key and t is not None];assert len(v)>n,key;return float(v[n])
al=cue('allegedly'); cont=cue('because',1); street_in=cue('weeks'); proj=cue('stop')
news=cue('one'); resp=cue('other'); disclaimer=cue('neither'); fin=cue('who'); press=cue('pedal')
def smooth(t):
 t=max(0.,min(1.,t));return t*t*(3-2*t)
def rec(n,x):
 n.hide_render=x
 for s in n.children:rec(s,x)
def up(frame):
 sc.frame_set(frame); t=(frame-1)/30
 if t<street_in:
  sc.camera=c0
  z=smooth((t-1.6)/3.3) if t<cont else .45+(.9-.45)*smooth((t-cont)/2.8)
  c0.location.x=BASE[0]+34*z;c0.location.y=-12*z;c0.data.ortho_scale=1920-68*z
  rec(leadseg,t>=cont);rec(hook2,t<cont)
  rec(paperline,t<al-.04)
  u=smooth((t-al+.08)/1.15);mov(paperline,465*(u-1),-33*(u-1))
  # A single key-phrase reveal, no uniform sticker choreography.
  if t>=cont:
   u=smooth((t-cont+.02)/.21);mov(hook2,-40*(1-u),0)
 elif t<news:
  sc.camera=c1
  idx=max(1,min(210,frame-round(street_in*30)))
  street.image=bpy.data.images.load(f'assets/street/s{idx:04d}.jpg',check_existing=True)
  foreground.image=bpy.data.images.load(f'assets/foreground/m{idx:04d}.png',check_existing=True)
  rec(car,t<proj);rec(state,t<proj+.37)
 elif t<fin:
  sc.camera=c2
  rec(leftg,t<news);rec(rightg,t<resp);rec(ca,t<disclaimer)
  c2.location.x=BASE[2]+10*smooth((t-news)/2.5)
  wl=smooth((t-news)/.52);wr=smooth((t-resp)/.52)
  # Arrows move on common screen axis, never indicate quantitative distances.
  mov(p1,570+383*(1-wl),0);mov(p2,-495-461*(1-wr),0)
  gl.scale=(1,1,1)
  if t>disclaimer:
   p1.hide_render=p2.hide_render=False
 else:
  sc.camera=c3
  u=smooth((t-fin)/max(.4,press-fin+.01));mov(pulse,618*u,0)
  q=smooth((t-press)/.49);mov(bladeg,0,-12*q)
  rec(pulse,t>press+.16)
  rec(endtext,t<press+.11);hide(mar,t<27.35)
  s=smooth((t-press+.03)/3.3);c3.data.ortho_scale=1920-68*s;c3.location.x=BASE[3]+48*s;c3.location.y=-11*s
  mov(endtext,48*s,-11*s);mar.location.x=99-W/2+48*s
if mode=='range':
 seg=int(args[1]);chunk=int(os.environ.get('CHUNK','45'));frames=range(1+(seg-1)*chunk,1+seg*chunk);out='frames'
else:
 frames=[int(v) for v in args[1:]] or [105,249,402,608,755,839];out='preflight'
os.makedirs(out,exist_ok=True)
for f in frames:
 up(f);sc.render.filepath=f'{os.getcwd()}/{out}/f{f:04d}.jpg';bpy.ops.render.render(write_still=True)
