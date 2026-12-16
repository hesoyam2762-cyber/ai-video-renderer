"""Verify every rendered frame then join the single full-length timeline."""
import bisect, hashlib, json, os, re, subprocess, sys
from pathlib import Path
from verify_media import readj,writj
from ranges import CHECKPOINT,derive
F=30
def shell(*args):subprocess.run(args,check=True)
def out(*args):return subprocess.check_output(args)
def probe(path,*args):
 return json.loads(out('ffprobe','-v','error',*args,'-of','json',str(path)))
def verified(path,n):
 z=probe(path,'-select_streams','v:0','-show_packets','-show_streams','-show_entries','stream=width,height,time_base:packet=pts')
 q=z['streams'][0]
 return q['width']==1920 and q['height']==1080 and q['time_base']=='1/30000' and sorted(int(i['pts']) for i in z['packets'])==list(range(0,n*1000,1000))
def srtwords(p):
 z=readj(p)
 if isinstance(z,dict) and 'words' in z:return z['words']
 if isinstance(z,list):return z
 return [w for s in z['segments'] for w in s['words']]
def aligned_captions(words):
 # Whisper may return verified words without token-level timestamps.
 # Retain this text with an adjacent spoken cue instead of inventing word times.
 rows=[];pending=[];untimed=0
 for word in words:
  t=(word.get('word') or word.get('text') or '').strip()
  if not t:continue
  start,end=word.get('start'),word.get('end')
  if start is None or end is None or float(end)<=float(start):
   pending.append(t);untimed+=1;continue
  start,end=float(start),float(end)
  if rows and start<rows[-1]['end']:
   start=rows[-1]['end']
   if end<=start:pending.append(t);untimed+=1;continue
  if pending:
   if rows and start-rows[-1]['end']<.35:
    rows[-1]['word']+=' '+' '.join(pending)
   else:t=' '.join(pending+[t])
   pending=[]
  rows.append({'word':t,'start':start,'end':end})
 if pending:
  if not rows:raise ValueError('Missing all caption timestamps')
  rows[-1]['word']+=' '+' '.join(pending)
 assert sum(len(x['word'].split()) for x in rows)==sum(len((w.get('word') or w.get('text') or '').split()) for w in words)
 print(f'Subtitles retained {untimed} unaligned tokens on adjacent verified cues.',flush=True)
 return rows
def srt(outdir):
 def ts(t):
  milli=round(float(t)*1000);sec,m=divmod(milli,1000);h,sec=divmod(sec,3600);mm,sec=divmod(sec,60);return f'{h:02d}:{mm:02d}:{sec:02d},{m:03d}'
 lines=[];g=[];last=-1
 def flush():
  if g:
   a,b=float(g[0]['start']),float(g[-1]['end'])
   if b>a:lines.append(f'{len(lines)+1}\n{ts(a)} --> {ts(b)}\n'+' '.join((w.get('word') or w.get('text') or '').strip() for w in g).strip())
   g.clear()
 for w in aligned_captions(srtwords('mix/words.json')):
  a,b=float(w['start']),float(w['end'])
  t=(w.get('word') or w.get('text') or '').strip()
  if not t or b<=a or a<last-.025:continue
  if g and (a-float(g[-1]['end'])>.35 or b-float(g[0]['start'])>4.0 or sum(len((x.get('word') or x.get('text') or '').strip())+1 for x in g)+len(t)>65):flush()
  g.append(w);last=b
  if len(g)>=4 and re.search(r'[?!.][”"’]?$' ,t):flush()
 flush(); assert lines
 (outdir/'AVERO-Mind-Uploading.en.srt').write_text('\n\n'.join(lines)+'\n')
def main():
 j,rs=derive()
 chunks=Path('render-parts').resolve();final=Path('final').resolve();preview=Path('five-parts').resolve()
 final.mkdir(exist_ok=True);preview.mkdir(exist_ok=True)
 listing=['ffconcat version 1.0'];expect=0
 for r in rs:
  for no in range(r['parts']):
   s=r['start']+no*CHECKPOINT;e=min(r['end'],s+CHECKPOINT)
   p=chunks/f"r{r['index']:02d}-p{no}.mp4"
   m=readj(p.with_suffix('.json'))
   assert (s,e)==(m['start'],m['end']) and expect==s and m['frames']==e-s,(p,s,e,m)
   assert hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()==m['sha256'],p
   assert verified(p,e-s),p
   listing+=["file '"+str(p)+"'",f'duration {(round(e*1e6/F)-round(s*1e6/F))/1e6:.6f}']
   expect=e
 assert expect==j['frame_count']
 c=Path('join.txt'); c.write_text('\n'.join(listing)+'\n')
 master=final/'AVERO-Mind-Uploading.mp4'; opts=['-f','concat','-safe','0','-i','join.txt','-i','mix/mix-locked.wav','-map','0:v:0','-map','1:a:0']
 common=['-c:a','aac','-b:a','192k','-movflags','+faststart','-video_track_timescale','30000',str(master)]
 prefix=['ffmpeg','-hide_banner','-v','error','-y']
 shell(*prefix,*opts,'-c:v','copy',*common)
 fallback=False
 if not verified(master,expect):
  fallback=True
  shell(*prefix,*opts,'-vf','settb=1/30000,setpts=N*1000','-r','30','-fps_mode','cfr','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',*common)
  assert verified(master,expect),'Master still has irregular frame timestamps'
 else:print('Joined without video re-encoding.',flush=True)
 a=probe(master,'-select_streams','a:0','-show_streams')['streams'][0];assert a['codec_name']=='aac' and a['sample_rate']=='48000' and a['channels']==2 and abs(float(a['duration'])-expect/F)<0.025
 shell('ffmpeg','-hide_banner','-v','error','-xerror','-i',str(master),'-map','0:v:0','-map','0:a:0','-f','null','-')
 srt(final)
 edge=[s['start_frame'] for s in j['shots']]
 targets=[round(i*expect/5) for i in (1,2,3,4)]
 splits=[min(edge,key=lambda x:abs(x-t)) for t in targets]
 cuts=[0]+splits+[expect]
 rows=[]
 for i,(a,b) in enumerate(zip(cuts,cuts[1:]),1):
  p=preview/f'AVERO-Mind-Uploading-{i}-of-5.mp4'
  sec=(b-a)/F
  vb=round(8*19_000_000/sec/1000)-95
  for _ in range(3):
   shell(*prefix,'-ss',f'{a/F:.6f}','-i',str(master),'-t',f'{sec:.6f}','-vf','scale=640:360:flags=lanczos','-c:v','libx264','-preset','fast','-b:v',f'{vb}k','-maxrate',f'{vb}k','-bufsize',f'{2*vb}k','-c:a','aac','-b:a','80k','-movflags','+faststart',str(p))
   if p.stat().st_size<=19_500_000:break
   vb=int(vb*.88)
  assert p.stat().st_size<=19_500_000
  rows.append(dict(start=a,end=b,bytes=p.stat().st_size,name=p.name))
 wav=probe('mix/mix-locked.wav','-select_streams','a:0','-show_streams')['streams'][0]
 assert int(wav['duration_ts'])==44942400 and wav['sample_rate']=='48000'
 meta=dict(frames=expect,fps=F,duration=expect/F,dimensions=[1920,1080],audio_samples=int(wav['duration_ts']),actual_sha256=hashlib.file_digest(open(master,'rb'),'sha256').hexdigest(),final_reencode=fallback,review_parts=rows)
 writj(final/'render-verification.json',meta);print(json.dumps(meta))
if __name__=='__main__':main()
