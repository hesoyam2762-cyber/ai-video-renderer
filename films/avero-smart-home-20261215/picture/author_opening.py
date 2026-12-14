"""Reproduce the opening edit lock from the verified clean narration and source probe reports."""
import json, hashlib, sys, re
from pathlib import Path
src=Path(sys.argv[1])
words_path=src/'16815192729'/'words.json'
words=json.loads(words_path.read_text())['words']
refs={x['id']:x for run in ('16815528743','16814503846')
      for x in json.loads((src/run/'metadata.json').read_text())}
out=Path(sys.argv[2])
for k,filename,u,dur,w,h,credit,license in [
 ('load','load-laundry.mp4','https://videos.pexels.com/video-files/4440711/4440711-hd_1920_1080_25fps.mp4',4.52,1280,720,'Pexels contributor, clip 4440711','Pexels License'),
 ('lg','lg-washer.jpg','https://upload.wikimedia.org/wikipedia/commons/0/07/LG_washing_machine.jpg',None,3072,4096,'DiwangPingkian / Wikimedia Commons','CC BY-SA 3.0'),
 ('laundromat','washing-illustration.webm','https://upload.wikimedia.org/wikipedia/commons/a/a2/The_washing_machine_that_is_being_operated.webm',24,1920,1080,'Fitrah 9131 / Wikimedia Commons','CC BY-SA 3.0'),
 ('ring','ring-doorbell.jpg','https://upload.wikimedia.org/wikipedia/commons/2/26/Ring_video_doorbell.jpg',None,4253,3456,'Ring via Wikimedia Commons VRT','CC BY-SA 4.0'),
 ('roomba','roomba.jpg','https://upload.wikimedia.org/wikipedia/commons/9/9c/Irobot_Roomba_Combo_505_plus.jpg',None,4032,3024,'Alessio de la cote / Wikimedia Commons','CC0'),
 ('vizio','vizio-remote.jpg','https://upload.wikimedia.org/wikipedia/commons/b/b6/Vizio_Smart_TV_Remote_Model_XRT140.jpg',None,2613,3893,'TaurusEmerald / Wikimedia Commons','CC BY-SA 4.0'),
]:
 f=Path('smart-home-assets')/filename
 refs[k]=dict(id=k,source_url=u,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
              duration=dur,video={'width':w,'height':h},credit=credit,license=license)
def f(i): return round(words[i]['start']*30)
# Cue entries list measured word indices, never guessed timestamps.
# Kinds represent the PRIMARY image only. A title over a live take is not motion footage.
# Time source is in seconds; no slowdowns or repeated source windows.
# Non-published opening workprint, pending independent synchronized review.
rows=[
(0,125,'live','close_drum',0.0,'Start on actual turning cloth. Date appears after the narrator first says birthday; the word is a premise, not evidence.',[(5,'BIRTHDAY?','right')]),
(125,255,'live','load',.05,'Hands load real fabric; a visual punch on wet socks. Clip verified at 4.52s, never stretched.',[]),
(255,386,'live','spin',.5,'Hard cut to a room-scale washer, distant hose and clutter distinguish it from the glass macro. This is not LG test footage.',[(17,'ILLUSTRATION','footer')]),
(386,589,'graphics','which',0,'Publication year drops into an independent contextual investigation view; a phone-shaped boundary shows this concerns setup software.',[(30,'2023','lead'),(37,'WHICH?','lead2'),(44,'SMART-DEVICE APPS','sub')]),
(589,686,'still','lg',0,'Exact company product photo, explicitly not the tested unit; mandatory item anchored on birth date.',[(49,'LG PRODUCT EXAMPLE','footer'),(57,'BIRTH DATE REQUIRED','right')]),
(686,987,'graphics','permissions',0,'Data requests leave the phone plane in two lanes. A hard coral inset stays with mandatory birth date; other requests are visually separate, not asserted all mandatory.',[(60,'OTHER REQUESTS','head'),(65,'NAME','detail'),(67,'EMAIL','detail'),(70,'PHONE NUMBER','detail'),(72,'PRECISE LOCATION','detail'),(77,'PHONE CONTACTS','detail'),(80,'APP SETUP, NOT THE DRUM','foot')]),
(987,1100,'live','laundromat',8.55,'A real turn of the drum supplies the visual reply to “not the drum.” No interface appears over the generic footage.',[(83,'ILLUSTRATION','footer')]),
(1100,1214,'live','kitchen',3.3,'Domestic wide shot serves as a calm setup to the question; it depicts no identified subjects in the cases.',[]),
(1214,1301,'live','laundromat',18.10,'Step back to a real laundromat wall; the earlier source window is not repeated.',[]),
(1301,1428,'graphics','house',0,'Four separate rooms illuminate in a cutaway, but their possible data trails are not yet visible. The question organizes the subjects instead of listing them out of context.',[(103,'WHAT DO THEY KNOW?','head')]),
(1428,1466,'live','doorbell',1.25,'Vertical close-up held in a native center cut; the pressing hand crosses the door trim.',[]),
(1466,1511,'live','tv',.55,'Actual television screen with program imagery covered if any appears; an example only.',[]),
(1511,1580,'live','echo',1.25,'The real Echo light ring illuminates, physically distinct from the laundry drum and TV.',[]),
(1580,1671,'live','vacuum',2.4,'Wide low floor angle tracks an actual cleaner rather than a staged victim.',[]),
(1671,1797,'graphics','camera',0,'Illustrated camera field of view reaches a house interior; never show a bedroom victim or suggest this is actual footage.',[(142,'FTC SETTLEMENT','head'),(144,'INDOOR CAMERA','right')]),
(1797,1932,'live','remote',.55,'Close thumb and remote with unrecognizable screen; data strip appears at “writing down” and is illustrative.',[(155,'VIEWING DATA?','right')]),
(1932,2032,'still','roomba',0,'Exact retail brand example; no leaked photos and not identified as a development model.',[(166,'TEST IMAGES','right'),(170,'RETAIL EXAMPLE • NOT A TEST UNIT','footer')]),
(2032,2164,'graphics','five',0,'Five physical counters step in to announce five checks; elapsed-time mark appears at ten minutes.',[(178,'5 PRIVACY CHECKS','head'),(186,'ABOUT 10 MINUTES','foot')]),
(2164,2279,'live','breakfast',4.2,'Real tabletop context; a held calm breath in the story, no allegation associated with the people on screen.',[]),
(2279,2362,'live','phone_pen',.9,'A hand pauses above a familiar screen; foreground control retained rather than a literal fake lake.',[]),
(2362,2543,'graphics','scope',0,'Text in two separate relief levels distinguishes allegations from company responses. No visual arrow implying a court finding.',[(215,'ALLEGATION','lead'),(221,'COMPANY RESPONSE','lead2')]),
(2543,2676,'live','phone_table',2.2,'Overhead phone in use sets up how much owners understand, not an actual survey participant.',[]),
(2676,2838,'graphics','ico',0,'Actual ICO survey identity and verified respondent base before any statistic appears; no claim to show an actual publication screenshot.',[(245,'UK ICO RESEARCH','head'),(250,'JUNE 2026  /  2,080 ADULTS','foot')]),
(2838,3219,'graphics','survey',0,'Two equivalent untruncated scales with independent values; 97 only on spoken first figure, 14 only on spoken second.',[(259,'97%','upper_number'),(274,'14%','lower_number')]),
]
seen={}
items=[]
for n,(a,b,kind,key,t,description,cues) in enumerate(rows):
 assert not n or a==rows[n-1][1]
 assert b>a
 if kind=='live':
  d=refs[key]['duration']; end=t+(b-a)/30
  assert end<=d+1e-6,(key,end,d)
  assert all(q<=t or p>=end for p,q in seen.get(key,[])),key
  seen.setdefault(key,[]).append((t,end))
 vals=[]
 for i,txt,pos in cues:
  q=f(i)
  assert a<=q<b and q>=a,(key,txt,a,q,b)
  vals.append({'at':q,'word':words[i]['word'],'index':i,'text':txt,'position':pos})
 items.append(dict(id=f'sm-{n+1:03d}',start=a,stop=b,kind=kind,asset=key,source_start=t,
   action=description,cues=vals,cost_per_frame={'live':.52,'still':.7,'graphics':1.68}[kind]))
assets={}
for item in items:
 k=item['asset']
 if k not in refs: continue
 v=refs[k].copy()
 if not v.get('license'):
  if 'pexels.com' in v['source_url']:
   ident=re.search(r'/([0-9]+)/?$',v['source_url']).group(1)
   v.update(credit=f'Pexels contributor, clip {ident}',license='Pexels License',license_url='https://www.pexels.com/license/')
  else:
   v.update(credit={'spin':'Golha / Wikimedia Commons','echo':'Pittigrilli / Wikimedia Commons','vacuum':'Nesnad / Wikimedia Commons'}[k],
            license={'spin':'CC BY-SA 4.0','echo':'CC0','vacuum':'CC BY 4.0'}[k])
 assets[k]=v
payload=dict(status='authored preflight cut, not final review',frame_rate=30,
 absolute_first=0,absolute_end_exclusive=rows[-1][1], narration_artifact=16815192729,
 voice_sha256='37d54d5466303b64ba92d2b749547bb5ea5cd7378fa8d9aaa0ff709f5f77aa54',
 words_sha256=hashlib.sha256(words_path.read_bytes()).hexdigest(),scenes=items,assets=assets)
out.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
print(f"{len(items)} shots", {k:round(sum(s['stop']-s['start'] for s in items if s['kind']==k)/30,2) for k in ('live','still','graphics')})
