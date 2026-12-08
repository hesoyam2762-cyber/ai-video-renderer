from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
p=Path(__file__).parent
a=Image.open('media/selected-stills/26645.png').convert('RGBA')
a.thumbnail((1390,850))
a.save(p/'official-map.png')
bg=Image.new('RGBA',(1920,1080),(12,26,34,255));d=ImageDraw.Draw(bg)
font=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
d.text((80,67),'ПРЕДЛОЖЕННЫЙ И ФАКТИЧЕСКИЙ МАРШРУТЫ',font=font(43),fill=(234,247,250))
d.text((80,994),'Орбитальный снимок HiRISE • NASA/JPL-Caltech/University of Arizona',font=font(21),fill=(184,214,220));bg.save(p/'panel.png')
for name,color,line,lower in [('plan',(224,106,223),'План по', 'орбитальным данным'),('actual',(245,163,78),'Фактический','путь марсохода')]:
 b=Image.new('RGBA',(340,230));d=ImageDraw.Draw(b)
 d.rounded_rectangle((0,0,338,228),18,fill=(20,42,52,237),outline=color,width=3)
 d.line((27,32,151,32),fill=color,width=7)
 d.text((24,71),line,fill=color,font=font(32))
 d.text((24,117),lower,fill=(236,247,246),font=font(23))
 b.save(p/(name+'.png'))
def ly(img,*keys):return dict(image=img, keys=keys)
# "Цветная линия" begins at global frame 26882; "Другая линия" at 27019.
cfg=dict(frames=384,layers=[
 ly('panel.png',[0,960,540,1,0,1]),
 ly('official-map.png',[0,782,552,1,0,1]),
 ly('plan.png',[0,1620,416,1,0,1],[136,1620,416,1,0,1],[156,1620,416,1,0,.53]),
 ly('actual.png',[0,1620,694,1,0,0],[137,1620,694,1,0,0],[153,1620,694,1,0,1],[383,1620,694,1,0,1])])
(p/'scene.json').write_text(json.dumps(cfg,ensure_ascii=False))
