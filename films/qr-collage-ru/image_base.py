from PIL import Image,ImageOps,ImageDraw
from pathlib import Path
from overlay_engine import SIDES,SIDEV,TESTPAIR,TESTSINGLE,S,V,ROOT
from functools import lru_cache
import math
P={x['id']:x for x in S['clips']}
A={i:[x for x in V['clips'] if x['id']==i] for i in {x['id'] for x in V['clips']}}
COL={0:'#263855',1:'#263858',2:'#253450',5:'#263855',7:'#223F51',13:'#233540',22:'#302348',23:'#203E46',26:'#3D2752',28:'#243C42',35:'#27364D',38:'#203D40',43:'#22334B',46:'#242E48',48:'#253449'}
def canvas(i,w,h):
 c=COL.get(i,['#26203B','#1D3D47','#262F47'][i%3]);return Image.new('RGB',(w,h),c)
def box(z,w,h):return tuple(round(x*w/1920) if j%2==0 else round(x*h/1080) for j,x in enumerate(z))
def put(img,src,xy,scale='cover',paper=True):
 x,y,w,h=xy;d=ImageDraw.Draw(img)
 if paper:
  d.rectangle((x+7,y+10,x+w+15,y+h+17),fill='#101322')
  d.rectangle((x-8,y-7,x+w+8,y+h+7),fill='#F1D9AA')
 p=ImageOps.fit(src,(w,h),Image.Resampling.LANCZOS) if scale=='cover' else ImageOps.contain(src,(w,h),Image.Resampling.LANCZOS)
 img.paste(p,(x+(w-p.width)//2,y+(h-p.height)//2))
@lru_cache(maxsize=54)
def image_asset(k,crop):
 src=ImageOps.exif_transpose(Image.open(ROOT/S['sources'][k]['path'])).convert('RGB')
 w,h=src.size;x,y,a,b=crop
 return src.crop((round(x*w),round(y*h),round(a*w),round(b*h)))
@lru_cache(maxsize=40)
def still_base(i,w=1920,h=1080):
 s=P[i]; im=canvas(i,w,h); ls=s['layers']; ims=[image_asset(x['asset'],tuple(x['crop'])) for x in ls]
 if i in TESTPAIR:
  for j,x in enumerate((290,1090)):
   put(im,ims[j],box((x,182,540,540),w,h))
 elif i in TESTSINGLE:
  put(im,ims[0],box((628,172,664,664),w,h))
 elif i in SIDES and i!=43:
  put(im,ims[0],box((97,152,850 if i==5 else 940,775),w,h),'contain' if i in (5,28) else 'cover')
 elif i==43:
  put(im,ims[0],box((174,137,1569,777),w,h))
 else:
  put(im,ims[0],box((139,129,1642,786),w,h),'contain' if i==7 else 'cover')
 return im
def live_base(i,src,w=1920,h=1080,kind='wide'):
 if i==0:return ImageOps.fit(src,(w,h),Image.Resampling.LANCZOS)
 im=canvas(i,w,h)
 if i in SIDEV:
  put(im,src,box((104,152,945,740),w,h),'cover' if kind=='wide' else 'contain')
 elif kind=='portrait':
  # Matte off-center framing to retain the entire action, no blurred duplicate.
  put(im,src,box((601,104,682,861),w,h),'contain')
  d=ImageDraw.Draw(im);d.line(box((200,802,457,802),w,h),fill='#C89659',width=max(2,w//350));d.line(box((1462,288,1740,288),w,h),fill='#91AD9E',width=max(2,w//350))
 else:
  put(im,src,box((106,123,1705,815),w,h))
 return im
