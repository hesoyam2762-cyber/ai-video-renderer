"""Frame renderer: original layered vectors, tracked planes, editorial photography."""
from pathlib import Path
import math,json,sys,subprocess,hashlib
from functools import lru_cache
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
BASE=Path(__file__).parent
A=Path(sys.argv[1]); scenes=json.loads((BASE/'scenes.json').read_text())
W,H=1920,1080;R=Image.Resampling;F=30
navy=(13,30,57);cream=(252,245,228);ice=(160,231,247);cobalt=(33,67,228);lilac=(180,143,239);lime=(221,246,106);amber=(246,174,79);teal=(22,145,139);coral=(240,111,102);dark=(8,15,37)
cv2.setNumThreads(2)
TRACK=json.loads((A/'screen-tracks.json').read_text()) if (A/'screen-tracks.json').is_file() else {}
def hi(x):return max(0,min(1,x))
def e(x):x=hi(x);return x*x*(3-2*x)
def m(a,b,x):return tuple(round(y+(z-y)*x) for y,z in zip(a,b))
def rgba(c,x=255):return (*c[:3],round(x))
def d(im):return ImageDraw.Draw(im)
@lru_cache(maxsize=160)
def font(n,w='SemiBold'):
 p=ImageFont.truetype(str(A/'plex.ttf'),n);p.set_variation_by_name(w);return p
def tx(im,p,s,n,c=cream,w='SemiBold',limit=1700,anc=None,a=255):
 while font(n,w).getlength(s)>limit and n>23:n-=2
 d(im).text(p,s,font=font(n,w),fill=rgba(c,a),anchor=anc)
def pathcv(points,tt=1):
 a,b,c,d=np.asarray(points,np.float64);u=np.linspace(0,hi(tt),max(2,round(90*hi(tt))))[:,None];q=1-u
 return [tuple(x) for x in q**3*a+3*q*q*u*b+3*q*u*u*c+u**3*d]
def line(im,p,c,w=3,a=255):
 if len(p)<2:return
 q=d(im);q.line(p,fill=rgba(c,a),width=w,joint='curve');r=w/2
 for x,y in (p[0],p[-1]):q.ellipse((x-r,y-r,x+r,y+r),fill=rgba(c,a))
def ellipse(im,x,y,r,c,a=255):d(im).ellipse((x-r,y-r,x+r,y+r),fill=rgba(c,a))
def grad(w,h,cols,axis='y',lit=None,noise=0,seed=10):
 x=np.linspace(0,1,w,dtype=np.float32)[None,:];y=np.linspace(0,1,h,dtype=np.float32)[:,None]
 t=np.broadcast_to(y if axis=='y' else x,(h,w)).copy()
 out=np.empty((h,w,3),np.float32)
 for z in range(3):out[:,:,z]=np.interp(t,[a for a,_ in cols],[k[z] for _,k in cols])
 if lit:
  xx,yy,sx,sy,col,st=lit; a=np.exp(-((x-xx)/sx)**2-((y-yy)/sy)**2)*st
  for z in range(3):out[:,:,z]=out[:,:,z]*(1-a)+col[z]*a
 if noise:out+=np.random.default_rng(seed).normal(0,noise,(h,w,1))
 return Image.fromarray(np.uint8(np.clip(out,0,255))).convert('RGBA')
@lru_cache(maxsize=16)
def stage(style):
 palettes=[
  [(0,(39,63,149)),(.44,(102,94,189)),(1,(172,125,218))],
  [(0,(23,46,87)),(.53,(47,62,132)),(1,(118,95,172))],
  [(0,(16,39,58)),(.52,(37,93,111)),(1,(116,177,150))],
  [(0,(247,227,204)),(.48,(221,218,250)),(1,(138,164,218))],
  [(0,(11,23,39)),(.54,(20,56,86)),(1,(81,106,131))]
 ]
 return grad(W,H,palettes[style],lit=(.75,.15,.62,.48,ice,.24),noise=.75)
@lru_cache(maxsize=30)
def matte(w,h,color=cream):
 return grad(w,h,[(0,m(color,cream,.30)),(.4,color),(1,m(color,navy,.18))],lit=(.3,.14,.67,.5,cream,.23),noise=1.5)
def warp(src,quad):
 h,w=src.height,src.width
 arr=np.asarray(src if src.mode=='RGBA' else src.convert('RGBA'))
 p=cv2.getPerspectiveTransform(np.float32([(0,0),(w-1,0),(w-1,h-1),(0,h-1)]),np.float32(quad))
 return Image.fromarray(cv2.warpPerspective(arr,p,(W,H),flags=cv2.INTER_CUBIC))
def composite(im,src,quad,mask=None):
 p=warp(src,quad)
 if mask is not None:p.putalpha(Image.fromarray(np.uint8(np.asarray(p.getchannel('A'),np.float32)*mask)))
 im.alpha_composite(p)
def cropbg(pic,zoom=0,align=(.5,.5)):
 a,b=pic.size;s=max(W/a,H/b)*(1+zoom); lx=(a-W/s)*align[0];ly=(b-H/s)*align[1]
 return pic.transform((W,H),Image.Transform.AFFINE,(1/s,0,lx,0,1/s,ly),R.BICUBIC).convert('RGBA')
@lru_cache(maxsize=40)
def still(path):return Image.open(A/path).convert('RGBA')
@lru_cache(maxsize=20)
def still(path):return Image.open(A/path).convert('RGBA')
def read_video(name, seek, n, scale='full'):
 size=(W,H) if scale=='full' else (960,540)
 w,h=size
 vf=f'fps=30,scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}'
 p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-threads','2','-filter_threads','2','-ss',str(max(0,seek)),'-i',str(A/name),'-vf',vf,'-frames:v',str(n),'-an','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
 try:
  for i in range(n):
   z=p.stdout.read(w*h*3)
   if len(z)!=w*h*3:raise IOError((name,seek,n,i,'source ended'))
   yield Image.frombytes('RGB',(w,h),z).convert('RGBA')
 finally:p.stdout.close();p.wait()
@lru_cache(maxsize=18)
def point(name,t):
 return next(read_video(name,t,1))
def time_distance(s,t):
 if s[3]=='act':return .79*t+.40*t*t # ramp to the keystroke detail; frame selection only
 if s[3]=='city':return 2.45*t      # time compression of the real ferry passage
 return t
def videos(s,a,b):
 first=round(time_distance(s,a/F)*F)
 need=[round(time_distance(s,j/F)*F)-first for j in range(a,b+1)]
 it=read_video(s[4],s[5]+first/F,max(need)+1)
 seen=-1
 for k in need:
  while seen<k:
   fr=next(it);seen+=1
  yield fr.copy()
def view(im,z,center=(.50,.50)):
 return cropbg(im,z,center)
def clear_tag(im,words,x=112,y=980,s=28,color=cream):
 # A factual source/illustration disclosure; no censor layers or full-screen overlay.
 q=d(im);ww=font(s,'Medium').getlength(words);q.rectangle((x-10,y-4,x+ww+12,y+s+9),fill=rgba(navy,216))
 tx(im,(x,y),words,s,color,'Medium')
def lineproof(im,s,xy=(105,871),sub=None):
 p=Image.new('RGBA',(W,H))
 # Local photographic contrast via a directional vector luminance gradient, not blur on the image.
 bar=grad(1050,265,[(0,navy),(1,navy)],noise=0)
 mask=np.zeros((265,1050),dtype=np.uint8)
 for j in range(265):
  mask[j,:]=np.round(np.linspace(209,0,1050)*(max(.12,min(1,j/110)))).astype('uint8')
 bar.putalpha(Image.fromarray(mask));p.alpha_composite(bar,(0,815));im.alpha_composite(p)
 tx(im,xy,s,64,cream)
 if sub:tx(im,(xy[0]+4,xy[1]+85),sub,30,ice,'Medium')
def light_back(w,h,c,light,pos=(.52,.40)):
 return grad(w,h,[(0,m(c,dark,.24)),(.65,c),(1,m(c,dark,.49))],lit=(pos[0],pos[1],.60,.55,light,.52),noise=1.0)
def shape(im,pts,c,a=255):d(im).polygon(pts,fill=rgba(c,a))
def call_crops(im,t,theme,only_inner=False):
 # This material depicts an unrelated video call, not a suspect, victim, or actual incident.
 if theme==0:
  if t>.14:clear_tag(im,'ILLUSTRATIVE CALL  /  NOT CASE FOOTAGE')
  return im
 if theme==1:
  # Pan right as the scale tightens; the desk and screen support the cut.
  u=e(t/.38);im=view(im,.18+.12*u,(.54+.10*u,.59))
  clear_tag(im,'ILLUSTRATIVE CALL  /  NOT CASE FOOTAGE')
  return im
 # During the fraud reveal, the same shot returns as a screen detail, without a person's likeness.
 h=view(im.crop((411,739,1560,1051)),.0,(.59,.49))
 clear_tag(h,'RETURN TO ILLUSTRATION  /  NOT CASE FOOTAGE')
 return h
def confpaper(im,t):
 # Thin self-authored type is laid in the notebook's local direction.
 im=view(im,.12+.17*e(t/.42),(.57,.74))
 p=Image.new('RGBA',(980,235));q=d(p)
 q.polygon([(8,35),(964,3),(975,184),(6,214)],fill=rgba((250,211,167),222))
 tx(p,(51,31),'CONFIDENTIAL REQUEST',83,navy,'SemiBold',882)
 tx(p,(56,139),'ILLUSTRATIVE CONTEXT',33,navy,'Medium')
 composite(im,p,[(375,742),(1600,646),(1687,929),(421,1059)])
 return im
def compare(t):
 # Same frame and ruler; reveals in order on “looks right”, “sounds right”, then decision.
 im=light_back(W,H,(83,107,166),lilac,(.29,.21))
 left=[(144,260),(740,211),(758,697),(160,779)]
 right=[(1050,221),(1753,264),(1690,765),(1022,706)]
 for pts in [left,right]:
  shape(im,[(x+12,y+19) for x,y in pts],navy,169)
  shape(im,pts,(21,46,87),228);line(im,pts+[pts[0]],ice,2,136)
 tx(im,(128,87),'IT LOOKED AND SOUNDED RIGHT',62,cream)
 tx(im,(126,163),'WHY THE REQUEST SEEMED CREDIBLE',34,ice,'Medium')
 # Identity is a neutral outline; never imitates the actual executive.
 if t>.14:
  x,y=431,426
  d(im).ellipse((x-75,y-75,x+75,y+75),fill=rgba(ice,243))
  shape(im,[(x-143,y+174),(x-135,y+109),(x-58,y+81),(x+57,y+81),(x+141,y+112),(x+143,y+175)],ice)
  tx(im,(193,642),'FAMILIAR FACE',53,cream)
 if t>.94:
  for k,h in enumerate([20,54,93,119,145,98,63,38,61,83,53,24]):
   x=1142+k*38;y=474
   v=e((t-.97-k*.018)/.21)
   line(im,[(x,y-v*h*.49),(x,y+v*h*.49)],lime,8,243)
  tx(im,(1103,641),'FAMILIAR VOICE',53,cream)
 if t>2.02:
  p=[(760,702),(918,747),(931,785),(950,840)]
  q=[(1017,697),(1022,756),(952,777),(950,840)]
  u=e((t-2.02)/.51)
  for z in [p,q]:line(im,pathcv(z,u),amber,4)
  if u>.95:tx(im,(950,899),'ONE TRUSTED REQUEST',53,cream,'SemiBold',1120,'mm')
 return im
def ticket_scene(t):
 # Orthographic perspective bridge from keyboard geometry; use one count scale for all fifteen.
 im=light_back(W,H,(33,38,109),(136,117,220),(.57,.17))
 tx(im,(116,125),'15 REPORTED TRANSFERS',82,cream)
 tx(im,(120,241),'EACH NOTCH COUNTS ONE TRANSFER, NOT ITS VALUE',32,ice,'Medium')
 d0=d(im)
 for row in range(3):
  B=397+133*row
  q=[(108,B-22),(1037,B-41),(1115,B+72),(171,B+96)]
  shape(im,[(x,y+12) for x,y in q],(8,12,43),192);shape(im,q,(220,205,238),247)
  line(im,[q[0],q[1]],cream,1,175)
  for col in range(5):
   k=row*5+col;x=198+171*col+20*row;y=B+30
   r=e((t-.03-k*.042)/.13);c=m((113,111,169),cobalt,r)
   d0.rounded_rectangle((x,y-19,x+108,y+34),radius=11,fill=rgba(c,246))
   if r>.09:
    # Contact light comes from the newly counted notch and is contained on that lip.
    line(im,[(x+14,y+16),(x+14+76*r,y+16)],lime,3,179*r)
  if t>.18+row*.27:tx(im,(1160,B-18),f'{5*(row+1):02d}',39,lime,'Medium')
 if t>1.55:
  tx(im,(1235,297),'TOTAL LOSS',40,ice,'Medium')
  tx(im,(1221,407),'≈ HK$200M',113,cream,'SemiBold',625)
 if t>4.48:
  tx(im,(1237,625),'SAME LOSS IN US DOLLARS',37,lime,'Medium',610)
  tx(im,(1225,730),'≈ US$25M',107,cream,'SemiBold',625)
 tx(im,(1243,965),'APPROXIMATE  /  HONG KONG',31,ice,'Medium',614)
 return im
def source_scene(t):
 # Typography is an explicitly marked excerpt, not a fabricated government page.
 scale=.045*e((t-.05)/.40);im=light_back(W,H,(34,75,97),(110,166,171),(.39,.20));p=matte(1502,743,cream).copy()
 tx(p,(83,68),'HONG KONG GOVERNMENT',47,navy,'Medium')
 tx(p,(85,134),'LEGISLATIVE COUNCIL REPLY  /  26 JUNE 2024',31,teal,'Medium')
 line(p,[(89,206),(1410,206)],m(navy,cream,.44),2)
 if t>.61:
  r=e((t-.61)/.36);d(p).rounded_rectangle((78,270,82+490*r,362),radius=7,fill=rgba(amber,196))
 tx(p,(86,273),'Police believed',68,navy)
 tx(p,(85,405),'“pre-recorded video conference”',71,cobalt,'SemiBold',1320)
 tx(p,(90,638),'EDITORIAL SOURCE EXCERPT',31,navy,'Medium')
 q=[(218-62*scale,146-70*scale),(1724+155*scale,202-82*scale),(1633+141*scale,932+99*scale),(133-70*scale,844+128*scale)]
 shape(im,[(x+18,y+28) for x,y in q],navy,157);composite(im,p,q)
 return im
def stream_scene(t):
 # Geometry, light and the two different stop times convey a distinction, not a tutorial.
 im=light_back(W,H,(21,71,79),(116,168,158),(.67,.27))
 tx(im,(114,110),'ONE RECORDING VS. AN ONGOING CONVERSATION',59,cream,'SemiBold',1680)
 cells=[(486,'PRE-RECORDED CLIP',ice,1129),(749,'SOFTWARE CONVERSATION',lime,1692)]
 for y,name,col,last in cells:
  tx(im,(119,y-107),name,44,cream)
  q=[(118,y-24),(1715,y-37),(1734,y+86),(120,y+107)]
  shape(im,[(x+8,j+12) for x,j in q],navy,227);shape(im,q,(22,49,68),255)
  line(im,[q[0],q[1]],ice,2,115)
  if y==486:
   p=e((t-.35)/1.02);cx=131+(last-131)*p
   line(im,[(132,y+21),(cx,y+21)],ice,11)
   if p>.97:
    line(im,[(last,y-3),(last,y+58)],cream,4);tx(im,(last+29,y-8),'ENDS',35,cream,'Medium')
  else:
   xx=127+e((t-.37)/3.03)*(last-127)
   for k,x in enumerate((139,462,786,1113,1440)):
    end=min(xx,x+241)
    if x<end:line(im,[(x,y+24),(end,y+24)],col,12)
   if t>3.32:tx(im,(1434,y+56),'CAN CONTINUE',32,lime,'Medium')
 tx(im,(120,989),'ILLUSTRATIVE DURATION, NOT A RECORD OF THE INCIDENT',28,ice,'Medium')
 return im
def draw(s,j,im=None,left=None):
 start,stop,kind,tag,media,off,note=s;t=j/F
 if im is None and kind=='still' and media and media.endswith(('.mp4','.webm')):
  im=point(media,off).copy()
 elif im is None and kind=='still' and media:im=view(still(media),.021,(.5,.51))
 if tag=='open':return call_crops(im,t,0)
 if tag=='context':return call_crops(im,t,1)
 if tag=='request':
  im=view(im,.23+.24*e(t/.40),(.63,.91))
  clear_tag(im,'ILLUSTRATIVE CONTEXT');return im
 if tag=='compare':return compare(t)
 if tag=='act':
  im=view(im,.23+.24*e(t/.68),(.44,.80));clear_tag(im,'ILLUSTRATION',106,969);return im
 if tag=='sequence':return ticket_scene(t)
 if tag=='reprise':return call_crops(im,t,2)
 if tag=='harbor':
  # The first short pan is a deliberate directional cut; do not smear image detail.
  im=view(im,.083*(1-e(t/.32)),(.88-.44*e(t/.43),.5))
  if t<.24:
   # Crisp occlusion from the preceding device detail; the horizon is revealed by the departing edge.
   prev=call_crops(point('call-new.mp4',1.20),0,2)
   mask=Image.new('L',(W,H));x=round(W-(W+290)*e(t/.24))
   ImageDraw.Draw(mask).polygon([(0,0),(x,0),(x+270,H),(0,H)],fill=255)
   im=Image.composite(prev,im,mask)
  if t>.44:lineproof(im,'HONG KONG',sub='2024  /  CASE LOCATION')
  return im
 if tag=='project':
  if t<2.12:
   lineproof(im,'ARUP',sub='SYDNEY OPERA HOUSE  /  NOT THE INCIDENT SITE')
  else:
   im=view(im,.085*e((t-2.05)/.51),(.50,.35))
   lineproof(im,'SYDNEY OPERA HOUSE',sub='ARUP PROJECT  /  NOT THE INCIDENT SITE')
  return im
 if tag=='memory':
  im=view(im,.29,(.43,.88));clear_tag(im,'ILLUSTRATIVE FOOTAGE');return im
 if tag=='city':
  if t>.33:clear_tag(im,'HONG KONG  /  CONTEXT FOOTAGE')
  return im
 if tag=='excerpt':return source_scene(t)
 if tag=='length':return stream_scene(t)
 if tag=='office':
  im=view(im,.46,(.57,.96));clear_tag(im,'ILLUSTRATIVE FOOTAGE');return im
 if tag=='origin':
  # Use an authentic geography photo, not an anonymous financial building passed off as evidence.
  im=view(im,.08*e(t/.68),(.62,.54));clear_tag(im,'SEOUL  /  GEOGRAPHIC CONTEXT')
  return im
 if tag=='data':
  if t>.79:lineproof(im,'DATA STOLEN',sub='SOUTH KOREA')
  return im
 if tag=='two':
  primary=left.copy()
  crop=im.crop((15,263,1800,1020))
  if t<.58:
   # The second story begins as an inset on the relevant narration, then takes its own half.
   q=ImageOps.fit(crop,(527,301),R.BICUBIC,centering=(.41,.63))
   x=1180+round(75*(1-e(t/.24)));y=535
   shape(primary,[(x+8,y+12),(x+544,y+12),(x+544,y+321),(x+8,y+321)],navy,204)
   primary.alpha_composite(q,(x,y))
   clear_tag(primary,'HONG KONG  /  ILLUSTRATION',x+21,y+252,21)
   lineproof(primary,'DATA STOLEN',sub='SOUTH KOREA')
   return primary
  left=ImageOps.fit(left,(960,H),R.BICUBIC,centering=(.45,.54))
  right=ImageOps.fit(crop,(960,H),R.BICUBIC,centering=(.37,.60))
  im=Image.new('RGBA',(W,H));im.alpha_composite(left,(0,0));im.alpha_composite(right,(960,0))
  p=Image.new('RGBA',(W,250),navy+(194,));im.alpha_composite(p,(0,830))
  line(im,[(960,0),(960,1080)],cream,3,226)
  tx(im,(94,861),'DATA STOLEN',73,cream,limit=790)
  tx(im,(100,965),'SOUTH KOREA',37,ice,'Medium')
  tx(im,(1064,861),'PAYMENT SENT',73,cream,limit=790)
  tx(im,(1070,965),'HONG KONG  /  ILLUSTRATION',33,lime,'Medium',815)
  return im
 return im
def proof_frames(destination):
 od=Path(destination);od.mkdir(exist_ok=True,parents=True)
 for i,s in enumerate(scenes):
  n=round(s[1]*F)-round(s[0]*F)
  for name,j in [('before',0),('action',min(n-1,round(n*.49))),('held',min(n-1,round(n*.90)))]:
   bg=next(videos(s,j,j)) if s[2]=='live' else None
   le=point('px-17855968.mp4',7.08+j/F).copy() if s[3]=='two' else None
   draw(s,j,bg,le).resize((640,360),R.LANCZOS).convert('RGB').save(od/f'{i:02d}-{name}.jpg',quality=92)
def render(a,b,destination):
 dest=Path(destination);dest.parent.mkdir(exist_ok=True,parents=True);n=b-a+1
 pargs=['ffmpeg','-nostdin','-v','error','-y','-threads','2','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-frames:v',str(n),'-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-profile:v','high','-pix_fmt','yuv420p','-bf','0','-movflags','+faststart',str(dest)]
 p=subprocess.Popen(pargs,stdin=subprocess.PIPE);count=0
 for s in scenes:
  start=round(s[0]*F);stop=round(s[1]*F);first=max(start,a);end=min(stop-1,b)
  if end<first:continue
  src=videos(s,first-start,end-start) if s[2]=='live' else None
  left=read_video('px-17855968.mp4',7.08+(first-start)/F,end-first+1) if s[3]=='two' else None
  for fr in range(first,end+1):
   bg=next(src) if src else None;le=next(left) if left else None
   p.stdin.write(draw(s,fr-start,bg,le).convert('RGB').tobytes());count+=1
  if src:src.close()
  if left:left.close()
 p.stdin.close();assert count==n,(count,n)
 assert p.wait()==0
if __name__=='__main__':
 if sys.argv[2]=='proof':proof_frames(sys.argv[3])
 else:render(int(sys.argv[3]),int(sys.argv[4]),sys.argv[5])
