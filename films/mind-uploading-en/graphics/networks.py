from avero_svg import *

def b020(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('synapses',1.8)-.25,c.get('synapses',1.8)+.78)
 s=shadow(954,774,710,165)
 left='M83 379C226 388 394 393 530 443C670 494 684 461 755 397C821 340 906 394 909 515C908 608 775 690 697 649C643 621 553 572 444 565C236 550 180 559 92 586Z'
 right='M1825 448C1689 447 1540 509 1395 493C1270 478 1267 434 1165 419C1074 414 1024 466 1035 536C1041 600 1110 646 1185 605C1261 560 1460 608 1644 617L1829 629Z'
 s+=path(left,'url(#flesh)','#edadaa',3)+path(right,'url(#ink)','#b9eff0',3)
 s+=path('M459 461 Q690 558 800 425 Q884 391 884 506',stroke='#ffe6b5',width=9,opacity=.39)
 s+=path('M1068 550 Q1170 475 1281 526 Q1548 579 1761 497',stroke='#7af3e3',width=9,opacity=.34)
 s+=shine(969,522,157,150,r*.92)+shine(994,532,220,170,r*.58,'cyan')
 for i in range(9):
  k=ramp(t,c.get('synapses',1.8)+i*.064,c.get('synapses',1.8)+i*.064+1.6)
  x=904+k*(135+15*math.cos(i));y=510+17*i-60+14*math.sin(5*k+i)
  s+=circ(x,y,5+1.7*math.sin(i), '#ffcd80' if i%2 else '#c2fae2',opacity=k*(1-.59*k))
 count=ramp(t,c.get('hundred',1.8)-.25,c.get('hundred',1.8)+.5)
 s+=path('M971 803Q965 693 967 625',stroke='#ffedcf',width=2.3,opacity=r)+txt(970,896,'SYNAPSES',64,'#fff1d2',700,'middle',opacity=r)
 s+=txt(960,226,'100 TRILLION OR MORE',84,'#fff2dc',720,'middle',opacity=count)+tag(781,278,'ESTIMATED TOTAL','#f9d1c5')
 return scene(world(s,dx=mix(14,-12,q),s=mix(.91,1.10,q)),dark='#392d4f',edge='#54496c',hue='#91759d')

def b022(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('strongly',2.45)-.32,c.get('strongly',2.45)+.46)
 s=shadow(953,842,803,177)
 s+=poly([(204,735),(389,325),(1427,279),(1740,760),(1414,886),(477,888)],'#263d58','#678998',2)
 sets=[(399,582),(713,432),(735,568),(722,706),(1052,386),(1103,568),(1061,735),(1449,550)]
 for i,j,base,end in [(0,1,7,30),(0,2,7,8),(0,3,7,12),(1,4,7,11),(1,5,7,34),(2,5,7,8),(2,6,7,11),(3,6,7,13),(4,7,7,15),(5,7,7,28),(6,7,7,10)]:
  x,y=sets[i];X,Y=sets[j];s+=path(f'M{x} {y} C{x+139} {y} {X-138} {Y} {X} {Y}',stroke='#1c293f',width=mix(base+7,end+7,r),opacity=.53)
  s+=path(f'M{x} {y} C{x+139} {y} {X-138} {Y} {X} {Y}',stroke='#ffcf91' if end>20 else '#83b7be',width=mix(base,end,r),opacity=.44+.52*r)
 for x,y in sets:
  s+=shadow(x+9,y+7,63,33)+circ(x,y,21,'url(#steel)',stroke='#bbefdf',stroke_width=2)+circ(x-5,y-6,5,'#e7ffed')
 s+=txt(960,169,'Same connections. Different strengths.',64,'#fcf1e7',700,'middle')
 return scene(world(s,dx=mix(-34,16,q),dy=mix(9,-6,q),s=mix(.95,1.018,q)),dark='#17283b',edge='#305472',hue='#598d96')

def b024(t,d,c):
 q=progress(t,d);start=min(c.get('map',2.20),d*.48);r=ramp(t,start-.13,start+1.15)
 s=shadow(952,848,774,100)+poly([(242,814),(669,792),(833,862),(381,925)],'#466080','#9ac6cb',2)+brain(539,621,1.65,True,.3)
 xx=mix(737,1224,r);yy=mix(611,530,r)
 s+=line(778,620,1144,603,'#b3fded',3,opacity=.45)+shine(xx,yy,224,145,r*.63,'cyan')
 s+=rect(1082,338,577,400,'#0e203c',27,stroke='#628cc0',stroke_width=4)
 s+=rect(1103,359,537,354,'#163652',18)
 s+=path('M1117 370 L1606 369 L1617 432 L1122 536Z','url(#glass)',opacity=.12)
 s+=brain(xx,yy,1.08,True,r*.88,paint='url(#glass)') if r>.04 else ''
 s+=tag(294,968,'STRUCTURE MEASURED','#d2dce7')+tag(1115,798,'COMPUTER MODEL • HYPOTHETICAL','#bef1dc')
 return scene(world(s,dx=mix(25,-21,q),s=mix(1.02,.985,q)),dark='#142546',edge='#263b64')

def b026(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('connectome',d*.7)-1.4,c.get('connectome',d*.7)+.62)
 s=shadow(995,800,754,173)
 s+=shine(958,550,639,312,r*.52,'cyan')
 for ang in [i*math.tau/17 for i in range(17)]:
  X=962+math.cos(ang)*607;Y=564+math.sin(ang)*251
  x=958+math.cos(ang+.25)*285;y=558+math.sin(ang+.25)*149
  dpath=f'M962 563Q{x:.1f} {y:.1f} {X:.1f} {Y:.1f}'
  s+=branch(dpath,r,'#9ff6e2',3,'#6a9dc5',.25)
  s+=circ(X,Y,7,'#cbf0f3',opacity=r)
  s+=path(f'M{x} {y}Q{x+50} {y-54} {x+81} {y-8}',stroke='#988acf',width=2,opacity=r*.88)
 s+=ell(962,563,65,56,'url(#glass)',stroke='#dafbe9',stroke_width=2,opacity=.65)+shine(962,565,100,100,.9,'cyan')+circ(962,564,11,'#e2fff9')
 s+=txt(960,228,'CONNECTOME',106,'#f9f4e9',720,'middle',3,opacity=r)
 s+=txt(960,286,'A WIRING MAP',26,'#d0e6f4',600,'middle',3,opacity=r)
 return scene(world(s,s=mix(1.28,.96,q)),dark='#0e2540',edge='#24305e',hue='#416aa5')

def b030(t,d,c):
 q=progress(t,d)
 r=ramp(t,c.get('three',4.30)-.6,c.get('three',4.30)+1.45)
 hud=ramp(t,.1,.77)
 s=shadow(680,757,568,169)
 w='M221 623 C332 451 507 389 641 515 C751 615 875 617 968 433 C1008 354 1045 364 1066 394 C1069 417 1045 433 1027 458 C916 670 756 695 620 572 C494 446 355 520 259 647 C240 673 198 661 221 623Z'
 s+=path(w,'url(#glass)','#c7fff4',3,opacity=.62)
 s+=path('M220 650L1067 650M223 667V632M1069 669V636',stroke='#e6e5f7',width=2.4,opacity=hud)+tag(560,728,'≈ 1 MILLIMETER','#d5ecfa')
 cx,cy=1240,341
 for i in range(302):
  j=i%20; k=i//20;v=clamp(r*1.9-i/315)
  x=cx+j*24+k*.9;y=cy+k*21
  s+=circ(x,y,6 if i<300 else 7,'#a8f4dc' if i<300 else '#ffd6ac',opacity=v)
 s+=txt(1472,791,'302',133,'#ffefe7',700,'middle',opacity=r)
 s+=txt(1472,853,'NEURONS IN THE ADULT HERMAPHRODITE',26,'#ced4f0',600,'middle',2,opacity=r)
 return scene(world(s,s=mix(.96,1.025,q),dx=mix(30,-23,q)),dark='#172640',edge='#3b4764',hue='#4e7494')

SCENES={k:v for k,v in globals().copy().items() if k.startswith('b') and k[1:].isdigit() and callable(v)}
