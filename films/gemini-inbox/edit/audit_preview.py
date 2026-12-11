from pathlib import Path
import math, json, sys, csv, subprocess, re
p=Path(sys.argv[1]); d=json.loads((p/'intro-cues.json').read_text())
a={k:float(v['start']) for k,v in d['anchors'].items()}
n=math.ceil((float(d['intro_end'])+.42)*30)
def cut(ts):return max(0,math.ceil(ts*30))
bounds=[0,cut(max(.8,a['spreadsheet']-.52)),cut(max(a['spreadsheet']+.48,a['promise']-.70)),cut(a['hypothetical']+.57),cut(max(a['hypothetical']+2.57,a['rival']-.72))]
bounds.append(cut(max(bounds[4]/30+1.9,a['send']-2.15)));bounds.append(cut(a['epilogue']-.18));bounds.append(n)
assert all(x<y for x,y in zip(bounds,bounds[1:])),bounds
beats=[
 ('Illustrative live shot; request in foreground; neutral light','Live-action hand motion; editorial caption stays static','Blue Dot 00:25.3–29.3; front-hand occlusion remains intact; no claim of screen perspective tracking','Opening, no transition','Office tone and voice'),
 ('Archived spreadsheet; same cool/amber palette','Old estimate rises at spreadsheet; toolbar remains fixed','HK 00:01.44; camera enlarges the actual question to its source','Cut from context to evidence; opaque cut','Low paper/electronic texture'),
 ('Draft plus separated, blocked Send key','Archived estimate physically travels; the amber mark becomes an underline','Lux 00:58.88–00:59.04; same element carries across environments','Match by the old-estimate chip; no sent state','Tiny mechanism contact under promise'),
 ('Dated source summary; its paper remains fixed','Cloud apps appear at independently staggered times while source stays legible','HK 21:59.16; source anchors the changing background','Hard sentence-boundary cut; literal scenario becomes labeled evidence','Bed dips at evidence pivot; voice stays continuous'),
 ('Eligible shared work; physically separate model selectors','Amber pin moves to Claude only at Anthropic; YouTube audience sees opt-in result','Lux 18:54; amber follows real contours and the second route','Cut to close shot of independent choice; not a screenshot or global toggle','Quiet rail texture under named action'),
 ('Final unsent state and physical gate','Signal advances but stops visibly short before SEND. No click, no email sent','Blue Dot 00:25.3–29.3; foreground occlusion and real relative depth','Continuity from amber routing to the closed gate','Tiny stop thud instead of send chime'),
 ('Back to the illustrative desk at 4:50 Friday; clock over differently cropped live-action plate','Context returns to a practical deadline; no invented customer details','HK 00:01.44, broader mechanism returns to its first human subject','Hard cut after the question and natural speech pause','Ambient office tone continues until end')]
prefix=p/'edit-second-map.csv'
with prefix.open('w') as f:
 w=csv.writer(f);w.writerow(['frame / first frame zero','start_s','source speech with verified start/end','visible / before-after','action','reference','edit or reveal','sound'])
 points=sorted(set(range(0,n,30))|set(bounds[:-1])|{cut(v) for v in a.values()})
 for i,x in enumerate(points):
  j=max(k for k,b in enumerate(bounds[:-1]) if b<=x)
  follow=points[i+1] if i+1<len(points) else n
  words=' '.join(f"{z['word']}({z['start']:.2f}–{z['end']:.2f})" for z in d['opening'] if z.get('start') is not None and z['start']<follow/30 and z['end']>x/30)
  w.writerow([x,round(x/30,3),words,*beats[j]])
(p/'preview-timeline.json').write_text(json.dumps({'frame_count':n,'cuts':bounds,'anchors':a},indent=2))
if len(sys.argv)>2:
 f=Path(sys.argv[2]); r=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(f)]))
 v,b=r['streams'];assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']),b['codec_type'])==(1920,1080,'30/1',n,'audio'),r
 assert abs(float(v['duration'])-float(b['duration']))<.10
 subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(f),'-f','null','-'],check=True)
