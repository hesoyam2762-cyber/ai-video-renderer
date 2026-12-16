from pathlib import Path
import json, math, sys, os, html
from functools import lru_cache
ROOT=Path(__file__).absolute().parent
os.environ.setdefault('FONTCONFIG_FILE',str(ROOT/'fonts.conf'))
D=json.loads((ROOT/'graphic-design-5A.json').read_text())
T=json.loads((ROOT/'timeline-editable.json').read_text())['rows']
M=json.loads((ROOT/'assets/tests/modules.json').read_text())
def cl(v):return max(0,min(1,v))
def ease(v):v=cl(v);return v*v*(3-2*v)
def lerp(a,b,p):return a+(b-a)*p
def ff(v):return f'{float(v):.2f}'
def props(a): return ' '.join(f'{k.replace("_","-")}="{html.escape(str(v),quote=True)}"' for k,v in a.items())
def el(tag,body='',**a):return '<'+tag+' '+props(a)+('>'+body+'</'+tag+'>' if body else '/>')
def group(body,**a):return el('g',''.join(body),**a)
def rect(x,y,w,h,fill,**a):return el('rect',x=ff(x),y=ff(y),width=ff(w),height=ff(h),fill=fill,**a)
def tx(s,x,y,size,fill,weight=600,anchor='start',**a):
 return el('text',html.escape(s),x=ff(x),y=ff(y),font_family='IBM Plex Sans',font_size=size,font_weight=weight,text_anchor=anchor,fill=fill,**a)
def path(d,c,sw=4,fill='none',**a):return el('path',d=d,stroke=c,stroke_width=sw,stroke_linecap='round',stroke_linejoin='round',fill=fill,**a)
def line(x,y,z,w,c,sw=4,**a):return path(f'M{ff(x)} {ff(y)} L{ff(z)} {ff(w)}',c,sw,**a)
def circle(x,y,r,c,**a):return el('circle',cx=ff(x),cy=ff(y),r=ff(r),fill=c,**a)
def tear(x,y,w,h,c,seed=0):
 a=[0,5,-2,7,-4,4,0]; b=[3,-5,2,-3,6,0,-2]
 return path(f'M{x} {y} '+ ' '.join(f'L{x+i*w/6:.2f} {y+a[(i+seed)%7]}' for i in range(1,7)) +' '+ ' '.join(f'L{x+i*w/6:.2f} {y+h+b[(i+seed)%7]}' for i in range(6,-1,-1)) +' Z','none',0,c)
def paper(x,y,w,h,c,seed=0,rough=False):
 f=tear if rough else lambda a,b,d,e,f,g:rect(a,b,d,e,f)
 return f(x+10,y+13,w,h,'#101020',seed)+group(f(x,y,w,h,c,seed),opacity=1)+rect(x+3,y+3,w-6,h-6,'url(#paper)',opacity='.18')
def bracket(x,y,w,h,c):
 return path(f'M{x+24} {y} H{x} v24 M{x+w-24} {y} h24 v24 M{x} {y+h-24} v24 h24 M{x+w-24} {y+h} h24 v-24',c,5)
def finder(x,y,s,c,white):return rect(x,y,s,s,c)+rect(x+s/7,y+s/7,s*5/7,s*5/7,white)+rect(x+s*2/7,y+s*2/7,s*3/7,s*3/7,c)
@lru_cache(maxsize=400)
def qr(x,y,w,mask='',papercol='#FFF8E8',dark='#151B25'):
 r=w/37; s=rect(x,y,w,w,papercol); seg=[]
 for i,row in enumerate(M):
  j=0
  while j<29:
   if not row[j]:j+=1;continue
   k=j+1
   while k<29 and row[k]:k+=1
   seg.append(f'M{ff(x+(j+4)*r)} {ff(y+(i+4)*r)}h{ff((k-j)*r)}v{ff(r+.15)}h-{ff((k-j)*r)}Z')
   j=k
 s+=path(' '.join(seg),'none',0,dark,shape_rendering='crispEdges')
 if mask:
  p=11 if mask=='center' else 0
  s+=rect(x+(p+4)*r,y+(p+4)*r,7*r,7*r,papercol)
 return s
def grid(x,y,w,n,c,op=.35):
 return path(' '.join(f'M{ff(x+i*w/n)} {y}v{w} M{x} {ff(y+i*w/n)}h{w}' for i in range(n+1)),c,1.3,opacity=op)
def arrow(x,y,z,w,c,sw=6):
 r=math.atan2(w-y,z-x);p=21+sw
 return line(x,y,z,w,c,sw)+path(f'M{z-p*math.cos(r-.5):.2f} {w-p*math.sin(r-.5):.2f} L{z:.2f} {w:.2f} L{z-p*math.cos(r+.5):.2f} {w-p*math.sin(r+.5):.2f}',c,sw)
def defs():
 return '''<defs><linearGradient id="wash" x1="0%" y1="0%" x2="95%" y2="100%"><stop stop-color="#fff" stop-opacity=".12"/><stop offset=".54" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#11091a" stop-opacity=".22"/></linearGradient><pattern id="paper" width="79" height="73" patternUnits="userSpaceOnUse"><path d="M5 6l12 1 M40 29l8 -1 M20 52l12 1 M63 9l8 1 M69 61l7 -1" stroke="#1b2440" stroke-opacity=".38" stroke-width="1"/><path d="M12 32l14 1 M50 46l7 -1 M36 70l12 -1" stroke="#fff" stroke-opacity=".4" stroke-width="1.5"/></pattern><pattern id="hatch" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0v16" stroke="#fff" stroke-opacity=".25" stroke-width="3"/></pattern></defs>'''
def scene(i,f):
 v=D[str(i)]; F=T[i]; b,o,a=v['background'],v['paper_and_text'],v['accent']; ink='#172234'; cream='#FFF5E1'
 p=ease((f-v['start_frame'])/max(1,v['end_frame']-v['start_frame']))
 if f<v['start_frame']:p=0
 events=v.get('additional_events',[])
 pv=lambda n: ease((f-events[n]['start_frame'])/max(1,events[n]['end_frame']-events[n]['start_frame'])) if len(events)>n else 0
 light=b in ('#F5EDD9','#EDE2C5','#F0E7D1','#F5ECD7','#E9DAB9','#F7E7C3')
 title=ink if light else o
 parts=[rect(0,0,1920,1080,b),rect(0,0,1920,1080,'url(#wash)'),rect(30,28,1860,1024,'url(#paper)',opacity='.31')]
 def text(s,x,y,z,c=None,w=600,anchor='start',**opts):return tx(s,x,y,z,c or title,w,anchor,**opts)
 def center(s,x,y,z,c=None,w=600,**opts):return text(s,x,y,z,c,w,'middle',**opts)
 def hint(s,x=96,y=964,c=None):return text(s,x,y,37,c,400)
 dark=('#221D29' if light else '#0C121E')
 if i==4:
  for j,(cx,cy,label) in enumerate([(480,510,'Ориентиры'),(960,600,'Сетка'),(1440,480,'Данные')]):
   x=lerp(780+j*24,cx-220,p);y=lerp(330-j*13,cy-220,p)
   g=paper(x,y,440,440,o,j,True)
   if j==0:
    for X,Y in [(x+40,y+40),(x+307,y+40),(x+40,y+307)]:g+=finder(X,Y,91,ink,o)
   elif j==1:g+=grid(x+34,y+33,372,29,ink,.68)
   else:g+=qr(round(x+21,1),round(y+20,1),399)
   g+=center(label,x+220,y+507,49,opacity=ff(cl((p-.49)/.51)))
   parts.append(group(g,transform=f'rotate({lerp(-8+j*4,(-7,0,7)[j],p):.2f} {x+220:.2f} {y+220:.2f})'))
  parts.append(line(250,934,250+1420*p,934,a,5))
 elif i==8:
  parts += [paper(175,256,660,523,cream,2,True),paper(1090,250,560,550,cream,0,True),line(960,242,960,815,'#9F815D',3)]
  for j in range(18):parts.append(rect(227+j*29,348,8+((j*7)%17),320,ink))
  parts += [qr(1142,284,461),arrow(212,539,784,539,a,7),arrow(1102,532,1670,532,a,7),group(arrow(1377,783,1377,301,a,7),opacity=ff(p)),center('Одна ось',502,902,58),center('Две оси',1370,902,58,opacity=ff(.48+.52*p))]
 elif i==11:
  parts += [path('M267 228 L900 228 L900 857 L267 857 Z',o,3,opacity='.35')]
  for x,y in [(350,310),(760,310),(350,720)]:parts.append(finder(x-80,y-80,160,ink,o))
  parts += [group(paper(1092,295,430,110,o,1,True)+center('Слова',1307,370,60,ink),transform=f'translate({p*715:.1f} 0)',opacity=ff(1-p)),group(paper(1157,503,382,122,o,2,True)+center('Адрес',1348,588,60,ink),transform=f'translate({p*660:.1f} 35)',opacity=ff(1-p)),text('Ориентиры',1050,818,86),line(1060,847,1630,847,a,8)]
 elif i==16:
  parts += [paper(350,338,400,380,o,0,True),paper(1170,338,400,380,o,4,True),grid(430,405,240,11,ink,.58),rect(573,410,96,98,o,opacity=ff(.35+.65*p)),rect(1240,486,254,90,ink),rect(1240,486,254,90,'url(#hatch)'),line(748,528,1170,528,o,8,opacity='.26'),arrow(751,528,1015-100*p,528,a,7),line(969,451,969,646,a,11,opacity=ff(p)),center('Обнаружение',550,828,59),center('Исправление',1370,828,59),hint('Условная схема')]
 elif i==19 or i==21:
  q=pv(0) if i==21 else p
  if i==19:
   parts += [paper(464,224,930,330,'#FCF2D8',3,True),bracket(505,650,905,172,a),text('Клетки',280,421,47),text('Биты',296,759,47),hint('Пример группы')]
  else:
   parts += [center('Одно кодовое слово',960,317,76),rect(460,435,1000,244,'#201227'),center('8 бит',1550,754,80,a,opacity=ff(p)),group(bracket(474,431,972,246,a),opacity=ff(p))]
  for j,bit in enumerate([1,0,1,1,0,0,1,0]):
   x=510+j*111; yy=(lerp(347,683,p) if i==19 else lerp(485+18*((j%3)-1),485,q))
   cc=(o if i==21 else ink) if bit else ('#725771' if i==21 else '#ADBAAC')
   if i==19 and p>.04:parts.append(rect(x,347,83,104,'none',stroke=cc,stroke_width=3,opacity=ff(p*.6)))
   if i==19 and p>0.02 and p<.98:parts.append(path(f'M{x+42} 452 C{x+42} 525 {x+28} 560 {x+42} 682',a,2,opacity=ff(.23*math.sin(p*math.pi))))
   parts += [paper(x,yy,83,104 if i==19 else 146,cc,j),center(str(bit),x+41.5,yy+(69 if i==19 else 95),42,ink if i==21 or not bit else cream,opacity=ff(.57+.43*max(p,q)))]
 elif i==24:
  parts += [text('Аналогия',230,226,93),line(227,242,682,242,a,8)]
  for sign in [-1,1]:
   w=lerp(590,650,p);x=960-w if sign<0 else 960
   parts += [paper(x,300,w,580,'#F9EED5' if sign<0 else '#FFF5E7',sign,True)]
   for j in range(12):parts.append(line(x+85,463+j*27,x+w-64,463+j*27,'#9A8779',1.8,opacity='.51'))
  parts.append(line(960,314,960,862,'#A19375',5))
 elif i==25:
  parts +=[hint('Аналогия')]
  for j,x in enumerate([420,1070]):
   parts += [paper(x,340,430,443,o,j,True),rect(x+30,515,370,220,ink),line(x+54,529,x+370,529,a,5)]
   g=paper(x+72,lerp(544,426,p if j else 1),286,241,'#F9D7AD',4,True)
   g+=center('7' if j else '4',x+215,lerp(740,623,p if j else 1),176,ink)
   parts += [group(g,opacity=ff(cl(p*2.7)) if j else 1),rect(x+28,680,374,65,ink)]
 elif i==27:
  gone=pv(0); recovery=pv(1)
  for j,x in enumerate([520,960,1400]):
   parts.append(paper(x-155,208,310,267,'#FFF8E4',j,True))
   k=['4','7','11'][j]; visibility=(1-gone+gone*recovery) if j==1 else 1
   parts.append(center(k,x,393,150,ink,opacity=ff(visibility)))
   if j==1:parts.append(group(bracket(x-100,260,200,163,a),opacity=ff(gone)))
  parts += [path('M1400 505 C1370 620 1070 657 960 689',a,6,opacity=ff(p)),center('11 − 4 = 7' if recovery>.22 else ('11 − 4 = ?' if p>.15 else ('7 пропало' if gone>.50 else 'Как найти пропуск?')),960,836,91),hint('Аналогия')]
 elif i==29:
  parts += [paper(988,323,531,407,o,3,True),text('Ошибочная группа',1029,276,50)]
  for j in range(9):parts.append(rect(1049+(j%3)*129,381+(j//3)*102,106,82,a if j==4 else ink,opacity='1' if j==4 else '.79'))
  for j in range(3):
   y=332+157*j; parts += [rect(268,y,313,103,'#7A656F' if j==1 else '#A57556'),rect(268,y,313,103,'url(#hatch)'),center('+' if j!=1 else '=',423,y+69,58,cream)]
   parts.append(path(f'M581 {y+50} C{760+j*35} {y+50} 872 {526} {1012-24*(1-p):.2f} {526}',a,4+2*(j==1),opacity=ff(.18+.82*p)))
  parts += [circle(984,526,17+11*p,a,opacity=ff(p)),text('Проверки',266,276,50),hint('Условная схема')]
 elif i==32:
  parts += [group(paper(342,251,1270,602,o,4,True),transform='rotate(-7 970 552)'),center('Расчёт',950,624,204,ink)]
  parts.append(group(tear(234,409,860,320,a,2),transform=f'translate({-650*p:.1f} {-95*p:.1f}) rotate(-9 720 565)',opacity=ff(1-.98*p)))
 elif i==33:
  parts += [group(paper(300,232,1330,570,'#FFF3D6',3,True)+center('«Закрась 30%?»',965,508,131,ink)+center('Доля площади — не правило',965,668,46,ink,400),transform='rotate(-7 970 520)')]
  parts += [group(paper(1065,735,658,133,'#F9E6C7',2,True)+bracket(1053,727,683,150,a)+center('Не гарантия',1394,822,73,a),transform=f'translate({140*(1-p):.1f} {90*(1-p):.1f}) rotate(4 1394 798)',opacity=ff(max(.12,p)))]
 elif i==34:
  for j,k in enumerate('LMQH'):
   x=312+j*320; pp=cl(p*1.52-0.16*j)
   y=405+((j%2)*18)+(1-pp)*47
   parts += [paper(x,y,277,309,o,j,True),center(k,x+138.5,y+193,144,ink),line(x+35,y+245,x+242,y+245,a,6,opacity=ff(.38+.62*pp))]
  parts += [text('Уровни исправления',304,272,81),line(305,843,1577,843,o,3,opacity='.4')]
 elif i==36:
  parts += [paper(215,348,728,384,o,4,True),paper(1130,245+79*p,484,484,'#D6E4D1',3,True)]
  for j in range(8):parts.append(rect(264+j*78,479,60,111,ink if j%3 else '#53726D'))
  parts += [bracket(248,447,660,177,a),grid(1202,310+79*p,340,9,ink,.6),center('Кодовые слова',581,845,58),center('Площадь рисунка',1375,897,56)]
 elif i==39:
  for j,cx in enumerate([640,1280]):
   x=cx-210; y=236; r=420/37
   parts += [paper(x-16,y-16,452,452,'#F2E6D6',j,True),qr(x,y,420,'center' if j==0 else 'corner')]
   q=11 if j==0 else 0; dx=x+(q+4)*r;dy=y+(q+4)*r
   parts.append(rect(dx,dy,7*r,7*r,'none',stroke=a,stroke_width=ff(3+8*p*(j==1)),stroke_dasharray='11 7'))
   if j==1:
    parts += [rect(dx+7*p,dy-8*p,7*r,7*r,'none',stroke=a,stroke_width=ff(.1+9*p),opacity=ff(p)),group(arrow(1630,310,dx+7*r+15,dy+7*r/2,a,12),opacity=ff(p))]
  parts += [center('Зависит от места',960,867,92),hint('Цифровой опыт')]
 elif i==41 or i==42:
  loc=[(335,427,1250,280,lerp(835,645,p))] if i==41 else [(295,224,1330,230,835),(295,617,1330,230,lerp(835,603,p))]
  for j,(x,y,w,h,k) in enumerate(loc):
   parts += [paper(x,y,w,h,o,j,True),rect(x+6,y+26,k-12,h-49,'#F5E0BA'),rect(x+k,y+26,w-k-8,h-49,a),rect(x+k,y+26,w-k-8,h-49,'url(#hatch)'),line(x+k,y+18,x+k,y+h-17,ink,6),center('Сообщение',x+k/2,y+h*.61,52,ink),center('Проверка',x+k+(w-k)/2,y+h*.61,50,ink)]
  parts += [hint('Условная схема' if i==41 else 'Тот же размер')]
 elif i==49:
  earlier=pv(0)
  x=675;y=225;w=570
  parts +=[paper(x-12,y-15,w+24,w+25,o,2,True),group(qr(x,y,w),transform=f'rotate({-9*(1-earlier):.2f} 960 510)'),group(bracket(x+38,y+40,w-76,w-81,a),opacity=ff(1-.57*p))]
  parts += [text('1. Найти',94,447,67),text('и выровнять',94,515,67),text('2. Исправить',1320,447,61,opacity=ff(.25+.75*p)),text('ошибки',1320,515,61,opacity=ff(.25+.75*p))]
  parts += [arrow(526,594,643,594,a,6),rect(895,455,90,90,'#FFF8E8',opacity=ff(1-p)),group(arrow(1271,594,1435,594,a,7)+bracket(892,452,97,96,a)+text('Реконструкция',99,940,43,o,400),opacity=ff(p))]
 elif i==51:
  parts += [group(paper(152,254,510,510,o,3,True)+qr(171,272,472,'center'),transform='rotate(-5 407 509)'),paper(838,352,963,364,cream,1,True),text('Из уцелевших данных',899,468,75,ink),hint('Цифровой опыт')]
  parts +=[path(f'M653 548 C{700+40*p:.2f} 516 770 582 {838+40*p:.2f} 553',a,6,opacity=ff(.30+.70*p)),rect(896,524,794*p+.1,113,'#F3D0A1'),group(text('AVERO: TEST QR CODE',902,607,68,ink),opacity=ff(cl((p-.25)/.66)))]
 else:raise KeyError(i)
 return '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">'+defs()+''.join(parts)+'</svg>'

if __name__=='__main__':
 out=Path('graphics-proof');out.mkdir(exist_ok=True)
 for k,x in D.items():
  i=int(k);r=T[i]
  for label,f in [('setup',r['start']),('key',x['start_frame']+max(2,(x['end_frame']-x['start_frame'])//2)),('hold',r['end']-1)]:
   (out/f'{i:02}-{label}.svg').write_text(scene(i,f))
