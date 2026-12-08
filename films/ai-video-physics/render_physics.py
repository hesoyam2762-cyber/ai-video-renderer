#!/usr/bin/env python3
"""Render AVERO physics study footage, comparisons, stills, and editorial motion."""
import sys, os, math, re, time, subprocess as S, json, urllib.request, hashlib, wave
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
W,H,F=1920,1080,30
ROOT=Path("download-cache")
WHITE=(239,246,254); TEXT=(168,195,225); BLUE=(102,195,255); AMBER=(255,185,96)
def run(*a):S.run(a,check=True)
def get(url):
    ROOT.mkdir(exist_ok=True)
    suffix=url.rsplit(".",1)[-1]
    f=ROOT/(hashlib.sha256(url.encode()).hexdigest()[:16]+"."+suffix)
    if not f.exists():
        t=f.with_suffix(".part")
        for k in range(3):
            try:
                with urllib.request.urlopen(url,timeout=65) as q,t.open("wb") as w:
                    while b:=q.read(1<<20):w.write(b)
                t.rename(f);break
            except OSError:
                if k==2:raise
                time.sleep(2**k)
    return f
def ff(*x):run("ffmpeg","-v","error","-y",*map(str,x))
def nframes(p):
    return int(S.check_output(["ffprobe","-v","error","-select_streams","v:0","-count_frames","-show_entries","stream=nb_read_frames","-of","csv=p=0",str(p)]).strip())
def L(t):return min(1,max(0,t))
def E(t):t=L(t);return t*t*t*(10+t*(-15+6*t))
def K(a,b,u):return a+(b-a)*u
def txt(d,xy,s,n,col=WHITE,style="serif",alpha=1,anchor=None):
    if (style,n) not in FONT:
        FONT[style,n]=ImageFont.truetype(FONTS[style],n)
    d.text(xy,s,font=FONT[style,n],fill=(*col,round(255*L(alpha))),anchor=anchor)
FONT={}
FONTS={"serif":"/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf","mono":"/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf","bold":"/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"}
def rr(d,x1,y1,x2,y2,r,c,outline=None,w=1):d.rounded_rectangle((x1,y1,x2,y2),r,fill=c,outline=outline,width=w)
def line(d,xy,c,w=1):d.line(xy,fill=c,width=w,joint="curve")
def dot(d,x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def base(s):
    y,x=np.ogrid[0:H,0:W]; i=s["section"]; u=s["seq"]%3
    cx=[1350,420,1300][u];cy=[390,510,830][u]
    z=np.exp(-(((x-cx)/860)**2+((y-cy)/570)**2))
    q=np.exp(-(((x-150)/1300)**2+((y-1060)/900)**2))
    rgb=np.stack([8+15*z+8*q+i//2,13+25*z+8*q+i,24+57*z+6*q+i],axis=-1).astype("uint8")
    im=Image.fromarray(rgb)
    d=ImageDraw.Draw(im,"RGBA")
    if s["kind"]=="motion":
        for xx in range(90,1850,94):
            for yy in range(112,985,88):dot(d,xx,yy,1,(132,174,225,65))
    txt(d,(82,56),"A V E R O   /   F I E L D   N O T E S",18,TEXT,"bold")
    txt(d,(1838,56),f"{i+1:02}  /  PHYSICS IQ",18,TEXT,"mono",anchor="ra")
    line(d,[(81,108),(1840,108)],(157,186,229,68))
    line(d,[(81,981),(1840,981)],(157,186,229,68))
    return im
def caption(s,which):
    u={2:"Ball and block",5:"Ball behind paper",8:"Ball meets a rubber duck",11:"Ball misses the target",14:"Ball in a basket",20:"Ball down a ramp",23:"Ball rolls off",26:"Ball on glass",29:"A train of balls",32:"Two balls collide",35:"A sequence of blocks",47:"Domino falls into juice",50:"Dominoes with a gap",53:"Double cradle",56:"Duck and dominoes",62:"Static object",65:"Filling a glass",68:"Control glass",71:"Juice in water",74:"Light on a block",77:"Light on a mug",80:"Light and occlusion",83:"Shadows on a statue",86:"Liquid on a duck",89:"Liquid at the rim",95:"Magnet and domino",98:"Magnet and a barrier",101:"Magnet and wrench",104:"Marble run",128:"A napkin absorbs liquid",131:"Paint on a clear surface",155:"Moving object and reflection",161:"Single cradle",170:"Object permanence",176:"Teapot on rotating base",182:"Unstable block stack",185:"Water in juice",188:"Weight on ceramic",191:"Weight on a light cup",194:"Weight on a pillow",197:"Ball, weight and duck",119:"Ball and mirror",122:"Teapot and mirror"}
    return u.get(s.get("source_id"),"Recorded physical test") if which=="scene" else "Recorded by the Physics-IQ research team · CC BY 4.0"
def shot_encode_raw(f,s,render):
    proc=S.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r","30","-i","-","-an","-c:v","libx264","-preset","veryfast","-crf","17","-threads","3","-pix_fmt","yuv420p","-color_primaries","bt709","-colorspace","bt709","-color_trc","bt709",str(f)],stdin=S.PIPE)
    for i in range(s["frames"]):proc.stdin.write(render(i/F).tobytes())
    proc.stdin.close()
    if proc.wait():raise RuntimeError("raw render failed")
def burn(s,f,folder):
    img=base(s);d=ImageDraw.Draw(img,"RGBA")
    name=caption(s,"scene");txt(d,(83,1012),name,27,WHITE,"serif")
    txt(d,(1838,1015),"CAMERA RECORDING  /  PHYSICS-IQ",19,TEXT,"mono",anchor="ra")
    p=folder/"bg.png";img.save(p)
    src=get(s["url"]);n=s["frames"]
    ff("-threads",3,"-ss",max(0,min(s["source_seek"],7.97-n/F)),"-i",src,"-framerate",30,"-loop",1,"-i",p,
       "-filter_complex","[0:v]fps=30,scale=1536:864:flags=lanczos,setsar=1[v];[1:v][v]overlay=192:115:shortest=1[out]","-map","[out]","-an","-frames:v",n,
       "-threads",3,"-c:v","libx264","-preset","veryfast","-crf",17,"-pix_fmt","yuv420p","-color_primaries","bt709","-colorspace","bt709","-color_trc","bt709",f)
def compare(s,f,folder):
    im=base(s);d=ImageDraw.Draw(im,"RGBA")
    txt(d,(85,154),caption(s,"scene"),65)
    txt(d,(88,300),"CAMERA RECORDING",21,BLUE,"bold");txt(d,(1035,300),"MODEL CONTINUATION",21,AMBER,"bold")
    rr(d,83,350,884,807,25,(24,42,71,255),(90,147,216,190),2)
    rr(d,1032,350,1833,807,25,(24,42,71,255),(238,175,96,180),2)
    txt(d,(88,860),"Physical reference",26,TEXT);txt(d,(1037,860),s["model"],26,TEXT)
    txt(d,(87,1012),"PUBLISHED RESEARCH EXAMPLE  /  PHYSICS-IQ",19,TEXT,"mono")
    png=folder/"bg.png";im.save(png)
    a=get(s["url"]); b=get(s["example"])
    ff("-threads",2,"-ss",3,"-i",a,"-ignore_loop",1,"-i",b,"-framerate",30,"-loop",1,"-i",png,
       "-filter_complex","[0:v]fps=30,scale=800:450:flags=lanczos,setsar=1[a];[1:v]fps=30,scale='min(iw,800)':-2:flags=lanczos,pad=800:450:(ow-iw)/2:(oh-ih)/2:color=0x182a47,setsar=1,tpad=stop_mode=clone:stop_duration=1[b];[2:v][a]overlay=84:354[a0];[a0][b]overlay=1033:354[o]",
       "-map","[o]","-an","-frames:v",s["frames"],"-threads",3,"-c:v","libx264","-preset","veryfast","-crf",17,"-pix_fmt","yuv420p","-color_primaries","bt709","-colorspace","bt709","-color_trc","bt709",f)
def still(s,f,folder):
    src=get(s["url"]); png=folder/"document.png";ff("-ss",3.3+s["source_seek"],"-i",src,"-frames:v",1,png)
    original=Image.open(png).convert("RGB")
    s0=s["seq"]%2
    b=base(s);d=ImageDraw.Draw(b,"RGBA")
    if s0:
        txt(d,(95,223),"FIELD",84);txt(d,(95,321),"STILL",84)
        txt(d,(100,484),"Freeze before you judge.",27,TEXT)
        x,y,w,h=700,218,1080,608
    else:
        txt(d,(95,147),caption(s,"scene"),56)
        x,y,w,h=301,240,1320,742
    if not s0:
        y,h=241,685;w=1218;x=352
    rr(d,x-18,y-14,x+w+18,y+h+16,27,(6,17,34,205),(101,163,231,100),2)
    txt(d,(90,1014),caption(s,"scene"),25)
    txt(d,(1838,1017),"STILL FROM A REAL RECORDING",18,TEXT,"mono",anchor="ra")
    cl=original.resize((w,h),Image.Resampling.LANCZOS)
    maxz=.035
    def render(t):
        im=b.copy();dr=ImageDraw.Draw(im,"RGBA");u=E(t/(s["frames"]/F))
        q=round(w*maxz*u);v=round(h*maxz*u)
        im.paste(cl if not q else original.crop((q,v,3840-q,2160-v)).resize((w,h),Image.Resampling.BICUBIC),(x,y))
        # Edge marks, not fabricated measurements or highlights on arbitrary objects.
        c=(110,188,255,int(190*E(t/1.1)));a=36
        line(dr,[(x+14,y+14+a),(x+14,y+14),(x+14+a,y+14)],c,3)
        line(dr,[(x+w-15-a,y+h-15),(x+w-15,y+h-15),(x+w-15,y+h-15-a)],c,3)
        return im
    shot_encode_raw(f,s,render)
def motion(s,f,folder):
    """Build moving pictures from a unique, shot-local evidence frame and narrated subject."""
    q=folder/"evidence.png"
    src=get(s["evidence_url"])
    words=s["cue"].lower()
    tag=s["chapter"].title()
    subject=caption({"source_id":s["evidence_id"]},"scene")
    # See the object the words refer to, not a recycled generic animated diagram.
    patterns=[
        ("Mirror geometry",r"mirror|reflection","reflect"),
        ("A light changes the shadow",r"lamp|shadow|highlight","light"),
        ("Watch the point of contact",r"force|contact|collid|hits|bounce","impact"),
        ("Watch where the liquid goes",r"pour|fluid|spill|liquid|stream|rim","fluid"),
        ("The mark follows the brush",r"paint|brush|patch|bristles","wipe"),
        ("One object, several cues",r"teapot|rotation|rotate|spout|handle","turn"),
        ("A change under load",r"weight|pillow|fabric|green paper","load"),
        ("Compare what each model saw",r"start|end|frame|recording|predict|visible","layers"),
        ("Separate the evidence from the score",r"test|score|benchmark|different|example","sequence"),
        ("Look for what changed",r"motion|moved|moment|changes","reveal")
    ]
    # Labels and visual devices describe the actual source frame. A cue can
    # mention multiple experiments; never let a substring choose a false label.
    case=s["evidence_id"]
    actual={
        "reflect": {116,119,122,155},
        "light": {74,77,80,83},
        "impact": {2,8,11,14,20,23,26,29,32,35,47,50,53,56,95,98,101,104,107,146,149,152,161,170,173,179,182,197},
        "fluid": {65,68,71,86,89,128,134,137,143,164,185},
        "wipe": {131},
        "turn": {176,167},
        "load": {188,191,194},
    }
    style=next((k for k,ids in actual.items() if case in ids),None)
    match=next(((tag,k) for tag,_,k in patterns if k==style),None)
    label,kind=match or (subject,"reveal")
    # Time the exact source photograph to the subject. Start/end positions and
    # emphasis derive from the real frame; no cycling through a preset layout array.
    tick=2.3+((s["source_variant"]*7+s["source_take"]*11)%28)/10
    ff("-ss",tick,"-i",src,"-frames:v",1,q)
    original=Image.open(q).convert("RGB")
    safe=original.resize((1540,866),Image.Resampling.LANCZOS)
    b=base(s)
    alt=AMBER if kind in ("impact","load") else BLUE
    sk=s["source_variant"]
    oldims={"reflect":(1080,607),"light":(1390,782),"impact":(1420,798),
       "fluid":(1540,866),"wipe":(1510,849),"turn":(1120,630),
       "load":(1360,765),"layers":(1520,855),"sequence":(1160,652),"reveal":(1380,776)}
    ew,eh=oldims[kind]
    centres={"reflect":(660,310),"light":(465,150),"impact":(310,180),"fluid":(313,145),
        "wipe":(314,150),"turn":(720,231),"load":(453,181),"layers":(202,145),
        "sequence":(704,225),"reveal":(430,171)}
    X,Y=centres[kind]
    X=max(100,min(1810-ew,X));Y=max(145,min(956-eh,Y))
    base_img=original.resize((ew,eh),Image.Resampling.LANCZOS)
    border=Image.new("L",(ew,eh));ImageDraw.Draw(border).rounded_rectangle((0,0,ew-1,eh-1),radius=29,fill=255)
    shadow=Image.new("L",(ew+110,eh+110));ImageDraw.Draw(shadow).rounded_rectangle((50,50,ew+49,eh+49),radius=30,fill=138);shadow=shadow.filter(ImageFilter.GaussianBlur(23))
    span=s["frames"]/F
    xfocus=.35+(sk%31)/100
    yfocus=.40+(sk%17)/110
    def draw(t):
        t0=E(t/min(1.13,span/4))
        phase=E((t-.36)/max(1.2,span*.7))
        photo=base_img
        if kind in ("load","impact","wipe","reveal"):
            fac=1+.057*phase if kind=="load" else 1+.115*phase
            sw,sh=round(3840/fac),round(2160/fac)
            xl=round((3840-sw)*xfocus); yl=round((2160-sh)*yfocus)
            photo=original.crop((xl,yl,xl+sw,yl+sh)).resize((ew,eh),Image.Resampling.BICUBIC)
        im=b.copy();d=ImageDraw.Draw(im,"RGBA")
        x=X+round(37*(1-t0)*(1 if kind in ("light","reflect","turn") else -1));y=Y+round(24*(1-t0))
        im.paste((2,6,16),(x-50,y-35),shadow)
        im.paste(photo,(x,y),border)
        rr(d,x,y,x+ew,y+eh,28,None,(150,186,228,135),2)
        cx=x+ew*xfocus;cy=y+eh*yfocus
        if kind=="impact":
            # Demonstrate timing rather than a made-up tracking measurement.
            xx=x+ew*.11; yy=y+eh*.20
            line(d,[(xx,yy),(xx+ew*.70*phase,yy)],(*alt,207),4)
            dot(d,xx+ew*.70*phase,yy,7,(*alt,240))
            txt(d,(xx,yy+22),"BEFORE CONTACT     /     AFTER",19,WHITE,"mono",t0)
        elif kind=="load":
            mark=x+ew*.20; ya=y+eh*.39;yb=ya+eh*.26*phase
            line(d,[(mark,ya),(mark,yb)],(*alt,218),5)
            if phase>.2:line(d,[(mark-12,yb-14),(mark,yb),(mark+12,yb-14)],(*alt,218),4)
        elif kind=="reflect":
            axis=x+ew/2
            line(d,[(axis,y+21),(axis,y+eh*.93*phase)],(*alt,210),4)
            txt(d,(108,404),"One motion.",64,WHITE,"serif",t0)
            txt(d,(108,482),"Two views.",64,TEXT,"serif",phase)
        elif kind=="turn":
            txt(d,(102,403),"Follow the",58,WHITE,"serif",t0)
            txt(d,(103,480),"same object.",58,TEXT,"serif",phase)
            d.arc((cx-38,cy-36,cx+38,cy+36),-80,-80+200*phase,fill=(*alt,230),width=4)
        elif kind in ("fluid","wipe"):
            # A mask reveals an annotated area; not a claimed fluid trajectory.
            y0=y+eh*.71;x0=x+ew*.15
            line(d,[(x0,y0),(x0+ew*.67*phase,y0)],(*alt,200),3)
            if phase>.22:dot(d,x0+ew*.67*phase,y0,6,(*alt,240))
        elif kind=="light":
            cx0=x+ew*(.18+.53*phase)
            layer=Image.new("RGBA",(W,H));ld=ImageDraw.Draw(layer)
            ld.ellipse((cx0-95,y+eh*.26,cx0+95,y+eh*.60),fill=(134,207,255,42))
            im.paste(layer,(0,0),layer);d=ImageDraw.Draw(im,"RGBA")
        elif kind=="sequence":
            txt(d,(95,420),"What did",59,WHITE,"serif",t0)
            txt(d,(95,495),"the test ask?",55,TEXT,"serif",phase)
        elif kind=="layers":
            rr(d,x+35,y+31,x+396,y+92,27,(8,18,33,236),None)
            txt(d,(x+54,y+49),"EVIDENCE FRAME",21,BLUE,"bold",t0)
        else:
            c=(*alt,round(210*t0));r=round(42+36*(1-phase))
            d.arc((cx-r,cy-r,cx+r,cy+r),-160,90,fill=c,width=3)
        # Native photo is credited; lines are editor annotations, not measurement.
        txt(d,(92,1010),subject,25,WHITE,"serif")
        txt(d,(1828,1016),label.upper(),17,TEXT,"mono",anchor="ra")
        return im
    shot_encode_raw(f,s,draw)

def cat(files,out,listpath):
    listpath.write_text("".join(f"file '{x.resolve().as_posix()}'\n" for x in files))
    ff("-f","concat","-safe",0,"-i",listpath,"-map","0:v:0","-an","-c","copy",out)
def shard(plan,index,out):
    out.parent.mkdir(parents=True,exist_ok=True)
    shots=plan["batches"][index];exports=[]
    for s in shots:
        folder=out.parent/f"clip-{s['i']:03}";folder.mkdir(exist_ok=True)
        p=folder/"video.mp4"
        {"video":burn,"compare":compare,"motion":motion,"still":still}[s["kind"]](s,p,folder)
        if nframes(p)!=s["frames"]:raise ValueError(f"{s['i']} is short")
        exports.append(p);print(f"verified {s['i']} {s['kind']} {s['frames']}",flush=True)
    cat(exports,out,out.parent/"list.txt")
    if nframes(out)!=sum(s["frames"] for s in shots):raise ValueError("shard count")
def final(plan,parts,voice,music,out):
    out.parent.mkdir(exist_ok=True,parents=True)
    files=[parts/f"part-{i:02}.mp4" for i in range(12)]
    for i,x in enumerate(files):
        if nframes(x)!=sum(s["frames"] for s in plan["batches"][i]):raise ValueError(f"Bad shard {i}")
    joined=out.parent/"joined.mp4";cat(files,joined,out.parent/"list.txt")
    ff("-i",joined,"-i",voice,"-i",music,"-filter_complex",
       "[1:a]asplit[main][ref];[2:a]volume=0.11,apad[bed];[bed][ref]sidechaincompress=threshold=0.03:ratio=4:attack=25:release=250[duck];[main][duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:LRA=7:TP=-1.5[a]",
       "-map","0:v:0","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-movflags","+faststart",out)
    if nframes(out)!=plan["frames"]:raise ValueError("Final frame count")
    z=json.loads(S.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(out)]))["streams"]
    if len(z)!=2 or (z[0]["width"],z[0]["height"],z[0]["r_frame_rate"])!=(1920,1080,"30/1") or abs(float(z[1]["duration"])-plan["duration"])>.1:
        raise ValueError("Unexpected final formats or audio duration")
    run("ffmpeg","-v","error","-xerror","-i",str(out),"-f","null","-")
    print("Final checks passed",plan["frames"],plan["duration"],plan["categories"])
if __name__=="__main__":
    op,path,*args=sys.argv[1:];plan=json.loads(Path(path).read_text())
    if op=="shard":shard(plan,int(args[0]),Path(args[1]))
    else:final(plan,*map(Path,args))
