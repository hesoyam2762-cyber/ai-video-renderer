from PIL import Image,ImageOps,ImageDraw,ImageFont
from pathlib import Path
src=Path('/tmp/mind-p/raw')
def load(n):return Image.open(src/n).convert('RGB')
def crop(name,out,box):
 im=load(name);im.crop(tuple(round(a*z) for a,z in zip(box,[im.width,im.height,im.width,im.height]))).save(src/out,compress_level=8)
crop('fly-shiu-nature.img','shiu-panel-a.png',(0.394,0.0,1.0,0.216))
crop('flybody-nature.img','flybody-panel.png',(0.672,0.006,0.998,0.337))
crop('fly-male-nature.img','male-fly-panel.png',(0.029,0.016,0.429,0.397))
crop('microns-nature.img','microns-frame.png',(0.005,0.086,0.437,0.805))
crop('pig-002.img','pig-section-context.png',(0.012,0.010,0.344,0.505))
crop('pig-002.img','pig-cell-context.png',(0.813,0.522,0.998,0.996))
def F(s,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',s)
def paste_contain(im,asset,x,y,w,h,back):
 d=ImageDraw.Draw(im);d.rounded_rectangle((x,y,x+w,y+h),12,fill=back)
 tile=ImageOps.contain(load(asset),(w-24,h-24))
 im.paste(tile,(x+(w-tile.width)//2,y+(h-tile.height)//2))
a=Image.new('RGB',(1920,1080),'#faf6ef');d=ImageDraw.Draw(a);d.text((107,83),'Not the same scale',font=F(67,True),fill='#102842')
x=105
for asset,label,sub in [('worm-white-nematode.img','ROUNDWORM','Whole live animal'),('male-fly-panel.png','FRUIT FLY','Brain and nerve cord'),('h01raw-overview.png','HUMAN','One cortex section')]:
 paste_contain(a,asset,x,239,551,506,'#112842');d.text((x+14,776),label,font=F(38,True),fill='#102842');d.text((x+15,836),sub,font=F(28),fill='#324f6b');x+=585
d.text((107,974),'Different magnifications. Separate published sources.',font=F(26),fill='#51566c')
a.save(src/'plates-three-scales.png',compress_level=8)
a=Image.new('RGB',(1920,1080),'#102842');d=ImageDraw.Draw(a)
d.text((113,87),'Three ways to look inside',font=F(66,True),fill='#faf6ef')
for j,(asset,label,back) in enumerate([('drosophila.img','Optical microscope','#f9e1ab'),('worm-microscope-2.img','Fluorescence','#061f28'),('h01raw-field-156.png','Electron microscope','#f2eade')]):
 x=115+j*580;y=[258,337,243][j];paste_contain(a,asset,x,y,548,436,back)
 d.text((x,y+456),label,font=F(40,True),fill='#faf6ef')
d.text((113,965),'Independent images • different magnifications',font=F(25),fill='#bdd6ed')
a.save(src/'plates-microscopy-tools.png',compress_level=8)
