"""AVERO Revenue: calendar, growth and commitment argument. Global frames 3204..5967.
Chapter 2 dispatcher can use ads_scene for 2500..3203, then this module.
"""
import os
import runpy
import sys
from pathlib import Path
C=Path(__file__).resolve().parents[1]/"chapter01"/"scene.py"
ctx=runpy.run_path(str(C))
for k in ("b","S","rig","rect","quad","mat","label","circle","credit","ramp","line","desk","leaves","clear","save"):
    globals()[k]=ctx[k]
INK="07101B"; SLATE="273D51"; WHITE="F1F4F6"; AMBER="FFB16A"; SILVER="7795AC"; PAPER="E9E1D2"
def florist(f):
    seq=Path(os.environ["AVERO_FLORIST_PLATES"])
    path=seq/("bouquet%04d.jpg"%(f-3204))
    if not path.is_file(): raise FileNotFoundError(path)
    q=ramp(f,3204,3418)
    base=rig(960-11*q,540-11*q,-140,1.04)
    quad(base,mat(str(path)),-960,-540,1920,1080)
    p=rig(0,0,180)
    rect(p,INK,94,898,388,86,1)
    credit(p,"FLORIST EXAMPLE",121,950)
    if f>=3250:
        q=ramp(f,3250,3275)
        rect(p,INK,97-45*(1-q),139,378,123,1)
        label(p,"FEB 14",117-45*(1-q),227,70,WHITE,"SemiBold",2)
def clocks(f):
    desk()
    p=rig(0,0,180)
    q=ramp(f,3434,3630)
    x=1030;y=542
    for j,(r,c) in enumerate(((163,AMBER),(244,SILVER),(318,SILVER),(404,SILVER))):
        u=ramp(f,3658+15*j,3680+15*j)
        if j==0:u=1
        circle(p,mat(c),x,y,r,1+j*.2,r-5,-1.55,-1.55+6.28*u)
    label(p,"THE WINDOW MATTERS",109,196,64,WHITE,"SemiBold",3)
    label(p,"$3B AD PACE",115,460,63,WHITE,"SemiBold",3)
    label(p,"Extrapolated from one day",118,523,41,WHITE,z=3)
    if q>.98:
        label(p,"$50B COMPANY PACE",115,718,59,WHITE,"SemiBold",3)
        label(p,"Calculation window not established here",117,783,38,SILVER,z=3)
    for j,(word,start) in enumerate((("DAY",3658),("MONTH",3672),("QUARTER",3686),("YEAR",3707))):
        if f>=start: label(p,word,1495,402+j*93,46,AMBER if j==0 else WHITE,z=3)
def paper(p):
    leaves(p,1460,900,20)
    rect(p,PAPER,-730,-450,1460,900,0)
def growth(f):
    desk()
    q=ramp(f,3809,4257)
    p=rig(969,541,40,.91+.045*q,(-14+5*q,5+3*q,-4+4*q))
    paper(p)
    label(p,"OPENAI REVENUE  /  THE WALL STREET JOURNAL",-610,-321,33,INK,z=3)
    label(p,"Reported October to November",-613,-200,67,INK,"SemiBold",3)
    for i,(name,count,start) in enumerate((("CORPORATE",1,4093),("CONSUMER",6,4213))):
        y=-24+i*195
        label(p,name,-610,y,38,SLATE,z=2)
        line(p,SLATE,-602,y+35,548,y+35,3,2)
        if f>=start:
            x=ramp(f,start,start+29)
            rect(p,AMBER,-600,y+46,count*139*x,32,3)
            label(p,"+"+str(count)+"%",-580+count*139,y+75,51,INK,"SemiBold",4)
def target(f):
    desk()
    p=rig(0,0,100)
    label(p,"ONE ENTERPRISE PRODUCT",111,178,61,WHITE,"SemiBold",3)
    label(p,"Reported performance vs. internal target",117,273,51,SILVER,z=3)
    x=120; y=485; full=1530
    line(p,SILVER,x,y,x+full,y,3,2)
    line(p,SILVER,x+full,y-36,x+full,y+190,4,3)
    label(p,"TARGET",x+full-231,y-74,39,WHITE,z=3)
    if f>=4331:
        q=ramp(f,4331,4357)
        rect(p,AMBER,x,y+21,full*.58*q,90,3)
        line(p,SILVER,x+full*.58,y+146,x+full,y+146,4,3)
        label(p,"42% SHORT OF TARGET",x+full*.58,y+237,60,WHITE,"SemiBold",3)
        label(p,"Not a 42% drop in sales",x,y+374,43,SILVER,z=3)
def dinners(f):
    desk()
    p=rig(0,0,160)
    label(p,"ILLUSTRATIVE DINNER SERVICE",96,166,45,SILVER,z=3)
    rows=[("PREVIOUS NIGHT",100,4594),("NEXT NIGHT'S TARGET",200,4666),("NEXT NIGHT ACTUAL",116,4718)]
    for i,(tag,n,k) in enumerate(rows):
        if f<k: continue
        y=310+i*181
        x=710;end=x+4.4*n*ramp(f,k,k+17)
        label(p,tag,96,y+54,37,WHITE,z=2)
        if i==1:
            line(p,SILVER,x,y,end,y,3,2)
            line(p,SILVER,x,y+65,end,y+65,3,2)
            line(p,SILVER,end,y,end,y+65,3,2)
        else:
            rect(p,AMBER if i==2 else SLATE,x,y,max(1,end-x),65,2)
        label(p,str(n),end+23,y+52,54,WHITE,"SemiBold",3)
    if f>=4795:
        label(p,"42% below target.",96,956,48,WHITE,"SemiBold",3)
    if f>=4848:
        label(p,"16 more than the night before.",640,956,48,AMBER,"SemiBold",3)
def salmon(f):
    path=Path(os.environ["AVERO_SALMON_PLATES"])/("salmon%04d.jpg"%(f-4951))
    if not path.is_file(): raise FileNotFoundError(path)
    base=rig(960,540,-150,1.015)
    quad(base,mat(str(path)),-960,-540,1920,1080)
    p=rig(0,0,180)
    rect(p,INK,83,858,721,124,1)
    credit(p,"ILLUSTRATIVE DINNER SERVICE",106,909)
    label(p,"84 PORTIONS LEFT",131,963,50,WHITE,"SemiBold",3)

def commitments(f):
    desk()
    p=rig(0,0,120)
    q=ramp(f,5207,5880)
    d=rig(1476-123*q,573,0,.91,(-18,10,-14+6*q))
    leaves(d,860,1115,45)
    quad(d,mat("desk.jpg",sheen=(.15+.62*q,.35,.08,-.24)),-430,-550,860,1115)
    rect(d,INK,-400,-460,788,980,2)
    for j,w in enumerate((545,652,579,451,680,550,480,620,470,610,530)):
        rect(d,SLATE,-330,-340+68*j,w,4,3)
    label(p,"REPORTED COMPUTING COMMITMENTS",102,185,59,WHITE,"SemiBold",3)
    label(p,"THE WALL STREET JOURNAL",106,249,34,SILVER,z=3)
    if f >= 5470:
        q=ramp(f,5470,5531)
        label(p,"~$750B",99+20*(1-q),507,169,WHITE,"SemiBold",3)
        rect(p,AMBER,105,542,582*q,8,4)
        label(p,"THROUGH THE END OF THE DECADE",105,628,43,WHITE,z=3)
    if 5638 <= f < 5895:
        label(p,"Arithmetic only. No payment schedule.",106,891,41,SILVER,z=3)
    if f >= 5895:
        label(p,"WHEN DOES CASH LEAVE THE BANK?",104,909,52,AMBER,"SemiBold",3)
def picture(f):
    S.camera.location.x=0;S.camera.location.y=0
    if 3204<=f<3434: florist(f)
    elif 3434<=f<3809: clocks(f)
    elif 3809<=f<4262: growth(f)
    elif 4262<=f<4568: target(f)
    elif 4568<=f<4951: dinners(f)
    elif 4951<=f<5035: salmon(f)
    elif 5035<=f<5968: commitments(f)
    else: raise ValueError(f)
if __name__=="__main__":
    if os.environ.get("GITHUB_ACTIONS")!="true": raise RuntimeError("Blender picture runs are GitHub Actions only.")
    args=sys.argv[sys.argv.index("--")+1:]
    out=Path(os.environ.get("AVERO_FRAMES","/tmp/avero-ch02"))
    out.mkdir(parents=True,exist_ok=True)
    frames=range(int(args[1]),int(args[2])) if args[0]=="frames" else map(int,args[1:])
    for f in frames:
        clear()
        picture(f)
        save(out/("shot%05d.jpg"%f))
