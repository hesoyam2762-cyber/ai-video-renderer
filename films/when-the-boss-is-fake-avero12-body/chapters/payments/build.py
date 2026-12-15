"""Generate payment chapter vectors, raster layers and insertion-ready shot rows.
Run: python build.py [output-dir]; PNGs are full-frame transparent unless backdrop.
"""
import json,subprocess,sys,html,os
from pathlib import Path
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
out.mkdir(parents=True,exist_ok=True)
W,H=1920,1080
paper='#fcf8f0'; navy='#13254d'; blue='#345af0'; teal='#67ecd7'; amber='#ffb65c'; lilac='#cabaff'; ink='#0b1630'; white='#f6fbff'; muted='#8ea4d4'
assets={}
def T(x,y,s,n=44,c=white,w=700):
 return f'<text x="{x}" y="{y}" font-family="IBM Plex Sans" font-weight="{w}" font-size="{n}" fill="{c}">{html.escape(s)}</text>'
def P(d,fill='none',stroke='none',sw=1):
 return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
def R(x,y,w,h,fill,rx=0):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'
def C(x,y,r,fill):
 return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'
def art(k,s):
 assets[k]=s
def pub(y,source):
 return T(115,y,source,24,muted,400)
phone='M1284 223 C1293 203 1310 194 1344 192 L1548 187 Q1586 188 1593 219 L1632 853 Q1632 884 1598 888 L1359 894 Q1325 893 1322 859 Z'
art('login-bg',P('M0 0 H1920 V1080 H0Z','url(#night)')+P('M1020 876 L1776 923 L1712 959 L1002 910 Z','#152955')+P(phone,'url(#glass)', '#6684fa',5)+P('M1370 245 L1518 241','none',muted,8)+P('M1392 831 L1552 828','none',muted,8)+T(115,188,'WHEN THE PAYMENT IS REAL',53)+pub(970,'Illustration · Not a bank interface'))
art('login-mark',P('M118 379 H1010 C1122 379 1170 490 1327 490','none',teal,7)+C(130,379,11,teal)+T(117,345,'Legitimate login',62,teal)+P('M1430 480 Q1448 498 1463 513 L1507 463','none',teal,14))
art('reason-mark',P('M117 701 H789 C923 701 1059 641 1289 641','none',amber,7)+C(130,701,11,amber)+T(115,667,'Fraudulent reason',62,amber)+R(1388,596,140,96,'#333359',24)+P('M1410 622 H1507 M1410 645 H1478','none',amber,6))
art('year-bg',R(0,0,W,H,'url(#night)')+P('M1010 0 H1920 V1080 H796 Z','url(#glass)')+T(116,188,'UK AUTHORISED PUSH PAYMENT FRAUD',41)+T(116,276,'Full year · 2025',62)+pub(967,'UK Finance · Annual Fraud Report 2026'))
art('year-value',T(116,610,'£576.4m',190,teal)+T(124,693,'Reported APP fraud losses',44)+P('M1185 378 Q1378 544 1580 414','none',amber,8)+C(1580,414,13,amber)+T(1180,615,'+19%',144,amber)+T(1188,686,'vs full year 2024',42))
art('half-bg',R(0,0,W,H,'url(#night)')+T(116,165,'UK APP FRAUD LOSSES',59)+T(116,227,'First six months only · £ million',39,muted)+pub(991,'UK Finance · Half Year Fraud Report 2026  /  Not an AI attribution'))
for k,val,lab,y,c in [('half-left',258.2,'H1 2025',466,lilac),('half-right',316.0,'H1 2026',697,teal)]:
 x=392+val*3.18
 art(k,R(392,y,x-392,76,c,8))
 art(k+'txt',T(116,y+54,lab,50)+T(x+42,y+55,f'£{val:.1f}m',51,c))
art('half-ruler',P('M390 385 V807 H1510','none',muted,3)+''.join(P(f'M{392+i*318} 808 v17','none',muted,3)+T(380+i*318,877,str(n),26,muted,400) for i,n in enumerate([0,100,200,300])))
art('half-delta',T(1500,337,'+22%',94,amber))
art('provider-bg',R(0,0,W,H,'url(#night)')+T(116,171,'INCIDENTS INVOLVING PAYMENT PROVIDERS',55)+T(116,241,'First half of 2026 vs previous six months',38,muted)+pub(969,'Visa · Fall 2026 Biannual Threats Report'))
art('provider-lines',P('M152 530 H350 C466 530 573 381 740 381 H950 C1157 381 1162 530 1365 530 H1660','none','#526dec',12)+P('M152 530 H350 C466 530 573 681 740 681 H950 C1157 681 1162 530 1365 530 H1660','none',teal,12)+C(152,530,23,lilac)+C(1660,530,23,lilac)+R(751,620,180,118,'#20357a',14)+T(760,788,'Service providers',34,teal)+T(110,613,'Payment',30,muted)+T(1531,613,'Network',30,muted))
art('provider-delta',T(1230,413,'+62%',121,amber)+T(117,871,'Service providers here, not AI agents',43))
art('credential-bg',R(0,0,W,H,'url(#night)')+T(116,160,'COMPROMISED PAYMENT CREDENTIALS',59)+T(116,218,'The complete set Visa identified',39,muted)+pub(979,'Visa · H1 2026 observations · Each tile represents one percentage point'))
def grid(n,col):
 return ''.join(R(142+(i%10)*65,298+(i//10)*59,50,45,col,5) for i in range(n))
art('credential-grid',grid(100,'#35466f'))
art('credential-active',grid(56,teal))
art('credential-label',T(945,482,'≈56%',166,teal)+T(955,575,'Linked to third parties',50)+T(955,654,'Not 56% of all cards',38,amber))
art('attempt-bg',R(0,0,W,H,'url(#night)')+P('M1120 271 L1678 272 V829 L1080 802 Z','url(#glass)')+T(116,184,'AMOUNT IDENTIFIED IN ATTEMPTS',53)+pub(961,'Visa · Fall 2026 Biannual Threats Report · Not an AI attribution'))
art('attempt-value',T(116,545,'>US$1.4B',155,teal)+T(118,656,'+40% vs preceding six months',49,amber))
art('attempt-noeq',P('M1292 440 H1574 M1292 547 H1574 M1380 621 L1509 370','none',amber,19)+T(1190,741,'Not confirmed losses',43))
art('block-bg',R(0,0,W,H,'url(#night)')+T(116,170,'SUSPICIOUS TRANSACTIONS BLOCKED',55)+T(116,235,'Relative counts · previous six months = 1×',40,muted)+pub(967,'Visa · Fall 2026 Biannual Threats Report  /  Count, not a blocking rate'))
art('block-one',T(115,471,'Previous period',45)+R(590,410,340,86,lilac,13)+T(953,471,'1×',48,lilac))
art('block-three',T(115,692,'First half of 2026',45)+''.join(R(590+340*i,632,340,86,teal,13) for i in range(3))+T(1640,692,'3×',56,teal))
art('timeline',P('M136 642 H620 C720 642 748 430 876 430 H1211 C1281 430 1301 642 1376 642 H1750','none',teal,8)+C(876,430,16,amber)+T(126,744,'Customer decision',37)+T(759,363,'Possible intervention',39,amber)+T(1420,744,'Payment',37))
art('timeline-bg',R(0,0,W,H,'url(#night)')+T(116,200,'A BANK CAN STILL INTERVENE',60)+T(116,258,'Prevention is possible, not guaranteed',42,muted))
header='<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080"><defs><linearGradient id="night" x2="95%" y2="100%"><stop stop-color="#0b1630"/><stop offset="1" stop-color="#192e64"/></linearGradient><linearGradient id="glass" x2="97%" y2="100%"><stop stop-color="#375ee3"/><stop offset="1" stop-color="#162a57"/></linearGradient></defs>'
for k,v in assets.items():
 f=out/(k+'.svg')
 f.write_text(header+v+'</svg>',encoding='utf-8')
 if not os.environ.get('AVERO_SVG_ONLY'):subprocess.run(['inkscape',str(f),'--export-filename='+str(out/(k+'.png'))],check=True)
rows=[]
def L(source,**kw):
 return dict(source=source,**kw)
def A(k,**kw):
 return L('payments/'+k+'.png',**kw)
def fade(n,d=11):
 return [[0,0,'linear'],[n,0,'linear'],[n+d,1,'out']] if n else [[0,0,'linear'],[d,1,'out']]
def reveal(l,r,n,d):
 return [[0,[l,0,l,1],'linear'],[n,[l,0,l,1],'linear'],[n+d,[l,0,r,1],'out']]
def shot(b,s,e,name,intent,*layers):
 rows.append([b,s,e,{'name':name,'layers':layers},intent])
shot(1,207.40,211.95,'ordinary-device','No sign of an intrusion; illustrative hands and card only.',L('shopping-top.mp4',at=0,crop=[.51,.50,1.08]))
shot(1,211.95,217.62,'valid-login','At “your phone” a generic diagram replaces footage, never a real app or real credentials.',A('login-bg'),A('login-mark',opacity=fade(45),mask=reveal(.04,.83,45,21)))
shot(1,217.62,222.05,'same-action-new-information','Keep the same view. The customer made the action; reason lane appears independently.',A('login-bg'),A('login-mark'),A('reason-mark',opacity=fade(65),mask=reveal(.04,.87,65,21)))
shot(1,222.05,227.10,'not-the-same-check','Both labels visible; hold after the two routes are compared.',A('login-bg'),A('login-mark'),A('reason-mark'))
shot(1,227.10,231.50,'context-london','Known licensed London architecture establishes UK context; not a place of the incident.',L('uk-city-architecture.mp4',at=1.2,crop=[.50,.50,1.06]))
shot(1,231.50,241.70,'uk-full-year','Annual series only. Reveal pound amount near the spoken figure; +19% refers to full-year 2024.',A('year-bg'),A('year-value',opacity=fade(103),mask=reveal(.04,.92,103,143)))
shot(1,241.70,250.80,'uk-half-year','Zero-origin bars to £258.2m and £316.0m, separate half-year series. Reveal +22% near narration.',A('half-bg'),A('half-ruler'),A('half-left',mask=reveal(.204,.68,10,19)),A('half-lefttxt',opacity=fade(22)),A('half-right',mask=reveal(.204,.75,123,22)),A('half-righttxt',opacity=fade(141)),A('half-delta',opacity=fade(183)))
shot(1,250.80,256.70,'losses-not-attribution','Banking district visual only; no implication concerning any bank or demonstrable AI share.',L('uk-london-day-street.mp4',at=17.6,crop=[.51,.50,1.08]))
shot(1,256.70,261.72,'intervention-in-context','Legitimate banking context before cards show the distinction.',L('branch.mp4',at=.2))
shot(1,261.72,269.36,'possible-intervention','Prompt, review or delay is possible, not guaranteed. Hold after light reaches intervention.',A('timeline-bg'),A('timeline',opacity=fade(8),mask=reveal(.06,.93,8,90)))
shot(1,269.36,273.74,'before-app','Static neutral camera/phone illustrates a channel outside the payment app.',L('identity.jpg',crop=[[0,[.50,.48,1]], [24,[.56,.52,1.16],'out']]))
shot(1,273.74,278.25,'outside-payment-app','Phone callback stock illustrates an independent channel, not a reconstruction of a specific victim.',L('callback.mp4',at=.7,crop=[.52,.5,1.05]))
shot(2,0,4.90,'routine-network-use','Different, legitimate action: watch tap around the physical payment marker. Source motion preserved.',L('ordinary-watch-payment.mp4',at=3.1,crop=[.5,.5,1.05]))
shot(2,4.90,12.24,'provider-chain','Network providers shown as commercial intermediaries in a vector network, not AI attackers.',A('provider-bg'),A('provider-lines',opacity=fade(6),mask=reveal(.06,.89,6,56)))
shot(2,12.24,21.10,'provider-change','+62% applies to incidents involving third-party providers, not growth in attacks by AI agents.',A('provider-bg'),A('provider-lines'),A('provider-delta',opacity=fade(0)))
shot(2,21.10,23.55,'provider-physical-cut','Sharp close-up of neutral patch hardware; contextual illustration, not Visa footage.',L('patch.jpg',crop=[[0,[.45,.49,1.01]],[21,[.50,.52,1.14],'out']]))
shot(2,23.55,31.8,'observed-credentials','Establish full set, then fill 56 of 100 exact counters before percentage appears.',A('credential-bg'),A('credential-grid'),A('credential-active',mask=[[0,[0,0,1,0]],[32,[0,0,1,0]],[91,[0,0,1,1],'out']]),A('credential-label',opacity=fade(108)))
shot(2,31.8,38.80,'denominator-hold','Hold the exact 56 part, explicitly not all cards. The graphic is a percentage illustration, not sample size.',A('credential-bg'),A('credential-grid'),A('credential-active'),A('credential-label'))
shot(2,38.80,43.06,'third-party-context','Unidentified merchant encounter, selected desk crop; no suggestion merchant is complicit.',L('merchant.mp4',at=2.3,crop=[.58,.65,1.40]))
shot(2,43.06,50.02,'attempts-value','Potential value identified, not loss. Increase is vs preceding six months, not vs preceding year.',A('attempt-bg'),A('attempt-value',opacity=fade(100),mask=reveal(.05,.69,100,67)))
shot(2,50.02,55.70,'attempts-not-loss','Explicit non-equivalence animates separately; no inference that the whole total was AI.',A('attempt-bg'),A('attempt-value'),A('attempt-noeq',opacity=fade(14)))
shot(2,55.70,60.70,'older-report-separate','Different photograph and graphic language for the older report, not a metric in the 2026 report.',L('server-aisle.jpg',crop=[[0,[.5,.5,1.04]],[27,[.53,.48,1.12],'out']]))
shot(2,60.70,68.45,'mentions-not-outcomes','Ordinary computer use, from above, no readable screens; represents discussion, not criminal activity.',L('shopping-desk.mp4',at=.15,crop=[.54,.59,1.12]))
shot(2,68.45,76.65,'blocked-not-rate','Count versus prior half, equal lengths per unit. Three identical units mean 3×, not +300%.',A('block-bg'),A('block-one',opacity=fade(7)),A('block-three',mask=reveal(.055,.91,58,77)))
shot(2,76.65,82.64,'defenses-in-use','Infrastructure context, not source evidence. Avoid repeating wide server-aisle angle.',L('server-racks.jpg',crop=[[0,[.46,.50,1.08]],[20,[.55,.46,1.2],'out']]))
shot(2,82.64,88.85,'legitimate-commerce','Mastercard passage illustrated with ordinary checkout; not alleged misuse.',L('shopping-card.mp4',at=2.6,crop=[.52,.57,1.09]))
shot(2,88.85,94.42,'defender-transition','Neutral systems hardware, quick reframing settles for last phrase; no attack interface.',L('patch.jpg',crop=[[0,[.53,.46,1.1]],[22,[.49,.51,1.23],'out']]))
(out/'shots.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
