"""Frame-bound silent source assignment for Roomba/Echo and the practical privacy finale."""
import json
from pathlib import Path
r=Path(__file__).parent
manifest={'frame_rate':30,'in':12026,'out':23095,'scenes':[]}
for n in ('roomba-echo.json','finale.json'):
    manifest['scenes']+=json.loads((r/n).read_text())['scenes']
ref=json.loads((r/'devices-public-source-lock.json').read_text())
ref.update(json.loads((r/'txr-public-source-lock.json').read_text()))
stock=json.loads((r/'vetted-motion-candidates.json').read_text())
visual={}
for k,v in stock.items():
    if v['license']!='Pexels License' or not v['sha256']:continue
    visual[k]=dict(direct=v['source_url'],ext='mp4',license='Pexels License',artist=v.get('credit'),source_sha256=v['sha256'],geometry={'streams':[v['video']], 'format':{'duration':v['duration']}})
visual.update(ref)
img={
 'retail-vs-test':('roomba-retail','RETAIL EXAMPLE / NOT THE TEST UNIT'),
 'echo-removal-date':('echo-privacy-product','FORMER ECHO OPTION / MARCH 2025'),
 'small-use-stat-context':('echo-privacy-red','DEVICE EXAMPLE / NOT THE RETENTION SETTING'),
 'airfryer-approach':('tower-airfryer','AIR FRYER INTERIOR / CATEGORY EXAMPLE'),
}
freeze={
 'pattern-non-universal':('blank_phone_action',8.49,'ILLUSTRATION / DIFFERENT DEVICES, NOT AN ACTUAL PROFILE'),
 'fix-camera-private-room':('quiet-corridor',13.55,'PRIVATE ROOMS / GENERIC LOCATION EXAMPLE'),
 'fix-store-no-internet-needed':('toaster-lever-fx',.80,'PRODUCT EXAMPLE / DOES IT NEED INTERNET?'),
 'final-no-single-moment':('washer_detergent',1.31,'ORDINARY SETUP / ILLUSTRATION'),
 'invite-smart-home':('radiator-thermostat',7.23,'SMART HOME FOREVER?'),
}
cards={
 'mit-report-credit':['roomba-mit','MIT TECHNOLOGY REVIEW','DEVELOPMENT UNITS / DECEMBER 2022','Source identification / no leaked photos reproduced','Report: photos from test units ended up in private groups.'],
 'test-consent-company':['roomba-consent','IROBOT’S ACCOUNT','AGREED TO DATA COLLECTION','iRobot’s account as reported by MIT Technology Review','That did not mean permission to post individual images.'],
 'irobot-says-cut-ties':['roomba-vendor','IROBOT’S RESPONSE','STOPPED WORKING WITH THAT CONTRACTOR','Company statement as reported by MIT Technology Review','Reported company response—not an independent determination of every partner.'],
 'tested-fryers-which':['which-air','WHICH? / NOVEMBER 2024','REQUESTED DATA','Which? connected-device tests','Two tested brands—Aigostar and Xiaomi—sent personal data to servers in China.'],
 'fix-menu-accurate-options':['fix-tv-menu','YOUR TV / EXAMPLE MENU','VIEWING INFORMATION • CONTENT RECOGNITION','Brand names and settings vary','Look under Privacy or Advertising. Not a real product interface.'],
 'fix-phone-permissions':['fix-app-menu','PERMISSION EXAMPLES','BIRTHDAY • GENDER • CONTACTS • LOCATION','Illustrative selections—not a screenshot','Skip fields or permissions that are optional and unnecessary.'],
}
videos={
 'roomba-floor-low-angle':('robot_wood_2026',.06,'ILLUSTRATION / NOT TRIAL FOOTAGE'),
 'dust-and-clean-floor':('robot_floor_alt',4.01,'ILLUSTRATION'),
 'real-unbranded-robot':('robot_clean_low',4.78,'ILLUSTRATION'),
 'low-nature-context':('floor-socks-a',4.14,'ILLUSTRATION'),
 'exact-echo-independent-take':('speaker_turns_on',2.52,'SMART-SPEAKER ILLUSTRATION'),
 'speaker-by-window':('speaker_other_angle',16.43,'SMART-SPEAKER ILLUSTRATION'),
 'assessed-door-camera-generic':('door-quiet-actuation',5.31,'DEVICE ILLUSTRATION / NOT THE TEST'),
 'honest-product-use':('thermo_oven_context',2.58,'APPLIANCE ILLUSTRATION'),
 'ordinary-outside-light':('door_lock_exit',6.82,'ILLUSTRATION'),
 'pattern-thermostat':('radiator-thermostat',2.5,'TEMPERATURE DIAL / EXAMPLE'),
 'pattern-lamp-click':('lamp_switch',5.62,'LAMP / EXAMPLE'),
 'pattern-television-glass':('viewer_tv_dim',17.2,'VIEWING / EXAMPLE'),
 'pattern-doorbell-threshold':('door_contact',7.6,'DOORBELL / EXAMPLE'),
 'pattern-speaker-context':('speaker_person_distinct',11.00,'SMART SPEAKER / EXAMPLE'),
 'quiet-action-diary-lead':('keep-home-calm',4.01,'ILLUSTRATION'),
 'neutral-data-shelf':('empty_neighborhood_street',2.41,'ILLUSTRATION'),
 'fix-remote-close':('remote_detail',17.0,'TV REMOTE / ILLUSTRATION'),
 'fix-phone-in-hand':('blank_phone_action',2.51,'ILLUSTRATION'),
 'fix-return-washer':('washer_detergent',2.82,'ILLUSTRATION'),
 'fix-camera-livingroom':('camera-corridor',19.12,'ILLUSTRATION / NOT CASE FOOTAGE'),
 'fix-update-device':('phone_application_scroll',.68,'ILLUSTRATION / NOT A PRODUCT TUTORIAL'),
 'fix-controls-real-fixtures':('door_latch',1.59,'LOCK / ILLUSTRATION'),
 'fix-toaster-lever-fall':('toaster-lever-fx',2.62,'TOASTER / EXAMPLE'),
 'general-guidance-calm':('toaster-ordinary-a',3.20,'ILLUSTRATION'),
 'final-door-view':('quiet-corridor',.74,'ILLUSTRATION'),
 'final-three-real-devices':('robot_wood_2026',2.88,'ROBOT VACUUM / ILLUSTRATION'),
 'final-why-people-choose':('radiator-thermostat',1.1,'TEMPERATURE CONTROL / ILLUSTRATION'),
 'invite-natural-setup':('viewer_tv_sofa',4.69,'ILLUSTRATION'),
 'invite-offline':('toaster-plain-b',4.31,'TOASTER / EXAMPLE'),
 'invite-comments-action':('blank_phone_action',6.43,'ILLUSTRATION'),
 'outro-last-room':('quiet_suburban_motion',2.22,'ILLUSTRATION'),
 'outro-washer-signature':('washer_white_rotation',2.21,'ILLUSTRATION'),
}
# Multi-device lines use exact word boundaries, not one misleading shot of a different fixture.
multi={
 'fix-controls-real-fixtures':[(20290,20354,'camera-account-example'),(20354,20374,'lock-account-example'),(20374,20415,'speaker-account-example')],
 'final-three-real-devices':[(21292,21353,'final-camera'),(21353,21404,'final-television'),(21404,21497,'final-vacuum')],
 'final-why-people-choose':[(21778,21876,'final-camera-advantage'),(21876,21956,'final-thermostat-advantage')],
}
revised=[]
for row in manifest['scenes']:
 if row['asset'] not in multi:revised.append(row);continue
 for j,(a,b,asset) in enumerate(multi[row['asset']]):
  revised.append(dict(row,id=row['id']+'-'+str(j),start=a,stop=b,asset=asset,
    cues=[cue for cue in row['cues'] if a<=cue['at']<b],
    action='One separate real local device example at its actual narration mention, not actual case footage.'))
manifest['scenes']=revised
videos.update({
 'camera-account-example':('door-quiet-actuation',9.01,'DOOR CAMERA / EXAMPLE'),
 'lock-account-example':('door_latch',1.59,'LOCK / EXAMPLE'),
 'speaker-account-example':('speaker_turns_on',15.0,'SPEAKER / EXAMPLE'),
 'final-camera':('door_contact',3.31,'DOOR CAMERA / EXAMPLE'),
 'final-television':('viewer_tv_dim',21.33,'TELEVISION / EXAMPLE'),
 'final-vacuum':('robot_clean_low',19.80,'ROBOT VACUUM / EXAMPLE'),
 'final-camera-advantage':('door-quiet-actuation',.88,'DOOR CAMERA / EXAMPLE'),
 'final-thermostat-advantage':('radiator-thermostat',1.1,'THERMOSTAT / EXAMPLE'),
})
used={}
for row in manifest['scenes']:
 k=row['asset']
 if k in videos:
  source,sec,txt=videos[k];info=visual[source]
  assert info['ext']=='mp4' and sec+(row['stop']-row['start'])/30<=float(info['geometry']['format']['duration']),(k,sec)
  row.update(transfer=source,source_start=sec,display=txt);used[source]=info
 elif k in img:
  key,display=img[k];info=visual[key];row.update(kind='still',transfer=key,display=display);used[key]=info
 elif k in freeze:
  key,sec,display=freeze[k];info=visual[key];row.update(kind='still',transfer=key,freeze_s=sec,display=display);used[key]=info
 elif k in cards:
  style,*lines=cards[k];row.update(kind='still',transfer=None,design=style,card=lines)
 else:
  assert row['kind']=='motion',row
 if row['kind']=='motion':row['kind']='graphics'
manifest.update(assets=used,status='Resolved remaining silent picture treatment. Real footage crop, timing, media class and caption safety review required before master.')
(r/'devices-picture-contract.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(f"{len(manifest['scenes'])} slots, {len(used)} licensed and hashed candidate sources")
