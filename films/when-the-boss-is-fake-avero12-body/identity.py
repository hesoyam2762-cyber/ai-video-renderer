"""Word-anchored identity and measurement sequence. Source graphic output remains editable."""
import json,sys,pathlib,html
D=pathlib.Path(sys.argv[1]);D.mkdir(parents=True,exist_ok=True)
OUT=pathlib.Path(sys.argv[2])
def svg(n,s):
 (D/(n+'.svg')).write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">'+s+'</svg>')
 return 'identity/'+n+'.png'
def tx(x,y,s,z=30,c='#F0F5FF',w=600):return f'<text x="{x}" y="{y}" font-family="IBM Plex Sans" font-size="{z}" fill="{c}" font-weight="{w}">{html.escape(s)}</text>'
def p(d,f='none',s='none',w=1):return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def r(x,y,w,h,f):return p(f'M{x} {y}h{w}v{h}H{x}z',f)
def track(at,span=10):return [[0,0],[at,0],[at+span,1,'out']] if at else [[0,0],[span,1,'out']]
def layer(source,**k):return dict(source=source,**k)
def live(source,at=0,crop=None):return layer(source,at=at,**({'crop':crop} if crop else {}))
def still(source,crop=None):return layer(source,**({'crop':crop} if crop else {}))
def punch(x=.53,y=.51,z=1.19):return [[0,[.5,.5,1.0]],[23,[x,y,z],'out']]
def label(name,s,context,y=961):
 return svg(name,r(100,y-62,max(480,len(s)*21),95,'#102842')+tx(124,y-22,s,38)+tx(124,y+10,context,22,'#A4E8F0'))
evidence=svg('language',
 r(0,0,1920,1080,'#F7F1E7')+p('M110 660L853 441 1802 590 1060 824Z','#DFD0BE')+
 p('M147 653L882 425 1785 575 1022 802Z','#FFF8EF')+p('M337 635C460 619 533 549 704 545S929 566 1020 541','none','#007D82',10)+
 p('M1065 536h183m66 0h150','none','#C3A78B',6)+p('M1044 550v-49','none','#E5573F',6)+
 tx(111,198,'LANGUAGE IS A CLUE.',93,'#14342E',650)+tx(119,276,'It does not establish nationality or location.',48,'#14342E')+
 tx(310,731,'OBSERVED LANGUAGE',33,'#14342E')+tx(1227,721,'IDENTITY NOT ESTABLISHED',31,'#14342E')+
 tx(121,960,'CrowdStrike analyst assessment · campaign attribution uncertain',28,'#14342E'))
separate=svg('separate',r(0,0,1920,1080,'#102842')+
 p('M137 449l696-147 111 392-696 147Z','#243B5C')+p('M149 425l693-151 111 392-696 147Z','#F0F5FF')+
 p('M1112 358l680 106-45 371-680-106Z','#152034')+p('M1089 330l680 106-45 371-680-106Z','#BDB1F4')+
 tx(139,183,'SEPARATE SOURCES, DIFFERENT SCOPE',62)+
 tx(290,518,'14 OCT',66,'#102842',650)+tx(273,596,'Regulator tally',41,'#102842')+
 tx(1213,541,'7 OCT',66,'#102842',650)+tx(1187,625,'Case investigation',41,'#102842')+
 tx(143,957,'NO EVIDENCE THAT ALL INCIDENTS WERE A SINGLE CAMPAIGN',33,'#A4E8F0'))
outcome=svg('outcome',r(0,0,1920,1080,'#14342E')+
 p('M145 503l620-139 138 340-621 141Z','#244C41')+p('M126 471l621-137 139 335-621 139Z','#A9E9CC')+
 p('M1083 429l639 66-41 273-639-59Z','none','#799B8B',2)+
 tx(126,199,'WHAT WAS TAKEN?',77)+tx(239,569,'Data',97,'#14342E',650)+tx(1125,592,'Core payment loss',43)+
 tx(1125,651,'Not established',31,'#A4E8F0')+tx(127,943,'CUSTOMER DATA EXPOSURE IS HARMFUL EVEN WHEN NO MONEY MOVES.',33))
den=svg('den',r(0,0,1920,1080,'#171625')+tx(117,189,'IDENTITY FRAUD CASES',77)+
 tx(124,265,'Share estimated to involve generative AI',39)+
 tx(127,964,'LexisNexis Risk Solutions · Global State of Fraud 2026 · provider estimate',28,'#F0F5FF')+
 ''.join(p(f'M{133+i%10*153} {370+i//10*146}h121v112h-121z','#31334B','#A4B5DB',2) for i in range(20)))
cells=[]
for i in range(17):
 x,y=133+i%10*153,370+i//10*146
 cells.append(svg('cell-%02d'%i,r(x,y,121,112,'#3658EE')+p(f'M{x} {y}h121','none','#A4E8F0',3)))
pct=svg('85',tx(125,846,'85%',145,'#F0F5FF',650)+tx(465,822,'estimate, not a census',56,'#A4E8F0'))
check=svg('dual',r(0,0,1920,1080,'#102842')+tx(121,224,'BOTH CAN BE TRUE',89)+
 p('M145 426H1780','none','#A4E8F0',3)+p('M145 678H1780','none','#A9E9CC',3)+
 tx(167,511,'Imitation is improving.',69)+tx(167,769,'Live verification can still help.',69)+
 tx(123,953,'No fixed success rate implied.',32,'#A4E8F0'))
econ=svg('economics',r(0,0,1920,1080,'#F7F1E7')+
 p('M1170 327l555-99 100 549-551 91Z','#D1C0AF')+p('M1137 294l555-99 100 549-551 91Z','#FCFAF3','#BCA284',3)+
 tx(124,210,'THE PRICE OF TRYING',58,'#14342E',600)+tx(115,503,'≈US$50',152,'#14342E',650)+
 tx(125,589,'estimated AI usage cost',47,'#14342E')+tx(125,642,'per successful compromise',43,'#14342E')+
 tx(126,743,'One campaign on non-bank websites.',39,'#14342E')+
 tx(126,895,'Source: researcher’s estimate reported by Reuters',27,'#14342E')+
 p('M1244 403l349-62m-335 131l349-62m-334 131l267-48','none','#007D82',4))
broll=label('broll','ILLUSTRATIVE CONTEXT','NOT INCIDENT FOOTAGE')
actual=label('fin-doc','FINCEN ALERT','13 NOVEMBER 2024  /  U.S. TREASURY')
hundred=label('hundred','100+ websites','ONE REPORTED CAMPAIGN · NON-BANK')
row=[]
def cut(a,b,category,intent,*layers):
 row.append([1,a,b,dict(layers=list(layers),category=category,cost={'live':1.0,'still':1.3,'graphic':2.4}[category]),intent])
def L(a,b,f,at,d,c=None):cut(a,b,'live',d,live(f,at,c))
def S(a,b,f,d,c=None):cut(a,b,'still',d,still(f,c))
L(54.60,58.4,'seoul-aerial.mp4',8.4,'Urban scale independent of case attribution')
S(58.4,61.64,'seoul-ddp.jpg','Recognizable real city architecture, not an alleged site',punch())
cut(61.64,66.0,'graphic','Single evidence trajectory stops before nationality',layer(evidence,crop=punch(.50,.51,1.026)))
L(66,70.94,'seoul-crosswalk.mp4',1.8,'Real pedestrian-scale reset, no identification implication')
L(70.94,74.4,'seoul-gate.mp4',7.0,'Change orientation as evidence sets are separated')
cut(74.4,78,'graphic','Independent Oct 7 campaign analysis vs Oct 14 aggregate count',layer(separate,crop=punch(.53,.53,1.06)))
cut(78,83.1,'graphic','Evidence is data exposure; no established core loss',layer(outcome,mask=[[0,[0,0,.49,1]],[36,[0,0,.49,1]],[53,[0,0,1,1],'out']]))
S(83.1,87.4,'server-aisle.jpg','Context only: storage infrastructure',punch(.57,.53,1.14))
L(87.4,91.24,'seoul-commute.mp4',11.9,'Data risk leaves the abstract system and reaches city residents')
cut(91.24,96,'live','Phone notification as generic consequence, not incident screenshot',live('notification.mp4',.63),layer(broll))
L(96,100.2,'seoul-commute.mp4',16.2,'Real urban context while the point concerns people receiving seemingly familiar contact')
L(100.2,106.60,'seoul-urban.mp4',13.5,'Reorient to the public setting and consequences')
S(106.60,111,'identity.jpg','Physical devices distinguish access from identity',punch(.56,.52,1.16))
S(111,116.46,'video-check.jpg','Real video call context; notice frame and camera',punch(.53,.48,1.24))
L(116.46,120.2,'branch.mp4',1.15,'Hands independently reviewing terms; inspect crop for no personal data',[.55,.62,1.45])
L(120.2,123.46,'shopping-tablet.mp4',8.6,'Near detail of ordinary screen, not proof',[.44,.45,1.22])
cut(123.46,131.22,'still','Actual dated FinCEN document title; one document shot',layer('fincen-heading.png',crop=punch(.52,.51,1.08)),layer(actual))
S(131.22,136,'identity.jpg','Camera and phone, no example IDs',[.37,.41,1.39])
L(136,140.46,'notification.mp4',1.63,'Look at device, not a fabricated account document',[.57,.54,1.16])
S(140.46,144.4,'video-check.jpg','Real ordinary video interaction, no implication of fraud',[.43,.44,1.2])
L(144.4,147.75,'branch.mp4',1.8,'Independent document review as distinct positive practice',[.65,.62,1.32])
cut(147.75,154.32,'graphic','Exact 17 of 20 highlighted before denominator-qualified 85%',layer(den),*[layer(c,opacity=track(6+i*3,5)) for i,c in enumerate(cells)],layer(pct,opacity=track(78)))
cut(154.32,158.1,'graphic','Readable hold on estimate and limit, not a universal rate',layer(den),*[layer(c) for c in cells],layer(pct))
S(158.1,162.12,'identity.jpg','Shift to hardware and real-time checks',punch(.42,.64,1.18))
S(162.12,165.4,'video-check.jpg','Live verification illustration, bring actual webcam into focus without blur',punch(.60,.42,1.42))
L(165.4,169,'branch.mp4',.8,'Hands making an independent visual check',[.67,.67,1.41])
cut(169,173.7,'graphic','Two separate true propositions, not a numeric score',layer(check,mask=[[0,[0,0,1,.54]],[39,[0,0,1,.54]],[55,[0,0,1,1],'out']]))
L(173.7,177.12,'shopping-desk.mp4',1.0,'Context shows ordinary e-commerce at the pivot')
L(177.12,181,'shopping-top.mp4',2.95,'Tight ordinary e-commerce site, not bank portal')
L(181,184.18,'merchant.mp4',1.22,'Physical package context avoids presenting actual incident footage')
cut(184.18,188.2,'live','Number of sites from the single reported campaign',live('shopping-desk.mp4',8.8),layer(hundred,opacity=track(19)))
L(188.2,192.46,'parcel.mp4',2.1,'Contrast business activity with narrow cost estimate')
cut(192.46,198.46,'graphic','Token-usage estimate for one non-bank campaign, not an exploit recipe',layer(econ,crop=punch(.53,.52,1.04)))
L(198.46,203,'order-fulfillment.mp4',4.2,'Numerous ordinary commercial parcels illustrate scale without asserting victim count',[.5,.36,1.23])
L(203,207.4,'ordinary-watch-payment.mp4',3.3,'Physical act of paying bridges commercial sites to authorized payment')
assert all(v[2]==n[1] for v,n in zip(row,row[1:]))
OUT.write_text(json.dumps(row,indent=2))
