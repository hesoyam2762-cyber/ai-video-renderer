from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
from pathlib import Path
import math, json, sys, subprocess
from functools import lru_cache
P=Path(sys.argv[1]); spec=json.loads(Path(sys.argv[2]).read_text()); out=Path(sys.argv[3])
first,last=map(int,sys.argv[4:6]); W,H=1920,1080
for d in ['fg','bg','render']:(out/d).mkdir(parents=True,exist_ok=True)
navy=(16,40,66);white=(250,246,239);ice=(164,232,240);amber=(255,188,69);violet=(189,177,244);cobalt=(54,88,238);black=(5,14,25)
def sat(x):return min(1,max(0,x))
def ease(x):x=sat(x);return x*x*(3-2*x)
def mix(a,b,x):return tuple(round(y+(z-y)*x) for y,z in zip(a,b))
@lru_cache(maxsize=60)
def font(size,weight='Regular'):
    f=ImageFont.truetype(str(P/'plex.ttf'),size);f.set_variation_by_name(weight);return f
def txt(d,xy,s,size,color=white,weight='Regular',anchor=None):d.text(xy,s,font=font(size,weight),fill=color,anchor=anchor)
def base(a,b,spot=0):
    im=Image.new('RGB',(480,270)); im.putdata([mix(a,b,sat((x/480*.9+y/270*1.1)/2+spot)) for y in range(270) for x in range(480)])
    return im.resize((W,H),Image.Resampling.BICUBIC)
navybg=base((29,64,100),black); darkbg=base(navy,(9,15,34)); lightbg=base(white,(218,229,242))
def fade(d,t,where=(166,920)):txt(d,where,t,31,(250,246,239,235),'Medium')
def ghost(im,xy,rad,col,strength):
    x,y=map(int,xy);r=int(rad); g=Image.new('RGBA',(r*6,r*6)); h=ImageDraw.Draw(g);h.ellipse((2*r,2*r,4*r,4*r),fill=(*col,int(strength)));g=g.filter(ImageFilter.GaussianBlur(r/2)); im.alpha_composite(g,(x-3*r,y-3*r))
def line(d,xy,c,w=3):d.line(xy,fill=c,width=w,joint='curve')
def video(tag,a,b,offset,soft=False):
    fil=str(P/(tag+'.mp4'))
    vf='fps=30,scale=960:540'
    if soft:vf+=',gblur=sigma=9'
    f=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-ss',str(offset+a/30),'-i',fil,'-vf',vf,'-frames:v',str(b-a+1),'-an','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    try:
        for i in range(a,b+1):
            buf=f.stdout.read(960*540*3); assert len(buf)==960*540*3,(tag,i)
            yield Image.frombytes('RGB',(960,540),buf).resize((W,H),Image.Resampling.BICUBIC)
    finally:
        _=f.wait()
def cover(im,t): # smooth high-resolution crop, only for the documentary photograph
    sw,sh=im.size;k=1+0.075*ease(t)
    h=int(sh/k);w=int(h*W/H);cx=int(sw*(.52+.018*ease(t)))
    return im.crop((cx-w//2,(sh-h)//2,cx+w//2,(sh+h)//2)).resize((W,H),Image.Resampling.LANCZOS)
def band(im,h=283,top=False):
    layer=Image.new('RGBA',(W,h)); layer.putalpha(Image.new('L',(W,h)))
    alpha=Image.new('L',(1,h));alpha.putdata([int(194*(1-i/h)**1.6) if top else int(194*(i/h)**1.6) for i in range(h)])
    layer=Image.new('RGBA',(W,h),black+(0,));layer.putalpha(alpha.resize((W,h)));im.alpha_composite(layer,(0,0 if top else H-h))
def quarter(d,total,offset=0):
    for i in range(total):
        x=118+i*111;y=441+offset
        c=ice if i%5!=4 else white
        d.rounded_rectangle((x,y,x+72,y+265),radius=18,fill=(*c,35),outline=(*c,100),width=2)
def handset(d,x,y,k=1):
    d.rounded_rectangle((x+15,y+22,x+335*k+15,y+700*k+23),radius=42,fill=(0,0,0,150))
    d.rounded_rectangle((x,y,x+335*k,y+700*k),radius=42,fill=(6,17,29,255),outline=(126,169,200,215),width=3)
    d.rounded_rectangle((x+12,y+15,x+335*k-12,y+700*k-16),radius=34,fill=(26,54,78,255))
def cub(a,b,c,d,t):
    p=1-t
    return tuple(p**3*a[i]+3*p*p*t*b[i]+3*p*t*t*c[i]+t**3*d[i] for i in range(2))
def curve(d,path,t,col,w):
    s=[cub(*path,i/120) for i in range(round(120*t)+1)]
    if len(s)>1:line(d,s,col,w)
    return s[-1]
E=spec['events']; photo=Image.open(P/'sydney.jpg').convert('RGB')
for scene in spec['scenes']:
    lo,hi=scene['start'],scene['stop'];tag=scene['tag'];start,stop=max(first,lo),min(last,hi-1)
    if stop<start:continue
    V=video('hk',start-lo,stop-lo,.7) if tag=='harbor' else video('desk',start-lo,stop-lo,1.0,True) if tag=='desk' else None
    K=hi-lo
    for f in range(start,stop+1):
        p=f-lo;t=p/max(K-1,1);u=ease(p/18);im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);bg=navybg
        if tag=='harbor':
            bg=next(V)
            if p>=9:
                band(im,380);txt(d,(118,827+int((1-u)*30)),'HONG KONG',98,(*white,int(u*255)),'SemiBold')
                txt(d,(124,953),'VICTORIA HARBOUR',27,(*ice,int(u*255)),'Medium')
        elif tag=='call':
            # Authored, anonymous silhouettes on a perspective screen, not a reconstruction of actual people.
            screen=base((39,69,106),(13,24,43)).resize((1050,610)).convert('RGBA'); sd=ImageDraw.Draw(screen)
            for i,(x,y) in enumerate([(62,93),(523,93),(62,329),(523,329)]):
                C=[(74,114,172),(64,119,123),(94,83,151),(69,99,128)][i]
                tile=base(mix(C,white,.28),mix(C,black,.55)).resize((420,196)).convert('RGBA')
                td=ImageDraw.Draw(tile);hx=[185,275,116,227][i]+round(math.sin(p*.035+i)*5);hy=[67,47,83,54][i];rs=[35,44,26,38][i]
                shade=mix(C,black,.64); rim=mix(C,ice,.47)
                td.ellipse((hx-rs,hy-rs,hx+rs,hy+rs+10),fill=(*shade,255),outline=(*rim,210),width=2)
                td.rounded_rectangle((hx-int(rs*2.35),hy+rs+10,hx+int(rs*2.35),211),radius=rs,fill=(*shade,255))
                screen.alpha_composite(tile,(x,y))
                sd.line((x+16,y+170,x+58,y+170),fill=(184,209,221),width=2)
            v=.58+math.exp(-((p-24)/15)**2)*.40
            sd.rounded_rectangle((59,90,485,292),radius=15,outline=(*ice,round(v*255)),width=5)
            sheen=Image.new('RGBA',screen.size); sh=ImageDraw.Draw(sheen)
            sh.polygon([(820,0),(922,0),(987,450),(948,562),(865,309)],fill=(153,206,228,27))
            sheen=sheen.filter(ImageFilter.GaussianBlur(24));screen.alpha_composite(sheen);sd=ImageDraw.Draw(screen)
            txt(sd,(59,28),'ILLUSTRATIVE CALL',30,ice,'Medium')
            xy=(447-int(p*.20),220-int(p*.06))
            screen=screen.rotate(-6,Image.Resampling.BICUBIC,expand=True)
            bg=base((54,72,93),(10,22,42))
            ghost(im,(248,695),269,(151,102,67),74)
            ghost(im,(1066,640),210,(44,91,184),91)
            d.polygon([(196,827),(1513,924),(1775,816),(429,734)],fill=(4,13,22,201))
            d.polygon([(414,186),(1550,301),(1505,919),(360,802)],fill=(6,14,24,255),outline=(90,142,167,255),width=3)
            im.alpha_composite(screen,xy)
            d=ImageDraw.Draw(im)
            d.polygon([(370,782),(1521,894),(1498,916),(353,802)],fill=(9,23,39,255))
            txt(d,(112,990),'RECONSTRUCTION  /  NOT THE ACTUAL CALL',34,white,'Medium')
        elif tag=='desk':
            bg=next(V);d.rectangle((0,0,W,H),fill=(8,22,39,74))
            txt(d,(118,95),'RECONSTRUCTION  /  STOCK FOOTAGE',32,white,'Medium')
            y=663
            txt(d,(126,y),'LOOKS RIGHT.',86,white,'SemiBold')
            if p>int(K*.46):
                txt(d,(129,765),'SOUNDS RIGHT.',68,ice,'SemiBold')
                d.rounded_rectangle((130,868,130+int(380*ease((p-K*.46)/11)),873),radius=2,fill=ice)
        elif tag=='transfers':
            txt(d,(118,134),'ARUP  /  HONG KONG, 2024',37,ice,'Medium')
            quarter(d,15)
            for i in range(15):
                age=p-2-i*2.35
                if age<0:continue
                x=118+i*111; c=mix((49,93,119),amber,ease(age/9))
                d.rounded_rectangle((x,441,x+72,706),radius=18,fill=c)
                if 0<=age<8:ghost(im,(x+36,443),27,amber,117)
            txt(d,(120,795),'15 TRANSFERS',67,white,'SemiBold')
            txt(d,(124,899),'ONE MARK PER TRANSFER  /  NOT AMOUNTS',34,ice,'Medium')
            if f>=E['hkd']:
                txt(d,(117,240),'HK$200 MILLION',103,white,'SemiBold')
            if f>=E['usd']:
                txt(d,(1350,795),'≈ US$25M',56,ice,'Medium')
        elif tag=='reveal':
            bg=darkbg;ghost(im,(1331,530),240,(51,116,193),77)
            d=ImageDraw.Draw(im)
            handset(d,1128,180,.92)
            txt(d,(1171,235),'INCOMING CALL',27,ice,'Medium')
            d.ellipse((1215,324,1340,449),fill=(21,43,69),outline=(172,204,217),width=2)
            d.ellipse((1254,345,1301,392),fill=(137,175,207))
            d.rounded_rectangle((1235,399,1322,445),radius=25,fill=(137,175,207))
            txt(d,(1280,539),'IDENTITY',29,ice,'Medium',anchor='mm')
            fadein=ease((f-E['unreal'])/12)
            q=mix((106,135,162),amber,fadein)
            d.rounded_rectangle((1164,584,1394,661),radius=14,fill=(8,21,34),outline=(*q,233),width=3)
            txt(d,(1280,621),'UNVERIFIED',34,q,'SemiBold',anchor='mm')
            txt(d,(137,363),'FAMILIAR',114,white,'SemiBold')
            if f>=E['unreal']:txt(d,(136,507),'ISN’T VERIFIED.',89,ice,'SemiBold')
            txt(d,(141,953),'ILLUSTRATION',27,white,'Medium')
        elif tag=='sydney':
            bg=cover(photo,t); band(im)
            txt(d,(111,831),'ARUP',116,white,'SemiBold')
            txt(d,(115,940),'SYDNEY OPERA HOUSE  /  STRUCTURAL ENGINEERING',35,ice,'Medium')
            txt(d,(116,996),'ARUP PROJECT  /  NOT THE INCIDENT SITE',34,white,'Medium')
        elif tag=='evidence':
            bg=base((126,151,179),(18,43,67))
            doc=Image.new('RGBA',(1320,800),white+(255,)); dd=ImageDraw.Draw(doc)
            g=Image.effect_noise((660,400),11).resize(doc.size)
            grain=Image.new('RGBA',doc.size,(53,39,23,0));grain.putalpha(g.point(lambda a:int(a*.045)));doc.alpha_composite(grain)
            txt(dd,(75,61),'HONG KONG LEGISLATIVE COUNCIL',33,navy,'SemiBold')
            txt(dd,(75,117),'26 JUNE 2024  /  EDITORIAL SOURCE SUMMARY',29,(30,76,103),'Medium')
            line(dd,[(75,195),(1245,195)],(111,157,179),2)
            txt(dd,(75,248),'What police reported',93,navy,'SemiBold')
            dd.rectangle((67,396,1130,461),fill=(229,208,156))
            txt(dd,(79,390),'The employee made the transfers, police said.',48,navy,'Medium')
            txt(dd,(79,528),'Investigators believed the call used prerecorded footage.',40,navy)
            line(dd,[(75,675),(1245,675)],(111,157,179),2)
            txt(dd,(75,720),'SOURCE LINK IN DESCRIPTION',28,(30,76,103),'Medium')
            k=.92+.10*ease(p/19)
            doc=doc.resize((round(1320*k),round(800*k)),Image.Resampling.LANCZOS).rotate(-4+2*u,Image.Resampling.BICUBIC,expand=True)
            pos=(248-int(u*38),153-int(u*73)); shadow=Image.new('RGBA',doc.size,(1,10,19,0))
            shadow.putalpha(doc.getchannel('A').point(lambda a:int(a*.60)).filter(ImageFilter.GaussianBlur(24)))
            im.alpha_composite(shadow,(pos[0]+30,pos[1]+36));im.alpha_composite(doc,pos)
        elif tag=='scale':
            bg=lightbg; handset(d,142,190,.93)
            txt(d,(201,252),'A MESSAGE',27,ice,'Medium')
            for i,h in enumerate([153,206,132,180]):
                y=335+i*108
                d.rounded_rectangle((193,y,193+h,y+52),radius=16,outline=(131,188,208,240),width=2,fill=(42,73,109,245))
            path=[(471,495),(706,490),(896,358),(1178,349)]
            path2=[(471,495),(704,498),(952,642),(1178,648)]
            for j,path_ in enumerate([path,path2]):
                curve(d,path_,1,(141,166,200),3)
                pt=curve(d,path_,ease((p-4-j*10)/35),cobalt if j==0 else (3,108,115),6)
                if p>=4+j*10:
                    ghost(im,pt,30,cobalt if j==0 else (3,108,115),95)
                    x,y=pt;d.ellipse((x-8,y-8,x+8,y+8),fill=white,outline=navy,width=2)
            txt(d,(1240,310),'IMPERSONATION',53,navy,'SemiBold')
            txt(d,(1240,610),'AI ASSISTANCE',53,navy,'SemiBold')
            if f>=E['crack']:
                txt(d,(572,842),'Did AI crack the bank vault?',69,navy,'SemiBold')
        elif tag=='split':
            d.polygon([(0,0),(1078,0),(881,H),(0,H)],fill=(9,37,62,255))
            line(d,[(1078,0),(881,1080)],(157,212,235,180),3)
            if f>=E['korea']:
                txt(d,(135,302),'DATA',118,ice,'SemiBold')
                txt(d,(143,450),'EXPOSED',75,white,'Medium')
                txt(d,(144,590),'SOUTH KOREA',37,ice,'Medium')
            if f>=E['money']:
                ghost(im,(1443,555),169,amber,72);d=ImageDraw.Draw(im)
                txt(d,(1085,302),'MONEY',118,amber,'SemiBold')
                txt(d,(1092,450),'TRANSFERRED',74,white,'Medium')
                txt(d,(1093,590),'ARUP CASE',37,amber,'Medium')
            txt(d,(130,888),'TWO DIFFERENT RISKS',62,white,'SemiBold')
        bg.save(out/'bg'/f'b{f:06d}.png',compress_level=1)
        im.save(out/'fg'/f'f{f:06d}.png',compress_level=1)
