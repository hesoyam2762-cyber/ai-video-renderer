import argparse, io, json, math, sys, subprocess
from pathlib import Path
from html import escape
from PIL import Image
import cairosvg
W,H=1920,1080
def ease(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def prog(t,a,b):return ease((t-a)/(b-a))
def path(d,c='#172d42',n=3,fill='none',extra=''):
 return f'<path d="{d}" stroke="{c}" stroke-width="{n}" fill="{fill}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def line(x,y,a,b,c='#bfd3df',n=2):
 return path(f'M{x:.3f},{y:.3f} L{a:.3f},{b:.3f}',c,n)
def rect(x,y,w,h,fill,c='none',n=1,rx=0):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{c}" stroke-width="{n}"/>'
def svg(inside,scale=1):
 return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{int(W*scale)}" height="{int(H*scale)}" viewBox="0 0 {W} {H}">'+defs+inside+'</svg>').encode()
"""Original editorial spot using sampled hues and original vector designs."""
import math
BLUE='#416dbf'; TEAL='#00b3a0'; PAPER='#fdfdfd'; SOFT='#e9f3fc'; LILAC='#c0c8f9'
DARK='#000d10'; INK='#142a3e'; MIST='#aac5fc'; GLASS='#f4f5f7'
defs='''<defs>
<linearGradient id="lumen" x1="0%" y1="8%" x2="90%" y2="100%"><stop stop-color="#aac5fc"/><stop offset=".54" stop-color="#c0c8f9"/><stop offset="1" stop-color="#00b3a0"/></linearGradient>
<linearGradient id="shell" x1="0%" y1="0%" x2="86%" y2="93%"><stop stop-color="#ffffff"/><stop offset=".34" stop-color="#f8fafe"/><stop offset=".78" stop-color="#c0c8f9"/><stop offset="1" stop-color="#8094d5"/></linearGradient>
<linearGradient id="tip" x1="0%" y1="20%" x2="93%" y2="85%"><stop stop-color="#4f5c80"/><stop offset=".65" stop-color="#19293f"/><stop offset="1" stop-color="#080c18"/></linearGradient>
<linearGradient id="strokeA"><stop stop-color="#00b3a0"/><stop offset=".56" stop-color="#68a8f4"/><stop offset="1" stop-color="#a497f4"/></linearGradient>
<linearGradient id="strokeB"><stop stop-color="#a497f4"/><stop offset=".55" stop-color="#a1c8ff"/><stop offset="1" stop-color="#66dfca"/></linearGradient>
<linearGradient id="night" x2="1" y2="1"><stop stop-color="#000d10"/><stop offset=".5" stop-color="#101732"/><stop offset="1" stop-color="#121627"/></linearGradient>
<radialGradient id="haze"><stop stop-color="#aac5fc" stop-opacity=".73"/><stop offset=".5" stop-color="#c0c8f9" stop-opacity=".37"/><stop offset="1" stop-color="#fdfdfd" stop-opacity="0"/></radialGradient>
<radialGradient id="shadow"><stop stop-color="#364a87" stop-opacity=".24"/><stop offset="1" stop-color="#364a87" stop-opacity="0"/></radialGradient>
<linearGradient id="photo"><stop stop-color="#000d10" stop-opacity=".90"/><stop offset="1" stop-color="#000d10" stop-opacity=".025"/></linearGradient>
</defs>'''
def group(s,x=0,y=0,sc=1,angle=0,op=1):
 return f'<g opacity="{op:.5f}" transform="translate({x:.3f} {y:.3f}) scale({sc:.5f}) rotate({angle:.3f})">{s}</g>'
def text(x,y,s,n=40,c=INK,w=500,anchor='start'):
 return f'<text x="{x:.3f}" y="{y:.3f}" font-family="Roboto" font-weight="{w}" font-size="{n}" fill="{c}" text-anchor="{anchor}">{escape(s)}</text>'
def ellipse(x,y,rx,ry,c):
 return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}"/>'
def label(x,y,s,c='#e6edfe',fg=INK,n=37):
 w=max(160,len(s)*n*.59+65)
 return rect(x,y,w,n+42,c,rx=(n+42)/2)+text(x+w/2,y+n+12,s,n,fg,650,'middle')
def bud():
 s=path('M-188 33 C-218 2 -185 -47 -132 -74 C-86 -96 -45 -71 -29 -31 C-9 22 -28 67 -62 93 C-113 131 -175 106 -188 33 Z','#243354',2,'url(#tip)')
 s+=path('M-141 -74 C-138 -179 -20 -218 87 -201 C194 -184 257 -118 244 -33 C230 56 135 119 71 116 C46 114 28 110 18 115 C15 138 8 160 -10 179 C-35 206 -72 202 -88 180 C-105 156 -78 112 -54 81 C-131 54 -150 -14 -141 -74 Z','#aebbe2',2,'url(#shell)')
 s+=path('M-100 -120 C-34 -176 75 -177 139 -129', '#fff',8)
 s+=path('M-81 167 C-77 134 -53 98 -24 74','#f9fbfe',4)
 s+=ellipse(139,-88,28,17,'#243354')+ellipse(136,-90,17,7,'#495779')
 s+=ellipse(-43,158,13,6,'#475474')+ellipse(-33,163,6,3,'#222c4c')
 return s
def mic_icon():
 return rect(-20,-34,40,58,'none',BLUE,5,20)+path('M-33,4 C-33,48 33,48 33,4 M0,36 L0,55 M-20,55 L20,55',BLUE,5)
def wave(x0,x1,y,amp,cycles,phase,col,w=9):
 x0,x1,y=float(x0),float(x1),float(y);n=math.ceil(cycles*12);step=(x1-x0)/n;k=math.tau*cycles/(x1-x0)
 def y0(x):return y+amp*math.sin(k*(x-x0)+phase)
 def d0(x):return amp*k*math.cos(k*(x-x0)+phase)
 d=f'M{x0:.4f},{y0(x0):.4f}'
 for i in range(n):
  a=x0+step*i;b=a+step
  d+=f' C{a+step/3:.4f},{y0(a)+d0(a)*step/3:.4f} {b-step/3:.4f},{y0(b)-d0(b)*step/3:.4f} {b:.4f},{y0(b):.4f}'
 return path(d,col,w)
def stretch(t,cx,cy,phase,col):
 p=ease(phase);w=58+202*p;h=58-9*p
 return rect(cx-w/2,cy-h/2,w,h,col,rx=h/2)
def lead(t,a,b):return prog(t,a,b)
def full(t,m):
 intro=m['intro'];phase=m['phase'];steady=m['steady'];end=m['end']
 if t<intro:
  a=lead(t,.3,1.05);b=lead(t,1.28,1.95)
  return rect(0,0,W,H,'url(#photo)')+group(text(120,437,'Гул метро.',126,'#ffffff',720),-23*(1-a),0,1,0,a)+group(wave(129,491,517,12,2,-t*3,'url(#strokeA)',7),-20*(1-b),0,1,0,b)
 if t<phase:
  q=t-intro; p=lead(q,0,.92);z=lead(q,.5,1.3);a=lead(q,.12,.87)
  out=rect(0,0,W,H,PAPER)+ellipse(1350,478,768,651,'url(#haze)')
  for i,(x,y,c) in enumerate([(1352,207,TEAL),(1550,275,MIST),(1620,688,LILAC)]):
   out+=stretch(q,x,y,lead(q,.27+i*.09,.95+i*.09),c)
  out+=ellipse(1333,798,431,67,'url(#shadow)')
  out+=group(bud(),1318+100*(1-p),506-45*(1-p),1.38+(.11*math.sin(math.pi*p)), -24+19*p+4*math.sin(q*1.35),p)
  out+=group(text(115,404,'Сначала',104,INK,690)+text(115,533,'они слушают.',117,INK,690),-20*(1-a),42*(1-a),1,0,a)
  out+=group(rect(118,647,434,103,'#e9f3fc',rx=51)+group(mic_icon(),177,693,.70)+text(230,715,'Микрофоны',47,INK,650),0,25*(1-z),1,0,z)
  return out
 if t<steady:
  q=t-phase;p=lead(q,0,.76);u=lead(q,.55,1.5);v=lead(q,1.72,2.7)
  out=rect(0,0,W,H,'url(#night)')+group(text(956,216,'Волна навстречу волне.',108,'#fff',700,'middle'),0,33*(1-p),1,0,p)
  out+=rect(146,301,1628,372,'#141e35','#315674',2,134)
  out+=line(221,486,1697,486,'#4d6290',2)
  out+=wave(225,1691,486,104,3.8,-q*3,'url(#strokeA)',11)
  out+=group(wave(225,1691,486,104,3.8,math.pi-q*3,'url(#strokeB)',11),0,0,1,0,u)
  out+=group(label(150,723,'Шум метро','#113856','#ebf6ff',37)+label(497,723,'Встречная волна','#3b3b73','#f6f0ff',37),0,21*(1-u),1,0,u)
  out+=group(rect(1047,716,723,136,'#c7e9e9',rx=68)+wave(1091,1383,783,13*(1-v)+4,2,-q*3,TEAL,6)+text(1441,808,'Тише',61,'#132e42',700),0,31*(1-v),1,0,v)
  out+=text(155,926,'Условная схема · волны совмещены в одной точке',30,'#a8b8d5')
  return out
 if t<end:
  q=t-steady;d=lead(q,.1,1.55);u=lead(q,1.6,2.4)
  out=rect(0,0,W,H,SOFT)
  out+=rect(103,95,1714,267,'#f8fbff',rx=116)
  out+=group(text(958,222,'Лучше всего — с ровным гулом.',86,INK,680,'middle')+text(958,300,'Внезапные звуки могут остаться.',44,INK,530,'middle'),0,28*(1-d),1,0,d)
  out+=rect(126,452,1668,367,'#ffffff',rx=160)
  out+=rect(159,488,799,296,'#e2edf9',rx=134)+rect(960,488,799,296,'#ddf5f1',rx=134)
  out+=wave(239,846,623,80,3.1,-q*3,BLUE)+wave(1079,1685,623,68*(1-d)+16,3.1,-q*3,TEAL)
  out+=text(541,748,'Слышен гул',44,INK,560,'middle')+text(1362,748,'Гул тише',44,INK,560,'middle')
  out+=group(label(723,886,'Активное шумоподавление','#c3cbfa',INK,36),0,18*(1-u),1,0,u)
  return out
 q=t-end;a=lead(q,0,.9);b=lead(q,.7,1.45)
 out=rect(0,0,W,H,PAPER)+ellipse(956,807,1000,430,'url(#haze)')
 c=lead(t,26.2,27.35)
 out+=group(text(960,483,'Меньше гула.',160,INK,720,'middle'),-249*c,50*(1-a)-40*c,1-.19*c,0,a)
 out+=group(text(960,590,'Не полная тишина.',57,INK,510,'middle'),-249*c,38*(1-b)-42*c,1-.12*c,0,b)
 for i,c0 in enumerate([MIST,LILAC,TEAL]):out+=stretch(q,787+i*173-275*c,735-53*c,lead(q,.9+i*.11,1.54+i*.12)*.28,c0)
 out+=group(bud(),1388+180*(1-c),551-29*c,1.19,21-25*c,c)
 out+=text(960,1007,'Демонстрация принципа',29,'#536880',480,'middle')
 return out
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
