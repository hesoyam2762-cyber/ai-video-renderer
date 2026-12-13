"""AVERO Revenue: candidate chapter-one staging, frames [930, 2500).
Uses the original opening optical rig; all coordinates are in full-HD pixels.
Restaurant plate must be locally staged from licensed footage before rendering.
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORE = HERE.parent / "opening" / "scene.py"
# Load only camera/material/geometry functions. No opening render or stills run.
whole = CORE.read_text(encoding="utf-8")
source = whole.split("if '--' not in sys.argv:controls()", 1)[0]
# Continue the live Ohio composition across the locked edit, not a held raster.
source += "\n" + whole[whole.index("def ease(t,a,d):"):whole.index("def nyc(f):")]
# exec globals must be the same dict as locals for these scene helpers.
ns = {"__file__": str(CORE)}
exec(compile(source, str(CORE), "exec"), ns)
for name in "b S R A make rig mat rect quad mesh ink line circle desk leaves clear save ohio".split():
    globals()[name] = ns[name]

AMBER, INK, SLATE, WHITE, SILVER, WARM = "FFB16A", "07101B", "273D51", "F1F4F6", "7795AC", "C6B9A5"
F = {}
for style in ("Regular", "Medium", "SemiBold"):
    F[style] = b.data.fonts.load(str(A / (style + ".ttf")), check_existing=True)

def ramp(f, a, end):
    q = min(1.0, max(0.0, (f-a)/(end-a)))
    return q*q*(3-2*q)

def label(p, body, x, y, px, c=WHITE, style="Medium", z=2):
    font = b.data.curves.new("IBM Plex", "FONT")
    font.body, font.font, font.size = body, F[style], px/100
    font.materials.append(mat(c))
    q = make(body[:42], font, p)
    q.location = (x/100, -y/100, z/100)
    return q

def backdrop():
    desk()
    r = rig(z=-850)
    # Thin foreground diagonal, seen only on the edge of frame.
    rect(r, "101F2B", -1610, 463, 3230, 160, 1)

def credit(p, text, x=118, y=981):
    rect(p, AMBER, x, y-24, 4, 33, 3)
    label(p, text, x+20, y, 27, WHITE, z=4)

def folio(p, w, h):
    leaves(p, w, h, 22)
    rect(p, "BEB4A5", -w/2, -h/2, w, h, 0)
    # Quiet neutral body plate. The on-screen evidence card is not a facsimile.
    rect(p, "E8E2D9", -w/2+27, -h/2+30, w-54, h-60, 1)

def pace(f):
    if f<965:
        # Same Ohio object graph through the pause; a slow lens move carries it
        # across the fixed intro boundary without altering any locked frames.
        ohio(min(f/30,31.12))
        cam=S.camera
        cam.location.x=.0015*(f-929)
        cam.location.y=.0008*(f-929)
        return
    backdrop()
    r=rig(z=-880)
    base=mat("desk.jpg",sheen=(.14+ramp(f,965,1115)*.51,.35,.13,-.4))
    quad(r,base,-1500,-890,3000,1780)
    grit=rig(0,0,180)
    rect(grit,INK,0,179,1920,694,1)
    q=ramp(f,965,984)
    if f>=970:
        x=ramp(f,970,985)
        label(grit,"PACE",117+40*(1-q),572,235,WHITE,"SemiBold",3)
        rect(grit,AMBER,132,615,560*x,8,4)
        label(grit,"THE NUMBER BEHIND THE HEADLINE",136,723,48,SILVER,"Medium",3)
    else:
        rect(grit,AMBER,132,615,29*(1+q),8,4)

def report(f):
    backdrop()
    q=ramp(f,1115,1565)
    cam=S.camera
    cam.location.x=.006*q
    r=rig(0,0,110)
    paper=rig(1668-95*q,365+35*q,-100,.77+.045*q,(-21,-14,-13))
    leaves(paper,1180,1370,38)
    quad(paper,mat("book.jpg",sheen=(.25+.37*q,.31,.05,-.28)),-590,-685,1180,1370)
    rect(paper,"E6E0D6",-491,-369,777,577,1)
    label(paper,"DECEMBER 3", -439,-216,58,INK,"SemiBold",2)
    label(paper,"EDITORIAL SUMMARY", -439,-127,48,SLATE,z=2)
    for i,w in enumerate((603,445,575,330,464)):
        rect(paper,"B4ADA2",-438,-49+i*35,w,3,2)
    rect(r,AMBER,111,125,5,45,2)
    label(r,"THE WALL STREET JOURNAL  /  DEC 3, 2026",137,160,40,WHITE,z=3)
    rect(r,SLATE,115,206,966,2,2)
    label(r,"OpenAI revenue",110,373,103,WHITE,"SemiBold",3)
    if f>=1267:
        q=ramp(f,1267,1329)
        label(r,"~$50B",102+22*(1-q),625,237,WHITE,"SemiBold",3)
        rect(r,AMBER,120,661,652*q,9,4)
    if f>=1267:
        label(r,"REPORTED ANNUALIZED PACE",121,739,49,WHITE,z=3)
        label(r,"NOVEMBER 2026",121,798,43,WHITE,z=3)
        if f>=1323:
            emphasis=ramp(f,1323,1341)
            rect(r,AMBER,120,818,624*emphasis,3,3)
    if f>=1540:
        q=ramp(f,1540,1565)
        rect(r,SLATE,119,853,1016*q,107,3)
        if q>.95:
            label(r,"Nearly 20% below internal outlook",143,916,42,WHITE,"SemiBold",4)

def restaurant(f):
    # The licensed plate is required, never silently replaced by unrelated stock.
    plate = Path(os.environ["AVERO_RESTAURANT_PLATES"]) / ("cafe%04d.jpg" % (f-1701))
    if not plate.is_file():
        raise FileNotFoundError(plate)
    q = ramp(f,1701,1859)
    bg = rig(960-25*q, 540+8*q, -160, 1.035)
    quad(bg, mat(str(plate)), -960,-540,1920,1080)
    p = rig(0,0,180)
    rect(p, INK, 85, 900, 501, 85, 1)
    rect(p, AMBER, 117, 920, 5, 47, 3)
    label(p, "RESTAURANT EXAMPLE", 141, 958, 41, WHITE, "SemiBold", 4)
    if f >= 1749:
        badge = rig(1486+60*(1-q), 205, 260)
        rect(badge, INK, -195,-65,355,128)
        label(badge,"JANUARY",-156,19,57)

def receipt(f):
    backdrop()
    q = ramp(f,1865,2150)
    p = rig(911+97*q, 495+92*q, 88, .97-.07*q, (-17+8*q, -11+7*q, -9+8*q))
    folio(p, 1330, 795)
    label(p, "RESTAURANT EXAMPLE", -518,-255,37,SLATE,z=3)
    label(p, "NOVEMBER", -517,-144,62,INK,"SemiBold",3)
    if f >= 1883:
        label(p, "$100,000", -527,50,154,INK,"SemiBold",3)
        label(p, "REVENUE THAT MONTH", -518,123,33,SLATE,z=3)
    if f >= 2046:
        q = ramp(f,2046,2070)
        rect(p, SLATE,-532,186,1090,128,3)
        label(p,"×12   =   $1.2M ANNUALIZED",-487,267,59,WHITE,"SemiBold",4)
        rect(p, AMBER,-532,307,1090*q,4,4)

def tax(f):
    backdrop()
    q=ramp(f,2198,2367)
    p=rig(0,0,170)
    # Timeline spans the viewing plane; the anchored November ticket has depth.
    label(p,"RESTAURANT EXAMPLE   /   YEAR-END RECORD",93,151,35,SILVER,z=3)
    if f >= 2321:
        u=ramp(f,2321,2335)
        label(p,"What happened in the other months?",89,343+19*(1-u),75,WHITE,"SemiBold",3)
    line(p,SILVER,103,622,1780,622,2,1)
    for i,mon in enumerate(("J","F","M","A","M","J","J","A","S","O","N","D")):
        x=103+i*148.5
        rect(p,SLATE,x,492,112,112,2)
        label(p,mon,x+34,560,39,WHITE,z=4)
        line(p,SILVER,x+56,610,x+56,634,2,2)
        if mon=="N":
            card=rig(x+55,0,13+25*q,1,(0,0,-6+4*q),p=p)
            rect(card,WARM,-58,481-29*q,115,119,2)
            label(card,"N",-20,551-29*q,46,INK,"SemiBold",3)
            rect(card,AMBER,-58,600-29*q,115,7,3)
        elif f>=2359+i:
            label(p,"?",x+39,697,44,SILVER,z=3)
    if f>=2326:
        label(p,"ACTUAL FULL-YEAR REVENUE: UNKNOWN",95,855,53,WHITE,"SemiBold",3)

def picture(f):
    S.camera.location.x=0
    S.camera.location.y=0
    if 930 <= f < 1115: pace(f)
    elif 1115 <= f < 1701: report(f)
    elif 1701 <= f < 1865: restaurant(f)
    elif 1865 <= f < 2198: receipt(f)
    elif 2198 <= f < 2500: tax(f)
    else: raise ValueError(f)

def main():
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise RuntimeError("Blender picture runs are GitHub Actions only.")
    args=sys.argv[sys.argv.index("--")+1:]
    out=Path(os.environ.get("AVERO_FRAMES", "/tmp/avero-ch01"))
    out.mkdir(parents=True,exist_ok=True)
    if args[0]=="frames":
        frames=range(int(args[1]),int(args[2]))
    elif args[0]=="stills":
        frames=map(int,args[1:])
    else:
        raise ValueError(args)
    for f in frames:
        clear()
        picture(f)
        save(out / ("shot%05d.jpg" % f))

if __name__ == "__main__":
    main()
