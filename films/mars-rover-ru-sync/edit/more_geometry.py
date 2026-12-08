from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageFont
import json,numpy as np,random,math
P=Path('edit')
F='/usr/share/fonts/truetype/dejavu/'
def font(s,b=False):return ImageFont.truetype(F+('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf'),s)
def rgba(w,h):return Image.new('RGBA',(w,h))
def draw_map(n):
 rng=random.Random(n);W,H=1920,1080;y,x=np.mgrid[0:H,0:W]
 elev=np.exp(-((x-1350)/362)**2-((y-280)/430)**2)+.55*np.exp(-((x-300)/540)**2-((y-770)/420)**2)+np.sin(x/69+y/120)*.07
 contour=(np.abs(np.sin(elev*37))<.08)
 g=np.clip(elev/1.05,0,1)
 aa=np.stack((50+100*g+contour*35,34+70*g+contour*22,31+39*g+contour*14),axis=2).astype('uint8')
 a=Image.fromarray(aa,'RGB').convert('RGBA');d=ImageDraw.Draw(a)
 for i in range(2200):
  x=rng.randint(0,1919);y=rng.randint(0,1079);c=rng.randint(53,155)
  d.point((x,y),fill=(c,int(c*.73),int(c*.5)))
 return a
def ly(k,*keys):return dict(image=k,keys=keys)
def wr(name,frames,layers):
 p=P/name;p.mkdir(exist_ok=True)
 (p/'scene.json').write_text(json.dumps({'frames':frames,'layers':layers},ensure_ascii=False))
p=P/'width';a=draw_map(475);d=ImageDraw.Draw(a)
d.rounded_rectangle((62,54,1120,185),18,fill=(16,18,24,222))
d.text((96,72),'ЛИНИЯ НЕ ПОКАЗЫВАЕТ ШИРИНУ',font=font(43,True),fill=(255,228,195))
d.text((96,130),'Даже если центр проходит, колесо может задеть камень.',font=font(26),fill=(252,222,184))
d.text((87,1013),'СХЕМА  /  ВИД СВЕРХУ',font=font(19),fill=(235,204,174))
a.save(p/'surface.png')
band=rgba(1670,500);d=ImageDraw.Draw(band)
d.rounded_rectangle((34,134,1630,341),28,fill=(186,85,69,105),outline=(247,152,119,233),width=4)
for x in range(47,1615,45):d.line((x,237,x+24,237),fill=(245,224,193),width=4)
d.text((82,369),'Габарит всей машины',font=font(28,True),fill=(255,212,182));band.save(p/'width-band.png')
rock=rgba(300,290);d=ImageDraw.Draw(rock)
d.polygon([(34,196),(56,122),(103,61),(151,40),(223,82),(258,147),(239,210),(157,238),(83,229)],fill=(36,27,26))
d.polygon([(38,177),(65,107),(105,57),(150,40),(215,84),(199,138),(146,151),(104,190)],fill=(168,124,83))
d.polygon([(105,190),(145,151),(199,138),(215,84),(260,145),(229,202),(156,235)],fill=(99,69,63));rock.save(p/'rock.png')
cart=rgba(390,360);d=ImageDraw.Draw(cart)
d.rounded_rectangle((48,70,348,299),33,fill=(30,33,38),outline=(245,235,214),width=5)
for x in (24,303):
 for y in (58,254):d.rounded_rectangle((x,y,x+64,y+53),14,fill=(46,48,53),outline=(214,222,221),width=5)
d.rounded_rectangle((142,113,282,260),17,fill=(142,151,154))
d.line((129,184,333,184),fill=(255,237,192),width=7);cart.save(p/'cart.png')
wr('width',184,[ly('surface.png',[0,960,540,1,0,1]),ly('width-band.png',[0,981,602,1,0,0],[54,981,602,1,0,0],[87,981,602,1,0,.92]),ly('rock.png',[0,1095,707,.92,0,1]),ly('cart.png',[0,405,586,.8,0,1],[144,922,586,.8,0,1],[183,924,586,.8,0,1])])
p=P/'odom';base=rgba(1920,1080);d=ImageDraw.Draw(base)
d.rectangle((0,0,1919,1079),fill=(13,25,32));d.text((100,80),'КАК ОН ПОНИМАЕТ, ЧТО СДВИНУЛСЯ',font=font(47,True),fill=(230,249,245))
d.text((110,955),'СХЕМА  /  СОПОСТАВЛЕНИЕ ПРИЗНАКОВ',font=font(24),fill=(148,188,190))
base.save(p/'base.png')
features=[(330,320),(590,505),(742,405),(822,689)]
ground=draw_map(947);draw=ImageDraw.Draw(ground)
for k,(x,y) in enumerate(features):
 radius=17+k*4
 poly=[(x-radius,y+6),(x-7,y-radius),(x+radius,y-6),(x+radius//2,y+radius),(x-2,y+radius//2)]
 draw.polygon(poly,fill=(48+k*7,41+k*5,35+k*4))
 draw.polygon(poly[:3]+[(x,y)],fill=(152+k*9,108+k*4,76+k*4))
for j,dx in enumerate((0,240)):
 a=ground.crop((dx,95,dx+895,825)).resize((800,655))
 b=rgba(830,685);d=ImageDraw.Draw(b);d.rounded_rectangle((0,0,829,684),19,fill=(29,54,56),outline=(129,194,184),width=4)
 b.alpha_composite(a,(15,15));b.save(p/f'photo-{j}.png')
marks=rgba(1920,1080);d=ImageDraw.Draw(marks)
for X,Y in features:
 x1=512-.79*415+.79*(15+X/895*800)
 x2=1410-.79*415+.79*(15+(X-240)/895*800)
 y=538-.79*342.5+.79*(15+(Y-95)/730*655)
 d.line((x1,y,x2,y),fill=(187,242,219,140),width=3)
 for x in (x1,x2):d.rounded_rectangle((x-22,y-22,x+22,y+22),5,outline=(166,255,210),width=4)
marks.save(p/'match.png')
wr('odom',259,[ly('base.png',[0,960,540,1,0,1]),ly('photo-0.png',[0,512,538,.79,0,1]),ly('photo-1.png',[0,1410,538,.79,0,0],[35,1410,538,.79,0,0],[79,1410,538,.79,0,1]),ly('match.png',[0,960,540,1,0,0],[111,960,540,1,0,0],[157,960,540,1,0,1])])
