"""Generate privacy-safe Roomba/Echo beats from the private local alignment data."""
import json,sys,hashlib
from pathlib import Path
src=Path(sys.argv[1]);out=Path(sys.argv[2]); data=json.loads(src.read_text());w=data['words']
assert data['voice_sha256']=='37d54d5466303b64ba92d2b749547bb5ea5cd7378fa8d9aaa0ff709f5f77aa54'
rows=[
(12026,12198,'live','roomba-floor-low-angle','Different actual robot crosses light at floor level; no reuse of prior robot cut. Keep full physical action rather than punctuating several arbitrary trims.',[(1106,'ROBOT VACUUM')]),
(12198,12321,'still','mit-report-credit','Actual publication identification plus a sourced headline only if rights allow. Never reproduce article preview containing any leaked image.',[(1110,'LATE 2022'),(1113,'MIT TECHNOLOGY REVIEW')]),
(12321,12493,'motion','trial-image-departs','Empty stylized development unit captures a harmless sock next to a baseboard. Then the image frame slides through an illustrated group boundary.',[(1120,'DEVELOPMENT UNITS'),(1129,'PRIVATE ONLINE GROUPS')]),
(12493,12583,'live','dust-and-clean-floor','Real wheel or floor dust angle, not an actual leak photo; intentional short visual joke.',[]),
(12583,12719,'motion','missing-private-image','A neutral blank thumbnail remains matte while a thin camera wedge passes over an empty corridor. Explicitly states leaked images not shown. No person, toilet, or reenacted moment.',[(1141,'PRIVATE PHOTOS NOT SHOWN')]),
(12719,12828,'still','retail-vs-test','Exact iRobot retail Roomba product with still labeled not a test unit. Do not mix sterile real product with claims about trial unit hardware geometry.',[(1154,'DEVELOPMENT UNITS'),(1158,'RETAIL EXAMPLE / NOT THE TEST UNIT')]),
(12828,12921,'still','test-consent-company','Actual iRobot context separate from journalist paragraph. Label company says participants agreed to data collection, not that they agreed to the later sharing.',[(1160,'IROBOT SAID'),(1164,'PARTICIPANTS CONSENTED TO COLLECTION')]),
(12921,13122,'motion','labeling-sock-workflow','Look straight down as harmless original floor image slides into labeling unit. Actual outline marks one visible sock and a separate object only when named, not hidden images.',[(1173,'EXTERNAL CONTRACTOR'),(1175,'LABELING'),(1185,'SOCK')]),
(13122,13289,'motion','copy-leaves-chain','Clearly show one copied synthetic image separates from legitimate label workflow into another layer, then article attribution in smaller type. No insight about real group locations or credentials.',[(1191,'SOME WORKERS SHARED IMAGES'),(1202,'REACHED REPORTERS')]),
(13289,13396,'still','irobot-says-cut-ties','Explicit attribution to iRobot’s statement about ending that contractor relationship. Not an image of the contractor or the actual leaked material.',[(1203,'IROBOT SAID'),(1206,'ENDED CONTRACTOR RELATIONSHIP')]),
(13396,13523,'live','real-unbranded-robot','Grounded real wheels and ordinary swerving routine. Emphasis this is ordinary cleaning, not reconstructed villain surveillance.',[]),
(13523,13655,'live','low-nature-context','Different household context: a single sock visibly left on the floor, no realistic private imagery. Use an actual relevant clip only if the object is identifiable.',[]),
(13655,13800,'motion','data-physical-drum','A row of small image swatches feeds into tactile translucent rack; visual scale increases as machine is named, not an unsupported count.',[(1238,'TRAINING DATA'),(1243,'HUMAN CONTEXT')]),
(13800,13952,'motion','looked-at-copy','One opaque card crosses its permitted track into a shadowed viewing edge and stops. A subtle disclosure remains. Never illustrate an identifiable subject inside home.',[(1252,'SUPPLY CHAIN'),(1259,'A PHOTO NOT MEANT FOR THEM')]),
(13952,14183,'motion','house-to-server-view','Widen the path to show device → maker → outside contractor; evidence scope is earlier account, no suggestion all home devices share such a chain.',[(1282,'MAKER'),(1285,'SERVER'),(1289,'OUTSIDE CHAIN')]),
(14183,14282,'live','exact-echo-independent-take','True differently sourced Echo interaction on mention of voices; product may not be one of three models; strip source audible voices.',[(1296,'VOICE')]),
(14282,14451,'still','echo-removal-date','Real Echo context held in photo tile with separate large truthful historical feature-title. Do not use too-small literal app screenshot with unverified setting.',[(1298,'MARCH 2025'),(1305,'AMAZON ECHO'),(1308,'DO NOT SEND VOICE RECORDINGS')]),
(14451,14600,'motion','old-local-loop','Place speaker on isolated plane and loop voice only into device processing. Tiny model scope appears at exact time, no suggestion all Echo devices worked this way.',[(1316,'ON-DEVICE PROCESSING'),(1319,'3 COMPATIBLE MODELS'),(1327,'U.S. CUSTOMERS USING ENGLISH')]),
(14600,14806,'motion','small-use-cloud','One large qualifier with <0.03%, Amazon said. Animate local branch fade and a separate cloud route lighting at Amazon’s explanation. Do not show guessed denominator of compatible owners.',[(1330,'FEWER THAN 0.03% USED IT, AMAZON SAID'),(1347,'CLOUD PROCESSING')]),
(14806,15002,'motion','retain-not-process','After graph shows cloud processing as physical boundary, move optional storage gate out of path on not save, then dissolve retained record on deleted. No claim data never reaches cloud.',[(1353,'STILL A STORAGE CHOICE'),(1357,'DO NOT SAVE'),(1367,'DELETED AFTER PROCESSING')]),
(15002,15116,'live','speaker-by-window','Real second speaker composition contrasted with algorithm traces; two perspectives begin after the pause. Product context only.',[]),
(15116,15294,'still','small-use-stat-context','Different image evidence of actual device among daily electronics; reuse user statistic only with explicit Amazon attribution and clear unit.',[(1383,'RARELY USED'),(1395,'NEW FEATURES USE CLOUD, AMAZON SAYS')]),
(15294,15516,'motion','cloud-choice-two-views','Show parallel options independent and then overlapping as narrator says both can be true. One comparison rail changes capacity, other choices, not a false causal equation.',[(1402,'MORE CAPABILITY'),(1404,'MORE CLOUD'),(1406,'FEWER CHOICES')]),
(15516,15645,'live','airfryer-approach','Only actual air fryer opening in kitchen; not deep-fat device. Use exact manufacture attribution only if known.',[]),
(15645,15801,'still','tested-fryers-which','Verified model image(s) and historical Which? attribution. Explicit no inference to pictured model if exact identity or scope uncertain.',[(1424,'WHICH? / 2024 TEST'),(1436,'REQUESTED DATA')]),
(15801,16016,'motion','data-geography-uk-china','Verified geographic boundaries, two tracks from tested device context to China; avoid depicting a specific London location, route, or endpoint if not established; sources acknowledge privacy notices.',[(1439,'TWO TESTED BRANDS'),(1447,'SERVERS IN CHINA'),(1453,'DISCLOSED IN PRIVACY NOTICES')]),
(16016,16158,'live','assessed-door-camera-generic','Actual generic doorbell close or camera hardware focus with separate reporting overlay; not particular Which sample unless matched.',[(1464,'TESTED CAMERAS & DOORBELLS')]),
(16158,16324,'motion','tracker-sample-bounds','Put separate Google service indicator for all assessed products, and Meta/TikTok subordinate under Some Devices. Do not imply same hardware uses every tracker.',[(1475,'GOOGLE / ALL ASSESSED BRANDS'),(1478,'SOME DEVICES'),(1482,'META'),(1484,'TIKTOK')]),
(16324,16572,'live','honest-product-use','Household device performs useful actual job with clean real footage; phrase recognizes the stated reasons, not a testimonial from stock subjects.',[(1495,'PRODUCT IMPROVEMENT'),(1498,'PERSONALIZATION')]),
(16572,16718,'motion','purpose-vs-data','Keep product operation on one tangible plane while permission leaf is physically elsewhere; ask whether the item is needed, not all data always pointless.',[(1510,'DOES THE REQUEST MATCH THE JOB?')])
]
items=[]
for a,b,kind,key,action,cues in rows:
 assert not items or items[-1]['stop']==a
 outc=[]
 for idx,label in cues:
  q=w[idx];f=round(q['start']*30)
  assert a<=f<b,(q,a,b)
  outc.append(dict(index=idx,word=q['word'],at=f,label=label))
 items.append(dict(id=f're-{len(items)+1:02}',start=a,stop=b,kind=kind,asset=key,action=action,cues=outc,cost_per_frame={'motion':1.68,'live':.52,'still':.7}[kind]))
out.write_text(json.dumps({'status':'authored chapter picture sequence; media parity and visual gate pending','frame_rate':30,'in':12026,'out':16718,'voice_sha256':data['voice_sha256'],'word_data_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'scenes':items},ensure_ascii=False,indent=2)+'\n')
print(f'{len(items)} aligned slots, {items[-1]["stop"]-items[0]["start"]} contiguous frames')
