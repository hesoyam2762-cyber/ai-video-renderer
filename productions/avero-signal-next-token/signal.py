import bpy, math, sys, os, json
from mathutils import Vector
from bisect import bisect_right
from pathlib import Path
src=Path(__file__).parent
seg=int(sys.argv[sys.argv.index('--')+1])
cue=json.loads(Path('cue.json').read_text())
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
engine_ids=()
s.render.engine='BLENDER_EEVEE_NEXT' if (4,2,0) <= bpy.app.version < (5,0,0) else 'BLENDER_EEVEE'
if hasattr(s,'eevee'): s.eevee.taa_render_samples=4
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.fps=30;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
s.render.use_persistent_data=True;s.view_settings.view_transform='Standard'
s.world.color=(.015,.02,.035)
s.render.film_transparent=False
bpy.ops.object.camera_add(location=(0,0,15)); cam=bpy.context.object;cam.rotation_euler=(0,0,0);cam.data.type='ORTHO';cam.data.ortho_scale=16;s.camera=cam
def hexcol(rgb):
 h=rgb.strip('#')
 z=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in z)
def mat(name,h,strength=1):
 a=bpy.data.materials.new(name);a.use_nodes=True;n=a.node_tree.nodes;n.clear();o=n.new('ShaderNodeOutputMaterial');e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*hexcol(h),1);e.inputs[1].default_value=strength;a.node_tree.links.new(e.outputs[0],o.inputs[0]);return a
D=mat('Graphite','080C16');S=mat('Graphite blue','111D34');S2=mat('Panel blue','192842');GRAY=mat('Steel','527092');W=mat('Ice white','EAF4FF');C=mat('Signal cyan','6DE9FF');B=mat('Cobalt','385AFF');A=mat('Finding','FF7942')
fonts=Path('fonts')
normal=bpy.data.fonts.load(str(fonts/'Manrope_400Regular.ttf')) if (fonts/'Manrope_400Regular.ttf').exists() else None
bold=bpy.data.fonts.load(str(fonts/'Manrope_700Bold.ttf')) if (fonts/'Manrope_700Bold.ttf').exists() else normal
mono=bpy.data.fonts.load(str(fonts/'IBMPlexMono-Medium.ttf')) if (fonts/'IBMPlexMono-Medium.ttf').exists() else bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf')
def rect(x,y,w,h,m,z=0):
 v=[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)]
 q=bpy.data.meshes.new('solid');q.from_pydata(v,[],[(0,1,2,3)]);a=bpy.data.objects.new('plane',q);s.collection.objects.link(a);a.location=(x,y,z);q.materials.append(m);return a
def rule(x1,y1,x2,y2,m,z=.55,w=.025):
 a=rect((x1+x2)/2,(y1+y2)/2,math.hypot(x2-x1,y2-y1),w,m,z);a.rotation_euler.z=math.atan2(y2-y1,x2-x1);return a
def tx(t,x,y,size,m=W,style='head',z=1):
 d=bpy.data.curves.new(t,'FONT');d.body=t;d.size=size;d.align_y='CENTER';f={'head':bold,'body':normal,'mono':mono}[style]
 d.font=f or mono
 a=bpy.data.objects.new(t,d);s.collection.objects.link(a);a.location=(x,y,z);d.materials.append(m);return a
def dot(x,y,r,m,z=.6):
 bpy.ops.mesh.primitive_circle_add(vertices=32,radius=r,fill_type='NGON',location=(x,y,z));a=bpy.context.object;a.data.materials.append(m);return a
def bracket(x,y,w,h,m):
 for dx,dy in [(-1,-1),(1,1)]:
  xx=x+dx*w/2; yy=y+dy*h/2
  rule(xx,yy,xx-dx*.3,yy,m,w=.032);rule(xx,yy,xx,yy-dy*.27,m,w=.032)
def pic(path,x=0,y=0,w=16,h=9):
 im=bpy.data.images.load(str(path));q=mat('Image','000000');nt=q.node_tree;e=next(n for n in nt.nodes if n.type=='EMISSION')
 uv=nt.nodes.new('ShaderNodeTexCoord');p=nt.nodes.new('ShaderNodeTexImage'); p.image=im
 nt.links.new(uv.outputs['Generated'],p.inputs['Vector']);nt.links.new(p.outputs['Color'],e.inputs[0])
 return rect(x,y,w,h,q,-1)
def move(a,t,x=None,y=None,sx=None,sy=None):
 if x is not None:a.location.x=x
 if y is not None:a.location.y=y
 if x is not None or y is not None:a.keyframe_insert('location',frame=round(t*30)+1)
 if sx is not None:a.scale.x=sx
 if sy is not None:a.scale.y=sy
 if sx is not None or sy is not None:a.keyframe_insert('scale',frame=round(t*30)+1)
def show(a,t):
 f=round(t*30)+1
 a['delayed_entrance']=True
 a.hide_render=True;a.keyframe_insert('hide_render',frame=f-1)
 a.hide_render=False;a.keyframe_insert('hide_render',frame=f)
def header(n,tag):
 rule(-7.24,3.8,7.24,3.8,GRAY,w=.013)
 tx('AVERO',-7.22,4.0,.22,W,'head');tx('/  '+n+'  '+tag,-6.26,4.0,.19,C,'mono')
 tx('SIGNAL',6.01,4.0,.2,W,'mono')
def bottom(t):
 rule(-7.22,-3.69,7.22,-3.69,GRAY,w=.017)
 tx(t,-7.2,-4.01,.22,W,'mono')
def bg():
 rect(0,0,16,9,D,-2)
 for i in range(-8,9):rule(i,-3.64,i,3.76,S,w=.009,z=-1.4)
 for i in range(-3,4):rule(-8,i,8,i,S,w=.009,z=-1.4)
def group(fn,end):
 old=set(s.objects);fn();return (set(s.objects)-old,end)
def limit(objs,start,end):
 for a in objs:
  if start>0: 
   # Local element entrances keep their own later keyframes.
   fa=a.get('delayed_entrance',False)
   a.hide_render=True;a.keyframe_insert('hide_render',frame=0)
   if not fa:
    a.hide_render=False;a.keyframe_insert('hide_render',frame=round(start*30)+1)
  elif not a.get('delayed_entrance',False):
   a.hide_render=False;a.keyframe_insert('hide_render',frame=1)
  a.hide_render=True;a.keyframe_insert('hide_render',frame=round(end*30)+1)
  a.hide_render=False
t1,t2,t3,t4=[cue[k] for k in ('tokens','scores','choice','final')]
def opening():
 bg()
 file=src/'laptop.jpg'
 if file.exists():
  im=pic(file);move(im,0,x=.22,sx=1.04,sy=1.04);move(im,t1,x=0,sx=1.12,sy=1.12)
 else:
  rect(3.9,.05,7.9,5.25,S2,-1);rect(3.9,.14,7.68,5.04,D,-.9)
 header('01','КОНТЕКСТ')
 tx('Утром я выпил',-7.17,.82,.83);tx('чашку',-7.17,-.37,1.3,C)
 rule(-7.12,-1.34,-3.33,-1.34,C,w=.033)
 tx('…',-3.54,-.54,.83,W)
 show(tx('кофе?',-7.13,-2.16,.55,A,'body'),cue['coffee'])
 bracket(2.8,.12,7.8,4.4,C)
 bottom('ОДНА ФРАЗА  /  НЕСКОЛЬКО ПРОДОЛЖЕНИЙ')
def tokens():
 bg();header('02','ТОКЕНЫ');tx('Текст → токены',-7.2,2.52,1.03)
 tx('Токен может быть словом или его частью.',-7.18,1.51,.39,GRAY,'body')
 xs=[-5.8,-3.14,-.38,2.69,5.65];ws=[2.6,.91,2.86,2.76,1.87];word=['Утром','я','выпил','чашку','…']
 for i,(x,w,v) in enumerate(zip(xs,ws,word)):
  rec=rect(x,-.1,w+.09,1.24,S2,.2);tx(v,x-w*.43,-.11,.57,C if i==4 else W)
  rule(x-w*.5,-.77,x+w*.5,-.77,C if i==4 else GRAY,w=.029)
  mark=tx('0'+str(i+1),x-w*.44,-1.1,.22,C,'mono')
  show(mark,t1+.18+i*.16)
 bracket(5.62,-.09,2.18,1.53,C)
 bottom('ГРАНИЦЫ ТОКЕНОВ ЗАВИСЯТ ОТ МОДЕЛИ  /  СХЕМА')
def scores():
 bg();header('03','ВАРИАНТЫ')
 tx('Что дальше?',-7.18,2.6,1.08);tx('чашку…',-7.13,1.38,.54,C,'body')
 rule(-7.1,1.04,-.36,1.04,C,w=.029)
 info=[('кофе',1.22,5.6,C),('чая',-.14,3.82,B),('бетона',-1.50,.65,A)]
 for i,(v,y,w,m) in enumerate(info):
  tx(v,.55,y,.55,W,'head')
  rect(4.65,y-.36,5.25,.25,S2)
  a=rect(2.02+w/2,y-.36,w,.25,m,.31)
  move(a,t2+i*.11,x=2.025,sx=.004);move(a,t2+i*.11+.64,x=2.02+w/2,sx=1)
 for i,y in enumerate([1.22,-.14,-1.50]):
  rule(-.35,1.04,0,y,GRAY,w=.018)
 tx('УСЛОВНЫЕ ОЦЕНКИ',2.03,-2.81,.22,GRAY,'mono')
 bottom('ОДИН И ТОТ ЖЕ КОНТЕКСТ  /  РАЗНЫЕ ВАРИАНТЫ')
def chose():
 bg();header('04','СЛЕДУЮЩИЙ ШАГ')
 tx('чашку',-6.85,1.24,1.14,W); c=tx('кофе',-2.28,1.24,1.14,C)
 move(c,t3,x=1.2,y=.77);move(c,t3+.65,x=-2.28,y=1.24)
 bracket(-.84,1.28,3.35,1.72,C)
 tx('Следующий токен становится частью текста.',-6.79,-.08,.46,W,'body')
 for i,(x,label) in enumerate(zip([-6.72,-2.09,2.62],['КОНТЕКСТ','ОЦЕНКА','СЛЕДУЮЩИЙ ТОКЕН'])):
  tx(label,x,-1.62,.25,C if i==2 else W,'mono')
  dot(x,-2.11,.075,C if i==2 else B)
  if i<2:rule(x,-2.11,x+4.49,-2.11,GRAY,w=.025)
 pulse=dot(-6.72,-2.11,.101,C)
 move(pulse,t3+.8,x=-6.72);move(pulse,t3+2.55,x=2.62)
 bottom('НА НОВОМ КОНТЕКСТЕ  /  ПОВТОРИТЬ ЦИКЛ')
def final():
 bg();header('05','ОТВЕТ')
 tx('Ответ по одному',-7.18,1.66,1.03);tx('токену.',-7.18,.38,1.3,C)
 tx('Правдивость нужно проверять отдельно.',-7.10,-1.2,.51,W,'body')
 rule(-7.11,-.62,-2.9,-.62,A,w=.038)
 for i in range(19):
  x=1.3+i*.3;y=math.sin(i*.68)*.83
  rule(x,-1.59,x,-1.59+y,C if i%5==0 else B,w=.052)
 bottom('AVERO / SIGNAL')
for fn,start,end in [(opening,0,t1),(tokens,t1,t2),(scores,t2,t3),(chose,t3,t4),(final,t4,30)]:
 g,_=group(fn,end);limit(g,start,end)
s.frame_start=1+(seg-1)*45;s.frame_end=seg*45
s.render.filepath=str(Path.cwd()/'frames'/'f')
bpy.ops.render.render(animation=True)
