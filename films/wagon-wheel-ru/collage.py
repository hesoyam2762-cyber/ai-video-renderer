"""One editable 1920x1080 timeline; source media is separate from edit layers."""
from functools import lru_cache
from pathlib import Path
import math,json,io
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps
import cairosvg
W,H=1920,1080
P=Path(__file__).resolve().parent
PAPER='#f4ecda'; INK='#202324'; RED='#d4452e'; BLUE='#2548ac'; YELLOW='#f5cb4e'; RUST='#a82437'
FONT=P/'assets/fonts/plex.ttf'
def clamp(x): return min(1,max(0,x))
def ease(x):
 x=clamp(x);return x*x*(3-2*x)
def between(f,a,b):return ease((f-a)/(b-a))
@lru_cache(maxsize=128)
def font(size,weight=600):
 f=ImageFont.truetype(str(FONT),size)
 try:
  axes=f.get_variation_axes(); f.set_variation_by_axes([weight if b'Weight' in ax['name'] else ax['default'] for ax in axes])
 except OSError: pass
 return f
def txt(im,xy,s,size=54,c=INK,anchor='lt',weight=600):
 ImageDraw.Draw(im).text(xy,s,font=font(size,weight),fill=c,anchor=anchor)
def path_arrow(im,a,b,c=RED,width=9):
 d=ImageDraw.Draw(im);d.line([a,b],fill=c,width=width)
 ang=math.atan2(b[1]-a[1],b[0]-a[0]); n=max(20,width*3)
 d.polygon([b,(b[0]-n*math.cos(ang-.53),b[1]-n*math.sin(ang-.53)),(b[0]-n*math.cos(ang+.53),b[1]-n*math.sin(ang+.53))],fill=c)
def strip(im,x,y,s,c=YELLOW,ink=INK,size=39):
 f=font(size); d=ImageDraw.Draw(im); w=math.ceil(d.textlength(s,font=f))+48
 d.polygon([(x-7,y+6),(x+w-5,y),(x+w+5,y+size+55),(x+3,y+size+49)],fill=c)
 txt(im,(x+17,y+18),s,size,ink)
def title(im,s,subtitle=None,c=INK):
 txt(im,(107,111),s,85,c)
 if subtitle:txt(im,(113,226),subtitle,35,c,weight=500)
def tiny(im,s,line=1013,c=INK):txt(im,(98,line),s,29,c,weight=500)
@lru_cache(maxsize=30)
def paper(color):
 rgb=np.asarray(Image.new('RGB',(1,1),color))[0,0].astype(np.int16)
 noise=np.random.default_rng(42).normal(0,2.1,(H,W)).astype(np.int16)
 z=np.clip(rgb[None,None,:]+noise[:,:,None],0,255).astype('uint8')
 return Image.fromarray(z,'RGB')
def sheet(color=PAPER):
 return paper(color).copy()
def cut(im,asset,box,focus=(.5,.5),variant=0,edge=True):
 x,y,w,h=box
 im2=ImageOps.fit(asset.convert('RGB'),(w,h),method=Image.Resampling.LANCZOS,centering=focus)
 fronts=[[(0,20),(w-20,0),(w,h-8),(15,h)],[(0,0),(w-5,24),(w-42,h),(0,h-4)],[(9,3),(w,18),(w-4,h),(0,h-31)]]
 m=Image.new('L',(w,h));ImageDraw.Draw(m).polygon(fronts[variant%3],fill=255)
 if edge:
  d=ImageDraw.Draw(im);d.polygon([(x+u+10,y+v+14) for u,v in fronts[variant%3]],fill='#1a2023')
  d.polygon([(x-8,y+1),(x+w+8,y-7),(x+w+12,y+h+7),(x-7,y+h+10)],fill='#fff9ea')
 im.paste(im2,(x,y),m)
def svg(s,w,h):
 return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'+s+'</svg>').encode()))).convert('RGBA')
@lru_cache(maxsize=42)
def wheel(r,c):
 n=2*r+12; a=n//2
 body=f'<circle cx="{a}" cy="{a}" r="{r-6}" fill="none" stroke="{c}" stroke-width="14"/><circle cx="{a}" cy="{a}" r="22" fill="{c}"/>'
 for j in range(8):
  q=j*math.tau/8
  body+=f'<path d="M {a} {a} L {a+(r-14)*math.sin(q):.2f} {a-(r-14)*math.cos(q):.2f}" fill="none" stroke="{c}" stroke-width="{5 if r>=100 else 3}" stroke-linecap="round"/>'
 return svg(body,n,n)
def disc(im,x,y,r,angle=0,c=INK,mark=None):
 obj=wheel(r,c).rotate(-angle,resample=Image.Resampling.BICUBIC)
 im.paste(obj,(round(x-obj.width/2),round(y-obj.height/2)),obj)
 if mark:
  a=math.radians(angle);xx=x+(r-20)*math.sin(a);yy=y-(r-20)*math.cos(a)
  ImageDraw.Draw(im).ellipse((xx-12,yy-12,xx+12,yy+12),fill=mark,outline='#fff4e8',width=3)
def arc(im,x,y,r,a,b,c,width=9):
 d=ImageDraw.Draw(im)
 d.arc((x-r,y-r,x+r,y+r),a-90,b-90,fill=c,width=width)
def sketch(id,f):
 if id=='s05':
  im=sheet('#f1e8d8'); title(im,'КАМЕРА БЕРЁТ КАДРЫ','В промежутке снимка нет.')
  for k,(x,z) in enumerate([(573,364),(1351,413)],1):
   if f<z:continue
   yy=564+round(72*(1-between(f,z,z+12))); d=ImageDraw.Draw(im)
   d.polygon([(x-310,yy-229),(x+315,yy-240),(x+301,yy+284),(x-301,yy+300)],fill=('#fffaf0' if k==1 else '#f7d875'))
   disc(im,x,yy,206,(k-1)*18); strip(im,x-244,yy+223,'КАДР '+('А' if k==1 else 'Б'),INK,'white',32)
  if f>=420:path_arrow(im,(910,593),(1022,593),RED,9)
  tiny(im,'УСЛОВНАЯ СХЕМА  /  ВРЕМЯ ПРИ СЪЁМКЕ')
  return im
 if id=='s06':
  im=sheet('#f5d364');title(im,'РОВНО НА ОДНУ СПИЦУ','В модели восемь одинаковых спиц.')
  d=ImageDraw.Draw(im);d.polygon([(108,349),(1020,297),(1060,948),(127,920)],fill='#fff7e2')
  a=45*between(f,485,522); disc(im,615,617,282,a,INK,BLUE if f<532 else None)
  arc(im,615,617,320,0,max(.1,a),BLUE,11)
  txt(im,(1174,345),'КАДРЫ',51)
  for k,x in enumerate((1290,1595)):
   if k==1 and f<522:continue
   disc(im,x,568,116,45*k)
   txt(im,(x,723),'А' if k==0 else 'Б',48,BLUE,'mt')
  if f>=525:
   txt(im,(1174,807),'СОВПАЛИ',70,BLUE)
  tiny(im,'УСЛОВНАЯ СХЕМА  /  ОДИН ШАГ = 45°')
  return im
 if id=='s08':
  im=sheet('#f6a488'); title(im,'ЧУТЬ НЕ ХВАТИЛО','Угол поворота почти равен шагу между спицами.')
  d=ImageDraw.Draw(im);d.polygon([(104,371),(1080,313),(1171,932),(142,964)],fill='#f8e4d2')
  a=40*between(f,660,696);disc(im,637,646,250,a,'#56262b',RED)
  arc(im,637,646,301,0,max(a,.1),'#aa332c',12);arc(im,637,646,322,40,45,'#6346a2',15)
  txt(im,(1250,473),f'{round(a):02}°',140,'#672c36')
  txt(im,(1260,662),'ДО СПИЦЫ',56,'#672c36')
  if f>=694:txt(im,(1260,753),'ЕЩЁ 5°',75,'#672c36')
  tiny(im,'УСЛОВНАЯ СХЕМА  /  ПОЛНЫЙ ШАГ 45°')
  return im
 if id=='s10':
  im=sheet('#e5eca0'); d=ImageDraw.Draw(im)
  d.polygon([(965,0),(1920,0),(1920,1080),(929,1080),(979,691),(949,531)],fill='#dfcdf2')
  title(im,'КОЛЕСО И ЗАПИСЬ','В моменты съёмки спицы совпадают.')
  q=between(f,849,887)+between(f,902,925)
  for x,k,c,st in [(491,40,BLUE,'КРУТИТСЯ ВПЕРЁД'),(1436,-5,RUST,'КАЖЕТСЯ НАЗАД')]:
   disc(im,x,622,231,(q if k>0 else (int(f>=887)+int(f>=925))) * k,INK)
   strip(im,x-272,898,st,c,'#fff9e8',42)
   if q>0:
    if k>0:path_arrow(im,(x-144,354),(x+145,354),c,13)
    else:path_arrow(im,(x+144,354),(x-145,354),c,13)
  return im
 if id=='s15':
  im=sheet('#dbecef');title(im,'ЧАЩЕ КАДРЫ — МЕНЬШЕ ШАГ','Реальная скорость колеса не меняется.')
  d=ImageDraw.Draw(im)
  for j,yy in enumerate([402,739]):
   d.polygon([(251,yy-114),(1831,yy-122),(1817,yy+160),(243,yy+167)],fill='#fcf5e5' if j==0 else '#b8d7e9')
   txt(im,(285,yy-72),['РЕЖЕ','ЧАЩЕ'][j],48,BLUE)
   count=3 if j==0 else 6
   for k in range(count):
    if j and f<1289+k*5:continue
    xx=500+k*(486 if j==0 else 236)
    d.rectangle((xx-88,yy-37,xx+88,yy+150),fill='#fff5df',outline=BLUE,width=3)
    disc(im,xx,yy+53,56,(40 if j==0 else 16)*k,BLUE,k%2 and RED)
  tiny(im,'УСЛОВНАЯ СХЕМА  /  МЕНЬШЕ ПОВОРОТ МЕЖДУ СОСЕДНИМИ СНИМКАМИ')
  return im
 raise KeyError(id)
if __name__=='__main__':
 for i,f in [('s05',435),('s06',555),('s08',710),('s10',917),('s15',1340)]:
  im=sketch(i,f); im.thumbnail((640,360)); im.save(P/'review'/f'{i}-5B.jpg')
