from PIL import Image,ImageOps,ImageChops,ImageEnhance,ImageFilter
import glob,math
from pathlib import Path
import numpy as np
def crop(pattern,box,name):
 im=Image.open(glob.glob('inputs/'+pattern)[0]).convert('RGB')
 w,h=im.size
 im=im.crop(tuple(round(a*(w if k%2==0 else h)) for k,a in enumerate(box)))
 b=Image.new('RGB',(im.width+100,im.height+92),'white');b.paste(im,(50,46))
 warm=ImageOps.colorize(ImageOps.grayscale(b),'#19202a','#e8dcca')
 warm.save('assets/'+name+'.jpg',quality=96)
crop('fed-*1.png',(.11,.46,.91,.85),'federal_title')
crop('fed-*2.png',(.115,.115,.925,.33),'federal_open')
crop('fed-*3.png',(.11,.345,.925,.461),'federal_caution')
crop('state-*1.png',(.09,.407,.913,.808),'state_title')
crop('state-*2.png',(.10,.10,.919,.362),'state_open')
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
