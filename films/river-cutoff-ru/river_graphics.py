"""Original 2.5D river graphics; SVG geometry, local lighting, no stock artwork."""
import math, random, html, re
from functools import lru_cache

def smooth(a,b,t):
 x=max(0,min(1,(t-a)/(b-a)))
 return x*x*(3-2*x)
def txt(x,y,s,size=24,color='#102842',weight=400,anchor='start',space=0):
 return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Manrope,DejaVu Sans" font-size="{size}" font-weight="{weight}" letter-spacing="{space}" fill="{color}">{html.escape(s)}</text>'
def path(d,fill='none',stroke='none',w=1,extra=''):
 return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" {extra}/>'
def group(s,attrs=''): return f'<g {attrs}>{s}</g>'
def circle(x,y,r,fill,op=1):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" opacity="{op}"/>'
def shadow_line(d,w,op=.3):return path(d,'none','#223350',w,f'opacity="{op}" transform="translate(2 5)" stroke-linecap="round"')
defs='''<defs>
<linearGradient id="warm" x2="0.88" y2="1"><stop stop-color="#faf6ef"/><stop offset="1" stop-color="#eadaf0"/></linearGradient>
<linearGradient id="night" x2="0.9" y2="1"><stop stop-color="#1b3970"/><stop offset=".56" stop-color="#102842"/><stop offset="1" stop-color="#0b1c34"/></linearGradient>
<linearGradient id="land" x2=".95" y2="1"><stop stop-color="#f5deb1"/><stop offset=".51" stop-color="#bbd0af"/><stop offset="1" stop-color="#6f9d8b"/></linearGradient>
<linearGradient id="scarp" x2=".08" y2="1"><stop stop-color="#d0a78e"/><stop offset=".22" stop-color="#9d7773"/><stop offset=".57" stop-color="#604b61"/><stop offset="1" stop-color="#26354b"/></linearGradient>
<linearGradient id="river" x2=".85" y2="1"><stop stop-color="#296e93"/><stop offset=".52" stop-color="#17b3ba"/><stop offset="1" stop-color="#215c90"/></linearGradient>
<linearGradient id="stream" x2=".02" y2="1"><stop stop-color="#a8eadf" stop-opacity=".85"/><stop offset=".42" stop-color="#43bbba" stop-opacity=".72"/><stop offset="1" stop-color="#1d5297" stop-opacity=".94"/></linearGradient>
<linearGradient id="deposit" x2=".85" y2="1"><stop stop-color="#f6ddb0"/><stop offset="1" stop-color="#c99476"/></linearGradient>
<linearGradient id="shore" x2="1" y2=".6"><stop stop-color="#fff1cd"/><stop offset="1" stop-color="#c0ac90"/></linearGradient>
<radialGradient id="sun"><stop stop-color="#fff4be" stop-opacity=".67"/><stop offset=".32" stop-color="#f8ce81" stop-opacity=".27"/><stop offset="1" stop-color="#f8ce81" stop-opacity="0"/></radialGradient>
<radialGradient id="cyan"><stop stop-color="#9cffee" stop-opacity=".68"/><stop offset=".39" stop-color="#45dec5" stop-opacity=".21"/><stop offset="1" stop-color="#45dec5" stop-opacity="0"/></radialGradient>
<pattern id="grain" width="22" height="19" patternUnits="userSpaceOnUse"><path d="M1 4h1 M12 8h1 M19 15h1 M5 16h1 M17 3h1 M8 10h1" fill="none" stroke="#fff4cf" stroke-opacity=".23"/><path d="M3 9h1 M13 16h1 M8 1h1 M19 8h1" fill="none" stroke="#244257" stroke-opacity=".23"/></pattern>
</defs>'''
plane='M158 199 Q170 173 208 170 L1107 115 Q1142 115 1155 142 L1240 453 Q1253 490 1210 506 L265 630 Q224 637 206 603 L119 268 Q108 228 158 199Z'
head='M225 175 C294 258 370 299 477 301 C561 303 602 264 633 276'
loop='M633 276 C723 257 768 171 901 168 C1015 165 1063 230 1043 304 C1022 388 906 420 815 397 C750 383 723 357 673 369'
tail='M673 369 C579 401 516 454 476 497 C416 555 363 576 285 625'
cut='M633 276 C619 307 637 346 673 369'
full=head+loop[8:]+tail[8:] if False else head+' '+loop.split(' ',2)[2]+' '+tail.split(' ',2)[2]
# independent segments deliberately meet at the same exact junctions
def course(do_cut):return head+' '+(cut if do_cut else loop).split(' ',2)[2]+' '+tail.split(' ',2)[2]
def ink(d,col,w,x=''):return path(d,'none',col,w,'stroke-linecap="round" stroke-linejoin="round" '+x)
def broad(d,w=28):
 return shadow_line(d,w+11,.28)+ink(d,'#41667e',w+5)+ink(d,'url(#river)',w)+ink(d,'#95dfd1',2.2,'opacity=".51" transform="translate(-2 -4)"')
@lru_cache(maxsize=24)
def track(d):
 tokens=re.findall(r'[MCQL]|[-+]?(?:[0-9]*\.)?[0-9]+',d)
 i=0;points=[];lengths=[0.0]
 while i<len(tokens):
  cmd=tokens[i];n={'M':2,'L':2,'C':6,'Q':4}[cmd]
  v=list(map(float,tokens[i+1:i+1+n]));i+=n+1
  if cmd=='M':points=[(v[0],v[1])];continue
  x,y=points[-1]
  for k in range(1,21):
   t=k/20;r=1-t
   if cmd=='L':xx,yy=x+(v[0]-x)*t,y+(v[1]-y)*t
   elif cmd=='Q':xx,yy=r*r*x+2*r*t*v[0]+t*t*v[2],r*r*y+2*r*t*v[1]+t*t*v[3]
   else:xx,yy=r**3*x+3*r*r*t*v[0]+3*r*t*t*v[2]+t**3*v[4],r**3*y+3*r*r*t*v[1]+3*r*t*t*v[3]+t**3*v[5]
   lengths.append(lengths[-1]+math.hypot(xx-points[-1][0],yy-points[-1][1]));points.append((xx,yy))
 return points,lengths
def tracer(d,progress,hue='#f5cb77',light=1):
 pts,ll=track(d);L=ll[-1];lead=min(L-1,max(0,progress*L))
 tail=max(0,lead-L*.08);run=lead-tail
 k=min(range(len(ll)),key=lambda j:abs(ll[j]-lead)); x,y=pts[k]
 return ink(d,hue,8,f'stroke-dasharray="{run:.2f} {L+80:.2f}" stroke-dashoffset="{-tail:.2f}" opacity="{.22*light:.2f}"')+ink(d,hue,2.7,f'stroke-dasharray="{run:.2f} {L+80:.2f}" stroke-dashoffset="{-tail:.2f}" opacity="{.93*light:.2f}"')+f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="16" ry="11" fill="url(#cyan)" opacity="{.42*light:.2f}"/>'
def draw_dot(x,y,p=1,color='cyan'):
 return f'<ellipse cx="{x}" cy="{y}" rx="{46*p}" ry="{35*p}" fill="url(#{color})"/>'
def leader(x,y,lx,ly,label,light=False):
 color='#e5ffec' if light else '#102842'
 dir=-1 if lx<x else 1
 labelX=lx+dir*11; an='end' if dir==-1 else 'start'
 return path(f'M{x} {y} L{lx-dir*20} {ly} H{lx}','none',color,1.35,'opacity=".76"')+circle(x,y,3,'#f4cb82')+txt(labelX,ly+5,label,19,color,700,an)
def material(nearD=True):
 r=random.Random(286)
 s=''.join(path(plane,'#182c46','none',1,f'opacity="{.011+i*.003}" transform="translate({i*.55:.2f} {39+i*1.25:.2f})"') for i in range(25,1,-1))
 s+=path(plane,'url(#scarp)','none',1,'transform="translate(0 31)"')
 for y,c in [(4,'#eed5a9'),(10,'#b39382'),(17,'#7d6a71'),(23,'#bc9185'),(29,'#5b526d')]:
  s+=path(plane,'none',c,1.6,f'transform="translate(0 {y})" opacity=".66"')
 s+=path(plane,'url(#land)','#ece1b5',1.8)
 lines=''
 for i in range(23):
  y=163+i*21
  lines+=ink(f'M{78+i*1.5} {y} C{252+i*2} {y-96} {357+i*1.7} {y+65} {480+i*.8} {y+9} S{703+i*1.5} {y-43} {880+i} {y-23} S1210 {y-29} 1280 {y-77}','#f9ebc8' if i%4==0 else '#306f72',1.2 if i%4==0 else .7,f'opacity="{.31 if i%4==0 else .26}"')
 for i in range(1060):
  x=r.uniform(118,1260);y=r.uniform(128,630)
  if (math.sin(x/79)+math.cos(y/33)+math.sin((y+x)/37))<-.19:
   lines+=f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{r.uniform(.35,2.1):.2f}" ry="{r.uniform(.31,1.18):.2f}" fill="{r.choice(["#386b62","#284e5d","#e9e9b5","#e5cbaa","#faf6db"])}" opacity="{r.uniform(.17,.48):.2f}"/>'
 return s+f'<defs><clipPath id="inside">{path(plane,"white")}</clipPath></defs>'+group(lines+path(plane,'url(#grain)'), 'clip-path="url(#inside)"')
MAT=material()
def terrain(shot,t):
 s=''
 light=shot not in ('r22','r31','r43')
 opacity=1.; name='УСТРОЙСТВО РЕКИ'
 if shot=='r04':
  title='У реки появляется короткий путь'; note='Схема образования старицы'; a=smooth(.41,.72,t); b=smooth(.78,.97,t)
  dx=-38;dy=-13;z=1.; event="new"
 elif shot=='r21':
  title='Два участка воды. Между ними суша.'; note='Не два русла, а один изгиб'; a=0;b=0;z=1+.38*smooth(.28,.65,t); dx=610*(1-z)-40;dy=314*(1-z)-12;event="neck"
 elif shot=='r22':
  title='Вода пока огибает всю петлю';note='Короткого протока ещё нет';a=0;b=0;z=1.10;dx=-120;dy=-32;event="long"
 elif shot=='r25':
  title='Новый проток перехватывает течение';note='В длинной дуге поток слабеет';a=smooth(.15,.55,t);b=smooth(.58,.98,t);z=1+.23*smooth(.09,.43,t)-.17*smooth(.72,.93,t);dx=640*(1-z)-45;dy=322*(1-z)-20;event="new"
 elif shot=='r31':
  title='Это теперь два водоёма';note='Условная реконструкция по спутниковым снимкам';a=smooth(.07,.31,t);b=smooth(.32,.68,t);z=1.02;dx=-56;dy=-25;event="separate";name='ПРОВЕРКА ПО СНИМКАМ'
 elif shot=='r39':
  title='Снаружи берег отступает. Внутри растёт.';note='Схема размыва и отложения';a=0;b=0;z=1.65-.63*smooth(.13,.74,t);dx=938*(1-z)-50;dy=364*(1-z)-24;event="sides";name='ПРИЧИНА И СЛЕДСТВИЕ'
 elif shot=='r41':
  title='От песчинки до целой петли';note='Один и тот же изгиб в трёх масштабах';a=0;b=0;z=2.8-1.10*smooth(.10,.36,t)-.68*smooth(.49,.74,t);dx=940*(1-z)-63;dy=366*(1-z)-27;event="scale";name='РАСКРЫТИЕ МАСШТАБА'
 else:
  title='Мысленно продолжи старое русло';note='Пунктир — прежнее соединение, не нынешний поток';a=1;b=1;z=1.13-.1*smooth(.60,.9,t);dx=687*(1-z)-50;dy=330*(1-z)-25;event="ghost";name='СЛЕД В ЛАНДШАФТЕ'
 navcol='#17364b' if light else '#c1e9e7'
 s+='<rect width="1280" height="720" fill="url(#'+('warm' if light else 'night')+')"/>'
 body=MAT
 if event in ('neck','long'):
  body+=f'<ellipse cx="645" cy="324" rx="{72+15*math.sin(math.pi*t)}" ry="64" fill="url(#sun)" opacity=".75"/>'
 if a>0.005:
  body+=ink(cut,'#9b795a',30*a+5)+ink(cut,'url(#river)',26*a+2)+draw_dot(643,322,1.18,'sun')
 if b<.995 and a>.005:
  body+=group(broad(loop,29-7*b),f'opacity="{1-.82*b:.3f}"')
 if b>.005:
  # Neck channels short ones; residual tube is set back at both ends.
  old='M706 253 C768 181 827 167 901 168 C1015 165 1063 230 1043 304 C1022 388 906 420 815 397 C767 386 751 369 723 365'
  body+=group(broad(old,22),f'opacity="{b:.3f}"')
 body+=broad(course(False)) if a<=.005 else broad(head)+broad(tail)
 progress=.095+.86*t
 active=course(a>.62)
 if event not in ('neck','ghost') and not (event=='new' and a>.04 and a<.55):
  body+=tracer(active,progress,'#fee19a' if event in ('new','separate','long') else '#d3ffe8')
 if event=='ghost':
  body+=ink('M633 276 C663 272 681 267 708 252 M723 365 C704 364 687 364 673 369','#ffdf88',3.3,'stroke-dasharray="4 7" opacity="'+str(smooth(.20,.44,t))+'"')
 if event in ('sides','scale'):
  body+=path('M923 391 Q974 373 1013 338 Q978 371 948 363 Q919 357 884 378Z','url(#deposit)','#fff1d2',1.8)
  body+=ink('M1043 302 Q1030 351 980 374','#a04f4f',5,'opacity=".83"')
  body+=draw_dot(966,371,1,'sun')
  if z<1.6:body+=leader(1029,330,980,263,'размыв')+leader(911,377,850,451,'наносы')
 if event=='neck':body+=group(leader(642,324,725,313,'перемычка из суши'),f'opacity="{smooth(.29,.48,t)}"')
 if event=='separate' and b>.75:body+=leader(995,360,1071,399,'старица')+leader(640,314,511,358,'действующее русло')
 if event=='new' and a>.73:body+=leader(646,328,592,376,'короткий проток')
 return s+group(body,f'transform="translate({dx+46:.2f} {dy+24:.2f}) scale({z*.95:.5f})"')+txt(57,49,name,15,navcol,700,space=2.1)+txt(57,91,title,36,navcol,700)+txt(59,687,note,19,navcol)
def section(shot,t):
 dark=shot=='r12'
 bg='url(#night)' if dark else 'url(#warm)'; col='#e0f6ee' if dark else '#102842'
 s=f'<rect width="1280" height="720" fill="{bg}"/>'
 a=smooth(.26,.65,t)
 x=252+60*a; z=3+27*a
 bank=f'M105 335 L203 285 Q232 292 {x:.1f} 354 L435 533 Q516 563 692 526 Q758 504 821 444 L1080 382 L1171 415 L1171 537 L884 620 L321 643 L109 553Z'
 bed='M174 326 C382 362 484 390 691 347 C766 331 865 293 1009 285 L1164 330 C1004 343 925 407 795 452 C582 524 383 491 266 422Z'
 w=f'M{x} 354 Q465 455 691 393 C815 362 898 318 1000 315 L1068 364 C883 402 805 524 600 542 Q358 554 272 431Z'
 s+=path(bank,'url(#scarp)','#79728a',2)
 for i in range(8):
  y=420+i*24
  s+=ink(f'M109 {y} C272 {y+12} 316 {y+82} 486 {y+57} S801 {y+19} 1150 {y-40}', '#f4cbb0' if i%2 else '#526080',1.45,'opacity=".35"')
 s+=path(bed,'url(#deposit)','#d6ae81',2)
 s+=path(w,'url(#stream)','#82dbd0',2.2)
 s+=path(bank,'url(#grain)')
 if dark:
  surface='M285 365 C410 443 615 433 804 371 Q949 324 1020 333'
  bottom='M318 424 C467 530 686 506 853 418 Q936 374 985 364'
  s+=ink(surface,'#bbf5ed',2.2,'opacity=".37"')
  s+=ink(bottom,'#a5e5dd',2.2,'opacity=".32"')
  s+=tracer(surface,.12+.7*t,'#c8ffdb')+tracer(bottom,.1+.45*t,'#ffc980')
  s+=leader(540,422,419,257,'у поверхности',True)+leader(600,474,766,586,'у дна',True)
  title='У поверхности и у дна вода движется по-разному';sub='Схема: это не две отдельные полосы течения.'
 else:
  for i in range(5):
   s+=ink(f'M{850-i*15} {390+i*11} Q{918-i*16} {349+i*12} {1040-i*14} {341+i*12}', '#fff0bb',1.2,'opacity="'+str(smooth(.28,.56,t)*(.65-i*.10))+'"')
  s+=draw_dot(x+18,380,1.3,'sun')+draw_dot(872-z,419,1.25,'sun')
  s+=leader(x+12,377,345,240,'внешний берег')+leader(888-z,411,947,238,'внутренняя отмель')
  title='Размыв и накопление идут одновременно';sub='Сечение условное: берега не меняются за секунды.'
 return s+txt(57,50,'ЧТО ПРОИСХОДИТ НА ПОВОРОТЕ',15,col,700,space=2)+txt(57,94,title,36,col,700)+txt(59,687,sub,19,col)
def floodplain(shot,t):
 is_trace=shot=='r43'
 pale=shot=='r41'
 names={'r39':('РАЗМЫВ И НАКОПЛЕНИЕ','Два берега, два процесса','Схема: линия берега меняется постепенно.'),'r41':('РАСКРЫТИЕ МАСШТАБА','От отмели до целой петли','Один ориентир остаётся на месте: светлая песчаная коса.'),'r43':('СЛЕД В ЛАНДШАФТЕ','Восстанови прежнюю линию реки','Пунктир — мысленное продолжение, не нынешний поток.')}
 style,title,note=names[shot]
 col='#102842' if pale else '#e2ffed'
 bg='<rect width="1280" height="720" fill="url(#'+('warm' if pale else 'night')+')"/>'
 if is_trace:
  # Weathered floodplain relief and an isolated crescent. Modern channel separately outside it.
  old='M363 448 C279 391 312 275 500 237 C689 198 879 223 921 320 C954 397 849 465 745 454'
  active='M214 162 C354 225 389 193 529 151 C725 96 870 101 997 159 C1121 214 1110 316 1157 417 C1181 469 1212 498 1294 534'
  b=''
  for j in range(13,0,-1):
   b+=ink(old,['#243e63','#324c63','#375f64'][j%3],j*14+22,f'opacity="{.22+.012*j}" transform="translate({j*1.6} {j*1.45})"')
  b+=ink(active,'#142d52',60)+ink(active,'url(#river)',36)+ink(active,'#9bdfcb',2.2,'opacity=".72"')
  b+=ink(old,'#0e1d36',54)+ink(old,'#28577a',27)+ink(old,'#83c8c0',2,'opacity=".79"')
  ghost='M363 448 C429 497 547 517 613 498 Q683 474 745 454'
  a=smooth(.19,.62,t)
  b+=ink(ghost,'#f3d288',4.0,'stroke-dasharray="6 11" opacity="'+str(a)+'"')
  b+=draw_dot(363,448,1,'sun')+draw_dot(745,454,1,'sun')
  if a>.8:b+=leader(617,495,664,586,'бывшее соединение',True)
  return bg+group(b,f'transform="translate({-21*t:.2f} {12*t:.2f})"')+txt(57,49,style,15,col,700,space=2)+txt(57,91,title,37,col,700)+txt(57,687,note,19,col)
 d='M-105 563 C162 554 275 531 393 465 C526 388 499 257 686 224 C849 194 1045 250 1041 372 C1037 466 906 500 805 456 C721 418 670 411 587 485 C464 589 511 687 673 737'
 b=''
 for j in range(18,0,-1):
  b+=ink(d,('#e4caa2' if j%3==0 else '#aeccb6') if pale else ('#344e62' if j%3 else '#5e6272'),80+j*17,f'opacity="{.10+j*.004}" transform="translate({-j*3.2:.1f} {j*1.5:.1f})"')
 for j in range(13,0,-1):
  b+=ink(d,'#d7cba4' if pale else '#627e8a',50+j*13,f'opacity=".26" transform="translate({j*2.8:.1f} {-j*.8:.1f})"')
 b+=ink(d,'#18314f',92)+ink(d,'url(#river)',73)+ink(d,'#8ee5d5',3,'opacity=".6" transform="translate(-6 -8)"')
 b+=path('M895 442 Q960 446 994 413 C982 454 925 478 867 462 Q859 452 895 442Z','url(#deposit)','#f8e6ba',1.8)
 b+=ink('M1075 353 Q1073 423 1016 462','#c77664',4.5,'opacity=".72"')+draw_dot(961,454,1.8,'sun')
 b+=tracer(d,.08+.75*t,'#d8ffe9',.8)
 if pale:
  z=3.0-1.10*smooth(.12,.33,t)-.90*smooth(.44,.67,t)
  dx=926*(1-z)-37;dy=443*(1-z)-55
  if z<1.6:b+=leader(926,448,935,550,'та же отмель')
 else:
  z=1.36-.33*smooth(.05,.65,t); dx=933*(1-z)-44;dy=444*(1-z)-34
  if z<1.22:
   b+=leader(1050,406,1115,320,'размыв',True)+leader(917,452,822,585,'отложение песка',True)
 return bg+group(b,f'transform="translate({dx:.2f} {dy:.2f}) scale({z:.5f})"')+txt(57,49,style,15,col,700,space=2)+txt(57,91,title,37,col,700)+txt(57,687,note,19,col)
def svg(shot,t):
 t=max(0,min(1,t))
 return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720">'+defs+(section(shot,t) if shot in ('r10','r12') else floodplain(shot,t) if shot in ('r39','r41','r43') else terrain(shot,t))+'</svg>'
if __name__=='__main__':
 import sys
 print(svg(sys.argv[1],float(sys.argv[2])))
