"""Frame renderer: all authored geometry is SVG; arcs are cubic Bézier paths."""
import argparse, io, json, math, sys, subprocess
from pathlib import Path
from html import escape
from PIL import Image
import cairosvg
W,H=1920,1080
NAVY='#172d42'; BLUE='#075ec5'; TEAL='#0b797c'; INK='#123891'; PAGE='#f6fafc'; DIM='#48687e'; RULE='#bfd3df'
def ease(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def prog(t,a,b):return ease((t-a)/(b-a))
def dot(x,y,r,c):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def text(x,y,s,n=40,c=NAVY,w=500,anchor='start'):
 return f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-weight="{w}" font-size="{n}" fill="{c}" text-anchor="{anchor}">{escape(s)}</text>'
def path(d,c=NAVY,n=3,fill='none',extra=''):
 return f'<path d="{d}" stroke="{c}" stroke-width="{n}" fill="{fill}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def line(x,y,a,b,c=RULE,n=2):
 return path(f'M{x:.3f},{y:.3f} L{a:.3f},{b:.3f}',c,n)
def rect(x,y,w,h,fill,c='none',n=1,rx=0):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{c}" stroke-width="{n}"/>'
def arc(x,y,r,a,b,c=BLUE,n=6,arrow=False):
 a,b=math.radians(a),math.radians(b); parts=max(1,math.ceil(abs(b-a)/(math.pi/2)));span=(b-a)/parts
 def p(th):return (x+r*math.cos(th),y+r*math.sin(th))
 def xy(pt):return f'{pt[0]:.4f},{pt[1]:.4f}'
 d='M'+xy(p(a))
 for i in range(parts):
  aa=a+span*i;bb=aa+span;u=p(aa);v=p(bb);k=4/3*math.tan(span/4)*r
  d+=' C'+xy((u[0]-k*math.sin(aa),u[1]+k*math.cos(aa)))+' '+xy((v[0]+k*math.sin(bb),v[1]-k*math.cos(bb)))+' '+xy(v)
 return path(d,c,n,extra=('marker-end="url(#arrow)"' if arrow else ''))
def call(idx,x,y,ttl,sub,tx,ty,flipped=False):
 sx=x-18 if flipped else x+290;k=-1 if flipped else 1
 bend=math.copysign(min(50,abs(tx-sx)*.23),tx-sx); z=y+25
 d=f'M{sx},{z} L{tx-bend*2},{z} C{tx-bend},{z} {tx-bend},{ty} {tx},{ty}'
 return path(d,TEAL,3)+dot(tx,ty,7,TEAL)+text(x,y-48,idx,28,TEAL,700)+text(x,y,ttl,48,NAVY,700)+text(x,y+59,sub,34,DIM)
defs='''<defs>
<pattern id="grid" width="48" height="48" patternUnits="userSpaceOnUse"><path d="M48 0H0V48" fill="none" stroke="#e2edf2" stroke-width="1"/></pattern>
<pattern id="metal" width="19" height="19" patternUnits="userSpaceOnUse"><rect width="19" height="19" fill="#dfeaf1"/><path d="M-5 5 L5 -5 M0 19 L19 0 M14 24 L24 14" stroke="#9bb6c7" stroke-width="2"/></pattern>
<linearGradient id="ball" x2="1" y2="1"><stop stop-color="#f8fcff"/><stop offset=".46" stop-color="#c1d4e0"/><stop offset="1" stop-color="#7295ab"/></linearGradient>
<marker id="arrow" markerWidth="12" markerHeight="11" refX="9" refY="5.5" orient="auto" markerUnits="userSpaceOnUse"><path d="M1 1 L9 5.5 L1 10" fill="none" stroke="#075ec5" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/></marker>
</defs>'''
def svg(inside,scale=1):
 return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{int(W*scale)}" height="{int(H*scale)}" viewBox="0 0 {W} {H}">'+defs+inside+'</svg>').encode()
def common(ch,title,sub):
 return rect(0,0,W,H,PAGE)+rect(86,257,1748,701,'url(#grid)',RULE,2,7)+text(91,83,'ТЕХНИЧЕСКИЙ АТЛАС  /  01',31,TEAL,700)+text(90,168,title,72,NAVY,700)+text(94,222,sub,33,DIM)+line(91,987,1828,987)+text(94,1031,'РАЗРЕЗ УСЛОВНЫЙ · НЕ В МАСШТАБЕ',26,DIM)+text(1825,1031,ch,26,DIM,600,'end')
def tool(cx=960,cy=676,ratio=1,paint=0):
 # The pressure socket is sectional. Metal sides, feed channel and spherical
 # tip are independent vector objects. The centerline stays visible in the views.
 b=path('M-144,-425 L-144,-179 C-144,-127 -110,-107 -112,-62 C-114,-22 -131,4 -101,42 L-76,29 C-86,10 -88,-23 -73,-49 C-51,-88 -29,-104 -29,-153 L-29,-425 Z',NAVY,4,'url(#metal)')
 b+=path('M144,-425 L144,-179 C144,-127 110,-107 112,-62 C114,-22 131,4 101,42 L76,29 C86,10 88,-23 73,-49 C51,-88 29,-104 29,-153 L29,-425 Z',NAVY,4,'url(#metal)')
 b+=path('M-28,-425 L28,-425 L28,-154 C28,-124 53,-104 60,-81 C30,-98 -30,-98 -60,-81 C-53,-104 -28,-124 -28,-154 Z',BLUE,2,'#d7eaff')
 b+=f'<circle cx="0" cy="0" r="95" fill="url(#ball)" stroke="{NAVY}" stroke-width="5"/>'+arc(0,0,66,201,246,'#ffffff',6)
 if paint>0:
  b+=arc(0,0,96,-120,-50,INK,7)
  b+=arc(0,0,96,-81+paint,-55+paint,INK,9)
 return f'<g transform="translate({cx:.3f},{cy:.3f}) scale({ratio})">{b}</g>'
def full(t,timing):
 b=timing['ball']; ink=timing['ink']; roll=timing['roll']; end=timing['end']
 if t<timing['intro']:
  a=prog(t,.36,1.08)
  return f'<g opacity="{a}">'+rect(93,80,900,170,'#122c43',rx=9)+text(126,133,'ТЕХНИЧЕСКИЙ АТЛАС  /  01',29,'#91d5e0',700)+text(126,210,'Как пишет шариковая ручка',52,'#ffffff',700)+'</g>'
 if t < ink:
  st=common('01  /  НАКОНЕЧНИК','Шарик сидит в гнезде','Разрез показывает, что держит шарик и где он касается бумаги.')
  q=prog(t,timing['intro'],timing['intro']+1.1);cy=726-50*q
  st+=path('M960 285V918',RULE,2,extra='stroke-dasharray="11 13"')+tool(960,cy)
  st+=line(701,cy+96,1219,cy+96,NAVY,4)+rect(701,cy+99,518,33,'#d5e7ee')
  st+=call('01',151,457,'Гнездо','удерживает шарик',832,cy-26)
  if t>b+.7:st+=call('02',1320,648,'Шарик','свободно вращается',1053,cy+13,True)
  return st
 if t < roll:
  st=common('02  /  ПОДАЧА','Чернила подходят изнутри','Стержень подаёт чернила к внутренней поверхности шарика.')
  st+=tool(960,676,1,1)
  q=prog(t,ink+.13,ink+1.72)
  st+=dot(960,306+263*q,10,BLUE)
  st+=path('M960,321 L960,547',BLUE,5,extra='marker-end="url(#arrow)"')
  st+=call('01',150,450,'Чернила','идут по каналу',960,450)
  st+=call('02',1310,648,'Вход в гнездо','чернила на шарике',991,579,True)
  return st
 if t < end:
  st=common('03  /  ПЕРЕНОС','Шарик катится по бумаге','На бумаге остаются чернила, которые повернувшийся шарик вынес наружу.')
  q=prog(t,roll+.12,end-.55); x=835+275*q; cy=675
  st+=rect(257,772,1347,43,'#deedf3')+line(257,770,1604,770,NAVY,4)
  st+=path(f'M360,771 C498,771 641,771 {x:.3f},771',INK,9,extra=f'opacity="{min(1,q*12):.5f}"')
  st+=tool(x,cy,.98,156*q)
  st+=arc(x,cy,134,-55,78,BLUE,5,True)
  st+=path(f'M{x-120},878 L{x+123},878',BLUE,4,extra='marker-end="url(#arrow)"')
  st+=text(x,929,'движение ручки',29,DIM,500,'middle')
  st+=call('01',149,586,'След чернил','остаётся на бумаге',573,770)
  return st
 st=common('04  /  РЕЗУЛЬТАТ','Вот откуда берётся линия','Шарик одновременно дозирует чернила и переносит их на бумагу.')
 st+=tool(1068,636,.86,140)
 st+=rect(236,719,1400,36,'#deedf3')+line(236,716,1636,716,NAVY,4)
 st+=path('M260 718 C490 718 780 718 1068 718',INK,10)
 st+=text(251,870,'ПОДАЧА',38,TEAL,700)+text(743,870,'ВРАЩЕНИЕ',38,TEAL,700)+text(1269,870,'ЛИНИЯ',38,TEAL,700)
 st+=path('M474,855 L702,855',BLUE,3,extra='marker-end="url(#arrow)"')+path('M988,855 L1222,855',BLUE,3,extra='marker-end="url(#arrow)"')
 return st
def close(src):
 if src:
  src.stdout.close()
  if src.poll() is None:src.terminate()
  try:src.wait(timeout=3)
  except subprocess.TimeoutExpired:src.kill();src.wait()
def render(a,b,out,root,thumb=None):
 tm=json.loads((root/'timing.json').read_text())
 if thumb is not None:
  cairosvg.svg2png(bytestring=svg(full(thumb,tm),.5),write_to=out);return
 src=None
 if a/30<tm['intro']:
  path0=root/'opener.mkv';
  src=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-ss',str(a/30),'-threads','2','-i',str(path0),'-vf','scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080','-an','-threads','2','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
 p=subprocess.Popen(['ffmpeg','-nostdin','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-an','-threads','3','-c:v','libx264','-preset','veryfast','-crf','16','-profile:v','high','-pix_fmt','yuv420p','-bf','0','-video_track_timescale','90000',out],stdin=subprocess.PIPE)
 try:
  for f in range(a,b):
   t=f/30
   image=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg(full(t,tm))))).convert('RGBA')
   if t<tm['intro']:
    z=src.stdout.read(W*H*3)
    if len(z)!=W*H*3:raise RuntimeError('missing real footage frame')
    back=Image.frombytes('RGB',(W,H),z)
    back.paste(image,(0,0),image)
   else:back=image.convert('RGB')
   p.stdin.write(back.tobytes())
 finally:
  close(src);p.stdin.close()
 if p.wait()!=0:raise RuntimeError('native range failed')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--a',type=int,default=0);p.add_argument('--b',type=int,default=900);p.add_argument('--root',type=Path,required=True);p.add_argument('--out',required=True);p.add_argument('--thumb',type=float)
 q=p.parse_args();render(q.a,q.b,q.out,q.root,q.thumb)
