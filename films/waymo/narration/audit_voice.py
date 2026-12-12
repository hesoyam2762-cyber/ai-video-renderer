from pathlib import Path
import json,re,sys
sys.path.insert(0,'scripts')
import align_avero_narration as base
from faster_whisper import WhisperModel
p=Path('locked'); d=json.loads((p/'words.json').read_text()); words=d['words']
assert len(words)>2430 and d['match_ratio']>=.95
def matches(term):return [w for w in words[:140] if w['word']==term and w['start'] is not None]
anchors={}
for term in ['bus','stopped','asked','wrong','drove','flashing','nobody','insurance','waymo','claims','benchmark','true','austin']:
    m=matches(term)
    if m: anchors[term]=m[0]
assert {'bus','stopped','asked','wrong','drove','flashing','insurance','claims','benchmark'}<=anchors.keys(),anchors
stop=anchors.get('true',anchors['benchmark'])['end']
assert 20<stop<45,stop
model=WhisperModel('small.en',device='cpu',compute_type='int8')
data=base.decode_pcm(p/'voice.wav')
windows=[(0.,max(13.,stop+2)),*[(max(0.,v-2),v+10) for v in json.loads((p/'joins.json').read_text())]]
transcripts=[]
for lo,hi in windows:
    seg,_=model.transcribe(data[round(16000*lo):round(16000*hi)],language='en',beam_size=5,vad_filter=False,condition_on_previous_text=False,initial_prompt="Waymo, Swiss Re, Austin, bodily injury liability claims, ninety-five percent, 95 percent.")
    line=' '.join(s.text.strip() for s in seg)
    assert not re.search(r'do not speak|read only|transcript follows|natural phrasing',line,re.I),line
    transcripts.append(line)
unmatched=[w['word'] for w in words if w['start'] is None]
(p/'intro-cues.json').write_text(json.dumps({'intro_end':stop,'anchors':anchors,'opening':words[:111]},indent=2))
(p/'voice-audit.json').write_text(json.dumps({'match':d['match_ratio'],'samples':transcripts,'unmatched':unmatched,'listening':'machine alignment and focused ASR; no human listening claimed'},indent=2))
print(json.dumps({'intro_end':stop,'anchors':anchors,'samples':transcripts}))
