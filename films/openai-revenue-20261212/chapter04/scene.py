"""AVERO Revenue c4: lease economics, Dec 4, and portfolio arithmetic.
Global edges [12655,19603), 30 fps. Host only; video is never locally rendered.
"""
import os
import runpy
import sys
from pathlib import Path
C=Path(__file__).resolve().parents[1]/"chapter01"/"scene.py"
ctx=runpy.run_path(str(C))
for k in ("b","S","rig","rect","quad","mat","label","circle","credit","ramp","line","desk","leaves","clear","save","ohio"):
    globals()[k]=ctx[k]
INK="07101B"; SLATE="273D51"; WHITE="F1F4F6"; AMBER="FFB16A"; SILVER="7795AC"; PAPER="E9E1D2"
AS=Path(os.environ.get("AVERO_CH04_ASSETS","/tmp/avero-revenue-ch04-assets"))
def image(name):
    p=AS/name
    if not p.is_file(): raise FileNotFoundError(p)
    return mat(str(p))
def clip(name,n): return image(f"{name}/{name}{n:04d}.jpg")
def snap(f):
    desk()
    r=rig(0,0,180)
    label(r,"AFTER THE LEASE STARTS",94,185,69,WHITE,"SemiBold",3)
    label(r,"20-year lease term in NVIDIA's filing",98,273,45,SILVER,z=3)
    label(r,"SCHEMATIC  /  NOT A PAYMENT SCHEDULE",102,344,32,WHITE,z=3)
    xs=[115,653,1222,1742]
    for i,x in enumerate(xs):
        circle(r,mat(AMBER if i==0 else SILVER),x,530,7,3)
    line(r,SILVER,xs[0],530,xs[-1],530,3,2)
    if f<13062:
        q=ramp(f,12860,12979)
        for i in range(3):
            y=397+28*i*q
            line(r,AMBER if i==0 else SILVER,xs[i],y,xs[i+1],y+28*q,4 if i==0 else 2,3)
        label(r,"EXPECTED EXPOSURE SHRINKS OVER TIME",104,727,54,WHITE,"SemiBold",3)
        if f>=12976:label(r,"Satisfactory credit rating can end the guarantee early.",108,861,43,SILVER,z=3)
    else:
        rect(r,INK,86,365,1741,332,4)
        label(r,"CERTAIN TENANT DEFAULTS",105,513,81,AMBER,"SemiBold",5)
        label(r,"Defined portions of lease and power payments",109,645,48,WHITE,z=5)
        label(r,"NVIDIA Form 10-Q  /  Not all amounts owed",111,903,42,SILVER,z=3)
def coffee(f):
    if f<13621:
        desk()
        p=rig(0,0,180)
        label(p,"A CONDITIONS-ATTACHED GUARANTEE",102,257,66,WHITE,"SemiBold",3)
        if f>=13412:
            label(p,"NVIDIA AI infrastructure",105,575,94,WHITE,"SemiBold",3)
            label(p,"Exclusive to the site, with limited exceptions",110,708,48,AMBER,z=3)
        return
    q=rig(960,540,-172,1.02)
    quad(q,clip("espresso",f-13621),-960,-540,1920,1080)
    p=rig(0,0,175)
    rect(p,INK,88,902,779,89,1)
    label(p,"ESPRESSO MACHINE EXAMPLE",121,957,40,WHITE,"SemiBold",3)
    if f>=13850:
        rect(p,INK,1017,790,784,128,1)
        label(p,"RENT SUPPORT ↔ MACHINES IN STORES",1036,861,34,WHITE,"SemiBold",3)
def chronology(f):
    desk()
    r=rig(0,0,160)
    label(r,"DON'T MIX UP THE DATES",107,221,69,WHITE,"SemiBold",3)
    line(r,SILVER,198,528,1687,528,4,2)
    for x,label1,label2 in ((292,"DEC 4","MARKET SELLOFF"),(1312,"DEC 9","NVIDIA REPORT FILED")):
        circle(r,mat(AMBER),x,528,12,3)
        label(r,label1,x-85,447,76,WHITE,"SemiBold",3)
        label(r,label2,x-92,650,38,SILVER,z=3)
    if f>=14422:
        label(r,"Explains the financial links. It wasn't Friday's news.",108,890,53,WHITE,z=3)
def asia(f):
    desk()
    r=rig(0,0,95)
    q=ramp(f,14543,14850)
    for i,(name,tag,loss) in enumerate((("seoul.jpg","SEOUL  /  KOSPI","Just over –5%"),("tokyo.jpg","TOKYO  /  NIKKEI","~–2.7%"))):
        x=90+925*i
        p=rig(x+397,459,35,.95+.05*q,(-3,4-7*i,-2+4*i))
        quad(p,image(name),-392,-285,784,543,0,(0,.02,1,.97))
        rect(p,INK,-393,128,786,131,3)
        label(p,tag,-368,187,49,WHITE,"SemiBold",4)
        label(p,"Location image, not filmed that day",-365,238,30,SILVER,z=4)
        if (i==0 and f>=14644) or (i==1 and f>=14840):
            label(r,loss,x+14,867,83,WHITE,"SemiBold",3)
    label(r,"DECEMBER 4, 2026  /  LOCAL SESSION CLOSES",101,1003,34,SILVER,z=3)
def us_market(f):
    q=rig(960,540,-190,1.03)
    if f<15175:
        quad(q,clip("wallstreet",f-14887),-960,-540,1920,1080)
    else:
        quad(q,mat("tower.jpg"),-960,-540,1920,1080,0,(0,.11,1,.91))
    r=rig(0,0,186)
    rect(r,INK,876,125,983,820,2)
    label(r,"NASDAQ COMPOSITE",921,234,61,WHITE,"SemiBold",3)
    label(r,"DEC 4, 2026  /  ARCHIVE LOCATION VISUAL",925,295,31,SILVER,z=3)
    if f>=14935:
        label(r,"~400 points lower",924,447,65,WHITE,"SemiBold",4)
        label(r,"Opening gap vs. prior close",928,516,40,WHITE,z=4)
    if f>=15184:
        label(r,"–586.24 points",923,742,74,AMBER,"SemiBold",4)
        label(r,"Total session loss",930,812,43,WHITE,z=4)
def sectors(f):
    desk()
    r=rig(0,0,145)
    label(r,"DECEMBER 4, 2026  /  CLOSE",103,163,58,WHITE,"SemiBold",3)
    label(r,"Single-session index returns",108,242,41,SILVER,z=3)
    data=(("S&P 500",1.47,15349),("PHLX SEMICONDUCTOR INDEX (SOX)",6.4,15476))
    x0=1725
    for i,(tag,value,on) in enumerate(data):
        if f<on:continue
        y=356+i*295
        q=ramp(f,on,on+42)
        label(r,tag,113,y,47,WHITE,"SemiBold",4)
        line(r,SILVER,x0,y+20,x0,y+154,3,2)
        rect(r,AMBER if i else SILVER,x0-value*171*q,y+48,value*171*q,60,3)
        label(r,"–"+str(value)+"%",113,y+128,59,WHITE,"SemiBold",4)
def companies(f):
    desk()
    r=rig(0,0,143)
    label(r,"U.S. COMPUTING AND CHIP STOCKS",103,176,62,WHITE,"SemiBold",3)
    label(r,"DEC 4, 2026  /  ONE-DAY CLOSE-TO-CLOSE CHANGE",108,247,35,SILVER,z=3)
    for i,(tag,sub,value,on) in enumerate((("COREWEAVE","CRWV",12.23,15634),("IREN","IREN",11.17,15674),("ORACLE","ORCL",9.44,15760),("NVIDIA","NVDA",7.81,15800))):
        if f<on:continue
        y=354+i*156
        q=ramp(f,on,on+32)
        label(r,tag,108,y,47,WHITE,"SemiBold",3)
        label(r,sub,110,y+52,30,SILVER,z=3)
        x=1577-value*55*q
        rect(r,SILVER if i<2 else AMBER,x,y-31,1577-x,47,2)
        label(r,f"–{value:.2f}%",1607,y+6,47,WHITE,"SemiBold",3)
def jobs(f):
    desk()
    r=rig(199,114,630)
    if f<16446:
        quad(r,clip("review",f-16118),1060,0,860,1080,0,(.16,0,.62,1))
        rect(r,INK,1181,914,638,74,1)
        label(r,"DOCUMENT REVIEW ILLUSTRATION",1211,960,34,WHITE,"SemiBold",2)
    p=rig(640,478,54,.68+.045*ramp(f,16118,16451),(-8,3,-4))
    leaves(p,1479,900,23)
    quad(p,image("bls-page.jpg"),-739,-450,1478,900,0)
    rect(r,INK,88,799,958,195,3)
    label(r,"BUREAU OF LABOR STATISTICS",113,847,45,WHITE,"SemiBold",4)
    if f>=16271:
        label(r,"–6,000  /  INITIAL NOVEMBER ESTIMATE",113,910,45,WHITE,"SemiBold",4)
        label(r,"BLS: Nonfarm payrolls essentially unchanged",117,967,33,WHITE,z=4)
def notice(f):
    desk()
    p=rig(1485-69*ramp(f,16498,17018),521,81,.8,(-18,10,-7))
    leaves(p,866,1240,22)
    quad(p,image("nvidia-nt.jpg"),-433,-620,866,1240,1)
    r=rig(0,0,185)
    label(r,"NVIDIA  /  FORM NT 10-Q",100,170,57,WHITE,"SemiBold",3)
    label(r,"December 4 notification of a late filing",102,300,58,WHITE,"SemiBold",3)
    if f>=16600:label(r,"Company disclosed an ongoing investigation",104,484,48,WHITE,z=3)
    if f>=16809:label(r,"Also disclosed material control weaknesses",105,607,48,WHITE,z=3)
    if f>=17020:
        rect(r,SLATE,102,757,1150,144,2)
        label(r,"NVIDIA said earlier statements were not misstated.",123,838,42,WHITE,"SemiBold",3)
def no_fraction(f):
    desk()
    r=rig(0,0,160)
    if f<17460:
        quad(r,clip("overview",f-17240),1110,0,810,1080,1,(.21,0,.64,1))
        rect(r,INK,1110,903,810,72,2)
        label(r,"RESEARCH ILLUSTRATION",1144,950,37,WHITE,"SemiBold",3)
    label(r,"–586.24 POINTS",105,437,119,WHITE,"SemiBold",3)
    label(r,"TOTAL NASDAQ SESSION LOSS",112,527,46,SILVER,z=3)
    if f>=17322:
        q=ramp(f,17322,17351)
        line(r,AMBER,103,647,103+942*q,647,5,3)
        label(r,"Attribution to one report is unknown.",110,822,45,WHITE,"SemiBold",3)
def index(f):
    if f<17750:
        ohio(30.58)
        S.camera.location.x=.002*(f-17580)
        return
    desk();r=rig(0,0,180)
    label(r,"A 401(k) IS A CONTAINER",108,194,71,WHITE,"SemiBold",3)
    label(r,"Its exposure depends on the fund inside it.",113,280,50,SILVER,z=3)
    if f<18082:return
    q=ramp(f,18082,18222)
    for i in range(20):
        x=116+37*i
        for j in range(25):
            y=399+18*j
            if (i*25+j)>500*q:continue
            circle(r,mat(SILVER),x,y,4.2,2)
    label(r,"EQUAL WEIGHT",105,916,46,WHITE,"SemiBold",3)
    label(r,"$100 ÷ 500 = 20¢, simplified",107,973,32,SILVER,z=3)
    if f>=18234:
        for i,(w,h) in enumerate(((347,235),(196,142),(136,97),(104,82),(83,71))):
            x=1056+(i%2)*389;y=388+(i//2)*158
            rect(r,AMBER if i==0 else SLATE,x,y,w,h,2)
        label(r,"MARKET-CAP WEIGHTED",1043,916,48,WHITE,"SemiBold",3)
        label(r,"Larger float-adjusted value → larger weight",1049,974,32,SILVER,z=3)
def weights(f):
    desk();r=rig(0,0,180)
    label(r,"TEN STOCKS  /  SIMPLE EXAMPLE",93,157,63,WHITE,"SemiBold",3)
    rect(r,SLATE,94,304,745,325,2)
    label(r,"ONE LARGE HOLDING",120,383,39,WHITE,z=3)
    label(r,"$50",118,550,121,WHITE,"SemiBold",3)
    for i in range(9):
        x=1035+(i%3)*244;y=328+(i//3)*90
        rect(r,AMBER if f>=18801 else SILVER,x,y,205,64,3)
    label(r,"NINE HOLDINGS SHARE $50",1034,666,46,WHITE,z=4)
    if f>=18801:label(r,"+2% → +$1",1032,758,57,WHITE,"SemiBold",4)
    if f>=18926:label(r,"–8% → –$4",111,752,61,AMBER,"SemiBold",4)
    if f>=19103:
        rect(r,INK,89,843,1735,154,4)
        label(r,"NET CHANGE  –$3",113,938,83,AMBER,"SemiBold",5)
def wrap(f):
    desk()
    r=rig(0,0,175)
    quad(r,clip("household",f-19200),1196,27,671,1032,1,(0,.07,1,.93))
    rect(r,INK,1220,922,572,131,2)
    label(r,"HOUSEHOLD PLANNING",1245,976,37,WHITE,"SemiBold",3)
    label(r,"ILLUSTRATION",1245,1021,29,WHITE,z=3)
    label(r,"A RETIREMENT ACCOUNT",88,203,63,WHITE,"SemiBold",3)
    label(r,"IS THE CONTAINER",91,286,63,WHITE,"SemiBold",3)
    label(r,"Different funds, different exposure.",92,532,59,WHITE,"SemiBold",3)
    label(r,"Illustration only  /  Not personal financial advice",98,913,37,SILVER,z=3)
def picture(f):
    assert 12655<=f<19603
    S.camera.location.x=0;S.camera.location.y=0
    bounds=(13380,14100,14543,14887,15349,15634,16118,16498,17240,17580,18577,19200,19603)
    funcs=(snap,coffee,chronology,asia,us_market,sectors,companies,jobs,notice,no_fraction,index,weights,wrap)
    next(fn for lim,fn in zip(bounds,funcs) if f<lim)(f)
if __name__=="__main__":
    if os.environ.get("GITHUB_ACTIONS")!="true": raise RuntimeError("Blender picture runs are GitHub Actions only.")
    args=sys.argv[sys.argv.index("--")+1:]
    out=Path(os.environ.get("AVERO_FRAMES","/tmp/avero-ch04"))
    out.mkdir(parents=True,exist_ok=True)
    frames=range(int(args[1]),int(args[2])) if args[0]=="frames" else map(int,args[1:])
    for f in frames:
        clear()
        picture(f)
        save(out/("shot%05d.jpg"%f))
