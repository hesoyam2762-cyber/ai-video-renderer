from pathlib import Path
import math,random,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
p=Path(__file__).parent
n=631 # time from 30.833 to 51.867
W,H=1920,1080
Y,X=np.mgrid[0:H,0:W]; rng=np.random.default_rng(42)
relief=.41+.22*np.sin(X/340+Y/270)+.08*np.sin(X/48+Y/80)+rng.normal(0,.028,(H,W))
relief=relief.clip(0,1)
a=np.stack((50+relief*165,36+relief*105,34+relief*72),axis=2).astype('uint8')
base=Image.fromarray(a,'RGB').convert('RGBA');d=ImageDraw.Draw(base)
ft='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
font=lambda sz:ImageFont.truetype(ft,sz)
d.rounded_rectangle((56,58,704,198),21,fill=(16,25,34,245))
d.text((81,79),'ТРИ ДЕЙСТВИЯ',font=font(52),fill=(255,238,215))
d.text((84,149),'Схема условного проезда',font=font(24),fill=(234,202,165))
base.save(p/'terrain.png')
land=Image.new('RGBA',(1920,1080));d=ImageDraw.Draw(land)
d.polygon([(200,422),(331,630),(106,885),(444,989),(670,698),(555,492)],fill=(16,20,37,156))
d.polygon([(63,481),(161,367),(299,400),(402,499),(361,615),(171,647),(81,583)],fill=(68,46,43))
d.polygon([(63,481),(161,367),(299,400),(345,445),(231,504),(98,523)],fill=(174,118,83))
d.polygon([(958,526),(1018,416),(1110,424),(1177,489),(1144,563),(1031,603),(965,574)],fill=(59,37,40))
d.polygon([(958,526),(1018,416),(1110,424),(1140,459),(1065,515),(994,558)],fill=(173,112,81))
d.polygon([(1390,493),(1650,400),(1890,482),(1910,740),(1669,851),(1404,775)],fill=(141,136,90,160))
land.save(p/'obstacles.png')
arrows=[
 ((458,791),(625,690),(774,602),'Из тени',(360,860)),
 ((774,602),(985,690),(1230,674),'Справа от камня',(860,750)),
 ((1230,674),(1457,624),(1640,603),'Остановка',(1430,706))]
for i,(l,m,r,label,(x,y)) in enumerate(arrows):
 b=Image.new('RGBA',(1920,1080)); h=ImageDraw.Draw(b)
 c=(247,220,150) if i<2 else (170,245,200)
 h.line((l,m,r),fill=c,width=11,joint='curve')
 h.ellipse((r[0]-19,r[1]-19,r[0]+19,r[1]+19),outline=c,width=5)
 h.rounded_rectangle((x-17,y-13,x+int(font(30).getlength(label))+15,y+51),16,fill=(19,24,29,235))
 h.text((x,y),label,font=font(30),fill=c)
 b.save(p/f'step-{i}.png')
def ly(k,*keys):return dict(image=k,keys=keys)
keys=[]
for i,(lo,fade) in enumerate([(0,14),(57,13),(111,14)]):
 k=[[0,960,540,1,0,0]]
 if lo:k.append([lo,960,540,1,0,0])
 k.extend([[lo+fade,960,540,1,0,1],[n-1,960,540,1,0,.92]])
 keys.append(ly(f'step-{i}.png',*k))
cfg=dict(frames=n,layers=[ly('terrain.png',[0,960,540,1,0,1]),ly('obstacles.png',[0,960,540,1,0,1]),*keys],callouts=[
 dict(start=351,end=457,layer=1,local_anchor=[.28,.66],offset=[-60,-160],label='Граница тени'),
 dict(start=461,end=548,layer=1,local_anchor=[.55,.46],offset=[-120,-206],label='Выступ над поверхностью'),
 dict(start=570,end=631,layer=1,local_anchor=[.87,.56],offset=[-185,-202],label='Проверить опору')
])
(p/'scene.json').write_text(json.dumps(cfg,ensure_ascii=False))
