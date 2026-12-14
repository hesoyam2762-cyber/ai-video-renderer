import json,wave,hashlib
from pathlib import Path
from array import array
from difflib import SequenceMatcher
base=Path('input');out=Path('clean');out.mkdir(exist_ok=True)
path=base/'voice.wav'; meta=json.loads((base/'narration.json').read_text()); timings=json.loads((base/'words.json').read_text())
def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(path)==timings['voice_sha256']==meta['final_sha256']
recognized=timings['recognized']; expected=timings['words']; freq=24000
prefixes=[['your','washing','machine','wants'],['okay','that','was','the','tv'],['and','the','which','investigations']]
duration=[p['duration_seconds'] for p in meta['parts']]
bounds=[0.0]
for v in duration:bounds.append(bounds[-1]+v)
assert len(bounds)==4 and abs(bounds[-1]-timings['duration_seconds'])<.002
cuts=[]; new_t=0
with wave.open(str(path),'rb') as raw:
 assert raw.getframerate()==freq and raw.getsampwidth()==2 and raw.getnchannels()==1
 signal=array('h',raw.readframes(raw.getnframes()));params=raw.getparams()
def start_quiet(onset, after):
 upper=int((onset-.04)*freq)
 lower=max(int((onset-.43)*freq),int((after+.05)*freq))
 assert upper-lower>=500
 win=480
 a=min(range(lower,upper-win,120),key=lambda q:sum(abs(x) for x in signal[q:q+win]))
 return a
with wave.open(str(out/'voice.wav'),'wb') as w:
 w.setparams(params)
 for i in range(3):
  b,e=bounds[i:i+2]
  obs=[r for r in recognized if b-.04<=r['start']<b+30]
  tokens=[r['word'] for r in obs]
  assert 'instructions' in tokens[:37] and 'remarks' in tokens[:40], (i,tokens[:40])
  j=tokens.index('remarks')
  prefix=prefixes[i]
  candidates=[k for k in range(j+1,len(tokens)-len(prefix)+1) if bool(tokens[k:k+len(prefix)]==prefix)]
  if not candidates:
   scored=[(SequenceMatcher(a=prefix,b=tokens[k:k+len(prefix)],autojunk=False).ratio(),k) for k in range(j+1,min(len(tokens)-len(prefix)+1,j+6))]
   if not scored: raise ValueError((i,tokens))
   score,k=max(scored,key=lambda x:(x[0],-x[1]));assert score>=.6,(i,score,tokens)
  else:k=candidates[0]
  assert k-j<=4,(i,k,j)
  first=obs[k]['start'];a=start_quiet(first,obs[j]['end']);z=min(len(signal),int(round(e*freq)))
  assert 9<a/freq-b<24 and z-a>220*freq,(i,b,first,a/freq)
  cuts.append(dict(old_start=a/freq,old_end=z/freq,new_start=new_t/freq,first_word=obs[k]['word'],prefix=obs[k:k+len(prefix)]))
  w.writeframes(signal[a:z].tobytes());new_t+=z-a
def retime(row):
 if row['start'] is None or row['end'] is None:return row
 for cut in cuts:
  if cut['old_start']<=row['start']<cut['old_end']:
   delta=cut['new_start']-cut['old_start']
   return dict(row,start=round(row['start']+delta,6),end=round(min(row['end'],cut['old_end'])+delta,6))
 return None
new_obs=[v for x in recognized if (v:=retime(x)) is not None]
new_words=[]
for x in expected:
 d=retime(x)
 new_words.append(d if d is not None else dict(x,start=None,end=None))
quality=sum(r['start'] is not None for r in new_words)/max(len(new_words),len(new_obs))
assert quality>=.95
m=dict(timings,voice_sha256=sha(out/'voice.wav'),duration_seconds=new_t/freq,words=new_words,recognized=new_obs,match_ratio=quality,verified_removed_preambles=cuts)
(out/'words.json').write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n')
(out/'narration.json').write_text(json.dumps(dict(meta,original_wav_sha256=meta['final_sha256'],final_sha256=m['voice_sha256'],final_duration_seconds=m['duration_seconds'],verified_removed_preambles=cuts),indent=2)+'\n')
print(json.dumps(dict(match=quality,duration=new_t/freq,voice=m['voice_sha256'],cuts=cuts)))
