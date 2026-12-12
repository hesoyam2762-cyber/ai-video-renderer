from pathlib import Path
import math,json,csv,sys
w=Path(sys.argv[1]); cue=json.loads((w/'intro-cues.json').read_text())
n=math.ceil((cue['intro_end']+.65)*30)
after=next((x['start'] for x in cue['opening'] if x['start'] is not None and x['start']>=cue['intro_end']-.003),cue['intro_end']+.12)
audio_trim=max(cue['intro_end'],min(after-.04,cue['intro_end']+.19))
def frame(name, fallback):
 x=cue['anchors'].get(name,{}).get('start')
 return round(30*x) if x is not None else round(n*fallback)
# Put the car, the answer, and the pass visibly on screen while the voice says them.
ask=frame('asked',.205)
nobody=frame('nobody',.414)
fewer=next(round(30*x['start']) for x in cue['opening'] if x['word']=='fewer' and x['start'] is not None)
edge=[0,ask-35,ask-5,nobody+53,fewer-5,n]
assert n>=630 and all(b>a for a,b in zip(edge,edge[1:]))
rows=[
 ('inside','video','ROBOTAXI','Real cabin shot breathes; Full-bleed real interior, thin open copper orbit enters on “stopped”; editorial accent, no telemetry.','Blue Dot 00:18, physical context; HK 00:01.44, concrete question'),
 ('map','still','AUSTIN, TEXAS','Physical archival paper and a fine open copper curve; diagram remains unaltered.','HK 21:59.16, evidence continues holding its scale'),
 ('diagram','motion','THE CAR ASKED FOR HELP','A polished open copper filament grows from the stopped vehicle to a recessed machined receiver; answer returns and the car moves independently past active stop arms.','Lux 17:32.44, an anchored circular point carries attention from evidence to schematic; Blue Dot 00:25, real depth/occlusion'),
 ('highway','video','NO CRASH REPORTED','Cut from the held stop arm to a wide flow of cars; widen from one event to many miles without presenting this as the same location.','HK 00:01.44, question expands in scale'),
 ('study','still','ABOUT 95% FEWER CLAIMS','Matte archival stock beside open titanium fins; copper rail contracts on “fewer” and locks at 4.8% with the 95.2% result and exact metric.','Lux 00:58.88, same lamp shape survives section change; Macro 01/07, material for data and source')]
out=[]
for i,(k,kind,title,action,refs) in enumerate(rows):
 a,b=edge[i:i+2];out.append(dict(key=k,kind=kind,title=title,action=action,reference=refs,lo=a,end=b))
d={'frame_count':n,'audio_trim':audio_trim,'shots':out,'anchors':{k:round(v['start']*30) for k,v in cue['anchors'].items()},'audio_note':'Google Algenib voice, original low tonal bed; source clips muted so illustration has no invented incident sound.'}
d['anchors']['fewer']=fewer
d['proportions']={k:round(sum(s['end']-s['lo'] for s in out if s['kind']==k)/n*100,2) for k in ('video','still','motion')}
assert d['proportions']['video']>=35,d
(w/'preview-timeline.json').write_text(json.dumps(d,indent=2))
with (w/'edit-second-map.csv').open('w',newline='') as f:
 t=csv.writer(f);t.writerow(('second','frame','narration','picture','overlay_action','audio','reference'))
 for f0 in range(0,n,30):
  shot=next(s for s in out if s['lo']<=f0<s['end'])
  spoken=' '.join(z['word'] for z in cue['opening'] if z['start'] is not None and f0/30<=z['start']<(f0+30)/30)
  t.writerow((f0/30,f0,spoken,shot['key'],shot['action'],d['audio_note'],shot['reference']))
print(json.dumps(d['proportions']))
