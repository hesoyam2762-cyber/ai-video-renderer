"""Resolve the first body chapter into explicit cleared inputs and produced Blender scenes."""
import json
from pathlib import Path
r=Path(__file__).parent
manifest=json.loads((r/'television.json').read_text())
pub=json.loads((r/'tv-vetted-media.json').read_text())['assets']
used={}
patch={
 'dog-threshold':('dog-threshold',3.65,'dog-crop','DOG / ILLUSTRATION'),
 'toaster-inside':('toaster-inside',1.14,'wide',''),
 'real-vacuum-wide':('real-vacuum-wide',1.3,'wide','ROBOT VACUUM / ILLUSTRATION'),
 'remote-room':('remote-room',.89,'wide',''),
 'screen-remote':('remote-room',.83,'different','ILLUSTRATION'),
 'real-retriever':('real-retriever',0,'photo','Johannnes89 / CC BY-SA 4.0'),
 'raccoon-portrait':('raccoon-portrait',0,'illustrated','Clément Bardot / CC BY-SA 4.0'),
 'air-fryer-commons':('air-fryer-commons',0,'photo','AirFryerFanatic / CC BY-SA 4.0'),
 'direct-tv-example':('direct-tv-example',0,'photo','Aldestyo / CC0'),
 'vizio-remote':('vizio-remote',0,'photo','TaurusEmerald / CC BY-SA 4.0'),
}
# This is a distinct 4K near shot from the earlier room take, not reuse.
stock=json.loads((r/'vetted-motion-candidates.json').read_text())
raw=stock['remote_detail']
pub['screen-remote-hand']={'direct':raw['source_url'],'source_sha256':raw['sha256'],'ext':'mp4','duration':raw['duration'],'license':raw['license'],'credit':raw['credit']}
patch['screen-remote']=('screen-remote-hand',1.1,'wide','TELEVISION / ILLUSTRATION')
# Exact acknowledged alternatives; do not identify their art as an actual PDF or statement screenshot.
cards={'ftc-vizio-complaint':'vizio-case-summary','vizio-product-second-angle':'vizio-company-position'}
for s in manifest['scenes']:
 k=s['asset']
 if k in cards:
  s.update(kind='still',source_key=None,plate=cards[k],attribution='',mode='official-summary')
 elif k in patch:
  source,sec,mode,att=patch[k]
  s.update(kind='live' if s['kind']=='live' else 'still',source_key=source,source_start=sec,mode=mode,attribution=att)
  info=pub[source];used[source]=info
  if s['kind']=='live':
   assert sec+(s['stop']-s['start'])/30<=info['duration'],(k,sec)
 else:
  assert s['kind']=='motion',s
  s['kind']='graphics'
 if k in cards:s['cues']=[]  # source text is already laid out on the evidence card
 for cue in s['cues']:
  cue['text']='TV REMOTE / ILLUSTRATION' if k=='screen-remote' else cue['label']
  cue['position']='lowerleft'
manifest['assets']=used
# These three globally licensed example input photos are composed into the layered ACR scene.
for k in ('exact-cable-box','real-game-console','exact-streaming-stick'):
 manifest['assets'][k]=pub[k]
manifest['status']='TV workprint candidate, picture only. Source crop/evidence at 400px independent review still required before launch. This is not a master.'
(r/'tv-picture-contract.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(f"{len(manifest['scenes'])} scenes / {len(used)} distinct directly placed media")
