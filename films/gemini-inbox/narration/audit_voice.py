from pathlib import Path
import json,sys,difflib,re
import numpy as np
sys.path.insert(0,'scripts')
import align_avero_narration as base
from faster_whisper import WhisperModel
p=Path('locked');a=json.loads((p/'words.json').read_text());q=a['words'];assert len(q)>=2480
assert a['match_ratio']>=.95
def index(term,start=0):
 t=next(i for i in range(start,len(q)) if q[i]['word']==term)
 assert q[t]['start'] is not None,term
 return t
w=q[:80]
last=next(x for x in reversed(q[:69]) if x['start'] is not None)
stop=float(last['end'])
assert 18<stop<42,stop
targets={'customer':index('customer'), 'spreadsheet':index('spreadsheet'), 'promise':index('promise'), 'hypothetical':index('hypothetical'), 'december':index('december'), 'announced':index('announced'), 'rival':index('rival'), 'anthropic':index('anthropic'), 'send':index('send')}
n=base.decode_pcm(p/'voice.wav')
model=WhisperModel('small.en',device='cpu',compute_type='int8')
starts=[0.]+json.loads((p/'joins.json').read_text())
texts=[]
for t in starts:
 raw=n[round(16000*t):round(16000*(t+12))]
 seg,_=model.transcribe(raw,language='en',beam_size=5,vad_filter=False,condition_on_previous_text=False)
 texts.append(' '.join(s.text.strip() for s in seg))
for t in texts:
 assert not re.search(r'do not speak|read only|transcript follows|spoken cadence|natural phrasing',t,re.I),t
for name in ['gemini','claude','anthropic','forty','two','eight']:
 assert any(x['word']==name and x['start'] is not None for x in q),name
d={'intro_end':stop,'anchors':{k:q[v] for k,v in targets.items()},'opening':w}
(p/'intro-cues.json').write_text(json.dumps(d,indent=2))
(p/'voice-audit.json').write_text(json.dumps({'match':a['match_ratio'],'join_excerpts':texts,'intro_end':stop},indent=2))
print(json.dumps(d,ensure_ascii=True,separators=(',',':')))
