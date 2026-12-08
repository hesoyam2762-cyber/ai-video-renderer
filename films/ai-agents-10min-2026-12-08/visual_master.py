import json, math, sys, subprocess, wave, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

root=Path(__file__).parent
voice,metadata,out=map(Path,sys.argv[1:])
W,H=768,432
FONT=Path("/usr/share/fonts/truetype/dejavu")
def f(n,kind=""):return ImageFont.truetype(str(FONT/("DejaVuSans"+kind+".ttf")),n)
B=f(39,"-Bold"); H1=f(46,"-Bold"); S=f(15); M=f(12,"Mono"); D=f(74,"-Bold")
fg="#eef4f4"; dim="#91a5a9"; gold="#ffc181"; teal="#57e0d1"; red="#ff836f"
chapters=[
 ("01","THE FIRST CLICK",0,[("An AI with a mouse",["INSTRUCTIONS","ACTION","RESULT"],"loop"),("The receipts test",["THREE INVOICES","ONE REFUND","A DRAFT SHEET"],"docs"),("Where it should stop",["ORGANIZE","CHECK","DON’T SUBMIT"],"gate")]),
 ("02","WHAT THE MODEL SEES",1,[("A screen is a snapshot",["VISIBLE","HIDDEN","UNKNOWN"],"screen"),("Look. Act. Look again.",["SEE","CLICK","VERIFY"],"loop"),("Three ways to use an app",["PIXELS","NAMED CONTROLS","APP CONNECTION"],"routes")]),
 ("03","FROM CLICK TO ROW",2,[("Trace every entry",["DATE","MERCHANT","AMOUNT"],"sheet"),("Same invoice twice?",["SOURCE A","SOURCE B","FLAG DUPLICATE"],"docs"),("Refund or expense?",["PRINTED TOTAL","CREDIT","REVIEW"],"gate")]),
 ("04","WHEN THE WRONG ROW WINS",3,[("Small slip. Big result.",["ROW 02","PASTE","ROW 03"],"sheet"),("A polished report can be wrong",["NEAT CHART","WRONG DATA","CHECK THE SOURCE"],"check"),("Verify with real evidence",["COUNT FILES","CHECK ROWS","COMPARE TOTALS"],"check")]),
 ("05","UI OR DIRECT CONNECTION?",1,[("The better tool for the job",["SCREEN","APP CONNECTION","SCRIPT"],"routes"),("Clicks are useful when needed",["LEGACY FORM","ODD FILE","ONE-OFF TASK"],"screen"),("Let formulas handle sums",["READ PAPER","USE FORMULAS","CHECK RESULT"],"loop")]),
 ("06","THE PERMISSION BOUNDARY",4,[("A page isn't your boss",["PAGE TEXT","USER REQUEST","SEPARATE THEM"],"gate"),("See a button. Don’t press.",["READ","DRAFT","ASK BEFORE SENDING"],"screen"),("Permission before action",["SHARING","PAYMENTS","DELETION"],"check")]),
 ("07","WHAT A SCORE CAN’T TELL YOU",2,[("A demo is not a test",["START STATE","TASK","RESULT"],"routes"),("Real apps. Real checks.",["OSWORLD","OFFICE TASKS","MEASURED OUTCOME"],"check"),("Test your own edge cases",["NORMAL","AWKWARD","STOP AND ASK"],"docs")]),
 ("08","WHAT TO HAND OVER FIRST",5,[("Start small and reversible",["PRIVATE DRAFT","SOURCE LINKS","EASY TO UNDO"],"docs"),("Ask for a useful handoff",["CHANGED","UNCHANGED","UNVERIFIED"],"check"),("Know when to stop",["ACT","VERIFY","STOP"],"loop")])
]
try:
 plate=Image.open(root/"plates.jpg").convert("RGB")
 pw,ph=plate.size
 plates=[plate.crop((pw*(k%3)//3+5,ph*(k//3)//2+5,pw*((k%3)+1)//3-5,ph*((k//3)+1)//2-5)) for k in range(6)]
except FileNotFoundError: plates=[]
meta=json.loads(metadata.read_text()); parts=[float(p["duration_seconds"]) for p in meta["parts"]]
with wave.open(str(voice),"rb") as wav: duration=wav.getnframes()/wav.getframerate()
scaled=[sum(parts[:k])/sum(parts)*duration for k in range(len(parts)+1)]
frames=math.ceil(duration*30)
base=Image.new("RGB",(W,H)); bp=base.load()
for y in range(H):
 for x in range(W):
  v=math.exp(-((x-575)/410)**2-((y-195)/290)**2)
  bp[x,y]=(int(10+15*v),int(18+33*v),int(23+34*v))
def outline(d,coords,color,w=2):d.line(coords,fill=color,width=w,joint="curve")
def box(d,border,fill,r=11,edge="#476265"):
 d.rounded_rectangle(border,r,fill=fill,outline=edge,width=1)
def title(d,what):
 size=39
 while d.textlength(what,font=f(size,"-Bold"))>680: size-=1
 d.text((44,114),what,font=f(size,"-Bold"),fill=fg)
def atext(d,pos,text,col=dim):d.text(pos,text,font=M,fill=col,anchor="mm")
def photo(idx,phase):
 if not plates:return base.copy()
 img=plates[idx]
 scale=1+phase*.06
 img=ImageOps.fit(img,(round(W*scale),round(H*scale)),method=Image.Resampling.BICUBIC)
 cut=img.crop(((img.width-W)//2,(img.height-H)//2,(img.width+W)//2,(img.height+H)//2))
 return Image.blend(cut,Image.new("RGB",(W,H),"#0d171d"),.37)
def draw(i):
 t=i/30
 c=next((k for k in range(8) if t<scaled[k+1]),7)
 q=(t-scaled[c])/(scaled[c+1]-scaled[c])
 n,heading,plate,shots=chapters[c]
 k=min(int(q*4),3); p=q*4-k
 im=photo(plate,p) if k==0 else base.copy()
 d=ImageDraw.Draw(im,"RGBA")
 if k==0:
  for yy in range(164,H):
   d.line((0,yy,W,yy),fill=(5,12,17, min(228,int((yy-164)*.94))))
  size=46
  while d.textlength(heading,font=f(size,"-Bold"))>680: size-=1
  d.text((43,242),heading,font=f(size,"-Bold"),fill=fg)
  if c==0:d.text((44,305),"CAN AI USE YOUR COMPUTER?",font=S,fill=teal)
  else:d.text((44,308),"A COMPUTER-USE FIELD GUIDE",font=S,fill=teal)
 else:
  ttl,labels,mode=shots[k-1]; title(d,ttl)
  pos=[142,383,624]; idx=min(2,int(p*3))
  colors=[gold if c in (3,5) else teal,teal,teal]
  if mode in ("docs","gate","check"):
   for j,x in enumerate(pos):
    hi=(j==idx); a=colors[j] if hi else "#426369"
    if mode=="docs":
     box(d,(x-41,198,x+41,296),"#1d3236",8,a)
     for y in (222,237,251,265):outline(d,[(x-24,y),(x+18+(y%3)*3,y)],a,2)
     if hi:d.ellipse((x+18,200,x+26,208),fill=gold)
    else:
     d.ellipse((x-34,207,x+34,275),fill="#193135",outline=a,width=2)
     if mode=="check":outline(d,[(x-12,239),(x-3,248),(x+13,229)],a,4)
     elif j==2:outline(d,[(x-13,241),(x+13,241)],gold,4)
     else: d.text((x,240),str(j+1),font=B,fill=a,anchor="mm")
    atext(d,(x,330),labels[j],fg if hi else dim)
  elif mode in ("loop","routes"):
   for j,x in enumerate(pos):
    amt=(1+math.sin(5.5*p+j*1.7))/2
    rr=31+4*amt
    d.ellipse((x-rr,242-rr,x+rr,242+rr),outline=teal if j==idx else "#466268",width=2)
    d.text((x,242),str(j+1),font=B,fill=fg if j==idx else dim,anchor="mm")
    atext(d,(x,330),labels[j],fg if j==idx else dim)
    if j<2:
     outline(d,[(x+47,242),(pos[j+1]-47,242)],"#426369")
     x1=x+48+(pos[j+1]-x-96)*(p*3%1)
     d.ellipse((x1-4,238,x1+4,246),fill=gold)
  else:
   box(d,(107,192,665,323),"#182b30",10)
   stroke=teal if mode=="screen" else gold
   for j,val in enumerate(labels):
    y=220+j*35
    if j==idx:box(d,(129,y-13,643,y+13),"#27494d",4,stroke)
    d.text((145,y),val,font=M,fill=fg if j==idx else dim,anchor="lm")
    for x in (480,540,601):outline(d,[(x,y),(x+25,y)],stroke if j==idx else "#3d5a5d")
   cy=220+idx*35+6
   d.polygon([(625,cy),(629,cy+21),(635,cy+14),(643,cy+13)],fill=fg)
 outline(d,[(43,60),(724,60)],(160,194,193,90),1)
 d.text((44,35),"FIELD NOTES  /  COMPUTER-USE AI",font=M,fill=fg)
 d.text((724,35),n+" / 08",font=M,fill=fg,anchor="ra")
 outline(d,[(44,391),(724,391)],(130,152,152,95),1)
 outline(d,[(44,391),(44+round(680*t/duration),391)],teal,2)
 return im
out.parent.mkdir(parents=True,exist_ok=True)
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","15","-i","-","-c:v","libx264","-preset","ultrafast","-crf","17","-pix_fmt","yuv420p","-r","30",str(out)],stdin=subprocess.PIPE)
for i in range(0,frames+3,2):
 p.stdin.write(draw(i).tobytes())
p.stdin.close()
if p.wait():raise SystemExit("Visual encode failed")
