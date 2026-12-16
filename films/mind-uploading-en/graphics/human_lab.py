from avero_svg import *

def b069(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('millimeter',1.8)-.25,c.get('millimeter',1.8)+.39);s=shadow(975,809,778,132)
 s+=poly([(131,710),(1144,566),(1830,710),(808,913)],'#956e70','#efb7a3',2)+poly([(808,913),(1830,710),(1830,767),(809,960)],'#54405b','#bc8c87',1.8)
 s+=shadow(749,732,274,105)+cube(630,551-mix(33,0,r),159,.56,('#fff3b7','#c68d83','#9d6996'),.96,'#fff2d6')
 s+=shadow(1277,706,304,116)+group(path('M-246 27C-245 -39 -171 -58 -69 -53 C64 -56 168 -29 232 7 C273 51 203 89 109 88 C-30 98 -146 91 -246 27Z','url(#warm)','#fff1d2',3)+path('M-207 9C-84 -39 109 -26 204 15',stroke='#ffffff',width=4,opacity=.56),transform='translate(1255 615) rotate(-17)')
 s+=txt(693,296,'1 mm³',108,'#fff2dc',700,'middle',opacity=r)+tag(1162,823,'GRAIN OF RICE','#ffdbb3')
 return scene(world(s,s=mix(.96,1.04,q),dx=mix(28,-18,q)),dark='#442c47',edge='#76525e',hue='#d4947f')
def b072(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('slices',1.48)-.5,c.get('slices',1.48)+1.85);collapse=.42*ramp(t,d-2.0,d-.45);z=max(0,r-collapse)
 s=shadow(954,835,777,113)
 for j in range(31,-1,-1):
  xx=530+j*mix(7,24,z);yy=657-j*mix(2,9,z)
  s+=poly([(xx,yy),(xx+247,yy-67),(xx+449,yy-20),(xx+209,yy+58)],('#94e6d0' if j in (0,15,31) else '#64a2af'),'#9de2d1',1.4,opacity=.26+j*.011)
  if j%4==0:s+=path(f'M{xx+35} {yy}L{xx+226} {yy-55}',stroke='#dafbe5',width=2,opacity=.44)
 s+=shine(923,403,605,286,z*.6,'cyan')
 s+=txt(960,218,'>5,000 SLICES',104,'#fffaf0',710,'middle',opacity=r)+tag(725,275,'ONE TINY TISSUE SAMPLE','#c5f1e4')
 return scene(world(s,dx=mix(27,-29,q),s=mix(.97,1.02,q)),dark='#14344b',edge='#265777',hue='#458f90')
def b074(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('thousand',3.3)-.45,c.get('thousand',3.3)+.45);s=shadow(960,853,790,121)
 for j in range(3,-1,-1):
  y=533-j*60;s+=poly([(257+j*40,y),(1164+j*62,y-81),(1759+j*12,y+54),(798+j*44,y+149)],'#343f81','#8cdce0',2,opacity=.42)
 for i in range(64):
  dx=(i*127)%1071;dy=(i*83)%254;xx=438+dx;yy=458+dy
  s+=ell(xx,yy,7+(i%5),5+(i%4),('#fecc9f' if i%7==0 else '#81f3da'),opacity=.19+.6*ramp(t,i*.015,i*.015+.8))
 s+=txt(962,264,'≈57,000 CELLS',95,'#fff4e9',710,'middle',opacity=r)+tag(703,311,'IN THE SAMPLED FRAGMENT','#c2e2e8')
 return scene(world(s,dx=mix(-34,29,q),s=mix(.94,1.035,q)),dark='#222d53',edge='#34587b',hue='#68a4bd')
def b076(t,d,c):
 q=progress(t,d);r=ramp(t,.30,2.38)
 s=shadow(954,821,711,135)+cube(203,442,264,.33,('#c6d9cd','#8cc3bb','#45778a'),.58,'#b3f4db')
 s+=path('M297 604 C378 455 569 500 652 611 C757 754 914 769 1026 628 S1241 439 1402 528 S1572 623 1702 473',stroke='#331d49',width=27,opacity=.51)
 s+=branch('M297 604 C378 455 569 500 652 611 C757 754 914 769 1026 628 S1241 439 1402 528 S1572 623 1702 473',r,'#ffb88f',14,'#bb8195',.57)
 for i in range(14):s+=line(642+72*i,842,642+72*i,820-(i%3)*7,'#aadcd8',2,opacity=.65)
 s+=line(642,842,1578,842,'#aadcd8',2,opacity=.65)
 s+=txt(1327,304,'≈230 mm',104,'#fff0d7',705,'middle',opacity=r)+tag(1024,352,'TOTAL BLOOD-VESSEL LENGTH','#f5d2a7')
 return scene(world(s,dx=mix(32,-19,q)),dark='#2c2947',edge='#624d6a',hue='#ad768c')
def b078(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('petabytes',2.2)-.25,c.get('petabytes',2.2)+.55)
 s=shadow(963,897,709,89)
 for j in range(6,-1,-1):
  s+=cube(327+j*98,567-j*42,129,.64,('#c3f4d2','#45958e','#335d74'),.17+j*.095)
 s+=shine(1098,580,511,296,r*.72,'cyan')
 s+=txt(1411,588,'1.4 PB',152,'#fff2d3',750,'end',8,opacity=r)+txt(1391,663,'≈ 1.4 million GB of raw data',46,'#c2fff3',510,'end',opacity=r)
 s+=tag(221,224,'FROM ONE SAMPLED CUBIC MILLIMETER','#dce9e9')
 return scene(world(s,s=mix(.96,1.065,q)),dark='#11294b',edge='#336078')
def b080(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('million',2.65)-.3,c.get('million',2.65)+1.1);z=ramp(t,c.get('zettabytes',6.9)-.5,c.get('zettabytes',6.9)+.6)
 s=shadow(951,876,761,106)
 n=9
 for j in range(n-1,-1,-1):
  for i in range(n):
   op=.13+.63*ramp(r,(i+j)/22,(i+j)/22+.27)
   s+=cube(197+i*109+j*50,345+j*57,59,.46,('#abebdd','#36597c','#75649c'),op,'#a2dbdb')
 s+=cube(460,583,170,.43,('#e4dfb2','#8abaad','#6178a4'),1,'#e1ffe9')
 s+=txt(1248,531,'≈1.4 ZB',104,'#fcf3dc',715,opacity=z)+txt(1285,614,'A million similar chunks',34,'#cbdcf1',500,opacity=z)+txt(1285,663,'at the same raw data rate.',34,'#cbdcf1',500,opacity=z)
 s+=txt(1248,752,'HYPOTHETICAL RAW-DATA',38,'#f5daba',690)+txt(1248,804,'EXTRAPOLATION',40,'#f5daba',690)
 return scene(world(s,s=mix(.94,1.005,q),dx=mix(35,-27,q)),dark='#152840',edge='#40476f',hue='#5d7eaf')
def b087(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('cord',2.5)-.33,c.get('cord',2.5)+.78)
 s=shadow(981,837,746,135)+fly(2.48,583,538,q*.32,mode='wire')+shine(613,440,209,166,.55,'cyan')
 s+=brain(1155,432,1.07,True,.67)
 curve='M1155 489 C1146 568 1134 622 1192 661 C1228 685 1237 718 1198 765'
 s+=branch(curve,r,'#c4f9d5',18,'#8bd4a8',.34)+shine(1172,635,129,160,r*.66,'cyan')
 s+=tag(1341,456,'BRAIN','#aedbcf')+tag(1280,659,'NERVE CORD','#bdfde5')+txt(1772,847,'>160,000 NEURONS',66,'#fdf2d8',710,'end',opacity=r)
 return scene(world(s,dx=mix(22,-18,q)),dark='#0f3247',edge='#355064',hue='#679498')
MOUSE='M-275 61C-227 -13 -151 -42 -81 -13 C-69 -94 -27 -131 36 -118C90 -119 120 -55 125 -12 C172 -15 200 11 216 36L274 75C247 99 180 104 96 114C25 137 -77 128 -131 113 C-216 115 -267 100 -275 61Z'
def b089(t,d,c):
 q=progress(t,d);r=ramp(t,.36,2.8)
 s=shadow(974,819,778,122)
 s+=group(path(MOUSE,'url(#flesh)','#ead6de',3)+ell(62,-81,45,58,'#ffc9c8',opacity=.67)+circ(184,40,9,'#243954')+path('M-257 77C-356 142 -465 56 -470 -9',stroke='#ffa7a0',width=7),transform='translate(769 576) scale(1.46)')
 s+=cube(918+r*228,454-r*91,111,.34,('#a8f4dc','#437d98','#6d69a2'),.87,'#d7fdea')+line(967,500,1186,410,'#91ece2',2,opacity=r)+shine(1207,413,259,173,r*.57,'cyan')
 s+=txt(1707,711,'≈0.5 BILLION',80,'#fef4e6',710,'end',opacity=r)+txt(1707,770,'CONNECTIONS IN THIS SAMPLE',48,'#d9f6ec',680,'end',1)
 return scene(world(s,s=mix(.96,1.024,q)),dark='#252a4c',edge='#526082',hue='#8999b9')
def b090(t,d,c):
 q=progress(t,d);r=ramp(t,c.get('thousand',2.83)-.35,c.get('thousand',2.83)+1.15)
 s=shadow(965,834,752,111)
 s+=poly([(269,679),(880,663),(1084,729),(424,784)],'#527aa2','#acd9d8',2)+poly([(1009,663),(1536,607),(1763,686),(1202,763)],'#585486','#dfc3f0',2)
 s+=brain(597,601,.32,False)+brain(1371,519,1.16*r+.33,False,0,'url(#warm)')
 s+=tag(356,843,'MOUSE • REFERENCE','#cbf5e1')+tag(1167,814,'HUMAN • APPROXIMATE','#e8cceb')
 s+=txt(968,258,'≈1,000×',98,'#fff0cf',710,'middle',5,opacity=r)+txt(968,312,'AS MANY NEURONS',27,'#f2dfce',640,'middle',3,opacity=r)
 return scene(world(s,dx=mix(20,-19,q)),dark='#263253',edge='#545c83',hue='#8a8cae')
def b093(t,d,c):
 q=progress(t,d);s=shadow(948,847,803,122)
 for j,(label0,col) in enumerate([('SCAN','#abf9df'),('PROOFREAD','#f4cf90'),('COMPUTE','#cdbbff')]):
  x=305+j*588; r=ramp(t,.46+j*.78,1.56+j*.79);y=550+35*math.sin(j)
  s+=cube(x+r*(47 if j!=1 else -50),y-92*r,199,.36,(col,'#436581','#294d67'),.89,col)
  s+=tag(x+12,y+310,label0,col)
  s+=shine(x+154,y-12,211,198,r*.37,'cyan')
 s+=path('M575 612Q659 603 733 612 M1191 612Q1258 603 1334 623',stroke='#fbccc6',width=3,opacity=.46)
 s+=txt(960,237,'A map still leaves a question.',70,'#fff2de',710,'middle')+txt(960,782,'?',119,'#ffc9b8',660,'middle')
 return scene(world(s,dx=mix(42,-30,q),s=mix(.95,1.05,q)),dark='#122844',edge='#3c466e',hue='#535e9b')

SCENES={k:v for k,v in globals().copy().items() if k.startswith('b') and k[1:].isdigit() and callable(v)}
