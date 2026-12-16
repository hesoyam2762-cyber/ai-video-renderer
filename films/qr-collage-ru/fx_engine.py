from pathlib import Path
import math,json,bisect
from functools import lru_cache
from PIL import Image,ImageChops,ImageDraw,ImageFilter,ImageOps
from vector_engine import *
from overlay_engine import *
from image_base import *
from vector_raster import raster
F=json.loads((ROOT/'fx-7A.json').read_text())['effects']
FS={x['name']:x for x in F}
START=[r['start'] for r in T]
def ix(f):return bisect.bisect_right(START,f)-1
def clip_at(i,f):return next(x for x in A[i] if x['start']<=f<x['end'])
def effect(f,n):r=FS[n];return r['a']<=f<=r['b']
def to_source(clip,f,fx):
 if fx:
  if effect(f,'freeze'):
   f=FS['freeze']['a']
  if effect(f,'speed-ramp'):
   r=FS['speed-ramp']; t=(f-r['a'])/(r['b']-r['a']); f=r['a']+(r['b']-r['a'])*(t+.58/(2*math.pi)*(1-math.cos(2*math.pi*t)))
 return clip['in_sec']+(f-clip['start'])*clip['rate']/30
def alpha(bg,fg):bg.paste(fg,(0,0),fg);return bg
@lru_cache(maxsize=54)
def ov(i,f,tag,w,h):
 code=svg_overlay(i,f,tag)
 return raster(code,w,h) if code else None
@lru_cache(maxsize=16)
def vector_raster_cache(s,w,h):return raster(s,w,h).convert('RGB')
def scale_center(im,factor,cx,cy):
 w,h=im.size;k=1/factor
 return im.transform((w,h),Image.Transform.AFFINE,(k,0,w*cx*(1-k),0,k,h*cy*(1-k)),Image.Resampling.BICUBIC)
def baseframe(f,reader,w=1920,h=1080,fx=True):
 i=ix(f);r=T[i];tag=''
 if r['primary']=='G':
  return vector_raster_cache(scene(i,f),w,h).copy()
 if r['primary']=='P':frame=still_base(i,w,h).copy()
 else:
  c=clip_at(i,f); src=reader(c['source'],to_source(c,f,fx)); frame=live_base(i,src,w,h,c['fit']);tag=c.get('on_screen_source_scope','')
  if fx and effect(f,'zoom'):
   z=FS['zoom'];u=ease((f-z['a'])/(z['key']-z['a']))
   frame=scale_center(frame,1+.18*u,.448,.565)
 v=ov(i,f,tag,w,h)
 return alpha(frame,v) if v else frame
def over_svg(im,x):
 if not x:return im
 w,h=im.size
 return alpha(im,raster('<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">'+defs()+x+'</svg>',w,h))
def fxframe(frame,f,reader):
 w,h=frame.size
 if effect(f,'split-screen'):
  u=ease((f-288)/28);frame=over_svg(frame,line(960,452-255*u,960,452+255*u,'#F68B5A',6,opacity=ff(u)))
 if effect(f,'light-impulse'):
  u=cl((f-6043)/22);g=[]
  for j in range(10):
   d=cl(u-j*.016)
   x=1244+106*cl(2*d);y=348+106*cl(2*d-1)
   g.append(circle(x,y,max(1,16-j), '#FF9A5F',opacity=ff((1-j/10)*.24*math.sin(math.pi*u))))
  x=1244+106*cl(2*u); y=348+106*cl(2*u-1);g.append(circle(x,y,6,'#FFF5BD',opacity=ff(math.sin(math.pi*u))))
  frame=over_svg(frame,''.join(g))
 if effect(f,'freeze'):
  frame=over_svg(frame,bracket(646,244,622,574,'#F0795E')+tx('Стоп-кадр',151,923,48,'#FFF0D4',600))
 if effect(f,'graphic'):
  if f<830:
   u=ease((f-818)/12);Y=1080-1080*u
   frame=over_svg(frame,rect(0,Y,1920,1080-Y,'#F08456')+line(1560+350*u,Y,1920,Y,'#FFF2D6',8))
  elif f>830:
   u=ease((f-830)/16);Y=1080*u
   frame=over_svg(frame,rect(0,Y,1920,1080-Y,'#F08456'))
  else:frame=Image.new('RGB',(w,h),'#F08456')
 if effect(f,'whip'):
  u=ease((f-1554)/12) if f<1566 else -(1-ease((f-1566)/12))
  dx=round(u*w*.172)
  shifted=Image.new('RGB',(w,h),'#283746')
  edge=frame.crop((0 if dx>0 else w-2,0,2 if dx>0 else w,h)).resize((abs(dx)+3,h))
  if dx>0:shifted.paste(edge,(0,0))
  else:shifted.paste(edge,(w+dx-1,0))
  shifted.paste(frame,(dx,0))
  if .2<abs(u)<.96:
   shook=ImageChops.offset(shifted,round(w*.022*(1+abs(u))),0)
   shifted=Image.blend(shifted,shook,.12*abs(u))
  frame=shifted
 if effect(f,'object-wipe'):
  # Source-matched cardboard face pulled from the real incoming movement.
  # The photo sample is cut out on the actual outer box edge, not a flat screen fade.
  source=clip_at(9,1761)
  src=reader(source['source'],to_source(source,1761,False))
  iw,ih=src.size
  texture=src.crop((round(iw*.45),round(ih*.58),round(iw*.72),round(ih*.80))).resize((w*2,h),Image.Resampling.BICUBIC)
  u=ease((f-1754)/14) if f<=1768 else ease((f-1768)/14)
  shift=round((-2+2*u)*w) if f<=1768 else round(w*2*u)
  mask=Image.new('L',(w,h),0)
  draw=ImageDraw.Draw(mask)
  draw.polygon([(shift-10,-50),(shift+2*w-4,-23),(shift+2*w+h*.30,h+20),(shift+h*.23,h+20)],fill=255)
  ta=Image.new('RGB',(w,h),'#B9916D');ta.paste(texture,(shift,0))
  frame.paste(ta,(0,0),mask)
 if effect(f,'match-shape'):
  # Map each real marker center to the register at the cut.
  if f<2016:
   u=ease((f-2006)/10)
   sx=1+.78*u; sy=1-.20*u
   oldx=.182292*w;oldy=.666667*h
   xx=lerp(oldx,.5*w,u);yy=lerp(oldy,.490741*h,u)
   inv=(1/sx,.22*u,oldx-xx/sx-.22*u*yy,-.10*u,1/sy,oldy+.10*u*xx-yy/sy)
  else:
   u=1-ease((f-2016)/10)
   oldx=.455*w;oldy=.337*h
   xx=lerp(oldx,.5*w,u);yy=lerp(oldy,.490741*h,u)
   inv=(1,0,oldx-xx,0,1,oldy-yy)
  frame=frame.transform((w,h),Image.Transform.AFFINE,inv,Image.Resampling.BICUBIC,fillcolor='#20263B')
  if u>.08:
   frame=over_svg(frame,group(path('M821 582 L914 463 L1102 478 L1012 605 Z','#F8E3B9',4),opacity=ff(.76*u)))
 return frame
def frame_at(f,reader,w=1920,h=1080,fx=True):
 a=baseframe(f,reader,w,h,fx)
 return fxframe(a,f,reader) if fx else a
