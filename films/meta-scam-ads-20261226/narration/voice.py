import base64, hashlib, io, json, os, re, wave, difflib, pathlib
import requests, numpy as np
from faster_whisper import WhisperModel
root=pathlib.Path('films/meta-scam-ads-20261226/narration')
blocks=json.loads((root/'blocks.json').read_text()); idx=int(os.environ['IDX'])
b=blocks[idx-1]; txt=b['text']; out=pathlib.Path('narration_output');out.mkdir(exist_ok=True)
raw=out/f'block_{idx:02d}.wav'
model_name='gemini-3.8-flash-lite-tts'
def writewav(pcm):
 with wave.open(str(raw),'wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(pcm)
def norm(s):return re.findall(r"[a-z0-9]+(?:'[a-z]+)?",s.lower().replace("’","'"))
if os.environ['MODE']=='generate':
 r=requests.post(f'https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent',headers={'x-goog-api-key':os.environ['GEMINI_API_KEY'],'Content-Type':'application/json'},json={'contents':[{'role':'user','parts':[{'text':txt}]}],'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':'Algenib'}}}}},timeout=1200)
 if not r.ok:
  err=r.json().get('error',{});(out/f'block_{idx:02d}_error.json').write_text(json.dumps({'status':r.status_code,'status_name':err.get('status'),'message':str(err.get('message'))[:1000]},ensure_ascii=False));raise RuntimeError('Google TTS error '+str(r.status_code)+': '+str(err.get('message'))[:500])
 j=r.json();c=j['candidates'][0];parts=[p['inlineData'] for p in c['content']['parts'] if 'inlineData' in p]
 if not parts:raise ValueError('Google returned no audio')
 pcm=b''
 for a in parts:
  x=base64.b64decode(a['data'])
  if x.startswith(b'RIFF'):
   with wave.open(io.BytesIO(x),'rb') as w:
    assert (w.getnchannels(),w.getsampwidth(),w.getframerate())==(1,2,24000);x=w.readframes(w.getnframes())
  elif 'rate=24000' not in a.get('mimeType','') or len(x)%2: raise ValueError('Unexpected PCM')
  pcm+=x
 writewav(pcm)
 (out/f'block_{idx:02d}_meta.json').write_text(json.dumps({'finishReason':c.get('finishReason'),'usage':j.get('usageMetadata',{}),'voice':'Algenib','model':model_name,'sample_count':len(pcm)//2,'duration_seconds':len(pcm)/48000,'requests':1},indent=2))
 print('block',idx,'seconds=',len(pcm)/48000,flush=True)
else:
 with wave.open(str(raw),'rb') as w:
  pcm=w.readframes(w.getnframes())
 a=np.frombuffer(pcm,'<i2').astype(np.float32)/32768
 n=2*(len(a)//3); t=np.arange(n,dtype=np.float64)*1.5; i=t.astype(np.int64); f=(t-i).astype(np.float32); signal=(a[i]*(1-f)+a[np.minimum(i+1,len(a)-1)]*f).astype(np.float32)
 model=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=4)
 segs,info=model.transcribe(signal,language='en',beam_size=5,word_timestamps=True,condition_on_previous_text=False,temperature=0.0,vad_filter=False)
 words=[{'word':w.word.strip(),'start':round(w.start,3),'end':round(w.end,3),'confidence':round(w.probability,3)} for s in segs for w in s.words or []]
 trans=' '.join(x['word'] for x in words)
 score=difflib.SequenceMatcher(None,norm(txt),norm(trans),autojunk=False).ratio()
 (out/f'block_{idx:02d}.json').write_text(json.dumps({'id':idx,'score':score,'text':txt,'transcription':trans,'duration_seconds':len(pcm)/48000,'sample_count':len(pcm)//2,'words':words,'sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'voice':'Algenib','model':model_name,'language':'en'},ensure_ascii=False,indent=2))
 print('block',idx,'score',score,'words',len(words),flush=True)
 if score<.8:raise RuntimeError('Whisper below 80%; preserve original and inspect')
