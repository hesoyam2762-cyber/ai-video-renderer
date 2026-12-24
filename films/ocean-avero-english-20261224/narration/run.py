#!/usr/bin/env python3
import base64, hashlib, io, json, os, re, time, wave, difflib, pathlib
import requests
from faster_whisper import WhisperModel

P = pathlib.Path('films/ocean-avero-english-20261224/narration/sections.json')
paras=json.loads(P.read_text())['sections']
out=pathlib.Path('narration_output')
out.mkdir(exist_ok=True)
model=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=2)
headers={'x-goog-api-key':os.environ['GEMINI_API_KEY'],'Content-Type':'application/json'}
def request(text):
    r=requests.post('https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-tts:generateContent',
      headers=headers,json={'contents':[{'role':'user','parts':[{'text':text}]}],
      'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':'Algenib'}}}}},timeout=180)
    if not r.ok:
        raise RuntimeError(f'HTTP {r.status_code}')
    j=r.json()
    a=next(p['inlineData'] for c in j['candidates'] for p in c['content']['parts'] if 'inlineData' in p)
    b=base64.b64decode(a['data'])
    if b.startswith(b'RIFF'):
        with wave.open(io.BytesIO(b),'rb') as w: 
            params=w.getparams()
            pcm=w.readframes(w.getnframes())
        if params.nchannels != 1 or params.sampwidth != 2 or params.framerate != 24000: raise ValueError(f'Unexpected WAV {params}')
        return pcm
    mime=a.get('mimeType','audio/L16;rate=24000')
    if 'rate=24000' not in mime or len(b)%2: raise ValueError('Unexpected PCM format')
    return b
def wavfile(path,pcm):
    with wave.open(str(path),'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(pcm)
def norm(s): return re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)?",s.lower().replace("’","'"))
def check(path,text):
    segs,info=model.transcribe(str(path),language='en',beam_size=5,word_timestamps=True,condition_on_previous_text=False,temperature=0.0,vad_filter=False)
    words=[]
    for s in segs:
        for w in s.words or []:
            words.append({'word':w.word.strip(),'start':round(w.start,3),'end':round(w.end,3),'confidence':round(w.probability,3)})
    asr=' '.join(x['word'] for x in words)
    score=difflib.SequenceMatcher(None,norm(text),norm(asr),autojunk=False).ratio()
    return score,asr,words
def process(i):
    text=paras[i-1]
    result=out/f'{i:02}.wav'
    candidate=out/f'candidate_{i:02}.wav'
    best=None
    errors=[]
    for attempt in range(1,5):
        try:
            pcm=request(text)
            wavfile(candidate,pcm)
            d=len(pcm)/48000
            score,asr,words=check(candidate,text)
            record={'paragraph':i,'score':score,'duration_seconds':d,'sample_rate':24000,'language':'en','text':text,'transcription':asr,'words':words,'attempt':attempt,'sha256':hashlib.sha256(candidate.read_bytes()).hexdigest()}
            print(f'Paragraph {i:02} attempt {attempt}: {d:.3f}s match {score:.1%}',flush=True)
            plausible=20 <= d <= 115
            if plausible and (best is None or score>best[0]): best=(score,pcm,record)
            if plausible and score>=0.89: break
            if score<0.89: time.sleep(2)
        except Exception as e:
            errors.append(f'{type(e).__name__}: {str(e).splitlines()[0][:100]}')
            print(f'Paragraph {i:02} attempt {attempt}: {errors[-1]}',flush=True)
            time.sleep(35 if '429' in errors[-1] else 5+attempt*3)
    if best is None or best[0]<0.8:
        (out/f'{i:02}.failed.json').write_text(json.dumps({'paragraph':i,'errors':errors,'best_score':best[0] if best else None,'best_transcription':best[2]['transcription'] if best else None},indent=2))
        if candidate.exists():candidate.unlink()
        return False
    s,pcm,record=best
    wavfile(result,pcm)
    record['sha256']=hashlib.sha256(result.read_bytes()).hexdigest()
    (out/f'{i:02}.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    if candidate.exists(): candidate.unlink()
    return True
start,end=map(int,[os.environ['START'],os.environ['END']])
results=[process(i) for i in range(start,end+1)]
if not all(results): raise SystemExit(1)
