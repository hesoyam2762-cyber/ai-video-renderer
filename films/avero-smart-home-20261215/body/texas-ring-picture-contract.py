"""Frame-bound source assignment for Texas/Ring. Official-source cards are not reproductions."""
import json
from pathlib import Path
r=Path(__file__).parent
manifest=json.loads((r/'texas-ring.json').read_text())
ref=json.loads((r/'txr-public-source-lock.json').read_text())
stock=json.loads((r/'vetted-motion-candidates.json').read_text())
visual={}
for k,v in stock.items():
    if v['license']!='Pexels License' or not v['sha256']:continue
    visual[k]=dict(direct=v['source_url'],ext='mp4',license='Pexels License',artist=v.get('credit'),source_sha256=v['sha256'],geometry={'streams':[v['video']], 'format':{'duration':v['duration']}})
visual.update(ref)
img={'ring-real-product':'ring-official','alexa-separate-order':'ring-alexa'}
labels={
 'two-temporary-orders':('case_texas_temp','TEMPORARY COURT LIMITS','SAMSUNG + HISENSE','Texas announcements and court filings','Court orders were temporary. This was not a final ruling.'),
 'hisense-complaint-page14':('case_hisense','STATE OF TEXAS v. HISENSE','TEXAS ALLEGATION / p. 14','Texas Attorney General / published petition','More than 200 clicks to read the disclosures in full.'),
 'texas-defined-scope':('case_scope','HISENSE: WHAT THE CLAIM COVERS','TO READ THE DISCLOSURES','Texas Attorney General / published petition','Not an established requirement to turn off tracking on every TV.'),
 'ring-ftc-public-source':('case_ring','FTC v. RING','2023 COMPLAINT','Federal Trade Commission / May 31, 2023','The FTC alleged broad access to customer videos.'),
 'ring-company-response':('case_ring_response','RING’S POSITION','THE COMPANY DISAGREED','Ring / Amazon response','Ring said it had already made changes years earlier.'),
 'official-search-party-image':('case_search_party','RING SEARCH PARTY','FEBRUARY 2026','Ring’s Super Bowl ad announced lost-dog search','Ad referenced; no campaign footage reproduced.'),
 'flock-ring-announcement':('case_flock','RING + FLOCK SAFETY','PLANNED PARTNERSHIP ENDED','Ring company statement / February 12, 2026','Ring said the planned integration never launched.'),
 'ring-search-party-scope':('case_scope_ring','SEARCH PARTY','RING SAYS IT DOES NOT TRACK PEOPLE','Ring / the company’s description','Ring says the feature does not process human biometrics.'),
}
videos={
 'tv-room-bridge':('viewer_tv_dim',.34,'ILLUSTRATION'),
 'texas-ordinary-screen':('viewer_tv_sofa',.38,'ILLUSTRATION / TEXAS ALLEGATION'),
 'remote-escalation':('remote_detail',10.8,'ILLUSTRATION'),
 'actual-cheese-sample':('cheese-hand',.82,''),
 'quiet-living-room':('lamp_couch',3.3,'ILLUSTRATION'),
 'tv-off-closer':('screen_remote',2.45,'ILLUSTRATION'),
 'true-doorbell-press':('door_contact',1.22,'ILLUSTRATION'),
 'home-door-close-safe':('door_lock_exit',.41,'ILLUSTRATION'),
 'empty-threshold':('camera-corridor',2.18,'ILLUSTRATION / NOT CASE FOOTAGE'),
 'ordinary-door-changing-light':('quiet-corridor',4.01,'ILLUSTRATION / NOT CASE FOOTAGE'),
 'ordinary-door-lights':('frontdoor_enter',.27,'ILLUSTRATION'),
 'home-private-threshold':('camera-corridor',11.1,'ILLUSTRATION / NOT CASE FOOTAGE'),
 'lost-dog-context':('golden-retriever-lakeside',.66,'ILLUSTRATION'),
 'look-through-empty-porch':('empty_neighborhood_street',10.96,'ILLUSTRATION'),
 'look-from-other-side':('door_view',.37,'ILLUSTRATION'),
 'dog-returns-lens':('curious-dog-frame',4.31,'ILLUSTRATION'),
}
used={}
for row in manifest['scenes']:
 k=row['asset']
 if k in videos:
  source,sec,txt=videos[k];info=visual[source]
  assert info['ext']=='mp4' and sec+(row['stop']-row['start'])/30<=float(info['geometry']['format']['duration']),(k,sec)
  row.update(transfer=source,source_start=sec,display=txt);used[source]=info
 elif k in img:
  key=img[k];info=visual[key];row.update(transfer=key,display='PRODUCT EXAMPLE / NOT CASE FOOTAGE');used[key]=info
  if k=='alexa-separate-order':
   row['cues'][0]['at']=row['start']
 elif k in labels:
  style,*lines=labels[k];row.update(kind='still',transfer=None,design=style,card=lines)
  if k=='ring-company-response':
    row['transfer']='ring-stone';used['ring-stone']=visual['ring-stone']
 elif k=='five-brands-separate':
  row.update(kind='motion',remotes=['samsung-remote','lg-remote','sony-remote','hisense-remote','tcl-remote'])
  for item in row['remotes']:used[item]=visual[item]
 else:
  assert row['kind']=='motion',row
 if row['kind']=='motion':row['kind']='graphics'
manifest.update(assets=used,status='Resolved TEXAS/RING silent candidate. Some stock windows require continuous check and crop of protected screens before preflight/shipping.')
(r/'texas-ring-picture-contract.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(f"{len(manifest['scenes'])} slots, {len(used)} licensed and hashed candidate sources")
