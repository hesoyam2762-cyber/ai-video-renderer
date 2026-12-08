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
       "-filter_complex","[0:v]fps=30,scale=800:450:flags=lanczos,setsar=1,tpad=stop_mode=clone:stop_duration=5[a];[1:v]fps=30,scale='min(iw,800)':-2:flags=lanczos,pad=800:450:(ow-iw)/2:(oh-ih)/2:color=0x182a47,setsar=1,tpad=stop_mode=clone:stop_duration=5[b];[2:v][a]overlay=84:354[a0];[a0][b]overlay=1033:354[o]",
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
MOTION_DATA="[[2,\"drop\",\"Same height. Different fall.\",\"Weight\",\"Paper\"],[3,\"drag\",\"Air changes the descent\",\"Weight\",\"Paper\"],[10,\"lab\",\"One setup. Many tests.\",\"Contact\",\"Flow\",\"Rotation\"],[13,\"branch\",\"One opening, different endings\",\"Recorded\",\"Invented\"],[16,\"evidence\",\"Keep the evidence separate\",\"Recording\",\"Model output\",\"Annotation\"],[18,\"lens\",\"A believable image isn't a prediction\",\"Appearance\",\"Continuation\"],[19,\"balance\",\"Put your prediction on the line\",\"Looks plausible\",\"Keeps the rule\"],[22,\"impact\",\"Direction changes at contact\",\"Incoming\",\"Outgoing\"],[26,\"track\",\"A fixed point tells you what moved\",\"Table marker\",\"Camera path\"],[30,\"compression\",\"The surface changes the impact\",\"Wood\",\"Paper\",\"Pillow\"],[34,\"veil\",\"We can observe the output\",\"Observable\",\"Unknown\"],[36,\"deflect\",\"The obstacle changes the route\",\"Incoming path\",\"Deflected path\"],[38,\"branch\",\"Different starts can share an ending\",\"Start A\",\"Start B\"],[40,\"lens\",\"Look for the inconsistency\",\"Surface\",\"Relationship\"],[44,\"stroke\",\"The paint appears behind the brush\",\"Wet trace\",\"Brush\"],[50,\"spread\",\"A wider footprint isn't more paint\",\"Compact\",\"Spread thin\"],[53,\"strip\",\"Compare the moment of contact\",\"Recorded\",\"Generated\"],[57,\"overflow\",\"The tray catches the overflow\",\"Rim\",\"Tray\"],[59,\"flow\",\"Follow the liquid downstream\",\"Source\",\"Destination\"],[61,\"light\",\"A highlight can hide a change\",\"Glare\",\"Wet edge\"],[63,\"strip\",\"The critical event is between frames\",\"Before\",\"Contact\",\"After\"],[66,\"spin\",\"The spout and handle turn together\",\"Spout\",\"Handle\"],[69,\"stillturn\",\"One angle can't establish rotation\",\"Still\",\"Sequence\"],[75,\"mirror\",\"One motion linked across the mirror\",\"Object\",\"Reflection\"],[78,\"rays\",\"A mirror gives another viewpoint\",\"Sightline\",\"Mirror plane\"],[82,\"shadow\",\"Move the light, move the shadow\",\"Light\",\"Shadow\"],[84,\"chain\",\"Each frame adds a constraint\",\"Position\",\"Contact\",\"Result\"],[86,\"veil\",\"Judge continuity, not a single odd frame\",\"Single image\",\"Across time\"],[87,\"timeline\",\"A shared starting point\",\"Observed prefix\",\"Predicted ending\"],[90,\"ticks\",\"Speed only shows up over time\",\"One frame\",\"Frame sequence\"],[95,\"branch\",\"Two real takes needn't be identical\",\"Take A\",\"Take B\"],[98,\"bench\",\"Different benchmarks ask different questions\",\"Physics-IQ\",\"Verified\",\"PhyWorldBench\"],[102,\"sample\",\"Selected successes aren't the whole sample\",\"Shown\",\"Not shown\"],[105,\"sampleone\",\"One example is not a failure rate\",\"One example\",\"Unknown total\"],[107,\"balance\",\"Test the rule, not the polish\",\"Polish\",\"Evidence\"],[109,\"replay\",\"Rewind to the bristles touching down\",\"Before\",\"First contact\"],[114,\"freeze\",\"Pause and follow both fixed parts\",\"Spout\",\"Handle\"],[117,\"lab\",\"Three checks for a convincing shot\",\"Contact\",\"Fluids\",\"Rotation\"],[121,\"timeline\",\"Illustrating isn't simulating\",\"Illustration\",\"Prediction\"],[124,\"matrix\",\"Evaluate one relationship at a time\",\"Object\",\"Motion\",\"Contact\"],[126,\"chain\",\"The cause must persist through time\",\"Cause\",\"Change\",\"Result\"],[128,\"compression\",\"Same pillow, same physical question\",\"Before\",\"After\"]]"

CARDS={row[0]:row[1:] for row in json.loads(MOTION_DATA)}
def motion(s,f,folder):
    mode,title,*labels=CARDS[s["i"]]
    i=s["i"]; bright=mode in {"drop","lab","evidence","compression","spread","strip","rays","timeline","bench","sampleone","matrix","replay","stillturn","track","freeze"}
    yy,xx=np.ogrid[0:H,0:W]
    z=np.exp(-(((xx-(380+(i*137)%1200))/900)**2+((yy-510)/640)**2))
    fall=np.sqrt(((xx-990)/1700)**2+((yy-500)/1120)**2)
    if bright: colors=[246-22*fall+4*z,246-24*fall+5*z,240-13*fall+7*z]
    else: colors=[7+20*z+6*(1-fall),16+33*z,26+51*z]
    backdrop=Image.fromarray(np.stack(colors,axis=-1).clip(0,255).astype("uint8"))
    ink=(19,35,48) if bright else (239,246,253)
    sub=(63,83,101) if bright else (167,187,209)
    a=(26,99,153) if bright else (103,201,245)
    b=(159,70,43) if bright else (255,172,111)
    pale=(36,87,117,43) if bright else (152,203,235,65)
    def draw(sec):
        t=L(sec*F/max(1,s["frames"]-1))
        p=E((t-.05)/.84); q=E((t-.36)/.39)
        im=backdrop.copy();d=ImageDraw.Draw(im,"RGBA")
        def text(x,y,m,n=24,c=sub,style="mono",anchor=None):txt(d,(x,y),m,n,c,style,anchor=anchor)
        def path(points,c=a,w=7):line(d,points,c,w)
        def orb(x,y,r,c=a):
            for j in range(10,0,-1):
                k=j/10; col=tuple(int(K(v*.48,min(v+48,255),1-k)) for v in c)
                dot(d,x-r*.20*(1-k),y-r*.23*(1-k),r*k,col)
        def panel(x,y,w,h,r=28,c=None):
            rr(d,x+6,y+12,x+w+6,y+h+12,r,(4,15,28,40))
            rr(d,x,y,x+w,y+h,r,c or ((255,254,246,224) if bright else (52,91,121,160)),pale,2)
        def poly(points,c=a):d.polygon(points,fill=c)
        def tag(x,y,j,c=sub):text(x,y,labels[j],25,c,"bold","mt")
        def pot(cx,cy,phase,c=a,scale=1):
            rx=100*scale;ry=70*scale
            rot=math.cos(phase)
            d.ellipse((cx-rx,cy-ry,cx+rx,cy+ry),fill=(*c,200))
            d.ellipse((cx-rx*.6,cy-ry*1.04,cx+rx*.6,cy-ry*.68),fill=(*c,215))
            dot(d,cx,cy-ry*1.05,11*scale,c)
            sx=cx+rot*rx;hx=cx-rot*rx
            if rot>=0:
                d.arc((hx-rx*.55,cy-ry*.61,hx+rx*.55,cy+ry*.58),0,360,fill=(*c,220),width=max(2,int(12*scale)))
            else:d.arc((hx-rx*.55,cy-ry*.61,hx+rx*.55,cy+ry*.58),0,360,fill=(*c,156),width=max(2,int(8*scale)))
            poly([(sx,cy+ry*.12),(sx+rot*rx*.84,cy-ry*.82),(sx+rot*rx*.69,cy-ry*1.02),(sx,cy-ry*.28)],c)
            return (sx+rot*rx*.74,cy-ry*.85),(hx-rot*rx*.45,cy)
        def brush(x,y,sc=1):
            poly([(x-26*sc,y),(x+18*sc,y),(x+55*sc,y-62*sc),(x+17*sc,y-67*sc)],(214,157,110))
            path([(x+35*sc,y-66*sc),(x+93*sc,y-185*sc)],ink,max(2,int(sc*20)))
        text(90,60,"AVERO  /  VISUAL NOTES",22,sub,"bold")
        text(1829,61,f"{i:03d}   /   DIAGRAM",20,sub,anchor="ra")
        top=140 if mode not in {"shadow","mirror","stroke","rays","replay"} else 135
        text(88,top,title,55 if len(title)>38 else 66,ink,"bold")

        if i==2:
            text(966,469,"SAME RELEASE HEIGHT",42,a,"bold","mt")
            for x,kind in [(540,0),(1380,1)]:
                y=405+220*p
                d.arc((x-186,364,x+186,757),210,210+263*p,fill=a if not kind else b,width=9)
                if kind: poly([(x-74,y-8),(x+40,y-48),(x+77,y+12),(x-40,y+58)],b)
                else:orb(x,y,77,a)
                tag(x,847,kind,ink)
        elif i==38:
            end=(1520,610)
            for k,y in enumerate((430,789)):
                pts=[(x,K(y,610,E((x-365)/1155))) for x in range(365,int(max(380,365+1155*p)),8)]
                path(pts,b if k else a,8);orb(*pts[-1],18,b if k else a)
                text(325,y-14,labels[k],25,ink,"bold","rm")
            d.ellipse((1458,548,1582,672),outline=pale,width=5)
        elif i==59:
            for j in range(38):
                v=(p+j/38)%1
                x=265+1350*v;y=495+144*v+74*math.sin(v*math.pi*2)
                orb(x,y,8+j%8,b if v>.67 else a)
            path([(258,481),(258,669)],pale,4);path([(1644,534),(1644,714)],pale,4)
            tag(298,800,0,a);tag(1605,800,1,b)
        elif i==69:
            pot(502,583,.68,a,1.52)
            for j in range(5):
                if p+.2<j*.21:continue
                x=1000+j*145;pot(x,583,(j-2)*.74,b if j==2 else a,.49)
            tag(502,824,0,a);tag(1309,824,1,b)
        elif i==86:
            x=K(300,1545,p)
            for j in range(8):
                u=336+177*j
                orb(u,645-126*math.sin(j*.47),18,b if j==3 else a)
            rr(d,x-82,457,x+100,753,17,None,(*a,140),4)
            tag(550,879,0,b);tag(1390,879,1,a)
        elif i==95:
            for j in range(2):
                xc=545+j*880
                pts=[(xc+215*math.cos(v/20),609+(77-27*j)*math.sin(v/20)) for v in range(126)]
                path(pts,pale,3);orb(xc+215*math.cos(6*p),609+(77-27*j)*math.sin(6*p),41,b if j else a)
                tag(xc,857,j,b if j else a)
        elif i==107:
            poly([(294,731),(803,421),(865,506),(354,816)],(*a,86))
            poly([(1096,487),(1535,487),(1613,589),(1172,589)],(*b,100))
            for j in range(4):
                x=1126+120*j
                path([(x,560),(x+57,618),(x-12,710)],(*b,185),6)
            orb(315+420*p,731-253*p,29,a)
            tag(532,867,0,a);tag(1380,867,1,b)
        elif i==117:
            for j,(x,y) in enumerate(((500,589),(998,427),(1495,679))):
                k=E((t-j*.15)/.47);c=(a,b,ink)[j]
                if j==0:
                    orb(x-110+74*k,y,43,c);orb(x+52,y,54,c)
                elif j==1:
                    for m in range(4):path([(x-106,y+m*23),(x-20+190*k,y+m*26+21*k)],c,5)
                else:pot(x,y,6*k,c,.92)
                tag(x,y+143,j,c)
        elif i==121:
            panel(224,402,595,355,15);d.arc((339,427,673,700),21,266,fill=a,width=9)
            x=1086+560*p; y=778-958*p*(1-p)
            path([(1086,778),(1671,778)],pale,2)
            path([(1086+560*v/50,778-958*(v/50)*(1-v/50)) for v in range(max(2,round(p*50)))],b,7);orb(x,y,36,b)
            tag(516,869,0,a);tag(1384,869,1,b)
        elif i==126:
            for j in range(3):
                x=475+480*j;k=E((t-j*.19)/.34)
                poly([(x-133,632),(x,540),(x+133,632),(x,724)],(*a,66))
                orb(x,590-100*k,22+26*k,b if j==2 else a)
                tag(x,854,j)
        elif mode in {"drop","drag"}:
            ground=824; path([(310,ground),(1620,ground)],pale,3)
            for x in (555,1325):path([(x,332),(x,ground)],pale,2)
            v=L((t-.13)/(.64 if mode=="drop" else .45))
            u=L((t-.15)/.82)
            orb(555,365+405*v*v,52,a)
            x=1325+96*math.sin(9*u)*u;y=365+355*u
            ang=math.sin(11*u)*.45
            poly([(x+dx*math.cos(ang)-dy*math.sin(ang),y+dx*math.sin(ang)+dy*math.cos(ang)) for dx,dy in [(-96,-12),(83,-12),(96,12),(-82,12)]],b)
            if mode=="drag":
                for j in range(5):path([(x-125,y+27+j*13),(x-158-j*6,y+48+j*13)],(*b,100),2)
            tag(555,895,0,a);tag(1325,895,1,b)
        elif mode in {"impact","deflect"}:
            y=573;x1=K(338,880,E(t/.53));x2=K(980,1470,E((t-.52)/.48))
            path([(290,y),(1634,y)],pale,3)
            path([(315,y),(x1,y)],(*a,115),5)
            if mode=="deflect":
                poly([(943,627),(1045,627),(1045,519)],(*b,180))
                x2=K(948,1455,q);y2=K(y,329,q)
                path([(943,y),(x2,y2)],(*b,175),7)
                orb(x1 if t<.52 else x2,y if t<.52 else y2,46,a)
            else:
                orb(x1,y,51,a);orb(x2,y,49,b)
            if .47<t<.7:d.ellipse((920-160*(t-.46),y-82,920+160*(t-.46),y+82),outline=(*b,int(175*(.7-t)/.23)),width=5)
            tag(550,834,0,a);tag(1380,834,1,b)
        elif mode=="compression":
            n=len(labels)
            for j,label in enumerate(labels):
                x=int((j+1)*W/(n+1));eff=(j+1)/n
                k=E((t-.35)/.31)*(1-.18*E((t-.72)/.28))
                pts=[(x+u,736+int(70*k*eff*math.exp(-(u/83)**2))) for u in range(-185,190,10)]
                poly(pts+[(x+185,815),(x-185,815)],(*b,116))
                path(pts,b,8)
                orb(x,K(380,686,E(t/.53))+70*k*eff,50,a);tag(x,882,j,ink)
        elif mode in {"stroke","replay"}:
            if mode=="stroke":
                x=280+1230*p
                pts=[(j,667+34*math.sin(j/160)) for j in range(290,int(max(305,x-25)),8)]
                path(pts,(*b,100),81);path(pts,b,49)
                path([(u,v-14) for u,v in pts],(255,215,181,160),7)
                brush(x,667+34*math.sin(x/160),1.58)
                tag(474,849,0,b);tag(1370,849,1,ink)
            else:
                for j in range(2):
                    x=175+j*815; panel(x,375,755,434)
                    path([(x+95,690),(x+664,690)],pale,5)
                    brush(x+365,690-(115 if not j else 5)*(1-.24*p),.92)
                    if j and q>.04:path([(x+250,692),(x+340+130*q,692)],b,16)
                    tag(x+377,850,j)
        elif mode in {"spread","flow","overflow","light"}:
            if mode=="spread":
                for j in range(2):
                    x=510+j*905;c=(208,104,75) if not j else (179,76,51)
                    rx=122+q*(30 if j==0 else 244);ry=113-q*(23 if j==0 else 62)
                    poly([(x+(rx+13*math.sin(v*.34))*math.cos(v/9),565+(ry+10*math.cos(v*.4))*math.sin(v/9)) for v in range(57)],c)
                    tag(x,819,j,b)
            elif mode=="light":
                d.ellipse((259,501,1645,752),fill=(*a,143))
                x=K(497,1501,p)
                for k in range(17,0,-1):d.ellipse((x-13*k,623-4*k,x+13*k,623+4*k),fill=(234,247,255,10))
                path([(333,710),(812,723),(1140,709),(1518,684)],(*b,220),8)
                tag(516,827,0,ink);tag(1416,827,1,b)
            else:
                poly([(334,604),(762,604),(720,753),(409,753)],(*a,113))
                poly([(1110,630),(1590,630),(1555,809),(1140,809)],(*b,72))
                ys=[(715+j,615+146*(j/467)**1.3) for j in range(int(max(3,467*p)))]
                path(ys,b,25);path([(x,y-6) for x,y in ys],(255,217,180,157),5)
                d.ellipse((1190,739,1190+310*q,793),fill=(*b,170))
                tag(541,875,0,a);tag(1356,875,1,b)
        elif mode in {"spin","mirror","stillturn","freeze","rays"}:
            phi=2*math.pi*p
            if mode=="spin":
                d.ellipse((560,563,1360,793),outline=pale,width=6)
                d.arc((560,563,1360,793),14,14+326*p,fill=a,width=6)
                sp,h=pot(960,570,phi,a,2.1)
                dot(d,*sp,13,b);dot(d,*h,11,ink)
                tag(615,897,0,b);tag(1309,897,1,ink)
            elif mode in {"mirror","rays"}:
                poly([(900,355),(1018,314),(1018,847),(900,889)],(*a,40))
                path([(960,335),(960,864)],pale,4)
                y=583+55*math.sin(phi)
                pot(540,y,phi,a,1.52);pot(1380,y,math.pi-phi,b,1.52)
                if mode=="rays":
                    path([(1452,441),(963,560),(560,y)],(*a,162),5)
                    path([(1452,441),(963,560),(1380,y)],(*b,145),4)
                    dot(d,1452,441,18,ink)
                tag(542,884,0,a);tag(1378,884,1,b)
            else:
                xs=(465,963,1458)
                for index,x in enumerate(xs):
                    if (index-1)/2>p:continue
                    local=0 if mode=="stillturn" and index==0 else index*.82
                    sp,hn=pot(x,604,local,a if index!=1 else b,.95)
                    dot(d,*sp,8,b);dot(d,*hn,8,ink)
                    if index: text(x,796,f"0{index+1}",30,sub,"mono","mt")
                tag(465,879,0,b);tag(1458,879,1,ink)
        elif mode=="shadow":
            x=K(510,1320,p)
            poly([(x,391),(841,716),(1103,716)],(*b,34))
            poly([(910,727),(1025,727),(K(1440,519,p)+95,836),(K(1440,519,p),836)],(2,7,17,178))
            rr(d,902,525,1035,730,12,(*a,198))
            path([(376,733),(1554,733)],pale,3)
            for k in reversed(range(1,11)):dot(d,x,389,12+5*k,(*b,16))
            orb(x,389,25,b);tag(611,900,0,b);tag(1320,900,1,sub)

        elif mode=="track":
            for j in range(10):
                x=210+168*j;path([(x,420),(x+131,829)],pale,2)
            for y in range(465,845,82):path([(196,y),(1739,y)],pale,2)
            path([(570,635),(1450,635)],(*a,155),4)
            x=K(640,1410,p);y=569+94*math.sin(math.pi*p)
            d.ellipse((889,600,1032,740),outline=b,width=7)
            path([(x,y),(960,668)],b,4)
            panel(x-86,y-44,172,88,16,(*a,208));orb(x,y,16,ink)
            tag(670,896,0,b);tag(1350,896,1,a)
        elif mode in {"branch","timeline","chain","ticks"}:
            n=len(labels)
            if mode=="branch":
                left=395;right=1530
                for j,y in enumerate((428,769)):
                    pts=[(x,597+(y-597)*E((x-left)/(right-left))) for x in range(left,int(K(left+8,right,p)),8)]
                    if pts:path(pts,a if j==0 else b,9);orb(*pts[-1],18,a if j==0 else b)
                    text(1580,y-18,labels[j],25,ink,"bold","rm")
                orb(left,597,59,ink)
            elif mode=="ticks":
                path([(252,673),(1708,673)],pale,8)
                for j in range(9):
                    x=295+j*160;k=E((p-j*.096)/.14)
                    path([(x,645),(x,710)],ink if j==0 else pale,3)
                    if k>0.01:orb(x,552-(j)**2*2,8+21*k,a if j<4 else b)
                tag(352,825,0,ink);tag(1350,825,1,b)
            elif mode=="chain":
                for j,lab in enumerate(labels):
                    x=500+j*465;k=E((t-j*.19)/.39)
                    if j:path([(x-465,595),(x-465+465*k,595)],a,7)
                    d.ellipse((x-78,517,x+78,673),outline=(*a,190),width=4)
                    orb(x,595,15+42*k,b if j==2 else a);tag(x,799,j)
            else:
                x=K(308,1585,p)
                path([(308,625),(1585,625)],pale,11);path([(308,625),(x,625)],a,10)
                path([(918,430),(918,810)],b,4);orb(x,625,27,b)
                tag(520,780,0,a);tag(1290,780,1,b)
        elif mode in {"strip","evidence","bench","lab","matrix"}:
            n=len(labels)
            for j,lab in enumerate(labels):
                x=round((j+1)*W/(n+1));k=E((t-j*.13)/.61);y=556+55*(1-k)
                c=(a,b,ink)[j]
                if mode=="strip":
                    panel(x-210,y-147,420,290,13)
                    path([(x-160,y+61),(x+166,y+61)],pale,4);orb(x-110+110*k,y-32+27*j,28,c)
                    rr(d,x+70,y+2,x+149,y+60,5,(*b,100),b,3)
                elif mode=="evidence":
                    poly([(x-187,y-84),(x+108,y-124),(x+194,y+83),(x-112,y+119)],(*c,100))
                    for v in range(3):path([(x-124+v*12,y-27+37*v),(x+116,y-58+32*v)],c,3)
                elif mode=="bench":
                    for v in range(4):path([(x-142,y+105-v*67),(x-142+(155+45*((j+v)%3))*k,y+105-v*67)],(*c,150),8)
                elif mode=="matrix":
                    for v in range(5):d.arc((x-45-v*17,y-45-v*17,x+45+v*17,y+45+v*17),25*j+9*v,25*j+9*v+295*k,fill=(*c,160),width=4)
                else:
                    if j==0:orb(x-88+52*k,y,35,a);orb(x+54,y,48,b)
                    elif j==1:
                        for v in range(3):d.arc((x-108-v*20,y-66-v*18,x+108+v*20,y+66+v*18),40,40+280*k,fill=c,width=6)
                    else:pot(x,y,k*5,c,1.05)
                tag(x,847,j,c)
        elif mode in {"sample","sampleone"}:
            total=40
            for j in range(total):
                x=345+j%10*136;y=421+j//10*102
                pick=(j in {3,4,14,24,25,26} if mode=="sample" else j==24)
                r=13+(j%4)*2+8*q*pick
                dot(d,x,y,r,b if pick else pale)
                if pick:d.ellipse((x-r-9,y-r-9,x+r+9,y+r+9),outline=(*b,132),width=3)
            tag(520,890,0,b);tag(1420,890,1,sub)
        else:
            if mode=="balance":
                lean=K(-.17,.23,q)
                poly([(960,529),(876,805),(1045,805)],(*a,102))
                path([(490,587-470*lean),(1430,587+470*lean)],ink,11)
                orb(515,548-445*lean,53,a);orb(1412,547+450*lean,67,b)
                tag(512,899,0,a);tag(1417,899,1,b)
            elif mode=="lens":
                for j in range(9):
                    x=520+j*100;y=555+50*math.sin(j)
                    d.ellipse((x-88,y-88,x+88,y+88),outline=(*a,130),width=3)
                x=K(525,1366,p)
                d.ellipse((x-148,445,x+148,741),fill=(*b,39),outline=b,width=7)
                path([(x+115,710),(x+252,821)],b,15);tag(628,905,0,a);tag(1320,905,1,b)
            elif mode=="veil":
                path([(392,755),(643,477),(879,707),(1120,473),(1445,682)],a,8)
                x=K(708,1469,p)
                poly([(x,391),(1647,391),(1647,818),(x,818)],(17,29,44,236))
                path([(x,391),(x,818)],b,4)
                tag(538,897,0,a);tag(1380,897,1,b)
            else:raise ValueError((mode,i))
        return im
    if os.environ.get("AVERO_MOTION_FRAMES"):
        for j,t in enumerate((.17,.51,.86)):draw(s["frames"]*t/F).resize((640,360)).save(folder/f"motion-{j}.jpg",quality=90)
        return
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
