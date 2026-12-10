#!/usr/bin/env python3
"""AVERO authored 2.5D stage for the full spoken timeline; invokes Blender on GitHub runners."""
import bpy, json, math, os, re
from pathlib import Path
from mathutils import Vector
D=Path(os.environ["AVERO_ROOT"]); FIRST=int(os.environ["FIRST"]); LAST=int(os.environ["LAST"]); FPS=30
plan=json.loads((D/"timeline.json").read_text())
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
try:s.render.engine="BLENDER_EEVEE_NEXT"
except TypeError:s.render.engine="BLENDER_EEVEE"
s.eevee.taa_render_samples=int(os.getenv("SAMPLES",1));s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=FPS
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=11
s.frame_start=FIRST;s.frame_end=LAST;s.view_settings.view_transform="AgX"
s.world=bpy.data.worlds.new("AVERO quiet petrol");s.world.use_nodes=True;s.world.node_tree.nodes["Background"].inputs[0].default_value=(.24,.39,.45,1);s.world.node_tree.nodes["Background"].inputs[1].default_value=.22
fonts={k:bpy.data.fonts.load(v) for k,v in {'serif':'/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf','sans':'/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','mono':'/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'}.items()}
def rgb(x):
 a=[int(x[i:i+2],16)/255 for i in (0,2,4)]
 return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in a)
def palette(name,h,ambient=.8):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb(h),1);p.inputs['Roughness'].default_value=.7;p.inputs['Emission Color'].default_value=(*rgb(h),1);p.inputs['Emission Strength'].default_value=ambient;return m
ink=palette("Black green type","0e282c");cream=palette("Paper white","ffedce");paper=palette("Warm paper","e9d8bd",.58);orange=palette("Copper attention","eb7147");gold=palette("Amber attention","f7ba61")
petrol=palette("Petrol platform","153341");sea=palette("Green circuit platform","174a51");jade=palette("Jade signal","529da3");slate=palette("Ink platform","20282f");dark=palette("Knocked edge","081e22");ivory=palette("Matte ivory shell","ebe6d9",.56);leather=palette("Warm tan cloth","774a35",.58)
sets=[petrol,slate,sea];x0=0.;t0=1;t1=1
def r(name,x,y,z,w,h,d,m,bevel=.014,parent=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x if parent else x+x0,y,z));o=bpy.context.object;o.name=name;o.dimensions=(w,h,d)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:
  mod=o.modifiers.new('Physical edges','BEVEL');mod.width=bevel;mod.segments=3
 if parent:o.parent=parent
 return o
def group(name,x,y,z):
 o=bpy.data.objects.new(name,None);s.collection.objects.link(o);o.location=(x+x0,y,z);return o
def key(o,path,items):
 for at,val in items:setattr(o,path,val);o.keyframe_insert(data_path=path,frame=at)
def wrap(t,lim):
 out=['']
 for v in t.split():
  if len(out[-1])+len(v)+1>lim and out[-1]:out.append(v)
  else:out[-1]+=(' ' if out[-1] else '')+v
 return '\n'.join(out)
def tx(name,word,x,y,z,size,m=cream,k='sans',w=None,parent=None):
 d=bpy.data.curves.new(name,'FONT');d.body=wrap(word,w) if w else word;d.font=fonts[k];d.size=size;d.space_line=1.09;d.materials.append(m)
 o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=(x if parent else x+x0,y,z)
 if parent:o.parent=parent
 return o
def plane(name,x,y,z,w,h,m):
 bpy.ops.mesh.primitive_plane_add(size=2,location=(x+x0,y,z));o=bpy.context.object;o.name=name;o.scale=(w/2,h/2,1);o.data.materials.append(m);return o
def photo(file,x,y,z,w,h,mv=False,offset=0):
 m=bpy.data.materials.new(file.name);m.use_nodes=True;n=m.node_tree.nodes;lk=m.node_tree.links;n.clear()
 tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(file),check_existing=True)
 e=n.new('ShaderNodeEmission');out=n.new('ShaderNodeOutputMaterial');lk.new(tex.outputs['Color'],e.inputs['Color']);lk.new(e.outputs[0],out.inputs[0])
 if mv:
  tex.image_user.use_auto_refresh=True;tex.image_user.frame_duration=max(1,int(tex.image.frame_duration));tex.image_user.frame_start=t0;tex.image_user.frame_offset=offset
 ar=tex.image.size[0]/max(1,tex.image.size[1]);tar=w/h;uw=min(1.,tar/ar);vh=min(1.,ar/tar)
 o=plane(file.stem,x,y,z,w,h,m)
 for loop in o.data.uv_layers.active.data:
  loop.uv.x=(1-uw)/2+loop.uv.x*uw;loop.uv.y=(1-vh)/2+loop.uv.y*vh
 return o
def disc(name,x,y,z,rx,ry,m,parent=None):
 bpy.ops.mesh.primitive_circle_add(vertices=40,radius=1,fill_type='NGON',location=(x if parent else x+x0,y,z));o=bpy.context.object;o.name=name;o.scale=(rx,ry,1);o.data.materials.append(m)
 if parent:o.parent=parent
 return o
def poly(name,coords,z,m,parent=None):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata([(x,y,z) for x,y in coords],[],[list(range(len(coords)))]);mesh.materials.append(m)
 o=bpy.data.objects.new(name,mesh);s.collection.objects.link(o)
 if parent:o.parent=parent
 else:o.location.x=x0
 return o
def cue_anim(o,delay=.04,which='scale'):
 a=t0+max(2,round((t1-t0)*delay));n=min(t1,a+12)
 if which=='scale':key(o,'scale',[(t0,(.001,.001,.001)),(a,(.001,.001,.001)),(n,(1,1,1))])
 else:
  base=tuple(o.location);key(o,'location',[(t0,(base[0]-.24,base[1]-.20,base[2])),(n,base)])
def tag(label,x=-4.1,y=2.03):return tx('Evidence label',label.upper()[:53],x,y,.6,.145,gold,'mono')
def typepair(head,sub,x=-4.1,y=.78,width=23,sz=.48):
 tx('Editorial headline',head,x,y,.81,sz,cream,'serif',width)
 tx('Secondary text',sub,x,-.56,.81,.21,cream,'sans',width+6)
def lamp(x,y,z,target,power,color,size):
 bpy.ops.object.light_add(type='AREA',location=(x+x0,y,z));o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color;o.rotation_euler=(Vector((target[0]+x0,target[1],target[2]))-o.location).to_track_quat('-Z','Y').to_euler()
 if hasattr(o.data,'use_shadow'):o.data.use_shadow=False
 # Hide distant lights by constraint of maximum distance.
 if hasattr(o.data,'use_custom_distance'):o.data.use_custom_distance=True;o.data.cutoff_distance=16
def module(x,y,z,kind='voice'):
 p=group(kind,x,y,z)
 if kind=='phone':
  r('Tall glass phone body',0,0,0,2.1,3.55,.18,dark,.16,p);r('Phone screen',0,0,.105,1.92,3.28,.045,sea,.12,p)
  for n in range(3):r('Screen content line',-.12,.6-n*.47,.147,1.40-n*.18,.068,.015,ivory,.012,p)
  disc('ON indicator',.65,-.87,.15,.13,.13,jade,p)
 elif kind in ('bunny','panda','rabbit','gabbo'):
  fill=ivory if kind in ('bunny','panda','rabbit') else jade
  disc('Plush body',0,-.52,.04,.89,1.05,fill,p);disc('Plush face',0,.52,.16,.80,.63,fill,p)
  for side in (-1,1):
   disc('Distinct ear',side*.55,.95+(.44 if kind in ('bunny','rabbit') else .12),.11,.22,.59 if kind in ('bunny','rabbit') else .29,dark if kind=='panda' else fill,p)
   disc('Dark eye area',side*.24,.59,.19,.15 if kind=='panda' else .07,.13 if kind=='panda' else .07,dark,p)
  disc('Small nose',0,.39,.192,.09,.06,dark,p)
 elif kind=='washer':
  r('Enameled washer',0,0,0,2.77,3.33,.58,ivory,.13,p);r('Top control fascia',0,1.3,.32,2.57,.39,.065,sea,.045,p)
  for n in range(5):disc('Programmable control',-.88+n*.21,1.29,.365,.039,.037,gold,p)
  disc('Brushed drum surround',0,-.19,.33,1.10,1.10,jade,p);disc('Deep glass porthole',0,-.19,.355,.94,.94,dark,p)
  for j,(xx,yy) in enumerate([(-.46,-.54),(.16,-.69),(.49,-.29)]):
   q=disc('Individual folded textile',xx,yy,.368,.39,.24,(orange,leather,gold)[j],p);q.rotation_euler.z=(-.4,.32,-.6)[j]
  poly('Dinosaur paper cutout',[(-.64,-.42),(-.95,-.1),(-.43,-.19),(-.21,.04),(.22,.08),(.39,.52),(.68,.53),(.71,.34),(.51,.21),(.39,-.27),(.51,-.55),(.24,-.56),(.06,-.34),(-.22,-.31),(-.34,-.53),(-.56,-.52)],.383,jade,p)
  disc('Dinosaur eye',.59,.41,.388,.044,.044,ink,p)
 elif kind=='socks':
  r('Laundry tray',0,-.05,-.10,3.40,2.93,.16,leather,.07,p)
  for n in range(14):r('Visible woven basket thread',-1.6+n*.245,-.03,-.004,.012,2.72,.008,paper,.001,p)
  for shift,color,edge in ((-.62,jade,ivory),(.64,orange,gold)):
   poly('Knitted sock, heel and toe',[(x+shift,y) for x,y in [(-.45,1.03),(.24,1.03),(.24,-.12),(.42,-.33),(.37,-.70),(-.33,-.83),(-.71,-.71),(-.77,-.44),(-.51,-.25)]],.08,color,p)
   for j in range(4):r('Sock cuff knit rib',shift-.35+j*.16,.87,.10,.018,.28,.009,edge,.003,p)
 elif kind=='router':
  r('Router casing',0,-.25,.04,2.75,.71,.24,ivory,.08,p)
  for a in (-1,1):
   q=r('Antenna',a*.9,.52,.06,.114,1.31,.1,dark,.027,p);q.rotation_euler.z=-a*.16
  for i in range(5):disc('Link LED',-.8+i*.23,-.27,.168,.044,.041,jade if i<3 else orange,p)
 elif kind=='moon':
  disc('Lunar disc',.68,.74,.02,.78,.78,cream,p)
  disc('Crater',.88,1.01,.036,.16,.18,paper,p);disc('Crater',.34,.66,.036,.22,.11,paper,p)
  r('Car door',-.42,-.61,.12,2.1,1.17,.23,sea,.09,p);r('Side window',-.47,-.25,.26,1.64,.58,.04,jade,.06,p)
  r('Road edge',0,-1.28,-.015,3.28,.074,.025,paper,.01,p)
 elif kind=='room':
  r('Carpet',0,0,-.03,3.6,2.67,.04,leather,.09,p)
  r('Sofa',-.77,.35,.13,1.57,1.6,.24,sea,.12,p);r('Sofa back',-1.35,.35,.31,.30,1.64,.24,jade,.11,p)
  r('Television',1.31,.82,.16,.40,1.02,.16,dark,.06,p);r('TV screen edge',1.18,.82,.26,.084,.79,.05,jade,.02,p)
  disc('Soft toy',.29,-.38,.13,.34,.34,paper,p);disc('Toy ear',.10,-.14,.135,.11,.14,paper,p)
 elif kind=='tag':
  r('Uncoated product tag',0,0,.03,2.42,3.0,.102,paper,.10,p);disc('Eyelet',-.86,1.14,.094,.095,.095,dark,p)
  for i in range(3):r('Label field',.11,.57-i*.51,.093,1.76,.045,.02,ink,.01,p)
  r('Colored safety band',0,-.99,.093,1.90,.17,.02,orange,.018,p)
 elif kind in ('box','parcel','gift'):
  r('Kraft board box',0,0,0,2.70,2.53,.56,leather,.045,p);r('Paper sealing tape',.06,0,.285,.44,2.53,.016,paper,.01,p);r('Source blank field',.47,-.37,.295,.92,.4,.028,ivory,.02,p)
 else:
  r('Voice Box 2 reconstructed',0,0,0,2.25,2.55,.47,ivory,.14,p);r('Red pull loop',1.18,.63,-.04,.39,.22,.1,orange,.03,p)
  for a in range(-3,4):
   for b in range(-3,4):
    if a*a+b*b<=13:disc('Speaker hole',.16*a,-.26+.14*b,.243,.027,.027,dark,p)
  for j in range(5):r('Battery bead',-.25+.125*j,.81,.242,.062,.025,.02,jade,.007,p)
 return p
def film_path(name):
 p=D/'assets'/name
 return p if p.exists() else None
def prop_kind(x):
 t=x.lower()
 for k,vals in [('moon',('moon drum',)),('washer',('wash drum','dinosaur')),('socks',('socks','laundry shelf','laundry')),('router',('router',)),('room',('living-room','toy room','room toy','doorframe','doorway')),('tag',('kraft tag','model plate','service tag','toy tag')),('panda',('panda',)),('bunny',('bunny','rabbit')),('gabbo',('gabbo','plush')),('phone',('phone','screen','miko shield','switch')),('box',('box','package','gift','carton','parcel'))]:
  if any(v in t for v in vals):return k
 return 'voice'
def style_scene(shot):
 global x0,t0,t1
 mode=shot['layout'];head=shot['headline'];sub=shot['sub'];evidence=shot.get('evidence','');prog=int(shot['scene']);style=sets[prog%3]
 plane('Ground',0,0,-.66,18,11,style)
 # Different focal object and layout roles, continuous object position across linked shots.
 if mode=='footage' and shot.get('asset') and film_path(shot['asset']):
  mov=film_path(shot['asset']);photo(mov,0,0,-.03,10.8,6.1,True,int(shot.get('asset_offset_frames',0)))
  r('Readable source strip',0,-2.16,.52,10.1,.64,.017,dark,.01)
  tx('Footage identification',head,-4.27,-2.08,.56,.26,cream,'sans',46)
  tx('Footage source caveat',shot.get('source_label','ILLUSTRATIVE FOOTAGE'),-4.25,-2.34,.57,.126,gold,'mono')
  return
 elif mode=='document':
  flip=(prog%2==0);x=2.13 if flip else -1.02;g=group('Physical document',x,-.06,.08);g.rotation_euler.z=math.radians(-5 if flip else 4)
  r('Paper lay shadow',.07,-.09,-.038,5.08,4.35,.025,dark,.028,g);r('Paper sheet',0,0,0,5.10,4.32,.031,paper,.035,g)
  doc=film_path(shot['asset']) if shot.get('asset') else None
  if doc and doc.suffix.lower() not in ('.mp4','.webm'):
   photo(doc,x,-.05,.119,4.6,3.99)
  else:
   r('Document chapter edge',-2.28,0,.029,.08,3.89,.019,orange,.01,g)
   tx('Document evidence source',shot.get('source_label','SOURCE EXCERPT'),-2.05,1.66,.038,.15,ink,'mono',38,g)
   tx('Story claim excerpt',head,-2.05,1.04,.041,.37,ink,'serif',24,g)
   tx('Evidence supporting string',sub,-2.05,-.03,.046,.202,ink,'sans',29,g)
   tx('Editorial source coda',shot.get('qualifier','EDITORIAL EXCERPT'),-2.05,-1.69,.041,.119,ink,'mono',46,g)
  if flip:tag(shot.get('source_label','SOURCE DOCUMENT'),-4.1,2.02);tx('Anchor phrase',shot.get('left_label',head),-4.1,.64,.55,.42,cream,'serif',18)
  else:tag(shot.get('source_label','SOURCE DOCUMENT'),1.85,1.84);tx('Anchor phrase',shot.get('left_label',head),1.85,.64,.55,.40,cream,'serif',16)
 elif mode=='comparison':
  tag(shot.get('source_label','SIDE BY SIDE'))
  tx('Comparison premise',head,-4.13,1.18,.60,.44,cream,'serif',34);r('Dividing rule',0,-.47,.16,.037,2.75,.019,jade)
  g1=module(-2.2,-.54,.18,prop_kind(evidence.split('/')[0]));g2=module(2.23,-.54,.18,prop_kind(evidence.split('/')[-1]));g1.scale=g2.scale=(.57,.57,.57)
  tx('Specific comparison detail',sub,-4.1,-2.1,.61,.20,cream,'sans',69)
 elif mode=='sequence':
  tag(shot.get('source_label','SOURCE-SPECIFIC SEQUENCE'));tx('Sequence premise',head,-4.10,1.19,.67,.47,cream,'serif',42)
  g=module(-2.91,-.50,.19,prop_kind(evidence));g.scale=(.61,.61,.61)
  r('Signal path',.35,-.53,.17,5.32,.041,.02,jade);sig=disc('One quantified signal',-1.6,-.53,.22,.105,.105,gold)
  key(sig,'location',[(t0,(x0-1.60,-.53,.22)),(max(t0+3,t1-12),(x0+2.85,-.53,.22))])
  p=group('Anchored endpoint',3.09,-.52,.15);r('Endpoint box',0,0,0,1.52,1.62,.27,sea,.08,p);r('Endpoint visible display',0,.16,.15,1.16,.79,.05,paper,.05,p)
  tx('Source-specific consequence',sub,-4.10,-2.04,.61,.198,cream,'sans',66)
 else:
  tag(shot.get('source_label','ILLUSTRATIVE RECONSTRUCTION'));typepair(head,sub)
  k=prop_kind(evidence);g=module(2.78,-.27,.20,k)
  if mode=='physical' and ("duck" in evidence.lower() or "origami" in evidence.lower()):
   disc('Light table shadow',2.72,-.68,.7,.98,.46,dark);poly('Folded paper silhouette',[(1.94,-.44),(2.38,-1.03),(3.34,-.88),(3.62,-.09),(3.82,.38),(3.38,.34),(2.94,-.28)],.74,gold)
  key(g,'rotation_euler',[(t0,(-.08,.10,-.08)),(max(t0+1,t1),(.09,-.11,.055))])
  lamp(-2,3,7,(2.6,0,0),550,(1,.72,.47),5);lamp(5,-3,6,(2.6,0,0),320,(.55,.78,1),6)
for n,shot in enumerate(plan['shots']):
 t0=shot['start_frame']+1;t1=shot['end_frame_exclusive']
 if max(t0,FIRST)>min(t1,LAST):continue
 x0=22*n
 style_scene(shot)
 bpy.ops.object.camera_add(location=(x0,0,13.43));c=bpy.context.object;c.name=f"Shot {shot['scene']} {n}"
 c.data.type='ORTHO';c.data.ortho_scale=9.8;c.data.clip_end=140
 style=shot['layout'];d={'document':(.07,-.09),'physical':(.16,.10),'product':(.15,.06),'comparison':(-.075,.04),'sequence':(.05,0),'footage':(0,0)}.get(style,(.06,.02))
 key(c,'location',[(t0,(x0,0,13.43)),(max(t0+1,t1),(x0+d[0],d[1],13.43))])
 if style!='footage':
  key(c.data,'ortho_scale',[(t0,9.82),(max(t0+1,t1),9.62)])
 mark=s.timeline_markers.new(c.name,frame=t0);mark.camera=c
 if s.camera is None:s.camera=c
s.frame_set(FIRST)
validated=[i for i in plan["shots"] if min(LAST,i["end_frame_exclusive"])>=max(FIRST,i["start_frame"]+1)]
assert validated
if os.getenv("STILL_ONLY")=="1":
 s.render.filepath=os.environ["OUTPUT"];bpy.ops.render.render(write_still=True)
else:
 s.render.filepath=os.environ["OUTPUT"];bpy.ops.render.render(animation=True)
