"""Probe the tracked, separate overlay, plus the real picture underneath it."""
import os,sys,io,json,hashlib,subprocess
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFilter
from concurrent.futures import ThreadPoolExecutor
from inside_frame import RENDERERS,optics
Q=Path('/tmp/mind-o');P=Q/'proof';P.mkdir(exist_ok=True,parents=True)
os.environ['XDG_CACHE_HOME']='/tmp/avero-font-cache'
plan=Path('timeline-plan.json')
j=json.loads(plan.read_bytes())
ids={s['id']:s for s in j['shots'] if s.get('planned_overlays')}
assert set(ids)==set(RENDERERS)
names={'Действие и отклик в одном кадре','Раскрытие масштаба','Техническая схема скрытого процесса','Пропорция до цифры','Сравнение в одном ракурсе'}
required={}
in_source={'b001':.4,'b057':1.80,'b143':12.40}
def getbase(k,t):
 if k in in_source:
  frames=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-ss',str(in_source[k]+t),'-i',str(Q/'vid'/f'{k}.mp4'),'-map','0:v:0','-vf','scale=640:360','-frames:v','1','-c:v','png','-threads','1','-f','image2pipe','-'])
  return Image.open(io.BytesIO(frames)).convert('RGBA')
 p=next(iter((Q/'img').glob(k+'.*')))
 im=Image.open(p).convert('RGBA')
 if k=='b109':
  fit=ImageOps.contain(im,(640,360)); dest=Image.new('RGBA',(640,360),'#12263d');dest.paste(fit,((640-fit.width)//2,(360-fit.height)//2));return dest
 return ImageOps.fit(im,(640,360),method=Image.Resampling.LANCZOS)
def render_sample(k,t,d,c,i):
 fon=getbase(k,t)
 o=optics(k,t,d,c)
 scale=o['scale'];px,py=(x/3 for x in o['pivot'])
 if scale!=1:
  fon=fon.transform((640,360),Image.Transform.AFFINE,(1/scale,0,px-px/scale,0,1/scale,py-py/scale),Image.Resampling.BICUBIC)
 if 'front_patch' in o:
  x0,y0,x1,y1=[int(x/3) for x in o['front_patch']]
  patch=fon.crop((x0,y0,x1,y1));m=Image.new('L',patch.size);d2=ImageDraw.Draw(m);d2.rounded_rectangle((4,4,patch.width-4,patch.height-4),radius=6,fill=220);m=m.filter(ImageFilter.GaussianBlur(2.2));px,py=o['front_shift']
  fon.paste(patch,(x0+int(px/3),y0+int(py/3)),m)
 p=(P/f'{k}-{i}.svg');p.write_text(RENDERERS[k](t,d,c))
 png=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(p),'-vf','scale=640:360,format=rgba','-frames:v','1','-c:v','png','-threads','1','-f','image2pipe','-'])
 ov=Image.open(io.BytesIO(png)).convert('RGBA')
 coverage=sum(ov.getchannel('A').histogram()[41:])/(640*360)
 if coverage>.36:raise ValueError(f'{k} masks too much of real footage {coverage}')
 image=Image.alpha_composite(fon,ov).convert('RGB')
 return image,round(coverage,5)
def make(s):
 k=s['id'];d=(s['end_frame']-s['start_frame'])/30;c=max(0.0,min(d-.35,s['planned_overlays'][0]['time_seconds']-s['start_frame']/30))
 ts=sorted(set([max(.033,c-.13),min(d-.17,max(.72,c+.60)),min(d-.13,max(d*.79,c+1.18))]))
 res=[render_sample(k,t,d,c,i) for i,t in enumerate(ts)]
 return k,s,c,ts,res
with ThreadPoolExecutor(max_workers=5) as pool:r=list(pool.map(make,ids.values()))
for offset in range(0,len(r),6):
 b=r[offset:offset+6];im=Image.new('RGB',(965,196*len(b)),'#202b42');dr=ImageDraw.Draw(im)
 for i,(k,s,c,ts,res) in enumerate(b):
  y=i*196;dr.text((7,y+3),f'{k}  '+ ' | '.join(f'{t:.2f}s' for t in ts),fill='white')
  for j,(f,_) in enumerate(res):im.paste(f.resize((320,180)),(j*321,y+16))
 im.save(P/f'overlay-QC-{offset//6}.jpg',quality=84)
out={'timeline_plan_sha256':hashlib.sha256(plan.read_bytes()).hexdigest(),'status':'verified_placement','frame_canvas':[1920,1080],'layer':'only overlays over closed V/P layer','probe_count':sum(len(z[-1]) for z in r),'slots':[]}
meaning={'b057':'The driver’s hand turns the actual wheel in the same take; choose visual emphasis from hand to rim.','b068':'A stable tissue landmark grows from a cropped field to reveal the complete actual section around it.','b073':'A local perspective stack shows the abstract step from aligned sections to reconstruction, while actual EM image remains.','b079':'Three nested samples of one out of a hundred produce an order-of-magnitude one-in-a-million volume intuition before the number appears.','b116':'The same microscope field stays still and only its annotated region is revealed; this does not claim a pig before/after comparison.'}
for k,s,c,ts,res in r:
 p=s['planned_overlays'][0];typ=p['technique']
 out['slots'].append({'id':k,'start_frame':s['start_frame'],'end_frame_exclusive':s['end_frame'],'cue_frame':round((s['start_frame']/30+c)*30),'cue_time_seconds':round(s['start_frame']/30+c,4),'cue_word':p['word'],'technique':typ,'clarifies':meaning.get(k,p['pass']),'reference':p['reference'],'opacity_checked':[y for _,y in res],'probe_local_seconds':[round(t,4) for t in ts]})
assert {x['technique'] for x in out['slots'] if x['technique'] in names}==names
Path('overlays/overlay-edl.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(f"{len(r)} positions and {out['probe_count']} composite timing samples; all five exact techniques assigned.")
