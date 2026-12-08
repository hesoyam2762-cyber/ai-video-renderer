from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageFont
import json,numpy as np,random
p=Path(__file__).parent
W,H=1920,1080;y,x=np.mgrid[0:H,0:W];r=np.clip(1-np.hypot((x-680)/1700,(y-530)/1050),0,1)
a=np.stack((16+49*r,23+24*r,28+12*r),axis=2).astype('uint8')
base=Image.fromarray(a,'RGB').convert('RGBA'); d=ImageDraw.Draw(base)
font=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
d.text((117,96),'ПРОВАЛ ПОД КОЛЕСОМ',font=font(27),fill=(255,185,118))
d.text((117,145),'Глубина важнее цвета грунта',font=font(45),fill=(255,242,219))
d.text((117,984),'СХЕМА  /  РАЗРЕЗ ПОВЕРХНОСТИ',font=font(18),fill=(210,189,159))
base.save(p/'base.png')
land=Image.new('RGBA',(1920,850)); mask=Image.new('L',land.size); m=ImageDraw.Draw(mask)
poly=[(0,320),(328,311),(640,298),(901,282),(1045,305),(1143,503),(1390,642),(1652,536),(1920,516),(1920,850),(0,850)]
m.polygon(poly,fill=255)
yy,xx=np.mgrid[0:850,0:1920];b=np.sin((yy+19*np.sin(xx/240))/29);rng=np.random.default_rng(42)
g=np.clip((1-yy/1020)*40+8*b+rng.normal(0,3,size=yy.shape),0,55)
arr=np.stack((80+g*1.35,44+g*.8,33+g*.55),axis=2).astype('uint8');land=Image.fromarray(arr,'RGB').convert('RGBA');land.putalpha(mask)
draw=ImageDraw.Draw(land)
draw.line(poly[:9],fill=(255,185,111),width=5,joint='curve');land.save(p/'terrain.png')
line=Image.new('RGBA',(870,670));d=ImageDraw.Draw(line);d.line([(150,301),(485,301),(564,343),(650,370)],width=8,fill=(251,206,136,250),joint='curve')
d.polygon([(651,370),(630,350),(624,390)],fill=(251,206,136,250))
d.line([(655,370),(655,567)],width=4,fill=(255,137,109,245))
for yy in range(391,562,19):d.line([(645,yy),(665,yy)],width=3,fill=(255,137,109,245))
d.line([(630,567),(680,567)],width=5,fill=(255,137,109,240));line.save(p/'trajectory.png')
lay=lambda im,*k:dict(image=im,keys=k)
cfg={'frames':265,'layers':[
 lay('base.png',[0,960,540,1,0,1]),
 lay('terrain.png',[0,960,668,1,0,1]),
 lay('wheel.png',[0,629,441,.43,0,1],[69,832,424,.43,-40,1],[125,985,428,.43,-72,1],[264,986,428,.43,-73,1]),
 lay('trajectory.png',[0,905,356,.91,0,0],[32,905,356,.91,0,0],[100,905,356,.91,0,.91],[264,905,356,.91,0,1])
 ],'callouts':[dict(start=109,end=265,layer=3,local_anchor=[.753,.735],offset=[36,20],label='Колесо потеряет опору')]}
(p/'scene.json').write_text(json.dumps(cfg,ensure_ascii=False))
