from PIL import Image,ImageDraw,ImageFont,ImageFilter
import cv2,numpy as np
from pathlib import Path
from functools import lru_cache
import sys,math,json,subprocess
P=Path(sys.argv[1]); spec=json.loads(Path(sys.argv[2]).read_text()); out=Path(sys.argv[3])
first,last=map(int,sys.argv[4:6]); W,H=1920,1080
for d in ['fg','bg','render']:(out/d).mkdir(parents=True,exist_ok=True)
navy=(16,40,66);white=(250,246,239);ice=(164,232,240);amber=(255,188,69);violet=(189,177,244);cobalt=(54,88,238);black=(5,14,25)
cv2.setNumThreads(3)
def sat(x):return max(0,min(1,x))
def ease(x):x=sat(x);return x*x*(3-2*x)
def mix(a,b,x):return tuple(round(y+(z-y)*x) for y,z in zip(a,b))
@lru_cache(maxsize=60)
def font(size,weight='Regular'):
    f=ImageFont.truetype(str(P/'plex.ttf'),size);f.set_variation_by_name(weight);return f
def text(d,xy,s,size,color=white,weight='Regular',anchor=None):d.text(xy,s,font=font(size,weight),fill=color,anchor=anchor)
def bg_gradient(ca,cb):
    a=np.linspace(0,1,540)[:,None,None]*.7+np.linspace(0,1,960)[None,:,None]*.3
    return Image.fromarray((np.array(ca)*(1-a)+np.array(cb)*a).astype('uint8')).resize((W,H),Image.Resampling.BICUBIC)
plate_bg=bg_gradient((33,63,93),(10,22,47)); cream=bg_gradient((254,249,239),(231,223,203))
def faint(im,x,y,r,color,strength=105):
    x,y,r=map(int,(x,y,r));g=Image.new('RGBA',(6*r,6*r))
    ImageDraw.Draw(g).ellipse((2*r,2*r,4*r,4*r),fill=(*color,strength))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(r/2)),(x-3*r,y-3*r))
def band(im,h=278,top=False):
    arr=np.linspace(130,0,h) if top else np.linspace(0,182,h)
    alpha=Image.fromarray(np.int64(arr).astype('uint8').reshape((h,1))).resize((W,h))
    layer=Image.new('RGBA',(W,h),black+(0,));layer.putalpha(alpha);im.alpha_composite(layer,(0,0 if top else H-h))
def mask_private(bg,folder,p):
    # Local defocus preserves actual motion, bezel lighting and the rest of the photograph.
    x=Image.new('L',(W,H));a=ImageDraw.Draw(x)
    if folder=='call' and p>=67:
        at=sat((p-73)/45)
        a.rounded_rectangle((1310+int(380*at),205-int(15*at),1710+int(100*at),653-int(36*at)),radius=34,fill=255)
    if folder=='conclusion':
        a.polygon([(539,564),(918,317),(1090,409),(877,712),(698,748)],fill=255)
    return Image.composite(bg.filter(ImageFilter.GaussianBlur(24)),bg,x.filter(ImageFilter.GaussianBlur(21)))
def filmlabel(im,t,sub="",pos=(85,905)):
    band(im);d=ImageDraw.Draw(im);x,y=pos
    text(d,(x,y),t,59,white,'SemiBold')
    if sub:text(d,(x+3,y+79),sub,36,ice,'Medium')
def rawvideo(scene,a,b):
    name=scene['media'];offset=scene['offset']+a/30
    ff=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-ss',str(offset),'-i',str(P/name),'-vf','fps=30,scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080','-frames:v',str(b-a+1),'-an','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    try:
        for i in range(a,b+1):
            data=ff.stdout.read(W*H*3)
            assert len(data)==W*H*3,(name,i)
            yield Image.frombytes('RGB',(W,H),data)
    finally:
        _=ff.wait()
def quad_sort(pts):
    pts=np.asarray(pts,np.float32)
    center=pts.mean(axis=0); ang=np.arctan2(pts[:,1]-center[1],pts[:,0]-center[0])
    pts=pts[np.argsort(ang)]
    return np.roll(pts,-int(np.argmin(np.sum(pts,axis=1))),axis=0).astype(np.float32)
def location(bg,kind):
    frame=np.asarray(bg.resize((960,540),Image.Resampling.BILINEAR))
    hsv=cv2.cvtColor(frame,cv2.COLOR_RGB2HSV); bright=hsv[:,:,2]
    allowed=np.zeros((540,960),np.uint8)
    if kind=='call':
        allowed[:367,95:605]=255
        raw=(bright>151)&((hsv[:,:,1]<87)|((hsv[:,:,0]>=72)&(hsv[:,:,0]<=121)))
    else:
        allowed[38:465,286:572]=255
        raw=(bright>188)&(hsv[:,:,1]<72)
    Q=np.array(raw,dtype=np.uint8)*255
    Q=cv2.bitwise_and(Q,allowed)
    Q=cv2.morphologyEx(Q,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    curves=cv2.findContours(Q,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]
    assert curves
    c=max(curves,key=cv2.contourArea)
    assert cv2.contourArea(c)>(20000 if kind=='call' else 13000),(kind,cv2.contourArea(c))
    hull=cv2.convexHull(c)
    for epsilon in [.015,.021,.027,.035,.042]:
        approx=cv2.approxPolyDP(hull,epsilon*cv2.arcLength(hull,True),True)
        if len(approx)==4:break
    else: approx=cv2.boxPoints(cv2.minAreaRect(c))
    q=quad_sort(approx.reshape(4,2))*2.
    w=max(np.linalg.norm(q[0]-q[1]),np.linalg.norm(q[2]-q[3]));h=max(np.linalg.norm(q[0]-q[3]),np.linalg.norm(q[1]-q[2]));assert w>195 and h>190,(kind,w,h)
    return q,cv2.resize(Q,(W,H),interpolation=cv2.INTER_LINEAR)
def grounded(surface,bg,kind,frame):
    q,mask=location(bg,kind)
    if track: q=np.asarray(track[str(frame)],np.float32)
    hh,ww=surface.height,surface.width
    map_=cv2.getPerspectiveTransform(np.float32([[0,0],[ww-1,0],[ww-1,hh-1],[0,hh-1]]),q)
    flat=cv2.warpPerspective(np.asarray(surface),map_,(W,H),flags=cv2.INTER_CUBIC)
    alpha=flat[:,:,3].astype(np.float32)*(mask.astype(np.float32)/255)
    flat[:,:,3]=np.clip(alpha*.966,0,255).astype('uint8')
    return Image.fromarray(flat),q
def cubic(a,b,c,d,p):
    q=1-p; return tuple(q*q*q*a[k]+3*q*q*p*b[k]+3*q*p*p*c[k]+p*p*p*d[k] for k in range(2))
def path(d,q,amt,col,w=4):
    p=[cubic(*q,i/150) for i in range(int(150*sat(amt))+1)]
    if len(p)>1:d.line(p,fill=col,width=w,joint='curve')
    return p[-1]
def native(surface,amount=.04,at=(.5,.5)):
    factor=1+amount;size=(round(W*factor),round(H*factor));x=round((size[0]-W)*at[0]);y=round((size[1]-H)*at[1])
    return surface.resize(size,Image.Resampling.LANCZOS).crop((x,y,x+W,y+H)),(factor,x,y)
def physical_point(pt,z):
    k,x,y=z;return (pt[0]*k-x,pt[1]*k-y)
E=spec['events']
physical=json.loads((P/'physical.json').read_text()); count=Image.open(P/'count.png').convert('RGB');vault=Image.open(P/'vault.png').convert('RGB'); arup=Image.open(P/'arup.png').convert('RGBA'); arup.thumbnail((778,235),Image.Resampling.LANCZOS)
tracks=P/'screen-tracks.json'
if '--scan-tracks' in sys.argv:
    data={}
    for s in spec['scenes']:
        if s['tag'] not in ('call','phone'):continue
        samples=np.array([location(b,s['tag'])[0] for b in rawvideo(s,0,s['stop']-s['start']-1)])
        smoothed=np.array([np.average(samples[np.clip(np.arange(i-2,i+3),0,len(samples)-1)],weights=[1,2,4,2,1],axis=0) for i in range(len(samples))])
        assert np.max(np.abs(smoothed-samples))<14, s['tag']
        data.update({str(s['start']+i):q.round(3).tolist() for i,q in enumerate(smoothed)})
    tracks.write_text(json.dumps(data,separators=(',',':')))
    raise SystemExit(0)
track=json.loads(tracks.read_text()) if tracks.exists() else {}
for scene in spec['scenes']:
    lo,hi=scene['start'],scene['stop'];tag=scene['tag'];start,stop=max(first,lo),min(last,hi-1)
    if stop<start:continue
    V=rawvideo(scene,start-lo,stop-lo) if scene['media'] else None
    K=hi-lo
    for f in range(start,stop+1):
        p=f-lo;t=p/max(K-1,1);u=ease(p/13)
        im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
        bg=next(V) if V is not None else plate_bg
        if tag=='harbor':
            if p>7:
                band(im,290);d=ImageDraw.Draw(im)
                text(d,(114,874+int((1-u)*30)),'HONG KONG',80,(*white,int(u*255)),'SemiBold')
                text(d,(119,980),'VICTORIA HARBOUR',31,(*ice,int(u*255)),'Medium')
        elif tag=='call':
            # Paint onto the tracked screen plane. Leave the bezel, the hands and the desk in the original footage.
            surface=Image.new('RGBA',(850,570),(9,25,52,255));sd=ImageDraw.Draw(surface)
            colors=[(53,99,150),(58,110,118),(94,76,151)]
            starts=[lo,E['colleagues'],E['colleagues']+10]
            for i,(x,y,w,h) in enumerate([(31,80,480,403),(538,81,282,179),(538,282,282,200)]):
                age=ease((f-starts[i])/10)
                if i==0: age=1
                c=mix((25,51,75),colors[i],age)
                sd.rounded_rectangle((x,y,x+w,y+h),radius=15,fill=c)
                if age>.03:
                    # Anonymized silhouettes, not cloned likenesses or a copy of a real interface.
                    r=53 if i==0 else 31;k=x+w*.53;z=y+h*.38
                    sd.ellipse((k-r,z-r,k+r,z+r),fill=(21,43,70),outline=mix(c,ice,.7),width=2)
                    sd.rounded_rectangle((k-r*2,z+r+17,k+r*2,y+h-10),radius=r,fill=(18,43,69))
                    if i==0:sd.rounded_rectangle((x+1,y+1,x+w-1,y+h-1),radius=16,outline=mix(c,ice,.55+math.exp(-((p-13)/12)**2)*.40),width=4)
            sd.rectangle((0,0,850,55),fill=(11,28,47))
            text(sd,(23,12),'CALL RECONSTRUCTION',27,ice,'Medium')
            if f>=E['confidential']:
                age=ease((f-E['confidential'])/9)
                sd.rounded_rectangle((48,445,797,534),radius=13,fill=(12,28,47,247))
                sd.rounded_rectangle((49,467,52+int(37*age),509),radius=3,fill=amber)
                text(sd,(106,471),'CONFIDENTIAL PAYMENT REQUEST',35,white,'SemiBold')
            sheen=Image.new('RGBA',surface.size);q=ImageDraw.Draw(sheen)
            q.polygon([(662,0),(750,0),(822,555),(733,555)],fill=(198,235,255,36))
            surface.alpha_composite(sheen.filter(ImageFilter.GaussianBlur(23)))
            overlay,q=grounded(surface,bg,tag,f);im.alpha_composite(overlay);d=ImageDraw.Draw(im);bg=mask_private(bg,tag,p)
            d.rounded_rectangle((60,65,667,122),radius=29,fill=(11,33,55,224));text(d,(86,76),'RECONSTRUCTION  /  NOT THE ACTUAL CALL',29,white,'Medium')
        elif tag=='phone':
            surface=Image.new('RGBA',(350,700),(15,39,66,255));sd=ImageDraw.Draw(surface)
            text(sd,(175,97),'THE FACE',46,white,'SemiBold','mm')
            # Layered mask, then a different audio treatment on the same handset plane.
            if f<E['sounds']:
                r=56;sd.ellipse((175-r,297-r,175+r,297+r),fill=(39,77,111),outline=ice,width=4)
                sd.arc((68,327,282,538),183,357,fill=white,width=7)
            else:
                text(sd,(175,174),'THE VOICE',46,ice,'SemiBold','mm')
                pts=[]
                for x in range(14,337):
                    gain=math.sin(math.pi*x/350)**2
                    y=362+70*gain*math.sin(x*.09-p*.42)*(0.35+0.65*math.sin(x*.021)**2)
                    pts.append((x,y))
                sd.line(pts,fill=ice,width=4,joint='curve')
                text(sd,(176,526),'SOUNDS RIGHT',39,white,'Medium','mm')
            overlay,q=grounded(surface,bg,tag,f);im.alpha_composite(overlay);d=ImageDraw.Draw(im)
            text(d,(107,955),'ILLUSTRATION',39,white,'Medium')
        elif tag=='gesture':
            band(im);d=ImageDraw.Draw(im)
            text(d,(98,908),'THE PAYMENT GOES OUT.',66,white,'SemiBold')
            text(d,(100,996),'ILLUSTRATIVE FOOTAGE',30,ice,'Medium')
            path(d,[(1221,714),(1320,735),(1490,748),(1610,750)],ease((p-5)/10),ice,4)
        elif tag=='count':
            bg,z=native(count,.037*ease((p-10)/20),(.66,.38));d=ImageDraw.Draw(im)
            text(d,(102,205),'15',177,navy,'SemiBold')
            text(d,(112,416),'TRANSFERS',60,navy,'Medium')
            text(d,(114,523),'ONE LIGHT PER TRANSFER',29,navy,'Medium')
            text(d,(115,572),'NOT EQUAL AMOUNTS',29,navy)
            for i,(x,y) in enumerate(physical['count']):
                age=p-2-i*2.7
                if age<0:continue
                x,y=physical_point((x,y),z);v=ease(age/4)
                faint(im,x,y,18,amber,round(138*v));d=ImageDraw.Draw(im)
                d.rounded_rectangle((x-8,y-2.6,x+8,y+2.6),radius=2.3,fill=(*mix(white,amber,.40),round(255*v)))
            if f>=E['hkd']:
                v=ease((f-E['hkd'])/8)
                text(d,(106,722+int((1-v)*19)),'HK$200M',104,(*navy,int(v*255)),'SemiBold')
            if f>=E['usd']:
                text(d,(109,853),'≈ US$25M',60,navy,'SemiBold')
            text(d,(113,975),'ARUP CASE  /  2024',31,navy,'Medium')
        elif tag=='not-real':
            band(im)
            # Reflective accent outside the handset; do not make a secondary floating phone.
            d=ImageDraw.Draw(im);v=ease((f-E['unreal'])/12)
            text(d,(1080,330),'FAMILIAR',89,navy,'SemiBold')
            if f>=E['unreal']:
                text(d,(1083,449),'ISN’T VERIFIED.',89,(*navy,int(v*255)),'SemiBold')
            d.line((1087,584,1087+int(470*v),584),fill=(*cobalt,int(v*255)),width=5)
            text(d,(113,973),'ILLUSTRATIVE FOOTAGE',31,white,'Medium')
        elif tag=='record':
            bg=plate_bg
            # Actual company wordmark, shown as a documentary identification. A separate photographic plane
            # appears right as a texture/foreground edge, not as the location of the incident.
            if f>=E['arup']:
                age=ease((f-E['arup'])/12)
                paper=Image.new('RGBA',(1240,722),white+(255,));pd=ImageDraw.Draw(paper)
                text(pd,(81,66),'THE CASE  /  2024',42,navy,'Medium')
                pd.line((80,151,1157,151),fill=(155,180,185),width=2)
                paper.alpha_composite(arup,(91,220))
                text(pd,(93,530),'ENGINEERING FIRM  /  HONG KONG OFFICE',43,navy,'Medium')
                angle=-6+2.6*age
                paper=paper.rotate(angle,Image.Resampling.BICUBIC,expand=True)
                pos=(254+int(103*(1-age)),145+int(105*(1-age)))
                shadow=Image.new('RGBA',paper.size,(5,17,32,0));shadow.putalpha(paper.getchannel('A').point(lambda a:int(a*.62)).filter(ImageFilter.GaussianBlur(25)))
                im.alpha_composite(shadow,(pos[0]+37,pos[1]+35));im.alpha_composite(paper,pos)
            else:
                d.rounded_rectangle((123,747,456,751),radius=2,fill=ice)
                text(d,(122,814),'2024',144,white,'SemiBold')
        elif tag=='sydney':
            if f>=E['sydney']:
                band(im);d=ImageDraw.Draw(im)
                text(d,(87,838),'SYDNEY OPERA HOUSE',81,white,'SemiBold')
                text(d,(92,951),'ARUP PROJECT  /  NOT THE INCIDENT SITE',44,ice,'Medium')
        elif tag=='fake-media':
            bg=plate_bg
            # One physical display, two layer behaviors: an audio trace and a symbolic image.
            for x1,x2 in [(140,1750)]:
                d.rounded_rectangle((x1,158,x2,831),radius=60,fill=(9,29,54,255),outline=(105,155,183),width=4)
                d.rounded_rectangle((x1+21,179,x2-21,809),radius=48,outline=(31,69,108),width=3)
            text(d,(190,862),'FAKE VOICES AND IMAGES',73,white,'SemiBold')
            X=[225+4*i for i in range(350)]
            A=51+37*math.exp(-((p-15)/25)**2)
            pts=[(x,465+A*math.sin(i*.128-p*.48)*math.sin(math.pi*i/350)**2) for i,x in enumerate(X)]
            d.line(pts,fill=ice,width=5,joint='curve')
            if f>=E['images']:
                alpha=int(ease((f-E['images'])/11)*160)
                d.rounded_rectangle((985,337,1555,684),radius=27,fill=(34,58,98,alpha),outline=(155,205,224,alpha),width=4)
                d.ellipse((1220,386,1320,483),fill=(126,178,209,alpha))
                d.arc((1138,469,1403,737),180,360,fill=(126,178,209,alpha),width=10)
        elif tag=='hk-return':
            filmlabel(im,'HONG KONG','ACTUAL LOCATION  /  NOT INCIDENT FOOTAGE')
        elif tag=='evidence':
            # Clearly identified excerpt; camera moves first, highlight appears on the spoken qualifier.
            doc=Image.new('RGBA',(1460,858),white+(255,));dd=ImageDraw.Draw(doc)
            noise=Image.effect_noise((370,215),10).resize(doc.size)
            grain=Image.new('RGBA',doc.size,(53,39,23,0));grain.putalpha(noise.point(lambda a:int(a*.045)));doc.alpha_composite(grain)
            text(dd,(80,69),'HONG KONG LEGISLATIVE COUNCIL',42,navy,'SemiBold')
            text(dd,(83,142),'26 JUNE 2024  /  SOURCE EXCERPT',31,(30,76,103),'Medium')
            dd.line((81,204,1375,204),fill=(134,158,168),width=2)
            text(dd,(80,267),'Combating frauds involving deepfake',68,navy,'SemiBold')
            if f>=E['believed']:
                q=ease((f-E['believed'])/11)
                dd.rounded_rectangle((82,407,82+int(541*q),486),radius=6,fill=(247,221,151))
            if f>=E['recorded']-6:
                q=ease((f-E['recorded']+6)/11)
                dd.rounded_rectangle((82,498,82+int(962*q),576),radius=6,fill=(251,231,173))
            text(dd,(84,415),'“the Police believed that',57,navy,'Medium')
            text(dd,(85,505),'the pre-recorded video conference…”',57,navy,'Medium')
            text(dd,(88,709),'GOVERNMENT OF HONG KONG  /  WRITTEN REPLY',32,(50,79,103),'Medium')
            q=ease((f-E['believed']+8)/21); k=.86+.16*q
            doc=doc.resize((round(1460*k),round(858*k)),Image.Resampling.LANCZOS).rotate(-5+3*q,Image.Resampling.BICUBIC,expand=True)
            pos=(239-int(q*96),124-int(q*63))
            shadow=Image.new('RGBA',doc.size,(2,14,24,0))
            shadow.putalpha(doc.getchannel('A').point(lambda a:int(a*.57)).filter(ImageFilter.GaussianBlur(27)))
            im.alpha_composite(shadow,(pos[0]+37,pos[1]+35));im.alpha_composite(doc,pos)
        elif tag=='server':
            band(im);d=ImageDraw.Draw(im)
            # Trail follows casing mounts; its small local highlight never floods the source footage.
            q=[(301,450),(640,532),(922,634),(1291,683)]
            v=ease((f-E['software'])/43)
            if f>=E['software']:
                x,y=path(d,q,v,(108,222,238,238),4)
                faint(im,x,y,28,ice,132);d=ImageDraw.Draw(im);d.ellipse((x-5,y-5,x+5,y+5),fill=white)
            text(d,(112,884),'FROM A FAKED FACE',66,white,'SemiBold')
            if f>=E['software']:text(d,(115,978),'TO SOFTWARE THAT CAN RESPOND',38,ice,'Medium')
        elif tag=='focus':
            bg=cream
            # Different visual language from the phone: no interface, no step sequence, no attack mechanics.
            x=1262;y=505
            for r,c0,sz in [(267,(138,157,184),2),(210,(69,101,132),4)]:
                d.ellipse((x-r+15,y-r+21,x+r+15,y+r+21),fill=(5,20,36,26))
                d.ellipse((x-r,y-r,x+r,y+r),outline=c0,width=sz)
            at=ease(p/14);d.arc((x-210,y-210,x+210,y+210),233,233+int(at*161),fill=cobalt,width=11)
            text(d,(124,305),'ASSISTANCE',95,navy,'SemiBold')
            text(d,(129,454),'IS NOT AUTONOMY.',74,navy,'Medium')
            text(d,(131,857),'WHAT AN INVESTIGATION CAN ESTABLISH',33,navy,'Medium')
        elif tag=='vault':
            bg,z=native(vault,.046*ease((p-1)/13),(.65,.39));d=ImageDraw.Draw(im)
            if f>=E['vault']-9:
                a,b=(physical_point(x,z) for x in physical['vault'])
                v=ease((f-E['vault']+9)/12);d.line([a,(a[0]+(b[0]-a[0])*v,a[1]+(b[1]-a[1])*v)],fill=amber,width=4)
            text(d,(98,814),'DID AI CRACK',88,white,'SemiBold')
            text(d,(99,924),'THE BANK VAULT?',89,ice,'SemiBold')
        elif tag=='bridge':
            text(d,(137,260),'TWO DIFFERENT',125,white,'SemiBold')
            text(d,(141,450),'KINDS OF RISK.',123,ice,'SemiBold')
            v=ease(p/18);d.line((143,657,143+int(908*v),657),fill=ice,width=5)
            text(d,(150,764),'WHAT THE EVIDENCE DOES  /  AND DOESN’T  /  SHOW',36,white,'Medium')
        elif tag=='korea':
            if f>=E['data']:
                filmlabel(im,'DATA EXPOSED','SEOUL, SOUTH KOREA  /  FINANCIAL FIRMS') 
            else: filmlabel(im,'SEOUL','SOUTH KOREA')
        elif tag=='conclusion':
            bg=mask_private(bg,tag,p);band(im);d=ImageDraw.Draw(im)
            text(d,(942,517),'MONEY',98,navy,'SemiBold')
            if f>=E['money']:
                text(d,(947,648),'TRANSFERRED',77,navy,'SemiBold'); d.rounded_rectangle((951,768,1324,777),radius=4,fill=amber)
            text(d,(950,815),'ARUP CASE  /  HONG KONG',38,navy,'Medium')
            text(d,(108,979),'ILLUSTRATIVE FOOTAGE',34,white,'Medium')
        bg.save(out/'bg'/f'b{f:06d}.png',compress_level=1)
        im.save(out/'fg'/f'f{f:06d}.png',compress_level=1)
