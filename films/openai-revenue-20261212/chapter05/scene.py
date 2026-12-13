"""AVERO Revenue c5, absolute frames [19603,27598), 30 fps."""
import os,runpy,sys
from pathlib import Path
C=Path(__file__).resolve().parents[1]/"chapter01"/"scene.py"
ctx=runpy.run_path(str(C))
for k in ("b","S","rig","rect","quad","mat","label","circle","credit","ramp","line","desk","leaves","clear","save"):
    globals()[k]=ctx[k]
INK="07101B"; SLATE="273D51"; WHITE="F1F4F6"; AMBER="FFB16A"; SILVER="7795AC"; PAPER="E9E1D2"
AS=Path(os.environ.get("AVERO_CH05_ASSETS","/tmp/avero-revenue-ch05-assets"))
def plate(n,f):
    p=AS/n/f"{n}{f:04d}.jpg"
    if not p.is_file(): raise FileNotFoundError(p)
    return mat(str(p))
def stage():
    desk()
    return rig(0,0,165)
def full(n,f):
    g=rig(960,540,-160,1.027)
    quad(g,plate(n,f),-960,-540,1920,1080)
    return rig(0,0,170)
def window(p,n,f,x=1028,w=892,uv=(.19,0,.81,1)):
    quad(p,plate(n,f),x,0,w,1080,1,uv)
    rect(p,INK,0,0,x,1080,1)
    rect(p,AMBER,x,29,4,1022,3)
def pill(p,words,x,y,w=668):
    rect(p,INK,x,y,w,74,3)
    label(p,words,x+22,y+49,34,WHITE,"SemiBold",4)
def funding(f):
    r=stage()
    if f<19873:
        window(r,"exchange",f-19603,1032,888,(.13,0,.75,1))
        pill(r,"NYSE EXTERIOR  /  ARCHIVE",1189,901)
    elif f<20073:
        window(r,"street",f-19873,1190,730,(0,.08,1,.92))
        pill(r,"WALL STREET  /  ARCHIVE",1220,901,555)
    label(r,"WHAT PRICE FOR FUTURE SALES?",99,174,49,WHITE,"SemiBold",4)
    if f>=19839: label(r,"Financial Times  /  Reported talks",101,267,43,WHITE,z=4)
    if f>=19971:
        label(r,"UP TO $20B",89,507,119,WHITE,"SemiBold",4)
        label(r,"PROPOSED ROUND",103,583,43,SILVER,z=4)
    if f>=20178:
        label(r,"~$1.25T",94,805,128,WHITE,"SemiBold",4)
        label(r,"VALUATION REPORTEDLY DISCUSSED",104,893,42,SILVER,z=4)
        label(r,"Not a completed deal",105,979,39,AMBER,z=4)
def value(f):
    r=stage()
    if f<20640:
        window(r,"cashb",f-20220,1167,753,(.16,0,.68,1))
        pill(r,"FINANCING ILLUSTRATION",1211,926)
    label(r,"SAME DISCUSSED VALUATION",92,155,57,WHITE,"SemiBold",4)
    label(r,"~$1.25T",94,365,110,WHITE,"SemiBold",4)
    line(r,SILVER,103,431,1068,431,3,4)
    if 20343<=f<20565:
        label(r,"$50B NOV. ANNUALIZED PACE",101,528,45,WHITE,z=4)
        label(r,"≈25×",92,683,142,AMBER,"SemiBold",5)
    if f>=20565:
        label(r,"$35B 2026 SALES FORECAST",100,553,51,WHITE,z=6)
        label(r,"≈36×",91,765,152,AMBER,"SemiBold",6)
        label(r,"Different denominator. Same price.",104,891,48,WHITE,z=6)
def cost(f):
    if f<21034:
        r=full("phone",f-20764)
        pill(r,"PRODUCT USE ILLUSTRATION",106,878)
        label(r,"A LONGER ANSWER STILL TAKES WORK.",114,990,48,WHITE,"SemiBold",4)
        return
    r=stage()
    window(r,"rack",f-21034,1020,900,(.19,0,.65,1))
    pill(r,"COMPUTE ILLUSTRATION",1210,922,630)
    label(r,"SOMEWHERE A COMPUTER",94,201,58,WHITE,"SemiBold",4)
    label(r,"HAS TO DO THE WORK.",98,276,59,WHITE,"SemiBold",4)
    if f>=21200:
        label(r,"CUSTOMER PRICE",105,538,58,WHITE,"SemiBold",4)
        rect(r,AMBER,108,568,717*ramp(f,21200,21243),7,4)
        label(r,"COST TO SERVE",105,782,58,WHITE,"SemiBold",4)
        rect(r,SILVER,108,813,714,5,4)
def bank(f):
    r=full("bank1" if f<21765 else "bank2", f-21530 if f<21765 else f-21765)
    rect(r,INK,83,747,1015,271,2)
    label(r,"A BANK BUYING SOFTWARE",111,833,61,WHITE,"SemiBold",4)
    label(r,"HYPOTHETICAL CUSTOMER / OFFICE ILLUSTRATION",116,892,31,WHITE,z=4)
    if f>=21755:
        label(r,"Two tools check the same payroll problem.",116,965,41,WHITE,z=4)
def compare(f):
    r=stage()
    if f<22494:
        window(r,"office",f-22164,1157,763,(.15,0,.68,1))
        pill(r,"WORKPLACE ILLUSTRATION",1194,935)
    label(r,"SAME QUARTER. REPORTED SALES.",100,164,50,WHITE,"SemiBold",4)
    label(r,"Q3 2026  /  THE INFORMATION REPORTING",104,245,32,SILVER,z=4)
    for i,(tag,value,on) in enumerate((("ANTHROPIC",17,22351),("OPENAI",10,22501))):
        y=421+278*i
        label(r,tag,103,y,52,WHITE,"SemiBold",4)
        if f>=on:
            q=ramp(f,on,on+33)
            rect(r,AMBER if i==0 else SILVER,106,y+74,value*41*q,24,4)
            label(r,f"~${value}B",751 if i==0 else 500,y+104,75,WHITE,"SemiBold",4)
    if f>=22580:label(r,"Same reporting window, not annualized.",109,972,40,WHITE,z=4)
def cafe(f):
    r=full("cafe" if f<23182 else "waiter",f-22992 if f<23182 else f-23182)
    rect(r,INK,85,797,978,209,2)
    label(r,"A FULL ROOM CAN STILL LOSE MONEY.",111,888,49,WHITE,"SemiBold",3)
    label(r,"DINING ILLUSTRATION  /  NO BUSINESS DATA",116,971,35,WHITE,z=3)
def twin(f):
    r=stage()
    label(r,"TWO FIGURES. TWO DIFFERENT MEANINGS.",96,156,55,WHITE,"SemiBold",4)
    line(r,SILVER,944,239,944,850,3,2)
    if f>=23458:
        label(r,"NVIDIA",111,354,62,WHITE,"SemiBold",3)
        label(r,"$105B",104,595,147,WHITE,"SemiBold",3)
        label(r,"CONDITIONAL GUARANTEE CAP",113,693,37,AMBER,"SemiBold",3)
        label(r,"SB Energy / SEC filing",114,764,33,SILVER,z=3)
    if f>=23869:
        label(r,"OPENAI",1033,354,62,WHITE,"SemiBold",3)
        label(r,"~$105B",1029,595,147,WHITE,"SemiBold",3)
        label(r,"REPORTED 2027 REVENUE SCENARIO",1038,693,36,AMBER,"SemiBold",3)
        label(r,"Forecast, not booked sales",1040,764,35,SILVER,z=3)
    if f>=23990:label(r,"Same dollar figure. Not the same financial claim.",114,950,44,WHITE,z=3)
def rate(f):
    r=stage()
    if f<24595:
        window(r,"planner",f-24060,1117,803,(.23,0,.7,1))
        pill(r,"PLANNING ILLUSTRATION",1221,915,650)
    label(r,"WHAT WOULD $105B TAKE?",98,175,60,WHITE,"SemiBold",3)
    label(r,"2027 sales scenario / reported forecast",102,251,42,SILVER,z=3)
    if f>=24362:
        label(r,"$8.75B",96,529,126,WHITE,"SemiBold",4)
        label(r,"PER MONTH ON AVERAGE",106,610,47,AMBER,"SemiBold",4)
    if f>=24532:
        label(r,"~$4.17B PER MONTH",109,831,54,WHITE,"SemiBold",4)
        label(r,"Implied by the reported November pace",111,907,37,SILVER,z=4)
def june(f):
    r=stage()
    if f<24995:
        window(r,"calendar1",f-24770,1130,790,(.20,0,.67,1))
        pill(r,"CALENDAR ILLUSTRATION",1213,919,651)
    if 25266<=f<25476:
        window(r,"calendar2",f-25266,1099,821,(.20,0,.69,1))
        pill(r,"CALENDAR ILLUSTRATION",1210,925,660)
    label(r,"IF H1 HOLDS NOVEMBER'S PACE",91,155,53,WHITE,"SemiBold",4)
    if f>=24910:
        label(r,"$25B",99,413,116,WHITE,"SemiBold",4)
        label(r,"HYPOTHETICAL FIRST HALF",103,503,38,SILVER,z=4)
    if f>=25003:
        label(r,"$80B LEFT",96,705,98,AMBER,"SemiBold",4)
        label(r,"~$13.33B per month for six months",105,794,42,WHITE,z=4)
    if f>=25266:
        label(r,"JUN 30, 2027   /   EDITORIAL CHECKPOINT",107,910,37,WHITE,"SemiBold",4)
        label(r,"Not an earnings date",109,973,35,SILVER,z=4)
def verify(f):
    if f<25965:
        r=full("cashflow",f-25725)
        pill(r,"CASH-FLOW ILLUSTRATION",106,794)
        pill(r,"HOW MUCH CASH WENT OUT?",106,888,705)
        return
    if f<26265:
        r=full("construction",f-25965)
        pill(r,"BUILDOUT ILLUSTRATION",104,794)
        if f>=26039: pill(r,"WHAT CAPACITY CAME ONLINE?",106,888,733)
        return
    r=stage()
    label(r,"THREE SIGNALS. THREE DIFFERENT STORIES.",97,191,56,WHITE,"SemiBold",3)
    for i,tag in enumerate(("ACTUAL SALES","CASH USED","CAPACITY ONLINE")):
        x=111+594*i
        rect(r,AMBER if not i else SILVER,x,500,482,6,2)
        label(r,tag,x,641,51,WHITE,"SemiBold",3)
def conclusion(f):
    r=stage()
    window(r,"mobile",f-26441,1220,700,(0,.09,1,.91))
    pill(r,"PRODUCT USE ILLUSTRATION",1252,931,633)
    label(r,"DEMAND CAN BE REAL.",98,241,65,WHITE,"SemiBold",4)
    label(r,"RETURNS AREN'T ASSURED.",100,415,61,WHITE,"SemiBold",4)
    if f>=26810:
        label(r,"Especially when the seller backs the rent.",101,750,44,WHITE,z=4)
    if f>=26915:
        label(r,"WHAT NUMBER WOULD CHANGE YOUR MIND?",102,905,45,AMBER,"SemiBold",4)
def endcard(f):
    r=stage()
    q=ramp(f,27105,27220)
    rect(r,AMBER,105,309,776*q,8,2)
    label(r,"AVERO 09",96,470,113,WHITE,"SemiBold",3)
    if f<27335:
        label(r,"ONE NUMBER. ONE ARGUMENT.",111,638,56,WHITE,"SemiBold",3)
    else:
        label(r,"NEXT  /  WHO GETS PAID WHEN A BUSINESS SWITCHES AI TOOLS?",112,637,42,WHITE,"SemiBold",3)
    label(r,"SUBSCRIBE TO FOLLOW THE STORY",116,916,33,SILVER,z=3)
def picture(f):
    assert 19603<=f<27598
    S.camera.location.x=0;S.camera.location.y=0
    bounds=(20220,20764,21530,22164,22992,23368,24060,24770,25725,26441,27105,27598)
    funcs=(funding,value,cost,bank,compare,cafe,twin,rate,june,verify,conclusion,endcard)
    next(fn for lim,fn in zip(bounds,funcs) if f<lim)(f)
if __name__=="__main__":
    if os.environ.get("GITHUB_ACTIONS")!="true": raise RuntimeError("Blender picture runs are GitHub Actions only.")
    args=sys.argv[sys.argv.index("--")+1:]
    out=Path(os.environ.get("AVERO_FRAMES","/tmp/avero-ch05"))
    out.mkdir(parents=True,exist_ok=True)
    frames=range(int(args[1]),int(args[2])) if args[0]=="frames" else map(int,args[1:])
    for f in frames:
        clear()
        picture(f)
        save(out/("shot%05d.jpg"%f))
