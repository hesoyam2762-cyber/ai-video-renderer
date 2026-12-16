import json,re,hashlib
from pathlib import Path
w=Path('.')
d=json.loads((w/'timeline-draft.json').read_text())
raw=json.loads((w/'audio/words.json').read_text())
w0=raw['words']
shots=d['shots']
V={x['id']:x for x in shots}
overlay=[
 ('b073','Техническая схема скрытого процесса','stitched','On the released research still, keep the same specimen orientation and reveal only a small portion as a perspective-aligned stack of recorded section planes. Briefly animate the section order into the reconstructed region. Use the same border as the real figure, mark the overlay Reconstruction; never label a handdrawn neuron as raw specimen data.','02 Heat Path — matte casing, warm light only in open area; 01 Signal Path — controlled layer depth.','The same landmark stays fixed and the viewer can distinguish a series of sections from the stitched volume.'),
 ('b116','Сравнение в одном ракурсе','well','Place licensed, correct paper micrographs from the compared cases at their declared common microscopy scale; use the actual dimensional marker as the fixed reference. Reveal one annotated area by a boundary mask on the relevant phrase. Caption distinct specimens, not a time series in one pig. If exact comparable panels are not licensed, use an attributed comparison of before/after annotation on one genuine panel without making a claim about a different specimen.','07 Estimate — accurate local mask; 12 The Source — narrow evidence callout.','Scale bars stay equal, case identifiers do not get swapped, and there is no suggestion these images are the same animal over time.'),
 ('b057','Действие и отклик в одном кадре','yelling','Use the real illustrative passenger-view or wheel-control shot. At the audible command cue, bring up a small spatial “request” marker at the voice side; as the wheel starts to turn, transfer the highlight to its real moving rim in the same take. The physical response remains readable through the overlay. If the stock shot has no continuous two-role visibility, use one continuous live demonstrator actuating a linkage.','03 Pressure — anchored interaction cue; 10 Distribution — actual foreground occlusion.','The relation appears during a continuous take. Narration clearly frames a comparison, not a demonstration of fruit-fly physiology.'),
 ('b079','Пропорция до цифры','less','For the real data image, start with the actual one-cubic-millimeter outline. In the margin of the photographed plate build two visual tens scales and label them as an illustrative order-of-magnitude view, not a directly sampled brain fraction. Hold the selected sample small before adding “less than 1 / 1,000,000 of a typical brain by volume.” Cite the actual sample dimensions and mark the comparison approximate. Do not depict exact biological dimensions from a synthetic whole brain.','06 Five of Ten — matched units and number delayed.','The original photographed sample stays visible, the fraction denotes volume only, and the number arrives after the small fraction is visible.'),
 ('b068','Раскрытие масштаба','tiny','Locate one small zone in the real researcher-provided image, keep its corner and scale mark fixed. Start close on the zone, then reveal the full specimen plate and the adjacent context in a restrained quick move. If no comparable specimen view exists, use the authorized Harvard image and make the surrounding field a labeled Conceptual diagram, without inventing features.','09 Catchment — same scale anchor through reveal; 04 Scale — typography responds to real depth.','At least one visible feature retains its position relative to the photographed specimen and the move reveals what the tiny crop belongs to.'),
 ('b001','Привязка подписи к поверхности','portland','Show 00:00 live. If an illustrative storage door is required, add a discreet Illustration mark after shot start while keeping the Portland plan attributed to Nectome elsewhere. Perspective label moves with the wall, and real door edge can cover it briefly.','08 Shift — moving subject in front of wall; Blue Dot approved — local cue retained on moving surface.','The first frame is real motion, and the label never misidentifies a substitute as Nectome property.'),
 ('b007','Выделение строки документа','uploaded','Crop the actual dated Eon headline. Reveal just the claim with a shallow highlight fixed to the page. Headline remains visible long enough to read, and is subsequently contradistinguished from actual independent capability.','12 The Source — one exact phrase, not decorative paper.','Publisher and date remain visible, and the highlight points to the exact claim.'),
 ('b019','От общего к детали','total','Start from the whole technical diagram if used here; at the estimate, anchor a small focus guide to a relevant junction and let the calculation clear. No data labels on an unrelated corner.','01 Signal Path — precise sparse leader.','The highlighted region and scientific term match the voice.'),
 ('b045','Выделение даты и источника','march','Use a thin warm underscan beneath the exact March date and a small source slug. Match the color to the announcement background and leave readable evidence.','12 The Source — contact shadow on paper.','No unsupported breaking-news date or staged headline.'),
 ('b109','Выноска к подтверждаемому источнику','headlines','Put the amount only in the relevant 2018 quote/caption and preserve its reported refundable status. If the exact quote is used in the previous beat, identify the same source but use a different verified still and no duplicate edit.','07 Estimate — crop to the relevant clause.','Viewer can distinguish reporting on a refundable deposit from a current buying price.'),
 ('b134','Параллакс в фото','it','Separate a foreground image edge and background wall on a licensed anonymous family-snapshot composition; a remembered object softens into a reflection, no fake audio or claim result.','04 Scale — glass masks a small part of an image.','Shot reads as a thought experiment, not evidence that memories were transferred.'),
 ('b143','Перекрытие графики при движении камеры','server','If the room geometry supports it, let a small perspective text plane sit behind recorded rack handles, increasing opacity only when it is readable. “Who owns the server?” as a question, not speculation presented as law.','05 Capacity — frame naturally occludes letters.','Movements and foreground occlusion track the real rack, and the overlay is incidental to the live shot.')
]
for id,m,cue,detail,ref,test in overlay:
 q=V[id]
 if q['kind']=='G':print('WHY',id);continue
 hit=[(i,x) for i,x in enumerate(w0) if x['start'] is not None and x['word']==cue and q['start_seconds']-.01<=x['start']<q['end_seconds']]
 if hit:
  idx,x=min(hit,key=lambda p:abs(p[1]['start']-(q['start_seconds']+min(2,q['duration_seconds']/2)))); at=x['start']; word=x['word']
 else:
  idx=q['anchor']['word_index'];word=q['anchor']['word'];at=q['start_seconds']
 q['planned_overlays'].append({'technique':m,'word_index':idx,'word':word,'time_seconds':round(at,4),'implementation':detail,'reference':ref,'pass':test})
assert len([x for s in shots for x in s['planned_overlays'] if x['technique'] in {v[1] for v in overlay[:5]}])==5
macro={'SIGNAL PATH':'01 Signal Path','HEAT PATH':'02 Heat Path','PRESSURE':'03 Pressure','SCALE':'04 Scale','CAPACITY':'05 Capacity','FIVE OF TEN':'06 Five of Ten','ESTIMATE':'07 Estimate','SHIFT':'08 Shift','CATCHMENT':'09 Catchment','DISTRIBUTION':'10 Distribution','UNDER THE OCEAN':'11 Under the Ocean','THE SOURCE':'12 The Source'}
chapter_lines={1:'Portland opening and the claim',6:'What a wiring map does and does not encode',17:'The fly demo underneath the headline',27:'Inside one cubic millimeter',35:'What has actually been mapped',40:'What a mouse memory experiment showed',47:'Nectome, preservation and uncertainty',57:'A copy, not a demonstrated transfer',66:'The choice'}
for i,q in enumerate(shots):
 desc=q['visual_and_source']
 selected=[v for k,v in macro.items() if k in desc]
 if not selected:selected=['12 The Source' if q['kind']=='P' else '08 Shift' if q['kind']=='V' else '01 Signal Path']
 q['reference_sheets']=selected
 q['proof_or_illustration']='Use original source and rights where traceable; otherwise clearly label plausible illustrative footage without asserting people, place, species, or event identity.' if q['kind']=='V' else 'Primary image with a real source and rights; accurately label illustrative substitutes and do not invent a document.' if q['kind']=='P' else 'Original vector reconstruction; put model/hypothetical labels where evidence is not direct. Spell out what is conditional, no unverified scale or clinical claim.'
 q['qc_pass']=('Opening must be moving recorded footage at frame zero; no slate. ' if i==0 else '')+'Viewer can connect the named object and visible change to the actual anchor phrase. Hold the result to read it; credit evidence without covering it. No arbitrary effects or repeated scene layout.'
 if i+1<len(shots):
  z=shots[i+1]; shift={'V':'environment or physical action','P':'exact evidence and spatial detail','G':'mechanism or interpretation'}[z['kind']]
  q['boundary']=f"At {z['start_seconds']:.3f}s on “{z['anchor']['word']}”, cut to {shift}. Preserve a shared material/shape or an explicitly marked change of source; do not blur over weak continuity."
 else:q['boundary']='Hold until the last spoken word ends; stop exactly at the locked duration.'
 if q['secondary'] is not None:
  q['secondary']['action']='Shift attention from the establishing object to its most relevant detail in this shot without replacing the underlying material; use apparent subject motion in V, evidenced edge/crop in P, and a geometry/occlusion change in G. The plan’s named detail stays the target.'
 q['sound_event']='None by default. Preserve real ambience only when it belongs to the pictured context.'
 if q['kind']=='G' and q['line'] in [1,9,22,28,30,31,32,33,38,53,63,69]:
  q['sound_event']='At the visible reveal only, add one quiet local accent (click for a join, low onset for a large scale reveal, swish for a change of attention); select in step 8 after visuals locked.'
d['chapters']=[{'start':next(q['start_seconds'] for q in shots if q['line']==n),'title':s} for n,s in chapter_lines.items()]
d['change_event_count']=len(shots)+sum(s['secondary'] is not None for s in shots)
d['average_seconds_between_changes']=round(d['voice_seconds']/d['change_event_count'],2)
d['voice_words_sha256']=hashlib.sha256((w/'audio/words.json').read_bytes()).hexdigest()
d['plan_stage']='Step 2 completed: exact speech anchors and editorial intentions, no assets selected or rendered.'
d['reference_review']={
 'macro':'Verified all twelve archive image checksums; reviewed every reference composition. Use specific geometry/material/light sheets per shot; no copying their imagery.',
 'blue_dot':'Recovered original approved 30-second reference from author-owned package; sampled key frames at 4/13/25 seconds. Motion-first real opener, placement of light cues on natural scene features, retain scale anchor.',
 'hong_kong_and_luxembourg':'Exact original movie assets unavailable in Library; used the project archive’s timecoded primary visual review and verified named Rutube title pages. No claim of fresh full playback. Scene design takes the documented real-frame anchors and comparison/occlusion techniques only.'
}
assert 33.0<=d['ratio_percent']['V']<=35.0
assert all(abs(d['ratio_percent'][s]-33)<=1 for s in ('P','G'))
assert d['frame_count']==28089 and len(shots)==167 and sum(q['end_frame']-q['start_frame'] for q in shots)==28089
assert all(q['kind']!='V' or q['duration_seconds']<=10 for q in shots)
assert d['average_seconds_between_changes']<4.2
Path('timeline-plan.json').write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
print(d['ratio_percent'],d['change_event_count'],d['average_seconds_between_changes'],len(shots))
for id,*_ in overlay:
 q=V[id]; print(id,q['kind'],[(s['technique'],s['time_seconds']) for s in q['planned_overlays']])
