"""AVERO Revenue chapter 3, absolute frames [5968,12655), 30 fps.
Evidence and illustrations are separated. Uses locked opening optical setup.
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
AS=Path(os.environ.get("AVERO_CH03_ASSETS","/tmp/avero-revenue-ch03-assets"))
def actual(name):
    p=AS/name
    if not p.is_file(): raise FileNotFoundError(p)
    return mat(str(p))
def clip(name,n):
    return actual(f"{name}/{name}{n:04d}.jpg")
def live(name,n,section):
    q=rig(960,540,-155,1.016)
    quad(q,clip(name,n),-960,-540,1920,1080)
    r=rig(0,0,180)
    rect(r,INK,86,878,min(1110,max(690,100+len(section)*20)),111,1)
    label(r,"ILLUSTRATION",114,918,28,WHITE,"SemiBold",2)
    if section: label(r,section,114,969,39,WHITE,"SemiBold",2)
    return r
def staged(f):
    if f<6140:
        live("rack",f-5968,"DATA CENTER UNDER OPERATING CONDITIONS")
        return
    desk()
    r=rig(0,0,170)
    label(r,"A CAMPUS OPENS IN STAGES",111,177,71,WHITE,"SemiBold",3)
    for i,(tag,base,col) in enumerate((("READY FOR SERVICE",119,AMBER),("WAITING FOR POWER",1017,SILVER))):
        x=base
        tile=rig(x+370,595,65,1,(-7,1 if i else -2,-1 if i else 1))
        q=min(136,(f-6140)//2)
        quad(tile,clip("rack" if i==0 else "land",100+q if i==0 else q),-351,-194,700,390)
        rect(tile,col,-351,205,700,5,3)
        label(r,tag,x,875,48,WHITE,"SemiBold",4)
        label(r,"PHASE "+str(i+1),x,325,35,col,z=4)
    if f>=6233:
        line(r,AMBER,489,906,489,958,4,4)
        label(r,"HANDOVER BEFORE INVOICING",572,974,41,WHITE,z=4)
    label(r,"ILLUSTRATIVE STAGING",112,1011,30,SILVER,z=4)
def cash(f):
    desk()
    r=rig(0,0,168)
    quad(r,clip("ledger",f-6490),929,0,991,1080,1,(.13,0,.68,1))
    rect(r,INK,0,0,929,1080,2)
    rect(r,AMBER,928,0,4,1080,3)
    label(r,"CASH AND REVENUE",90,169,58,WHITE,"SemiBold",4)
    label(r,"ARE NOT THE SAME",91,244,56,WHITE,"SemiBold",4)
    label(r,"2026 estimates · The Information",96,315,34,SILVER,z=4)
    if f>=6698:
        q=ramp(f,6698,6730)
        label(r,"~$45B",89+23*(1-q),508,136,WHITE,"SemiBold",4)
        label(r,"EXPECTED NET CASH BURN",98,575,37,WHITE,z=4)
        rect(r,AMBER,100,605,571*q,7,5)
    if f>=6928:
        label(r,"~$35B",91,798,119,WHITE,"SemiBold",4)
        label(r,"EXPECTED TOTAL 2026 SALES",97,862,35,WHITE,z=4)
    if f>=7122:
        label(r,"$50B was a November annualized pace.",96,975,34,WHITE,z=4)
    rect(r,INK,1170,899,637,73,3)
    label(r,"ACCOUNTING ILLUSTRATION",1194,946,41,WHITE,"SemiBold",4)
def net(f):
    desk()
    p=rig(0,0,150)
    label(p,"WHAT NET CASH BURN MEASURES",109,177,66,WHITE,"SemiBold",3)
    label(p,"CASH USED",116,440,64,WHITE,"SemiBold",3)
    label(p,"−",527,440,83,AMBER,"SemiBold",3)
    label(p,"CASH TAKEN IN",649,440,61,WHITE,"SemiBold",3)
    label(p,"=",1146,440,73,AMBER,"SemiBold",3)
    label(p,"NET BURN",1271,440,62,WHITE,"SemiBold",3)
    rect(p,SLATE,112,476,1662,7,3)
    if f>=7416:
        q=ramp(f,7416,7470)
        label(p,"Subtract the revenue a second time?",117,744,60,WHITE,z=3)
        line(p,AMBER,114,714,114+1320*q,714,7,4)
        if f>=7505:label(p,"That counts incoming cash twice.",121,868,56,AMBER,"SemiBold",4)
    label(p,"CONCEPTUAL ILLUSTRATION / NOT A CASH-FLOW STATEMENT",115,1000,30,SILVER,z=3)
def quarter(f):
    desk()
    p=rig(0,0,170)
    label(p,"CUSTOMERS ARE REAL. TIMING STILL MATTERS.",94,160,52,WHITE,"SemiBold",3)
    label(p,"Reported third-quarter revenue",99,286,62,WHITE,z=3)
    label(p,"THE INFORMATION  /  Q3 2026",105,352,34,SILVER,z=3)
    if f>=7715:
        q=ramp(f,7715,7745)
        label(p,"~$10B",92+34*(1-q),601,205,WHITE,"SemiBold",4)
        label(p,"Q3 ESTIMATE",106,684,42,SILVER,z=4)
        rect(p,AMBER,107,724,643*q,9,4)
    if f>=7774:
        label(p,"~50% UP",1027,581,102,WHITE,"SemiBold",4)
        label(p,"VS. PREVIOUS QUARTER",1035,669,40,SILVER,z=4)
    if f>=7924:
        label(p,"Growth and financing pressure can coexist.",106,921,50,AMBER,"SemiBold",4)
def supplier(f):
    if f<8305:
        p=live("kitchen",f-8100,"THE SUPPLIER HAS ALREADY BEEN PAID")
        return
    desk()
    p=rig(0,0,140)
    label(p,"THE SUPPLIER MUST BUILD FIRST",107,175,71,WHITE,"SemiBold",4)
    label(p,"ORDER SIGNED",122,452,56,WHITE,"SemiBold",3)
    label(p,"BUILD AND FINANCE",724,452,58,WHITE,"SemiBold",3)
    label(p,"SERVE CUSTOMER",1421,452,48,WHITE,"SemiBold",3)
    for x,w,c in ((123,425,SILVER),(726,568,AMBER),(1424,397,SILVER)):
        rect(p,c,x,504,w,9,3)
    label(p,"Time separates a customer order from cash coming in.",123,845,47,WHITE,z=4)
def deal(f):
    desk()
    q=ramp(f,8470,8875)
    p=rig(960+55*q,565-30*q,100,.88+.04*q,(-14+5*q,-8,-3))
    leaves(p,1600,910,29)
    rect(p,PAPER,-800,-455,1600,910,0)
    label(p,"ORACLE  /  REPORTED OPENAI AGREEMENT",-702,-317,52,INK,"SemiBold",3)
    label(p,"Cloud services · WSJ reporting, September 2025",-696,-230,37,SLATE,z=3)
    if f>=8690:
        q=ramp(f,8690,8726)
        label(p,"~$300B",-705+35*(1-q),77,167,INK,"SemiBold",3)
        label(p,"Reported original five-year deal size",-685,169,48,INK,z=3)
        rect(p,AMBER,-686,200,737*q,7,4)
    if f>=8814:
        label(p,"STARTING 2027",-682,321,44,SLATE,"SemiBold",4)
def oracle(f):
    desk()
    q=ramp(f,8875,9360)
    page=rig(1382-90*q,529+13*q,92,.79+.13*q,(-14+3*q,6,-5))
    # Actual Oracle Form 10-Q: dated filing page, not an imitation.
    leaves(page,867,1122,22)
    quad(page,actual("oracle-page9.png"),-433,-560,866,1120)
    p=rig(0,0,240)
    label(p,"ORACLE FORM 10-Q",98,164,54,WHITE,"SemiBold",3)
    label(p,"Quarter ended August 31, 2026",101,240,41,WHITE,z=3)
    if f>=9033:
        q=ramp(f,9033,9074)
        label(p,"$664B",95+25*(1-q),531,178,WHITE,"SemiBold",4)
        label(p,"REMAINING PERFORMANCE OBLIGATIONS",112,641,38,WHITE,z=4)
        rect(p,AMBER,111,673,638*q,7,4)
        quad(p,actual("oracle-664.png"),108,774,800,59,5)
    if f>=9202:
        label(p,"Contracted work Oracle",109,919,44,WHITE,z=5)
        label(p,"expects to book as revenue.",109,977,44,WHITE,z=5)
def comparisons(f):
    desk()
    p=rig(0,0,145)
    label(p,"TWO DIFFERENT DATES AND DENOMINATORS",105,166,60,WHITE,"SemiBold",3)
    label(p,"~$300B",107,427,106,WHITE,"SemiBold",3)
    label(p,"ONE REPORTED DEAL  /  2025",111,493,38,SILVER,z=3)
    label(p,"$664B",107,718,111,WHITE,"SemiBold",3)
    label(p,"ORACLE ORDER BOOK  /  AUG 2026",110,792,38,SILVER,z=3)
    line(p,SILVER,110,573,797,573,3,3)
    if f>=9412:
        q=ramp(f,9412,9450)
        label(p,"≈45%",1087+44*(1-q),551,163,AMBER,"SemiBold",3)
        label(p,"Scale comparison only",1095,642,52,WHITE,"SemiBold",3)
        label(p,"Not a disclosed customer share",1095,719,38,SILVER,z=3)
def recognition(f):
    desk()
    p=rig(0,0,150)
    label(p,"WHEN WILL ORACLE RECOGNIZE THAT REVENUE?",91,179,50,WHITE,"SemiBold",3)
    label(p,"ORACLE 10-Q  /  SAME REPORTED BACKLOG",98,257,35,SILVER,z=3)
    quad(p,actual("oracle-13.png"),102,345,895,111,2)
    if f>=10189:
        q=ramp(f,10189,10225)
        label(p,"≈13%",91+25*(1-q),691,176,WHITE,"SemiBold",4)
        label(p,"EXPECTED IN THE NEXT 12 MONTHS",109,792,49,WHITE,z=4)
        rect(p,AMBER,107,826,650*q,8,4)
    label(p,"Estimate of revenue recognition, not payment dates.",111,971,41,SILVER,z=3)
def supply_chain(f):
    if f<10439:
        live("land",f-10302,"Find the land")
    elif f<10511:
        live("grid",f-10439,"Connect to the grid")
    elif f<10647:
        live("grid",f-10439,"Power infrastructure takes equipment")
    elif f<10754:
        live("rack",172+(f-10647)%155,"Build the cooling and compute infrastructure")
    else:
        desk()
        p=rig(0,0,140)
        label(p,"WHO CARRIES THE RISK?",102,449,103,WHITE,"SemiBold",3)
        rect(p,AMBER,106,525,942*ramp(f,10755,10804),9,4)
        label(p,"The next clue is in NVIDIA's filing.",113,660,54,SILVER,z=3)
def form(f):
    desk()
    q=ramp(f,10832,11190)
    p=rig(765-83*q,563,84,.74+.02*q,(-15,8,-6))
    leaves(p,1800,1270,32)
    quad(p,mat("cover.jpg"),-900,-635,1800,1270)
    r=rig(205,116,640)
    rect(r,INK,1340,246,550,288,2)
    label(r,"NVIDIA FORM 10-Q",1360,337,39,WHITE,"SemiBold",3)
    label(r,"Filed December 9, 2026",1360,421,34,WHITE,z=3)
    label(r,"PAGES 19–20",1361,484,35,AMBER,"SemiBold",3)
    if f>=10970:
        line(p,AMBER,-517,133,108,133,6,3)
def ohio_phases(f):
    q=ramp(f,11201,11621)
    # Exact opening location asset. Remove the earlier headline overlay.
    p=rig(960+43*q,540,-110,1.08+q*.05)
    quad(p,mat("ports.jpg"),-960,-540,1920,1080)
    r=rig(0,0,170)
    rect(r,INK,112,154,772,787,1)
    label(r,"PIKE COUNTY, OHIO",145,270,63,WHITE,"SemiBold",3)
    label(r,"PLANNED SB ENERGY PORTS CAMPUS",150,352,35,WHITE,z=3)
    label(r,"USGS ARCHIVE VIEW OF THE LOCATION",151,905,29,WHITE,z=3)
    if f>=11345:
        for i in range(9): rect(r,AMBER if i==0 else SILVER,151+i*70,427,52,7,3)
        label(r,"NINE PLANNED PHASES",150,531,47,WHITE,"SemiBold",4)
    if f>=11470:
        label(r,"~4.25 GW",150,719,109,WHITE,"SemiBold",4)
        label(r,"PROJECTED AGGREGATE IT LOAD",155,806,32,WHITE,z=4)
    if f>=11605:label(r,"CUSTOMER: OPENAI AFFILIATE",155,856,30,WHITE,z=4)
def guarantee(f):
    desk()
    p=rig(0,0,145)
    label(p,"NVIDIA → SB ENERGY CREDIT SUPPORT",105,171,56,WHITE,"SemiBold",3)
    label(p,"NVIDIA FORM 10-Q  /  PAGES 19–20",108,253,34,SILVER,z=3)
    if f>=11894:
        q=ramp(f,11894,11941)
        label(p,"UP TO",111,397,55,AMBER,"SemiBold",3)
        label(p,"$105B",104+21*(1-q),640,191,WHITE,"SemiBold",4)
        label(p,"MAXIMUM GROSS EXPOSURE",111,743,48,WHITE,z=4)
        rect(p,AMBER,111,780,726*q,8,4)
        label(p,"CONDITIONAL CAP  /  NOT CASH PAID",111,909,43,WHITE,"SemiBold",4)
def effective(f):
    desk()
    p=rig(0,0,145)
    label(p,"ONE PHASE  /  SIMPLIFIED LEASE EXAMPLE",103,163,57,WHITE,"SemiBold",3)
    for i,(x,name) in enumerate(((121,"POWER TESTS"),(687,"READY FOR SERVICE"),(1339,"LEASE BEGINS"))):
        active=(i==0 or i==1 and f>=12413 or i==2 and f>=12515)
        rect(p,AMBER if active else SLATE,x,484,394,13,3)
        label(p,name,x,614,41,WHITE if active else SILVER,"SemiBold",4)
    if f>=12521:
        label(p,"GUARANTEE GENERALLY BECOMES EFFECTIVE",108,906,48,WHITE,"SemiBold",4)
        line(p,AMBER,1070,887,1505,887,3,4)
        line(p,AMBER,1505,887,1505,647,4,4)
        circle(p,mat(AMBER),1505,639,9,5)
    else:
        label(p,"NO EFFECTIVE LEASE YET",108,906,48,SILVER,"SemiBold",4)
def picture(f):
    assert 5968<=f<12655,f
    S.camera.location.x=0;S.camera.location.y=0
    bounds=(6490,7215,7575,8100,8470,8875,9323,10018,10302,10832,11201,11806,12155,12655)
    funcs=(staged,cash,net,quarter,supplier,deal,oracle,comparisons,recognition,supply_chain,form,ohio_phases,guarantee,effective)
    next(fn for lim,fn in zip(bounds,funcs) if f<lim)(f)
if __name__=="__main__":
    if os.environ.get("GITHUB_ACTIONS")!="true": raise RuntimeError("Blender picture runs are GitHub Actions only.")
    args=sys.argv[sys.argv.index("--")+1:]
    out=Path(os.environ.get("AVERO_FRAMES","/tmp/avero-ch03"))
    out.mkdir(parents=True,exist_ok=True)
    frames=range(int(args[1]),int(args[2])) if args[0]=="frames" else map(int,args[1:])
    for f in frames:
        clear()
        picture(f)
        save(out/("shot%05d.jpg"%f))
