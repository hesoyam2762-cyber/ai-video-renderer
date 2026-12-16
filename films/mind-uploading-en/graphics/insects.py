from avero_svg import *

def worm(x,y,k=1,q=0,c1='#58a5b2',c2='#bcfff4'):
 p=f'M-253 52C-189 {-140-18*q:.1f} -92 {-134-49*q:.1f} -24 1 S88 {94+20*q:.1f} 164 21S202 -70 269 -67'
 return group(path(p,stroke=c1,width=45,opacity=.70)+path(p,stroke=c2,width=28,opacity=.30)+path(p,stroke=c2,width=4,opacity=.86),transform=f'translate({x} {y}) scale({k})')
def b032(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('wiring',2.45)-.32,c.get('wiring',2.45)+.45)
 s=shadow(966,826,772,153)+worm(945,541,2.24,math.sin(q*5)*(1-r))
 s+=path('M340 756L1553 751M402 782L1485 774',stroke='#a3d8ce',width=2,opacity=.4)
 for i in range(16):
  x=407+i*70;y=567-108*math.sin(i*.68)
  s+=circ(x,y,6,'#a8ffe4',opacity=.19+.7*r)
 s+=tag(436,893,'SCHEMATIC WIRING MAP','#a8f3da')+tag(1111,893,'BEHAVIOR NOT IMPLIED','#ded3f9')
 s+=line(678,884,1082,884,'#b3c8ed',2,opacity=.44*(1-r))
 return scene(world(s,s=mix(.96,1.04,q)),dark='#0e2d44',edge='#4a5073')
def b034(t,d,c):
 q=progress(t,d);s=shadow(925,861,720,108)
 for j,(k,sub,col) in enumerate([('WEIGHTS','Connection strength','#b3f2dc'),('CHEMISTRY','Signals that modulate','#f6c68b'),('LEARNING','Connections can change','#e3c2f0')]):
  a=ramp(t,.78+j*1.72,1.25+j*1.72);xx=309+j*592
  dx=round((1-a)*70)
  s+=cube(xx,458+dx,231,.31,(col,'#314758','#2a4664'),.42+.5*a)
  s+=txt(xx+20,876,k,51,col,720,opacity=a)+txt(xx+23,916,sub,26,col,450,opacity=a)
 s+=path('M178 658 C256 562 472 553 696 539 C1040 515 1415 506 1724 540 C1746 546 1736 572 1716 590 C1569 681 1203 710 747 716 C492 719 294 726 178 658Z','url(#glass)','#c7fff4',3,opacity=.39)
 s+=path('M224 677 C627 697 1269 612 1660 585',stroke='#aef7dc',width=3,opacity=.78)+tag(656,789,'STRUCTURAL MODEL • NOT A SIGNAL TRACE','#cbeed8')
 s+=path('M224 266C560 230 1301 224 1710 279',stroke='#cee9df',width=3,opacity=.42)
 return scene(world(s,dx=mix(30,-23,q)),dark='#20243e',edge='#424960',hue='#4c6a9c')
def b036(t,d,c):
 q=progress(t,d);r=ramp(t,2.08,4.35);x=380;y=610
 pts=[(x+i*41,y+math.sin(i*1.72)*mix(129,68,r)) for i in range(28)]
 s=shadow(966,839,730,126)
 s+=rect(257,760,1411,88,'url(#steel)',20,opacity=.63)
 for j,cx in enumerate((351,944,1528)):
  s+=cube(cx,656,90,.32,('#d3e2e8','#5c738e','#425375'),.9,'#8fc6d7')+shine(cx+21,621,136,135,.48,'cyan')
 wave=f'M{pts[0][0]} {pts[0][1]:.2f}'
 for i,(p1,p2) in enumerate(zip(pts,pts[1:])):
  p0=pts[max(0,i-1)];p3=pts[min(len(pts)-1,i+2)]
  u=tuple(p1[a]+(p2[a]-p0[a])/6 for a in (0,1));v=tuple(p2[a]-(p3[a]-p1[a])/6 for a in (0,1))
  wave+=f'C{u[0]:.2f} {u[1]:.2f} {v[0]:.2f} {v[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}'
 s+=path(wave,stroke='#f6d696',width=9,opacity=.87)
 s+=txt(960,278,'The map stays. The weights can change.',67,'#fff0d6',720,'middle')
 return scene(world(s,dx=mix(-34,29,q),s=mix(.96,1.036,q)),dark='#402b4e',edge='#665369',hue='#b97883')
def b042(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('neurons',3.65)-.8,c.get('neurons',3.65)+.39)
 s=shadow(978,819,770,128)+fly(mix(2.5,1.68,r),438,509,phase=q*.5,mode='solid')
 s+=path('M471 430C626 327 874 287 1052 352',stroke='#facaa9',width=3,opacity=r*.79)
 for j in range(5):s+=group(brain(1173,534,1.47,True,.61,'url(#glass)'),transform=f'translate({j*26*r:.2f} {-j*27*r:.2f})',opacity=.18+r*.12)
 for i in range(46):
  z=(i*.382+.11)%1; v=(i*.732+.2)%1;xx=937+496*z;yy=414+228*v
  s+=circ(xx,yy,2+(i%3)*1.6,'#b6fada',opacity=r*.82)
 s+=txt(1501,745,'≈140,000',79,'#fff5e3',720,'end',opacity=r)+tag(1201,784,'NEURONS','#b8f2eb')
 s+=txt(1501,884,'>50 MILLION',67,'#fae1b4',710,'end',opacity=r)+tag(1172,923,'CHEMICAL SYNAPSES','#ffc69e')
 return scene(world(s,dx=mix(21,-21,q),s=mix(.94,1.025,q)),dark='#0b263e',edge='#3c4f6c',hue='#558c96')
def b048(t,d,c):
 q=progress(t,d);s=shadow(973,809,750,128)
 for j,(k,a) in enumerate([('WALK',0.0),('GROOM',1.45),('FEED',2.96)]):
  x=408+j*554;r=ramp(t,a,a+.48);v=0.1 if j==0 else .7 if j==1 else 1.1
  s+=ell(x,715,235,77,'#6589a0',stroke='#bae5d5',stroke_width=2,opacity=.13+r*.34)+shine(x,609,312,253,r*.52,'cyan')
  if k=='WALK':
   for ii in range(3):s+=ell(x-150+ii*45,667+ii*5,12,5,'#8de1c1',opacity=r*(.19+ii*.2))
   s+=group(fly(1.43,x+mix(-68,58,q),554,q*3.4,mode='wire',pose='walk'),opacity=.14+r*.86)
  elif k=='GROOM':
   s+=group(fly(1.50,x,546,q*1.1+.7,mode='wire',pose='groom'),opacity=.14+r*.86)
   s+=path(f'M{x-112} 422Q{x-66} 340 {x-27} 393',stroke='#ffc49c',width=7,opacity=r)+path(f'M{x+100} 434Q{x+44} 336 {x+27} 394',stroke='#ffc49c',width=7,opacity=r)
   s+=shine(x,408,108,119,r*.64,'amber')
  else:
   s+=group(fly(1.60,0,0,q*.61+.2,mode='wire',pose='walk'),transform=f'translate({x-9} {544+78*r}) rotate(-42) scale(.93 .68)',opacity=.14+r*.86)
   s+=ell(x-111,648,82,18,'url(#brass)',stroke='#ffe8c7',stroke_width=2,opacity=r)+shine(x-111,631,115,90,r*.72,'amber')
   s+=path(f'M{x-71} 582 Q{x-90} 601 {x-105} 632',stroke='#ffd4a0',width=6,opacity=r)

  s+=txt(x,833,k,47,'#d7f9ef',700,'middle',2,opacity=r)
 s+=tag(126,199,'RECONSTRUCTED POSES • NOT THE ORIGINAL VIDEO','#dfbde5')
 return scene(world(s,dx=mix(16,-12,q)),dark='#1c244b',edge='#484271',hue='#8b7fa4')
def b053(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('body',d*.44)-.30,c.get('body',d*.44)+1.2)
 s=shadow(977,877,788,124)
 s+=cube(327,486,289,.49,('#a8ebb9','#316b80','#1e4763'),.82,'#aef9db')+brain(543,527,1.34,True,.63)
 s+=poly([(1181,713),(1327,651),(1693,678),(1511,784)],'#605187','#cbbaed',2)+fly(2.08,1436,542,q*3.1,mode='solid')
 s+=branch('M710 597 C857 594 904 644 987 615 C1048 594 1081 563 1190 563',r,'#fff0a8',7,'#6e5f91',.61)
 s+=shine(973,611,170,152,r*.60)+tag(346,892,'BRAIN SIMULATION','#a3eadd')+tag(1309,885,'PHYSICS MODEL','#e7c7f0')
 return scene(world(s,s=mix(.92,1.045,q)),dark='#143048',edge='#433d66',hue='#526eab')
def b054(t,d,c):
 q=progress(t,d);p=ramp(t,1.46,3.8)
 s=shadow(959,854,735,123)
 s+=cube(665,458,252,.39,('#b3e1d7','#48798a','#31637b'),.8,'#a8f0db')
 for j,k in enumerate(['WALK','TURN','GROOM','EAT']):
  y=384+j*100;a=ramp(t,.25+j*.4,.65+j*.4)
  s+=txt(437,y+9,k,44,'#e5e0f4',650,'end',2,opacity=a)+branch(f'M460 {y} Q583 {y} 665 555',a,'#aaf4de',3)
 for i in range(8):
  y=398+52*i;r=ramp(t,1.75+i*.14,2.4+i*.18)
  s+=branch(f'M1005 542 C1105 528 1168 {y} 1438 {y}',r,'#ffbfa2',3.6,'#8f81b0')
  s+=circ(1457,y,9,'#ffdcac',opacity=r*.92)
 s+=fly(1.52,1629,555,q*2,mode='wire')
 s+=tag(781,814,'BODY CONTROLLER','#b8fae3')+tag(1333,855,'COORDINATED JOINTS','#f8c7c9')
 return scene(world(s,dx=mix(17,-13,q),s=mix(1.02,.985,q)),dark='#182842',edge='#333458',hue='#6f68a6')
def b060(t,d,c):
 q=progress(t,d);r=ramp(t,.86,2.26);s=shadow(971,841,657,110)
 for i in range(3):
  y=437+i*103;s+=cube(590,y,152,.29,('#bcf7dc','#529d9b','#3a709a'),.78)
  s+=branch(f'M810 {y+65}C955 {y+65} 959 {y+31} 1122 {y+52}',r,'#fed89c',5)
 s+=rect(1185,349,246,399,'url(#glass)',40,opacity=.42)+path('M1209 377L1403 377V714L1209 714Z',stroke='#a4f6da',width=4,opacity=.62)
 s+=txt(960,241,'Chosen by hand',94,'#fff0d7',700,'middle')+tag(737,916,'LINK BETWEEN MODEL AND BODY','#d2eae3')
 s+=shine(977,562,245,219,r*.68)
 return scene(world(s,s=mix(.98,1.06,q),dy=mix(7,-14,q)),dark='#25314c',edge='#454367',hue='#786a96')
def b062(t,d,c):
 q=progress(t,d);s=shadow(969,847,747,129)
 s+=fly(2.28,486,513,q*1.6,mode='wire')+shine(505,623,311,245,.56,'cyan')
 for i,k in enumerate(['MEMORY','LEARNING','EXPERIENCE']):
  y=387+i*172;v=ramp(t,.71+i*.89,1.2+i*.89)
  s+=path(f'M909 {y-34} L1529 {y-34} L1582 {y+10} L1538 {y+112} L916 {y+130}Z','#172f49','#b7d0cf',2,opacity=.14+.46*v)
  s+=txt(949,y+44,k,49,'#f5eadd',650,opacity=v)+txt(1512,y+51,'?',62,'#ffc69b',600,'end',opacity=v)
 s+=txt(941,934,'NOT SHOWN BY THIS DEMONSTRATION',27,'#c7e9ef',600,tracking=2)
 return scene(world(s,dx=mix(16,-14,q)),dark='#122542',edge='#3e456c',hue='#587caa')

SCENES={k:v for k,v in globals().copy().items() if k.startswith('b') and k[1:].isdigit() and callable(v)}
