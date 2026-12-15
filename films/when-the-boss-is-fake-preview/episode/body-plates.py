"""Render source-led editorial layers. Final compositing and frame export run in native Blender."""
import json,sys,subprocess,math
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
import numpy as np
W,H=1920,1080
A=Path(sys.argv[1]);plan=json.loads(Path(sys.argv[2]).read_text());R=Path(sys.argv[3]);FIRST,LAST=map(int,sys.argv[4:6])
for key in ('bg','fg','render'):(R/key).mkdir(parents=True,exist_ok=True)
CREAM=(250,246,239);NAVY=(16,40,66);COBALT=(54,88,238);ICE=(164,232,240);AMBER=(255,188,69);LIME=(225,240,91);LILAC=(189,177,244);TEAL=(0,125,130);DARK=(6,19,33)
swatches=[ICE,AMBER,LILAC,LIME,(169,233,204),COBALT,(230,92,95)]
def sat(s):return min(1,max(0,s))
def ease(s):s=sat(s);return s*s*(3-2*s)
@lru_cache(maxsize=125)
def font(size,kind):
 f=ImageFont.truetype(str(A/'plex.ttf'),size);f.set_variation_by_name(kind);return f
def text(d,x,y,s,size=55,ink=CREAM,kind='Medium',lim=1500,anchor=None):
 while font(size,kind).getlength(s)>lim and size>25:size-=2
 d.text((x,y),s,font=font(size,kind),fill=ink,anchor=anchor)
def mix(a,b,x):return tuple(round(s+(t-s)*x) for s,t in zip(a,b))
@lru_cache(maxsize=12)
def grade(k):
 pairs=[((25,63,97),DARK),(CREAM,(210,225,230)),((51,32,63),(14,24,52)),((8,52,68),(9,20,35)),((237,248,242),(216,229,248)),((46,76,108),(10,25,48)),((51,55,108),(21,30,70))]
 a,b=pairs[k%7];y,x=np.linspace(0,1,135)[:,None,None],np.linspace(0,1,240)[None,:,None];z=(x*.56+y*.44)
 return Image.fromarray((np.array(a)*(1-z)+np.array(b)*z).astype('uint8'),'RGB').resize((W,H),Image.Resampling.BICUBIC)
def shadow(im,x,y,r,col,alpha):
 r=int(r);z=Image.new('RGBA',(6*r,6*r))
 ImageDraw.Draw(z).ellipse((2*r,2*r,4*r,4*r),fill=(*col,int(alpha)))
 im.alpha_composite(z.filter(ImageFilter.GaussianBlur(r/2)),(int(x)-3*r,int(y)-3*r))
def line(d,xy,col,width=3):d.line(xy,fill=col,width=width,joint='curve')
def bez(points,u):
 a,b,c,d=points;q=1-u
 return tuple(q**3*a[i]+3*q*q*u*b[i]+3*q*u*u*c[i]+u**3*d[i] for i in range(2))
def curve(d,x,v,col,w=4):
 p=[bez(x,t/150) for t in range(int(150*sat(v))+1)]
 if len(p)>1:line(d,p,col,w)
 return p[-1]
def scoped_mask(bg,box,blur):
  m=Image.new('L',(W,H));ImageDraw.Draw(m).rounded_rectangle(box,radius=26,fill=255)
  return Image.composite(bg.filter(ImageFilter.GaussianBlur(blur)),bg,m.filter(ImageFilter.GaussianBlur(18)))
def datum_overlay(tag):
  return {
    'uk_half':('UK FINANCE  /  REPORTED LOSSES','+22% vs first half of 2025'),
    'third_parties':('VISA  /  JAN–JUN 2026','vs prior six months · payment providers, not AI agents'),
    'attempted':('VISA  /  JAN–JUN 2026','Attempted fraud identified · not actual losses'),
    'scope_final':('SOUTH KOREAN REGULATOR  /  OCT 2026','Not all incidents attributed to the same campaign'),
  }.get(tag)

def band(im,h=294,place='bottom'):
 v=np.linspace(0,208,h) if place=='bottom' else np.linspace(193,0,h)
 a=Image.fromarray(np.int64(v).astype('uint8').reshape((h,1))).resize((W,h))
 g=Image.new('RGBA',(W,h),DARK+(0,));g.putalpha(a)
 im.alpha_composite(g,(0,H-h if place=='bottom' else 0))
def paper(shape,fill=CREAM):
 p=Image.new('RGBA',shape,(*fill,255));a=Image.new('RGBA',shape,(47,41,20,0));noise=Image.effect_noise((shape[0]//3,shape[1]//3),13).resize(shape);a.putalpha(noise.point(lambda x:int(x*.058)));p.alpha_composite(a);return p
def card(im,surface,pos,angle=0):
 p=surface.rotate(angle,Image.Resampling.BICUBIC,expand=True);a=Image.new('RGBA',p.size,(1,8,19,0));a.putalpha(p.getchannel('A').point(lambda x:int(x*.57)).filter(ImageFilter.GaussianBlur(25)))
 im.alpha_composite(a,(pos[0]+34,pos[1]+35));im.alpha_composite(p,pos)
def raw(scene,a,b):
 cfg=['fps=30']
 if scene['mode']=='hands':
    cfg+=["crop='min(iw,trunc(ih*16/9/2)*2)':'trunc(ih*0.68/2)*2':'(iw-ow)/2':'ih-oh'"]
 speed=1.36 if scene['tag']=='seoul_train' else 1.0
 if speed!=1.0:cfg=[f'setpts={1/speed:.7f}*PTS']+[x for x in cfg]
 cfg+=['scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos','crop=1920:1080']
 if scene['tag']=='question' and scene['asset']=='px-10347794.mp4':
    cfg+=['crop=1056:594:26:486','scale=1920:1080:flags=lanczos']
 p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-ss',str(scene['offset']+a*speed/30),'-i',str(A/scene['asset']),'-vf',','.join(cfg),'-frames:v',str(b-a+1),'-an','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
 try:
  for i in range(a,b+1):
   data=p.stdout.read(W*H*3);assert len(data)==W*H*3,(scene['asset'],i,'unexpected end of original')
   yield Image.frombytes('RGB',(W,H),data)
 finally:
  if p.stdout:p.stdout.close()
  p.wait()
def still_cover(image,zoom,where=(.5,.5)):
 w,h=image.size;ratio=max(W/w,H/h)*(1+zoom);new=(int(w*ratio),int(h*ratio))
 x=round((new[0]-W)*where[0]);y=round((new[1]-H)*where[1])
 # Transform source directly into output: no intermediary lossy copies.
 inv=1/ratio
 return image.transform((W,H),Image.Transform.AFFINE,(inv,0,x*inv,0,inv,y*inv),Image.Resampling.BICUBIC)
native_data=json.loads((A/'body-physical.json').read_text())
native_files={'checks':'native-checks.png','boundary':'native-boundary.png','dual':'native-dual.png'}
@lru_cache(maxsize=3)
def geometry(k):return Image.open(A/native_files[k]).convert('RGB')

M={
 'scope':('EARLY REPORTING','7','FIRMS','Press reports, not the later official tally'),
 'scope_final':('REGULATOR UPDATE','16','FINANCIAL FIRMS','Reported as of 14 October 2026'),
 'leak_cases':('REGULATOR UPDATE','≈100,000','DATA LEAKAGE CASES','Cases, not necessarily separate people · not all linked to one campaign'),
 'identity_fraud':('LEXISNEXIS ESTIMATE','≈85%','OF IDENTITY FRAUD CASES','Estimated to involve generative AI · global industry report'),
 'estimated_cost':('ONE COMMERCE CAMPAIGN','≈US$50','ESTIMATED AI USAGE','Per reported compromise; estimate, not a bank cost'),
 'uk_losses':('UK AUTHORIZED-PAYMENT FRAUD','£576.4M','2025 REPORTED LOSSES','UK Finance Annual Fraud Report 2026 · up 19% vs 2024'),
 'uk_half':('UK AUTHORIZED-PAYMENT FRAUD','£316M','FIRST HALF OF 2026','UK Finance · up 22% vs first half of 2025'),
 'third_parties':('THIRD-PARTY PAYMENT PROVIDERS','+62%','INCIDENTS','Visa · Jan–Jun 2026 vs prior half-year'),
 'credentials':('VISA OBSERVED','≈56%','OF COMPROMISED CREDENTIALS','Linked to third-party providers · Jan–Jun 2026'),
 'attempted':('ATTEMPTED FRAUD IDENTIFIED','>US$1.4B','NOT LOSSES','Visa Scam Disruption · +40% vs preceding half-year'),
 'blocked':('SUSPICIOUS TRANSACTIONS BLOCKED','3×','PRECEDING HALF-YEAR','Relative counts, not a percentage of transactions'),
 'limits':('SPENDING PERMISSION','SET A LIMIT','ASK BEFORE EACH PAYMENT','Consumer safety example, not a platform interface'),
}
SOURCES={
 'archive':('CROWDSTRIKE INVESTIGATION','Researchers reported AI assisted a campaign.','Evidence of assistance, not proof of autonomy.','7 OCT 2026  /  EDITORIAL SUMMARY'),
 'fsc_alert':('SOUTH KOREAN FINANCIAL REGULATORS','Consumer alert following data breaches','A data leak can lead to more convincing scam calls.','FSC / FSS  ·  6 OCT 2026  /  EDITORIAL SUMMARY'),
 'fincen':('U.S. TREASURY / FINCEN','Alert on fraud involving deepfake media','Institutions reported suspected use of fake identity material.','13 NOV 2024  /  EDITORIAL SUMMARY'),
 'forum_caveat':('VISA · FALL 2025 REPORT','Mentions rose in monitored forums.','Mentions are not confirmed attacks.','EDITORIAL SUMMARY  /  NOT AN INCIDENT COUNT')
}
for s in plan['scenes']:
 start,stop=s['start'],s['stop'];a,b=max(start,FIRST),min(stop-1,LAST)
 if b<a:continue
 tag=s['tag'];mode=s['mode'];vr=s['variation'];accent=swatches[vr];gap=stop-start
 src=s['asset']
 V=raw(s,a-start,b-start) if s['kind']=='video' else None
 pic=Image.open(A/src).convert('RGB') if s['kind']=='still' else None
 for f in range(a,b+1):
  t=f-start
  phases=s['reveals'];keys=sum(k<=f for k in phases)
  impact=phases[min(max(0,keys-1),len(phases)-1)] if phases else start
  event=ease((f-impact)/12)
  activate=ease(t/14)
  bg=next(V) if V else grade(vr)
  if V and src=='px-31727147.mp4':bg=scoped_mask(bg,(0,239,744,586),32)
  if V and tag=='account_alert':bg=scoped_mask(bg,(331,134,1570,767),25)
  qualifier=datum_overlay(tag)
  F=Image.new('RGBA',(W,H));d=ImageDraw.Draw(F)
  firstdetail=phases[0] if phases else start+min(gap//2,60)
  show=f>=firstdetail and (gap>72 or s['kind']!='video')
  if V:
   # Nat color retained. These captions are intentionally distinct from screen replacements in the opener.
   upper=vr in (1,5); band(F,290,'top' if upper else 'bottom');d=ImageDraw.Draw(F)
   x,y=106,98 if upper else 832
   if mode in ('hands','metaphor') or tag in ('receipt','shopping_browse'):
    text(d,110,15 if upper else 974,'ILLUSTRATIVE FOOTAGE',31,ICE,'Medium',800)
   if vr in (2,4):x=967
   text(d,x,y,s['label'],70,CREAM,'SemiBold',W-x-95)
   if show:
    dy=y+94 if upper else y+86
    text(d,x+3,dy,s['detail'],39,ICE if qualifier or vr==5 else accent,'Medium',W-x-100)
    z=43+int(510*event);d.rounded_rectangle((x+3,dy+63,x+3+z,dy+68),radius=2,fill=accent)
   if qualifier:
    if tag=='attempted' and upper:
     d.rounded_rectangle((94,907,1260,1017),radius=15,fill=(10,31,53,235))
     text(d,119,915,qualifier[0],35,ICE,'SemiBold')
     text(d,120,970,qualifier[1],31,CREAM,'Medium')
    else:
     d.rounded_rectangle((94,40,1816,146),radius=15,fill=(10,31,53,235))
     text(d,119,51,qualifier[0],35,ICE,'SemiBold')
     text(d,120,105,qualifier[1],31,CREAM,'Medium')
   if s['tag']=='payments_tap' and show:
    v=sat((f-firstdetail)/16)
    if 0<v<1:
     shadow(F,1134,563,int(18+29*v),AMBER,int(201*(1-v)))
   if s['tag'] in ('conversation','office_server') and show:
    v=ease((f-firstdetail)/17)
    for j in range(3):
     yy=670-j*51;xx=1130+(j*142)*v
     if v>.2+.15*j: d.ellipse((xx-5,yy-5,xx+5,yy+5),fill=ICE)
   if vr==3 and show:
    q=[(1552,760),(1476,717),(1444,627),(1322,594)]
    pt=path=curve(d,q,event,(*accent,210),4)
    shadow(F,*pt,23,accent,108);d=ImageDraw.Draw(F);d.ellipse((pt[0]-5,pt[1]-5,pt[0]+5,pt[1]+5),fill=CREAM)
  elif pic:
   if mode=='inset':
    pic2=ImageOps.contain(pic,(845,797),Image.Resampling.LANCZOS)
    card(F,pic2.convert('RGBA'),(987+int(39*(1-activate)),134),-2+2*activate)
    d=ImageDraw.Draw(F);text(d,111,276,s['label'],85,CREAM,'SemiBold',810)
    if show:text(d,112,422,s['detail'],49,ICE,'Medium',780)
    text(d,116,938,'ILLUSTRATIVE PHOTO',30,CREAM,'Medium',500)
   else:
    # Quick view change at a real spoken pause; hold the detail afterward.
    zz=.14*ease((f-firstdetail)/16)
    bg=still_cover(pic,zz,(.58,.5));band(F,320);d=ImageDraw.Draw(F)
    text(d,106,841,s['label'],69,CREAM,'SemiBold')
    if show:text(d,110,937,s['detail'],38,ICE,'Medium')
    text(d,110,1013,'CONTEXT PHOTO',26,CREAM,'Medium')
   if qualifier:
    d.rounded_rectangle((92,48,1804,201),radius=14,fill=(8,27,48,241))
    text(d,117,61,qualifier[0],43,ICE,'SemiBold')
    if s['tag']=='uk_half':text(d,117,123,'£316M IN 2026 FIRST HALF  /  +22% VS SAME PERIOD OF 2025',34,CREAM,'Medium')
    else:text(d,117,133,qualifier[1],32,CREAM,'Medium')
  elif tag in SOURCES:
   su=SOURCES[tag];P=paper((1400,800));dd=ImageDraw.Draw(P)
   text(dd,85,72,su[0],42,NAVY,'SemiBold',1210)
   line(dd,[(86,146),(1304,146)],(143,168,181),2)
   text(dd,84,235,su[1],69,NAVY,'SemiBold',1207)
   if show:
    v=ease((f-firstdetail)/14)
    dd.rounded_rectangle((78,398,78+int(1114*v),476),radius=6,fill=(245,223,160))
   text(dd,84,415,su[2],44,NAVY,'Medium',1220)
   text(dd,84,700,su[3],32,NAVY,'Medium')
   q=ease((f-firstdetail+4)/16); k=.89+.09*q
   P=P.resize((round(1400*k),round(800*k)),Image.Resampling.LANCZOS)
   card(F,P,(258-int(q*72),140-int(q*68)),-4+2.6*q)
  elif tag in ('boundary','scope_fin','limits','vault_door','closing_comparison','data_impact','vault_close'):
   which='checks' if tag in ('scope_fin','data_impact') else 'boundary' if tag in ('boundary','limits','vault_door','vault_close') else 'dual'
   bg=geometry(which)
   hit=max(firstdetail,start+18);r=ease((f-hit)/19)
   ink=NAVY
   text(d,105,202,s['label'],87,ink,'SemiBold',800)
   if show:text(d,111,359,s['detail'],55,ink,'Medium',790)
   coords=native_data[which]
   if r>0:
    if which=='boundary':
     pt=curve(d,[coords[0],(1259,541),(1450,553),coords[1]],r,COBALT,4)
     shadow(F,*pt,38,COBALT,165)
    else:
     for i,(x,y) in enumerate(coords):
      if r>(.18+i*.21):
       shadow(F,x,y,39,AMBER,150)
       ImageDraw.Draw(F).ellipse((x-6,y-6,x+6,y+6),fill=CREAM)
   text(ImageDraw.Draw(F),115,933,'ILLUSTRATION',33,NAVY,'Medium')
  elif tag in M:
   a0,b0,c0,e0=M[tag]; ink=NAVY if vr in (1,4) else CREAM
   MINK=COBALT if ink==NAVY else accent; q=max(activate*.17,ease((f-firstdetail+17)/38))
   text(d,112,100,a0,42,MINK if ink==CREAM else NAVY,'Medium')
   if mode=='proportion':
    n=85 if tag=='identity_fraud' else 56
    for j in range(100):
      xx=117+(j%20)*83;yy=251+(j//20)*96
      c=mix((36,63,93),(94,126,150),.31)
      if j<n and j<q*100:c=mix(c,MINK,.96)
      d.rounded_rectangle((xx,yy,xx+64,yy+71),radius=10,fill=c)
    if show:text(d,116,781,b0+'  '+c0,75,ink,'SemiBold')
    text(d,117,993,e0,35,ink,'Medium')
   elif mode=='compare':
    for j in range(2):
      y=285+j*224;x=807
      w=(338 if j==0 else 1014) if tag=='blocked' else (360 if j==0 else int(360*min(2.5,{'third_parties':1.62,'uk_half':1.22}.get(tag,3.0))))
      d.rounded_rectangle((x,y,x+(w if j==0 else int(w*q)),y+93),radius=22,fill=(*mix((63,112,144),MINK,.7 if j else .2),255))
      text(d,x,y-62,['PRECEDING PERIOD','CURRENT PERIOD'][j],31,ink,'Medium')
    if show:text(d,110,400,b0,143,ink,'SemiBold',620)
    text(d,113,824,c0,58,ink,'SemiBold')
    text(d,115,986,e0,36,ink,'Medium')
   else:
    line(d,[(115,189),(1778,189)],MINK,4)
    if show or gap<82:text(d,96,264,b0,163 if len(b0)<10 else 104,ink,'SemiBold')
    text(d,113,618,c0,64,ink,'SemiBold')
    if show:text(d,116,895,e0,39,ink,'Medium')
    if vr in (0,3,6):
      v=ease((f-firstdetail+10)/24)
      x=120+int(1470*v);shadow(F,x,748,29,MINK,135);d=ImageDraw.Draw(F)
      line(d,[(118,750),(x,750)],MINK,4)
  elif mode in ('split','compare'):
   d.polygon([(0,0),(1100,0),(797,H),(0,H)],fill=(11,40,68,230))
   d.polygon([(1100,0),(W,0),(W,H),(797,H)],fill=(10,24,44,236))
   line(d,[(1100,0),(797,H)],(124,204,217),3)
   text(d,118,327,s['label'],91,ICE,'SemiBold',760)
   if show:
    shadow(F,1390,458,136,AMBER,76);d=ImageDraw.Draw(F)
    text(d,1010,439,s['detail'],76,AMBER,'SemiBold',812)
   text(d,123,962,'TWO DISTINCT QUESTIONS',35,CREAM,'Medium')
  elif mode=='curve':
   ink=CREAM if vr not in (1,4) else NAVY; curvecolor=accent if ink==CREAM and vr!=5 else COBALT
   text(d,126,206,s['label'],97,ink,'SemiBold')
   q=ease((f-firstdetail+13)/35)
   def coords(k): return [(140,702),(615-(k%2)*250,724-k*22),(955,558+k*35),(1742,588-k*16)]
   for k in range(3):
    p=coords(k)
    curve(d,p,1,(*mix(curvecolor,ink,.5),105),2)
    if show:
     t0=curve(d,p,sat(q-k*.17),curvecolor,4)
     if q>k*.17:shadow(F,*t0,19,curvecolor,115)
   d=ImageDraw.Draw(F)
   if show:text(d,129,881,s['detail'],57,ink,'Medium')
  else:
   ink=NAVY if vr in (1,4) else CREAM
   text(d,119,322+round(22*(1-activate)),s['label'],101,ink,'SemiBold')
   if show:
    text(d,126,555,s['detail'],69,ink,'Medium')
    col=COBALT if ink==NAVY else ICE
    line(d,[(131,721),(131+int(855*event),721)],col,5)
  bg.save(R/'bg'/f'b{f:06d}.png',compress_level=1)
  F.save(R/'fg'/f'f{f:06d}.png',compress_level=1)
