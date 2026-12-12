"""AVERO Macro: fiber optics, 4 distinct macro compositions and no camera orbit."""
import bpy as b, math as m, json, sys
from pathlib import Path
from mathutils import Vector
s=b.context.scene
b.ops.object.select_all(action='SELECT');b.ops.object.delete(use_global=False)
s.render.engine='BLENDER_EEVEE_NEXT' if b.app.version[:2] >= (4,2) else 'BLENDER_EEVEE'
if hasattr(s,'eevee'):
 for a in ('taa_render_samples','taa_samples'):
  if hasattr(s.eevee,a):setattr(s.eevee,a,12)
s.render.resolution_x,s.render.resolution_y=1920,1080
s.render.fps=30;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
s.render.use_persistent_data=True
s.view_settings.view_transform='AgX'
try:s.view_settings.look='AgX - Medium High Contrast'
except:pass
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.16,.22,.35,1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.22
s.use_nodes=True;nt=s.node_tree
layer=nt.nodes.get('Render Layers');out=nt.nodes.get('Composite')
g=nt.nodes.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='HIGH'
if 'Threshold' in g.inputs:g.inputs['Threshold'].default_value=1.5
else:g.threshold=1.5
nt.links.new(layer.outputs['Image'],g.inputs['Image']);nt.links.new(g.outputs['Image'],out.inputs['Image'])
def rgb(h):
 a=[int(h[i:i+2],16)/255 for i in [0,2,4]]
 return tuple(x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in a)
def mat(n,h,r=.35,met=.3,e=0,rough=False):
 d=b.data.materials.new(n);d.use_nodes=True;p=d.node_tree.nodes.get('Principled BSDF');c=(*rgb(h),1)
 for k,v in [('Base Color',c),('Metallic',met),('Roughness',r),('Emission Color',c),('Emission Strength',e)]:p.inputs[k].default_value=v
 if rough:
  ns=d.node_tree.nodes;lk=d.node_tree.links
  tex=ns.new('ShaderNodeTexCoord');mul=ns.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(5,350,55);lk.new(tex.outputs['Generated'],mul.inputs[0])
  no=ns.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=3;lk.new(mul.outputs[0],no.inputs['Vector']);ramp=ns.new('ShaderNodeMapRange');ramp.inputs['To Min'].default_value=max(.1,r-.12);ramp.inputs['To Max'].default_value=r+.13;lk.new(no.outputs['Fac'],ramp.inputs[0]);lk.new(ramp.outputs[0],p.inputs['Roughness'])
  bump=ns.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.008;lk.new(no.outputs['Fac'],bump.inputs['Height']);lk.new(bump.outputs[0],p.inputs['Normal'])
 return d
def emit(n,h,e):
 d=b.data.materials.new(n);d.use_nodes=True;ns=d.node_tree.nodes;ns.clear();p=ns.new('ShaderNodeEmission');p.inputs[0].default_value=(*rgb(h),1);p.inputs[1].default_value=e;d.node_tree.links.new(p.outputs[0],ns.new('ShaderNodeOutputMaterial').inputs[0]);return d
ground=mat('Ocean-blue satin set','263B50',.32,.42,rough=True)
body=mat('Brushed dark titanium','3B526B',.27,.83,rough=True)
edge=mat('Machined polished facets','A7C0D4',.23,.74,rough=True)
well=mat('Recess shadow','151E2B',.31,.43)
sheath=mat('Blue glass cladding · cutaway convention','335C80',.22,.47)
core=mat('Optical core · cutaway convention','6C96B7',.23,.45,.12)
copper=mat('Warm swept edge','C28952',.30,.65)
amber=emit('Pulse amber','FF8A23',5.3);hot=emit('Tiny warm pulse core','FFEAD1',10)
cold=emit('Quiet cool trace','6295B4',.95);ink=emit('Warm white label','F2F1ED',1.45);sub=emit('Secondary text','A4BBCB',1.15);tiny=emit('Brushed technical rule','5A798D',.75)
font=b.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
bold=b.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
origin=0
def P(p):return (p[0]+origin,p[1],p[2])
def material(o,d):o.data.materials.append(d);return o
def cube(n,p,d,mt,be=.09):
 b.ops.mesh.primitive_cube_add(size=1,location=P(p));o=b.context.object;o.name=n;o.dimensions=d;b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if be:
  x=o.modifiers.new('Curved machined edge','BEVEL');x.width=min(be,min(d)*.46);x.segments=5;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return material(o,mt)
def sphere(n,p,r,mt):
 b.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=r,location=P(p));o=b.context.object;o.name=n
 for z in o.data.polygons:z.use_smooth=True
 return material(o,mt)
def boss(n,p,r,depth,mt,axis='z'):
 b.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=depth,location=P(p),rotation=(0,m.pi/2 if axis=='x' else 0,0));o=b.context.object;o.name=n
 x=o.modifiers.new('Round bevel','BEVEL');x.width=min(.04,depth*.23);x.segments=4;o.modifiers.new('Weight','WEIGHTED_NORMAL')
 return material(o,mt)
def line(n,pts,mt,r=.024,poly=False):
 d=b.data.curves.new(n,'CURVE');d.dimensions='3D';d.resolution_u=22;d.bevel_depth=r;d.bevel_resolution=4;d.use_fill_caps=True
 g=d.splines.new('POLY' if poly else 'BEZIER')
 if poly:
  g.points.add(len(pts)-1)
  for q,p in zip(g.points,pts):q.co=(*P(p),1)
 else:
  g.bezier_points.add(len(pts)-1)
  for q,p in zip(g.bezier_points,pts):q.co=P(p);q.handle_left_type=q.handle_right_type='AUTO'
 o=b.data.objects.new(n,d);s.collection.objects.link(o);return material(o,mt)
def half(n,x0,x1,y,z,r,mt,upper=False):
 k=45
 vs=[P((x,y+r*m.cos(m.pi*j/k),z+(1 if upper else -1)*r*m.sin(m.pi*j/k))) for x in (x0,x1) for j in range(k+1)]
 fs=[(j,j+1,k+2+j,k+1+j) for j in range(k)]
 fs += [tuple(range(k+1)),tuple(range(k+1,2*k+2))[::-1],(0,k,2*k+1,k+1)]
 d=b.data.meshes.new(n);d.from_pydata(vs,[],fs);d.update();o=b.data.objects.new(n,d);s.collection.objects.link(o);material(o,mt)
 for f in o.data.polygons:f.use_smooth=len(f.vertices)==4 and f.index<k
 return o
def light(n,pos,color,power,size,aim,aspect=1):
 d=b.data.lights.new(n,'AREA');d.color=color;d.energy=power;d.shape='RECTANGLE';d.size=size;d.size_y=size*aspect
 o=b.data.objects.new(n,d);s.collection.objects.link(o);o.location=P(pos);o.rotation_euler=(Vector(P(aim))-o.location).to_track_quat('-Z','Y').to_euler()
 return o
def room():
 cube('Blue graphite table',(0,0,-.52),(25,23,.5),ground,0)
 light('Cold broad rake',(-4.3,-1.7,7),(.54,.75,1),1180,8,(0,0,0),.38)
 light('Warm long reflection',(4,4,3.8),(1,.43,.115),900,5.6,(.8,.2,0),.27)
 light('Cool white overhead',(0,4.2,8),(.74,.87,1),880,6,(0,1,0),.63)
 light('Low frontal fill',(-5,-5.5,2.4),(.55,.75,1),245,4,(0,0,0),.75)
def words(n,txt,p,sz,mt=ink,weight=False,space=1):
 d=b.data.curves.new(n,'FONT');d.body=txt;d.size=sz;d.font=bold if weight else font;d.space_character=space;d.align_y='CENTER'
 o=b.data.objects.new(n,d);s.collection.objects.link(o);o.location=P(p);return material(o,mt)
def logo(n,heading):
 # Screen-aligned custom typography in world-linked overlay plane.
 title=words(n+' heading',heading,(-5.4,2.32,3.3),.52,ink,True,1.05)
 eyebrow=words(n+' identity','A V E R O   /   M A C R O',(-5.38,2.95,3.32),.157,sub,False,1.03)
 line(n+' thin open signature',[(-5.38,2.70,3.31),(-4.98,2.70,3.31),(-4.66,2.70,3.31)],amber,.011)
 return title,eyebrow
def key(o,p,t):
 o.location=P(p);o.keyframe_insert(data_path='location',frame=t)
def linear(o):
 a=o.animation_data.action if o.animation_data else None
 if a and hasattr(a,'fcurves'):
  for c in a.fcurves:
   for k in c.keyframe_points:k.interpolation='LINEAR'
def cropped_shape(n,pts):
 return line(n,pts,body,.18)
def pulse(n,pts,start,end,r=.062):
 o=sphere(n,pts[0],r,hot)
 for i,p in enumerate(pts):key(o,p,round(start+(end-start)*i/max(1,len(pts)-1)))
 linear(o);return o
def restrict(o,st,en):
 for f,v in [(max(0,st-1),True),(st,False),(en,False),(en+1,True)]:
  o.hide_render=v;o.keyframe_insert(data_path='hide_render',frame=f)
def animate_line(o,st,en):
 d=o.data
 for f,v in [(st-1,0),(st,.008),(en,1)]:
  d.bevel_factor_end=v;d.keyframe_insert(data_path='bevel_factor_end',frame=f)
def cap(x,y,z):
 for off,r,h,mt in [(-.12,.33,.24,body),(.049,.31,.095,edge),(.115,.24,.055,well),(.157,.165,.035,edge),(.18,.087,.026,well)]:
  boss('Concentric optical ferrule',(x+off,y,z),r,h,mt,'x')
 for dx in [-.23,-.27,-.32]:
  boss('Machined ferrule grip',(x+dx,y,z),.31,.027,edge,'x')
def stagecam(origin_,position,target,lens,frame):
 global origin
 origin=origin_
 d=b.data.cameras.new('Macro shot');d.lens=lens;d.clip_end=75
 o=b.data.objects.new('Macro view',d);s.collection.objects.link(o);o.location=P(position)
 o.rotation_euler=(Vector(P(target))-o.location).to_track_quat('-Z','Y').to_euler()
 mark=s.timeline_markers.new('Shot '+str(frame),frame=frame);mark.camera=o
 return o
def camkey(o,p,target,t):
 o.location=P(p);o.rotation_euler=(Vector(P(target))-o.location).to_track_quat('-Z','Y').to_euler()
 o.keyframe_insert(data_path='location',frame=t);o.keyframe_insert(data_path='rotation_euler',frame=t)
def screen(o,n,v,xy,sz,mt,heavy=False):
 d=b.data.curves.new(n,'FONT');d.body=v;d.size=sz;d.font=bold if heavy else font;d.align_y='CENTER';obj=b.data.objects.new(n,d);s.collection.objects.link(obj)
 obj.parent=o;obj.location=(xy[0]*.52,xy[1]*.52,-5.2);d.size*=.52;return material(obj,mt)
def screenlock(o,head,small=None):
 screen(o,'Corner logo','A V E R O   /   M A C R O',(-3.78,1.73),.122,sub)
 screen(o,'Tiny amber dash','━━',(-3.78,1.51),.085,amber)
 screen(o,'Editorial heading',head,(-3.78,1.23),.43,ink,True)
 if small: screen(o,'Model disclosure',small,(-3.78,-1.74),.119,sub)
def ease(t):return t*t*(3-2*t)
a=sys.argv[sys.argv.index('--')+1:]
proof=a[0]=='proof'
if proof:
 glass,wrapped,boundary,tight,leak,gentle,receiver,weaker=80,310,415,596,648,703,787,830
else:
 q=json.loads(Path('words.json').read_text())
 assert q['match_ratio']>=.95
 ww=q['words']
 def cue(k,after=0):
  return next(round(u['start']*30)+1 for u in ww if u['index']>=after and u['word']==k and u['start'] is not None)
 glass=cue('glass');wrapped=cue('wrapped',10);boundary=cue('boundary',20);tight=cue('tight',29);leak=cue('leak',35);gentle=cue('gentle',43);receiver=cue('receiver',55);weaker=cue('weaker',55)
assert 35<glass<wrapped<boundary<tight<leak<gentle<weaker<=899
# Shot 1: object / long lateral dolly, data rail and moving pulse. 
cut2=wrapped-18;cut3=tight-18;cut4=max(leak+25,gentle-9)
cam=stagecam(0,(.1,-7.8,7.8),(0,0,.7),39,1)
camkey(cam,(.1,-7.8,7.8),(0,0,.7),1);camkey(cam,(.85,-7,7.8),(.34,0,.7),cut2-1)
room();screenlock(cam,'INSIDE THE FIBER','OPTICAL SIGNAL  /  SCHEMATIC')
cube('Machined optical dock',(0,.04,.07),(9.0,2.07,.62),body,.30)
cube('Inset polished rail',(0,.05,.38),(8.64,1.70,.11),edge,.058);cube('Recess dark insert',(0,.05,.44),(8.2,1.38,.13),well,.071)
for y in [-.32,.30]:
 line('Precision metal guide',[(-3.92,y,.53),(3.92,y,.53)],body,.095)
for x in [-4.24,4.24]:
 for y in [-.61,.71]:boss('Countersunk emitter screw',(x,y,.408),.095,.055,edge)
cap(-3.17,.23,.69);cap(3.1,.23,.69)
line('Glass path',[(-2.92,.23,.69),(2.92,.23,.69)],core,.14)
line('Fainter chrome micro line',[(-3.89,-.42,.573),(2.55,-.42,.573)],cold,.025)
for st in [max(8,glass-42),glass+8,glass+48,glass+88,glass+128]:
 if st+48>=cut2:continue
 pts=[(-2.94+5.88*i/36,.23,.817) for i in range(37)];o=pulse('In-fiber flash',pts,st,st+48,.067);restrict(o,st,st+47)
line('Amber process path',[(-2.9,.23,.816),(2.9,.23,.816)],amber,.018)
cropped_shape('Foreground arcing reflector',[(-5.0,-2.1,.19),(-3.4,-3.5,.23),(.3,-3.85,.29),(4.5,-2.63,.37)])
# Shot 2: fixed mounted section; the outer cover peels upward rather than rotating camera.
cam=stagecam(36,(-.97,-7.0,6.6),(.2,0,.72),44,cut2)
room();screenlock(cam,'CORE / CLADDING','CUTAWAY  /  NOT TO SCALE')
for x in [-3.45,3.8]:
 cube('Local collar stand',(x,.43,.03),(1.2,1.9,.45),body,.24)
 cube('Stand facet',(x,.43,.25),(1.17,1.7,.1),edge,.045)
line('Soft reflected edge behind cutaway',[(-4.6,2.2,-.12),(-2.3,1.8,-.12),(2.3,1.98,-.12),(4.9,2.35,-.12)],body,.205)
half('Blue glass outer half',-3.36,3.98,.52,.79,.43,sheath)
half('Exposed core',-3.36,3.98,.52,.815,.18,core)
for x in [-3.6,4.18]:cap(x,.52,.79)
line('Low light at base',[(-3.42,.30,.71),(3.99,.30,.71)],cold,.023)
cover=half('Peel-away schematic outer half',-3.36,3.98,.52,.81,.43,sheath,True)
# Its mesh is already in world space; pivot by an absolute translation, not a spin.
cover.location=(0,0,.06);cover.keyframe_insert(data_path='location',frame=cut2)
cover.location=(.76,1.30,.26);cover.keyframe_insert(data_path='location',frame=min(boundary-8,wrapped+30))
p2=[(-3.31+7.25*i/60,.52,.857+.035*m.sin(i*.65)) for i in range(61)]
for st in [boundary-4,boundary+45]:
 if st+50<cut3:
  o=pulse('Guided pulse',p2,st,st+50);restrict(o,st,st+50)
path2=line('Guided amber glass trace',p2,amber,.024,True);animate_line(path2,boundary-4,min(cut3-1,boundary+45))
line('Core open callout',[(-.67,.53,.87),(-.74,-.08,.86),(-1.18,-.79,.65),(-2.34,-.81,.65)],cold,.012)
line('Outer layer open callout',[(2.75,.91,.79),(3.02,1.65,.83),(3.70,1.84,.85)],cold,.012)
screen(cam,'Core label','CORE',(-1.89,-1.03),.232,ink)
screen(cam,'Cladding label','CLADDING',(1.24,.96),.222,ink)
# Shot 3: overhead cut on the fiber shape, fixture bends and an outward leak departs the curve.
cam=stagecam(72,(.15,-1.47,11.9),(0,.35,.4),42,cut3)
room();screenlock(cam,'THE BEND','EXPLANATORY MODEL  /  NOT TO SCALE')
line('Two ring segments catch the moving light',[(-5.3,-1.85,.08),(-4,-2.33,.16),(-2.13,-2.49,.18),(-.38,-2.29,.21),(1.45,-1.7,.22)],body,.23)
line('Opposed metal crescent',[(3.45,3.01,.05),(4.2,2.94,.11),(5.0,2.7,.22),(5.65,2.22,.25)],edge,.16)
for x in [-4.15,4.15]:cube('Separated left or right clamp',(x,.025,.11),(1.05,1.18,.43),body,.22)
def xy(i,A):
 u=i/90
 return (-4.2+8.4*u,.02+A*m.exp(-((u-.56)/.17)**2),.46)
def fiberbend(n,mt,rad):
 d=b.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=rad;d.bevel_resolution=5;d.use_fill_caps=True
 g=d.splines.new('POLY');g.points.add(90)
 o=b.data.objects.new(n,d);s.collection.objects.link(o);material(o,mt)
 for f,A in [(cut3,.27),(tight-9,.31),(tight+19,1.47),(cut4-1,1.47)]:
  for i,q in enumerate(g.points):
   px,py,pz=xy(i,A);q.co=(*P((px,py,pz+(.133 if rad<.04 else 0))),1);q.keyframe_insert(data_path='co',frame=f)
 return o
fiberbend('Flexible glass shell',sheath,.139);fiberbend('Amber guided line',amber,.018)
ram=boss('Rounded moving former',(.48,1.97,.35),.61,.31,body)
key(ram,(.48,.57,.37),cut3);key(ram,(.48,.61,.37),tight-9);key(ram,(.48,1.85,.37),tight+19)
for x in [-4.05,4.01]:cap(x,.025,.5)
start=max(tight+6,leak)
leakpts=[(.51,1.49,.60),(.86,1.73,.65),(1.32,1.90,.75),(1.79,1.96,.89),(2.38,2.01,1.02)]
o=line('Warm leakage near bend',leakpts,amber,.018);animate_line(o,start,min(start+17,cut4-2))
o=pulse('Escaping light',leakpts,start,min(start+24,cut4-2),.051);restrict(o,start,min(start+23,cut4-2))
tag=screen(cam,'Leak label','SOME LIGHT ESCAPES',(.71,.54),.158,ink);restrict(tag,start,cut4-1)
# Shot 4: common reference scale; restrained pulse endpoints, no invented numeric measurements.
cam=stagecam(108,(-.2,-6.8,8.5),(0,0,.45),45,cut4)
room();screenlock(cam,'LESS LIGHT ARRIVES','ILLUSTRATIVE COMPARISON')
cube('Two-route comparison block',(0,.08,.01),(8.7,2.65,.52),body,.27)
cube('Comparative machined top',(0,.08,.29),(8.47,2.43,.09),edge,.058)
cube('Inset comparison field',(0,.08,.35),(8.18,2.21,.10),well,.065)
for y in [-.34,.57]:
 line('Half recessed smooth guide',[(-3.46,y,.42),(3.44,y,.42)],body,.095)
 boss('Receiver set in channel',(3.61,y,.45),.23,.13,body)
 boss('Chamber rim',(3.61,y,.523),.168,.045,edge)
for y,r,mt in [(.57,.102,hot),(-.34,.053,amber)]:
 o=sphere('Relative receiver glow',(3.61,y,.553),r,mt if y>0 else emit('Weak low-energy endpoint','EA9C59',1.8))
 restrict(o,min(896,max(cut4+22,receiver)),900)
 traj=[(-3.4+6.85*i/48,y,.515) for i in range(49)]
 o=line('Relative output trace',traj,amber if y>0 else cold,.017)
 animate_line(o,cut4+1,min(weaker-7,cut4+44))
 for st in (cut4+1, max(cut4+54,receiver-39),max(receiver+20,weaker-12),weaker+49):
  end=min(899,st+39)
  if end-st>24:
   p=pulse('Comparison arrival',traj,st,end,.06 if y>0 else .033);restrict(p,st,end-1)
screen(cam,'Upper lane','GENTLE BEND',(-2.62,.25),.185,ink)
screen(cam,'Lower lane','TIGHT BEND',(-2.62,-.63),.185,ink)
s.frame_start=1;s.frame_end=900
if proof:
 s.render.resolution_percentage=42;Path('proof').mkdir(exist_ok=True)
 for f in (105,460,676,867):
  s.frame_set(f);s.render.filepath=f'proof/f{f:04}.jpg';b.ops.render.render(write_still=True)
else:
 i=int(a[0]);assert 1<=i<=20
 s.frame_start=(i-1)*45+1;s.frame_end=i*45;Path('frames').mkdir(exist_ok=True)
 s.render.filepath='frames/f';b.ops.render.render(animation=True)
