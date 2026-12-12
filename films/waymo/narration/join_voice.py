from pathlib import Path
import hashlib,json,subprocess,wave
import numpy as np
p=Path('locked');sr=24000;blocks=[]
for i in range(1,4):
 q=p/f'act-{i}.wav';m=json.loads((p/f'act-{i}.json').read_text())
 assert m['voice']=='Algenib' and m['model']=='gemini-3.8-flash-tts'
 assert hashlib.sha256(q.read_bytes()).hexdigest()==m['final_sha256']
 norm=p/f'level-act-{i}.wav'
 subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(q),'-af','loudnorm=I=-19:LRA=11:TP=-2.5','-ar',str(sr),'-ac','1','-c:a','pcm_s16le',str(norm)],check=True)
 with wave.open(str(norm),'rb') as w: blocks.append(np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').copy())
# Add a modest pause only at the two thought boundaries; never stretch the voice.
samples=[];join_points=[]
for i,b in enumerate(blocks):
 if i:
  samples.append(np.zeros(round(.22*sr),dtype='<i2'));join_points.append(sum(map(len,samples))/sr)
 samples.append(b)
with wave.open(str(p/'voice.wav'),'wb') as w:w.setparams((1,2,sr,0,'NONE','not compressed'));w.writeframes(np.concatenate(samples).tobytes())
(p/'joins.json').write_text(json.dumps(join_points))
