"""AVERO Revenue, initial ads sequence, absolute frames 2500–3240.
Source-derived stills and citable event data. No audiovisual recreation of the interview.
"""
import os
import runpy
import sys
from pathlib import Path
C=Path(__file__).resolve().parents[1]/"chapter01"/"scene.py"
ctx=runpy.run_path(str(C))
for k in ("b","S","rig","rect","quad","mat","label","circle","credit","ramp","line","desk","tax","clear","save"):
    globals()[k]=ctx[k]
INK="07101B"; SLATE="273D51"; WHITE="F1F4F6"; AMBER="FFB16A"; SILVER="7795AC"
def portrait(f):
    desk()
    p=rig(0,0,180)
    q=ramp(f,2500,2547)
    a=rig(544-45*q,568,60,1.05,(-4,7-3*q,-2*q))
    src=Path(os.environ["AVERO_FRIAR_PORTRAIT"])
    if not src.is_file(): raise FileNotFoundError(src)
    rect(a,INK,-318,-444,627,889,-8)
    quad(a,mat(str(src)),-305,-432,601,863,0)
    rect(a,INK,-305,343,601,90,2)
    label(a,"ARCHIVE  /  MONEYCONF 2018",-277,405,38,WHITE,"SemiBold",3)
    rect(p,AMBER,872,185,4,43,1)
    label(p,"AXIOS AI+ SF  /  DEC 3, 2026",893,217,33,SILVER,z=2)
    if f >= 2592:
        label(p,"Sarah Friar",871,361,85,WHITE,"SemiBold",2)
        label(p,"CFO, OPENAI",876,448,35,WHITE,z=2)
    if f >= 2633:
        s=ramp(f,2633,2681)
        label(p,"$3B",863+31*(1-s),658,168,WHITE,"SemiBold",2)
        rect(p,AMBER,872,683,482*s,7,3)
        label(p,"ANNUALIZED AD PACE",876,755,51,WHITE,z=2)
    if f >= 2795:
        line(p,SILVER,891,828,1660,828,2,2)
        label(p,"WHICH TIME WINDOW?",876,905,39,SILVER,z=3)

def calendar(f):
    desk()
    q=ramp(f,2893,3025)
    p=rig(942+87*q,513+30*q,100,.87+.11*q,(-14+6*q,6,-3))
    label(p,"THE NUMBER CAME FROM ONE DAY",-727,-324,72,WHITE,"SemiBold",3)
    label(p,"NOVEMBER 2026", -724,-228,35,SILVER,z=3)
    for i,day in enumerate(range(24,31)):
        x=-717+i*212
        active=day==30 and f>=3048
        rect(p,AMBER if active else SLATE,x,-73,188,171,2)
        label(p,str(day),x+33,42,87,INK if active else WHITE,"SemiBold",3)
        line(p,SILVER,x,114,x+188,114,2,2)
    if f>=3048:
        label(p,"CYBER MONDAY",541,184,39,AMBER,"SemiBold",3)
    if f>=3091:
        label(p,"One day's ad sales extrapolated, not a full year's sales.",-724,335,48,WHITE,z=3)
    credit(rig(0,0,25),"Source: Sarah Friar, Axios AI+ SF")

def picture(f):
    S.camera.location.x=0;S.camera.location.y=0
    if not 2500<=f<3240: raise ValueError(f)
    if f<2515:
        tax(2499+f-2500)
    elif f<2893:
        portrait(f)
    else:
        calendar(f)

def main():
    if os.environ.get("GITHUB_ACTIONS")!="true":
        raise RuntimeError("Blender picture runs are GitHub Actions only.")
    args=sys.argv[sys.argv.index("--")+1:]
    out=Path(os.environ.get("AVERO_FRAMES","/tmp/avero-ch02"))
    out.mkdir(parents=True,exist_ok=True)
    if args[0]=="frames": frames=range(int(args[1]),int(args[2]))
    elif args[0]=="stills": frames=map(int,args[1:])
    else: raise ValueError(args)
    for f in frames:
        clear()
        picture(f)
        save(out/("shot%05d.jpg"%f))
if __name__=="__main__":
    main()
