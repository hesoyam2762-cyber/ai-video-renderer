import os,subprocess,re,json,wave,math,sys
from pathlib import Path
import numpy as np
ROOT=Path.cwd()
T=json.loads(Path('timing.json').read_text())
N=T['frames']; D=N/30; S=24000
ANO=ROOT/'narration'
out=Path('delivery'); out.mkdir(exist_ok=True)
def run(*a,**kw):
 print('Run',a[0],*(a[1:4]),flush=True)
 return subprocess.check_output(a,**kw)
def probe(f):
 return json.loads(run('ffprobe','-v','error','-show_streams','-of','json',str(f)))['streams']

# 20 ranges are verified against actual encoded frame counts and exact non-overlap.
chunks=[]
for i in range(1,21):
 p=Path(f'render/{i}')
 audit=json.loads((p/'index.json').read_text()); assert audit
 cursor=N*(i-1)//20
 for lo,hi,_,_ in audit:
  assert lo==cursor and hi>lo,(i,lo,hi,cursor)
  f=p/f'{lo:07d}_{hi:07d}.mp4'
  v=probe(f)[0]
  assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',hi-lo), (str(f),v)
  chunks.append(f.absolute())
  cursor=hi
 assert cursor==N*i//20

# Score is original. Keep an unbroken quiet instrumental layer and accent only physical motion.
chords=[(55.0,82.407,110.0),(49.0,73.416,98.0),(58.27,87.307,116.54),(51.91,77.78,103.83)]
events=[s['start']/30 for s in T['scene_plan'] if s['mode'] in ('heater','requests','floor','virginia','bottleneck','check')]
noise=np.random.default_rng(907)
with wave.open('score.wav','wb') as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(S)
 for k in range(math.ceil(D)):
  t=k+np.arange(S)/S
  env=np.minimum(1,t/3)*np.clip((D-t)/4,0,1)
  ttl=np.zeros(S)
  for n,ch in enumerate(chords):
   envelope=.5+.5*np.cos((t/48-n*.25)*2*np.pi)
   for j,hz in enumerate(ch):
    ttl+=(.0115*(j+1)**-.5)*envelope*np.sin(2*np.pi*hz*t+.18*np.sin(t*.7+j))
  ttl *= env*(.83+.17*np.cos(t*2*np.pi/7))
  for ts in events:
   delta=t-ts
   ok=(delta>=0)&(delta<.44)
   ttl+=ok*.022*np.exp(np.minimum(0,-16*delta))*np.sin(2*np.pi*(178*delta-35*delta**2))
  right=ttl*.91+.0031*env*np.sin(2*np.pi*196*t+.1)
  f=np.clip(np.column_stack([ttl,right])*32767,-32760,32760).astype('<i2')
  w.writeframes(f.tobytes())

with open('concat.txt','w') as f:
 for x in chunks:f.write(f"file '{x}'\n")
master=out/'AVERO-AI-Power-Master.mp4'
run('ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i','concat.txt','-i',str(ANO/'voice.wav'),'-i','score.wav',
    '-filter_complex','[1:a]aresample=48000,dynaudnorm=f=250:g=13:m=2:p=0.8,volume=1.04,apad,aformat=channel_layouts=stereo,asplit=2[voice][key];[2:a]aresample=48000,volume=1.0[bed];[bed][key]sidechaincompress=threshold=0.035:ratio=3:attack=42:release=460[music];[voice][music]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.87:level=0:latency=1[a]',
    '-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',f'{D:.7f}',str(master))
v,a=probe(master)
assert int(v['nb_frames'])==N and abs(float(a['duration'])-D)<.06
run('ffmpeg','-v','error','-xerror','-i',str(master),'-map','0:v','-map','0:a','-f','null','-')
# Separate subtitles from exact source punctuation, assigned from the word alignment.
words=json.loads((ANO/'words.json').read_text())['words']
secs=json.loads(Path('sections.json').read_text())
if isinstance(secs,dict):secs=secs['sections']
tokens=re.findall(r"\b[\w][\w’']*[.,!?;:]?",' '.join(secs))
assert abs(len(words)-len(tokens))<3,(len(words),len(tokens))
def ts(v):
 ms=max(0,round(v*1000)); q,ms=divmod(ms,1000); mi,se=divmod(q,60); h,mi=divmod(mi,60)
 return f'{h:02d}:{mi:02d}:{se:02d},{ms:03d}'
subs=[];j=0
while j<len(words):
 a=j
 while a<len(words) and words[a]['start'] is None:a+=1
 if a==len(words):break
 k=min(j+12,len(words))
 for h in range(j+5,k):
  if tokens[h-1].endswith(('.', '?', '!')): k=h; break
 ends=[w['end'] for w in words[j:k] if w['end'] is not None]
 if ends:
  start=words[a]['start']; end=max(ends[-1], start+.25)
  txt=' '.join(tokens[j:k]); parts=txt.split()
  if len(txt)>48:
   pivot=min(range(1,len(parts)),key=lambda i:abs(len(' '.join(parts[:i]))-len(txt)*.5))
   txt=' '.join(parts[:pivot])+'\n'+' '.join(parts[pivot:])
  subs.append((start,end,txt))
 j=k
srt=out/'AVERO-AI-Power-English.srt'
lines=[]
for i,(a,b,txt) in enumerate(subs):
 b=min(b, subs[i+1][0]-.02) if i+1<len(subs) else b
 if b<=a:continue
 lines.append(f'{len(lines)+1}\n{ts(a)} --> {ts(b)}\n{txt}\n')
srt.write_text('\n'.join(lines)+'\n')
# Boundaries come from standalone thoughts, not from render shards.
bounds=[0]
starts=[s['start'] for s in T['scene_plan']]
for k in range(1,5):bounds.append(min(starts,key=lambda x:abs(x-N*k/5)))
bounds.append(N)
(Path('delivery')/'chapters.json').write_text(json.dumps(T['scene_plan'],indent=2))
(Path('delivery')/'delivery-bounds.json').write_text(json.dumps(bounds))
for i,(start,end) in enumerate(zip(bounds,bounds[1:]),1):
 seconds=(end-start)/30;target=int((18*1024*1024*8/seconds-76000)/1000);target=max(300,target)
 name=f'AVERO-AI-Power-{i:02d}-of-05.mp4'
 for p in (1,2):
  args=['ffmpeg','-v','error','-y','-ss',str(start/30),'-i',str(master),'-t',str(seconds),'-pix_fmt','yuv420p',
    '-c:v','libx264','-preset','fast','-threads','3','-b:v',f'{target}k','-pass',str(p),'-passlogfile',str(out/f'tmp{i}')]
  args+=['-an','-f','mp4','/dev/null'] if p==1 else ['-c:a','aac','-b:a','64k','-movflags','+faststart',str(out/name)]
  run(*args)
for f in out.glob('tmp*'):f.unlink()
