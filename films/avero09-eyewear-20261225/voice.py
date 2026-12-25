#!/usr/bin/env python3
import base64, hashlib, io, json, os, re, time, wave, difflib, pathlib
import requests, numpy as np
from faster_whisper import WhisperModel

P=pathlib.Path('films/avero09-eyewear-20261225/script.txt')
txt=P.read_text().strip()
out=pathlib.Path('narration_output')
out.mkdir(exist_ok=True)
headers={'x-goog-api-key':os.environ.get('GEMINI_API_KEY',''),'Content-Type':'application/json'}
def wavfile(path,pcm):
    with wave.open(str(path),'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(pcm)
def readwav(path):
    with wave.open(str(path),'rb') as w:
        assert w.getnchannels()==1 and w.getsampwidth()==2 and w.getframerate()==24000
        return w.readframes(w.getnframes())
def request(txt):
    r=requests.post('https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-lite-tts:generateContent',
      headers=headers,json={'contents':[{'role':'user','parts':[{'text':txt}]}],
      'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':'Algenib'}}}}},timeout=1200)
    if not r.ok:
        try:
            e=r.json().get('error',{})
            details=[]
            for d in e.get('details',[]):
                details.append({k:d[k] for k in ('@type','violations','retryDelay','reason') if k in d})
            err={'status':r.status_code,'status_name':e.get('status'),'msg':str(e.get('message'))[:1200],'details':details,'retry_after':r.headers.get('Retry-After')}
        except Exception:
            err={'status':r.status_code}
        # Only structured API error diagnostics; never print request headers or secrets.
        raise RuntimeError(json.dumps(err,ensure_ascii=False))
    j=r.json()
    c=j['candidates'][0]
    audio_parts=[p['inlineData'] for p in c['content']['parts'] if 'inlineData' in p]
    (out/'api_meta.json').write_text(json.dumps({'finishReason':c.get('finishReason'),'usageMetadata':j.get('usageMetadata',{}),'audio_parts':len(audio_parts)},indent=2))
    if not audio_parts: raise ValueError('No audio part returned')
    a=audio_parts[0]
    if len(audio_parts)>1:
        if any('rate=24000' not in p.get('mimeType','') for p in audio_parts): raise ValueError('Unexpected multiple audio encodings')
        a={'mimeType':'audio/L16;rate=24000','data':base64.b64encode(b''.join(base64.b64decode(p['data']) for p in audio_parts)).decode()}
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
def norm(s): return re.findall(r"[а-яёa-z0-9]+(?:'[а-яёa-z0-9]+)?",s.lower().replace('ё','е').replace("’","'"))
def score(a,b): return difflib.SequenceMatcher(None,norm(a),norm(b),autojunk=False).ratio()
def recognise(pcm):
    # Avoid incompatible PyAV av.open keyword: directly supply 16kHz mono numpy ndarray to faster-whisper.
    a=np.frombuffer(pcm,dtype='<i2').astype(np.float32)/32768
    n=2*(len(a)//3)
    # Correct linear interpolation at 0,1.5,3,4.5 ... positions.
    idx=np.arange(n,dtype=np.float64)*1.5
    i=idx.astype(np.int64)
    frac=(idx-i).astype(np.float32)
    signal=(a[i]*(1-frac)+a[np.minimum(i+1,len(a)-1)]*frac).astype(np.float32)
    model=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
    segs,info=model.transcribe(signal,language='en',beam_size=5,word_timestamps=True,condition_on_previous_text=False,temperature=0.0,vad_filter=False)
    words=[]
    for s in segs:
        for w in s.words or []:
            words.append({'word':w.word.strip(),'start':round(w.start,3),'end':round(w.end,3),'confidence':round(w.probability,3)})
    return words

def run():
    raw=out/'voice.wav'
    if os.environ.get('MODE')=='generate':
        try:
            pcm=request(txt)  # exactly one Google request, all text, no retries
            wavfile(raw,pcm)
            print(f'Google returned {len(pcm)/48000:.3f}s; raw WAV saved',flush=True)
        except Exception as e:
            (out/'failed.json').write_text(json.dumps({'error':str(e)[:1500]},ensure_ascii=False))
            raise
        return
    pcm=readwav(raw); words=recognise(pcm); transcript=' '.join(x['word'] for x in words)
    data={'score':score(txt,transcript),'duration_seconds':len(pcm)/48000,'sample_count':len(pcm)//2,'sample_rate':24000,'language':'en','text':txt,'transcription':transcript,'words':words,'model':'gemini-3.8-flash-lite-tts','voice':'Algenib','requests':1,'sha256':hashlib.sha256(raw.read_bytes()).hexdigest()}
    (out/'voice.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
    print('match',data['score'],'seconds',data['duration_seconds'],flush=True)
    if data['score']<.8: raise RuntimeError('ASR below accepted threshold; inspect raw audio')
if __name__=='__main__':run()
