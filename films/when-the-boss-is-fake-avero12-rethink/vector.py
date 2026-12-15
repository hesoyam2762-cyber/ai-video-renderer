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
def bloom(im,x,y,r,c,p=.6):
 if p<=.01:return
 r=max(4,round(r));z=Image.new('RGBA',(4*r,4*r));d(z).ellipse((r,r,3*r,3*r),fill=rgba(c,min(255,p*220)));im.alpha_composite(z.filter(ImageFilter.GaussianBlur(r*.50)),(round(x)-2*r,round(y)-2*r))
def glint(im,p,progress,c=amber,r=16):
 q=pathcv(p,progress)
 if progress<.015:return
 line(im,q,c,2,146)
 x,y=q[-1];bloom(im,x,y,r,c,.83);ellipse(im,x,y,4,cream)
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
def clip_for(s,j,n,thumb=False):
 name,offset=s[4],s[5];sec=offset+j/F
 if s[1] in (2.7,11.98) and not thumb:pass
 vf='fps=30,scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080'
 return subprocess.Popen(['ffmpeg','-nostdin','-v','error','-threads','2','-filter_threads','2','-ss',str(sec),'-i',str(A/name),'-vf',vf,'-frames:v',str(n),'-an','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
@lru_cache(maxsize=4)
def point_still(filename,offset):
 p=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-ss',str(offset),'-i',str(A/filename),'-vf','scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'])
 return Image.frombytes('RGB',(W,H),p).convert('RGBA')
def clipread(p):
 v=p.stdout.read(W*H*3)
 if len(v)!=W*H*3:raise IOError('source ended')
 return Image.frombytes('RGB',(W,H),v).convert('RGBA')
def label(im,s,xy=(105,966),ink=cream):
 x,y=xy
 d(im).rounded_rectangle((x-11,y-6,x+font(26,'Medium').getlength(s)+16,y+39),radius=6,fill=rgba(navy,216))
 tx(im,(x,y),s,26,ink,'Medium')
def darkspot(im,x,y,w,h,opacity=120,c=navy):
 p=Image.new('RGBA',(W,H));d(p).ellipse((x-w,y-h,x+w,y+h),fill=rgba(c,opacity));im.alpha_composite(p.filter(ImageFilter.GaussianBlur(57)))
def plate_rect(im,box,sprite_color,direction=0):
 x,y,x2,y2=box
 cov=matte(round(x2-x),round(y2-y),sprite_color)
 im.alpha_composite(cov,(round(x),round(y)))
def silhouette(im,x,y,scale,c,edge,circle=.6):
 p=d(im);r=28*scale
 p.ellipse((x-r,y-r,x+r,y+r),fill=rgba(c,228),outline=rgba(edge,132),width=max(1,int(scale)))
 q=[(x-60*scale,y+77*scale),(x-60*scale,y+55*scale),(x-31*scale,y+39*scale),(x+31*scale,y+39*scale),(x+60*scale,y+55*scale),(x+60*scale,y+77*scale)]
 p.polygon(q,fill=rgba(c,214));line(im,q[:4],edge,1,152)
def mask(img,poly,radius=18,amt=29):
 ma=Image.new('L',(W,H));ImageDraw.Draw(ma).polygon(poly,fill=255)
 return Image.composite(img.filter(ImageFilter.GaussianBlur(amt)), img, ma.filter(ImageFilter.GaussianBlur(radius)))
def focus(img,x,y,strength=95,sx=540,sy=175):
 # Mild local contrast where legibility needs it, never a generic aura or solid overlay.
 c=Image.new('RGBA',(W,H));d(c).ellipse((x-sx,y-sy,x+sx,y+sy),fill=rgba(navy,strength))
 img.alpha_composite(c.filter(ImageFilter.GaussianBlur(72)))
def caption(img,s,p=(92,962),col=cream,light=False):
 x,y=p
 if not light:focus(img,x+190,y+18,100,390,98)
 tx(img,p,s,29,col,'Medium')
def crop_human(img,tag):
 f={'start':(.00,.22,.93,.97),'request':(.09,.40,.91,.965),'act':(.03,.44,.98,.89),'reality':(.03,.49,.93,.995),'contrast':(.01,.38,.98,.99)}
 a,b,c,g=f[tag];box=(round(W*a),round(H*b),round(W*c),round(H*g))
 return cropbg(img.crop(box),.0, (.5,.61))
@lru_cache(maxsize=7)
def field(name):
 if name=='trust':return grad(W,H,[(0,(233,222,195)),(.55,(245,236,216)),(1,(164,201,187))],lit=(.15,.19,.5,.5,(253,249,233),.47),noise=1.65)
 if name=='transfer':return grad(W,H,[(0,(10,31,53)),(.6,(30,73,91)),(1,(63,105,109))],lit=(.78,.74,.58,.63,(132,182,154),.31),noise=1.6)
 if name=='time':return grad(W,H,[(0,(16,32,63)),(.53,(47,59,114)),(1,(58,74,114))],lit=(.27,.1,.76,.35,(156,154,215),.20),noise=1.17)
 return grad(W,H,[(0,(18,43,59)),(1,(78,114,117))],noise=1.)
def shadow_rect(im,pts):
 ma=Image.new('RGBA',(W,H));d(ma).polygon([(x+22,y+35) for x,y in pts],fill=(4,16,30,166))
 im.alpha_composite(ma.filter(ImageFilter.GaussianBlur(37)))
def half_sheet(im,asset,angle=0):
 q=[(147,154),(1735,215),(1641,909),(102,805)]
 shadow_rect(im,q);composite(im,asset,q)
def shape_im(p):
 # Authored image presence: a plane and an abstract silhouette, no real person's likeness.
 q=d(p)
 q.rounded_rectangle((47,36,255,190),radius=17,outline=rgba(teal),width=4)
 q.ellipse((118,63,179,125),fill=rgba(teal))
 q.rounded_rectangle((99,130,196,171),radius=15,fill=rgba(teal))
def shape_voice(p):
 # Same visual weight as image; rings encode sound as a modality, not speech synthesis.
 for radius in (36,60,85,110):
  d(p).arc((154-radius,110-radius,154+radius,110+radius),-42,42,fill=rgba(cobalt),width=4)
  d(p).arc((154-radius,110-radius,154+radius,110+radius),138,222,fill=rgba(cobalt),width=4)
 ellipse(p,154,110,7,cobalt)
def trust_model(t):
 im=field('trust').copy()
 tx(im,(135,106),'WHY IT SEEMED REAL',67,navy)
 tx(im,(138,203),'ILLUSTRATION  /  PERCEIVED SIGNALS',29,teal,'Medium')
 for y,c,s,fn in [(358,teal,'FAMILIAR FACE',shape_im),(689,cobalt,'FAMILIAR VOICE',shape_voice)]:
  paper=Image.new('RGBA',(320,220));fn(paper);im.alpha_composite(paper,(161,y-84))
  tx(im,(457,y-36),s,63,navy,'SemiBold',545)
 y1=389;y2=727;f=e((t-.24)/.76)
 for q in [[(939,y1),(1118,y1),(1050,552),(1351,552)],[(939,y2),(1118,y2),(1050,552),(1351,552)]]:
  if f>0:line(im,pathcv(q,f),teal,5)
 # The two visually separate cues feed one decision, not an authentication procedure.
 if t>.7:
  d(im).rounded_rectangle((1375,450,1796,654),radius=26,fill=rgba((17,62,70),249))
  tx(im,(1585,523),'REQUEST',58,cream,'SemiBold',378,'mm')
  tx(im,(1585,592),'SEEMED REAL',39,ice,'Medium',382,'mm')
 tx(im,(133,950),'LOOKING REAL IS NOT THE SAME AS BEING REAL.',37,navy,'Medium')
 return im
def ledger(t):
 im=field('transfer').copy()
 # One surface and one count remain fixed. Currency appears as two views of the same total.
 p=matte(1560,740,(236,229,199)).copy()
 tx(p,(92,60),'15 REPORTED TRANSFERS',67,navy)
 line(p,[(96,154),(1440,154)],m(navy,cream,.52),2)
 for j in range(15):
  r,k=divmod(j,5);x=112+k*83;y=245+r*94
  n=max(0,min(15,int(e((t+.035)/.96)*15.9)))
  # Single short stroke per transfer. No relative sizes are asserted.
  if j<n:
   line(p,[(x,y+34),(x+31,y)],teal,7)
  else:line(p,[(x,y+34),(x+31,y)],m(navy,cream,.21),2)
 for r in range(3):line(p,[(90,306+94*r),(523,306+94*r)],m(navy,cream,.38),1)
 tx(p,(91,569),'1 MARK = 1 TRANSFER',34,navy,'Medium')
 tx(p,(91,625),'COUNT, NOT VALUES',34,teal,'Medium')
 line(p,[(627,198),(627,661)],m(navy,cream,.49),2)
 if t>=1.55:
  tx(p,(699,210),'TOTAL REPORTED LOSS',41,navy,'Medium')
  tx(p,(686,282),'≈ HK$200M',131,navy,'SemiBold',810)
 if t>=4.51:
  tx(p,(703,459),'SAME LOSS, IN US DOLLARS',37,teal,'Medium')
  tx(p,(691,523),'≈ US$25M',101,cobalt,'SemiBold',805)
 tx(p,(704,663),'HONG KONG  /  FIGURES ARE APPROXIMATE',29,navy,'Medium')
 q=[(170,137),(1758,202),(1699,943),(93,825)]
 shadow_rect(im,q);composite(im,p,q)
 return im
def govt(t):
 im=field('quote').copy();p=matte(1480,750,cream).copy()
 tx(p,(94,68),'HONG KONG GOVERNMENT',47,navy,'Medium')
 tx(p,(95,135),'LEGISLATIVE COUNCIL REPLY  /  26 JUNE 2024',31,teal,'Medium')
 line(p,[(95,204),(1391,204)],m(navy,cream,.55),2)
 if t>=.64:
  # One held highlight marks the uncertainty cue and nothing else.
  fx=Image.new('RGBA',p.size);d(fx).rounded_rectangle((89,284,565,370),radius=7,fill=rgba(amber,181));p.alpha_composite(fx)
 tx(p,(95,292),'Police believed',70,navy)
 tx(p,(97,413),'“pre-recorded video conference”',74,cobalt,limit=1310)
 tx(p,(98,651),'EDITORIAL SOURCE EXCERPT',31,navy,'Medium')
 q=[(192,134),(1729,198),(1650,954),(121,872)]
 shadow_rect(im,q);composite(im,p,q);return im
def duration_diagram(t):
 im=field('time').copy()
 tx(im,(101,100),'A CLIP ENDS. A CONVERSATION CAN GO ON.',66,cream,'SemiBold',1650)
 tx(im,(107,220),'ILLUSTRATION  /  DURATION, NOT ATTACK STEPS',30,ice,'Medium')
 coords=[(452,'PRE-RECORDED CLIP',ice,1137),(722,'SOFTWARE CONVERSATION',lime,1692)]
 for y,tag,color,xend in coords:
  tx(im,(109,y-100),tag,51,cream)
  line(im,[(110,y),(1693,y)],(77,102,148),2)
  for x in range(124,1720,126):line(im,[(x,y+11),(x,y+22)],(86,111,161),1)
  r=e((t-.42)/(.8 if y==452 else 2.92));tx0=round(113+(xend-113)*r)
  if y==452:
   d(im).rounded_rectangle((110,y-20,max(111,tx0),y+23),radius=13,fill=rgba(color))
   if t>1.18:
    line(im,[(1137,y-42),(1137,y+44)],cream,4);tx(im,(1183,y-22),'ENDS',40,ice,'Medium')
  else:
   # Three continuation beats selectively reveal the same length-independent capability.
   for j,a in enumerate((119,513,896,1250)):
    end=min(tx0,a+333)
    if end>a:d(im).rounded_rectangle((a,y-18,end,y+23),radius=13,fill=rgba(color))
   if t>3.1:tx(im,(1429,y+61),'CAN CONTINUE',34,lime,'Medium')
 return im
def anonymous(im,tag):
 # Keep people generic and show hand/device or desk; remove any incidental interface.
 im=crop_human(im,tag)
 if tag in ('request','contrast','reality'):
  im=mask(im,[(155,248),(684,112),(1243,136),(1436,560),(1042,788),(476,750)],26,21) if tag=='reality' else im
 return im
def draw(s,j,im=None):
 start,stop,kind,tag,media,off,note=s;t=j/F
 if im is None:
  if tag in ('disbelief','place'): im=point_still('hk.mp4',9.1).copy()
  elif kind=='still' and media and media.endswith(('.mp4','.webm')):im=point_still(media,off).copy()
  elif kind=='still' and media:im=cropbg(still(media),.029,(.54,.56))
  else:im=None
 if tag in ('request','act','reality'):
  im=anonymous(im,tag)
 if tag=='start':
  # This is real stock video of a call, not the call in the case. Protect both actors from identification.
  im=mask(im,[(0,0),(710,0),(676,492),(399,728),(0,758)],43,41)
  im=mask(im,[(990,334),(1137,340),(1131,578),(978,557)],19,34)
  caption(im,'ILLUSTRATION  /  NOT THE ACTUAL CALL',(99,965))
 elif tag=='listening':
  caption(im,'ILLUSTRATION',(104,956))
 elif tag=='request':
  caption(im,'ILLUSTRATION',(104,956))
 elif tag=='act':
  im=mask(im,[(0,542),(870,148),(1575,411),(1918,995),(0,1064)],27,38)
  caption(im,'ILLUSTRATION',(104,956))
 elif tag=='confidence':im=trust_model(t)
 elif tag=='ledger':im=ledger(t)
 elif tag in ('disbelief','place'):
  if tag=='place':
   focus(im,545,842,118,661,169);tx(im,(106,807),'HONG KONG',67,cream);tx(im,(109,912),'2024  /  CASE LOCATION',32,cream,'Medium')
 elif tag=='sydney2':
  focus(im,594,905,180,776,156)
  tx(im,(105,758),'ARUP',81,cream)
  tx(im,(109,881),'SYDNEY OPERA HOUSE  /  NOT THE INCIDENT SITE',37,cream,'Medium')
 elif tag=='city':
  if t>1.9:caption(im,'HONG KONG  /  CONTEXT FOOTAGE',(103,953))
 elif tag=='source':im=govt(t)
 elif tag=='time':im=duration_diagram(t)
 elif tag=='reality':caption(im,'ILLUSTRATION',(103,953))
 elif tag=='question':caption(im,'HONG KONG  /  CONTEXT FOOTAGE',(104,950))
 elif tag in ('data','contrast'):
  # Shared frame geometry: data outcome stays fixed when the second outcome enters.
  if tag=='data':
   if t>1.04:
    focus(im,511,890,173,650,160)
    tx(im,(99,789),'DATA STOLEN',96,cream)
    tx(im,(103,920),'SOUTH KOREA',40,ice,'Medium')
  else:
   left=point_still('px-17855968.mp4',5.38).copy()
   left=ImageOps.fit(left,(960,1080),R.BICUBIC,centering=(.46,.51))
   right=ImageOps.fit(im,(960,1080),R.BICUBIC,centering=(.13,.53))
   # Keep unverified phone screen details out; the act of holding it remains legible.
   right=right.filter(ImageFilter.GaussianBlur(3.8))
   im=Image.new('RGBA',(W,H))
   im.alpha_composite(left,(0,0));im.alpha_composite(right,(960,0))
   focus(im,459,896,194,595,220);focus(im,1439,896,194,595,222)
   line(im,[(960,0),(960,1080)],cream,3,226)
   tx(im,(83,777),'DATA STOLEN',75,cream,limit=840)
   tx(im,(89,904),'SOUTH KOREA',37,ice,'Medium')
   tx(im,(1042,777),'PAYMENT SENT',75,cream,limit=809)
   tx(im,(1046,904),'HONG KONG  /  ILLUSTRATION',34,lime,'Medium',812)
 return im
def work(args):
 mode=args[2]
 if mode=='proof':
  od=Path(args[3]); od.mkdir(exist_ok=True,parents=True)
  for idx,s in enumerate(scenes):
   n=round(s[1]*F)-round(s[0]*F)
   for label0,j in [('before',1),('action',min(n-1,round(n*.49))),('held',min(n-1,round(n*.89)))]:
    try:
     im=None
     if s[2]=='live':
      p=clip_for(s,j,1)
      try:im=clipread(p)
      finally:p.stdout.close();p.wait()
     draw(s,j,im).resize((640,360),R.LANCZOS).convert('RGB').save(od/f'{idx:02d}-{label0}.jpg',quality=92)
    except Exception as x: print(idx,s[3],label0,'FAILED',x,flush=True);raise
  return
 a,b=map(int,args[3:5]);dest=Path(args[5]);dest.parent.mkdir(exist_ok=True,parents=True)
 n=b-a+1
 args=['ffmpeg','-nostdin','-v','error','-y','-threads','2','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-frames:v',str(n),'-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-profile:v','high','-pix_fmt','yuv420p','-bf','0','-movflags','+faststart',str(dest)]
 p=subprocess.Popen(args,stdin=subprocess.PIPE)
 count=0
 for s in scenes:
  start=round(s[0]*F);stop=round(s[1]*F)
  first=max(start,a);end=min(stop-1,b)
  if end<first:continue
  if s[2]=='live':src=clip_for(s,first-start,end-first+1)
  else:src=None
  for fr in range(first,end+1):
   bg=clipread(src) if src else None
   p.stdin.write(draw(s,fr-start,bg).convert('RGB').tobytes());count+=1
  if src:src.stdout.close();assert src.wait()==0,s
 p.stdin.close();assert count==n,(count,n)
 assert p.wait()==0
if __name__=='__main__':work(sys.argv)
