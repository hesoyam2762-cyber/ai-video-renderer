"""From conversational pressure to independent confirmation. No procedural fraud demonstration."""
import html,json,pathlib,sys
D=pathlib.Path(sys.argv[1]);D.mkdir(parents=True,exist_ok=True)
OUT=pathlib.Path(sys.argv[2])
def text(x,y,s,size=45,fill='#F0F5FF',w=600):
 return f'<text x="{x}" y="{y}" fill="{fill}" font-family="IBM Plex Sans" font-size="{size}" font-weight="{w}">{html.escape(s)}</text>'
def svg(n,s):
 (D/(n+'.svg')).write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">'+s+'</svg>')
 return f'bridge/{n}.png'
route=svg('channel','<rect width="1920" height="1080" fill="#14342E"/><path d="M104 780 L692 499 1809 634 1193 914Z" fill="#213E37"/><path d="M138 665 L819 385 1638 561 933 835Z" fill="#F7F1E7"/><path d="M390 623 C572 659 661 578 831 581 S1114 641 1285 574" fill="none" stroke="#007D82" stroke-width="10" stroke-linecap="round"/><circle cx="1285" cy="574" r="13" fill="#E5573F"/>'+text(120,196,'FAST REPLIES ARE NOT PROOF.',90)+text(121,276,'Human or automated, the advice is the same.',43,'#A9E9CC')+text(295,748,'INCOMING CONVERSATION',38,'#14342E')+text(118,973,'CONCEPTUAL DIAGRAM • NO DISCUSSION OR CASE RECORD SHOWN',26))
verify=svg('verify','<path d="M1285 574 C1315 481 1452 469 1641 422" fill="none" stroke="#FFBC45" stroke-width="10" stroke-linecap="round"/><path d="M1285 574 C1315 481 1452 469 1641 422" fill="none" stroke="#FCF8DB" stroke-width="2"/><circle cx="1641" cy="422" r="13" fill="#FFBC45"/>'+text(1032,353,'VERIFY SEPARATELY',51,'#FFBC45'))
reply=svg('reply','<rect width="1920" height="1080" fill="#171625"/><path d="M180 759l1453-273 215 132-1483 294z" fill="#27315A"/><path d="M184 670l1449-252 219 141-1483 290z" fill="#3658EE"/><path d="M262 668l481-82m-396 148l699-120m-458 155l628-112" stroke="#BDB1F4" stroke-width="10" stroke-linecap="round"/>'+text(125,232,'A CONVERSATION CAN SCALE.',74)+text(127,963,'RISK ASSESSMENT • NOT PROOF ANY PARTICULAR VOICE IS AUTOMATED',30))
rows=[]
def push(a,b,cat,intent,*layers):
 rows.append([1,a,b,dict(layers=list(layers),cost={'live':1.0,'still':1.3,'graphic':2.4}[cat],category=cat),intent])
def l(source,**x):return dict(source=source,**x)
push(278.25,283.32,'live','Ordinary conversation on an actual device, no message content',l('callback.mp4',at=2.38))
push(283.32,288.46,'graphic','Scale of response is the claim, not attack success',l(reply,mask=[[0,[0,0,1,.42]],[12,[0,0,1,.42]],[53,[0,0,1,1],'out']]))
push(288.46,292.80,'live','Ordinary payment network at authentic cashless point, no impersonation',l('ordinary-watch-payment.mp4',at=2.92))
push(292.80,296.92,'still','Illustrative hardware still lets context settle',l('identity.jpg',crop=[[0,[.48,.5,1.0]],[22,[.54,.56,1.13],'out']]))
push(296.92,303.62,'graphic','No particular contact identifiable as automated',l(route))
push(303.62,309.62,'graphic','Safe action: move decision off incoming channel',l(route),l(verify,mask=[[0,[0,0,0,1]],[50,[0,0,1,1],'linear']]))
OUT.write_text(json.dumps(rows,indent=2))
