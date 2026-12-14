"""Create private candidate/accepted cue times without inventing playback or listening evidence."""
import hashlib
import json
import sys
from pathlib import Path
here=Path(__file__).parent
body=here.parent/'body'
plan=json.loads((here/'body-sound-cue-plan.json').read_text())
by={}
for p in ('television.json','texas-ring.json','roomba-echo.json','finale.json'):
    for row in json.loads((body/p).read_text())['scenes']:
        by[row['asset']]=row
cues=[]
for asset,label,kind,gain,pan,note in plan['events']:
    row=by[asset]
    mark=[t['at'] for t in row['cues'] if t['label']==label]
    assert len(mark)==1,(asset,label)
    cues.append(dict(id=asset+':'+label,range=[row['start'],row['stop']],expected=mark[0],effect=kind,gain=gain,pan=pan,reason=note))
voice='37d54d5466303b64ba92d2b749547bb5ea5cd7378fa8d9aaa0ff709f5f77aa54'
if len(sys.argv)==2:
    payload=dict(status='candidate_not_observed',voice_sha256=voice,cues=cues)
elif len(sys.argv)==4:
    # Private reviewing tool or editor prepares explicit positions on the rendered cut.
    observed=json.loads(Path(sys.argv[2]).read_text())
    picture=Path(sys.argv[3]);digest=hashlib.file_digest(picture.open('rb'),'sha256').hexdigest()
    assert observed['picture_sha256']==digest
    events=[]
    for q in cues:
        choice=observed['events'].get(q['id'])
        if choice is None:continue
        f=int(choice['observed_frame'])
        assert q['range'][0]<=f<q['range'][1],(q,f)
        assert choice.get('what_moved')
        events.append([f,q['effect'],q['gain'],q['pan'],choice['what_moved']])
    payload=dict(status='observed_picture',voice_sha256=voice,picture_sha256=digest,events=events)
else:raise SystemExit('usage: script output.json [observed.json silent-final.mp4]')
Path(sys.argv[1]).write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
