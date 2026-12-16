"""Frame-evaluated, smooth-vector 2.5D scene staging for the AVERO mind film."""
import math,html,re
W,H=1920,1080
def clamp(x): return max(0.0,min(1.0,x))
def ease(x): x=clamp(x); return x*x*(3-2*x)
def ramp(t,a,b):return ease((t-a)/max(.001,b-a))
def mix(a,b,x):return a+(b-a)*x
def esc(s): return html.escape(str(s))
def a(**kw):
 return ' '.join(f'{k.replace("_","-")}="{esc(round(v,4) if type(v) is float else v)}"' for k,v in kw.items() if v is not None)
def el(tag,**attrs):return '<'+tag+' '+a(**attrs)+'/>'
def group(content,**at):return '<g '+a(**at)+'>'+content+'</g>'
def rect(x,y,w,h,fill='#fff',r=0,**at):return el('rect',x=x,y=y,width=w,height=h,fill=fill,rx=r,**at)
def circ(x,y,r,fill='#fff',**at):return el('circle',cx=x,cy=y,r=r,fill=fill,**at)
def ell(x,y,rx,ry,fill='#fff',**at):return el('ellipse',cx=x,cy=y,rx=rx,ry=ry,fill=fill,**at)
def path(d,fill='none',stroke=None,width=None,**at): return el('path',d=d,fill=fill,stroke=stroke,stroke_width=width,stroke_linecap='round',stroke_linejoin='round',**at)
def line(x,y,x2,y2,c,w=2,**at):return path(f'M{x:.3f} {y:.3f}L{x2:.3f} {y2:.3f}',stroke=c,width=w,**at)
def txt(x,y,s,size=45,fill='#fdf7ed',weight=500,anchor='start',tracking=0,**at):
 return '<text '+a(x=x,y=y,fill=fill,font_family='DejaVu Sans',font_size=size,font_weight=weight,text_anchor=anchor,letter_spacing=tracking,**at)+'>'+esc(s)+'</text>'
def poly(points,color,stroke=None,width=1,**at):
 return el('polygon',points=' '.join(f'{x:.2f},{y:.2f}' for x,y in points),fill=color,stroke=stroke,stroke_width=width,**at)
def grad(i,c1,c2,start=(0,0),end=(1,1)):
 return f'<linearGradient id="{i}" x1="{start[0]*100}%" y1="{start[1]*100}%" x2="{end[0]*100}%" y2="{end[1]*100}%"><stop stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>'
def halo(i,c,o=.42):
 return f'<radialGradient id="{i}"><stop stop-color="{c}" stop-opacity="{o}"/><stop offset=".35" stop-color="{c}" stop-opacity="{o*.38}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
def shine(x,y,rx,ry,op=1,which='amber'):
 return ell(x,y,rx,ry,'url(#'+which+')',opacity=op)
def tag(x,y,s,fill='#9be9df'):
 return txt(x,y,s,28,fill,600,tracking=1.8)
def world(content,dx=0,dy=0,s=1):
 return group(content,transform=f'translate({960+dx:.3f} {540+dy:.3f}) scale({s:.5f}) translate(-960 -540)')
def scene(content,dark='#102842',edge='#253758',hue='#4c6281',floor=True):
 defs=grad('bg',dark,edge)+grad('glass','#8fe3d9','#3a709a')+grad('steel','#b3dcdf','#36516a')+grad('brass','#fff4ba','#b56d38')+grad('flesh','#ffe9dc','#cc827e')+grad('ink','#5ebcdf','#22446c')+grad('warm','#fff6e2','#e1b8a2')+halo('amber','#ffd48a')+halo('cyan','#73f7d8')+halo('shadow','#060e21',.65)+halo('stage',hue,.33)
 b=rect(0,0,W,H,'url(#bg)')+ell(1100,430,1190,810,'url(#stage)')
 if floor:
  b+=path('M0 766 C420 709 1490 707 1920 770 V1080 H0Z','#0a182f',opacity=.19)
 return '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080"><defs>'+defs+'</defs>'+b+content+'</svg>'
def cube(x,y,s=100,depth=.34,colors=('#8de1dd','#426b9b','#6d50a0'),alpha=1,edge='#d8fff6'):
 q=s*depth
 A=(x,y);B=(x+s,y);C=(x+s,y+s);D=(x,y+s);E=(x+q,y-q);F=(x+s+q,y-q);G=(x+s+q,y+s-q)
 return group(poly([A,E,F,B],colors[0],edge,1.3)+poly([B,F,G,C],colors[2],edge,1.3)+poly([A,B,C,D],colors[1],edge,1.3),opacity=alpha)
def shadow(x,y,rx,ry,op=.8):return shine(x,y,rx,ry,op,'shadow')
def progress(t,d):return clamp(t/max(.033,d))
def distance(d):
 tok=re.findall(r'[MCLQS]|[-+]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)',d)
 j=0; pt=(0.,0.);c_last=None;total=0.
 while j<len(tok):
  C=tok[j];j+=1
  n={'M':2,'L':2,'C':6,'Q':4,'S':4}.get(C)
  if n is None:return 1700.
  x=[float(k) for k in tok[j:j+n]];j+=n
  end=(x[-2],x[-1])
  if C=='M':pt=end;c_last=None;continue
  if C=='L':total+=math.dist(pt,end);pt=end;c_last=None;continue
  ctrl=[pt]
  if C=='S':ctrl.append((2*pt[0]-c_last[0],2*pt[1]-c_last[1]) if c_last else pt)
  ctrl+=list(zip(x[::2],x[1::2]))
  last=pt;npts=len(ctrl)-1
  for i in range(1,17):
   f=i/16;pos=tuple(sum(math.comb(npts,j)*(1-f)**(npts-j)*f**j*z[k] for j,z in enumerate(ctrl)) for k in (0,1))
   total+=math.dist(last,pos);last=pos
  c_last=ctrl[-2] if C in ('C','S') else None;pt=end
 return max(1.,total)
def branch(d,p,c,w=4,base='#5fa2bb',lineop=.48):
 L=distance(d);dash=None if p>=.999 else f'{max(.01,p)*L:.2f} {L+40:.2f}'
 return path(d,stroke=base,width=w*.64,opacity=lineop)+path(d,stroke=c,width=w,stroke_dasharray=dash,opacity=min(1,p*6))
def fly(scale,x,y,phase=0,mode='solid',pose='walk'):
 dx=math.sin(phase*math.tau)
 teal='#6bffde';gold='#ffc69c';out=teal if mode=='wire' else gold;fill='url(#glass)' if mode=='wire' else 'url(#flesh)'
 q=path('M-29 12 C-110 -115 -190 -87 -156 -42 C-104 11 -59 21 -10 26Z',fill,out,3,opacity=.17)+path('M24 12 C96 -117 176 -93 156 -48 C112 8 64 18 12 28Z',fill,out,3,opacity=.21)
 for side in (-1,1):
  for i in range(3):
   px=side*(21+7*i); yy=-10+i*31
   w=(9 if mode=='solid' else 4);u=side*(103+i*8);vy=yy+(16 if i%2 else -8)+math.sin(phase*7+i*2+side)*15
   if pose=='groom' and i==0:
    q+=path(f'M{px} {yy} Q{side*78} -43 {side*49} -73 Q{side*29} -92 {side*(16+5*dx):.1f} {-70+4*dx:.1f}',stroke=out,width=w,opacity=.88);u=side*49;vy=-73
   elif pose=='feed' and i==0:
    q+=path(f'M{px} {yy} Q{side*60} -35 {side*71} 8 Q{side*76} 26 {side*79} 44',stroke=out,width=w,opacity=.88);u=side*71;vy=8
   else:
    q+=path(f'M{px} {yy} Q{u*.68:.1f} {yy-30:.1f} {u} {vy:.1f} Q{u*1.28:.1f} {vy+39:.1f} {u*1.37:.1f} {vy+54:.1f}',stroke=out,width=w,opacity=.88)
   q+=circ(u,vy,4,'#edffff')
 q+=path('M-36 35 C-50 -40 45 -44 41 35 C35 98 18 124 -3 125 C-29 119 -47 78 -36 35Z',fill,out,3,opacity=.72)
 for yy in (38,54,70,89):
  q+=path(f'M-32 {yy} Q0 {yy+11} 31 {yy}',stroke=out,width=2,opacity=.48)
 q+=ell(0,-29,42,38,fill,stroke=out,stroke_width=2)+ell(-27,-39,19,21,'#c45b6c' if mode=='solid' else '#244a72',stroke=out,stroke_width=2)+ell(26,-39,19,21,'#cb6572' if mode=='solid' else '#244a72',stroke=out,stroke_width=2)
 q+=path('M-19 -58 Q-37 -85 -74 -77 M19 -58 Q37 -83 68 -77',stroke=out,width=3)
 if pose=='feed':q+=path('M0 -37 Q21 -67 3 -99',stroke=out,width=5)+ell(3,-107,19,12,'url(#brass)',stroke='#ffe6a1',stroke_width=2)
 if mode=='wire': q+=circ(0,21,6,teal)+line(0,-28,0,96,teal,2,opacity=.7)
 return group(q,transform=f'translate({x} {y}) rotate({dx*3:.2f}) scale({scale})')
BRAIN='M-185 20 C-205 -22 -183 -79 -149 -87 C-147 -115 -107 -147 -68 -138 C-29 -156 19 -155 48 -130 C85 -147 139 -114 143 -86 C176 -69 199 -25 181 6 C189 40 158 69 130 69 C111 110 67 114 37 96 C19 118 -18 117 -41 99 C-70 113 -117 95 -128 72 C-163 71 -193 47 -185 20Z'
GYRI=['M-169 -20C-107 -65 -113 18 -160 27','M-132 -78C-77 -112 -43 -48 -81 -28 S-111 16 -75 33','M-90 -104C-44 -129 1 -104 2 -71 S-30 -26 -12 11 S-6 55 -40 88','M7 -121C67 -115 48 -62 79 -45 S151 -67 145 -20','M31 -37C41 -13 104 -14 108 19 S80 52 45 45 S25 58 26 86','M-122 65C-87 42 -94 75 -67 83','M130 58C168 31 130 17 141 1']
def brain(x,y,scale=1,wire=False,power=0,paint='url(#flesh)'):
 q=path(BRAIN,paint if not wire else '#226076','#e9d8e8' if not wire else '#8cebd9',3,opacity=.91)
 for i,d in enumerate(GYRI):q+=path(d,stroke='#5f536c' if not wire else '#78eacb',width=3+i%2,opacity=.58)
 for i,(cx,cy) in enumerate([(-145,-29),(-100,-68),(-53,-32),(-61,48),(-14,-91),(7,29),(37,-45),(61,40),(104,-70),(133,0),(91,64)]):
  if wire:q+=circ(cx,cy,4,'#ddfff7')+shine(cx,cy,24,24,power*.85,'cyan')
 q+=path('M-142 -108 Q-42 -166 35 -129',stroke='#ffffff',width=3,opacity=.47)
 return group(q,transform=f'translate({x} {y}) scale({scale})')
def label(x,y,h,sub=None,fill='#fff6ed'):
 return txt(x,y,h,52,fill,700)+(txt(x,y+47,sub,25,fill,400,opacity=.73) if sub else '')
