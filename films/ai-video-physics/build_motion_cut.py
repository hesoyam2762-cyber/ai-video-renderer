import json,sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:]);p=json.loads(src.read_text())
shots={s["i"]:s for b in p["batches"] for s in b}
assert shots[2]["kind"]=="compare" and shots[5]["kind"]=="motion"
media={"kind","url","source_id","source_variant","source_take","source_license","real_pixels","example","model","case","source_seek","design_id","motion_guide","subject_terms","evidence_id","evidence_url"}
a,b=shots[2],shots[5]
old={k:v for k,v in a.items() if k in media}
for s in (a,b):
 for k in media:s.pop(k,None)
b.update(old)
a.update(kind="motion",design_id="weight-paper-prologue")
for s in shots.values():
 if s["kind"]=="motion":s["design_id"]=f"motion-cut-{s['i']:03}"
p["categories"]={k:sum(s["frames"] for s in shots.values() if s["kind"]==k)/p["frames"] for k in ("video","still","compare","motion")}
assert .30<=p["categories"]["video"]<=.35
assert sum(s["frames"] for s in shots.values())==p["frames"]
assert len({s["url"] for s in shots.values() if "url" in s})==sum("url" in s for s in shots.values())
dst.write_text(json.dumps(p,indent=2))
