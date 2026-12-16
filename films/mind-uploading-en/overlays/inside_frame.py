"""Artwork for the separate full-episode within-shot graphics layer."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'graphics'))
from avero_svg import *

def frame(s,more=''):
 return '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080"><defs>'+halo('ochre','#ffd787',.36)+halo('aqua','#94fff2',.31)+more+'</defs>'+s+'</svg>'
def br(x,y,w,h,c='#f5cb91',p=1):
 a=min(39,w/3,h/3)
 d=f'M{x} {y+a}L{x} {y}h{a}M{x+w-a} {y}h{a}v{a}M{x+w} {y+h-a}v{a}h{-a}M{x+a} {y+h}h{-a}v{-a}'
 return path(d,stroke=c,width=3.0,opacity=p)
def captions(x,y,word,p=1,color='#f7f6e8',size=36):
 return txt(x+2,y+3,word,size,'#0e293d',680,opacity=p*.71)+txt(x,y,word,size,color,680,opacity=p)
def ink(x,y,word,p=1,color='#102842',size=36):
 return txt(x,y,word,size,'#faf9e3',720,opacity=p*.49,stroke='#fff8e4',stroke_width=5,stroke_linejoin='round')+txt(x,y,word,size,color,720,opacity=p)
def local_ink_shade(x,y,w,h,opacity=1):
 return path(f'M{x-16} {y}Q{x+w*.52} {y-18} {x+w+12} {y+1}l-28 {h}Q{x+w*.51} {y+h+14} {x} {y+h}Z','#102842',opacity=.80*opacity)
def faint_mark(x,y,p=1,c='#b6fae5'):
 return circ(x,y,12,'none',stroke=c,stroke_width=2.4,opacity=p)+circ(x,y,3.8,c,opacity=p)
def over(t,a,b,d,fade=.25):
 return ramp(t,a,a+b)*(1-ramp(t,max(a+b,d-fade),d))

def b001(t,d,q):
 p=over(t,.06,.22,d);guide=over(t,q-.13,.42,d)
 pts=[(0,1480,430),(1.6,1525,492),(2.6,1330,486),(3.4,1126,474),(4.1,1297,511),(5.5,1244,541),(6.3,1240,569)]
 x,y=pts[-1][1:]
 for (a0,x0,y0),(b0,x1,y1) in zip(pts,pts[1:]):
  if a0<=t<=b0:
   h=clamp((t-a0)/(b0-a0)); x,y=mix(x0,x1,h),mix(y0,y1,h);break
 g=1-ramp(t,4.52,4.65)+ramp(t,5.25,5.39);g=clamp(g)*guide
 s=group(faint_mark(x,y,g)+path(f'M{x} {y}q24 -55 165 -68',stroke='#caffd8',width=2.2,opacity=g)+ink(x+174,y-68,'LAB FREEZER',g,size=32),opacity=.94)
 s+=path('M129 902L129 1004',stroke='#b9eedc',width=3,opacity=p)+captions(151,950,'ILLUSTRATION',p,size=33)+captions(151,992,'U.S. Army / DVIDS',p,size=27)
 return frame(s)

def b007(t,d,q):
 p=over(t,max(.08,q-.05),.39,d,fade=.15)
 s=path('M575 506 C712 506 906 501 1111 502 L1116 516 C909 519 711 523 574 522Z','#7e61e0',opacity=p*.34)
 s+=line(578,523,1112,516,'#533f86',2.4,opacity=p*.82)
 return frame(s)

def b019(t,d,q):
 p=over(t,max(.22,q+.2),.48,d)
 s=br(815,453,248,172,'#b3ffde',p)+path('M1044 451Q1139 349 1236 343',stroke='#b8ffdf',width=3,opacity=p)
 s+=shine(931,542,164,103,p*.58,'aqua')+local_ink_shade(1238,298,558,134,p)+captions(1260,351,'Local tissue detail',p,size=50)
 s+=captions(1259,406,'H01 • electron microscopy',p*.96,size=34)
 return frame(s)

def b045(t,d,q):
 p=over(t,max(.10,q),.32,d)
 s=path('M146 222C253 216 353 217 474 215',stroke='#ffd197',width=4,opacity=p)+ell(372,221,264,27,'url(#ochre)',opacity=.65*p)
 return frame(s)

def b057(t,d,q):
 a=over(t,max(.08,q),.35,d,fade=.25)*(1-ramp(t,1.26,2.14));b=over(t,max(q+.32,.53),.53,d)
 ax=mix(640,603,ramp(t,.1,2.30));ay=mix(501,494,ramp(t,.2,2.60))
 vx=mix(811,757,ramp(t,.4,3.0));vy=mix(203,196,ramp(t,.4,3.0))
 s=ell(ax,ay,133,103,'url(#ochre)',opacity=a*.87)+faint_mark(ax+25,ay-29,a,'#ffd9a1')
 s+=captions(246,690,'HAND TURNS',a,'#ffe2b7',34)+path(f'M486 654Q513 588 {ax} {ay}',stroke='#f6d5aa',width=2.6,opacity=a)
 s+=path(f'M{vx} {vy+97} Q{vx+18} {vy-4} {vx+95} {vy-73}',stroke='#a3ffe2',width=6.5,opacity=b*.86)
 s+=ell(vx+76,vy+8,137,124,'url(#aqua)',opacity=b*.55)+path(f'M{vx+97} {vy-73}Q{vx+142} {vy-32} {vx+192} {vy-42}',stroke='#b5ffe5',width=2.5,opacity=b)
 s+=captions(vx+206,vy-37,'WHEEL FOLLOWS',b,'#cbfff0',34)
 return frame(s)

def b068(t,d,q):
 p0=over(t,.16,.47,d,fade=.22);p1=over(t,max(q,.30),.73,d)
 s=br(984,483,125,99,'#abffe1',p0)+faint_mark(1044,526,p0,'#b7ffe6')
 s+=path('M1044 526Q1138 677 1422 746',stroke='#bff7db',width=2.2,opacity=p1)
 s+=br(308,205,1272,666,'#c7dabd',p1*.73)+ink(1251,814,'Full tissue slice',p1,size=49)
 s+=ink(1251,872,'H01 • scale revealed',p1*.94,size=30)
 return frame(s)

def b073(t,d,q):
 p=over(t,max(.22,q-.15),.53,d)
 # The local reconstruction sits beside an actual traced micrograph landmark, not invented on top of it.
 s=br(901,412,272,236,'#c8ffec',p)+path('M1162 479L1218 417',stroke='#b3ffe2',width=2.7,opacity=p)
 for j in range(7,-1,-1):
  a=ramp(t,q+j*.076,q+j*.076+.47)
  x=1218+j*25*a;y=484-j*24*a
  s+=poly([(x,y),(x+307,y-80),(x+405,y-21),(x+112,y+78)],'#246970','#b0ebe4',2,opacity=p*(.13+.56*a))
  if j%2==0:s+=path(f'M{x+25} {y+5}Q{x+165} {y-23} {x+297} {y-37}',stroke='#ffe6aa',width=2,opacity=p*.74*a)
 s+=local_ink_shade(1138,659,708,161,p)+captions(1164,729,'RECONSTRUCTION',p,size=57)+captions(1164,788,'Sections aligned into a volume',p*.98,size=38)
 return frame(s)

def b079(t,d,q):
 p=over(t,max(.14,q-.26),.45,d);num=over(t,max(.8,q+.81),.48,d,fade=.14)
 s=br(692,474,146,136,'#ddffef',p)+path('M839 526Q1012 467 1089 427',stroke='#a9ffe1',width=3,opacity=p)
 for j in range(3):
  op=p*ramp(t,q+j*.22,q+j*.22+.48);start=1109+j*244
  for i in range(100):
   x=start+(i%10)*17;y=326+(i//10)*17
   color='#bb5d18' if i==0 else '#0c3851'
   s+=rect(x,y,11.5,11.5,color,2,opacity=op*(.98 if i==0 else .68))
  s+=ink(start,555,'×100' if j>0 else '100',op*.94,size=31)
 s+=ink(1084,654,'≈1 IN A MILLION',num,'#1b3851',65)
 s+=ink(1087,708,'By volume • scale illustration',num*.98,size=33)
 return frame(s)

def b109(t,d,q):
 p=over(t,max(.18,q),.42,d)
 s=path('M483 465Q561 375 683 346',stroke='#acefd4',width=3,opacity=p)+faint_mark(683,346,p)
 s+=captions(89,495,'2018 reporting',p,size=39)+captions(89,549,'MIT Technology Review',p*.89,size=28)
 return frame(s)

def b116(t,d,q):
 p=over(t,max(.15,q-.10),.54,d);sweep=ramp(t,q-.13,q+1.00)
 x=681+568*sweep
 # Compare this exact view with itself annotated. No implication of two animals or of a before/after study.
 s=br(817,425,235,188,'#e5e3a8',p*sweep)+path(f'M{x:.1f} 325L{x:.1f} 812',stroke='#d0ffe1',width=2,opacity=p*.71*(1-.48*sweep))
 s+=path('M1001 590Q1129 671 1333 637',stroke='#d0ffe1',width=2.7,opacity=p*sweep)
 s+=captions(1287,654,'Stained detail',p*sweep,size=43)+captions(1287,710,'Same image, same scale',p*sweep*.91,size=32)
 s+=captions(1287,759,'Not the Nectome experiment',p*sweep*.92,size=31)
 return frame(s)

def b134(t,d,q):
 p=over(t,max(.12,q),.53,d)
 s=path('M695 363L920 330L1021 550L800 592Z',stroke='#f9e7bc',width=1.5,opacity=p*.57)
 s+=path('M694 410 Q800 365 945 407 L933 436 Q806 390 715 441Z','#ffe8cb',opacity=p*.11)
 return frame(s)

def b143(t,d,q):
 p=over(t,max(.12,q-.30),.34,d,fade=.10)
 dx=mix(-14,17,clamp(t/d))
 defs=f'<mask id="rack"><rect width="1920" height="1080" fill="#fff"/><path d="M653 272L709 268L730 779L668 770Z M1080 237L1122 232L1127 789L1086 788Z" fill="#000"/></mask>'
 reveal=ramp(t,q+.18,q+.50)
 s=group(captions(365+dx,483,'WHO OWNS THE SERVER?',p*(1-reveal),'#caffee',64),transform='skewY(-7)',mask='url(#rack)')
 s+=captions(406+dx,877,'WHO OWNS THE SERVER?',p*reveal,'#dbfff4',54)
 return frame(s,defs)

RENDERERS={k:v for k,v in globals().copy().items() if k.startswith('b') and k[1:].isdigit() and callable(v)}

def optics(k,t,d,cue):
 """Base-picture optical reframing, not a cut; the anchor stays fixed in b068."""
 if k=='b068':
  z=mix(2.07,1.0,ramp(t,max(.14,cue-.42),max(.55,cue+1.11)))
  return {'scale':z,'pivot':[1044,526]}
 if k=='b109':
  return {'scale':1.0,'pivot':[960,540],'contain_original':True}
 if k=='b134':
  z=mix(1.0,1.037,ramp(t,.25,d-.15))
  return {'scale':z,'pivot':[813,487],'front_patch':[674,319,1030,605],'front_shift':[10*ramp(t,.2,d*.74),-6*ramp(t,.2,d*.74)]}
 return {'scale':1.0,'pivot':[960,540]}
