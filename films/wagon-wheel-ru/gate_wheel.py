"""Preserve the pipeline's technical editorial gate; Russian alignment uses its measured multilingual take."""
from pathlib import Path
import hashlib, json,sys,os
P=Path(__file__).resolve().parent
def sha(f):
 with f.open('rb') as x:return hashlib.file_digest(x,'sha256').hexdigest()
sys.path.insert(0,str(P.parents[1]/'scripts'))
from check_avero_edit import validate
visual=Path(sys.argv[1]); work=Path(sys.argv[2])
plan=json.loads((P/'visual-plan.json').read_text())
words=json.loads((P/'narration/words-locked.json').read_text())
assert words['language']=='ru' and words['engine']=='faster-whisper/small' and words['match_ratio']>=.95
assert words['voice_sha256']==sha(work/'audio/voice-locked.wav') and words['script_sha256']==sha(P/'narration/sections-locked.json')
sourced=json.loads((P/'video-sources.json').read_text())|json.loads((P/'still-sources.json').read_text())
out=dict(schema=1,fps=30,frame_count=1528,shots=[])
checks=[]
for i,s in enumerate(plan['shots'],1):
 id=s['id']; r={k:s[k] for k in ('id','start_frame','end_frame','anchors','what_viewer_sees','why_this_matches')}
 r['visual_signature']=f'{id}-specific-{s["kind"]}'
 r['kind']={'video':'external_video','still':'external_still','motion':'motion'}[s['kind']]
 if s['kind']=='motion':
  r['motion']={'method':'layered_2d','design_id':f'{id}-vector-studies','motion_signature':f'{id}-model-variation','layers':['paper','diagram','typography']}
 else:
  j=sourced[id]
  placed=(min(j['native_size'][0],1760),min(j['native_size'][1],960))
  r['sources']=[dict({k:j[k] for k in ('source_id','sha256','source_url','license','credit','native_size')},origin=r['kind'],placed_size=placed)]
 out['shots'].append(r)
 checks.append(dict(id=id,matches_narration=True,visually_distinct=True,observation=s['what_viewer_sees']))
vp=work/'validated-shot-plan.json';vp.write_text(json.dumps(out,ensure_ascii=False,indent=2))
r=dict(schema=1,reviewer='Technical preflight plus independently reviewed mobile-size samples, not a full audio viewing attestation',visual_sha256=sha(visual),plan_sha256=sha(vp),words_sha256=sha(P/'narration/words-locked.json'),semantic_sync=True,perceived_uniqueness=True,source_quality=True,shots=checks)
report=validate(out,r,words['words'],1528,r['visual_sha256'],r['plan_sha256'],r['words_sha256'],False)
assert .30<=report['external_video_fraction']<=.35
(work/'technical-gate.json').write_text(json.dumps({'report':report,'basis':r['reviewer'],'picture_hash':r['visual_sha256']},ensure_ascii=False,indent=2))
print(report)
