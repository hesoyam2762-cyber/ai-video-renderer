from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageFont
import json,numpy as np,math,random,subprocess
P=Path('edit')
F='/usr/share/fonts/truetype/dejavu/'
def font(s,b=False):return ImageFont.truetype(F+('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf'),s)
def rgba(w,h):return Image.new('RGBA',(w,h))
def world(w,h,c1,c2):
 y,x=np.mgrid[0:h,0:w];r=np.clip(1-np.hypot((x-w*.46)/(w*.73),(y-h*.51)/(h*.87)),0,1)
 a=np.stack([m+(n-m)*r for m,n in zip(c1,c2)],axis=2).astype('uint8')
 return Image.fromarray(a,'RGB').convert('RGBA')
def sphere(s,variant):
 yy,xx=np.mgrid[0:s,0:s];x=(xx-s/2)/(s*.43);y=(yy-s/2)/(s*.43)
 q=x*x+y*y;z=np.sqrt(np.clip(1-q,0,1));L=np.clip(-x*.43-y*.44+z*.78,.045,1.)
 detail=np.sin(5.2*x+2.7*y+3*z)*np.cos(8*y-1.6*x+4*z)+.27*np.cos(17*x+12*y)
 if variant=='earth':
  c=np.where((detail>.27)[:,:,None],np.array((103,118,84)),np.array((37,103,156)))
  cloud=np.clip(np.sin(32*y+8*x+7*z)*np.cos(20*x-4*y)*.65-.36,0,1)
  c=c*(1-cloud[:,:,None])+cloud[:,:,None]*207
 else:
  c=np.array((202,111,66))+detail[:,:,None]*np.array((27,17,14))
 a=np.concatenate(((c*L[:,:,None]+8).clip(0,255),np.where(q<1,255,np.clip((1.012-q)/.012*190,0,255))[:,:,None]),axis=2).astype('uint8')
 return Image.fromarray(a,'RGBA')
def ly(k,*keys):return dict(image=k,keys=keys)
def wr(name,frames,layers):
 p=P/name;p.mkdir(exist_ok=True)
 (p/'scene.json').write_text(json.dumps({'frames':frames,'layers':layers},ensure_ascii=False))
radio=P/'radio'; a=world(1920,1080,(8,13,22),(22,38,62)); d=ImageDraw.Draw(a);rng=random.Random(9217)
for i in range(186):
 x,y=rng.randint(0,1919),rng.randint(0,1079);c=rng.randint(40,143);d.point((x,y),fill=(c,c,c+10))
d.text((105,96),'РАДИОСИГНАЛУ НУЖНО ВРЕМЯ',fill=(207,235,255),font=font(44,True))
d.text((105,988),'СХЕМА  /  РАССТОЯНИЕ И СКОРОСТЬ НЕ В МАСШТАБЕ',fill=(143,176,207),font=font(21))
d.text((315,758),'ЗЕМЛЯ',fill=(218,233,251),font=font(28,True))
d.text((1388,731),'МАРС',fill=(244,192,159),font=font(28,True))
a.save(radio/'stars.png')
sphere(620,'earth').save(radio/'earth.png');sphere(530,'mars').save(radio/'mars.png')
beam=rgba(920,290);d=ImageDraw.Draw(beam)
for x in range(0,900,31):
 y=180-73*math.sin(math.pi*x/900); d.rounded_rectangle((x,y,x+12,y+4),2,fill=(178,218,250,160))
beam.save(radio/'beam.png')
pulse=rgba(90,90);d=ImageDraw.Draw(pulse);d.ellipse((26,26,64,64),fill=(106,202,255,190));pulse=pulse.filter(ImageFilter.GaussianBlur(10));d=ImageDraw.Draw(pulse);d.ellipse((38,38,52,52),fill=(227,248,255,255));pulse.save(radio/'pulse.png')
wr('radio',195,[ly('stars.png',[0,960,540,1,0,1]),ly('earth.png',[0,381,550,.68,0,1],[194,371,550,.68,-3,1]),ly('mars.png',[0,1437,544,.55,0,1],[194,1444,545,.56,4,1]),ly('beam.png',[0,915,475,.94,0,.7]),ly('pulse.png',[0,549,495,1,0,0],[24,555,495,1,0,1],[79,798,424,1,0,1],[132,1022,427,1,0,1],[187,1319,497,1,0,1],[194,1335,500,1,0,.6])])
p=P/'stereo';w,h=870,480
base=world(1920,1080,(10,21,29),(24,49,59));d=ImageDraw.Draw(base)
d.text((95,74),'ОДИН КАМЕНЬ, ДВА РАКУРСА',font=font(47,True),fill=(236,247,247))
for j,x in enumerate((100,1000)):
 d.rounded_rectangle((x-10,258,x+820,809),25,fill=(10,20,27),outline=(67,111,119),width=3)
 d.text((x+15,815),('ЛЕВАЯ КАМЕРА','ПРАВАЯ КАМЕРА')[j],font=font(25,True),fill=(218,237,236))
d.text((95,984),'СХЕМА  /  СТЕРЕОЗРЕНИЕ',font=font(20),fill=(140,173,179));base.save(p/'base.png')
for i,name in enumerate(('left','right')):
 a=world(w,h,(58,42,37),(170,111,73));d=ImageDraw.Draw(a);rng=random.Random(592)
 d.polygon([(0,166),(140,156),(220,135),(320,149),(510,170),(700,152),(870,169),(870,480),(0,480)],fill=(152,102,65))
 for j in range(1250):
  x=rng.randint(0,w);y=rng.randint(168,h);z=rng.randint(1,6);g=rng.randint(70,157);d.ellipse((x,y,x+z,y+2),fill=(g,int(g*.68),int(g*.50)))
 k=357+96*i; f=[(k-90,392),(k-63,335),(k-8,292),(k+63,305),(k+105,358),(k+119,401),(k+28,431),(k-48,422)]
 d.polygon(f,fill=(73,48,42));d.polygon(f[1:5]+[(k+12,360),(k-31,391)],fill=(197,148,105));d.polygon(f[3:7]+[(k+12,360)],fill=(122,81,62));a.save(p/f'{name}.png')
 c=rgba(320,270);j=ImageDraw.Draw(c);j.rounded_rectangle((65,61,270,218),19,outline=(113,244,227),width=5);j.line((168,24,168,250),fill=(89,236,215,160),width=2);c.save(p/f'{name}-mark.png')
wr('stereo',272,[ly('base.png',[0,960,540,1,0,1]),ly('left.png',[0,506,499,.92,0,0],[33,506,499,.92,0,1]),ly('right.png',[0,1406,499,.92,0,0],[40,1406,499,.92,0,0],[76,1406,499,.92,0,1]),ly('left-mark.png',[0,441,597,1,0,0],[96,441,597,1,0,0],[119,441,597,1,0,.94],[271,441,597,1,0,1]),ly('right-mark.png',[0,1433,597,1,0,0],[119,1433,597,1,0,0],[145,1433,597,1,0,.94],[271,1433,597,1,0,1])])
