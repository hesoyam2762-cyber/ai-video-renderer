"""Conform the two aligned recordings, then deliver exact five complete sections and separate captions."""
from pathlib import Path
import math,json,sys,wave,subprocess,re,bisect
import numpy as np
intro,body,a1,a2,iw,bw,tl,ep,folder=map(Path,sys.argv[1:])
folder.mkdir(exist_ok=True,parents=True)
spec=json.loads(tl.read_text()); bodywords=json.loads(bw.read_text()); intro_words=json.loads(iw.read_text())
FPS=30; RATE=24000; offset=1719
def wavf(p):
 with wave.open(str(p),'rb') as w:
  assert (w.getframerate(),w.getsampwidth(),w.getnchannels())==(RATE,2,1)
  return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768
def pcm(a,p,cols=1):
 t=np.clip(a,-.994,.994)
 if cols==2:t=np.column_stack([t,t])
 with wave.open(str(p),'wb') as w:w.setparams((cols,2,RATE,len(t),'NONE','not compressed'));w.writeframes((t*32767).astype('<i2').tobytes())
def run(args):return subprocess.check_output(['ffmpeg','-nostdin','-v','error','-y']+args)
def norm(a,compress=False):
 # Deterministic loudness adjustment without substituting a voice or time-stretching words.
 a=a.copy();pow0=np.mean(a*a)
 if pow0>0:a*=min(1.15,.095/max(.001,pow0**.5))
 p=np.max(np.abs(a))
 if p>.84:a*=.84/p
 return a
A=[]
for p,n in zip([a1,a2],spec['block_frames']):
 a=wavf(p);q=n*(RATE//FPS);assert 0<=q-len(a)<RATE//FPS+3,(len(a),q)
 A.append(np.pad(a,(0,q-len(a))))
voice=np.concatenate(A)
intro_raw=run(['-i',str(intro),'-map','0:a:0','-af','pan=mono|c0=0.5*FL+0.5*FR','-ar',str(RATE),'-f','s16le','pipe:1'])
head=np.frombuffer(intro_raw,'<i2').astype(np.float32)/32768
HN=offset*(RATE//FPS);head=np.pad(head[:HN],(0,max(0,HN-len(head))))
# Main continuous instrumental bed with restrained motif changes across chapters (original).
N=len(voice); t=np.arange(N)/RATE; bed=np.zeros(N,np.float32); beat=60/73
sets=[[43,55,62,65],[46,53,60,65],[48,55,62,67],[41,53,57,64],[43,55,60,62],[45,52,60,67]]
for ci,ch in enumerate(spec['chapters']):
 st=ch['start']/FPS; en=(spec['chapters'][ci+1]['start'] if ci+1<len(spec['chapters']) else spec['frames'])/FPS
 for i in np.arange(max(0,st-.2),en,beat*8):
  a=int(i*RATE);b=min(N,a+int(beat*9*RATE));tt=t[a:b]-i
  for k,n in enumerate(sets[ci]):
   f=440*2**((n-69)/12)
   e=np.sin(np.pi*np.clip(tt/(beat*9),0,1))**1.25
   bed[a:b]+=e*(np.sin(2*np.pi*f*tt+.21*np.sin(2*np.pi*.17*tt))+.22*np.sin(2*np.pi*2*f*tt+k))*.0038
rng=np.random.default_rng(20261215)
hits=[(s['start'], 'rise' if s['kind']=='still' else 'light' if s['kind']=='motion' else 'pass') for s in spec['scenes']]
for f,se in hits:
 a=f*800;b=min(N,a+round(RATE*.22));tt=(t[a:b]-a/RATE)
 if len(tt)==0:continue
 if se=='rise':sig=np.sin(2*np.pi*(93*tt+1220*tt**2))*.006
 elif se=='light':sig=np.sin(2*np.pi*(171*tt-113*tt**2))*.010
 else:sig=rng.uniform(-1,1,len(tt))*.006
 bed[a:b]+=(1-np.exp(-tt*120))*np.exp(-tt*21)*sig
strides=np.sqrt(np.convolve(voice[::120]**2,np.ones(10)/10,mode='same'));level=np.interp(np.arange(N),np.arange(len(strides))*120,strides)
bed*=1-.62*np.clip(level/.15,0,1)
bed*=np.clip(t/.38,0,1)*np.clip((t[-1]-t)/.38,0,1)
body_sound=norm(voice)+bed
pcm(np.concatenate([head,body_sound]),folder/'mix.wav',2)
seq=folder/'approved-plus-body.txt';seq.write_text(f"file '{intro.resolve()}'\nfile '{body.resolve()}'\n")
master=folder/'AVERO-Bank-Fraud-1080p-master.mp4'
run(['-safe','0','-f','concat','-i',str(seq),'-i',str(folder/'mix.wav'),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(master)])
F=spec['frames']+offset
raw_total=float(json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','json',master]))['format']['duration'])
assert abs(raw_total-F/FPS)<.12,(raw_total,F/FPS)
# Cut into five near-even approval files at actual editorial boundaries.
chapter=[r['start']+offset for r in spec['chapters']]; boundaries=[s['start']+offset for s in spec['scenes']]
cuts=[0]
for k in range(1,5):
 goal=F*k/5; es=[x for x in boundaries if x>cuts[-1]+FPS*60 and abs(x-goal)<FPS*37]
 assert es
 cuts.append(min(es,key=lambda x:abs(x-goal)-(FPS*5 if x in chapter else 0)))
cuts.append(F)
def srt_stamp(t):
 ds=int(round(t*1000));s,ms=divmod(ds,1000);h,s=divmod(s,3600);m,s=divmod(s,60);return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'
def sub_words(d,fl=False):
 seq=d['words'] if isinstance(d,dict) else d
 for x in seq:
  if x['start'] is None and x['end'] is None:
   yield dict(word=x['word'],start=None,end=None)
  elif fl:yield dict(word=x['word'],start=(x['start']+offset)/FPS,end=(x['end']+offset)/FPS)
  else:yield x
def actual_words(original,wordseq):
 # Preserve script punctuation; use the measured interval for each token, including ASR-normalized numbers.
 words=re.findall(r"[\w]+(?:['’][\w]+)*[.,:;!?]?",original)
 norm=lambda t: re.sub(r"[^\w']","",t.lower().replace("’","'"))
 z=list(wordseq)
 if len(words)==len(z) and all(norm(a)==norm(b['word']) for a,b in zip(words,z)):
  for a,b in zip(words,z):b['word']=a
 # Any unaligned individual token is bounded by the previous/next verified cue, never used for frame anchors.
 for i,b in enumerate(z):
  if b['start'] is None:
   l=next((z[j]['end'] for j in range(i-1,-1,-1) if z[j]['end'] is not None),0)
   r=next((z[j]['start'] for j in range(i+1,len(z)) if z[j]['start'] is not None),l+.1)
   b['start'],b['end']=l,max(l,min(r,l+.35))
 return z
orig_i=json.loads((ep.parent/'narration'/'sections.json').read_text())['sections'][0]
chapters=json.loads((ep/'chapters.json').read_text()); orig_b=' '.join(z[1] for z in chapters)
Z=actual_words(orig_i,list(sub_words(intro_words)))+actual_words(orig_b,list(sub_words(bodywords,True)))
caps=[];row=[]
for v in Z:
 if row and (sum(len(i['word'])+1 for i in row)+len(v['word'])>82 or v['end']-row[0]['start']>5.3 or v['start']-row[-1]['end']>.36 or (len(row)>=4 and row[-1]['word'].endswith(('.', '?','!')))):
  caps.append(row);row=[]
 row.append(v)
if row:caps.append(row)
lines=[]
for j,row in enumerate(caps,1):
 a=row[0]['start']; end=row[-1]['end']; nexta=caps[j][0]['start'] if j<len(caps) else end+.15
 end=max(a+.1,min(nexta,end+.09))
 if end<=a:continue
 out=[];cur=''
 for v in row:
  word=v['word']
  if cur and len(cur)+len(word)+1>42:out.append(cur);cur=''
  cur+=(' ' if cur else '')+word
 if cur:out.append(cur)
 lines.append(f'{j}\n{srt_stamp(a)} --> {srt_stamp(end)}\n'+'\n'.join(out))
(folder/'AVERO-Bank-Fraud.en.srt').write_text('\n\n'.join(lines)+'\n')
for i,(a,b) in enumerate(zip(cuts,cuts[1:]),1):
 seconds=(b-a)/FPS;p=folder/f'AVERO-Bank-Fraud-Part-{i:02d}-of-05.mp4'
 kb=int(18.9*1024*1024*8/seconds/1000)-123
 args=['-ss',str(a/FPS),'-i',str(master),'-t',str(seconds),'-frames:v',str(b-a),'-map','0:v:0','-map','0:a:0','-c:v','libx264','-preset','medium','-b:v',f'{kb}k','-maxrate',f'{kb}k','-bufsize',f'{kb*2}k','-pix_fmt','yuv420p','-c:a','aac','-b:a','112k','-movflags','+faststart',str(p)]
 run(args)
 assert p.stat().st_size<20*1024*1024,(p,p.stat().st_size)
 run(['-xerror','-i',str(p),'-f','null','-'])
v=dict(frames=F,master_bytes=master.stat().st_size,seconds=F/FPS,part_frames=cuts,chapters=spec['chapters'],ratios=spec['ratios'])
(folder/'verification.json').write_text(json.dumps(v,indent=2)); print(json.dumps(v))
