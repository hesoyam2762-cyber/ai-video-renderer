from avero_svg import *

def head(x,y,scale,role='person',phase=1):
 outline='M-193 172 C-233 101 -190 40 -177 8 C-223 -67 -176 -157 -101 -183 C-19 -218 88 -177 133 -104 C151 -82 150 -49 172 -27L205 24L168 50L162 105Q151 145 87 133L68 206L150 250L203 321H-229L-182 251L-80 205L-85 154C-126 145 -173 201 -193 172Z'
 h=path(outline,'url(#flesh)' if role=='person' else 'url(#glass)','#ffe9da' if role=='person' else '#c1f9f2',3,opacity=.82 if role=='person' else .58)
 h+=path('M-144 95 C-181 36 -168 -112 -44 -144Q93 -174 124 -79M111 -40Q135 -49 152 -34M115 79Q140 94 160 76',stroke='#fff1cc' if role=='person' else '#c0fff0',width=4,opacity=.51)
 if role!='person':
  for k in range(13):
   yy=-129+22*k;xx=-136+4*k
   h+=path(f'M{xx} {yy} C{10+k*1.4} {yy-44} {62-k} {yy+24} {95+k*1.8} {yy-4}',stroke='#9cfff0',width=2.1,opacity=phase*.55)
   h+=circ(xx,yy,4,'#c7ffe6',opacity=phase*.63)
 return group(h,transform=f'translate({x} {y}) scale({scale})')
def b133(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('digital',d*.51)-.25,c.get('digital',d*.51)+1.08)
 s=shadow(966,897,776,122)+head(562,544,1.51)+head(1303,505,1.56,'model',r)
 s+=path('M965 240L1009 214L957 929L910 914Z','url(#glass)','#bbfff1',3,opacity=.40)
 s+=path('M929 895L978 375L1002 292',stroke='#cffdf7',width=3,opacity=.41)
 s+=tag(419,915,'ORIGINAL','#ffdfd2')+tag(1115,914,'DIGITAL VERSION','#a6f2df')+tag(124,159,'HYPOTHETICAL','#e6ceec')
 return scene(world(s,s=mix(.94,1.038,q)),dark='#242844',edge='#59495f',hue='#a07d8f')
def b135(t,d,c):
 q=progress(t,d);s=shadow(963,846,740,123)+head(525,546,1.36)+group(head(1319,546,1.36,'model',q),opacity=.32+.68*q)
 s+=line(963,192,963,910,'#d7fdf0',3+q*4,opacity=.6+.3*q)+shine(963,577,158,455,q*.65,'cyan')
 s+=txt(959,148,'One scan. Two versions.',57,'#fff5ea',700,'middle',2)
 return scene(world(s,dx=mix(13,-9,q)),dark='#153249',edge='#4d5367',hue='#7888a7')
def b136(t,d,c):
 q=progress(t,d);r=ramp(t,.58,3.8)
 s=shadow(964,862,759,124)+head(505,541,1.22)
 s+=poly([(982,318),(1546,282),(1692,344),(1692,735),(1506,789),(985,813)],'#25446a','#7fcbdb',3)
 s+=rect(1041,359,544,363,'#142d52',22,stroke='#94d8e5',stroke_width=2)+shine(1270,510,269,223,r*.64,'cyan')
 s+=group(head(1307,510,.75,'model',r),opacity=.58+.41*r)
 s+=path('M1052 384L1582 369L1555 455L1060 516Z','url(#glass)',opacity=.15)
 s+=tag(318,935,'BIOLOGICAL PERSON','#fbdfc8')+tag(1142,891,'DIGITAL VERSION','#a3eeda')
 return scene(world(s,dx=mix(50,-17,q),s=mix(.94,1.04,q)),dark='#102840',edge='#414d71',hue='#597aac')
def b144(t,d,c):
 q=progress(t,d);r=ramp(t,.73,d-.65);s=shadow(961,837,782,128)
 s+=cube(279,418,229,.48,('#c9e8e4','#4b7194','#384a72'),.9,'#b3eddf')
 for i in range(6):s+=rect(302,442+i*25,197,15,'#142f52',4)+circ(482,450+i*25,3+i%2,'#90efc5',opacity=.78)
 for j,(text,cx,yy) in enumerate([('PAUSE',1279,397),('EDIT',1452,563),('COPY',1279,756)]):
  p=ramp(t,.65+j*.65,1.9+j*.75)
  s+=branch(f'M646 571C774 571 963 {yy} {cx} {yy}',p,'#bef9ec',4,'#7096bc')
  s+=cube(cx,yy-67,104,.33,('#daf6e8','#5e9bb1','#636798'),.45+p*.45,'#a8ffe7')
  s+=tag(cx+155,yy+4,text,'#ffe5b9')
 s+=txt(960,198,'Who controls the copy?',76,'#fcf2df',720,'middle')
 return scene(world(s,dx=mix(26,-23,q),s=mix(.96,1.053,q)),dark='#1b294c',edge='#4b527a',hue='#6971a7')
def b146(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('advertisement',d*.35)-.46,d*.66)
 s=shadow(963,857,772,122)
 s+=poly([(219,563),(675,414),(1352,527),(910,773)],'#9a8796','#ecbfbb',2)
 s+=poly([(219,563),(219,381),(675,244),(675,414)],'#514963','#d7b6be',2)+poly([(675,414),(675,244),(1352,367),(1352,527)],'#776789','#d7bdcf',2)
 s+=rect(404,441,317,166,'url(#flesh)',27,transform='rotate(-14 404 441)',opacity=.92)+rect(468,573,242,123,'url(#warm)',21,transform='rotate(-14 468 573)')
 s+=ell(1037,611,181,64,'url(#brass)',stroke='#ffe6bc',stroke_width=3,opacity=.61)+shine(1010,545,259,192,.64)
 s+=group(rect(630,385,737,358,'#fff0c8',31,opacity=.83)+txt(994,577,'ADVERTISEMENT',72,'#452e52',730,'middle',2),transform=f'translate({mix(562,96,r):.1f} {mix(31,-35,r):.1f}) rotate(-8 980 550)',opacity=r*.88)
 s+=tag(270,917,'SPECULATIVE SCENARIO • NOT AN EXISTING FEATURE','#eed0db')
 return scene(world(s,s=mix(.94,1.03,q),dx=mix(20,-19,q)),dark='#312948',edge='#6a4e70',hue='#a47b97')
def b149(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('first',1.40)-.50,d-.62)
 b=path('M82 672 C414 671 748 681 1022 681 Q1207 680 1489 408',stroke='#8bb9dd',width=4,opacity=.42)
 for j in range(5):b+=ell(1394,510,444-j*65,209-j*32,'none',stroke='#a2a3d8',stroke_width=1.6,opacity=.44*r)
 for i in range(56):
  x=51+(i*149)%1800;y=153+(i*233)%742
  b+=circ(x,y,1.6+i%3,'#e0e8fb',opacity=(.13+(i%6)*.11)*r)
 x=mix(269,1507,r);y=mix(673,386,r)
 b+=shine(x,y,228,198,.79,'cyan')+shine(x+2,y,87,75,.72)+circ(x,y,9,'#eafcef')
 b+=tag(300,872,'THOUGHT EXPERIMENT','#d6e4f6')+tag(1337,866,'NOT A MISSION','#c3c0e8')
 return scene(world(b,s=mix(1.24,.98,q),dx=mix(20,-13,q)),dark='#111d39',edge='#2b3960',hue='#4971a7',floor=False)
def b155(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('no',1.37)-.27,c.get('no',1.37)+.44)
 s=shadow(962,878,788,129)
 s+=poly([(254,460),(1279,323),(1740,496),(680,695)],'#587ba0','#acdbdd',3,opacity=.52)
 s+=poly([(680,695),(1740,496),(1740,587),(680,797)],'#253e65','#7296a5',2,opacity=.7)
 s+=group(txt(973,638,'NOT TODAY',170,'#fff7dd',730,'middle',3),transform=f'translate(0 {mix(83,-15,r):.2f}) skewY(-5)',opacity=r)
 s+=tag(534,837,'NO DEMONSTRATED PERSONAL UPLOAD','#d6eadf')+shine(866,702,496,217,r*.46,'cyan')
 return scene(world(s,s=mix(.93,1.06,q),dx=mix(41,-27,q)),dark='#10344d',edge='#476788',hue='#739eb3')
def b157(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('keyhole',d*.47)-.36,c.get('keyhole',d*.47)+.86)
 h='M960 264 C854 264 802 335 802 417 C802 479 831 518 865 540 L800 803 H1120 L1055 540 C1089 518 1118 479 1118 417 C1118 335 1066 264 960 264Z'
 s=rect(0,0,W,H,'#151c36')+shine(968,574,596,531,.52,'cyan')
 s+='<defs><clipPath id="hole">'+path(h,'#fff')+'</clipPath></defs>'
 inner=rect(775,233,388,580,'#2c5876')+brain(958,415,.58,True,.66)+cube(902,581,93,.43,('#ceefcc','#5fa9a6','#567b99'),1)+shine(971,566,196,216,r*.50)
 s+=group(inner,clip_path='url(#hole)')+path(h,stroke='#afdce1',width=6,opacity=.85)+path('M938 225C1092 216 1196 366 1147 532',stroke='#ddfefe',width=3,opacity=.56)
 s+=txt(963,946,'A glimpse, not a way through.',69,'#fff5e0',710,'middle',opacity=r)
 return scene(world(s,s=mix(1.11,1.0,q)),dark='#141e38',edge='#353f5f')
def b161(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('button',d*.54)-.39,c.get('button',d*.54)+.35)
 s=shadow(957,830,794,123)
 s+=poly([(222,625),(822,482),(1667,566),(1129,744)],'#456083','#9de1e0',2)+poly([(1129,744),(1667,566),(1667,654),(1129,831)],'#244267','#8badb6',2)
 for j,(x,y,label0,color) in enumerate([(646,518,'KEEP','#98f5d2'),(1256,590,'DELETE','#ffc3a5')]):
  s+=shadow(x,y+100,223,105)+poly([(x-167,y-20),(x+18,y-72),(x+214,y-29),(x+23,y+34)],color,'#f8eadd',2,opacity=.66+.32*r)
  s+=poly([(x+23,y+34),(x+214,y-29),(x+214,y+21),(x+29,y+83)],'#41648a','#9db6c8',2)
  s+=txt(x+7,y-14,label0,61,'#183251',750,'middle',2,opacity=.6+.4*r)
 s+=txt(960,211,'One perfect copy. Your choice.',81,'#fff0d4',710,'middle')
 s+=tag(712,936,'THOUGHT EXPERIMENT','#c6dfeb')
 return scene(world(s,s=mix(.93,1.056,q),dx=mix(24,-22,q)),dark='#112e49',edge='#425b79',hue='#729ea5')
def b165(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('subscribe',.66)-.13,c.get('subscribe',.66)+.57)
 a0='M232 677 C475 652 650 551 816 478 C1039 384 1197 367 1458 482'
 s=shadow(975,809,765,88)+branch(a0,r,'#c8fae8',5,'#6387a7',.51)
 for x,y in [(232,677),(817,478),(1458,482)]:s+=shine(x,y,147,138,r*.5,'cyan')+circ(x,y,9,'#c9ffdc',opacity=r)
 s+=path('M1111 616L1405 622L1616 572',stroke='#f6d8bc',width=2,opacity=r*.65)
 s+=txt(1027,711,'Subscribe for the next story',49,'#fff0d3',650,opacity=r)
 return scene(world(s,dx=mix(30,-18,q),s=mix(1.02,.99,q)),dark='#162d4d',edge='#545271',hue='#8b7c9a')

SCENES={k:v for k,v in globals().copy().items() if k.startswith('b') and k[1:].isdigit() and callable(v)}
