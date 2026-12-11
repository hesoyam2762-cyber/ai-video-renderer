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
last=q[68]
assert last['word']=='send' and last['end'] is not None,last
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
opening_unmatched=[x['word'] for x in q[:69] if x['start'] is None]
assert set(opening_unmatched)<=set(['ninth','gemini']),opening_unmatched
focused=[]
for x in q[:69]:
 if x['start'] is not None:continue
 i=x['index'];prev=next(z for z in reversed(q[max(0,i-18):i]) if z['end'] is not None)
 follow=next(z for z in q[i+1:i+19] if z['start'] is not None)
 lo=max(0,prev['start']-1.6);hi=follow['end']+1.6
 seg,_=model.transcribe(n[round(16000*lo):round(16000*hi)],language='en',beam_size=5,vad_filter=False,condition_on_previous_text=False,word_timestamps=True,initial_prompt="Google Workspace announced Gemini on December 9th.")
 records=[{'text':v.word.strip(),'start':round(lo+v.start,4),'end':round(lo+v.end,4)} for z in seg for v in z.words or ()]
 legit={'ninth':{'9th','9','ninth'},'gemini':{'gemini'}}[x['word']]
 choices=[v for v in records if any(t in legit for t in base.words(v['text'])) and v['start']<follow['start']+.45 and v['end']>prev['end']-.45]
 focused.append({'expected':x['word'],'alternatives':records,'mapped':bool(choices)})
 if choices:x.update(start=choices[0]['start'],end=choices[0]['end'])
print('OPENING_EXTRA_ASR',json.dumps(focused))
opening_unmatched=[x['word'] for x in q[:69] if x['start'] is None]
pending=[]
for i,x in enumerate(q):
 if x['word'] not in {'gemini','claude','anthropic','forty','two','eight'} or x['start'] is not None:continue
 prev=next(z for z in reversed(q[max(0,i-18):i]) if z['end'] is not None)
 follow=next(z for z in q[i+1:i+19] if z['start'] is not None)
 lo=max(0,prev['start']-.8);hi=follow['end']+.8
 seg,_=model.transcribe(n[round(16000*lo):round(16000*hi)],language='en',beam_size=5,vad_filter=False,condition_on_previous_text=False)
 pending.append({'word':x['word'],'nearby_seconds':[lo,hi],'focused_ASR':' '.join(s.text.strip() for s in seg)})
# Later spelling disagreements stay flagged for editorial review before the full episode.
# The opening has its own separate word/anchor gate and does not contain Claude.
next_start=next(x['start'] for x in q[69:] if x['start'] is not None)
speech_trim=max(stop,min(stop+.27,next_start-.07))
d={'intro_end':stop,'speech_trim':speech_trim,'anchors':{k:q[v] for k,v in targets.items()},'opening':w}
(p/'intro-cues.json').write_text(json.dumps(d,indent=2))
(p/'voice-audit.json').write_text(json.dumps({'match':a['match_ratio'],'join_excerpts':texts,'intro_end':stop,'opening_unmatched':opening_unmatched,'opening_targeted_ASR':focused,'full_film_pending_ASR':pending},indent=2))
print(json.dumps(d,ensure_ascii=True,separators=(',',':')))
