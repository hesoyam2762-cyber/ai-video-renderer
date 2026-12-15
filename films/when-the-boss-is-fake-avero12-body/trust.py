"""Commerce, verdict, and practical independent verification. Each graphic is scene-specific."""
import json,sys,pathlib,html
D=pathlib.Path(sys.argv[1]);D.mkdir(parents=True,exist_ok=True)
OUT=pathlib.Path(sys.argv[2])
def svg(n,s):
 (D/(n+'.svg')).write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">'+s+'</svg>')
 return 'trust/'+n+'.png'
def t(x,y,s,z=30,c='#F0F5FF',w=600):return f'<text x="{x}" y="{y}" font-family="IBM Plex Sans" font-size="{z}" fill="{c}" font-weight="{w}">{html.escape(s)}</text>'
def p(d,f='none',s='none',w=1):return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def R(x,y,w,h,f):return p(f'M{x} {y}h{w}v{h}H{x}z',f)
def track(at,span=10):return [[0,0],[at,0],[at+span,1,'out']] if at else [[0,0],[span,1,'out']]
def layer(source,**k):return dict(source=source,**k)
def crop(x=.53,y=.51,z=1.19):return [[0,[.5,.5,1.0]],[23,[x,y,z],'out']]
def tag(n,a,b,x=114,y=870):
 return svg(n,p(f'M{x-15} {y-16}v75','none','#A9E9CC',6)+t(x,y+24,a,55)+t(x,y+62,b,26,'#A9E9CC'))
shortlist=svg('shortlist',
 R(0,0,1920,1080,'#171625')+p('M110 580l362-365 1297 217-487 463z','#282445')+
 p('M259 544l304-305 985 175-382 343z','#BDB1F4')+p('M315 543l271-270 882 153-336 299z','#E0D3FA')+
 t(144,178,'A SHORTLIST IS A CHOICE.',93)+t(126,944,'No payment has been authorized.',51,'#A9E9CC')+
 p('M529 579l395-102m-452 163l503-128m-557 191l477-125','none','#3658EE',8))
receipt=svg('receipt',
 R(0,0,1920,1080,'#171625')+p('M120 781l1324-329 420 150-1204 369z','#282445')+
 p('M801 266L1360 217 1547 744 972 812z','#CDAF93')+p('M758 241L1318 190 1507 717 930 786z','#FAF6EF')+
 t(127,197,'A RECEIPT IS A RESULT.',89)+t(918,369,'EXAMPLE RECEIPT',30,'#102842')+
 p('M907 425l433-41m-416 93l442-44m-425 94l362-38','none','#007D82',5)+t(999,662,'PAID',75,'#007D82',650)+
 t(125,944,'The purchase has already happened.',51,'#FFBC45'))
terms=svg('terms',R(0,0,1920,1080,'#F7F1E7')+
 p('M1137 330l561-56 101 486-560 70z','#CEC1B4')+p('M1107 300l561-56 101 486-560 70z','#FAF6EF','#AD9789',3)+
 t(122,201,'WHAT YOU CHECK FIRST',72,'#14342E',650)+t(132,422,'Merchant',61,'#14342E')+
 t(133,524,'Total',61,'#14342E')+t(133,626,'Dates',61,'#14342E')+t(134,725,'Return terms',61,'#14342E')+
 p('M633 408C830 390 923 385 1244 375m-610 139c199-17 300-36 627-72m-626 175c200-20 312-52 641-96m-638 197c201-20 332-77 653-117','none','#007D82',4))
permission=svg('auth',R(0,0,1920,1080,'#102842')+
 p('M119 590l574-236 236 126-594 251Z','#233F59')+p('M989 479l610-228 259 125-603 229Z','#274F61')+
 p('M926 388l112-44v482l-112 47Z','#A4E8F0')+p('M926 388l112-44v482l-112 47Z','none','#EDF9FF',3)+
 t(100,190,'TWO TRUST CHECKS',82)+t(179,491,'Buyer',60)+t(164,781,'Buyer checks the seller.',39)+
 t(1281,494,'Seller',60)+t(1155,681,'Seller checks agent permission.',40)+t(126,956,'CONCEPTUAL DIAGRAM · NO UNIVERSAL GUARANTEE',26))
bound=svg('bound',
 p('M357 634 C500 599 606 538 730 496 S820 469 919 441','none','#FFBC45',10)+
 p('M357 634 C500 599 606 538 730 496 S820 469 919 441','none','#FFEDB7',2)+
 p('M906 451l-7-22 33-11 7 22Z','#FFBC45')+t(513,817,'LIMITED AUTHORITY',39,'#FFBC45'))
controls=svg('controls',R(0,0,1920,1080,'#F7F1E7')+
 p('M111 831l1534-252 161 104-1531 266z','#E1D2BF')+t(121,221,'KEEP CONTROL OF THE PURCHASE.',73,'#14342E',650)+
 p('M132 381h1623','none','#CBBBA8',8)+p('M132 381h520','none','#007D82',8)+p('M653 351v60','none','#E5573F',11)+
 t(135,496,'Hard limit',47,'#14342E',650)+t(661,496,'Ask before each payment',47,'#14342E',650)+t(1300,496,'Revoke access',47,'#14342E',650)+
 t(138,674,'Recommendation',52,'#14342E')+t(1290,667,'Purchase',52,'#14342E')+
 t(139,941,'CHECK THE PROVIDER’S ACTUAL CONTROLS AND REVIEW ITS RECORD.',28,'#14342E'))
seoul_tag=tag('seoul','DATA EXPOSURE','SOUTH KOREA  /  EVIDENCE OF ASSISTANCE')
hk_tag=tag('hk','AUTHORIZED TRANSFER','HONG KONG  /  FAMILIAR FACES WERE FAKED')
providers_tag=tag('providers','PRESSURE ON PROVIDERS','VISA REPORT  /  NOT CORE SYSTEM ACCESS')
pause=svg('pause',t(130,236,'PAUSE THE PAYMENT.',94)+p('M133 285h655','none','#FFBC45',8)+t(133,357,'The incoming call establishes nothing on its own.',37))
callback=svg('callback',
 p('M1031 823h745l63 49v139h-808Z','#102842')+p('M1046 835h729','none','#A9E9CC',5)+t(1063,904,'INDEPENDENT CALLBACK',46)+t(1064,966,'Use a number you already trust.',41,'#A9E9CC'))
approval=svg('approval',R(0,0,1920,1080,'#F7F1E7')+
 p('M166 696l539-348 105 244-534 354z','#D0B99F')+p('M151 660l539-348 105 244-534 354z','#FCF9EF')+
 p('M1132 342l609 66-29 414-621-68z','#BDB1F4')+p('M1001 559h89','none','#007D82',7)+
 t(120,196,'TWO INDEPENDENT CHECKS',80,'#14342E')+t(220,677,'Request',68,'#14342E')+
 t(1236,612,'Review',72,'#14342E')+t(121,959,'The rule applies to everyone, including the boss.',32,'#14342E'))
cta=svg('final',R(0,0,1920,1080,'#171625')+p('M127 704h1673','none','#3658EE',8)+t(121,422,'Hang up.',195)+t(124,637,'Call back.',195,'#A9E9CC')+t(139,919,'AVERO',66,'#F0F5FF',650))
screen=svg('screen-note',R(0,0,1920,1080,'#102842')+t(128,695,'BROWSE ONLY',254,'#F0F5FF',650))
comparison=svg('comparison',R(0,0,1920,1080,'#171625')+p('M160 570l542-203 106 198-524 191Z','#BDB1F4')+p('M1104 391l509-61 155 331-514 79Z','#FAF6EF')+p('M950 286v505','none','#A4E8F0',3)+t(111,210,'TWO DIFFERENT MOMENTS',76)+t(144,319,'Recommendation',64)+t(1082,319,'Receipt',64)+t(1287,566,'PAID',81,'#14342E',650)+t(149,929,'Still up to you.',45,'#A9E9CC')+t(1086,929,'The purchase already happened.',42,'#FFBC45'))
row=[]
def cut(a,b,cat,intent,*layers):
 row.append([2,a,b,dict(layers=list(layers),cost={'live':1.0,'still':1.3,'graphic':2.4}[cat],category=cat),intent])
def L(a,b,s,at,d,c=None):cut(a,b,'live',d,layer(s,at=at,**({'crop':c} if c else {})))
def S(a,b,s,d,c=None):cut(a,b,'still',d,layer(s,**({'crop':c} if c else {})))
L(94.42,99.2,'shopping-desk.mp4',2.4,'Narration pivots to agent as shopper; actual device')
L(99.2,104.65,'shopping-tablet.mp4',1.8,'Laptop to tablet changes scale and task')
L(104.65,108.8,'merchant.mp4',.7,'Real seller, visual context only')
cut(108.8,115.06,'graphic','Shortlist creates choice, not a financial event',layer(shortlist,crop=crop(.54,.51,1.06)))
cut(115.06,122.44,'graphic','Two states same framing; purchase view wipes into recommendation with common baseline',layer(comparison,mask=[[0,[0,0,.49,1]],[52,[0,0,.49,1]],[72,[0,0,1,1],'out']]))
cut(122.44,126.1,'graphic','Terms are exposed one line at a time',layer(terms,mask=[[0,[0,0,1,.56]],[34,[0,0,1,1],'out']]))
L(126.10,129.92,'shopping-top.mp4',1.0,'Terms check returns to actual device')
L(129.92,133.72,'parcel.mp4',2.1,'Completed order has physical result, not claim of actual fraud')
L(133.72,138.24,'order-fulfillment.mp4',1.0,'Separate merchant fulfilment chain')
cut(138.24,145.60,'graphic','Meaningful curved path physically stops at limited permissions',layer(permission),layer(bound,mask=[[0,[0,0,0,1]],[48,[0,0,.53,1],'linear'],[82,[0,0,1,1],'out']]))
L(145.60,151.18,'merchant.mp4',7.0,'Legitimate seller context, no display of credentials')
cut(151.18,157.5,'graphic','Existing approved glass layer as conceptual stop marker',layer('plates/permission.png',crop=crop(.53,.53,1.035)))
L(157.50,163.92,'parcel.mp4',9.4,'Return / dispute context; no promise of reimbursement')
L(163.92,170.58,'shopping-tablet.mp4',8.4,'Real browse-only action')
cut(170.58,177.36,'graphic','Highlight actual controls to examine, not fabricated settings UI',layer(controls,crop=crop(.54,.52,1.035)))
L(177.36,182.96,'notification.mp4',.35,'Record / confirmation action on actual device, generic stock')
cut(182.96,189.90,'graphic','The boundary remains in place for an unwanted recommendation',layer(permission),layer(bound))
cut(189.90,194.65,'live','Return to actual city, emphasize result not method',layer('seoul-aerial.mp4',at=5.1),layer(seoul_tag,opacity=track(30)))
S(194.65,197.36,'seoul-still.jpg','Short hold on real Seoul',crop(.55,.51,1.14))
cut(197.36,202.60,'live','Distinct Hong Kong geographic context, not incident actor',layer('hk-tram.mp4',at=12.4),layer(hk_tag,opacity=track(26)))
L(202.60,205.32,'hk-aerial.mp4',4.2,'Compress return to original location without showing participants')
cut(205.32,209.6,'live','Payments network oversight, explicitly not evidence of core access',layer('ordinary-watch-payment.mp4',at=5.3),layer(providers_tag,opacity=track(24)))
S(209.60,213.67,'server-aisle.jpg','Hardware context only, no breach screenshots',crop(.49,.51,1.16))
cut(213.67,217.70,'graphic','Evidence boundary remains visible before synthesis',layer(permission,crop=crop(.51,.52,1.065)))
S(217.70,221.75,'seoul-ddp.jpg','One geography, many types of evidence',crop(.47,.54,1.14))
L(221.75,226.24,'uk-city-architecture.mp4',3.3,'Independent payments system context, no attribution to building')
S(226.24,230.45,'patch.jpg','Tight enough to see the kind of physical infrastructure, not an actual incident',crop(.58,.52,1.29))
cut(230.45,234.74,'graphic','Keep potential losses distinct from confirmed losses',layer('plates/attempt.png',crop=crop(.50,.50,1.025)))
L(234.74,238.45,'hk-tram.mp4',19.4,'Scale and overnight timing return to ordinary street life')
S(238.45,242.35,'video-check.jpg','Visible familiar face is not proof; ordinary call cut',crop(.51,.49,1.15))
L(242.35,245.66,'notification.mp4',.1,'Actual phone establishes incoming decision; callback shot is reserved for its own cue')
cut(245.66,252.68,'live','Purposeful text isolates stop-decision advice',layer('shopping-desk.mp4',at=3.3),layer(pause,opacity=track(16),rect=[[0,[0,60,1920,1080]],[32,[0,0,1920,1080],'out']]))
cut(252.68,257.98,'live','Line moves only across separate callback, ends on known channel',layer('callback.mp4',at=2.05),layer(callback,mask=[[0,[0,0,0,1]],[76,[0,0,1,1],'linear']]))
cut(257.98,264.54,'graphic','Request and review retain two independent hands-off stages',layer(approval,crop=crop(.50,.55,1.065)))
S(264.54,270.78,'video-check.jpg','No exceptions for senior authority',crop(.53,.51,1.08))
L(270.78,276.84,'notification.mp4',.24,'Actual notification image as cue to useful alerts without claiming bank interface')
L(276.84,282.30,'seoul-commute.mp4',8.5,'Return to practical decisions in daily life rather than replay the callback')
L(282.30,287.82,'branch.mp4',.34,'Official route: real bank-related interaction, no legible private information',[.64,.58,1.42])
S(287.82,294.56,'vault.jpg','Real physical vault as analogy, not a breached site',crop(.532,.52,1.075))
S(294.56,300.56,'opening-motif.jpg','Return to first labeled illustrative call, not real case',crop(.54,.51,1.07))
L(300.56,307.50,'hk-tram.mp4',7.8,'Audience question leads to final rhythm')
cut(307.50,312.70,'graphic','Closing distinction: recommendation or actual spend',layer(comparison,mask=[[0,[0,0,.49,1]],[40,[0,0,.49,1]],[59,[0,0,1,1],'out']]))
L(312.70,318.26,'parcel.mp4',14.0,'Ordinary completed action before call-to-action')
cut(318.26,320.23,'graphic','Final exact callback instruction response to familiar voice',layer(cta,rect=[[0,[0,36,1920,1080]],[13,[0,0,1920,1080],'out']]))
assert all(v[2]==n[1] for v,n in zip(row,row[1:]))
OUT.write_text(json.dumps(row,indent=2))
