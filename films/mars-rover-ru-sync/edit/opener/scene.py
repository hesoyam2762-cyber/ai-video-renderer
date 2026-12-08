from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageFont
import json,numpy as np,random,math
p=Path(__file__).parent
rng=random.Random(301758)
W,H=1920,1080
Y,X=np.mgrid[0:H,0:W]; horizon=470
fall=(Y-horizon).clip(0,600)/600; sky=np.exp(-((X-450)/1450)**2-((Y-375)/690)**2)
grid=np.zeros((H,W,3),float)
for k,(a,b,c) in enumerate([(21,89,126),(13,48,62),(19,35,46)]):
 ground=(b+c*fall/2)+(9*fall+1.6)*np.random.default_rng(k).normal(size=(H,W))
 grid[:,:,k]=np.where(Y<horizon,a+b*sky,ground)
b=Image.fromarray(grid.clip(0,255).astype('uint8'),'RGB').convert('RGBA')
d=ImageDraw.Draw(b)
d.polygon([(0,482),(0,456),(100,410),(240,431),(400,393),(525,432),(706,445),(930,435),(1160,455),(1370,437),(1540,428),(1920,468),(1920,485)], fill=(77,44,37,255))
for i in range(1900):
 y=rng.uniform(490,1070);x=rng.uniform(0,1920);z=(y-470)/600;sz=rng.uniform(.15,4)*(z**1.4)+.2;c=rng.randint(35,165)
 d.ellipse((x-sz,y-sz*.3,x+sz,y+sz*.4),fill=(c,int(c*.57),int(c*.35),255))
b.save(p/'dust-basin.png')
rock=Image.new('RGBA',(660,470));d=ImageDraw.Draw(rock)
d.polygon([(7,399),(100,350),(152,232),(222,197),(341,218),(438,271),(529,267),(606,372),(590,404),(300,444),(39,433)],fill=(53,34,32))
d.polygon([(100,350),(152,232),(222,197),(341,218),(438,271),(300,281),(242,352),(173,372)],fill=(145,92,60))
d.polygon([(173,372),(242,352),(300,281),(438,271),(529,267),(606,372),(316,409)],fill=(88,55,47))
for i in range(1900):
 x=rng.randint(90,605);y=rng.randint(200,414);base=rock.getpixel((x,y))
 if base[3]:
  q=rng.randrange(-24,17); d.line((x,y,x+rng.choice([1,2,3]),y),fill=tuple(max(0,min(255,c+q)) for c in base[:3])+(255,))
rock.save(p/'stone.png')
dust=Image.new('RGBA',(850,570));d=ImageDraw.Draw(dust)
for j in range(4):
 for i in range(150):
  x=max(20,min(830,rng.gauss(440+70*j,100)));y=max(15,min(550,rng.gauss(414-22*j,45+8*j)));r=rng.randint(1,8)
  d.ellipse((x-r,y-r,x+r,y+r),fill=(228,142,88,rng.randint(16,87)))
dust.filter(ImageFilter.GaussianBlur(2.2)).save(p/'dust-plume.png')
overlay=Image.new('RGBA',(1920,1080));o=ImageDraw.Draw(overlay)
font=lambda file,s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+file,s)
o.text((128,98),"ПЕРСЕВЕРАНС  /  НАВИГАЦИЯ",font=font('DejaVuSans-Bold.ttf',26),fill=(237,188,141))
o.text((128,160),"Колесо крутится.",font=font('DejaVuSans-Bold.ttf',62),fill=(253,234,205))
o.text((128,239),"Марсоход стоит.",font=font('DejaVuSans.ttf',53),fill=(233,230,217))
o.text((128,980),"СХЕМА  /  ДВИЖЕНИЕ ОТНОСИТЕЛЬНО КАМНЯ",font=font('DejaVuSans.ttf',21),fill=(235,201,170))
overlay.save(p/'type.png')
shadow=Image.new('RGBA',(720,260));d=ImageDraw.Draw(shadow);d.ellipse((45,92,655,170),fill=(15,10,12,212));shadow.filter(ImageFilter.GaussianBlur(28)).save(p/'shadow.png')
n=132
def layer(im,*keys):return dict(image=im,keys=keys)
lat=[layer('dust-basin.png',[0,960,540,1,0,1]),layer('shadow.png',[0,1244,828,1,0,.68]),layer('wheel.png',[0,1225,555,.90,0,1],[46,1225,555,.90,0,1],[131,1229,554,.90,-65,1]),layer('dust-plume.png',[0,1203,644,.81,0,0],[46,1197,658,.82,0,0],[91,1170,650,.87,0,.43],[131,1135,631,.91,0,.57]),layer('stone.png',[0,728,802,.74,0,1]),layer('type.png',[0,960,540,1,0,0],[24,960,540,1,0,0],[43,960,540,1,0,1])]
(p/'scene.json').write_text(json.dumps(dict(frames=n,layers=lat,callouts=[dict(start=103,end=132,layer=4,local_anchor=[.36,.63],offset=[-210,-164],label='Камень не сдвинулся')]),ensure_ascii=False))
