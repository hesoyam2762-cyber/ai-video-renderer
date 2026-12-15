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
def quad_sort(pts):
 pts=np.asarray(pts,np.float32);c=pts.mean(axis=0);pts=pts[np.argsort(np.arctan2(pts[:,1]-c[1],pts[:,0]-c[0]))]
 return np.roll(pts,-int(np.argmin(np.sum(pts,axis=1))),axis=0).astype(np.float32)
def locate(bg,tag):
 f=np.asarray(bg.resize((960,540),R.BILINEAR).convert('RGB'));h=cv2.cvtColor(f,cv2.COLOR_RGB2HSV);b=h[:,:,2]
 allow=np.zeros((540,960),np.uint8)
 if tag=='call':allow[:367,95:605]=255; raw=(b>151)&((h[:,:,1]<87)|((h[:,:,0]>=72)&(h[:,:,0]<=121)))
 else:allow[38:465,286:572]=255;raw=(b>188)&(h[:,:,1]<72)
 q=np.uint8(raw)*255
 core=cv2.bitwise_and(q,allow)
 z=cv2.morphologyEx(core,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
 cs=cv2.findContours(z,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0];assert cs,tag
 c=max(cs,key=cv2.contourArea)
 assert cv2.contourArea(c)>(18000 if tag=='call' else 12000),(tag,cv2.contourArea(c))
 hull=cv2.convexHull(c)
 for precision in [.012,.017,.024,.031,.047]:
  cut=cv2.approxPolyDP(hull,precision*cv2.arcLength(hull,True),True)
  if len(cut)==4:break
 else:cut=cv2.boxPoints(cv2.minAreaRect(c))
 quad=quad_sort(cut.reshape(4,2))*2.;mid=quad.mean(axis=0);quad=mid+(quad-mid)*.975
 # Local matte leaves bezel, foreground hand and reflections in native photography.
 mask=cv2.resize(cv2.GaussianBlur(core,(3,3),.65),(W,H),interpolation=cv2.INTER_LINEAR).astype('float32')/255
 return quad,mask
def paper_overlay(scene,im,t,g,inv=False):
 # A single glass plane aligns to the photographed desk geometry rather than a flat gray panel.
 if scene=='private':
  q=[(655,200),(1667,360),(1391,912),(397,703)]; x=92;y=132
  p=matte(1050,639,cream).copy()
  tx(p,(94,83),'THE REQUEST',41,cobalt,'Medium')
  tx(p,(93,176),'CONFIDENTIAL',118,navy)
  tx(p,(100,377),'PAYMENT',77,navy)
  z=e((t-.17)/.62);k=128+int(z*315)
  fx=Image.new('RGBA',p.size);d(fx).polygon([(80,k),(1050,k-86),(1050,k+10),(80,k+96)],fill=rgba(coral,96));p.alpha_composite(fx)
  tx(p,(100,520),'ILLUSTRATIVE RECONSTRUCTION',28,navy,'Medium')
 elif scene=='hkd':
  q=[(950,208),(1766,440),(1470,972),(672,716)]
  p=matte(980,711,(221,232,218)).copy()
  tx(p,(81,86),'ABOUT',39,teal,'Medium')
  tx(p,(76,177),'HK$200M',143,navy)
  line(p,[(81,376),(80+740*e(t/.55),376)],teal,4)
  tx(p,(82,428),'REPORTED LOSS',48,navy,'Medium')
  tx(p,(85,624),'HONG KONG AUTHORITIES  /  2024',25,navy,'Medium')
 else:raise ValueError(scene)
 darkspot(im,1060,652,600,330,136,(25,20,60))
 composite(im,p,q)
def cblock(im,x,y,w,h,co,active,p):
 # Subtly scuffed front, a true top plane and cast shadow, with a consistent width for each transfer.
 z=25; a=im.copy() if False else None
 shade=Image.new('RGBA',(w+94,h+58));d(shade).polygon([(5,28),(w+80,37),(w+64,h+48),(18,h+45)],fill=(14,14,55,120))
 im.alpha_composite(shade.filter(ImageFilter.GaussianBlur(14)),(x+3,y+1))
 front=matte(w,h,co).copy(); im.alpha_composite(front,(x,y))
 d(im).polygon([(x,y),(x+z,y-z),(x+w+z,y-z),(x+w,y)],fill=rgba(m(co,cream,.45)))
 d(im).polygon([(x+w,y),(x+w+z,y-z),(x+w+z,y+h-z),(x+w,y+h)],fill=rgba(m(co,navy,.45)))
 if active:
  line(im,[(x+6,y+5),(x+w-7,y+5)],lime,2,210)
  bloom(im,x+w/2,y+h,24,lime,.55*p)
def screenframe(im,tag,t,pct):
 q,mask=locate(im,tag)
 if tag in TRACK: q=np.asarray(TRACK[tag][max(0,min(len(TRACK[tag])-1,round(t*30)))],np.float32)
 if tag=='call':
  canvas=grad(970,590,[(0,(32,58,98)),(.53,(23,51,89)),(1,(72,70,113))],lit=(.29,.19,.53,.78,(140,174,230),.18))
  v=e((t-.32)/.44)
  for k,(x,y) in enumerate([(136,186),(395,197),(661,196)]):
   if k==0 or pct>.14+k*.15:
    ink=[ice,lilac,(164,227,212)][k]
    d(canvas).rounded_rectangle((x-84,y-88,x+109,y+135),radius=13,fill=rgba(m(navy,ink,.23),218),outline=rgba(ink,120),width=2)
    silhouette(canvas,x+12,y+7,1.19,m(ink,navy,.35),ink)
  tx(canvas,(65,415),'ILLUSTRATION',39,ice,'Medium')
  if v>0:line(canvas,[(65,484),(65+735*v,484)],amber,3,179)
 else:
  canvas=grad(520,790,[(0,(13,42,76)),(.58,(48,72,145)),(1,(23,31,76))],lit=(.35,.2,.6,.5,lilac,.20))
  silhouette(canvas,260,235,2.25,m(ice,cobalt,.35),ice)
  p=[(65,480),(170,369),(269,579),(454,446)]
  glint(canvas,p,e((t-.29)/.74),ice,15)
  tx(canvas,(261,632),'IMAGE + VOICE',47,cream,'Medium',460,'mm')
 # Make a surface under the photographed bezel, preserving a narrow highlight and the matte.
 canvas.putalpha(Image.new('L',canvas.size,round(223*e((t-.02)/(.48 if tag=='call' else .30)))))
 composite(im,canvas,q,mask)
 if t>.35:
  # Source-local reflected light kept near the glass, not a screen-wide wash.
  lx,ly=q[2];bloom(im,lx,ly+5,35,ice,.14*math.sin(math.pi*e(t/1.82)))
def draw(s,j,im=None):
 start,stop,kind,tag,media,off,note=s;t=j/F;g=start+t;pct=hi(t/(stop-start))
 if im is None:
  if kind=='still' and media and media.endswith(('.mp4','.webm')):im=cropbg(point_still(media,off),.047*e(t/.65))
  elif kind=='still' and media and tag!='arup':
   im=cropbg(still(media),.04+.095*e(t/.67),(.46,.51))
  else:im=stage({'arup':3,'evidence':4,'count':0,'usd':2,'mirror':1,'fakes':3,'agents':2,'vault':4}.get(tag,4)).copy()
 if tag in ('call','truth'):
  if j>1:screenframe(im,tag,t,pct)
  if tag=='truth' and t>.9:label(im,'ILLUSTRATION',(124,946))
 elif tag=='colleagues':
  # Side crop anonymizes the stock actors. The photo inset is a parallel view of the same situation.
  blurred=im.filter(ImageFilter.GaussianBlur(27));ma=Image.new('L',(W,H));d(ma).ellipse((979,-80,1643,467),fill=226);im=Image.composite(blurred,im,ma.filter(ImageFilter.GaussianBlur(33)))
  if t>.58:
   a=e((t-.58)/.46);x=1399+155*(1-a)
   card=ImageOps.fit(still('card-laptop.jpg'),(365,214),R.LANCZOS).convert('RGBA')
   # This inset contains a stock card; leave no card numbers visible.
   card=card.filter(ImageFilter.GaussianBlur(19))
   c=Image.new('RGBA',card.size,(20,48,87,130));card.alpha_composite(c)
   silhouette(card,175,99,.95,ice,lilac)
   darkspot(im,x+150,252,239,149,108);im.alpha_composite(card,(round(x),126))
   line(im,[(x,115),(x+97,115)],lime,3)
   tx(im,(x,356),'ILLUSTRATION',27,cream,'Medium')
 elif tag=='private':paper_overlay(tag,im,t,g)
 elif tag=='hkd':
  # Currency arises on broad smoked glass, not a second floating paper label.
  plate=grad(1090,630,[(0,(19,58,77)),(.55,(24,95,101)),(1,(34,108,119))],lit=(.34,.19,.57,.45,ice,.17),noise=.77)
  plate.putalpha(Image.new('L',plate.size,229))
  d(plate).rectangle((17,20,1070,607),outline=rgba(ice,91),width=2)
  tx(plate,(88,72),'ABOUT',39,ice,'Medium')
  tx(plate,(73,178),'HK$200M',170,cream)
  t0=e((t-.30)/.54);glint(plate,[(85,419),(276,397),(740,391),(981,382)],t0,ice,16)
  tx(plate,(87,461),'REPORTED LOSS',48,cream)
  tx(plate,(91,541),'HONG KONG AUTHORITIES  /  2024',27,ice,'Medium')
  q=[(884,194),(1844,376),(1566,968),(614,776)]
  darkspot(im,1166,622,611,338,142)
  composite(im,plate,q)
 elif tag=='gesture':
  # Generic office activity, no retail transaction or real account shown.
  label(im,'ILLUSTRATION',(120,942))
  if t>.17:
   darkspot(im,396,782,527,169,114);tx(im,(112,734),'FUNDS SENT',81,cream)
 elif tag=='count':
  # Five across by three in depth; no amounts per transfer.
  n=max(0,min(15,int(e(t/.83)*16)))
  for k in range(15):
   row,col=divmod(k,5);w=127;h=91
   cblock(im,783+col*162-36*row,283+row*166,w,h,cobalt if k<n else (191,171,230),k<n,e(t/.3))
  if n>=14:tx(im,(109,328),'15',226,cream);tx(im,(112,617),'REPORTED TRANSFERS',40,cream,'Medium')
  else:tx(im,(115,622),'REPORTED TRANSFERS',40,cream,'Medium')
  tx(im,(116,971),'ONE MARK PER TRANSFER  /  NOT AMOUNTS',29,cream,'Medium')
 elif tag=='usd':
  # Typographic plane occludes behind a real shape in authored vector space; USD only approximates HKD.
  for k in reversed(range(5)):
   x=1180+46*k;y=232-37*k
   d(im).polygon([(x,y),(x+400,y+146),(x+400,y+557),(x,y+407)],fill=rgba(m(teal,navy,.14*k),205),outline=rgba(ice,156))
  tx(im,(108,165),'SAME REPORTED LOSS',47,ice,'Medium')
  tx(im,(98,348),'≈ US$25M',199,cream,limit=1310)
  tx(im,(111,684),'APPROXIMATE EQUIVALENT',37,ice,'Medium')
  if t>.55:glint(im,[(1397,738),(1445,805),(1588,841),(1652,902)],e((t-.45)/.7),ice,21)
 elif tag=='mirror':
  # Identical framing; changed material, not parallel labels over duplicate scenes.
  x=951;y=449; shift=e((t-.28)/.52)
  tx(im,(109,190),'FAMILIAR',178,lilac)
  slab=Image.new('RGBA',(920,660));sf=d(slab);sf.rounded_rectangle((94,48,828,560),radius=60,fill=(38,71,146,164),outline=rgba(ice,185),width=3)
  silhouette(slab,478,222,2.15,lilac,ice); silhouette(slab,507,238,2.15,m(ice,cobalt,.5),ice)
  composite(im,slab,[(682+80*shift,98),(1800,251),(1534,947),(494+88*shift,729)])
  if t>.8:tx(im,(131,635),'NOT WHO IT SEEMED',69,cream)
  tx(im,(110,962),'ILLUSTRATION  /  NO ACTUAL FACE',25,cream,'Medium')
 elif tag=='date':
  p=Image.new('RGBA',(700,260));tx(p,(9,3),'2024',194,cobalt)
  composite(im,p,[(105,137),(989,152),(960,427),(106,441)])
  label(im,'HONG KONG  /  CONTEXT FOOTAGE',(128,936))
 elif tag=='arup':
  f=still('arup.png').copy();f.thumbnail((820,254),R.LANCZOS)
  im=grad(W,H,[(0,(220,220,246)),(.7,(162,175,228)),(1,(109,122,209))],lit=(.73,.01,.59,.63,(250,237,228),.45),noise=1.0)
  shade=Image.new('RGBA',(W,H));d(shade).polygon([(1043,0),(1328,0),(1618,1080),(1338,1080)],fill=(44,59,160,79));im.alpha_composite(shade.filter(ImageFilter.GaussianBlur(33)))
  silver=matte(1930,140,(199,214,224));composite(im,silver,[(-356,871),(1830,668),(2070,920),(-220,1163)])
  im.alpha_composite(f,(177,329))
  line(im,[(184,692),(184+742*e(t/.62),692)],cobalt,5)
  tx(im,(183,758),'ENGINEERING FIRM',52,navy,'Medium')
  tx(im,(186,959),'EDITORIAL IDENTIFICATION',29,navy,'Medium')
 elif tag=='sydney':
  darkspot(im,285,884,390,167,96)
  tx(im,(98,811),'SYDNEY OPERA HOUSE',64,cream)
  tx(im,(104,898),'ARUP  /  STRUCTURAL ENGINEERING',37,cream,'Medium')
  tx(im,(106,952),'NOT THE INCIDENT SITE',32,cream,'Medium')
 elif tag=='fakes':
  tx(im,(110,94),'WHAT WAS FAKED?',53,navy,'Medium')
  # Material contrast: paper-projected silhouette, and locally illuminated wave on acetate.
  p=matte(680,565,(211,204,238)).copy();silhouette(p,351,231,2.1,cobalt,navy);tx(p,(55,460),'IMAGE',62,navy)
  darkspot(im,526,730,444,248,127);composite(im,p,[(93,286),(754,180),(864,751),(184,894)])
  q=Image.new('RGBA',(790,550));d(q).rounded_rectangle((8,6,786,542),radius=19,fill=(44,82,124,201),outline=rgba(ice,204),width=2)
  glint(q,[(85,300),(287,101),(430,421),(703,276)],e((t-.42)/.72),amber,19)
  tx(q,(96,398),'VOICE',74,cream)
  composite(im,q,[(811,281),(1618,185),(1787,764),(930,898)])
 elif tag=='hong':
  # Native location stays readable, one narrow word follows the harbor plane.
  p=Image.new('RGBA',(1080,330));tx(p,(44,61),'HONG KONG',142,cream,limit=990,a=244)
  x=100+55*e(t/.64);darkspot(im,x+300,780,560,130,79)
  composite(im,p,[(x,672),(x+1109,599),(x+1031,883),(x+4,1012)])
 elif tag=='evidence':
  darkspot(im,964,851,760,189,190)
  p=matte(1450,712,cream).copy();tx(p,(78,56),'HONG KONG GOVERNMENT',45,navy,'Medium')
  line(p,[(80,144),(1366,144)],m(navy,cream,.56),2)
  tx(p,(76,215),'Police believed it was a',64,navy,'Medium')
  # Short primary-source phrase; typography is a quotation, not an official page mockup.
  fx=Image.new('RGBA',p.size);z=e((t-.55)/.50);d(fx).polygon([(72,367),(72+1144*z,331),(72+1144*z,455),(72,491)],fill=(253,160,91,159));p.alpha_composite(fx)
  tx(p,(75,365),'“pre-recorded video conference”',71,cobalt,'SemiBold',1330)
  tx(p,(83,556),'EDITORIAL SOURCE EXCERPT',31,teal,'Medium')
  tx(p,(83,622),'LEGISLATIVE COUNCIL REPLY  /  26 JUNE 2024',38,navy,'Medium')
  dy=50*(1-e(t/.49));composite(im,p,[(277,163+dy),(1788,250+dy),(1624,930+dy),(119,814+dy)])
 elif tag=='infra':
  # Natural hardware is a metaphor only. Local ray stops at an anchored rim.
  label(im,'ILLUSTRATIVE HARDWARE',(93,961))
  if t>.28:
   u=e((t-.28)/.58);z=(1460+40*pct,456)
   glint(im,[(1120,620),(1160,533),(1290,475),z],u,amber,18)
   if t>1.1:tx(im,(104,230),'FROM ONE CLIP…',89,cream)
 elif tag=='agents':
  # An explanatory comparison, not steps or attack mechanics.
  p=matte(630,549,(202,230,220)).copy();silhouette(p,301,230,1.68,teal,ice);tx(p,(55,443),'RECORDED FACE',54,navy)
  composite(im,p,[(115,273),(750,213),(805,854),(170,920)])
  q=Image.new('RGBA',(856,693));d(q).rounded_rectangle((13,9,848,684),radius=26,fill=(10,56,72,224),outline=rgba(ice,185),width=3)
  steps=[[(107,225),(284,166),(551,351),(700,205)],[(107,297),(282,458),(543,210),(700,331)],[(107,386),(279,303),(560,518),(700,423)]]
  for k,ps in enumerate(steps):glint(q,ps,e((t-.54-.36*k)/(1.11+.18*k)),[ice,amber,lime][k],17)
  tx(q,(96,515),'ONGOING ACTIVITY',73,cream,limit=700);tx(q,(100,602),'A DIFFERENT KIND OF RISK',37,ice,'Medium')
  composite(im,q,[(924,199),(1744,242),(1834,914),(886,884)])
  tx(im,(104,81),'…TO SOFTWARE THAT KEEPS GOING',62,cream)
 elif tag=='vault':
  darkspot(im,1250,691,474,352,180)
  cx=1274;cy=533
  for ox,oy in ((32,55),(20,38),(11,19)):
   d(im).ellipse((cx-371+ox,cy-371+oy,cx+371+ox,cy+371+oy),fill=rgba(m(navy,cobalt,.07)),outline=rgba(m(navy,ice,.20)))
  for i,r in enumerate([371,326,282,230,192,147]):
   col=m((31,69,101),cream,.2-.023*i)
   d(im).ellipse((cx-r,cy-r,cx+r,cy+r),fill=rgba(m(navy,col,.39+.06*i)),outline=rgba(col,227),width=2+(i<2))
  for j in range(16):
   phi=j*(math.tau/16);x=cx+346*math.cos(phi);y=cy+346*math.sin(phi);ellipse(im,x,y,8,m(navy,ice,.46))
  phi=math.tau*(.075+.05*e(t/.92))
  for f in [0,math.tau/3,math.tau*2/3]:line(im,[(cx,cy),(cx+122*math.cos(phi+f),cy+122*math.sin(phi+f))],ice,9,215)
  ellipse(im,cx,cy,34,navy);bloom(im,cx,cy,33,ice,.45)
  tx(im,(111,183),'CRACKED',118,cream,limit=770)
  tx(im,(110,340),'THE VAULT?',117,cream,limit=780)
  if t>2.65:tx(im,(116,630),'THE EVIDENCE SAYS:',43,ice,'Medium')
  u=e((t-.45)/.85)
  if u>0:glint(im,[(1414,199),(1587,266),(1652,381),(1634,493)],u,amber,21)
 elif tag=='seoul':
  a=e((t-.08)/.56)
  layer=Image.new('RGBA',(W,H));p=d(layer);p.polygon([(0,670),(1004,704),(925,1080),(0,1080)],fill=(27,66,182,int(214*a)))
  im.alpha_composite(layer)
  if a>.32:
   tx(im,(123,739),'SEOUL',105,cream,a=int(a*255))
   if t>.63:tx(im,(127,873),'DATA STOLEN',52,lime,'Medium')
  if t<.24:
   z=1-e(t/.24); p=Image.new('RGBA',(W,H),(163,220,245,round(74*z)));im.alpha_composite(p)
 elif tag=='money':
  # Different layer geometry; no imitation bank interface or individual transaction fields.
  # Real hands only. Hide stock app text and let reflected light retain the original shape.
  ma=Image.new('L',(W,H));d(ma).polygon([(360,675),(725,195),(915,234),(595,717)],fill=255);im=Image.composite(im.filter(ImageFilter.GaussianBlur(23)),im,ma.filter(ImageFilter.GaussianBlur(29)))
  if t>.25:darkspot(im,1455,786,505,340,143);tx(im,(1054,696),'MONEY SENT',103,cream,limit=775)
  if t>1.25:tx(im,(1057,831),'PEOPLE BELIEVED THE REQUEST',41,ice,'Medium',737)
  label(im,'ILLUSTRATION  /  HONG KONG CASE',(1038,960))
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
