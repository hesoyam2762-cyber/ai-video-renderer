from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
import subprocess as sp, shutil,sys,hashlib
base=Path('assets');base.mkdir(exist_ok=True)
raw=base/'street.webm'
assert hashlib.sha1(raw.read_bytes()).hexdigest()=='4a4dbc03dc7ddc35f755c02d1e294f5a0184cb1f'
w,h=1280,720
seq=base/'street';seq.mkdir(exist_ok=True)
fg=base/'foreground';fg.mkdir(exist_ok=True)
# Locked viewpoint. Compare the road patch to an independent median of source frames.
# Detect moving traffic only inside a padded rectangle around the projected road mark.
cmd=['ffmpeg','-y','-v','error','-i',str(raw),'-ss','2.3','-t','7.0','-an','-vf',f'fps=30,scale={w}:{h}','-q:v','3',str(seq/'s%04d.jpg')]
sp.run(cmd,check=True)
paths=sorted(seq.glob('s*.jpg'));assert len(paths)>=180
bbox=(539,442,975,693);l,t,r,b=bbox
crop=lambda p: Image.open(p).convert('RGB').crop(bbox)
mid=np.asarray(np.median(np.stack([np.asarray(crop(p)) for p in paths[::9]]),axis=0),dtype=np.int16)
gy,gx=np.mgrid[t:b,l:r]; roi=((gy>476)&(gy<657)&(gx>560)&(gx<943))
for i,p in enumerate(paths):
 im=crop(p);dif=np.abs(np.asarray(im,dtype=np.int16)-mid).mean(axis=-1)
 m=Image.fromarray(((dif>38)&roi).astype(np.uint8)*255).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(.7))
 im.putalpha(m);im.save(fg/f'm{i+1:04d}.png',compress_level=2)
print('Prepared',len(paths),'background and trained-free foreground masks',bbox)
