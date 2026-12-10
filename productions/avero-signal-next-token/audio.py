import os,re,sys,wave,subprocess,json
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel

src=Path(__file__).parent
def run(*a): subprocess.run(a,check=True)
rate=48000
raw='take.wav'
with wave.open(raw) as f:
 duration=f.getnframes()/f.getframerate()
if duration>29.0:
 run('ffmpeg','-hide_banner','-loglevel','error','-y','-i',raw,'-af',f'atempo={duration/28.3:.5f}','-ar',str(rate),'-ac','1','timed.wav')
else:
 run('ffmpeg','-hide_banner','-loglevel','error','-y','-i',raw,'-ar',str(rate),'-ac','1','timed.wav')
wanted=[('coffee',r'кофе',1,5),('tokens',r'разбива',5,10),('scores',r'оценива',10,16),('choice',r'выбира',16,23),('final',r'ответ',23,30)]
textref=re.findall(r'[а-яё]+', (src/'voice.txt').read_text().lower())
from difflib import SequenceMatcher
for mdl in ['small','medium']:
 model=WhisperModel(mdl,device='cpu',compute_type='int8',cpu_threads=4)
 segments,info=model.transcribe('timed.wav',language='ru',word_timestamps=True,beam_size=5,vad_filter=False,initial_prompt='Языковая модель, токен, токены, контекст, нейросеть.')
 words=[{'word':w.word.strip(),'start':w.start,'end':w.end} for seg in segments for w in (seg.words or [])]
 hyp=[v for x in words for v in re.findall(r'[а-яё]+',x['word'].lower())]
 sim=SequenceMatcher(None,[w.replace('ё','е') for w in textref],[w.replace('ё','е') for w in hyp]).ratio()
 print('WHISPER',mdl,sim,' '.join(hyp),flush=True)
 if sim >= .87 and all(any(re.search(pat,x['word'],re.I) for x in words) for _,pat,_,_ in wanted): break
 del model
assert sim>=.87 and len(words)>50, (sim,hyp)
cue={}
for tag,pat,l,h in wanted:
 hit=next((x for x in words if x['start']>=l-.8 and x['start']<=h+1.4 and re.search(pat,x['word'],re.I)),None)
 if hit is None: hit=next((x for x in words if x['start']>=l and x['start']<h),None)
 assert hit is not None, (tag,words)
 cue[tag]=round(hit['start']+.32,3)
assert cue['coffee']<cue['tokens']<cue['scores']<cue['choice']<cue['final']<29
Path('cue.json').write_text(json.dumps(cue))
Path('alignment.json').write_text(json.dumps(dict(words=words,match=sim,cue=cue),ensure_ascii=False,indent=2))
run('ffmpeg','-hide_banner','-loglevel','error','-y','-i','timed.wav','-af','highpass=f=75,dynaudnorm=f=250:g=7,volume=1.04','voice-clean.wav')
with wave.open('voice-clean.wav') as f: voice=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(np.float32)/32768.0
n=30*rate;t=np.arange(n,dtype='float64')/rate
smooth=np.minimum(1,t/.5)*np.minimum(1,(30-t)/.8)
chords=[(55.0,82.4,110.0),(49.0,73.4,98.0),(61.7,92.5,123.5),(55.0,82.4,110.0)]
bed=np.zeros(n)
for i,freqs in enumerate(chords):
 u=t-i*7.5; env=np.clip(u/1.35,0,1)*np.clip((8.8-u)/1.35,0,1)
 for f,g in zip(freqs,[.019,.011,.008]):
  bed+=g*env*(np.sin(2*np.pi*f*t)+.21*np.sin(2*np.pi*2*f*t+.4))
bed*=smooth
for j,k in enumerate(['tokens','scores','choice','final']):
 u=t-cue[k]; ok=(u>=0)&(u<.62)
 z=u[ok];bed[ok]+=.05*np.sin(2*np.pi*(515+125*j)*z)*np.minimum(z/.009,1)*np.exp(-8*z)
left=bed.copy();right=bed.copy()
i=round(.32*rate);count=min(len(voice),n-i)
left[i:i+count]+=voice[:count]*.90;right[i:i+count]+=voice[:count]*.90
a=np.stack((left,right),axis=1);gain=min(1.,.945/max(np.abs(a).max(),.01));data=(np.clip(a*gain,-1,1)*32767).astype('<i2')
with wave.open('mix.wav','wb') as f: f.setnchannels(2);f.setsampwidth(2);f.setframerate(rate);f.writeframes(data.tobytes())
print('cue',cue,'match',sim,'voice seconds',len(voice)/rate)
