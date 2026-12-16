"""Render exact timeline frames; vector pixels are evaluated at each frame, never at theme-section level."""
import bisect,argparse,ctypes as C,math,json,os,re,subprocess,sys,hashlib
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFilter
import numpy as np
from verify_media import ff,cmd,run,readj,writj,video_frames
ROOT=Path.cwd()
sys.path[:0]=[str(ROOT/k) for k in ('graphics','overlays','edit_fx')]
from avero_svg import txt,path,group,rect
from opening_scenes import SCENES as sc0
from networks import SCENES as sc1
from insects import SCENES as sc2
from human_lab import SCENES as sc3
from memory import SCENES as sc4
from identity import SCENES as sc5
from inside_frame import RENDERERS,optics,frame as ovframe
from timeline_fx import source_fraction,composite
from ranges import CHECKPOINT,derive
SC=sc0|sc1|sc2|sc3|sc4|sc5
class Rect(C.Structure):
 _fields_=[('x',C.c_double),('y',C.c_double),('width',C.c_double),('height',C.c_double)]
class Raster:
 def __init__(self,width=1920,height=1080):
  self.w,self.h=width,height
  self.cr=C.CDLL('libcairo.so.2'); self.rv=C.CDLL('librsvg-2.so.2');self.g=C.CDLL('libgobject-2.0.so.0')
  def proto(d,a,r,t):f=getattr(d,a);f.restype=r;f.argtypes=t;return f
  p=C.c_void_p;i=C.c_int;d=C.c_double
  proto(self.cr,'cairo_image_surface_create',p,[i,i,i]);proto(self.cr,'cairo_image_surface_get_data',p,[p]);proto(self.cr,'cairo_image_surface_get_stride',i,[p]);proto(self.cr,'cairo_surface_flush',None,[p]);proto(self.cr,'cairo_surface_destroy',None,[p]);proto(self.cr,'cairo_create',p,[p]);proto(self.cr,'cairo_destroy',None,[p]);proto(self.cr,'cairo_set_operator',None,[p,i]);proto(self.cr,'cairo_set_source_rgba',None,[p,d,d,d,d]);proto(self.cr,'cairo_paint',None,[p])
  proto(self.rv,'rsvg_handle_new_from_data',p,[C.c_char_p,C.c_size_t,p]);proto(self.rv,'rsvg_handle_render_document',i,[p,p,C.POINTER(Rect),p]);proto(self.g,'g_object_unref',None,[p])
  self.surface={k:self.cr.cairo_image_surface_create(0 if k else 1,width,height) for k in (False,True)}
  self.cv={k:self.cr.cairo_create(v) for k,v in self.surface.items()}
 def render(self,svg,alpha=False):
  # Reuse prepared buffers. Never retain a handle or pixels across layers without copying.
  cr=self.cr; rv=self.rv;surface=self.surface[alpha];ctx=self.cv[alpha]
  cr.cairo_set_operator(ctx,1);cr.cairo_set_source_rgba(ctx,0,0,0,0 if alpha else 1);cr.cairo_paint(ctx);cr.cairo_set_operator(ctx,2)
  b=svg.encode('utf-8');handle=rv.rsvg_handle_new_from_data(b,len(b),None)
  if not handle:raise ValueError('Unable to build SVG')
  try:
   if not rv.rsvg_handle_render_document(handle,ctx,C.byref(Rect(0,0,self.w,self.h)),None):raise ValueError('Unable to draw SVG')
  finally:self.g.g_object_unref(handle)
  cr.cairo_surface_flush(surface);read=cr.cairo_image_surface_get_data(surface);stride=cr.cairo_image_surface_get_stride(surface)
  pic=Image.frombytes('RGBa' if alpha else 'RGB',(self.w,self.h),C.string_at(read,stride*self.h),'raw','BGRa' if alpha else 'BGRX',stride,1) if not alpha else None
  if not alpha:return pic
  # Cairo in-memory BGRA is premultiplied; Python's RGBa conversion restores exact straight-alpha for compositing.
  raw=C.string_at(read,stride*self.h)
  pixels=np.frombuffer(raw,dtype=np.uint8).reshape((self.h,stride))[:,:4*self.w].reshape((self.h,self.w,4))
  return Image.fromarray(pixels[:,:,[2,1,0,3]].copy(),mode='RGBa').convert('RGBA')
def centered(input,w,h):
 c=ImageOps.contain(input,(w,h),Image.Resampling.LANCZOS)
 out=Image.new('RGB',(w,h),'#142943');out.paste(c,((w-c.width)//2,(h-c.height)//2));return out
class Feed:
 def __init__(self,file,offset,w,h,kind):
  self.w,self.h=w,h;self.i=-1;self.last=None
  contain=f'scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x142943'
  vf=contain if kind=='contain_warm_neutral' else ('crop=444:444:0:0,'+contain if kind=='study_left_panel_crop' else f'scale={w}:{h}:force_original_aspect_ratio=increase:force_divisible_by=2,crop={w}:{h}')
  self.p=subprocess.Popen(['ffmpeg','-hide_banner','-v','error','-nostdin','-threads','2','-ss',f'{offset:.9f}','-i',str(file),'-map','0:v:0','-an','-vf',f'fps=30,{vf},setsar=1,format=rgb24','-c:v','rawvideo','-threads','1','-f','rawvideo','-'],stdout=subprocess.PIPE)
 def get(self,i):
  if i<self.i:raise ValueError('Unexpected backwards decode')
  while self.i<i:
   b=self.p.stdout.read(self.w*self.h*3)
   if len(b)!=self.w*self.h*3:
    if self.last is None or i-self.i>1:raise IOError(f'Unexpected movie exhaustion at sample {i}, only {self.i}')
    # FFmpeg end rounding from different source FPS may omit the last sample, which intentionally holds last real picture.
    self.i=i;break
   self.last=Image.frombytes('RGB',(self.w,self.h),b);self.i+=1
  return self.last.copy()
 def close(self):
  if self.p.poll() is None:self.p.terminate()
  self.p.stdout.close();self.p.wait()
class Project:
 def __init__(self,assets,idx,w=1920,h=1080):
  self.rt=Raster(w,h);self.w=w;self.h=h;self.assets=Path(assets);self.sub=readj(self.assets/'subset-index.json');self.id=idx
  self.j,self.ranges=derive();self.ss=self.j['shots'];self.starts=[s['start_frame'] for s in self.ss]
  self.fx={a['incoming']:a for a in readj('edit_fx/fx-edl.json')['effected_cuts']}
  self.v={x['id']:x for x in readj('edit/live-edl.json')['placement']};self.ph={x['id']:x for x in readj('edit/still-edl.json')['placement']}
  self.ov={x['id']:x for x in readj('overlays/overlay-edl.json')['slots']};self.asr=readj(self.assets/'audio/words.json')
  assert self.asr['voice_sha256']=='c1563d938219ad5795ad7614a8717589a6ce624b313811bdc09998bbbb1151dd'
  assert {s['id'] for s in self.ss if s['kind']=='G'}==set(SC)
  self.words={}
  for s in self.ss:
   a,b=s['start_frame']/30,s['end_frame']/30;q={}
   for w0 in self.asr['words']:
    x=w0['start']
    if x is not None and a-.04<=x<b+.04:q.setdefault(re.sub('[^a-z0-9]','',w0['word']),max(0,x-a))
   self.words[s['id']]=q
  self.live={};self.still={};self.end={}
 def get(self,s,n):
  k=s['id'];d=(s['end_frame']-s['start_frame'])/30;t=n/30
  if s['kind']=='G':return self.rt.render(SC[k](t,d,self.words[k]))
  if s['kind']=='V':
   el=self.v[k];p=self.sub['video'][k]
   if k not in self.live:self.live[k]=Feed(self.assets/p['file'],p['offset'],self.w,self.h,el['fit'])
   nxt=min(el['frames']-1,max(0,round(source_fraction(k,t/d)*d*30)))
   base=self.live[k].get(nxt)
  else:
   el=self.ph[k]
   if k not in self.still:
    raw=ImageOps.exif_transpose(Image.open(self.assets/'stills'/el['media_path'])).convert('RGB')
    self.still[k]=centered(raw,self.w,self.h) if el['fit']=='contain_preserve_original' or k in ('b109','b050') else ImageOps.fit(raw,(self.w,self.h),method=Image.Resampling.LANCZOS)
   base=self.still[k].copy()
  if k in RENDERERS:
   c=(self.ov[k]['cue_frame']-s['start_frame'])/30; o=optics(k,t,d,c);scale=o['scale'];X=self.w/1920;Y=self.h/1080
   px,py=o['pivot'][0]*X,o['pivot'][1]*Y
   if scale!=1:base=base.transform((self.w,self.h),Image.Transform.AFFINE,(1/scale,0,px-px/scale,0,1/scale,py-py/scale),Image.Resampling.BICUBIC)
   if 'front_patch' in o:
    x0,y0,x1,y1=[round(n*m) for n,m in zip(o['front_patch'],[X,Y,X,Y])];frag=base.crop((x0,y0,x1,y1));m=Image.new('L',frag.size);z=ImageDraw.Draw(m);z.rounded_rectangle((8,8,frag.width-8,frag.height-8),radius=17,fill=180);m=m.filter(ImageFilter.GaussianBlur(6*X));dx,dy=o['front_shift'];base.paste(frag,(x0+round(dx*X),y0+round(dy*Y)),m)
   base=Image.alpha_composite(base.convert('RGBA'),self.rt.render(RENDERERS[k](t,d,c),True)).convert('RGB')
  label=el.get('source_label')
  if label and k not in ('b001','b019','b068','b104','b116'):
   p=min(1.,t/.29,max(0,(d-t)/.14));y=989
   if k=='b109':y=984
   row=path(f'M103 {y-37}L103 {y+4}',stroke='#f2e7d0',width=3,opacity=p)+txt(121,y+2,label,33,'#09162d',660,stroke='#07162c',stroke_width=5,stroke_linejoin='round',opacity=p*.62)+txt(121,y,label,33,'#fdf2d9',660,opacity=p)
   base=Image.alpha_composite(base.convert('RGBA'),self.rt.render(ovframe(row),True)).convert('RGB')
  return base
 def image(self,n):
  i=bisect.bisect_right(self.starts,n)-1;s=self.ss[i];k=s['id'];local=n-s['start_frame']
  cur=self.get(s,local)
  effect=self.fx.get(k)
  if effect and local<effect['length_frames'] and effect['effect']!='clean_match_cut':
   prev=self.ss[i-1];old=prev['id']
   if old not in self.end:self.end[old]=self.get(prev,prev['end_frame']-prev['start_frame']-1)
   cur=composite(cur,self.end[old],effect['effect'],min(1.0,(local+1)/effect['length_frames']))
  retain={k,self.ss[i-1]['id'] if i else k}
  for a in list(self.live):
   if a not in retain:self.live.pop(a).close()
  for a in list(self.still):
   if a not in retain:self.still.pop(a)
  for a in list(self.end):
   if a not in retain:self.end.pop(a)
  return cur
 def close(self):
  for o in self.live.values():o.close()
def render(part,range_index,assets,outdir,proof=False):
 w,h=(640,360) if proof else (1920,1080)
 P=Project(assets,range_index,w,h);r=P.ranges[range_index-1]
 start=r['start']+part*CHECKPOINT;end=min(r['end'],start+CHECKPOINT)
 if start>=end:print('outside range, nothing to do');return
 if P.sub['range']!=r:raise ValueError('Wrong media subset for this range')
 outdir=Path(outdir);outdir.mkdir(parents=True,exist_ok=True)
 stem=f'r{range_index:02d}-p{part}'
 dest=outdir/(stem+'.mp4');meta=dest.with_suffix('.json')
 if dest.is_file() and meta.is_file():
  a=readj(meta)
  if a['start']==start and a['end']==end and a.get("sha256")==hashlib.sha256(dest.read_bytes()).hexdigest() and a.get("width")==w and video_frames(dest)==end-start:
   print('already verified checkpoint',stem);return
 tmp=outdir/(stem+'.pending.mp4')
 p=subprocess.Popen(['ffmpeg','-hide_banner','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-framerate','30','-i','-','-an','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','17','-profile:v','high','-g','60','-threads','2','-video_track_timescale','30000',str(tmp)],stdin=subprocess.PIPE)
 try:
  for i in range(start,end):
   im=P.image(i);p.stdin.write(im.tobytes()); 
   if i%100==0:print(f'Frame {i} / {end}',flush=True)
 finally:
  p.stdin.close();err=p.wait();P.close()
 if err:raise RuntimeError('Encoder failed')
 if video_frames(tmp)!=end-start:raise ValueError('Checkpoint produced a short range')
 tmp.replace(dest)
 writj(meta,{'start':start,'end':end,'frames':end-start,'index':range_index,'part':part,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'fps':30,'width':w,'height':h})
 print('New checkpoint',stem)
 if 'GITHUB_OUTPUT' in os.environ:
  with open(os.environ['GITHUB_OUTPUT'],'a') as f:f.write(f'created=true\ncheckpoint={stem}\n')
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--index',type=int,required=True);a.add_argument('--part',type=int,required=True);a.add_argument('--assets',required=True);a.add_argument('--output',default='render-parts');a.add_argument('--proof',action='store_true');n=a.parse_args();render(n.part,n.index,n.assets,n.output,n.proof)
