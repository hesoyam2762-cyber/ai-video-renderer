import os,sys,math,re,json,wave,subprocess,hashlib
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
S=2
W,H=1920,1080
M=Path(os.environ.get("MEDIA","media"))
BLUE="#244FE5"; COB="#3658EE"; LIL="#BDB1F4"; AMB="#FFBC45"; COLD="#F0F5FF"; CREAM="#FAF6EF"; INK="#102842"; LIME="#E1F05B"; RED="#E5573F"; IVY="#14342E"; MINT="#A9E9CC"
FPS=30
SHOTS=[
("","live","keyboard","px-35402258.mp4",.22,1.0,0),
("your boss","live","call","call-new.mp4",1.25,1.0,0),
("confidential payment","still","request","call-photo.jpg",0,1.0,0),
("the voice sounds right","gfx","recognition","",0,1.0,3),
("would you still","live","question","call-new.mp4",7,1.0,0),
("in hong kong","live","harbour","hk.mp4",3,1.7,0),
("the company confirmed","still","evidence","case-page.png",0,1.0,0),
("fifteen transfers","gfx","transfers","",0,1.0,4),
("that's roughly","still","currency","callback-notes.jpg",0,1.0,0),
("here's the part","live","return","px-35402258.mp4",.7,.90,0),
("the payment was real","gfx","cutaway","",0,1.0,4),
("a familiar face","still","proof","phone-photo.jpg",0,1.0,0),
("so break","live","hangup","office-phone.mp4",4,.95,0),
("find a number","still","notes","callback-notes.jpg",0,1.0,0),
("call back","live","callback","px-8426332.mp4",8,1.1,0),
("if it's a large transfer","gfx","approve","",0,1.0,3),
("you don't have","live","resolution","office-phone.mp4",8,.9,0),
("you just have","gfx","end","",0,1.0,3),
]
PREVIEW=[0,1.3,4.4,6.6,10.5,12.8,17.4,21.5,27.7,30.5,33.7,35.9,39.6,43.2,46.6,48.4,53,56.6]
def clamp(t): return min(1.,max(0.,t))
def ease(t): t=clamp(t); return t*t*(3-2*t)
def scale(x):return round(x*S)
def pts(p):return tuple(map(scale,p))
def rgb(c):return tuple(bytes.fromhex(c.removeprefix("#")))
def rgbhex(a,b,p):
    p=clamp(p); return tuple(round(x+(y-x)*p) for x,y in zip(rgb(a),rgb(b)))
def px(x,y):return scale(x),scale(y)
def draw(im):return ImageDraw.Draw(im,"RGBA")
def rr(d,box,r,fill,outline=None,w=1):d.rounded_rectangle(pts(box),scale(r),fill,outline,scale(w))
def rect(d,box,fill,outline=None,w=1):d.rectangle(pts(box),fill,outline,scale(w))
def ln(d,p,c,w=1):d.line([px(*x) for x in p],fill=c,width=max(1,scale(w)),joint="curve")
def poly(d,p,c):d.polygon([px(*x) for x in p],c)
def disc(d,x,y,r,c):d.ellipse(pts((x-r,y-r,x+r,y+r)),c)
@lru_cache(maxsize=240)
def font(size,weight='medium'):
    f=ImageFont.truetype(str(M/"plex.ttf"),scale(size))
    try:f.set_variation_by_axes([{"bold":600,"medium":500,"normal":400}[weight],100])
    except (OSError,ValueError):pass
    return f
def T(d,x,y,s,z=30,c=CREAM,b='medium',a='lt'):
    d.text(px(x,y),s,font=font(z,b),fill=c,anchor=a,stroke_width=0)
def micro(d,x,y,s,c=COLD):
    T(d,x,y,s,17,c,'medium')
def source(d,x,y,s,dark=True):
    T(d,x,y,s,16,INK if dark else COLD,'normal')
def headline(d,x,y,s,z=78,color=CREAM):T(d,x,y,s,z,color,'bold')
def label(d,text,x=36,y=28,light=False):
    f=font(17); w=f.getlength(text)/S
    rr(d,(x,y,x+w+21,y+30),2,(250,246,239,235) if light else (16,40,66,235))
    T(d,x+10,y+6,text,17,INK if light else COLD,'medium')
@lru_cache(maxsize=16)
def background(style):
    a,b,p={"blue":("#0B182D","#305480",(.30,.30)),"paper":("#F6EEE1","#C7BBEF",(.20,.20)),"ice":("#F0F5FF","#A6A7E7",(.80,.15)),"cobalt":("#0C2884","#3658EE",(.25,.23)),"ivory":("#F9F4E9","#C7DED4",(.15,.55))}[style]
    yy,xx=np.mgrid[0:540,0:960]; r=np.sqrt(((xx/960-p[0])*.78)**2+((yy/540-p[1])*.95)**2)
    f=np.clip(1-r*1.35,0,1)[:,:,None]
    noise=np.random.default_rng(42).normal(0,.72,(540,960,1))
    arr=np.uint8(np.clip(np.array(rgb(a))[None,None,:]*(1-f)+np.array(rgb(b))[None,None,:]*f+noise,0,255))
    return Image.fromarray(arr).resize((W,H),Image.Resampling.BICUBIC)
@lru_cache(maxsize=16)
def photo(name):
    with Image.open(M/name) as img:
        return ImageOps.exif_transpose(img).convert("RGB")
def crop(name,zoom=1.,cx=.5,cy=.5):
    return ImageOps.fit(photo(name),(W,H),Image.Resampling.LANCZOS,bleed=max(0,(1-1/zoom)/2),centering=(cx,cy))
def inset(im,img,box):
    x,y,x2,y2=box
    im.paste(ImageOps.fit(img,(scale(x2-x),scale(y2-y)),Image.Resampling.LANCZOS),px(x,y))
def line_bezier(d,P,c,w=2,part=1):
    # Evaluate a real cubic at sub-pixel intervals and draw antialiased at 1080p.
    a,b,k,e=[np.array(p,dtype=float) for p in P]
    q=np.linspace(0,clamp(part),max(3,int(180*clamp(part))))[:,None]
    v=(1-q)**3*a+3*q*(1-q)**2*b+3*q*q*(1-q)*k+q**3*e
    ln(d,v,c,w)
    return tuple(v[-1])
def glow(d,x,y,r,strength,kind="amber"):
    col=(255,188,69) if kind=="amber" else (160,232,246)
    for dx in range(round(r),1,-2):
        disc(d,x,y,dx,(*col,round(16*strength*(1-dx/(r+2))**1.65)))
def handset(d,cx,cy,angle=0,size=1,color=COLD):
    p=[(-13,-12),(-8,-16),(-3,-8),(-7,-3),(-1,4),(4,7),(9,2),(16,8),(13,14),(7,17),(-3,12),(-13,2),(-17,-8)]
    t=math.radians(angle)
    poly(d,[(cx+size*(x*math.cos(t)-y*math.sin(t)),cy+size*(y*math.cos(t)+x*math.sin(t))) for x,y in p],color)
def ticks(d,x,y,color,L=16):
    ln(d,[(x,y+L),(x,y),(x+L,y)],color,2)
def use_round(d, x,y,n,state):
    disc(d,x,y,14,BLUE if state else "#A9BBE1")
    T(d,x,y-1,str(n),16,COLD,'bold','mm')
def tile(im,d,x,y,n,p,large=False):
    p=ease(p); y+=28*(1-p); adj=128 if large else 105
    poly(d,[(x+6,y+65),(x+adj+16,y+65),(x+adj+9,y+74),(x+3,y+77)],(16,30,68,34))
    rr(d,(x+4,y+6,x+adj+4,y+69),2,"#9791C1")
    rr(d,(x,y,x+adj,y+63),2,CREAM)
    ln(d,[(x+2,y+2),(x+adj-1,y+2)],"#FFFFFF",.75)
    for yy in (39,46,53):
        ln(d,[(x+12,y+yy),(x+min(adj-14,57+(yy%3)*9),y+yy)],"#B7BBD4",.7)
    rect(d,(x+7,y+6,x+10,y+21),BLUE)
    T(d,x+15,y+9,f"{n:02}",18,INK,'bold')
    ln(d,[(x+adj-24,y+31),(x+adj-11,y+31)],COB,2)
def desk_light(d,cx,cy,span=110):
    poly(d,[(cx-40,cy-26),(cx+span,cy-13),(cx+span+74,cy+63),(cx-9,cy+46)],(255,195,94,17))
    poly(d,[(cx-17,cy-22),(cx+span-31,cy-14),(cx+span,cy+35),(cx-1,cy+28)],(255,202,119,23))
def story(i,t,dur,im=None):
    kind=SHOTS[i][2]; p=clamp(t/max(.03,dur))
    if kind=="recognition":
        im=background("blue").copy(); d=draw(im)
        micro(d,50,45,"CONCEPTUAL DIAGRAM"); headline(d,49,81,"Feels familiar.",66)
        off=8*(1-ease(t/.48))
        geo=[(90,268),(404,267),(702,270)]
        for k,(x,y) in enumerate(geo):
            y+=off*(k+1)
            ln(d,[(x-7,y+111),(x+163,y+111)],"#28436A",1)
            active=ease((t-[0,.36,1.02][k])/.36)
            if k<2:
                rr(d,(x,y,x+157,y+94),8,("#174269" if k==0 else "#233E87"),"#4265B4")
            else:
                x+=10*(1-active); rr(d,(x,y,x+154,y+94),6,"#0F2346","#577A9D")
            if k==0:
                v=[]
                for j in range(13):
                    jj=j/12; x1=x+11+jj*134; y1=y+47+math.sin(j*2.35)*[9,15,12,23,3,14,30,13,22,32,14,5,0][j]
                    v.append((x1,y1))
                ln(d,v[:max(2,round(13*active))],LIME,2)
            elif k==1:
                for xx,yy,dx,dy in [(x+53,y+19,1,1),(x+107,y+19,-1,1),(x+53,y+73,1,-1),(x+107,y+73,-1,-1)]:
                    ln(d,[(xx,yy+dy*11),(xx,yy),(xx+dx*11,yy)],LIME if active>.65 else "#6893BC",2)
                disc(d,x+80,y+46,17,"#5778C9")
            else:
                if active>.68:
                    ln(d,[(x+47,y+41),(x+68,y+62),(x+111,y+25)],RED,4)
                    ln(d,[(x+47,y+66),(x+113,y+27)],"#FFAA7D",2)
            T(d,x,y+128,["Voice","Face","Identity"][k],24,COLD,'bold')
        T(d,51,488,"A familiar signal is not an identity check.",23,"#B9D2EA")
    elif kind=="transfers":
        im=background("paper").copy(); d=draw(im)
        micro(d,53,36,"HONG KONG  /  JANUARY 2024",INK)
        T(d,53,75,"The money moved.",51,INK,'bold')
        # Plate keyed to an actual count, not relative amounts.
        count_time=min(2.1,dur*.47); period=count_time/15
        for n in range(15):
            col=n%5; row=n//5
            tile(im,d,57+col*119,170+row*79,n+1,(t-n*period)/.22)
        ln(d,[(650,166),(666,166),(666,391),(650,391)],INK,1.6)
        if t>=count_time+.17:
            f=ease((t-count_time-.17)/.42)
            T(d,705,166,"15",75,INK,'bold')
            T(d,706,251,"transfers",27,INK,'medium')
            T(d,705,301-7*(1-f),"HK$200m",44,BLUE,'bold')
            T(d,710,357,"approx. total loss",20,INK,'normal')
        else:
            T(d,709,255,"1 slip",40,INK,'bold')
            T(d,709,303,"= 1 transfer",23,INK,'normal')
        source(d,56,488,"Sources: Hong Kong government, June 2024; police account reported by SCMP")
    elif kind=="cutaway":
        im=background("blue").copy(); d=draw(im)
        micro(d,45,38,"CASE EXPLAINER  /  RECONSTRUCTION")
        z=ease(t/.7)
        x=72-22*z
        # The dark glass changes which information it exposes; actual authorization stays visible below.
        poly(d,[(x+18,172),(596,113),(842,256),(335,351)],"#29528B")
        poly(d,[(x+18,176),(596,118),(842,262),(335,358)],"#86AFD9")
        poly(d,[(x+18,168-z*19),(596,109-z*19),(842,250-z*19),(335,344-z*19)],(29,68,130,248))
        poly(d,[(x+62,170-z*19),(589,119-z*19),(627,139-z*19),(97,193-z*19)],(192,225,249,58))
        T(d,187,154-z*15,"FAKE REQUEST",42,COLD,'bold')
        T(d,190,209-z*15,"On the call",22,"#ABC3E2")
        ln(d,[(161,287),(367,382),(850,298)],"#B7DAFD",2)
        poly(d,[(161,299),(368,401),(850,324),(850,298),(368,381),(161,287)],"#143E65")
        poly(d,[(161,300),(368,401),(850,324),(890,359),(367,456),(151,357)],"#E1CCB5")
        poly(d,[(161,304),(368,407),(850,332),(879,357),(368,451),(152,355)],"#F8EDDD")
        t2=ease((t-.18)/.77)
        P=[(385,399),(552,392),(680,363),(790,355)]
        at=line_bezier(d,P,"#B97B2E",3,t2)
        glow(d,*at,47,1-ease((t-1.0)/.4));disc(d,*at,4,AMB)
        desk_light(d,462,408,94)
        poly(d,[(175,358),(291,382),(302,352),(193,331)],"#F8EDDD")
        ln(d,[(192,344),(275,364)],"#C69E74",1)
        ln(d,[(193,351),(261,370)],"#C69E74",1)
        ln(d,[(276,374),(307,399),(340,399)],AMB,2)
        T(d,357,451,"REAL TRANSFER",36,COLD,'bold')
        source(d,50,502,"The request was impersonated. The employee authorized the transfers.",False)
    elif kind=="approve":
        im=background("ivory").copy(); d=draw(im)
        micro(d,54,39,"RECOMMENDED PROCEDURE  /  CONCEPTUAL DIAGRAM",IVY)
        T(d,52,79,"A second approval.",62,IVY,'bold')
        basey=270
        ln(d,[(0,434),(960,434)],"#BCCABE",1)
        for k,(x,name) in enumerate([(81,"Request"),(360,"Second approver"),(696,"Send")]):
            phase=ease((t-[0,.33,min(1.25,dur*.6)][k])/.38)
            shade=56+(k*15)
            poly(d,[(x+12,basey+64),(x+171,basey+64),(x+208,basey+91),(x+45,basey+91)],(28,66,52,36))
            rr(d,(x,basey-22,x+173,basey+59),5,["#3B5C53","#23473F","#B8C5AE"][k],"#759F8D")
            rr(d,(x,basey-27-phase*8,x+168,basey+49-phase*8),4, [MINT,"#F7F1E7","#D1EDDE"][k])
            if k==0:
                ln(d,[(x+36,basey-4),(x+133,basey-4)],IVY,2)
                ln(d,[(x+36,basey+14),(x+111,basey+14)],IVY,2)
            elif k==1:
                if phase>.25:
                    ln(d,[(x+65,basey+5),(x+80,basey+20),(x+118,basey-16)],IVY,4)
            else:
                ln(d,[(x+111,basey+7),(x+135,basey+7)],IVY if phase>.8 else "#97AF9E",3)
                ln(d,[(x+125,basey-1),(x+135,basey+7),(x+125,basey+15)],IVY if phase>.8 else "#97AF9E",3)
            T(d,x,basey+106,name,26,IVY,'bold')
            if k<2:
                q=ease((t-[.15,.85][k])/.44)
                at=line_bezier(d,[(x+176,basey+16),(x+221,basey+16),(x+234,basey-15),(x+280,basey-15)],"#2C7F69",3,q)
                if q<1:disc(d,*at,4,"#9DEAC9")
        source(d,53,493,"Keep the approver out of the original request channel.")
    elif kind=="end":
        im=background("cobalt").copy(); d=draw(im)
        micro(d,54,42,"AVERO  /  THE CALLBACK RULE")
        T(d,54,109,"Verify the request",74,COLD,'bold')
        T(d,54,198,"somewhere else.",74,LIME,'bold')
        # Split one conversation into closed original vs verified independent channel.
        ln(d,[(80,388),(288,388)],"#A8BFFD",2)
        disc(d,80,388,22,"#212E72"); handset(d,80,388,50,.6,"#C5CCF0")
        ln(d,[(288,380),(300,396)],RED,2)
        ln(d,[(302,380),(289,396)],RED,2)
        ln(d,[(321,388),(426,388)],"#6985CF",1.5)
        q=ease((t-.16)/.5)
        pt=line_bezier(d,[(510,388),(614,447),(628,334),(739,388)],LIME,3,q)
        if q<.99:disc(d,*pt,5,LIME)
        for x in (510,739):
            disc(d,x,388,22,"#172F94");handset(d,x,388,-10,.6,LIME)
        T(d,56,435,"End original call",22,COLD)
        T(d,487,435,"Call a number you already trust",22,COLD)
    elif kind=="evidence":
        im=background("paper").copy();d=draw(im)
        micro(d,42,37,"PRIMARY SOURCE",INK)
        T(d,42,85,"Hong Kong government",39,INK,'bold')
        T(d,44,138,"26 June 2024",23,INK,'normal')
        # The primary source is a real clipping, not reconstructed body text.
        x=43;y=205-round(11*ease(t/.45)); br=(x,y,x+868,y+227)
        rr(d,(x+9,y+10,x+883,y+241),4,(25,31,66,39))
        im.paste(ImageOps.contain(photo("case-page.png"),(scale(864),scale(220)),Image.Resampling.LANCZOS),px(x,y))
        # source quote is set below without inventing page chrome.
        micro(d,44,472,"Legislative Council reply  /  LCQ9",INK)
    elif kind in ("request","currency","proof","notes"):
        name=SHOTS[i][3]; panel=kind in ("currency","notes")
        if panel:
            im=background("ivory" if kind=="notes" else "ice").copy()
            inset(im,photo(name),(455,0,960,540))
            d=draw(im)
            poly(d,[(420,0),(477,0),(434,540),(401,540)],"#EFF2FC" if kind=="currency" else "#F5F0E7")
        else:
            im=crop(name,1+.11*ease(t/.45));d=draw(im)
            poly(d,[(0,0),(413,0),(506,540),(0,540)],(14,32,67,228))
        if kind=="request":
            micro(d,36,39,"ILLUSTRATION  /  NOT CASE FOOTAGE")
            T(d,36,225,"A confidential",49,COLD,'bold')
            T(d,36,286,"payment",49,COLD,'bold')
            ln(d,[(41,357),(255,357)],AMB,2)
            T(d,41,388,"The request sounds routine.",22,COLD,'normal')
        if kind=="currency":
            micro(d,50,47,"SAME LOSS  /  TWO CURRENCIES",INK)
            T(d,50,172,"HK$200m",54,INK,'bold')
            T(d,50,257,"≈ US$25m",54,BLUE,'bold')
            ln(d,[(53,238),(356,238)],"#A0AAD8",1)
            source(d,53,446,"Rounded USD equivalent, not a second loss.")
        if kind=="proof":
            micro(d,37,48,"WHAT THE SCREEN CAN'T TELL YOU")
            T(d,37,189,"A face isn't",55,COLD,'bold')
            T(d,37,257,"proof.",78,LIME,'bold')
            T(d,41,393,"Verify the request outside the call.",20,COLD)
        if kind=="notes":
            micro(d,51,50,"ILLUSTRATION  /  RECOMMENDED PROCEDURE",INK)
            T(d,50,144,"Use a number",49,IVY,'bold')
            T(d,50,209,"you already",49,IVY,'bold')
            T(d,50,273,"trust.",64,"#007D82",'bold')
            T(d,52,419,"Not the number in the request.",21,IVY)
    else:
        assert im is not None,kind
        d=draw(im)
        if kind!="harbour":
            label(d,"ILLUSTRATION  /  NOT CASE FOOTAGE" if kind in ("keyboard","call","question","return") else "ILLUSTRATION  /  RECOMMENDED PROCEDURE")
        if kind=="keyboard":
            # no graphic under the very first live frame.
            pass
        elif kind=="call":
            # Highlight connection, never classify the person pictured. Anchor along the stationary screen row.
            if t>.35:
                q=ease((t-.35)/.48)
                ln(d,[(326,390),(326,409),(326+265*q,409)],(247,244,235,229),2)
                T(d,327,420,"Ordinary video call",20,CREAM,'bold',)
        elif kind=="question":
            poly(d,[(0,295),(298,295),(355,540),(0,540)],(14,34,73,239))
            T(d,34,347,"Would you",37,COLD,'bold')
            T(d,34,398,"hang up?",42,LIME,'bold')
        elif kind=="harbour":
            for j in range(139):
                rect(d,(0,401+j,960,402+j),(10,36,61,round(1.48*j)))
            T(d,48,405,"Hong Kong",61,CREAM,'bold')
            T(d,51,481,"ARUP  /  JANUARY 2024",22,COLD)
            if t>.7:
                # The geographic anchor follows the live skyline, not a generic route.
                dx=4*math.sin(t*.8)
                ticks(d,352+dx,231,CREAM,18)
                ln(d,[(352+dx,248),(352+dx,330),(376,354)],(251,249,245,169),1)
                label(d,"VICTORIA HARBOUR",378,340,True)
        elif kind=="return":
            poly(d,[(581,332),(960,332),(960,540),(508,540)],(14,33,66,241))
            # Type follows the story turn with a short local reveal.
            f=ease(t/.3)
            T(d,622,371+6*(1-f),"The video",43,COLD,'bold')
            if t>.28:
                T(d,622,427,"was fake.",48,LIME,'bold')
        elif kind=="hangup":
            poly(d,[(0,359),(295,359),(330,540),(0,540)],(16,40,66,239))
            T(d,38,406,"End that call.",40,COLD,'bold')
            disc(d,43,483,12,RED);handset(d,43,483,58,.38,CREAM)
        elif kind=="callback":
            # Deliberately separate channel, with the transition travelling along desk edge.
            poly(d,[(535,349),(960,349),(960,540),(496,540)],(15,57,51,232))
            # Visible second channel, as an inset joined to the callback rather than a decoration.
            if t>.21:
                p=ease((t-.21)/.25); x=58-16*(1-p)
                inset(im,photo("callback-notes.jpg"),(x,116,x+249,257))
                d=draw(im)
                rr(d,(x-1,114,x+250,258),2,None,"#FAF6EF",2)
                label(d,"KNOWN CONTACT",x,261,True)
            T(d,598,386,"Call back",52,COLD,'bold')
            T(d,602,460,"on the known number",24,MINT)
            if t<.65:
                q=ease(t/.65); ln(d,[(537,350),(537+362*q,350)],MINT,2)
        elif kind=="resolution":
            poly(d,[(491,440),(960,440),(960,540),(475,540)],(16,40,66,231))
            T(d,535,470,"Don't try to spot the fake.",27,COLD,'bold')
    # No rapid flashing, and no applied face or document blur.
    return im

def transc_frames(words_path):
    a=json.load(open(words_path))
    actual=a["duration_seconds"]; spoken=a["words"]; aligned=[q for q in spoken if q["start"] is not None]
    assert len(aligned)/len(spoken)>=.94 and 42<actual<70,(actual,len(aligned),len(spoken))
    last=max(float(q["end"]) for q in aligned)
    first=min(float(q["start"]) for q in aligned)
    # Keep English voice, with modest tempo correction if needed. Leave a readable hold at the end.
    cadence=(last-first)/57.15
    timebias=.30-first/cadence
    assert .80<cadence<1.17,(actual,cadence,last,first)
    tokens=[q["word"] for q in spoken]
    cuts=[0]; before=0
    for anchor,*_ in SHOTS[1:]:
        a_parts=re.findall(r"[\w]+(?:'[\w]+)*",anchor)
        hits=[k for k in range(before+1,len(tokens)) if tokens[k:k+len(a_parts)]==a_parts]
        assert hits,anchor
        before=hits[0]; q=spoken[before]
        if q["start"] is None:
            q=next(m for m in spoken[before:] if m["start"] is not None)
        cuts.append(max(cuts[-1]+13,round((q["start"]/cadence+timebias)*30)))
    cuts.append(1800)
    assert cuts==sorted(set(cuts))
    return cuts,cadence,timebias,a

def ranges(cuts):
    weights=[1.0+.67*(q[1]=="gfx")+.17*(q[1]=="still") for q in SHOTS]
    w=np.repeat(weights,np.diff(cuts)); totals=np.r_[0,np.cumsum(w)]
    assert len(w)==1800
    b=[0]+[int(np.searchsorted(totals,i*totals[-1]/20)) for i in range(1,20)]+[1800]
    return [[int(a),int(e)] for a,e in zip(b,b[1:])]
def start_reader(i,local,length):
    name=SHOTS[i][3]; off,speed=SHOTS[i][4:6]
    seek=max(0,off+local/30*speed)
    cmd=['ffmpeg','-loglevel','error','-ss',str(seek),'-threads','2','-i',str(M/name),'-an','-vf',f'setpts=PTS/{speed},fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,tpad=stop_mode=clone:stop_duration=6','-frames:v',str(length),'-pix_fmt','rgb24','-f','rawvideo','-threads','2','-']
    return subprocess.Popen(cmd,stdout=subprocess.PIPE)
def preview(dest,cut):
    dest.mkdir(parents=True,exist_ok=True)
    for i,rec in enumerate(SHOTS):
        dur=(cut[i+1]-cut[i])/30
        t=min(max(.26,dur*.66),max(.01,dur-.035))
        if rec[2]=="transfers":t=max(t,dur*.88)
        im=None
        if rec[1]=="live":
            p=start_reader(i,round(t*30),1); a=p.stdout.read(W*H*3);p.wait()
            assert len(a)==W*H*3,rec
            im=Image.frombytes("RGB",(W,H),a)
        im=story(i,t,dur,im)
        im.resize((768,432),Image.Resampling.LANCZOS).save(dest/f"{i:02}-{rec[2]}.jpg",quality=94)
def render(cut,lo,hi,out):
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-an','-c:v','libx264','-preset','veryfast','-threads','3','-crf','19','-maxrate','2500k','-bufsize','3600k','-pix_fmt','yuv420p','-x264-params','keyint=60:min-keyint=24:scenecut=40:colorprim=bt709:transfer=bt709:colormatrix=bt709','-movflags','+faststart',out]
    enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i,rec in enumerate(SHOTS):
        a,b=max(lo,cut[i]),min(hi,cut[i+1])
        if b<=a:continue
        real=rec[1]=="live"
        reader=start_reader(i,a-cut[i],b-a) if real else None
        dur=(cut[i+1]-cut[i])/30
        for j in range(a,b):
            im=None
            if real:
                v=reader.stdout.read(W*H*3)
                assert len(v)==W*H*3,(i,j,len(v))
                im=Image.frombytes("RGB",(W,H),v)
            im=story(i,(j-cut[i])/30,dur,im)
            # Meaningful match cut: original call's controlled closure gives way to independent contact.
            if i in (4,9,13,17) and j-cut[i]<5:
                x=round(945*(1-ease((j-cut[i]+1)/5)))
                if x>0: poly(draw(im),[(0,0),(x,0),(max(0,x-85),540),(0,540)],"#102842")
            enc.stdin.write(im.tobytes())
        if reader is not None:
            assert reader.wait()==0
    enc.stdin.close()
    assert enc.wait()==0
def main():
    mode=sys.argv[1]
    if mode=="proof": return preview(Path(sys.argv[2]),[round(x*30) for x in PREVIEW]+[1800] if len(sys.argv)<4 else transc_frames(sys.argv[3])[0])
    cuts,tempo,offset,a=transc_frames(sys.argv[2])
    if mode=="plan":
        out={"cuts":cuts,"ranges":ranges(cuts),"tempo":tempo,"offset":offset,
             "categories":{k:sum(cuts[i+1]-cuts[i] for i,q in enumerate(SHOTS) if q[1]==k) for k in ('live','still','gfx')}}
        print(json.dumps(out))
    if mode=="render":
        lo,hi=int(sys.argv[3]),int(sys.argv[4])
        assert [lo,hi] in ranges(cuts)
        render(cuts,lo,hi,sys.argv[5])
if __name__=="__main__":main()
