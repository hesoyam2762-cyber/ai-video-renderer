"""Normal and reduced-level decoding spot check at all seven cue windows."""
from faster_whisper import WhisperModel
from pathlib import Path
import json,re,subprocess,difflib,sys,wave
import numpy as np
r=Path('/tmp/mind-audio-proof');p=Path('edit_audio/final-audio-edl.json');j=json.loads(p.read_bytes())
model=WhisperModel(sys.argv[1] if len(sys.argv)>1 else 'base.en',device='cpu',compute_type='int8',cpu_threads=5)
(r/'asr').mkdir(exist_ok=True,parents=True)
allout=[]
for ix,fx in enumerate(j['cue_track']):
 t=max(0,fx['seconds']-2.4);d=5.8; result={}
 for mode,g in [('normal','0dB'),('quiet','-18dB')]:
  f=r/'asr'/f'{fx["shot"]}-{mode}.wav'
  subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(t),'-i','audio/mix-locked.wav','-t',str(d),'-af','volume='+g,'-ac','1','-ar','16000',str(f)],check=True)
  with wave.open(str(f),"rb") as wav:data=np.frombuffer(wav.readframes(wav.getnframes()),dtype="<i2").astype(np.float32)/32768
  ss,_=model.transcribe(data,language='en',beam_size=2,condition_on_previous_text=False)
  result[mode]=' '.join(x.text.strip() for x in ss)
 a=re.findall('[a-z0-9]+',result['normal'].lower());b=re.findall('[a-z0-9]+',result['quiet'].lower())
 r0=difflib.SequenceMatcher(a=a,b=b,autojunk=False).ratio()
 allout.append({'shot':fx['shot'],'speech_agreement':round(r0,3),'tokens_normal':len(a),'tokens_quiet':len(b),**result})
 print(allout[-1],flush=True)
 assert len(b)>=4 and r0>.72,(fx['shot'],r0)
j['normal_quiet_asr_check']=allout
p.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
