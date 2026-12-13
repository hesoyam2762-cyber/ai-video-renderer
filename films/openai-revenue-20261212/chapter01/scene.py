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
source = CORE.read_text(encoding="utf-8").split("if '--' not in sys.argv:controls()", 1)[0]
# exec globals must be the same dict as locals for these scene helpers.
ns = {"__file__": str(CORE)}
exec(compile(source, str(CORE), "exec"), ns)
for name in "b S R A make rig mat rect quad mesh ink line circle desk leaves clear save".split():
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
    backdrop()
    q = ramp(f, 930, 966)
    p = rig(906+44*q, 522+23*q, 80, .91+.07*q, (-12, 8-7*q, -5+4*q))
    folio(p, 1510, 846)
    label(p, "01  /  THE REVENUE NUMBER", -591, -235, 39, SLATE, z=3)
    if f >= 970:
        x = ramp(f,970,985)
        label(p, "PACE", -596+21*(1-x), 105, 235, INK, "SemiBold", 3)
        rect(p, AMBER, -585, 130, 506*x, 7, 4)

def report(f):
    backdrop()
    q = ramp(f, 1115, 1590)
    p = rig(930+75*q, 540-27*q, 60, .85+.08*q, (-10+4*q, -7, 3-4*q))
    folio(p, 1620, 900)
    label(p, "THE WALL STREET JOURNAL  /  DEC 3, 2026", -673, -288, 33, INK, z=3)
    rect(p, SLATE, -674, -244, 1330, 2, 3)
    label(p, "OpenAI revenue", -673, -106, 92, INK, "SemiBold", 3)
    if f >= 1267:
        q = ramp(f,1267,1329)
        label(p, "~$50B", -677+22*(1-q), 115, 215, INK, "SemiBold", 3)
        rect(p, AMBER, -664, 145, 622*q, 9, 4)
    if f >= 1323:
        label(p, "REPORTED ANNUALIZED PACE  /  END OF NOVEMBER", -670, 232, 34, SLATE, z=3)
    if f >= 1540:
        q = ramp(f,1540,1565)
        rect(p, SLATE, 86, 18, 535*q, 181, 3)
        if q>.95:
            label(p, "Nearly 20% below", 111, 81, 50, WHITE, "SemiBold", 4)
            label(p, "INTERNAL OUTLOOK", 116, 144, 30, SILVER, z=4)

def restaurant(f):
    # The licensed plate is required, never silently replaced by unrelated stock.
    plate = Path(os.environ["AVERO_RESTAURANT_PLATES"]) / ("cafe%04d.jpg" % (f-1701))
    if not plate.is_file():
        raise FileNotFoundError(plate)
    q = ramp(f,1701,1859)
    bg = rig(960-25*q, 540+8*q, -160, 1.035)
    quad(bg, mat(str(plate)), -960,-540,1920,1080)
    p = rig(0,0,180)
    rect(p, INK, 85, 918, 472, 67, 1)
    credit(p, "RESTAURANT EXAMPLE", 116, 959)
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
    if f >= 2058:
        q = ramp(f,2058,2086)
        rect(p, SLATE,-532,186,1090*q,128,3)
        if q>.95:
            label(p,"×12   =   $1.2M ANNUALIZED",-487,267,59,WHITE,"SemiBold",4)

def tax(f):
    backdrop()
    q = ramp(f,2198,2367)
    p = rig(970-54*q, 570-48*q, 75, .88+.10*q, (-16+8*q, 8-7*q, 5-6*q))
    folio(p, 1480, 860)
    label(p,"RESTAURANT EXAMPLE   /   YEAR-END RECORD",-611,-280,33,SLATE,z=3)
    label(p,"What happened in the other months?",-616,-115,65,INK,"SemiBold",3)
    for i, mon in enumerate(("J","F","M","A","M","J","J","A","S","O","N","D")):
        x = -605 + i*101
        rect(p, SLATE if mon == "N" else "CAC3B7",x,13,87,111,3)
        label(p,mon,x+21,88,44,WHITE if mon == "N" else INK,z=4)
        if mon=="N":
            rect(p,AMBER,x,116,87,8,4)
        elif f>=2330+i*2:
            label(p,"?",x+23,177,44,SLATE,z=3)
    if f >= 2326:
        label(p, "ACTUAL FULL-YEAR REVENUE: UNKNOWN", -604,296,49,INK,"SemiBold",3)

def picture(f):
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
