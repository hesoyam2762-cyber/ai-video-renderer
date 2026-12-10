"""AVERO modular mechanism. Same object/shot graph at every frame and every shard."""
import bpy, math, sys, os, json
from pathlib import Path
from mathutils import Vector

argv=sys.argv[sys.argv.index('--')+1:]
seg=int(argv[0])
cue=json.loads(Path('cue.json').read_text())
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE_NEXT' if (4,2,0)<=bpy.app.version<(5,0,0) else 'BLENDER_EEVEE'
if hasattr(s,'eevee') and hasattr(s.eevee,'taa_render_samples'): s.eevee.taa_render_samples=8
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=50 if os.environ.get('AVERO_PREVIEW')=='1' else 100
s.render.fps=30;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
s.render.use_persistent_data=True
s.view_settings.view_transform='AgX';s.view_settings.exposure=-.20
try: s.view_settings.look='AgX - Medium High Contrast'
except Exception: pass
s.world.use_nodes=True
world=s.world.node_tree.nodes.get('Background')
world.inputs[0].default_value=(.24,.34,.66,1)
world.inputs[1].default_value=.24
def linear(h):
 a=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in a)
def make(n,h,rough=.3,metal=0.,coat=.3,emi=0.):
 m=bpy.data.materials.new(n);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');c=(*linear(h),1)
 p.inputs['Base Color'].default_value=c;p.inputs['Roughness'].default_value=rough
 p.inputs['Metallic'].default_value=metal;p.inputs['Coat Weight'].default_value=coat
 p.inputs['Emission Color'].default_value=c;p.inputs['Emission Strength'].default_value=emi
 m.diffuse_color=c
 return m
def acrylic(n,h):
 m=make(n,h,.15,.07,.45,.07)
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Alpha'].default_value=.12
 if hasattr(m,'surface_render_method'): m.surface_render_method='BLENDED'
 elif hasattr(m,'blend_method'):m.blend_method='HASHED'
 return m
BLUE=make('Cobalt enamel','1944ED',.26,.14,.53,.06)
DEE=make('Cobalt shadow','092074',.30,.2)
FLOOR=make('Ultramarine stage','1238F0',.69,.035,.065,.09)
FLOOR.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.15
AZ=make('Pale technical blue','507CF2',.24,.24,.55)
ICE=make('Porcelain tile','F5F5FF',.43,.01,.20,.045)
INK=make('Ink textile','101933',.34,.0,.12)
MINT=make('Quiet mint silicone','99EDC8',.36,.0,.28,.14)
OR=make('Active vermilion enamel','FF731F',.26,.01,.47,.23)
WARM=make('Amber signal','FF9E31',.24,.0,.12,.65)
STEEL=make('Polished stainless','B8C6E9',.23,.7,.50)
DARK=make('Socket ceramic','102C82',.34,.24,.33)
GL=acrylic('Optical acrylic','A1D8FF');GLR=acrylic('Rose acrylic','FFC5AE')
fontpath=Path('fonts/manrope.ttf');mono=Path('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf')
bold=bpy.data.fonts.load(str(fontpath)) if fontpath.exists() else bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
monofont=bpy.data.fonts.load(str(mono))
def mat(a,m):a.data.materials.append(m);return a
def box(n,x,y,z,w,d,h,m,b=.045,par=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
 a=bpy.context.object;a.name=n;a.dimensions=(w,d,h)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if b:
  be=a.modifiers.new('Soft machined radius','BEVEL');be.width=b;be.segments=3
  wn=a.modifiers.new('Weighted normals','WEIGHTED_NORMAL');wn.keep_sharp=True
 if par:a.parent=par
 return mat(a,m)
def cyl(n,x,y,z,r,h,m,par=None):
 bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=h,location=(x,y,z))
 a=bpy.context.object;a.name=n
 be=a.modifiers.new('Edge radius','BEVEL');be.width=min(.025,h*.28);be.segments=2
 if par:a.parent=par
 return mat(a,m)
def text(tx,x,y,z,w,m=INK,size=.5,lying=False,par=None,is_mono=False):
 q=bpy.data.curves.new(tx,'FONT');q.body=tx;q.font=monofont if is_mono else bold
 q.align_x='CENTER'; q.align_y='CENTER';q.size=size;q.space_character=1.02
 a=bpy.data.objects.new(tx,q);s.collection.objects.link(a)
 a.location=(x,y,z);a.rotation_euler=(0 if lying else math.pi/2,0,0)
 if par:a.parent=par
 mat(a,m);bpy.context.view_layer.update()
 if a.dimensions.x>w:q.size*=w/a.dimensions.x
 return a
def root(n):
 a=bpy.data.objects.new(n,None);s.collection.objects.link(a);return a
def path(n,points,r,m):
 d=bpy.data.curves.new(n,'CURVE');d.dimensions='3D';d.resolution_u=16;d.bevel_depth=r;d.bevel_resolution=4
 p=d.splines.new('BEZIER');p.bezier_points.add(len(points)-1)
 for a,v in zip(p.bezier_points,points):
  a.co=v;a.handle_left_type='AUTO';a.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,d);s.collection.objects.link(o);return mat(o,m)
def key(a,t,**props):
 for k,v in props.items():
  setattr(a,k,v);a.keyframe_insert(k,frame=round(t*30)+1)
def go(a,t,x,y,z):key(a,t,location=(x,y,z))
def hide(a,lo=0,hi=30):
 group=[a,*a.children_recursive]
 for o in group:
  if lo>0:
   key(o,0,hide_render=True);key(o,lo,hide_render=False)
  else:key(o,0,hide_render=False)
  if hi<30:key(o,hi,hide_render=True)
def tile(n,w,m=ICE):
 a=root('Die '+n)
 box('tile body',0,0,0,w,.91,.86,m,.105,a)
 box('rear mechanical base',0,.23,-.503,w-.20,.82,.22,DEE,.045,a)
 box('top marking',0,0,.433,w*.55,.025,.013,STEEL,.001,a)
 text(n,0,-.494,.005,w*.91,INK,.73,par=a)
 return a
def lid(n,cx,cy,w,d,rise):
 # Open front edge, with broad acrylic surfaces and an opaque highlight rim.
 box(n+' roof',cx,cy,rise,w,d,.065,GL,.034)
 for yy in (cy-d/2,cy+d/2):box(n+' solid optical lip',cx,yy,rise,w,.055,.045,AZ,.025)
 for dx in [-1,1]:
  box(n+' side',cx+dx*(w/2-.052),cy,rise/2,.085,d,rise,GL,.035)
  box(n+' highlight',cx+dx*(w/2-.046),cy-d/2,rise*.55,.032,.032,rise*.9,STEEL,.013)
 for x in (cx-w*.40,cx+w*.40):
  cyl('fastener',x,cy+d*.36,rise+.047,.095,.075,STEEL)
def light(n,pos,target,energy,color,size,shape='DISK',size_y=3):
 d=bpy.data.lights.new(n,'AREA');d.energy=energy;d.color=color;d.shape=shape;d.size=size
 if shape=='RECTANGLE':d.size_y=size_y
 a=bpy.data.objects.new(n,d);s.collection.objects.link(a);a.location=pos;a.rotation_euler=(Vector(target)-a.location).to_track_quat('-Z','Y').to_euler()
box('blue cyclorama',0,0,-.29,200,200,.5,FLOOR,0)
box('main stage',0,0,.06,18.3,1.56,.36,DEE,.12)
box('main rail 1',0,-.63,.37,18,.16,.28,AZ,.052)
box('main rail 2',0,.63,.37,18,.16,.28,BLUE,.052)
box('center track',0,0,.27,18,.87,.065,STEEL,.023)
for i in range(-9,10):
 x=i*.92
 box('track index',x,.57,.53,.017,.14,.008,ICE,.002)
 if i%2==0:
  cyl('track screw',x,-.71,.265,.074,.06,STEEL)
for yy in (-3.7,-2.45,-1.4):
 box('feed carriage',6.15,yy,.045,4.6,.89,.24,BLUE,.08)
 box('feed slot',6.13,yy,.167,4.1,.57,.035,DARK,.01)
for yy in (-3.7,-2.45,-1.4):
 for x in (3.97,8.35):cyl('bench screw',x,yy,.177,.067,.067,STEEL)
path('continuous mint path',[(7.9,-1.40,.22),(6.75,-1.40,.22),(5.9,-.9,.26),(5.75,-.53,.28)],.105,MINT)
path('continuous active path',[(7.9,-2.45,.205),(6.71,-2.45,.205),(5.68,-1.86,.235),(5.55,-.92,.293),(5.70,-.31,.29),(5.95,0,.28)],.14,OR)
path('inactive competitor path',[(7.91,-3.69,.2),(6.73,-3.69,.2),(5.95,-3.36,.22),(5.25,-3.09,.22)],.082,AZ)
lid('clear enable gate',5.93,.03,2.52,1.66,1.48)
lid('clear branch case',8.00,-2.57,1.05,3.54,.59)
box('acceptance lamp panel',8.35,.2,.26,1.19,.85,.39,DEE,.062)
for i in range(5):cyl('little status lamp',7.95+i*.20,.17,.48,.037,.023,MINT)
# Main sentence. The first state really is contiguous, then the same tiles separate.
main=[('УТРОМ',2.45,-5.75,-6.14),('Я',.78,-4.06,-4.28),('ВЫПИЛ',2.42,-2.42,-2.53),('ЧАШ',1.50,-.45,-.08),('КУ',.95,.80,1.01)]
subjects=[(tile(n,w),x0,xf) for n,w,x0,xf in main]
t_break=cue['tokens'];t_score=cue['scores'];t_choose=cue['choice'];t_final=cue['final']
for i,(a,x0,xf) in enumerate(subjects):
 go(a,0,x0-.65-(.13*i),0,.86)
 go(a,.16+.17*i,x0-.45,0,.86)
 go(a,.62+.17*i,x0,0,.86)
 go(a,t_break-.08,x0,0,.86)
 go(a,t_break+.28+i*.065,x0+(xf-x0)*.62,0,1.04 if i in (3,4) else .99)
 go(a,t_break+.65+i*.075,xf,0,.86)
 go(a,26.9,xf,0,.86)
# One opaque word-face physically conceals the underlying seam until the split.
join=root('Intact word face CHASHKU')
box('unbroken porcelain surface',0,-.538,0,2.50,.095,.805,ICE,.086,join)
text('ЧАШКУ',0,-.598,.005,2.24,INK,.68,par=join)
go(join,0,-.19,0,.86)
go(join,1.30,.16,0,.86)
go(join,t_break-.08,.16,0,.86)
go(join,t_break+.10,.16,-.055,.905)
go(join,t_break+.43,.16,-.12,1.92)
go(join,t_break+.68,.16,.13,2.68)
hide(join,0,t_break+.69)
blank=box('empty destination socket',5.93,0,.51,2.19,.91,.20,DARK,.16)
for x in (4.91,6.95):
 box('slot guide',x,0,.62,.10,.95,.23,OR,.035)
cursor=box('reading cursor',4.98,-.53,.92,.07,.08,.51,WARM,.035)
hide(cursor,0,t_choose+.67)
def option(word,w,m,y,show_at,finalx=6.9):
 a=tile(word,w,m)
 text(word,0,-.045,.463,w*.82,INK,.41,True,a)
 go(a,show_at-.10,8.62,y,.72);go(a,show_at+.44,finalx,y,.72)
 hide(a,show_at)
 return a
tea=option('ЧАЯ',1.74,MINT,-1.42,14.58,7.36)
coffee=option('КОФЕ',2.00,OR,-2.45,t_score+.12,7.37)
stone=option('БЕТОНА',2.21,ICE,-3.70,16.56,7.36)
go(coffee,t_choose-.20,7.37,-2.45,.72)
go(coffee,t_choose+.18,6.58,-2.38,.73)
go(coffee,t_choose+.38,5.42,-2.16,.80)
go(coffee,t_choose+.55,5.33,-1.53,.81)
go(coffee,t_choose+.72,5.46,-.65,.90)
go(coffee,t_choose+.95,5.93,0,.86)
go(coffee,t_choose+1.06,5.93,0,.86)
go(coffee,21.37,2.77,0,.86)
go(coffee,27.05,2.77,0,.86)
# Show the next iteration on the same line: a moving stop indexes one empty slot.
ext=box('extension carriage',8.41,.03,.365,1.32,.84,.16,AZ,.06)
key(ext,21.5,location=(5.28,.03,.365));key(ext,22.30,location=(4.51,.03,.365))
hide(ext,21.50)
more=tile('…',.76,ICE)
go(more,22.26,6.8,0,.86);go(more,22.69,4.52,0,.86)
hide(more,22.25,27.05)
# Story titles are precision printing on the stage, not substitute screens.
brand=text('AVERO',-6.42,-1.19,.015,2.33,ICE,.55,True)
hide(brand,0,t_score)
lab=text('КАК МОДЕЛЬ ПРОДОЛЖАЕТ ФРАЗУ',-.46,-1.39,.015,6.94,ICE,.43,True)
hide(lab,0,t_break)
lab=text('СТРОКА РАЗБИВАЕТСЯ НА ЧАСТИ',-1.10,-1.39,.015,7.30,ICE,.46,True)
hide(lab,t_break+.62,t_score)
lab=text('ИЛЛЮСТРАЦИЯ ВАРИАНТОВ',3.76,-4.25,.04,5.9,ICE,.29,True,is_mono=True)
hide(lab,t_score+.30,t_choose+.50)
lab=text('СЛЕДУЮЩИЙ ТОКЕН',3.85,-.96,.015,5.35,ICE,.41,True)
hide(lab,t_choose+.63,24.10)
lab=text('СЛЕДУЮЩИЙ ШАГ СЧИТАЕТСЯ ЗАНОВО',-.15,-1.54,.015,8.75,ICE,.46,True)
hide(lab,24.10,26.98)
# Separate verification track: the output is present, but no check light is asserted.
plate=box('verification test plate',2.63,-3.18,.245,6.85,1.1,.32,DEE,.105)
text('ПРАВДИВОСТЬ?',2.58,-3.18,.416,5.68,ICE,.50,True)
checkobjs=[plate]+[o for o in s.objects if o.type=='FONT' and o.data.body=='ПРАВДИВОСТЬ?']
for o in checkobjs:hide(o,27.0)
eye=text('ВЫБРАНО  ≠  ПРОВЕРЕНО',.72,-1.24,.015,8.7,ICE,.50,True)
hide(eye,27.10)
lamp=cyl('independent question lamp',6.56,-3.08,.32,.20,.43,OR)
hide(lamp,27.06)

light('overhead softbox',(-1,-6,9),(0,0,0),1220,(.84,.92,1),9,'RECTANGLE',5)
light('side softbox',(7,-2,7),(3,-1,0),870,(1,.89,.75),7,'RECTANGLE',3.8)
light('blue back strip',(-3,4,6),(0,0,0),1180,(.36,.52,1),6,'RECTANGLE',2.0)
light('right edge',(10,5,4),(5,-1,0),490,(.78,1,1),5)
camdata=bpy.data.cameras.new('AVERO travelling camera');cam=bpy.data.objects.new('Camera',camdata);s.collection.objects.link(cam);s.camera=cam
camdata.type='ORTHO';aim=root('Camera anti-topple')
c=cam.constraints.new('TRACK_TO'); c.target=aim;c.track_axis='TRACK_NEGATIVE_Z';c.up_axis='UP_Y'
def shot(t,x,y,dist,height,zoom,slide):
 go(aim,t,x,y,.3);go(cam,t,x+slide,y-dist,height);key(camdata,t,ortho_scale=zoom)
shot(0,-.9,-.40,13.3,9.8,17.1,-.8)
shot(2.9,-.43,-.35,12.5,9.1,16.8,.2)
shot(6.63,-.50,-.28,11.3,10.7,16.2,.5)
shot(7.5,-.51,-.15,11.0,12.1,16.35,.65)
shot(11.9,.22,-.28,10.9,11.1,16.9,.85)
shot(13.45,3.07,-1.30,10.6,11.22,12.2,1.10)
shot(16.68,3.69,-1.87,10.4,10.8,11.8,.72)
shot(19.2,3.70,-1.65,10.7,10.1,11.95,.82)
shot(20.64,2.66,-.81,10.7,10.15,14.35,.82)
shot(23.12,1.53,-.42,12.1,10.1,16.8,.82)
shot(27.05,.46,-.91,13.3,12.0,17.75,.65)
shot(30,.15,-1.05,12.9,12.2,17.95,.45)
s.frame_start=1+(seg-1)*45; s.frame_end=seg*45
s.render.filepath=str(Path.cwd()/'frames'/'f')
if os.environ.get('AVERO_PREFLIGHT')=='1':
 for f in (1,66,213,420,514,590,617,661,815,900):
  s.frame_set(f);print('DESIGN',f,'coffee',tuple(round(n,3) for n in coffee.location),'camera',round(camdata.ortho_scale,2))
 assert len(s.objects)>110
else:bpy.ops.render.render(animation=True)
