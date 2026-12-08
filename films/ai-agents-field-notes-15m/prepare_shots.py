#!/usr/bin/env python3
"""Editorial timeline compositor: create unique native 1080p shot assets for render."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
from concurrent.futures import ThreadPoolExecutor
import argparse, json, math, os, re, subprocess

W,H,F=1920,1080,30
PAPER="#f4f1e7"; INK="#182436"; BLUE="#234fdb"; RED="#bf392b"; WARM="#eca850"; LOW="#536274"
FONT=Path("/usr/share/fonts/truetype/dejavu")
def ft(n,kind="sans"):
    return ImageFont.truetype(str(FONT/{"sans":"DejaVuSans-Bold.ttf","mono":"DejaVuSansMono.ttf","text":"DejaVuSans.ttf","serif":"DejaVuSerif.ttf"}[kind]),n)
def text(d,pos,value,maxw=1650,size=110,fill=INK,kind="sans",anchor=None):
    k=size
    while k>16 and d.textlength(value,font=ft(k,kind))>maxw:k-=3
    d.text(pos,value,font=ft(k,kind),fill=fill,anchor=anchor)
def lin(d,p,c=INK,w=3):d.line(p,fill=c,width=w,joint="curve")
def box(d,b,c=INK,w=2):d.rectangle(b,outline=c,width=w)
def arrow(d,x,y,u,v,c=BLUE,w=8):
    lin(d,[(x,y),(u,v)],c,w)
    a=math.atan2(v-y,u-x)
    d.polygon([(u,v),(u-23*math.cos(a-.52),v-23*math.sin(a-.52)),(u-23*math.cos(a+.52),v-23*math.sin(a+.52))],fill=c)
def base(sec,tag,kind="motion"):
    im=Image.new("RGB",(W,H),PAPER);d=ImageDraw.Draw(im)
    if kind!="clean":
        text(d,(70,49),"AVERO / FIELD NOTES",size=22,kind="mono",fill=BLUE)
        text(d,(1850,49),f"{sec:02d} / 19",size=22,kind="mono",fill=LOW,anchor="ra")
        lin(d,[(70,88),(1850,88)],"#c3c4b8",2)
    if tag:
        text(d,(72,1010),tag,maxw=1760,size=21,fill=LOW,kind="mono")
    return im,d
def graphics(sec,variant,item):
    head,titles,labels,motif,_,_=item
    im,d=base(sec,"ILLUSTRATIVE EXPLANATION · "+head)
    accent=RED if sec in (7,8,13,14,16,17) else BLUE
    if variant==0:
        text(d,(78,139),titles[0],maxw=1760,size=112)
        text(d,(80,285),head,maxw=1760,size=27,kind="mono",fill=LOW)
    else:
        text(d,(80,137),titles[1],maxw=1760,size=95,kind="serif")
        lin(d,[(85,296),(290,296)],accent,9)
    if motif in ("gap","branch","fork","route","packet","trace","brief"):
        segs={"gap":(240,1100,0),"branch":(170,1460,1),"fork":(200,1450,2),"route":(220,1540,3),"packet":(185,1490,4),"trace":(200,1460,5),"brief":(160,1430,6)}
        x,u,n=segs[motif]
        middle=(x+u)//2
        if n%3==0:
            arrow(d,x,650,middle-50,650,accent);arrow(d,middle+55,650,u,650,accent)
            for i,(px,py) in enumerate([(x,650),(middle,650),(u,650)]):
                d.ellipse((px-20,py-20,px+20,py+20),fill=accent)
                text(d,(px,745),labels[i],maxw=390,size=34,kind="mono",anchor="mm")
        elif n%3==1:
            origin=(x+120,682);left=(u-210,485);right=(u-210,843)
            arrow(d,*origin,*left,accent);arrow(d,*origin,*right,accent)
            for i,(px,py) in enumerate([origin,left,right]):
                d.ellipse((px-14,py-14,px+14,py+14),fill=accent)
                text(d,(px+23,py-90),labels[i],maxw=480,size=39,kind="mono")
        else:
            for i,label in enumerate(labels):
                y=450+i*151;px=x+i*85
                lin(d,[(px,y+58),(u+i*70,y+58)],accent if i==2 else "#a5a9a9",4)
                text(d,(px,y),str(i+1).zfill(2)+"   "+label,maxw=1200,size=44,kind="mono")
    elif motif=="loop":
        pts=[(610,750),(975,414),(1340,750)]
        for i,(x,y) in enumerate(pts):
            q=pts[(i+1)%3]
            lin(d,[(x,y),q],BLUE,7)
            d.ellipse((x-29,y-29,x+29,y+29),outline=BLUE,fill=PAPER,width=7)
            text(d,(x,y+90 if i!=1 else y-100),labels[i],size=42,kind="mono",anchor="mm")
    elif motif=="window":
        box(d,(160,420,1450,880),BLUE,5);d.rectangle((1455,420,1700,880),fill="#dddccf")
        for i,s in enumerate(labels):
            x=[210,720,1480][i];text(d,(x,520),s,maxw=420,size=42,kind="mono",fill=INK if i<2 else LOW)
        lin(d,[(1450,418),(1450,891)],BLUE,8)
        text(d,(1480,780),"OUTSIDE VIEW",maxw=205,size=21,kind="mono",fill=BLUE)
    elif motif in ("sign","row","sort","sum"):
        if motif=="sign":
            text(d,(490,588),"+84.50",size=170,fill=BLUE,anchor="mm")
            text(d,(1430,588),"−84.50",size=170,fill=RED,anchor="mm")
            lin(d,[(960,437),(960,796)],"#9a9f9e",3)
            text(d,(490,790),"INVOICE",size=43,kind="mono",anchor="mm")
            text(d,(1430,790),"CREDIT",size=43,kind="mono",anchor="mm")
        else:
            for i,s in enumerate(labels):
                y=420+i*157; box(d,(180,y,1710,y+115),accent if i==2 else "#aaaeaa",4 if i==2 else 1)
                text(d,(220,y+34),s,size=44,kind="mono")
            if motif=="row":arrow(d,1590,480,1590,755,RED)
            elif motif=="sort":arrow(d,1590,790,1590,480,BLUE)
            else:text(d,(1610,790),"Σ",size=78,fill=BLUE)
    elif motif in ("wall","stop"):
        lin(d,[(988,401),(988,893)],accent,8)
        text(d,(464,562),labels[0],maxw=650,size=58,kind="mono",anchor="mm")
        text(d,(464,730),labels[1],maxw=650,size=42,kind="mono",anchor="mm")
        text(d,(1460,650),labels[2],maxw=650,size=57,kind="mono",fill=accent,anchor="mm")
        d.ellipse((943,607,1033,697),fill=PAPER,outline=accent,width=9);lin(d,[(962,626),(1014,678)],accent,8)
    elif motif in ("meter","timeline"):
        lin(d,[(250,672),(1640,672)],LOW,8)
        for i,px in enumerate([250,945,1640]):
            d.ellipse((px-16,656,px+16,688),fill=accent)
            text(d,(px,593 if i%2==0 else 757),labels[i],maxw=570,size=33,kind="mono",anchor="mm")
        if motif=="timeline":lin(d,[(1640,672),(1640,840)],RED,6)
    elif motif=="measure":
        box(d,(391,467,1520,792),INK,6);box(d,(626,529,1020,733),BLUE,4)
        lin(d,[(394,423),(1520,423)],RED,3);lin(d,[(394,405),(394,445)],RED);lin(d,[(1520,405),(1520,445)],RED)
        text(d,(955,426),"CHECK LENGTH AGAINST DRAWING",size=26,kind="mono",fill=RED,anchor="mm")
        text(d,(959,900),"A plausible outline is not a dimension check.",maxw=1590,size=43,kind="serif",anchor="mm")
    else:
        for i,s in enumerate(labels):
            x=180+i*550; y=540+i*54
            lin(d,[(x,y+85),(x+380,y+85)],accent,6)
            text(d,(x,y),s,maxw=455,size=47,kind="mono")
    return im
def still(sec,slot,item,p,subtitle):
    head=item[0]
    im,d=base(sec,subtitle,kind="still")
    src=Image.open(p).convert("RGB")
    if slot==0:
        if src.height>src.width:
            bound=(610,740); dx=188
            text(d,(975,250),head,maxw=790,size=89)
            text(d,(980,435),"READ THE SOURCE",maxw=780,size=25,kind="mono",fill=BLUE)
        else:
            bound=(1330,770);dx=72
            text(d,(1450,240),"EVIDENCE",maxw=345,size=45,fill=BLUE)
            text(d,(1450,322),head,maxw=390,size=31,kind="mono")
    else:
        bound=(1260,735);dx=580
        text(d,(70,212),"FIELD / "+str(sec).zfill(2),size=30,fill=BLUE,kind="mono")
        text(d,(72,350),head,maxw=490,size=53)
    src.thumbnail(bound,Image.Resampling.LANCZOS)
    x=dx;y=170+(760-src.height)//2
    if slot==0 and src.width>src.height:x=dx+(1330-src.width)//2
    d.rectangle((x+10,y+12,x+src.width+10,y+src.height+12),fill="#d7d4c8")
    im.paste(src,(x,y))
    box(d,(x,y,x+src.width,y+src.height),"#a2a292",2)
    return im,src.size
def probe(p):
    z=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(p)]))
    v=next(x for x in z["streams"] if x["codec_type"]=="video")
    return v["width"],v["height"],float(z["format"]["duration"])
def cmd(p):subprocess.run(p,check=True)
LOOK=[["motion","video","still","video","motion","still"],["video","still","motion","video","still","motion"],
      ["still","video","motion","still","video","motion"],["video","motion","still","motion","video","still"]]
def layout(root,times,editlist):
    shots=[]
    voice_length=float(times[-1]["end"]); total=round(voice_length*F)
    for k,item in enumerate(editlist):
        i=k+1; lo=round(times[k]["start"]*F); hi=round(times[k]["end"]*F) if i<len(times) else total
        n=hi-lo; v1=round(.174*n);v2=round(.176*n);s1=round(.155*n);s2=round(.145*n)
        choices=[root/"case"/f"{i:02}-1.webm",root/"case"/f"{i:02}-2.webm"]
        # Use unique action footage from the practical demonstration when that evidence really fits.
        replaces={1:"01-file-and-draft.webm",6:"03-sort-and-check.webm",7:"04-credit-note.webm",
                  10:"06-end-state.webm",11:"02-import-csv.webm",13:"07-draft-not-submit.webm",18:"05-trace-to-source.webm"}
        if i in replaces:choices[0]=root/"native"/replaces[i]
        if i==14:choices[1]=root/"native"/"wikimedia-upload-guide.webm"
        starts=[0.12,0.12]
        if i==14: starts[1]=216.4
        vf=[]
        for j,(p,nominal) in enumerate(zip(choices,(v1,v2))):
            w,h,d=probe(p)
            stop=min(nominal,10*F,math.floor((d-starts[j]-.10)*F))
            if w<1920 or h<1080 or stop<96:raise ValueError(f"Short or inconsistent capture: {p}")
            vf.append(stop)
        s2+=max(0,(v1+v2-sum(vf))//2)
        m1=round(.17*n);m2=n-s1-s2-m1-sum(vf)
        if min(s1,s2,m1,m2)<120:raise ValueError("An editorial shot is too short")
        ns={"video":vf,"still":[s1,s2],"motion":[m1,m2]}
        cursor=lo; idx={x:0 for x in ns}
        order=LOOK[k%len(LOOK)]
        if i==1:
            order=["still","video","motion","still","video","motion"]
            shift=max(0,ns["still"][0]-round(5.2*F))
            ns["still"][0]-=shift;ns["still"][1]+=shift
        for c in order:
            j=idx[c]; idx[c]+=1; frames=ns[c][j]
            shots.append({"section":i,"kind":c,"slot":j,"cut":cursor,"frames":frames,
                          "path":f"shots/shot-{len(shots):03}.mp4","cue":times[k]["opening"] if cursor==lo else item[2][min(j,len(item[2])-1)],
                          **({"input":str(choices[j]),"seek":starts[j]} if c=="video" else {"input":str(root/item[4+j])} if c=="still" else {})})
            cursor+=frames
        assert cursor==hi
    return shots
def produce(shot,editlist,out):
    dst=out/shot["path"]; dst.parent.mkdir(exist_ok=True,parents=True)
    sec=shot["section"]; item=editlist[sec-1]; slot=shot["slot"]; kind=shot["kind"]; N=shot["frames"]; secs=N/F
    frame=out/"frames"/(dst.stem+".png")
    frame.parent.mkdir(exist_ok=True,parents=True)
    args=["ffmpeg","-v","error","-y","-filter_threads","1"]
    if kind=="video":
        src=Path(shot["input"])
        # Preserve true pixels when cropping; never zoom and scale a crop back up.
        mode=(sec+slot*2)%6
        treatment="fps=30,setsar=1,format=yuv420p"
        dw,dh=1920,1080
        if mode in (1,3) and "case" in src.parts:
            # Show the actual interaction inside a distinct, readable editorial frame.
            # Downsample only: metadata tracks the visible source pixels honestly.
            dw,dh=1680,945
            x,y=(104,72) if mode==1 else (150,56)
            treatment=f"fps=30,scale={dw}:{dh}:flags=lanczos,pad=1920:1080:{x}:{y}:color=0xf4f1e7,setsar=1,format=yuv420p"
        args+=["-ss",f"{shot['seek']:.4f}","-i",str(src),"-vf",treatment]
        label="Status 401 / Commons upload guide, CC BY 4.0, silent excerpt" if "wikimedia" in src.name else "AVERO original practical demo, no real data"
        shot.update(source=label,license="CC BY 4.0" if "wikimedia" in src.name else "AVERO original",native_width=1920,native_height=1080,display_width=dw,display_height=dh)
    elif kind=="still":
        src=Path(shot["input"])
        label=("RECORDED BENCHMARK STEP · HCOMPANY / OSWORLD · APACHE 2.0" if "holo" in src.parts else
               "REFERENCE PHOTOGRAPH · WIKIMEDIA COMMONS · CC0" if "public" in src.parts else
               "LIBREOFFICE CALC 24.8 · B. G. ARAUJO · WIKIMEDIA COMMONS" if src.name=="calc-2025.png" else
               "AVERO / ILLUSTRATIVE TEST · REAL SCREEN CAPTURE")
        orig=Image.open(src).size
        im,(dw,dh)=still(sec,slot,item,src,label)
        im.save(frame)
        shot.update(source=label,license=("Apache 2.0" if "holo" in src.parts else "CC0" if "public" in src.parts else "GPL-2.0-or-later / MPL-2.0" if src.name=="calc-2025.png" else "AVERO original"),native_width=orig[0],native_height=orig[1],display_width=dw,display_height=dh)
        args+=["-loop","1","-framerate","30","-i",str(frame),"-vf",f"setsar=1,format=yuv420p,fade=t=in:d={.12 if slot else .20}:color=0xf4f1e7"]
    else:
        im=graphics(sec,slot,item);im.save(frame)
        # Native title/diagram plate plus independently moving evidence line. Direction alternates
        # and the duration comes from the actual narration range, never from a loop.
        args+=["-loop","1","-framerate","30","-i",str(frame)]
        # Animate the lower diagram independently of the page and title. Give each
        # family a slightly different entry direction; the pixels stay native.
        mask=out/"frames"/(dst.stem+"-base.png")
        b,d=base(sec,"ILLUSTRATIVE EXPLANATION · "+item[0])
        b.paste(im.crop((0,0,W,381)),(0,0))
        b.save(mask)
        args+=["-loop","1","-framerate","30","-i",str(mask)]
        move=(sec+slot)%4
        cx=["if(lt(t,0.3),-1920,if(lt(t,1.08),-1920*pow((1.08-t)/.78,3),0))","if(lt(t,0.25),1920,if(lt(t,1.02),1920*pow((1.02-t)/.77,3),0))","0","0"][move]
        cy=["381","381","if(lt(t,0.30),1080,if(lt(t,1.05),381+699*pow((1.05-t)/.75,3),381))","if(lt(t,0.25),1080,if(lt(t,1.12),381+699*pow((1.12-t)/.87,2),381))"][move]
        args+=["-filter_complex_threads","1","-filter_complex",f"[0:v]crop=1920:591:0:381[d];[1:v][d]overlay=x='{cx}':y='{cy}':eval=frame,setsar=1,format=yuv420p[out]","-map","[out]"]
    args+=["-an","-frames:v",str(N),"-threads","2","-c:v","libx264","-preset","veryfast","-crf","17","-movflags","+faststart",str(dst)]
    cmd(args)
    shot.pop("input",None);shot.pop("seek",None)
    return shot
def main():
    p=argparse.ArgumentParser();p.add_argument("sources",type=Path);p.add_argument("timing",type=Path);p.add_argument("editorial",type=Path);p.add_argument("out",type=Path);p.add_argument("--limit",type=int)
    a=p.parse_args()
    times=json.loads(a.timing.read_text());e=json.loads(a.editorial.read_text())
    assert len(e)==len(times)==19
    plans=layout(a.sources,times,e)
    if a.limit: plans=plans[:a.limit]
    a.out.mkdir(exist_ok=True,parents=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        out=list(pool.map(lambda shot:produce(shot,e,a.out),plans))
    (a.out/"timeline.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
    metrics={k:round(sum(s["frames"] for s in out if s["kind"]==k)/sum(s["frames"] for s in out),4) for k in ("video","still","motion")}
    print("prepared",len(out),"shots;",metrics)
if __name__=="__main__":main()
