from overlays import *
from PIL import ImageFilter
def source_frame(id,f,start):
 x=f-start
 if id=='s13' and 1101<=f<=1115:return 1101-start
 if id=='s11':
  if 950<=f<967:x+=(f-950)*.39
  elif 967<=f<989:x+=(989-f)*.32
 return max(0,round(x))
def source_post(id,src,f):
 if id=='s09' and f>=742:
  factor=1+.18*between(f,742,769)
  w,h=src.size; ww=round(w/factor);hh=round(h/factor)
  return src.crop((round((w-ww)*.62),round((h-hh)*.43),round((w-ww)*.62)+ww,round((h-hh)*.43)+hh))
 return src
def fx(im,id,f,source_before=None):
 d=ImageDraw.Draw(im)
 if 188<=f<=207:
  x=-700+between(f,188,207)*3310;r=622
  d.ellipse((x-r,530-r,x+r,530+r),fill='#24242b')
  d.ellipse((x-r+30,530-r+30,x+r-30,530+r-30),outline='#101115',width=52)
  d.arc((x-r+78,530-r+78,x+r-78,530+r-78),204,323,fill='#ede2cc',width=22)
 if 352<=f<=374:
  p=between(f,352,364); v=1-between(f,364,374)
  x=round(631+(573-631)*p);y=round(519+(564-519)*p);r=round(239-30*p)
  overlay=Image.new('RGBA',(W,H)); o=ImageDraw.Draw(overlay)
  o.ellipse((x-r,y-r,x+r,y+r),outline=(250,215,95,round(227*v)),width=12)
  im.paste(overlay,(0,0),overlay)
 if 924<=f<=939:
  k=clamp(1-abs(f-932)/8)
  if k>0.02:
   im=im.filter(ImageFilter.GaussianBlur(24*k))
   x=round(115*k if f<932 else -115*k)
   im=ImageChops.offset(im,x,0)
 if 849<=f<=896:
  d=ImageDraw.Draw(im)
  y=round(between(f,849,864)*H)
  if y>0:d.polygon([(947,0),(963,0),(952,y),(937,y)],fill='#fff3d4')
 if 1061<=f<=1079:
  k=clamp(1-abs(f-1066)/12)
  overlay=Image.new('RGBA',(W,H)); o=ImageDraw.Draw(overlay)
  for r in range(98,12,-7):
   z=(r/98)**2
   o.ellipse((1300-r,320-r,1300+r,320+r),fill=(255,194,88,round(110*k*(1-z))))
  im.paste(overlay,(0,0),overlay)
 if 1255<=f<=1273:
  q=between(f,1255,1273); x=round(-670+3160*q)
  d=ImageDraw.Draw(im);d.polygon([(x-125,-20),(x+544,-20),(x+658,1090),(x,1090)],fill='#2148ae')
  for y in range(45,H,132):
   d.rounded_rectangle((x+120+(y//132)*13,y,x+305+(y//132)*13,y+70),radius=8,fill='#fff3ce')
 return im
from PIL import ImageChops
