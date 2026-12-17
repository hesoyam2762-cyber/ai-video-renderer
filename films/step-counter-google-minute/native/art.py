from html import escape
import math
from svg_render import render,FAMILY
W,H=1920,1080
B,T,P,S,L,D,K,M='#416DBF','#00B3A0','#FDFDFD','#E9F3FC','#C0C8F9','#000D10','#10263B','#AAC5FC'
def ease(x):
 x=min(1.,max(0.,x));return x*x*(3-2*x)
def easeat(f,a,b):return ease((f-a)/max(1.,b-a))
def fmt(x):return f'{float(x):.3f}'
def path(d,c='none',n=0,fill='none',extra=''):
 return f'<path d="{d}" stroke="{c}" stroke-width="{n}" fill="{fill}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def r(x,y,w,h,fill,c='none',n=0,rx=0):return f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(max(.01,w))}" height="{fmt(max(.01,h))}" rx="{fmt(rx)}" fill="{fill}" stroke="{c}" stroke-width="{n}"/>'
def ell(x,y,rx,ry,c):return f'<ellipse cx="{fmt(x)}" cy="{fmt(y)}" rx="{fmt(rx)}" ry="{fmt(ry)}" fill="{c}"/>'
def g(s,x=0,y=0,k=1,rot=0,o=1):return f'<g opacity="{fmt(o)}" transform="translate({fmt(x)} {fmt(y)}) scale({fmt(k)}) rotate({fmt(rot)})">{s}</g>'
def tx(x,y,s,n=52,c=K,b=650,a='start'):return f'<text x="{fmt(x)}" y="{fmt(y)}" font-family="{FAMILY}" font-weight="{b}" font-size="{n}" fill="{c}" text-anchor="{a}">{escape(s)}</text>'
def capsule(x,y,w,h,col):return r(x,y,w,h,col,rx=h*.5)
def wave(x0,x1,y,amp,cycles,phase,col,w=9):
 x0,x1,y=float(x0),float(x1),float(y);n=math.ceil(cycles*12);step=(x1-x0)/n;k=math.tau*cycles/(x1-x0)
 def y0(x):return y+amp*math.sin(k*(x-x0)+phase)
 def d0(x):return amp*k*math.cos(k*(x-x0)+phase)
 d=f'M{x0:.4f},{y0(x0):.4f}'
 for i in range(n):
  a=x0+step*i;b=a+step
  d+=f' C{a+step/3:.4f},{y0(a)+d0(a)*step/3:.4f} {b-step/3:.4f},{y0(b)-d0(b)*step/3:.4f} {b:.4f},{y0(b):.4f}'
 return path(d,col,w)
defs="""<defs>
<linearGradient id="lumen" x1="0%" y1="8%" x2="90%" y2="100%"><stop stop-color="#AAC5FC"/><stop offset=".54" stop-color="#C0C8F9"/><stop offset="1" stop-color="#00B3A0"/></linearGradient>
<linearGradient id="silicon" x1="0%" y1="0%" x2="86%" y2="93%"><stop stop-color="#ffffff"/><stop offset=".34" stop-color="#f8fafe"/><stop offset=".78" stop-color="#C0C8F9"/><stop offset="1" stop-color="#8094d5"/></linearGradient>
<linearGradient id="metal" x1="0%" y1="0%" x2="86%" y2="93%"><stop stop-color="#759DCF"/><stop offset=".34" stop-color="#111e38"/><stop offset=".78" stop-color="#354876"/><stop offset="1" stop-color="#10121f"/></linearGradient>
<linearGradient id="night" x2="1" y2="1"><stop stop-color="#000D10"/><stop offset=".45" stop-color="#111833"/><stop offset="1" stop-color="#091524"/></linearGradient>
<linearGradient id="line"><stop stop-color="#A9C6FF"/><stop offset=".62" stop-color="#C0C8F9"/><stop offset="1" stop-color="#00B3A0"/></linearGradient>
<linearGradient id="scrim"><stop stop-color="#000D10" stop-opacity=".82"/><stop offset="1" stop-color="#000D10" stop-opacity=".04"/></linearGradient>
<radialGradient id="halo"><stop stop-color="#AAC5FC" stop-opacity=".9"/><stop offset=".51" stop-color="#C0C8F9" stop-opacity=".46"/><stop offset="1" stop-color="#E9F3FC" stop-opacity="0"/></radialGradient>
<radialGradient id="teal"><stop stop-color="#00B3A0" stop-opacity=".55"/><stop offset="1" stop-color="#00B3A0" stop-opacity="0"/></radialGradient>
<radialGradient id="shadow"><stop stop-color="#13284A" stop-opacity=".4"/><stop offset="1" stop-color="#13284A" stop-opacity="0"/></radialGradient>
<clipPath id="phone-face"><rect x="-179" y="-302" width="358" height="604" rx="57"/></clipPath>
</defs>"""
def svg(b):return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'+defs+b+'</svg>'
def phone(glow=1,shown=1):
 t=r(-204,-331,408,662,'url(#metal)','#8aa5dd',4,79)+r(-194,-324,388,648,'url(#silicon)','#dce9ff',2,71)
 t+=r(-179,-302,358,604,'#E8F0FE','#6088bb',2,57)+capsule(-48,-280,96,23,'#162b40')
 t+=g(ell(-37,57,293,420,'url(#halo)')+path('M-325 270 Q-15 -210 294 -442',P,17),0,0,o=glow*.44)
 t+=path('M-172 -166 V-223 Q-170 -285 -116 -286 H79',P,5)
 t+=g(wave(-131,130,44,31,2,0,B,8)+ell(15,-65,30,30,T),0,0,o=shown)
 return t
def silicon(dx):
 # Same material silhouette, both spring endpoints remain connected across motion.
 c=r(-548,-264,1096,528,'url(#metal)','#7d9cd4',5,79)+r(-489,-209,978,418,'#0e2036','#465887',4,64)
 c+=path('M-452 -148 Q-452 -180 -408 -181 H315',M,5)
 for y in [-88,87]:
  for x,a in [(-402,dx-131),(dx+131,402)]:
   c+=wave(x,a,y,24,1.35,0,'url(#line)',14)
  c+=r(-430,y-35,65,68,'url(#silicon)',rx=21)+r(367,y-35,65,68,'url(#silicon)',rx=21)
 c+=ell(dx+15,171,228,58,'url(#shadow)')+r(dx-139,-137,278,274,'url(#silicon)','#C0C8F9',5,59)
 c+=path(f'M{dx-103} -72 Q{dx-100} -106 {dx-59} -108 H{dx+70}',P,6)+ellipseRing(dx,0,45)
 return c
def ellipseRing(x,y,r0):return f'<circle cx="{x}" cy="{y}" r="{r0}" fill="none" stroke="#AAC5FC" stroke-width="8"/>'
def dark():return r(0,0,W,H,'url(#night)')+ell(1010,570,960,550,'url(#teal)')
def light():return r(0,0,W,H,P)+ell(1040,663,859,478,'url(#halo)')
def motion(tag,f,s):
 a=s['start'];b=s['end'];p=easeat(f,a,a+27);q=easeat(f,a+21,b-25);tt=(f-a)/30
 if tag=='hero':
  z=easeat(f,239,321); reveal=easeat(f,273,321)
  bg=light()
  bg+=ell(998,894,596,90,'url(#shadow)')
  bg+=g(phone(.7,.82-reveal*.73),960-160*(1-p)-118*reveal,515+38*(1-p),.87+.34*p,-17+30*p)
  w=48+235*z
  bg+=g(capsule(1165,255,w,59,T)+capsule(1293,684,w*.89,47,L),0,0,o=p)
  bg+=g(ell(1324,530,250,232,'url(#halo)')+silicon(0),1265,516,.41,13,reveal)
  bg+=g(tx(960,1001,'A motion sensor inside',55,K,650,'middle'),0,20*(1-reveal),o=reveal)
  return bg
 if tag=='chip':
  z=easeat(f,363,395);ret=easeat(f,394,435)
  dx=-118*z+46*ret
  return dark()+g(ell(960,842,596,90,'url(#shadow)')+g(silicon(dx),960,535,1.03)+g(ell(961+dx,535,88,84,'url(#teal)'),o=.46*z),o=.84+.16*p)+tx(960,958,'Suspended mass  ·  Illustration',49,S,580,'middle')
 if tag=='jolts':
  z=easeat(f,863,922);bg=dark()
  for j,(sx,sy) in enumerate([(320,730),(776,305),(1460,711)]):
   v=easeat(f,865+j*7,912+j*4);X=sx+(425+500*j-sx)*v;Y=sy+(550-sy)*v
   bg+=ell(X,Y,150,151,'url(#teal)')+capsule(X-(36+45*v),Y-36,72+90*v,72,[M,L,T][j])
  bg+=g(wave(205,1714,550,100,3.8,-tt*2.9,'url(#line)',15),o=z)
  bg+=g(tx(960,877,'One jolt is not a step.',67,S,620,'middle'),o=1-z)+g(tx(960,953,'A steady beat?',70,S,650,'middle'),o=z)
  return bg
 if tag=='filter':
  z=easeat(f,1050,1117)
  bg=light()+g(wave(181,1739,564,37,22,tt*3.1,B,7),o=.73*(1-z))
  bg+=wave(181,1739,564,154,3.25,-tt*1.35,'url(#line)',20)
  x=234+1252*z
  bg+=ell(x,564,308,300,'url(#teal)')+ell(x,564,32,32,T)
  bg+=tx(960,256,'Keep the beat.',125,K,680,'middle')+tx(960,900,'Filter out the jitter.',57,B,550,'middle')
  return bg
 if tag=='final':
  z=easeat(f,1662,1719);e=easeat(f,1719,1759);bg=light()
  bg+=g(capsule(103,340,818,381,'#DDE9FF')+capsule(1000,340,818,381,'#D9F5F1'),0,-46*e,o=1-e)
  bg+=g(wave(215,825,519,94,3,tt*.72,B,14)+wave(1110,1720,519,33,3,tt*.72,T,14),0,-46*e,o=1-e)
  bg+=g(tx(505,650,'Walk',70,K,670,'middle')+tx(1408,650,'Shuffle',70,K,670,'middle'),0,-46*e,o=1-e)
  bg+=g(tx(960,845,'Illustrative signals',37,B,550,'middle'),o=1-e)
  bg+=g(ell(1455,823,308,71,'url(#shadow)')+g(phone(.68,.65),1480,560,.83,9),o=e)
  bg+=g(tx(155,477,'Same legs.',145,K,650)+tx(159,656,'Different signal.',126,B,680)+capsule(166,742,150,22,T),0,45*(1-e),o=e)
  return bg
 raise KeyError(tag)
