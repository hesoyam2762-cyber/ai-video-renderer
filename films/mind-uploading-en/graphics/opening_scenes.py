from avero_svg import *

def b003(t,d,c):
 q=progress(t,d);open_=ramp(t,c.get('quarter',1.18)-.2,c.get('quarter',1.18)+.42);off=ramp(t,c.get('demonstrated',4.4)-.2,c.get('demonstrated',4.4)+.43)
 s=shadow(913,852,665,92)+cube(435,414,353,.44,('#72a8ad','#335b75','#32527d'),.49,'#b3eddf')
 s+=poly([(440,748),(934,748),(1065,668),(1065,708),(941,797),(440,797)],'#142b4f','#586f98')
 s+=shine(693,420,360,240,open_*.73)+path('M453 422L600 286H932L792 422V757',stroke='#c0f7e9',width=3,opacity=.59)
 s+=path('M455 750L786 750L924 619M826 705L955 583',stroke='#7bbfc5',width=1.5,opacity=.55)
 register=group(rect(445,475,620,202,'url(#brass)',36,stroke='#fff0bb',stroke_width=2)+rect(470,499,565,154,'#472e2c',23,opacity=.3)+txt(497,596,'$250,000',88,'#fff4cf',700)+tag(503,636,'LISTED PRICE','#fff0d6'),transform=f'translate(0 {mix(103,-48,open_):.1f})',opacity=open_)
 s+=register
 s+=poly([(1088,403),(1482,379),(1586,435),(1586,637),(1482,692),(1090,719)],'#304f69','#6eb1c8',2)
 s+=path('M1108 421L1478 399L1559 447V614L1465 667L1109 690Z','#09192d','#9ec1d2',2)
 s+=path('M1115 432 L1469 411 L1549 456 L1531 461 L1121 485Z','#b1e3eb',opacity=.11*(1-off))
 s+=shine(1382,550,255,140,(1-off)*.53,'cyan')
 s+=path('M1177 555 C1255 553 1304 550 1389 548 S1479 543 1510 541',stroke='#aaf5cd',width=3,opacity=(1-off)*.75)
 s+=tag(1129,754,'NO DEMONSTRATED REVIVAL','#b6c4df')
 return scene(world(s,dx=mix(23,-22,q),s=mix(.96,1.04,q)),dark='#0d2243',edge='#243957',hue='#4c6a93')

def b008(t,d,c):
 q=progress(t,d);show=ramp(t,.4,1.3);fade=ramp(t,c.get('uploaded',d-.7)-.38,c.get('uploaded',d-.7)+.4)
 s=shadow(954,850,729,120)
 s+=path('M161 681C364 608 709 600 979 625C1239 650 1493 636 1772 536L1763 740C1423 834 1194 876 912 836C669 799 429 793 145 865Z','#24415b','#6f969f',1.6,opacity=.7)
 s+=path('M966 223C924 376 1001 537 975 687C962 766 905 836 938 905L1037 869C997 804 1053 732 1067 663C1092 509 1005 368 1062 209Z','url(#glass)','#b9ffef',2,opacity=.36)
 s+=path('M990 244Q960 378 1018 522T987 864',stroke='#bbfff8',width=4,opacity=.64)
 s+=shine(641,618,350,240,.42)+shine(1307,570,355,227,.47,'cyan')
 s+=fly(2.07,590+q*75,544,phase=q*3,mode='solid')+fly(2.14,1364-q*44,502,phase=q*3.5+.45,mode='wire')
 s+=tag(345,861,'LIVING ANIMAL','#f6d5bd')+tag(1224,795,'SIMULATION','#9afbe4')
 s+=txt(960,199,'“UPLOADED”',73,'#fef4ef',700,'middle',8,opacity=1-.6*fade)+line(677,216,1242,216,'#ffc586',3,opacity=.42*fade)
 return scene(world(s,dx=mix(-14,16,q),s=mix(.99,1.022,q)),dark='#102a41',edge='#294961')

def b009(t,d,c):
 q=progress(t,d);out=ramp(t,.55,3.8);x=mix(904,727,out);y=mix(541,512,out)
 outline=group(path('M-196 198L-183 124Q-216 78 -218 12 C-238 -145 -102 -215 25 -207C160 -204 214 -123 206 -39L256 36L214 54L209 93Q201 121 152 125L127 209',stroke='#a4d5e0',width=4,opacity=.39),transform=f'translate({x} {y}) scale({mix(1.95,1.15,out):.3f})')
 net=outline+brain(x,y,mix(2.44,1.44,out),True,.78)
 top=group(rect(410,264,787,544,'#131d40',31,stroke='#a4c4e3',stroke_width=4)+rect(426,282,756,509,'#172a49',20)+path('M425 296L1159 282V435L448 510Z','url(#glass)',opacity=.17)+cube(686,815,100,.42,('#a8d1df','#607793','#324b6b'),.7),opacity=out)
 stem=path('M1083 545C1152 545 1216 547 1252 547 C1368 553 1339 372 1500 364M1252 547C1360 541 1348 746 1535 759',stroke='#9ef9de',width=4,opacity=out*.68)
 z=shadow(761,888,563,91)+top+net+stem
 z+=shine(1492,366,199,122,out*.56,'cyan')+shine(1530,764,182,132,out*.46,'cyan')
 z+=txt(1501,395,'?',110,'#ace9e2',500,'middle',opacity=out)+txt(1527,793,'?',110,'#e1c4f4',500,'middle',opacity=out)+tag(496,918,'HYPOTHETICAL • NOT A METHOD','#b8c2e6')
 return scene(world(z,dx=mix(18,-12,q)),dark='#122240',edge='#353660',hue='#63529c')

def b014(t,d,c):
 q=progress(t,d);p=ramp(t,c.get('twenty',1.5)-.16,c.get('twenty',1.5)+.46)
 s=shadow(912,810,710,112)
 s+=poly([(177,758),(1348,730),(1756,815),(575,926)],'#b99387','#efcfad',3)+poly([(575,926),(1756,815),(1756,861),(580,974)],'#63536c','#9c7480',1.5)
 s+=cube(425,708,197,.45,('#f4d0b1','#927b92','#7a657b'),.96,'#fedbc2')+brain(656,557,1.37,False,0,'url(#warm)')
 s+=path('M454 509Q597 435 772 490 L785 657Q657 703 489 655Z','url(#glass)',opacity=.16)
 s+=shine(1231,610,337,280,p*.96)+shine(752,688,250,101,p*.58)
 s+=path('M1223 732C1190 687 1165 637 1177 593C1188 543 1264 532 1291 590C1305 621 1281 685 1260 729Z','url(#warm)','#ffead4',3,opacity=.43+p*.34)
 s+=path('M1209 648 Q1226 612 1242 645 Q1258 609 1271 648M1209 648L1225 721 M1271 648L1253 724',stroke='#fbe2a1',width=5,opacity=.30+p*.7)
 s+=rect(1209,725,60,55,'url(#steel)',10)+line(1214,748,1264,748,'#859da5',2)
 s+=txt(1265,323,'≈20 W',106,'#fff3d4',710,'middle',opacity=p)+tag(1136,363,'POWER USE','#ffdba8')
 return scene(world(s,dx=mix(29,-29,q),s=mix(.97,1.018,q)),dark='#302a48',edge='#624d68',hue='#b2796b')

def b018(t,d,c):
 q=progress(t,d);p=ramp(t,c.get('billion',2.45)-.40,c.get('billion',2.45)+.30)
 s=shadow(909,812,665,145)
 for j in range(5,-1,-1):
  z=group(path('M294 664 C471 404 864 279 1194 316 C1411 338 1542 409 1481 549 C1367 788 830 934 527 859Z','url(#ink)','#7fd9df',1.4,opacity=.22-j*.021),transform=f'translate({j*19} {-j*18})')
  s+=z
 for i in range(21):
  xx=394+i*47; yy=664-math.sin(i*.18)*245+math.sin(i*1.7)*44
  z=ramp(t,i*.064,i*.064+.65)
  bend=math.sin(i*.9)*94
  s+=branch(f'M{xx} {yy} C{xx-29} {yy-103} {xx+bend:.1f} {yy-84} {xx+54} {yy-133}',z,'#7cf7e1',2.2,lineop=.34)
  s+=branch(f'M{xx} {yy} Q{xx+97} {yy+24} {xx+102} {yy+59}',z,'#bd9bfa',2.4,lineop=.29)
  s+=shine(xx,yy,37,32,z*.55,'cyan')+circ(xx,yy,3+3*z,'#c7ffdf',opacity=z)
 s+=txt(1194,245,'≈86 BILLION',90,'#defafa',700,'middle',opacity=p)+tag(969,288,'NEURONS • ESTIMATE','#abf4db')
 return scene(world(s,dx=mix(56,-29,q),dy=mix(14,-17,q),s=mix(.94,1.05,q)),dark='#112138',edge='#2c3f64',hue='#5570b0')

SCENES={k:v for k,v in globals().copy().items() if k.startswith('b') and k[1:].isdigit() and callable(v)}
