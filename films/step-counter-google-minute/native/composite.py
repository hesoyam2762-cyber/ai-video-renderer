from pathlib import Path
import math,json,io,bisect,subprocess
from PIL import Image,ImageOps,ImageEnhance,ImageFilter
from art import *
D=Path('native/inputs');st=json.load(open(D/'shot-plan.json'))['shots'];BYS={s['tag']:s for s in st}
PCTS=json.load(open(D/'asset-lock.json'));starts=[s['start'] for s in st]
ov={};effects=[]
for l in open(D/'overlay-project.tsv'):
 k,a,b,c,typ,n=l.rstrip().split('\t');ov[k]=(int(a),int(b),int(c),typ)
for l in open(D/'edit-effects.tsv'):
 t,k,z,m,u,v,n=l.rstrip().split('\t');m=int(m);effects.append((t,k,z,m-int(u),m,m+int(v)))
class Cut:
 def __init__(self):self.st={};self.r={};self.last=None
 def close(self):
  for p,_,_ in self.r.values():
   if p.poll() is None:p.terminate()
   p.stdout.close()
   try:p.wait(2)
   except subprocess.TimeoutExpired:p.kill();p.wait()
  self.r.clear()
 def pic(self,k):
  s=BYS[k]
  if k not in self.st:
   q=Image.open('input/still/'+k+'.jpg').convert('RGB')
   pos={'pocket':(.5,.57),'board':(.50,.53),'signal':(.5,.48),'door':(.57,.60),'phone':(.5,.50),'test':(.53,.57)}[k]
   sz=(W,H)
   q=ImageOps.fit(q,sz,Image.Resampling.LANCZOS,centering=pos)
   q=ImageEnhance.Color(q).enhance(.79 if k in ('door','board') else .88)
   self.st[k]=q
  return self.st[k]
 def live(self,k,f):
  s=BYS[k];idx=f-s['start'];idx=min(s['end']-s['start']-1,max(0,idx))
  if k in self.r and self.r[k][2] and self.r[k][2][0]==idx:return self.r[k][2][1]
  proc,state,c=self.r.get(k,(None,-999,None))
  if proc is None or idx<state or idx-state>30:
   if proc:
    proc.terminate();proc.stdout.close();proc.wait()
   if k=='chair':scale='scale=1920:1080:force_original_aspect_ratio=increase:force_divisible_by=2,crop=1920:1080:0:1782'
   else:scale='scale=1920:1080:force_original_aspect_ratio=increase:force_divisible_by=2,crop=1920:1080'
   vf=scale+',fps=30,setsar=1'
   proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-ss',f'{PCTS[k]+idx/30:.7f}','-threads','2','-i','input/video/'+k+'.mp4','-vf',vf,'-filter_threads','1','-an','-threads','1','-c:v','rawvideo','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL);state=idx
  while state<=idx:
   b=proc.stdout.read(W*H*3)
   if len(b)!=W*H*3:raise EOFError((k,idx,state,len(b)))
   state+=1
  im=Image.frombytes('RGB',(W,H),b)
  self.r[k]=(proc,state,(idx,im));return im
 def plate(self,k,f):
  s=BYS[k];a=s['start'];tag=k;f=max(a,min(s['end']-1,f))
  if s['kind']=='motion':return render(svg(motion(k,f,s)))
  im=(self.live(k,f) if s['kind']=='live' else self.pic(k)).copy()
  if k in ov:
   a,b,c,m=ov[k];p=easeat(f,a,b);e=easeat(f,a+4,a+17)
   if a<=f<c:
    v=''
    if m=='action':
     v=g(r(0,0,W,H,'url(#scrim)'),o=.69*p)+g(tx(111,389,'No signal.',144,P)+tx(115,539,'Still walking.',106,S,620),-40*(1-p),0,o=e)
     v+=g(ellipseRing(925+100*p,762,65+153*p),o=.77*(1-.58*p))
    elif m=='scale':
     v=g(ellipseRing(1015,474,115+275*p)+ellipseRing(1015,474,70),o=p)+g(tx(960,990,'In your pocket',61,P,650,'middle'),o=p)
    elif m=='hidden':
     v=g(ell(971,518,767,432,'url(#shadow)')+g(silicon(-80*p),967,551,.7),o=p)+tx(960,925,'Illustrative cutaway',48,P,620,'middle')
    elif m=='response':
     v=g(r(0,0,W,H,'url(#scrim)'),o=.46)+wave(585,1769,523,108*p,3.8,(f-a)*-.125,'url(#line)',18)+tx(121,960,'Illustrative signal',43,P)
    elif m=='trace':
     v=''.join(g(ellipseRing(x,750,31+29*p),o=e) for x in [516,932,1287])+g(tx(113,200,'A rhythm.',86,P),o=e)
    elif m=='compare':
     v=g(r(0,0,W,H,'url(#scrim)'),o=.66)+g(wave(244,642,652,22+26*p,1.8,p,B,14)+tx(245,547,'Not every movement',63,P),o=e)
    else:
     v=g(r(0,0,W,H,'url(#scrim)'),o=.75)+g(tx(154,340,'Try it.',136,P),o=e)
     for j in range(5):v+=capsule(166+j*84,558,63,31,T if p*5>=j+1 else L)
     if p>.95:v+=tx(160,733,'50 steps · 50 shuffles',68,P)
    if v:
     z=render(svg(v),W,H,alpha=True);im.paste(z,(0,0),z)
  if k in ('sofa','gesture','slow','signal','board') and f-a<1:pass
  if k in ('sofa','gesture','slow','board'):
   z=render(svg(r(W-380,H-118,305,68,D,rx=34)+tx(W-226,H-74,'Illustration',38,P,570,'middle')),W,H,alpha=True);im.paste(z,(0,0),z)
  return im
 def get(self,f):
  k=st[bisect.bisect_right(starts,f)-1]['tag']
  for t,a,b,l,m,h in effects:
   if not l<=f<h:continue
   p=easeat(f,l,h-1)
   if b!='-':
    one=self.plate(a,min(f,m-1));two=self.plate(b,max(f,m))
    if t=='whip':
     dx=round(W*p);out=Image.new('RGB',(W,H),D);out.paste(one,(dx,0));out.paste(two,(dx-W,0))
     return out.filter(ImageFilter.GaussianBlur(6*math.sin(math.pi*p)))
    if t=='graphic':body=path(f'M0 790 C500 772 710 {720-512*p} {W*p} {520-321*p}','#FFFFFF',2700*p)
    elif t=='object':body=path(f'M{-500+2600*p} -30 Q{-280+2700*p} 423 {-455+2550*p} 1100 H-2000 V-30Z','none',0,'white')
    else:body=ell(962,530,2200*p,1760*p,'white')
    mask=render(svg(body)).convert('L');out=Image.composite(two,one,mask)
    if t=='graphic':
     v=render(svg(path(f'M60 787 C448 750 850 {750-500*p} {1350*p} {572-118*p}',M,14)),W,H,alpha=True);out.paste(v,(0,0),v)
    return out
   if t=='freeze':return self.plate(k,m if f>=m else f)
   if t=='ramp':return self.plate(k,int(f+7*math.sin(math.pi*(f-l)/(h-l))))
   one=self.plate(k,f)
   if t=='zoom':
    z=1+.38*math.sin(math.pi*p);return one.transform((W,H),Image.Transform.AFFINE,(1/z,0,1000*(1-1/z),0,1/z,479*(1-1/z)),Image.Resampling.BICUBIC)
   if t=='light':
    v=render(svg(g(ell(490+950*p,420,254,51,'url(#halo)'),o=math.sin(math.pi*p))),W,H,alpha=True);one.paste(v,(0,0),v);return one
   if t=='split':
    out=Image.new('RGB',(W,H),P)
    for i,c in enumerate([M,L]):
     crop=self.pic(k).crop((460,149,1412,912)).resize((852,682),Image.Resampling.LANCZOS);out.paste(crop,(69+i*929,147))
    v=render(svg(capsule(171,756,455,98,M)+capsule(1100,756,455,98,L)+tx(398,819,'Walk',54,K,680,'middle')+tx(1327,819,'Shuffle',54,K,680,'middle')),W,H,alpha=True);out.paste(v,(0,0),v)
    return Image.blend(one,out,min(1,math.sin(math.pi*p)*2))
  return self.plate(k,f)
