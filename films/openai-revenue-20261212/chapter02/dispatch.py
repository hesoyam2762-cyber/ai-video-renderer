"""Shared chapter 2 renderer; picture only, absolute frames [2500,5968)."""
import os
import runpy
import sys
from pathlib import Path
assert os.environ.get("GITHUB_ACTIONS")=="true"
base=Path(__file__).resolve().parent
parts={}
def source(frame):
    name="ads_scene.py" if frame<3204 else "windows_scene.py"
    if name not in parts: parts[name]=runpy.run_path(str(base/name))
    return parts[name]
args=sys.argv[sys.argv.index("--")+1:]
frames=range(int(args[1]),int(args[2])) if args[0]=="frames" else [int(k) for k in args[1:]]
out=Path(os.environ.get("AVERO_FRAMES","/tmp/avero-ch02"))
out.mkdir(parents=True,exist_ok=True)
for f in frames:
    assert 2500<=f<5968,f
    s=source(f)
    # Loading a new scene clears Blender's previous factory datablocks; the
    # workflow runs only increasing frame order for a given process.
    s["clear"]()
    s["picture"](f)
    s["save"](out/("shot%05d.jpg"%f))
