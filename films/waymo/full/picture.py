"""Frame-accurate Macro chapter renderer. Repository-authored Blender scenes only."""
from pathlib import Path
import bisect, json, math, sys
import bpy
from mathutils import Vector
from math import sin,cos,pi
a=sys.argv[sys.argv.index('--')+1:]
root=Path(a[0]).resolve(); lo,hi=map(int,a[1:3])
d=json.loads((root/'full-timeline.json').read_text()); shots=d['shots']; bounds=[x['lo'] for x in shots]
# Reuse the approved opening's palette/geometry helpers, not its compositions.
helper=Path(__file__).resolve().parents[1]/'edit'/'picture.py'
code=helper.read_text()
prefix=code[:code.index("def build(k):")]
prefix=prefix.replace("data=json.loads((root/'preview-timeline.json').read_text()); shots=data['shots']; bounds=[x['lo'] for x in shots]","")
exec(compile(prefix,str(helper),'exec'))
out=root/('stills' if len(a)>3 else 'frames');out.mkdir(exist_ok=True)
steel_blue=paint('Deep cold milling',(.018,.031,.047),.72,.25)
shell=paint('Silver aluminium flank',(.37,.45,.59),.76,.29)
ink_paper=paint('Paper tone',(.56,.61,.66),0,.76)
glaze=paint('Cool glass trim',(.028,.073,.102),.55,.22)
mat_white=paint('Soft smoked ceramic',(.40,.44,.47),.22,.39)
orange=paint('Warm file tab copper',(.82,.31,.095),.61,.29)
dark=paint('Flat ink',(.012,.017,.024),0,.78)
openfonts=['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']
fonts[:]=[bpy.data.fonts.load(openfonts[1]),bpy.data.fonts.load(openfonts[0])]
def cue_text(msg,x=-6.93,y=2.85,z=.16,sz=.71,fit=13.7):
 o=tline(str(msg),x,y,z,sz,fit);return o
def fnt(msg,x=-6.93,y=-3.48,z=.13,sz=.29,maxw=14):
 return tline(str(msg),x,y,z,sz,maxw)
def labeled(msg,sub=None):
 cue_text(msg)
 if sub:fnt(sub,y=-3.86)
def open_rule(x1,y1,x2,y2,z=.25,m=copper):
 return path('Open tapered light border',[(x1,y1,z),((2*x1+x2)/3,y1,z),((x1+2*x2)/3,(y1+y2)/2,z),(x2,y2,z)],m,.017)
def modelnode(x,y,z=.03,r=.48,m=graphite):
 q=disk('Recessed plate',x,y,z,r,.19,m)
 r0=ring('Precision floating lip',x,y,z+.10,r*.84,.034,shell)
 return (q,r0)
def imgphoto(pathname,x,y,z,w,h,uv=(0,1,0,1)):
 i=tex('Source plate '+pathname.name,x,y,z,w,h,uv)
 i.image=bpy.data.images.load(str(pathname),check_existing=True)
 return i
def photo_ratios(image):
 return image.size[0]/max(1,image.size[1])
def evidence(x):
 source=x['source']; label=x.get('credit')
 if not label and isinstance(source,dict):label=source.get('credit') or source.get('author')
 raw=str(source)
 if 'ntsb.gov' in raw:return 'NTSB / PRELIMINARY SOURCE'
 if 'nhtsa.gov' in raw:return 'NHTSA / RECALL FILING'
 if 'swissre.com' in raw:return 'SWISS RE / RESEARCH EXHIBIT'
 if 'markey.senate.gov' in raw:return 'U.S. SENATE / SOURCE EXHIBIT'
 if label:return str(label)[:75]
 return 'SOURCE IMAGE / CREDITED' if x.get('exact') else 'ILLUSTRATIVE SOURCE IMAGE'
def rate_scale(property_damage=False):
 # A shared literal 0–100 linear sight rail; highlight length conveys the measure.
 v=6.3 if property_damage else 4.8
 start=-5.87; span=8.40; active=None; numeric=None
 box('Satin graphite comparison base',-1.42,-.34,-.03,11.86,4.52,.23,graphite,.27)
 fnt('SAME ZIP CODES  /  RATE PER MILE',x=-5.86,y=1.36,z=.21,sz=.41,maxw=9.6)
 for lin,y,val,mat in (('OVERALL HUMAN BASELINE',.48,100,shell),('WAYMO',-1.00,v,orange)):
  box('Recessed scale cavity',start+span/2,y,.145,span,.17,.13,steel_blue,.07)
  for j in range(0,11,2):
   box('Index graduation',start+span*j/10,y-.18,.13,.024,.10,.03,shell,.007)
  fnt(lin,x=start,y=y+.31,z=.26,sz=.41,maxw=8.45)
  number=fnt(f'{val:g}',x=3.0,y=y-.11,z=.29,sz=.69,maxw=1.7)
  extent=span*val/100
  measured=path(lin+' indexed to benchmark',[(start,y,.25),(start+extent,y,.25)],mat,.068,False)
  if lin=='WAYMO':active,numeric=measured,number
 fnt('THIRD-PARTY LIABILITY CLAIMS',x=start,y=-2.20,z=.30,sz=.46,maxw=9.58)
 return active,numeric
def media_scene(x,frame):
 cap=x['caption']; ident=x['id']; family=x.get('family','')
 if x['kind']=='video':
  first=root/'seq'/x['id']/f"{frame-x['lo']:04}.jpg"
  im=bpy.data.images.load(str(first),check_existing=True);aspect=photo_ratios(im)
  alt=bool(x.get('exact') or x.get('exact_location'))
  credit=x.get('credit_screen') or ('ARCHIVE / CREDITED FOOTAGE' if alt else 'ILLUSTRATIVE FOOTAGE')
  if aspect<1.38:
   # Preserve vertical dashboard and steering evidence: do not crop out the driver seat.
   vx=-3.50; vh=8.50; vw=vh*aspect
   t=tex('Uncropped real archive excerpt',vx,.01,-.16,vw,vh)
   box('Cut aluminium backing with milled singular side edge',vx,.01,-.27,vw+.19,vh+.19,.15,graphite,.098)
   fnt(credit,x=.26,y=-3.25,sz=.29,maxw=7)
   label=cue_text(cap,x=.26,y=.60,z=.21,sz=.74,fit=7.1)
   ln=open_rule(.26,.26,2.1,.19,z=.17)
  else:
   k=min(1.,(16/9)/aspect);l=min(1.,aspect/(16/9))
   uv=((1-k)/2,(1+k)/2,(1-l)/2,(1+l)/2)
   t=tex('Full-bleed real landscape footage',0,0,-.17,16.05,9.028,uv);edge_grade(t)
   fnt(credit,y=-3.94,sz=.29)
   label=cue_text(cap,y=3.48,z=.06,sz=.48,fit=13.6)
   ln=open_rule(-6.91,3.33,-5.37,3.31,z=.07)
  return {'tex':t,'underline':ln,'label':label,'pose':0}
 fn=root/'assets'/(ident+'.jpg')
 probe=bpy.data.images.load(str(fn),check_existing=True); aspect=photo_ratios(probe)
 if ident=='02-06':
  imgphoto(fn,3.98,.14,-.27,8.0,8.98,((1-min(1,8.0/8.98/aspect))*.5,(1+min(1,8.0/8.98/aspect))*.5,0,1))
  rate_scale(True)
  cue_text('Property damage',x=-6.66,y=3.11,z=.30,sz=.68,fit=11.8)
  fnt('93.7% LOWER CLAIM RATE',x=-6.65,y=2.40,z=.30,sz=.53,maxw=11)
  fnt('SWISS RE / RESEARCH  •  VEHICLE PHOTO FOR CONTEXT',x=-6.64,y=-3.68,z=.31,sz=.30,maxw=13)
  return {'pose':0}
 ispaper='pdf' in str(x.get('image_or_clip','')).lower() or any(z in family for z in ('evidence','document','filing','report','archive'))
 mode='paper' if ispaper else ('full' if aspect>1.46 else 'split')
 if mode=='full':
   w,h=16.02,9.02
   if aspect>=w/h: k=(w/h)/aspect;uv=((1-k)*.5,(1+k)*.5,0,1)
   else: k=aspect/(w/h);uv=(0,1,(1-k)*.5,(1+k)*.5)
   i=imgphoto(fn,0,0,-.21,w,h,uv);edge_grade(i)
   heading=cue_text(cap,y=3.28,z=.02,sz=.58,fit=13.3)
   line=open_rule(-7.12,3.10,-4.75,3.09,z=.02,m=orange)
   fnt(evidence(x),y=-3.99,sz=.28)
   return {'underline':line,'pose':0}
 if mode=='paper' and aspect>.9:
   w=min(14.1,5.75*aspect);h=w/aspect
   box('Real matte archival exhibit',0,-.39,.02,w+.18,h+.17,.13,white,.054)
   imgphoto(fn,0,-.39,.094,w,h); cue_text(cap,y=3.37,sz=.53)
   fnt(evidence(x),y=-4.06,sz=.255)
   return {'pose':1}
 w=min(8.10,6.55*aspect);h=w/aspect
 plate=box('Matte evidence paper',3.08,.14,.02,w+.21,h+.20,.13,white,.055)
 imgphoto(fn,3.08,.14,.098,w,h)
 small=-6.93; maxw=3.08-w/2-small-.71
 explicit={
  '03-04':('26E087 / Stop command','did not persist'),
  '03-09':('26E087 / Software rollout','Sep 17–Nov 6'),
  '06-14':('School-bus stop arm','Illustrative example'),
 }
 lines=explicit.get(ident,(cap,))
 for i,line in enumerate(lines):
  head=cue_text(line,x=small,y=1.84-i*.74,z=.29,sz=.60,fit=maxw)
  bpy.context.view_layer.update()
  if head.dimensions.x>maxw:head.data.size*=maxw/head.dimensions.x
 y=1.52-(len(lines)-1)*.74
 ln=open_rule(small,y,small+maxw*.51,y-.16,z=.31)
 fnt(evidence(x),x=small,y=-2.69,z=.12,sz=.32,maxw=maxw)
 return {'underline':ln,'pose':1}
def factual_cues(x,ctx):
 # Only reveal exact additional facts on their related aligned speech.
 f=x.get('family','').replace('_','-')
 specific={
  'location-landmark': [(35.20,'AUSTIN, TEXAS',-6.92,1.52),(36.42,'JAN 12, 2026',-6.92,.98)],
  'vehicle-evidence-detail': [(40.98,'RED LIGHTS',-6.92,2.24),(42.38,'STOP ARMS EXTENDED',-6.92,1.60)],
  'official-map-reveal': [(74.74,'SIX VEHICLES PASSED',-6.92,2.35),(77.82,'NO CRASH REPORTED',-6.92,1.80)]
 }
 if f not in specific:return
 ctx['time_text']=[]
 for at,msg,px,py in specific[f]:
  at=min(x['end']-14,max(x['lo']+4,round(at*30)))
  # Dark-backed open top margin outside document for the map; no lettering over white evidence.
  if f=='official-map-reveal':
   py=3.10 if msg.startswith('SIX') else -3.58
  if f=='vehicle-evidence-detail':py=3.21 if msg.startswith('RED') else -3.47
  obj=tline(msg,px,py,.59,.56,13.8)
  ctx['time_text'].append((obj,at))
def carset(x,y):return [o for o,base in car(x,y)]
def follow(objs,start,shift):return [(o,o.location.copy(),Vector(shift)) for o in objs]
def roadbase(y=0):
 box('Graphite roadway with contact shadows',0,y,-.09,21,5.55,.25,road,.16)
 for x in range(-9,10,2):box('Asphalt lane mark',x,y,.047,.78,.024,.021,steel2,.009)
def micrograph(x,name):
 # Named actions below provide different meanings and movement; no stock panels.
 c={'pose':1,'actors':[],'reveal':[],'hidden':[]}
 lab=x['caption']; f=x.get('family','').lower()
 if x['id'] in {'03-03','03-10'}:
  cue_text(lab,x=-6.84,y=2.78,z=2.45,sz=.54,fit=12.8)
  fnt('AVERO / ILLUSTRATIVE MODEL',y=-3.78)
 elif x['id'] not in {'02-05','03-18'}:
  labeled(lab,'AVERO / EXPLANATORY GRAPHIC' if not x.get('fictional') else 'AVERO / ILLUSTRATIVE EXAMPLE')
 def reveal(obj,start=0,end=1):c['reveal'].append((obj,start,end));return obj
 def addstep(o,v):c['actors'].extend(follow(o,0,v))
 exact=f.replace('_','-')
 if x['id']=='02-05':
  c['pose']=0
  cue_text('Bodily injury liability',x=-6.64,y=3.11,z=.30,sz=.68,fit=12)
  benefit=fnt('95.2% FEWER CLAIMS PER MILE',x=-6.64,y=2.40,z=.30,sz=.53,maxw=12)
  bar,num=rate_scale()
  reveal(bar)
  c['time_text']=[(num,x['cue_frame']+5),(benefit,x['cue_frame']+5)]
  fnt('SWISS RE / RESEARCH  •  INDEXED RATES, NOT COUNTS',x=-6.64,y=-3.68,z=.31,sz=.31,maxw=13)
 elif x['id']=='03-18':
  c['pose']=0
  cue_text('Two separate recall filings',x=-6.71,y=3.23,z=.35,sz=.72,fit=13.7)
  c['staggered']=[]
  for i,(px,head,detail,src) in enumerate(((-3.94,'26E087','STOP COMMAND','03-04'),(3.84,'26E086','CLOSED FREEWAY LANES','03-15'))):
   sign=-1 if i==0 else 1
   paper=box('Individual matte document on satin file tray',px,.01,.05,5.32,4.19,.25,steel_blue,.13)
   imgphoto(root/'assets'/(src+'.jpg'),px,.97,.22,4.86,1.50,(.035,.965,.825,.99))
   page=bpy.context.object  # Plane transform, not the two-dimensional shader texture node.
   assert page.type=='MESH' and page.name.startswith('Source plate')
   idtext=fnt(head,x=px-2.33,y=1.91,z=.28,sz=.48,maxw=4.68)
   number=cue_text('4,488',x=px-2.31,y=-1.05,z=.31,sz=1.00,fit=4.75)
   label=fnt(detail,x=px-2.32,y=-1.77,z=.31,sz=.33,maxw=4.70)
   trim=open_rule(px-2.32,-.13,px+.50,-.13,z=.32,m=orange if i==0 else shell)
   for ob in (paper,page,idtext,number,label,trim):
    c['staggered'].append((ob,ob.location.copy(),Vector((sign*1.35,0,0)),x['lo']+i*10,31))
  fnt('POTENTIALLY AFFECTED SYSTEMS  /  IN EACH FILING',x=-6.67,y=-3.36,z=.34,sz=.42,maxw=13.36)
  plus=cue_text('+',x=-.31,y=-.37,z=.63,sz=.91,fit=.8)
  c['retract']=(plus,plus.location.copy(),round(400.66*30))
  c['time_text']=[(fnt('DO NOT ADD',x=-1.33,y=-2.72,z=.36,sz=.41,maxw=3.),round(401.5*30))]
 elif exact in {'physical-line-of-sight','retained-state-mechanism','decision-state-cutaway','everyday-mechanism'}:
  c['pose']=2 if 'everyday' not in exact else 0
  if exact=='decision-state-cutaway':c['pose']=6
  if exact=='everyday-mechanism':
   box('Elevator floor',0,-2.16,-.16,16,2.1,.19,graphite)
   left=box('Elevator left jamb',-1.6,.37,.09,.38,4.0,.38,shell,.102)
   right=box('Elevator right jamb',1.8,.37,.09,.38,4.0,.38,shell,.102)
   box('Elevator stationary deep doorway',.10,.35,-.10,3.38,3.76,.16,glaze,.145)
   mask=box('Concrete pillar in foreground',-4.9,.46,1.10,1.35,3.61,.62,mat_white,.097)
   modelnode(-3.80,.92,.19,.28,shell);addstep([mask],(1.47,0,0))
   z=disk('Latched hold switch stays lit',2.30,.65,.58,.21,.08,spark);fnt('HOLD',x=2.58,y=.56,z=.7,sz=.48)
  else:
   roadbase(-.55); carset(-4.9,-1.30)
   pos=(3.57,1.64,.45);modelnode(*pos,.29)
   post=box('Officer silhouette standing at road edge',3.57,1.45,.63,.24,.64,.31,shell,.072)
   box('Separate visible stop blade',3.11,1.45,.68,.39,.063,.17,orange,.018)
   actor=carset(1.7,2.81);addstep(actor,(0,-3.04,0))
   ray=path('Optical input plane',[(-4.94,-1.32,.82),(-1.6,-.13,.77),(3.1,1.48,.67)],shell,.025)
   c['hidden'].append((ray,.30,.83,True))
   disk('Latched physical stop state remains',-3.63,-1.65,.20,.205,.07,orange)
   fnt('SIGHTLINE',x=.32,y=-2.69,z=.18,sz=.37)
   fnt('STOP STATE',x=-5.15,y=-2.69,z=.19,sz=.37)
 elif exact=='context-braking':
  c['pose']=0
  for y in (.70,-1.62):
   box('Independent asphalt strip',0,y,-.09,13.3,1.53,.25,road,.16)
  box('Fixed dark median',0,-.46,.11,13.10,.28,.22,graphite,.09)
  carset(-4.75,.71)
  bus_hold=box('Raised stop detent',-.68,.71,.40,.22,1.23,.69,orange,.068)
  fnt('HOLD AT THE STOP',x=1.32,y=.62,z=.32,sz=.51,maxw=4.94)
  moving=carset(-4.75,-1.62);addstep(moving,(5.1,0,0))
  reveal(path('Clear route has its own travel lane',[(-5.3,-1.21,.15),(-.20,-1.21,.15),(5.9,-1.21,.15)],steel2,.041,False))
  fnt('CLEAR ROUTE',x=1.32,y=-1.87,z=.33,sz=.47,maxw=4.94)
 elif exact=='three-link-causal-contrast':
  c['pose']=4
  roadbase(-.41)
  carset(-4.84,-1.2)
  box('Brushed reply token',.30,.16,.12,2.61,1.33,.25,graphite,.16)
  modelnode(4.69,.13,.16,.68)
  c['time_text']=[(cue_text('NO',x=-.16,y=-.06,z=.29,sz=.77,fit=2.),x['cue_frame'])]
  fnt('INITIAL STOP',x=-5.84,y=-2.56,sz=.40)
  fnt('WRONG REPLY',x=-1.05,y=-2.56,sz=.40)
  fnt('PASSED WHILE ACTIVE',x=2.91,y=-2.56,sz=.40)
  reveal(path('Vehicle action is independent of advice',[(-1.54,-1.2,.09),(1.60,-1.2,.11),(4.77,-1.19,.12)],orange,.037))
 elif exact in {'two-source-count-comparison','two-evidence-tracks','responsibility-separation','signal-conflict-closeup','two-focal-planes'}:
  c['pose']=3
  caption={
   'two-source-count-comparison':('26E087 / 4,488','26E086 / 4,488','POTENTIALLY AFFECTED SYSTEMS'),
   'two-evidence-tracks':('INJURY CLAIMS','MISSED-STOP DATA','TWO DIFFERENT QUESTIONS'),
   'responsibility-separation':('PROVIDED INFORMATION','VEHICLE ACTION','SEPARATE RESPONSIBILITIES'),
   'signal-conflict-closeup':('OBSERVED CONDITION','ADVICE RECEIVED','CONFLICT IS INFORMATION'),
   'three-link-causal-contrast':('FIRST STOP','WRONG ANSWER','PASSING WHILE ACTIVE'),
   'two-focal-planes':('HOW OFTEN?','WHAT HAPPENED HERE?','DENOMINATOR VS. INCIDENT')
  }[exact]
  vals1=[(-5.83+i*.23,-.63+.42*sin(i*.074),.06+.19*i/18) for i in range(20)]
  vals2=[(1.24+i*.23,-1.48+.38*sin(i*.079),.07+.17*i/18) for i in range(20)]
  h1=ribbon('First precision-machined spine',vals1,.43,graphite)
  h2=ribbon('Second precision-machined spine',vals2,.40,steel_blue)
  for coords,mat in ((vals1,shell),(vals2,orange)):
   c['reveal'].append((path('Different edge in relief',[(x,y,z+.08) for x,y,z in coords],mat,.039,False),0,1))
  fnt(caption[0],x=-5.85,y=.30,z=.20,sz=.51,maxw=5.8)
  fnt(caption[1],x=1.16,y=-.47,z=.19,sz=.51,maxw=6)
  fnt(caption[2],x=-5.85,y=-2.89,z=.19,sz=.32)
  addstep([h2],(.42,.12,.08))
 elif exact in {'copper-advice-terminates','remote-message-model'}:
  c['pose']=2; roadbase(-.89);carset(-2.87,-1.31)
  bus();receptor=modelnode(-2.91,-1.31,.86,.27)[0]
  reveal(path('Amber advice physically ends at receiver, not wheels',[(5.9,1.63,.43),(2.65,2.10,.95),(-.49,.33,1.12),(-2.91,-1.31,1.01)],orange,.039))
  fnt('RECEIVED INFORMATION',x=1.91,y=2.33,z=.27,sz=.38,maxw=5)
  fnt('NO',x=-3.0,y=-2.23,z=.21,sz=.42)
 elif exact in {'physical-comedic-pivot','reader-peeling-headline','provenance-status','handoff-to-benchmark'}:
  c['pose']=1
  if 'cupcake' in x.get('visual','').lower():
   g=[]
   for j in range(18):
    th=2*pi*j/18; o=box('Foil wrapper fluting',-.96+1.16*cos(th),-.24+1.16*sin(th),.55,.18,.28,1.0,orange,.057); o.rotation_euler.z=th;g.append(o)
   addstep(g,(-2.0,-.18,.05))
  else:
   surf=ribbon('Matte source sheet that lifts from steel',[(-5.81+i*.29,-.62+.31*sin(.14*i),-.01+.52*(i/39)**3) for i in range(40)],.57,ink_paper)
   addstep([surf],(-.54,.26,.38))
  reveal(path('Evidence line revealed under paper edge',[(-6.3,-1.42,.09),(-1.27,-1.32,.13),(5.16,-.99,.23)],copper,.036))
  fnt('HWY26FH007' if 'provenance' in exact else 'LOOK AT THE SOURCE',x=-5.95,y=-2.41,sz=.36)
 elif exact in {'scope-cut-aperture','material-conditions-cutaway','curb-height-held-decision','shared-public-space','shared-version-condition','single-local-error'}:
  c['pose']=2
  if 'aperture' in exact or 'cutaway' in exact:
   for j in range(8):
    angle=2*pi*j/8
    blade=box('Milled recognition aperture leaf',1.15+1.64*cos(angle),-.22+1.64*sin(angle),.19,.93,.35,.13,graphite,.096)
    blade.rotation_euler.z=angle+.67;addstep([blade],(.5*cos(angle),.5*sin(angle),.05))
   ring('Cold optical trim',1.15,-.22,.19,2.59,.061,steel2)
   reveal(path('Verified area bounds',[(-.92,-1.01,.26),(1.15,-.27,.30),(3.14,.42,.30)],orange,.040))
   fnt('MEASURED AREA',x=-6.66,y=-2.72,sz=.43)
  else:
   roadbase(-.49)
   if 'curb' in exact:
    c['pose']=5
    bus();carset(-4.9,-1.41)
    box('Foreground curb bevel',0,-3.0,.17,15,.53,.27,graphite,.11)
    reveal(path('Brake approach terminates before bus',[( -6.1,-1.41,.08),(-4.24,-1.41,.14),(-3.61,-1.40,.10)],orange,.033))
   elif 'public' in exact:
    carset(-3.29,-1.11)
    modelnode(3.2,1.37,.19,.36)
    fnt('RIDER',x=-4.1,y=-2.8,sz=.42);fnt('BYSTANDER',x=2.3,y=.51,z=.15,sz=.43)
    reveal(path('Same shared ground beneath both people',[(-3.3,-1.41,.22),(.27,-.78,.13),(3.24,1.34,.27)],orange,.039))
   else:
    n=3 if 'version' in exact else 1
    for i in range(n):
     zx=-4.93+4.4*i; rr=box('Road setting block',zx,.21,.02,3.77,2.4,.15,glaze,.19)
     z=cube=box('Engraved removable version insert',zx,.15,.23,1.68,.64,.25,shell,.12)
     if i==0:addstep([z],(.19,0,-.17))
    reveal(path('Illuminated only at the tested condition',[(-5.7,-1.41,.11),(-3.89,-1.08,.12),(-2.91,-.44,.15)],orange,.033))
 elif any(k in f for k in ('denominator' ,'rate','gauge','cohort','scoreboard','scale','claims','speed')):
  if 'denominator' in f:
   pill1=ribbon('Left controlled comparison rail',[(-6.4+j*.30,.92,-.05+j*.008) for j in range(19)],.32,graphite)
   ln=path('Finite numerator short path',[(-6.05,1.05,.14),(-3.56,1.05,.15),(-.98,1.05,.19)],orange,.052)
   fnt('10 / 10',x=-6.02,y=.27,sz=.47)
   fnt('10 / 1,000,000',x=1.13,y=.27,sz=.47)
   path('Longer denominator',[(1.10,1.05,.16),(3.68,1.05,.19),(6.28,1.05,.21)],shell,.050)
   reveal(path('Ten in a million — schematic endpoint not a width claim',[(1.11,1.05,.21),(1.19,1.05,.22)],orange,.075))
  else:
   dial=modelnode(.8,.05,.11,1.79,graphite)[0]
   cu=[]
   for i in range(24):
    b=pi*(.05+1.86*i/23)
    cu.append((.8+1.96*cos(b),.05+1.96*sin(b),.30))
    disk('Milled tick',.8+1.78*cos(b),.05+1.78*sin(b),.23,.035,.02,shell)
   reveal(path('Two-tone analog rim',cu,orange,.047,False))
   if '95.2' in lab:
    fnt('PER MILE  /  HUMAN BENCHMARK',x=-6.85,y=-2.34,sz=.42)
    fnt('CLAIMS, NOT AN INJURY COUNT',x=-6.85,y=-3.01,sz=.34)
   else:fnt('MEASURE THE CLAIM',x=-6.85,y=-3.01,sz=.34)
 elif any(k in f for k in ('map','locator','geograph','route','zip','network','replic','fleet','scale-out')):
  for j in range(7):
   zz=.02+j*.045
   vals=[(-6+i*.37,-2.36+j*.51+.22*sin(i*.36+j*.83),zz+.18*sin(i*.22+j*.62)) for i in range(33)]
   ribbon('Machined topographic contour',vals,.067,shell if j%3==1 else graphite)
  n=5 if 'locator' in f else 3
  pts=[(-5+i*10/(n-1),.18+.86*sin(i*1.7),.38) for i in range(n)]
  for i,(px,py,pz) in enumerate(pts):
   modelnode(px,py,pz,.19)
   if 'locator' in f:
    fnt(['SF BAY','LOS ANGELES','PHOENIX','AUSTIN','ATLANTA'][i],x=px-.47,y=py-.42,z=pz+.1,sz=.29,maxw=2.20)
  reveal(path('Visible connection',[p for p in pts],orange,.035))
  if 'locator' in f:fnt('LOCATIONS SCHEMATIC — NOT A SCALE MAP',x=-6.92,y=-3.22,sz=.24)
 elif any(k in f for k in ('date','timeline','odometer','software','release','version','update')):
  vals=[(-6+j*.4,-.54+.09*j/30,-.04+.22*j/30) for j in range(31)]
  ribbon('Open machined date blade',vals,.47,graphite)
  for j in range(11):box('Engraved division',-5.7+j*1.12,-.49,.20,.02,.23,.015,shell,.008)
  reveal(path('Progress trace along graduated steel',[(x,y,z+.19) for x,y,z in vals],orange,.041,False))
  head=disk('Moving indicator',-5.54,-.48,.29,.12,.068,spark)
  addstep([head],(10.98,0,.03))
  if 'date' in f:fnt('JAN 2019',x=-5.90,y=-1.52,sz=.37);fnt('MAR 2026',x=4.05,y=-1.52,sz=.37)
 elif any(k in f for k in ('occlu','cross','bus','road','lane','brak','hold','stop','gesture','curb','freeway','cones')):
  roadbase(-.50);c['pose']=2
  g=carset(-4.22,-1.34)
  if any(k in f for k in ('occlu','gesture','elevator')):
   post=box('Occluding real volume crosses sightline',1.22,2.4,.62,1.4,.84,1.30,glaze,.14)
   target=modelnode(4.27,1.16,.12,.38)
   fnt('TEMPORARY STOP',x=3.68,y=.45,z=.13,sz=.31)
   addstep([post],(0,-2.01,0))
   sline=path('Sightline temporarily obstructed',[(-4.23,-1.37,.79),(-.30,-.24,.76),(4.27,1.16,.69)],shell,.019); c['hidden'].append((sline,.37,.77,True))
   disk('Road-side retained memory',-3.1,-.60,.14,.21,.08,orange)
  elif any(k in f for k in ('freeway','cones','lane')):
   for i in range(5):disk('Safety cone in closed lane',-1.6+i*.76,.82+i*.36,.16,.19,.27,orange)
   reveal(path('Road remains closed',[(-5,1.24,.08),(-.15,1.35,.10),(5,1.96,.14)],orange,.033))
  else:
   bus()
   reveal(path('A school bus changes the road state',[(-4.5,-.95,.075),(-2.9,-.60,.10),(-1.6,-.13,.14)],orange,.032))
   if 'brak' in f:
    h=carset(-4.15,-2.18); addstep(h,(7.55,0,0))
 elif any(k in f for k in ('switch','uncertain','interlock','classification','answer','interface','no','rule','control','judgment','remote')):
  for i,(name,x0) in enumerate(zip(['YES','NO','CAN’T TELL'],[-4.15,0,4.15])):
   k0=disk('Fixed recessed socket',x0,-.10,.10,.95,.26,graphite)
   ring('Polished edge',x0,-.10,.27,.87,.035,shell)
   key=disk('Moving detent',x0,-.10,.34,.68,.21,orange if i==2 else steel2)
   fnt(name,x=x0-.76,y=-1.68,z=.31,sz=.43,maxw=2.3)
   if i==2:addstep([key],(0,0,.31))
  reveal(path('Third state stays mechanically independent',[(-.21,.69,.27),(1.97,1.28,.28),(4.23,.76,.35)],orange,.029))
  c['pose']=3
 else:
  # Narrow chapter-defined themes only, physical geometry for the thought.
  c['pose']=4
  profiles=[(-6.5+j*.28,-1.58+.77*sin(j*.091),-.05+.25*sin(j*.087)) for j in range(46)]
  ribbon('Brushed machined edge profile',profiles,.56,graphite)
  reveal(path('Material slip through field',[tuple(v+.19 if k==2 else v for k,v in enumerate(p)) for p in profiles],orange,.033,False))
  pts=[(-3.15,-.83,.19),(1.38,-.88,.18),(4.48,-1.32,.19)]
  for i,(x0,y,z) in enumerate(pts):
   pc=modelnode(x0,y,z,.42)
   if i==1:addstep(list(pc),(0,.62,.20))
 return c
def pose(mode):
 if mode==1:look((0,-2.1,20),(0,.05,0),16)
 elif mode==2:look((0,-6.8,19),(0,.03,0),16.7)
 elif mode==3:look((-.22,-4.6,20),(-.22,.10,0),16.1)
 elif mode==4:look((.40,-3.9,19),(.40,.01,0),16.2)
 elif mode==5:look((.34,-13.1,18),(0,.81,.41),17.0)
 elif mode==6:look((-1.62,-6.8,19),(-1.62,.31,.16),13.1)
 else:look((0,0,20),(0,0,0),16)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from proof_frames import samples
active=None;ctx={};previous=None
for frame in (sorted({f for i,sh in enumerate(shots) for f in samples(sh,i)}) if len(a)>3 else range(lo,hi)):
 j=bisect.bisect_right(bounds,frame)-1;x=shots[j]
 if x['id']!=active:
  for ob in per:bpy.data.objects.remove(ob,do_unlink=True)
  per=[];previous=None;ctx=media_scene(x,frame) if x['kind']!='motion' else micrograph(x,x.get('family'));active=x['id']
  pose(ctx['pose'])
  if x['kind']!='motion':factual_cues(x,ctx)
 cut=x['cue_frame']; width=min(max(13,(x['end']-cut)//3),50); u=smooth((frame-cut)/width)
 for ob,at in ctx.get('time_text',[]):ob.hide_render=frame<at
 for ob,beg,end in ctx.get('reveal',[]):ob.data.bevel_factor_end=beg+(end-beg)*u
 for ob,origin,delta in ctx.get('actors',[]):ob.location=origin+delta*u
 for ob,origin,delta,at,span in ctx.get('staggered',[]):
  ob.location=origin+delta*(1-smooth((frame-at)/span))
 if ctx.get('retract'):
  ob,origin,at=ctx['retract']; travel=smooth((frame-at-12)/14)
  ob.hide_render=frame<at or frame>=at+26
  ob.location=origin+Vector((0,-.7*travel,-.85*travel))
  ob.scale=(1-.85*travel,)*3
 for ob,l,h,rev in ctx.get('hidden',[]):ob.hide_render=l<u<h
 if ctx.get('underline'):ctx['underline'].data.bevel_factor_end=smooth((frame-x['lo'])/18)
 if ctx.get('tex'):
  fp=root/'seq'/x['id']/f"{frame-x['lo']:04}.jpg"
  im=bpy.data.images.load(str(fp),check_existing=True);ctx['tex'].image=im
  if previous is not None and previous!=im and previous.users==0:bpy.data.images.remove(previous)
  previous=im
 s.frame_set(frame)
 s.render.filepath=str(out/f'f{frame:05d}.jpg');bpy.ops.render.render(write_still=True)
