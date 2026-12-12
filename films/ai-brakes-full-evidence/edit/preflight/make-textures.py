from PIL import Image,ImageOps
from math import exp
import numpy as np
from pathlib import Path
out=Path('assets')
def field(w,h,lo,hi,x=.70,y=.40,spread=.32):
 yy,xx=np.mgrid[0:h,0:w]; d=np.exp(-(((xx/w-x)**2+(yy/h-y)**2)/spread))
 return np.array(lo)+(np.array(hi)-lo)*d[:,:,None]
def save(p,a): Image.fromarray(np.uint8(np.clip(a,0,255)),mode='RGB').save(out/(p+'.jpg'),quality=96,subsampling=0)
navy=(7,16,27)
a=field(1440,810,navy,(30,49,66),.69,.55,.13); save('tone',a)
h=Image.open(out/'senate.jpg').convert('RGB').resize((1070,602),Image.Resampling.LANCZOS)
t=np.array(h).astype(float); t=t*.94+np.array((4,5,8)); frame=a.copy(); y=122;x=365
yy,xx=np.mgrid[0:t.shape[0],0:t.shape[1]]
alpha=(np.clip(xx/285,0,1)*np.clip((t.shape[1]-xx)/32,0,1)*np.clip(yy/36,0,1)*np.clip((t.shape[0]-yy)/72,0,1))[:,:,None]
frame[y:y+t.shape[0],x:x+t.shape[1]]=t*alpha+frame[y:y+t.shape[0],x:x+t.shape[1]]*(1-alpha);save('senate-toned',frame)
g=Image.open(out/'state-61.jpg').convert('L').crop((176,487,970,716)).resize((1180,643),Image.Resampling.LANCZOS)
# Add blank paper around the genuine crop, keeping original pixel geometry.
g=Image.open(out/'state-61.jpg').convert('L').crop((176,478,970,725)); sheet=Image.new('L',(870,474),255); sheet.paste(g,(30,101));v=np.asarray(sheet)/255
paper=field(870,474,(171,155,132),(218,204,182),.32,.2,.44)
save('state-relief',np.array((21,31,43))+v[:,:,None]*(paper-(21,31,43)))
save('amber-scale',field(520,42,(166,92,60),(255,177,106),.76,.04,.65))
