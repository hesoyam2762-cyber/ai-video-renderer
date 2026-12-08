import json
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
w,h=960,540
source=Path('frames');out=Path('labels');out.mkdir(exist_ok=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
meta=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',11)
def ease(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
for f in range(1,283):
 t=(f-1)/24
 assert (source/f'f_{f:04}.png').is_file(),f
 im=Image.new('RGBA',(w,h));dr=ImageDraw.Draw(im)
 p=json.loads((source/f'a_{f:04}.json').read_text())
 def tag(i,on,off,label,detail):
  a=ease((t-on)/.42)*ease((off-t)/.37)
  if a<=0:return
  x,y=p[i][0]*w,p[i][1]*h
  bx=max(24,min(w-224,x+(61 if i==0 else 76)))
  by=max(50,min(h-90,y-(77 if i==0 else 90)-7*(1-a)))
  dr.line([(x,y),(x+31,y-30),(bx,by+34)],fill=(246,214,178,round(197*a)),width=2)
  dr.ellipse((x-3,y-3,x+3,y+3),fill=(255,218,162,round(255*a)))
  dr.rounded_rectangle((bx,by,bx+186,by+52),radius=8,fill=(10,21,28,round(215*a)),outline=(213,181,137,round(164*a)),width=1)
  dr.text((bx+12,by+8),label,font=font,fill=(255,236,206,round(255*a)))
  dr.text((bx+12,by+29),detail,font=meta,fill=(194,220,221,round(236*a)))
 tag(0,1.90,4.52,'OVERFLOW','LIQUID CROSSES THE RIM')
 tag(1,4.76,9.81,'CATCH TRAY','FOLLOW THE SPILL')
 alpha=round(174*ease(t/.45)*ease((11.73-t)/.44))
 dr.text((22,20),'AVERO  /  PHYSICS STUDY',font=meta,fill=(198,223,227,alpha))
 dr.text((22,509),'ILLUSTRATIVE RECONSTRUCTION',font=meta,fill=(198,223,227,alpha))
 im.save(out/f'f_{f:04}.png')
