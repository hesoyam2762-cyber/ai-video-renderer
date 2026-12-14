"""Generate exact selective footage patches; no frame outside listed shots is rerendered."""
import json
from pathlib import Path
p=Path(__file__).parent
base=json.loads((p/'opening.json').read_text())
shots=[]
weights={'sm-003':4,'sm-005':3,'sm-007':4,'sm-009':3,'sm-012':2,'sm-017':4}
def cue(at,text,position):
    return {'at':at,'text':text,'position':position,'source':'editorial context per actual workprint QA'}
patch=[]
for s in base['scenes']:
 k=s['id']
 if k not in weights:continue
 a,b=s['start'],s['stop']
 if k in ('sm-003','sm-007','sm-009'):s['cues']=[cue(a,'ILLUSTRATION','footer')]
 if k=='sm-005':
    s['cues']=[cue(a,'LG PRODUCT EXAMPLE','footer'),cue(659,'TESTED APP: BIRTH DATE REQUIRED','right')]
 if k=='sm-012':
    # Direct 4 fps stock inspection confirmed the blank/off TV from 1.8 to 3.3.
    # This stock segment needs no solid mask over the hand or screen.
    s['source_start']=1.80
    s['cues']=[]
 if k=='sm-017':
    s['cues']=[cue(a,'RETAIL EXAMPLE • NOT A TEST UNIT','footer'),
               cue(1945,'CASE: DEVELOPMENT TEST IMAGES','right')]
 count=weights[k]
 for j in range(count):
    lo=a+(b-a)*j//count;hi=a+(b-a)*(j+1)//count-1
    assert hi>=lo
    patch.append(dict(i=len(patch),first=lo,last=hi,shot=k))
 shots.append(s)
assert len(patch)==20 and len(shots)==6
assert all(x['last']<y['first'] for x,y in zip(patch,patch[1:]))
out={'status':'Actual workprint fixes only. Original 3219 frame count remains fixed. No audio in GitHub batch.','frame_rate':30,'scenes':shots,'assets':{s['asset']:base['assets'][s['asset']] for s in shots},'changes':patch}
(p/'opening-patch.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(f"{len(patch)} verified ranges covering {sum(x['last']-x['first']+1 for x in patch)} affected frames only")
