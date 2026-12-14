"""Frame-bound finale on documented defensive privacy, no public voice input."""
import json,sys,hashlib
from pathlib import Path
src=Path(sys.argv[1]);out=Path(sys.argv[2]); data=json.loads(src.read_text());w=data['words']
assert data['voice_sha256']=='37d54d5466303b64ba92d2b749547bb5ea5cd7378fa8d9aaa0ff709f5f77aa54'
rows=[
(16718,16844,'live','ordinary-outside-light','Clean natural shot into a doorway, contrast domestic protection with ordinary street, no true camera threat alleged.',[(1527,'NOTHING TO HIDE?')]),
(16844,16965,'motion','life-type-behind-wall','Deep spatial type along a home wall with door-edge occlusion. Let large PATTERN OF LIFE come fully into view before next example.',[(1537,'PATTERN OF LIFE')]),
(16965,17074,'live','pattern-thermostat','Real thermostat dial or radiator thermostatic control illustrating the first fixture. No claims this particular unit logs data.',[(1547,'THERMOSTAT / EXAMPLE')]),
(17074,17101,'live','pattern-lamp-click','True lamp comes on exactly on lamp phrase. Brief shot works as an accumulating picture-in-picture with later fragments; hold visibility through their arrival.',[(1549,'LAMP')]),
(17101,17137,'live','pattern-television-glass','Real remote pressed and TV light reflected. Display in accumulating comparison; no viewing data shown as authentic household record.',[(1551,'TV')]),
(17137,17163,'live','pattern-doorbell-threshold','True hand presses a distinct protected doorway. One third device activity, no residents identified.',[(1553,'DOORBELL')]),
(17163,17272,'live','pattern-speaker-context','Real light ring, combine five prior accumulated glimpses into one across the spoken sentence, not five overly brief isolated titles.',[(1556,'SPEAKER'),(1562,'A SMALL PART OF THE ROUTINE')]),
(17272,17455,'motion','combine-day-pattern','Five isolated activity marks align onto one fictional day line at brought together. Reveal wake, leave and visitor only as possibilities. Physical household colors, no example private zip/address data.',[(1572,'TOGETHER'),(1579,'WAKES UP'),(1581,'LEAVES'),(1584,'VISITORS')]),
(17455,17632,'still','pattern-non-universal','Neutral home appliance arrangement, readable label says illustrative combination, not that every brand combines records. No stock person attached to real case.',[(1588,'NOT EVERY BRAND COMBINES THESE'),(1599,'MORE REVEALING TOGETHER')]),
(17632,17759,'live','quiet-action-diary-lead','Close actual time passing in room via light and activity, not reenacted spy drama.',[]),
(17759,17930,'motion','marks-to-paper-diary','Earlier date marks become lines on clean physical paper on phrase diary. Paper occludes line briefly then empty example page ends the metaphor.',[(1616,'SMALL CLUES'),(1622,'A DIARY')]),
(17930,18058,'live','neutral-data-shelf','Real wide device shelf or ordinary desk hardware; context for storage risk, no hacked workstation visual.',[]),
(18058,18294,'motion','retained-vs-uncollected','Physical storage bins clearly labeled. One retained copy can detach across a second depth, while the never-collected bin has nothing to detach. Conditional not inevitable breach.',[(1635,'RETAINED DATA'),(1642,'COULD BE EXPOSED'),(1647,'NEVER COLLECTED')]),
(18294,18409,'motion','five-checks-physical-map','Fresh typographic beat, return to five anchored actions with accelerated but readable cadence. Reuse earlier concept only, not a template.',[(1664,'FIVE CHECKS / ABOUT TEN MINUTES')]),
(18409,18530,'live','fix-remote-close','Actual TV privacy menu context or generic TV hardware and hand. Do not have a real person in a case example. Settings label proved separately.',[(1667,'1 / YOUR TV')]),
(18530,18727,'still','fix-menu-accurate-options','Verified example setting still for real TV model if available, otherwise clearly separated example showing the four narrated phrases without fake brand logo.',[(1678,'VIEWING INFORMATION'),(1680,'CONTENT RECOGNITION'),(1682,'INTERACTIVE FEATURES'),(1685,'PERSONALIZED ADS')]),
(18727,18985,'motion','fix-separate-controls','Explicit brand-name variation note. Recognition moves from on to off while streaming remains its own unchanged track; defensively scoped consumer action.',[(1687,'NAMES VARY BY BRAND'),(1691,'TURN OFF UNWANTED SETTINGS'),(1711,'STREAMING APPS ARE SEPARATE')]),
(18985,19072,'live','fix-phone-in-hand','Real phone hand angle unlike opening; no actual address/birthdate displayed.',[(1713,'2 / YOUR ACCOUNTS')]),
(19072,19251,'still','fix-phone-permissions','Reconstructed permission list close on one field after another; no model-specific operating-system claim or instruction to enter actual personal information.',[(1722,'BIRTHDAY'),(1724,'GENDER'),(1726,'CONTACTS'),(1730,'PRECISE LOCATION')]),
(19251,19386,'motion','fix-optional-skip','Question appears independent from phone then explicitly optional field closes. Does not promise bypass of mandatory entry.',[(1735,'DOES THE DEVICE NEED IT?'),(1744,'OPTIONAL'),(1745,'SKIP IF OPTIONAL')]),
(19386,19514,'live','fix-return-washer','Distinct real cloth/washer angle as narrated example. Do not silently repeat opener or imply actual modern LG requirements.',[]),
(19514,19712,'live','fix-camera-livingroom','Real empty living-room doorway or secured known camera product plane, no prerecorded people. Label general illustration.',[(1761,'3 / YOUR CAMERAS'),(1773,'LIVING ROOM')]),
(19712,19843,'still','fix-camera-private-room','Actual neutral empty interior threshold still, no manufactured recording laid over private person. Consider not placing cameras in private rooms.',[(1782,'BEDROOM OR BATHROOM')]),
(19843,20016,'motion','fix-camera-optional-controls','Reconstructed accessible controls with independent toggles that turn off only optional unused features. Words align but hold all three labels briefly for legibility.',[(1793,'OPTIONAL CLOUD FEATURES'),(1796,'FACE RECOGNITION'),(1800,'UNUSED AI FEATURES')]),
(20016,20122,'motion','fix-camera-retention-clock','Use a material time dial to shorten retention with no universal number or claim all manufacturers can do it.',[(1808,'SHORTER RETENTION, IF AVAILABLE')]),
(20122,20207,'live','fix-update-device','Show harmless verified software update screen only or maintain illustrative interface labeling. If possible show device rather than generic IT people.',[(1814,'4 / SECURE YOUR ACCOUNTS'),(1815,'UPDATE DEVICES')]),
(20207,20290,'motion','fix-distinct-key-factors','Separate distinct keys illustrate different passwords, then second confirmation as independent step; no real token/code, intrusion or bypass.',[(1819,'UNIQUE PASSWORDS'),(1822,'TWO-FACTOR AUTHENTICATION')]),
(20290,20415,'live','fix-controls-real-fixtures','Accumulating real camera, lock, and speaker footage; distinguish device ownership and operations. No hardcode password or attack demo.',[(1831,'CAMERA'),(1833,'LOCK'),(1836,'SPEAKER')]),
(20415,20566,'motion','fix-password-reuse','One identical generic pattern silhouette fits too many doors; contrast with visually different unique keys. No instructions for testing/stuffing credentials.',[(1848,'PASSWORD REUSE')]),
(20566,20738,'still','fix-store-no-internet-needed','Neutral exact plain home appliance product decisions. One category and explicit callout ask if internet is necessary, not an endorsement of current model.',[(1851,'5 / DOES IT NEED INTERNET?')]),
(20738,20826,'live','fix-toaster-lever-fall','Real toaster lever click and metal as a material only because the device needs it. A brief true action at toaster wording.',[(1866,'TOASTER')]),
(20826,20923,'motion','fix-mailing-address-gag','Paper label slides over original illustrated toaster, lands halfway and flaps uselessly. No real address text; one wry beat.',[(1879,'A MAILING ADDRESS')]),
(20923,21096,'live','general-guidance-calm','Natural sunlight or unplugged toaster in a materially different frame. No result or legal guarantee presented.',[(1889,'GENERAL PRIVACY HABITS')]),
(21096,21292,'live','final-door-view','Real camera draws close to closing door and foreground panel occludes frame for the next transition; very different from opener.',[(1920,'THE DOOR')]),
(21292,21497,'live','final-three-real-devices','Three verified device clips accumulating into split: camera, TV, robot. Overlay original icons only as possible records, not evidence of actual log.',[(1927,'CAMERA'),(1933,'VIEWING HISTORY'),(1941,'ROOM MAP')]),
(21497,21627,'still','final-no-single-moment','Real domestic scene, one still focus purposeful for contrast before movement leak chain returns, no surplus logos.',[]),
(21627,21778,'motion','final-small-trades','At each keyed press visible clean swatch slides one layer outward. The cumulative picture matters, not every activation transmits the same data.',[(1956,'A LITTLE PRIVACY'),(1962,'ONE SETUP SCREEN AT A TIME'),(1968,'FOR CONVENIENCE')]),
(21778,21956,'live','final-why-people-choose','Verified examples actual door-cam housing and thermostat dial, appropriate different angles not a re-use. Trade-off shown without moralizing.',[(1980,'DOOR CAMERA'),(1984,'SMART THERMOSTAT')]),
(21956,22109,'motion','final-choice-not-default','One clear tall physical switch comes closer and remains accessible on the choice cue. A stack slides back on menus, no dark pattern branded to a pictured company.',[(1993,'A CHOICE'),(1996,'NOT A DEFAULT')]),
(22109,22221,'live','invite-natural-setup','Real living-room or hand clip provides concrete context for question rather than familiar CTA slide.',[(2014,'WHERE DO YOU STAND?')]),
(22221,22316,'still','invite-smart-home','Distinct product or clean arrangement as users choosing connected control, real exact media. One dominant phrase in perspective, brief hold.',[(2015,'SMART HOME FOREVER')]),
(22316,22394,'live','invite-offline','Actual toaster working without network assumptions of this specific unit; turn logo away if unknown internals.',[(2025,'DUMB HOME')]),
(22394,22512,'motion','invite-check-tv','Third choice is physically highlighted under a short TV privacy strip. End shape stable by actual phrase; no reused template.',[(2040,'CHECK MY TV SETTINGS')]),
(22512,22640,'live','invite-comments-action','Real device interaction timed with viewer prompt. Generic context, no real usernames, devices data or fake comments.',[(2050,'WEIRDEST REQUEST?')]),
(22640,22805,'live','outro-last-room','Distinct wide home scene moving gently through frame with one direct cut as narrator mentions like, without burning a fixed platform UI.',[(2076,'LIKE')]),
(22805,22995,'motion','outro-tactile-setup','Physical reconstructed Accept button appears on voice and moves through foreground occlusion. Add follow tag at subscribe; reserve unobstructed area for cards if needed.',[(2087,'ACCEPT'),(2093,'SUBSCRIBE')]),
(22995,23095,'live','outro-washer-signature','Return to distinct real laundry close, no repeat opener footage. Quiet point at birthday exactly, then 1080p cut on complete sentence.',[(2114,'NO BIRTHDAY REQUIRED FOR THE DRUM')])
]
items=[]
for a,b,kind,key,action,cues in rows:
 assert not items or items[-1]['stop']==a
 outc=[]
 for idx,label in cues:
  q=w[idx];f=round(q['start']*30)
  assert a<=f<b,(q,a,b)
  outc.append(dict(index=idx,word=q['word'],at=f,label=label))
 items.append(dict(id=f'fin-{len(items)+1:02}',start=a,stop=b,kind=kind,asset=key,action=action,cues=outc,cost_per_frame={'motion':1.68,'live':.52,'still':.7}[kind]))
out.write_text(json.dumps({'status':'authored finale timings; picture actors/source and graphic proof not yet locked','frame_rate':30,'in':16718,'out':23095,'voice_sha256':data['voice_sha256'],'word_data_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'scenes':items},ensure_ascii=False,indent=2)+'\n')
print(f'{len(items)} aligned slots, {items[-1]["stop"]-items[0]["start"]} contiguous frames')
