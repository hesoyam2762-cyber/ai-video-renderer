from avero_svg import *

def context_box(x,y,kind,glow=0):
 c='#dce7fa' if kind=='A' else '#d9c2ed';shadowcol='#223953' if kind=='A' else '#424566'
 s=poly([(x,y),(x+380,y-126),(x+794,y-40),(x+360,y+108)],shadowcol,c,2,opacity=.71)
 s+=poly([(x+382,y-126),(x+382,y-302),(x+791,y-220),(x+791,y-40)],'#ada2d0',c,2,opacity=.38)
 s+=poly([(x,y),(x,y-190),(x+380,y-302),(x+380,y-126)],'#74a9bb',c,2,opacity=.38)
 if kind=='B':
  for j in range(6):s+=line(x+80+j*47,y-34-j*17,x+347+j*46,y+58-j*17,'#e0cfd2',3,opacity=.58)
  s+=path(f'M{x+552} {y-182} L{x+699} {y-150} L{x+699} {y-77} L{x+552} {y-104}Z','#bc9872','#fff0b8',2,opacity=.75)
 else:
  s+=path(f'M{x+41} {y-133}L{x+145} {y-163}L{x+145} {y-82}L{x+41} {y-51}Z','#65ccb5','#c1f0da',2,opacity=.80)
  s+=path(f'M{x+88} {y+5} L{x+460} {y-125} L{x+511} {y-114} L{x+147} {y+22}Z','#73bda9',opacity=.67)
 s+=shine(x+351,y-41,317,195,glow,'cyan')
 return s

def b098(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('different',d-.85)-1.0,d-.35)
 s=shadow(962,831,792,139)+context_box(119,672,'A',.82-r*.31)+group(context_box(995,607,'B',r*.47),opacity=.28+.72*r)
 s+=tag(245,887,'CONTEXT A • FAMILIAR','#c9f1e8')+tag(1115,852,'CONTEXT B • DIFFERENT','#ead7ef')
 s+=branch('M452 481 C587 300 790 272 948 351 S1163 502 1324 445',r,'#e9b9ff',4,'#74829d',.3)
 s+=txt(955,190,'A remembered place',78,'#fff5ee',710,'middle')
 return scene(world(s,dx=mix(13,-18,q)),dark='#263450',edge='#544d73',hue='#8b7fa6')

def b100(t,d,c):
 q=progress(t,d);r=ramp(t,.09,1.29)
 s=shadow(947,863,791,129)+group(context_box(460,708,'A',.64+r*.15),transform='translate(0 -35)')
 s+=path('M662 552 C751 428 912 426 1146 497C1225 543 1245 612 1187 654C1083 729 828 732 696 663C649 639 637 602 662 552Z','url(#glass)','#d7d1f6',2,opacity=.12+.48*r)
 s+=tag(783,840,'BACK TO CONTEXT A','#abe6d2')+txt(965,283,'Same place',80,'#fceddc',700,'middle')
 return scene(world(s,s=mix(.95,1.08,q)),dark='#2a3b54',edge='#655676',hue='#927d9d')

def b102(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('afraid',d*.30)-.20,c.get('afraid',d*.30)+1.15)
 s=shadow(984,845,784,104)
 s+=group(context_box(88,706,'A',.5),transform='translate(76 58) scale(.92)')+group(context_box(1008,652,'A',.38),transform='translate(69 40) scale(.90)')
 route='M249 613 Q352 479 449 559 Q527 648 628 536 Q715 475 748 493'
 s+=branch(route,r,'#aaf4db',5)
 s+=shine(1442,509,191,139,r*.79)+ell(1428,544,79,44,'url(#flesh)',opacity=r*.82)+ell(1496,528,45,32,'url(#flesh)',opacity=r*.8)+circ(1514,524,5,'#18243d',opacity=r)
 s+=path('M1365 537Q1293 478 1259 526',stroke='#eacaad',width=5,opacity=r)
 s+=tag(284,836,'NOTHING AVERSIVE OCCURRED HERE','#dbf3ee')+tag(1229,817,'FREEZING WAS OBSERVED','#f8cab7')
 s+=txt(960,195,'The place was the same. The response was not.',62,'#fff2e7',710,'middle')
 return scene(world(s,dx=mix(15,-9,q)),dark='#192b49',edge='#455777',hue='#6c8fa2')

def b103(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('physical',d-.68)-2.5,d-.3)
 s=shadow(972,862,759,117)
 for j in range(4,-1,-1):
  a=rad=j*69
  s+=path(f'M{392+a} {660-a*.35} C{555+a} {321-a*.16} {1195+a} {355-a*.19} {1492+a} {555-a*.35} S{1182+a} {883-a*.37} {392+a} {660-a*.35}Z','#4c7b9b','#9bdabf',2,opacity=.12+(4-j)*.05)
 for i in range(32):
  x=420+(i*137)%1091; y=441+(i*69)%261
  is_mark=(i%7==0 or i%13==0)
  s+=circ(x,y,8 if is_mark else 4,'#ffd9a3' if is_mark else '#7ee7d8',opacity=.21+r*(.67 if is_mark else .31))
  if is_mark:s+=shine(x,y,59,48,r*.83)
 s+=txt(1276,291,'One memory trace',70,'#fff0cc',720,'middle',opacity=r)+tag(1002,343,'A POPULATION OF PHYSICAL CELLS','#f6d5aa')
 return scene(world(s,s=mix(.91,1.13,q),dx=mix(29,-59,q)),dark='#302d4d',edge='#553d69',hue='#8e6e98')

def b111(t,d,c):
 q=progress(t,d);p=ramp(t,.48,1.13);r=ramp(t,c.get('cut',d*.68)-.28,c.get('cut',d*.68)+.58)
 s=shadow(978,837,773,112)
 s+=poly([(148,618),(1278,566),(1770,676),(649,829)],'#526080','#e7c2d7',2)
 s+=line(371,646,1597,650,'#ffecce',4,opacity=.85)+circ(533,647,13,'#eca77e')+circ(1396,649,13,'#97eeda')
 s+=path('M531 647L530 445M1395 650L1401 448',stroke='#f2e7e8',width=3,opacity=.81)
 s+=txt(530,359,'$10,000',94,'#fff0c8',700,'middle',opacity=p)+tag(363,405,'REFUNDABLE DEPOSIT','#efdcd7')
 s+=txt(1398,369,'Research ties ended',63,'#d7f9ed',720,'middle',opacity=r)+tag(1230,410,'MIT • APRIL 2018','#c0f1eb')
 s+=tag(760,898,'SEQUENCE OF REPORTED EVENTS','#dbc8d8')
 return scene(world(s,dx=mix(43,-31,q)),dark='#292b4a',edge='#605373',hue='#a092ae')

def b115(t,d,c):
 q=progress(t,d);r=ramp(t,.18,2.4);s=shadow(972,838,766,120)
 for i,base in enumerate((290,1140)):
  s+=path(f'M{base} 453C{base+102} 377 {base+336} 364 {base+474} 403 Q{base+663} 477 {base+459} 668Q{base+197} 769 {base} 559Z','url(#glass)','#a6f1db',2,opacity=.44)
  for j in range(11):
   xx=base+43+j*39;yy=518+46*math.sin(j*.83)
   if not i or j%3==0:
    s+=path(f'M{xx} {yy}Q{xx+35} {yy-58} {xx+44} {yy+24}',stroke='#f0cfb7' if i else '#b3f5dd',width=3.0,opacity=.78 if i==0 else .53-r*.23)
   else:
    s+=ell(xx+12,yy-3,14+j%4*3,10+j%4*4,'#102842',stroke='#e9a1a1',stroke_width=2.1,opacity=r*.79)
    s+=path(f'M{xx-16} {yy+18}Q{xx+6} {yy+15} {xx+13} {yy+24}',stroke='#ecafaa',width=2,opacity=r*.71)
 s+=tag(364,813,'BETTER-PRESERVED STRUCTURE','#cbf5e4')+tag(1136,813,'VISIBLE STRUCTURAL DAMAGE','#f7c5b2')
 s+=txt(960,248,'Timing mattered in these trials',70,'#fff4e0',710,'middle')+tag(720,293,'SCHEMATIC COMPARISON','#cbd7e5')
 return scene(world(s,dx=mix(-22,19,q),s=mix(.98,1.043,q)),dark='#1a324b',edge='#504967')

def b117(t,d,c):
 q=progress(t,d);r=ramp(t,2.4,4.0)
 s=shadow(965,827,771,148)
 s+=path('M247 669C480 426 745 410 942 557 C1123 697 1483 737 1732 564',stroke='#7aa7bd',width=5)
 for x,y in [(486,498),(1040,616),(1504,701)]:s+=shine(x,y,215,181,r*.63)+circ(x,y,11,'#ffd6a2')
 s+=rect(454,679,933,126,'#142d52',18,opacity=.87)+txt(920,763,'NOT A HUMAN DEADLINE',62,'#fff0d4',710,'middle',2,opacity=r)
 s+=tag(738,278,'A FEW ANIMAL EXPERIMENTS','#bddedb')
 return scene(world(s,dx=mix(24,-20,q),s=mix(.96,1.08,q)),dark='#251e45',edge='#545078',hue='#8270a4')

def b120(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('structure',d*.47)-.48,c.get('structure',d*.47)+.96)
 s=shadow(959,854,687,116)
 s+=cube(412,483,301,.51,('#b7e9e9','#4f7c9a','#3e5a89'),.61,'#b3f5e9')+brain(596,638,.78,True,r)
 s+=line(927,626,1241,626,'#a9d8de',3,opacity=.67)+path('M984 625L1146 625',stroke='#ffe2ad',width=3,pathLength=1000,stroke_dasharray='92 88',opacity=.64-r*.28)
 s+=path('M1277 466L1480 430L1601 475L1601 761L1390 800L1277 754Z','url(#glass)','#c7daf0',2,opacity=.15)
 s+=txt(1436,675,'?',126,'#cfc7f0',720,'middle')
 s+=tag(374,901,'STRUCTURE PRESERVED','#c2eae4')+tag(1210,897,'REVIVAL NOT DEMONSTRATED','#ded4f0')
 return scene(world(s,s=mix(.96,1.04,q)),dark='#152b45',edge='#434062',hue='#7b7da5')

SCENES={k:v for k,v in globals().copy().items() if k.startswith('b') and k[1:].isdigit() and callable(v)}
