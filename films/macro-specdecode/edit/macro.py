"""Original 2.5D explanatory motion, AVERO Macro v3. 20 disjoint 45-frame ranges."""
import bpy, math, sys, os, json
from pathlib import Path
from mathutils import Vector
from bisect import bisect_right
B=bpy
S=B.context.scene
B.ops.object.select_all(action='SELECT');B.ops.object.delete(use_global=False)
S.render.engine='BLENDER_EEVEE_NEXT' if B.app.version[:2] >= (4,2) and B.app.version[:2] < (5,0) else 'BLENDER_EEVEE'
if hasattr(S,'eevee'):
 for a in ('taa_render_samples','taa_samples'):
  if hasattr(S.eevee,a):setattr(S.eevee,a,8)
S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
S.render.fps=30;S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=94
S.render.use_persistent_data=True;S.display.shading.light='STUDIO'
try:S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
except:pass
S.world.use_nodes=True;S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.17,.23,.33,1)
S.world.node_tree.nodes.get('Background').inputs[1].default_value=.32
qu=json.loads(Path('words.json').read_text())
assert qu.get('match_ratio',0) >= .95 and qu['duration_seconds'] <= 29.8
w=qu['words']
def tick(word,after=0,offset=0):
 z=next((x for x in w if x['index']>=after and x['word']==word and x['start'] is not None),None)
 if not z:raise ValueError('Missing spoken anchor '+word)
 return max(1,min(900,round(float(z['start'])*30)+1+offset))
draft=tick('small',7,-4);verify=tick('checks',23,-4);accepted=tick('accepted',31);rejected=tick('rejected',35);discard=tick('throws',39);benefit=tick('enough',45,-6);proof=tick('proofreader',51,-5);end=tick('speculative',53,-1)
assert 35<draft<verify<accepted<rejected<discard<benefit<proof<end<891
def lin(h):
 v=[int(h[i:i+2],16)/255 for i in [0,2,4]]
 return tuple(x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in v)
def mat(n,h,rough=.37,metal=.12,emi=0):
 m=B.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');c=(*lin(h),1)
 p.inputs['Base Color'].default_value=c;p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 p.inputs['Emission Color'].default_value=c;p.inputs['Emission Strength'].default_value=emi
 return m
def lettering(n,h):
 m=B.data.materials.new(n);m.use_nodes=True;nd=m.node_tree.nodes;nd.clear();e=nd.new('ShaderNodeEmission');e.inputs[0].default_value=(*lin(h),1);e.inputs[1].default_value=1.6;m.node_tree.links.new(e.outputs[0],nd.new('ShaderNodeOutputMaterial').inputs[0]);return m
stage=mat('slate photographic studio','27364B',.72,.10)
coal=mat('charcoal ceramic','252C36',.34,.27)
steel=mat('brushed steel blue','98A8BD',.28,.72)
dark=mat('recesses','131A25',.46,.1)
amber=mat('active warm trace','FFAD55',.28,.46,.32)
copper=mat('copper surface','B97144',.31,.74,.03)
quiet=mat('inactive titanium','49596C',.40,.48)
ink=lettering('warm ivory','F9F0DA');aux=lettering('light neutral slate','C2CFDF');accent=lettering('amber typography','FFC27E')
bold=B.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
reg=B.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
CAM=None;CAMERA_VEC=Vector((.4,-5.7,20))
origin=0.
def loc(x,y,z):return (x+origin,y,z)
def app(o,m):o.data.materials.append(m);return o
def box(n,x,y,z,d,m,rad=.08):
 B.ops.mesh.primitive_cube_add(size=1,location=loc(x,y,z));o=B.context.object;o.name=n;o.dimensions=d;B.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if rad:
  a=o.modifiers.new('Rounded machined edge','BEVEL');a.width=min(rad,min(d)*.39);a.segments=4;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return app(o,m)
def disk(n,x,y,z,r,h,m):
 B.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=h,location=loc(x,y,z));o=B.context.object;o.name=n
 a=o.modifiers.new('Rounded edge','BEVEL');a.width=min(h*.25,.06);a.segments=3
 return app(o,m)
def curve(n,xyz,m,width=.027):
 d=B.data.curves.new(n,'CURVE');d.dimensions='3D';d.resolution_u=22;d.bevel_depth=width;d.bevel_resolution=4;d.use_fill_caps=True
 g=d.splines.new('BEZIER');g.bezier_points.add(len(xyz)-1)
 for q,p in zip(g.bezier_points,xyz):q.co=loc(*p);q.handle_left_type='AUTO';q.handle_right_type='AUTO'
 o=B.data.objects.new(n,d);S.collection.objects.link(o);return app(o,m)
def text(v,x,y,z,sz,m=ink,center=False,b=True):
 d=B.data.curves.new(v,'FONT');d.body=v;d.size=sz;d.font=bold if b else reg;d.align_x='CENTER' if center else 'LEFT';d.align_y='CENTER'
 o=B.data.objects.new(v,d);S.collection.objects.link(o);o.location=loc(x,y,z);o.rotation_euler=(-CAMERA_VEC).to_track_quat('-Z','Y').to_euler()
 return app(o,m)
def light(n,pos,color,power,size,aim):
 d=B.data.lights.new(n,'AREA');d.color=color;d.energy=power;d.shape='DISK';d.size=size
 o=B.data.objects.new(n,d);S.collection.objects.link(o);o.location=loc(*pos);o.rotation_euler=(Vector(loc(*aim))-o.location).to_track_quat('-Z','Y').to_euler()
def room(i,k,h):
 global origin
 origin=26.*i
 box('Studio plane',0,0,-.52,(20,15,.4),stage,0)
 light('Cool broad softbox',(-5,1,7),(.50,.70,1),1450,6,(0,0,0))
 light('Warm rim', (5,5,4.0),(1,.57,.30),850,4,(1,0,0))
 light('Neutral fill',(0,-6,5),(1,.90,.77),360,6,(0,0,0))
 text(k,-6.76,3.46,.9,.29,accent)
 text(h,-6.76,2.77,.91,.62)
def keys(o,attr,rows):
 for f,v in rows:setattr(o,attr,v);o.keyframe_insert(data_path=attr,frame=max(1,int(f)))
def move(o,rows):keys(o,'location',[(f,loc(*p)) for f,p in rows])
def pop(o,f,span=7):
 keys(o,'scale',[(1,(.0001,)*3),(f,(.0001,)*3),(f+span,(1,1,1))])
def draw(o,a,b):
 keys(o.data,'bevel_factor_end',[(1,0.),(a,0.),(b,1.)])
def travel(o,pts,fs):move(o,list(zip(fs,pts)))
def chip(x,y,scale,tag=None):
 box('Graphite chip substrate',x,y,.04,(2.25*scale,2.0*scale,.28),coal,.15)
 box('Seated metallic lid',x,y,.25,(1.83*scale,1.58*scale,.22),steel,.14)
 for j in range(7):
  for d in (-1,1):box('Copper substrate pin',x+d*1.14*scale,y+((j-3)*.22*scale),.11,(.35*scale,.07,.07),copper,.02)
 if tag:text(tag,x,y-1.6*scale,.435,.39,aux,True)
def token(x,y,z,sym,m=steel):
 q=box('Token segment '+sym,x,y,z,(.85,.94,.29),m,.13)
 t=text(sym,x,y,z+.168,.32,ink,True)
 return q,t
def seq(label,xs,y,z=.26):
 for i,x in enumerate(xs):token(x,y,z,label[i])
def label(v,x,y,z=.8,sz=.36,m=aux):return text(v,x,y,z,sz,m)

room(0,'AVERO / MACRO','Two models. A faster answer?')
chip(-3.75,-.10,.77,'SMALL');chip(3.43,-.10,1.30,'LARGE')
draw(curve('One curved connector, not code execution',[(-3.6,.37,.45),(-1.28,.93,.45),(.95,.12,.47),(3.36,.41,.62)],amber,.041),7,36)
label('ILLUSTRATIVE MODEL',-6.75,-3.30,.9,.26)
room(1,'01 / DRAFT','Write several pieces ahead')
chip(-4.9,.05,.80)
pts=[(-3.9,.15,.41),(-2.75,.71,.44),(-1.32,.66,.45),(0,.2,.44),(4.9,.2,.44)]
curve('Recessed draft guide',pts,quiet,.048)
draw(curve('Copper flow route',pts,amber,.041),draft+4,min(verify-15,draft+31))
for j,x in enumerate([-.4,1.1,2.6,4.1]):
 q,t=token(x,.20,.43,'ABCD'[j],coal)
 f=draft+13+j*10
 for o,z in [(q,.43),(t,.598)]:
  pop(o,f,5);move(o,[(f,(x-1.1,.20,z)),(f+13,(x,.20,z))])
label('DRAFT TOKENS',-.87,-1.23,.9,.36)
label('ILLUSTRATIVE SEQUENCE',-6.75,-3.32,.9,.26)

room(2,'02 / CHECK','One verification pass')
xset=[-3.4,-1.14,1.14,3.4]
box('Verification bed',0,.27,.005,(10.6,2.65,.25),coal,.14)
box('Cross rail',0,1.19,.28,(10.15,.18,.25),steel,.07)
for j,x in enumerate(xset):
 box('Token well',x,.26,.15,(1.34,1.27,.09),dark,.07)
 q,t=token(x,.26,.40,'ABCD'[j],quiet)
 g=curve('One gate checks token '+str(j),[(x,.26,.59),(x,.87,.61),(x,1.17,.53)],amber,.032)
 draw(g,verify+5,verify+22)
for j,x in enumerate(xset[:2]):
 o=disk('Confirmed lamps',x,-.69,.49,.11,.08,amber)
 pop(o,accepted+j*4,5)
label('SAME PASS',-1.42,-1.78,.9,.38)

room(3,'03 / KEEP, CORRECT, DISCARD','Accept a prefix, not isolated pieces')
box('Output rail',0,.08,.04,(11,1.5,.20),coal,.14)
for j,x in enumerate(xset):
 q,t=token(x,.08,.36,'ABCD'[j],copper if j<2 else quiet)
 if j>=2:
  f=rejected if j==2 else discard
  for o,z in [(q,.36),(t,.528)]:
   move(o,[(f-3,(x,.08,z)),(f,(x,.08,z)),(f+15,(x if j==2 else x+1.15,-3.,z-.2))])
   keys(o,'scale',[(1,(1,1,1)),(f+4,(1,1,1)),(f+16,(.001,)*3)])
q,t=token(xset[2],.08,.38,'X',copper)
for o,z in [(q,.38),(t,.548)]:
 pop(o,rejected+5,8)
 move(o,[(rejected+4,(xset[2],1.6,z)),(rejected+19,(xset[2],.08,z))])
for p0,p1,x,x2 in [(accepted-3,accepted+8,-4.04,-.48)]:
 draw(curve('Accepted span',[ (x,-.85,.53),(x+.3,-1.10,.53),(x2-.30,-1.10,.53),(x2,-.85,.53)],amber,.034),p0,p1)
for t,x,f in [('KEPT',-2.27,accepted),('CORRECTED',1.14,rejected),('DISCARDED',3.40,discard)]:
 pop(text(t,x,-1.69,.73,.32,ink,True),f,6)
label('ILLUSTRATIVE SEQUENCE',-6.75,-3.32,.9,.26)

room(4,'04 / RESULT','Fewer turns for the large model')
label('ONE AT A TIME',-6.37,1.06,1,.34)
label('DRAFT + CHECK',-6.37,-.93,1,.34)
for j in range(4):
 x=-1.85+1.86*j
 box('Separate slow steps',x,1.05,.13,(1.22,.66,.23),quiet,.11)
 if j<3:curve('Single model queue connector',[(x+.55,1.04,.20),(x+.91,1.04,.2),(x+1.29,1.04,.20)],steel,.022)
p0=curve('Unified lower checking pass',[(-2.64,-.91,.37),(-1.67,-.91,.37),(3.42,-.91,.37),(4.16,-.91,.37)],amber,.115)
draw(p0,benefit+1,benefit+34)
for j in range(4):
 p=disk('Aligned points on same pass',-1.85+1.86*j,-.91,.41,.10,.08,steel);pop(p,benefit+7+j*7,4)
o=text('IF ENOUGH OF THE DRAFT IS ACCEPTED',-6.37,-2.14,.86,.31,aux);pop(o,benefit+12,9)
# A different physical action carries the concrete analogy: a proofing head
# runs across one whole line as a strip settles into a single output tray.
room(5,'AVERO / MACRO','Check a line, not letter by letter')
box('Grounded brushed oxide output bed',.35,-.18,.0,(10.6,2.1,.42),coal,.19)
box('Pale proof strip',.20,-.19,.26,(9.99,1.26,.15),steel,.13)
for j in range(13):
 x=-4.15+j*.69
 box('Glyph impression',x,-.18,.35,(.40,.11+.07*(j%3),.038),dark,.018)
bar=box('Copper proofing head',-4.23,-.19,.58,(.12,1.53,.22),copper,.052)
move(bar,[(proof,(-4.23,-.19,.58)),(proof+12,(-4.23,-.19,.58)),(min(proof+64,end-7),(4.65,-.19,.58))])
o=text('THE LARGE MODEL HAS THE FINAL SAY',-6.38,-2.14,.86,.37,aux);pop(o,min(proof+68,end-9),8)
o=text('SPECULATIVE DECODING',-6.38,-3.23,.90,.48,ink);pop(o,end,7)

camD=B.data.cameras.new('AVERO orthographic camera');CAM=B.data.objects.new('AVERO camera',camD);S.collection.objects.link(CAM);S.camera=CAM;camD.type='ORTHO';camD.ortho_scale=15.0
CAM.rotation_euler=(-CAMERA_VEC).to_track_quat('-Z','Y').to_euler()
stops=[1,draft,verify,accepted-4,benefit,proof]
# Every machine evaluates the same absolute frame and the same camera/motion curves.
for i,y in enumerate(stops):
 v=Vector((i*26.,0,.45))+CAMERA_VEC;CAM.location=v;CAM.keyframe_insert(data_path='location',frame=y)
if CAM.animation_data:
 for f in CAM.animation_data.action.fcurves:
  for k in f.keyframe_points:k.interpolation='CONSTANT'
print('AVERO anchors',dict(draft=draft,verify=verify,accept=accepted,reject=rejected,discard=discard,benefit=benefit,end=end),flush=True)
if os.getenv('CHECK_GEOMETRY')=='1':sys.exit(0)
idx=int(sys.argv[sys.argv.index('--')+1]);assert 1<=idx<=20
out=Path('frames').resolve();out.mkdir(exist_ok=True)
S.frame_start=(idx-1)*45+1;S.frame_end=idx*45;S.render.filepath=str(out/'f')
B.ops.render.render(animation=True)
