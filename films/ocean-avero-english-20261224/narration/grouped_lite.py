#!/usr/bin/env python3
import base64, hashlib, io, json, os, re, time, wave, difflib, pathlib
import requests, numpy as np
from faster_whisper import WhisperModel

P = pathlib.Path('films/ocean-avero-english-20261224/narration/sections.json')
paras=json.loads(P.read_text())['sections']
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
      'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':'Algenib'}}}}},timeout=300)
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
def norm(s): return re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)?",s.lower().replace("’","'"))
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
    model=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=4)
    segs,info=model.transcribe(signal,language='en',beam_size=5,word_timestamps=True,condition_on_previous_text=False,temperature=0.0,vad_filter=False)
    words=[]
    for s in segs:
        for w in s.words or []:
            words.append({'word':w.word.strip(),'start':round(w.start,3),'end':round(w.end,3),'confidence':round(w.probability,3)})
    return words
def align_group(words,start,end,pcm):
    source=[];boundaries=[0]
    for i in range(start,end+1):
        source += norm(paras[i-1]);boundaries.append(len(source))
    atoks=[];aidx=[]
    for i,w in enumerate(words):
        t=norm(w['word']);atoks+=t;aidx += [i]*len(t)
    seq=difflib.SequenceMatcher(None,source,atoks,autojunk=False)
    mapping={}
    for b in seq.get_matching_blocks():
        for k in range(b.size): mapping[b.a+k]=aidx[b.b+k]
    print('Block score',seq.ratio(),flush=True)
    (out/f'raw_{start:02}_{end:02}.asr.json').write_text(json.dumps({'score':seq.ratio(),'words':words},ensure_ascii=False,indent=2))
    if seq.ratio()<0.8: return False
    # Paragraph split points lie between the nearest aligned source words,
    # retaining the full audio exactly with cuts at matching word gaps.
    cut_index=[0]
    cut_samples=[0]
    for b in boundaries[1:-1]:
        prev=next((mapping[k] for k in range(b-1,max(-1,b-12),-1) if k in mapping),None)
        nex=next((mapping[k] for k in range(b,min(len(source),b+12)) if k in mapping),None)
        if prev is None or nex is None or nex<=prev: return False
        # Usually exact bordering words are recognized. If either is missing,
        # assign unmatched ASR words by proportional distance across the gap.
        p_src=next(k for k in range(b-1,max(-1,b-12),-1) if k in mapping)
        n_src=next(k for k in range(b,min(len(source),b+12)) if k in mapping)
        frac=(b-p_src)/(n_src-p_src+1)
        ix=max(prev+1,min(nex,round(prev+(nex-prev+1)*frac)))
        # ensure exact gap when prev,nex immediately bound source break
        if p_src==b-1 and n_src==b: ix=nex
        boundary_time=max(words[ix-1]['end'],min(words[ix]['start'],(words[ix-1]['end']+words[ix]['start'])/2))
        boundary_sample=round(boundary_time*24000)
        if ix<=cut_index[-1] or boundary_sample<=cut_samples[-1]:return False
        cut_index.append(ix);cut_samples.append(boundary_sample)
    cut_index.append(len(words));cut_samples.append(len(pcm)//2)
    all_ok=True;duration=len(pcm)/48000
    for j in range(end-start+1):
        i=start+j;text=paras[i-1]
        a,b=cut_samples[j],cut_samples[j+1]
        offset=a/24000
        sub=words[cut_index[j]:cut_index[j+1]]
        asr=' '.join(x['word'] for x in sub)
        sim=score(text,asr)
        dur=(b-a)/24000
        print(f'Paragraph {i:02} match={sim:.1%} duration={dur:.3f}s',flush=True)
        if sim<0.8 or not 20<=dur<=115:
            (out/f'{i:02}.failed.json').write_text(json.dumps({'paragraph':i,'score':sim,'duration':dur,'transcription':asr,'text':text},indent=2))
            all_ok=False
            continue
        subpcm=pcm[a*2:b*2];result=out/f'{i:02}.wav'
        wavfile(result,subpcm)
        record={'paragraph':i,'score':sim,'duration_seconds':dur,'sample_count':b-a,'sample_rate':24000,'language':'en','text':text,'transcription':asr,
            'words':[dict(w,start=max(0.,round(w['start']-offset,3)),end=min(dur,round(w['end']-offset,3))) for w in sub],
            'source':'Google Gemini 3.8 Flash-Lite TTS, Algenib, exact script only; Whisper split','sha256':hashlib.sha256(result.read_bytes()).hexdigest()}
        (out/f'{i:02}.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    return all_ok
def run():
    start,end=map(int,[os.environ['START'],os.environ['END']])
    raw=out/f'raw_{start:02}_{end:02}.wav'
    txt='\n\n'.join(paras[start-1:end])
    errors=[]
    if os.environ.get('MODE')=='verify':
        pcm=readwav(raw)
        words=recognise(pcm)
        if not align_group(words,start,end,pcm):raise RuntimeError('Paragraph alignment or ASR below threshold; raw audio retained')
        return
    # Preserve the first successful audio before verification, never regenerate on a decode issue.
    for attempt in range(1,3):
        try:
            pcm=request(txt)
            wavfile(raw,pcm)
            print(f'Google returned {len(pcm)/48000:.3f}s; raw WAV saved',flush=True)
            break
        except Exception as e:
            m=str(e);errors.append(m[:1500]);print(m[:1500],flush=True)
            (out/f'raw_{start:02}_{end:02}.failed.json').write_text(json.dumps({'errors':errors},indent=2))
            # If daily quota is exhausted, don't hammer it. Wait only for explicit transient retry.
            if '"status": 429' in m:
                if 'PerDay' in m or 'per day' in m.lower(): raise SystemExit(2)
                if attempt==1:time.sleep(70)
            elif attempt==1:time.sleep(15)
    else: raise SystemExit(2)
    if os.environ.get('MODE')=='generate': return
    try:
        words=recognise(pcm)
        if not align_group(words,start,end,pcm):raise RuntimeError('Paragraph alignment or ASR below threshold; raw audio retained')
    except Exception as e:
        (out/f'raw_{start:02}_{end:02}.failed.json').write_text(json.dumps({'errors':[f'{type(e).__name__}: {str(e)[:1000]}']},indent=2))
        print(type(e).__name__,str(e)[:1000],flush=True)
        raise
if __name__=='__main__': run()
