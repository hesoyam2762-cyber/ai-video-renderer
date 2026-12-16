from pathlib import Path
import json,re,difflib,subprocess,wave,math,sys
import numpy as np
from faster_whisper import WhisperModel
root=Path(sys.argv[1]);root.mkdir(parents=True,exist_ok=True)
src=Path(sys.argv[2])
script=json.loads((Path(__file__).parent/'sections.json').read_text())
def tok(v):return re.findall(r'[^\W_]+',v.lower().replace("ё","е"))
expected=tok(" ".join(script["sections"]))
raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(src),'-ac','1','-ar','16000','-f','f32le','-'])
x=np.frombuffer(raw,dtype='<f4').copy()
segments,_=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4).transcribe(x,language='ru',word_timestamps=True,beam_size=5,vad_filter=True,condition_on_previous_text=False)
obs=[]
for s in segments:
 print(s.start,s.end,s.text,flush=True)
 for w in s.words or ():
  for word in tok(w.word):obs.append((word,w.start,w.end))
hit={}
for a,b,n in difflib.SequenceMatcher(None,expected,[i[0] for i in obs],autojunk=False).get_matching_blocks():
 for j in range(n):hit[a+j]=obs[b+j]
assert len(hit)>=len(expected)*.94,(len(hit),len(expected))
assert all(i in hit for i in (0,1,2,len(expected)-1)),hit
start=max(0,hit[0][1]-.12); end=hit[len(expected)-1][2]+.16
if end-start>28.95:
 # The narration is shorter if the final complete catchphrase is omitted;
 # the visual summary still carries the result. Do not speed up Algenib.
 cut=len(expected)-len(tok(script['sections'][-1]))
 assert cut-1 in hit
 end=hit[cut-1][2]+.13
assert 10<end-start<29.15,(start,end)
def cue(word,baseline):
 opts=[hit[i][1]-start for i,v in enumerate(expected) if v==word and i in hit and hit[i][1]-start>baseline]
 assert opts,(word,baseline)
 return max(0,opts[0])
intro=min(5.5,max(2.3,cue('конце',.4)-.14))
ball=cue('шарик',intro)
ink=cue('чернила',ball+1)
roll=cue('катится',ink+.6)
endshot=min(27.5,max(roll+3.4,end-start-2.8))
assert 0<intro<ball<ink<roll<endshot<30,(intro,ball,ink,roll,endshot)
(root/'timing.json').write_text(json.dumps(dict(intro=intro,ball=ball,ink=ink,roll=roll,end=endshot,script_coverage=len(hit)/len(expected))))
print((root/'timing.json').read_text(), 'trim',start,end,flush=True)
sr=48000; duration=30; n=sr*duration
t=np.arange(n)/sr
score=np.zeros(n)
for j in range(20):
 at=round((.50+j*1.48)*sr)
 if at>=n:break
 local=np.arange(min(n-at,round(sr*.9)))/sr
 f=[261.63,329.63,392.0,440,349.23,293.66][j%6]
 score[at:at+len(local)]+=.17*np.minimum(local/.014,1)*np.exp(-5.3*local)*(np.sin(2*np.pi*f*local)+.22*np.sin(4*np.pi*f*local))
# Delicate measurement ticks under the narration, no speech or synthetic crowd.
for u in (intro,ink,roll,endshot):
 a=round(u*sr); z=np.arange(min(n-a,4800))/sr
 score[a:a+len(z)]+=.035*np.sin(2*np.pi*1520*z)*np.exp(-50*z)*np.minimum(z/.004,1)
score*=np.minimum(t/.4,1)*np.minimum((duration-t)/.8,1)
with wave.open(str(root/'bed.wav'),'wb') as w:
 w.setparams((1,2,sr,n,'NONE','not compressed'));w.writeframes((np.clip(score,-1,1)*32767).astype('<i2').tobytes())
def ff(*o):subprocess.run(['ffmpeg','-v','error','-nostdin','-y',*o],check=True)
ff('-ss',f'{start:.6f}','-to',f'{end:.6f}','-i',str(src),'-i',str(root/'bed.wav'),'-filter_complex','[0:a]aresample=48000,loudnorm=I=-16:LRA=8:TP=-2.5,aresample=48000,apad=whole_dur=30[v];[1:a]loudnorm=I=-37:LRA=9:TP=-8,aresample=48000[m];[v][m]amix=inputs=2:duration=first:normalize=0,atrim=duration=30,alimiter=limit=0.8:level=false:latency=true[a]','-map','[a]','-c:a','aac','-b:a','160k',str(root/'mix.m4a'))
