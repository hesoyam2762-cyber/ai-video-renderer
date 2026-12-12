from PIL import Image,ImageOps,ImageChops,ImageEnhance,ImageFilter
import glob,math
from pathlib import Path
import numpy as np
def crop(pattern,box,name,mark=None):
 im=Image.open(glob.glob('inputs/'+pattern)[0]).convert('RGB')
 w,h=im.size
 im=im.crop(tuple(round(a*(w if k%2==0 else h)) for k,a in enumerate(box)))
 b=Image.new('RGB',(im.width+100,im.height+92),'white');b.paste(im,(50,46))
 warm=ImageOps.colorize(ImageOps.grayscale(b),'#19202a','#e8dcca')
 warm.save('assets/'+name+'.jpg',quality=96)
 if mark:
  a=np.asarray(warm).copy().astype(float)
  x0,y0,x1,y1=mark
  X=lambda q:50+round((q-box[0])*w)
  Y=lambda q:46+round((q-box[1])*h)
  z=a[Y(y0):Y(y1),X(x0):X(x1)]
  coverage=np.clip((z.mean(axis=2)-80)/160,0,1)[...,None]
  z[:]=z*(1-.46*coverage)+np.array([255,177,106])*.46*coverage
  Image.fromarray(np.uint8(np.clip(a,0,255)),'RGB').save('assets/'+name+'_mark.jpg',quality=96)
crop('fed-*1.png',(.10,.565,.925,.842),'federal_title')
crop('fed-*2.png',(.10,.070,.935,.191),'federal_open',(.115,.135,.918,.158))
crop('fed-*3.png',(.10,.311,.933,.401),'federal_caution')
crop('state-*1.png',(.067,.379,.925,.765),'state_title',(.083,.598,.488,.626))
crop('relief-*61.png',(.145,.386,.929,.538),'state_open',(.286,.45,.919,.535))
im=Image.open('inputs/court.jpg'); im.thumbnail((1400,1550))
im.save('assets/courthouse.jpg',quality=93)
# low-frequency cloth gradients and gentle paper-level texture, exact brand neutrals
w,h=1600,900
y,x=np.mgrid[0:1:complex(h),0:1:complex(w)]
grad=np.exp(-(((x-.33)/.53)**2+((y-.37)/.43)**2)*1.6)*.8
grad+=np.exp(-(((x-.92)/.7)**2+((y-.19)/.5)**2)*2)*.24
grad=np.minimum(grad,1)
a=np.array([7,16,27]); b=np.array([39,61,81])
v=a+(b-a)*grad[...,None]
rng=np.random.default_rng(42)
v=v+rng.normal(0,.52,(h,w,1))
Image.fromarray(np.uint8(np.clip(v,0,255)),'RGB').save('assets/ink_atmosphere.jpg',quality=94)
