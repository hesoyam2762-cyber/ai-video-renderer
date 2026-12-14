"""Measure primary media by actual frames, with explicit not-yet-executed targets."""
import json,collections
from pathlib import Path
r=Path(__file__).resolve().parents[1]
files=[r/'picture/opening.json',*(r/'body'/p for p in ['television.json','texas-ring.json','roomba-echo.json','finale.json'])]
all_rows=[x for f in files for x in json.loads(f.read_text())['scenes']]
plan={
'data-routes':('live','Real unbranded TV in clean living room. Place receiving traces on actual screen edge, match shadow; no on-screen licensed programs.'),
'price-receipt':('live','Real hands lifting a receipt with details masked. Place the after-sale cue at the edge and keep receipt physical.'),
'screen-sampling':('live','Real TV front shot with screen content owned by production or removed. Relate the three overlays to its actual screen sample position.'),
'ip-zip-association':('still','Use licensed exact Vizio hardware close-up at legible size, non-real ID placeholders physically attach; not an actual affected device.'),
'acr-inputs':('still','Host the entire primary visual on three real identified, cleared device photos in accumulating split. Lines animate between them and an explanatory TV endpoint.'),
'lens-edge-match':('live','Use two matched real dark edges: actual TV and actual doorway. Overlay tracks in perspective if needed.'),
'menu-depth':('live','Real remote or real photo-room movement stays clear; explicitly illustrative menu geometry over cleaned TV screen.'),
'unauthorized-view-meaning':('live','True stock empty threshold, no actual victim depiction. Case attribution and understated line through depth provide meaning.'),
'neighborhood-view-perspective':('live','Real generic empty suburban street. Original cones as what-if layer with no registered faces, houses or active system implied.'),
'no-causal-arrow':('still','Use two distinct real attributed campaign/announcement source stills, only when licensed; keep dates discrete.'),
'missing-private-image':('live','Actual neutral floor and skirting detail; no person, household details or private footage. Reconstruction visibly separate.'),
'labeling-sock-workflow':('live','Purpose-made or properly licensed live close view of sock against floor while original moving label traces edge.'),
'copy-leaves-chain':('still','Actual sourced neutral floor-object image (no private photo) remains main plate as a separate simulated copy peels away.'),
'data-physical-drum':('live','Show real floor fabric and actual room context behind the layer so the diagram never replaces lived subjects.'),
'house-to-server-view':('live','Licensed real server fixture or appliance workbench with separate exemplary pathway overlay; not the case location.'),
'old-local-loop':('live','Verified authentic moving Echo interaction, no implication this is one of three models; local route overlay.'),
'retain-not-process':('live','Actual Echo live product shot as primary; separate process and storage timeline overlay.'),
'small-use-cloud':('still','Actual Echo product still is the main surface, with dimensional route change and company statistic as overlay.'),
'cloud-choice-two-views':('still','Two distinct verifiable still photos of devices/source read side by side; animated emphasis rotates; company rationale attributed.'),
'purpose-vs-data':('live','True relevant appliance action shown first, permission leaf secondary; reject unrelated device where it changes the claim.'),
'life-type-behind-wall':('live','Shoot or use a cleared true interior plane with a doorframe mask; then add physically anchored spatial text.'),
'marks-to-paper-diary':('live','Real illustrated/synthetic diary prop filmed turning paper, no readable private information. Add only day marks aligned to sheet.'),
'fix-separate-controls':('live','Show actual settings shown on actual television if clear and sourced, then show verified normal streaming remains a separate path.'),
'fix-camera-optional-controls':('still','Use cleared real camera product image beside accurate options, names scoped to device or labeled as example.'),
'fix-password-reuse':('live','Real hands with distinct physical keys, not a hacker scene. Original repeated key geometry overlays the analogy.'),
'fix-camera-retention-clock':('still','A stable camera settings example or real camera hardware photo carries the explanatory timeline.'),
'final-small-trades':('live','Real consent setup physical phone motion with protected content redacted. Simulated choice labels not passed off as actual app.'),
'final-choice-not-default':('live','Real thermostat and door control, close on a physical switch; contextual overlay not conflated with actual software control.'),
'outro-tactile-setup':('live','Sourced real touch motion in setup context with clean tracked button reconstruction; retain real image as primary.'),
}
by=[]
before=collections.Counter();after=collections.Counter();end=0
for s in all_rows:
 start,stop,key=s['start'],s['stop'],s['asset'];assert start==end;end=stop
 kind=s['kind'] if s['kind'] in {'still','live'} else 'motion'
 before[kind]+=stop-start
 kind2=kind
 if key in plan:
  assert kind=='motion',(key,kind)
  kind2,why=plan[key]
  by.append(dict(asset=key,start=start,stop=stop,request_primary=kind2,condition=why))
 after[kind2]+=stop-start
assert end==23095
out=dict(status='rough authored timeline vs primary-media revision target only; do not report either as achieved on screen; do not fill with weak assets', fps=30, frame_count=end,before_frames=before,target_frames=after,conditional_changes=by)
(r/'body/mix-targets.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
def p(c):return {k:round(v/end*100,1) for k,v in c.items()}
print(end,'authored frames',p(before),'revised target',p(after),len(by),'conditional shot changes')
