#!/usr/bin/env python3
"""Build a scene cue map using the locked Algenib track and actual aligned words."""
import hashlib, json, math, re, sys, unicodedata
from pathlib import Path
src, timing, out = map(Path, sys.argv[1:4])
cfg=json.loads(src.read_text())
doc=json.loads(timing.read_text())
token=re.compile(r"[^\W_]+(?:'[^\W_]+)*",re.UNICODE)
def words(s):
    return token.findall(unicodedata.normalize("NFKC",s).lower().replace("’","'"))
paras=[p.strip() for section in cfg["full_sections"] for p in re.split(r"\n\s*\n",section) if p.strip()]
if len(paras)!=26: raise SystemExit(f"Unexpected semantic paragraph count: {len(paras)}")
groups=[[p] for p in paras[:24]]+[[paras[24],paras[25]]]
rows=doc["words"]
assert words(" ".join(paras))==[x["word"] for x in rows]
assert doc["match_ratio"]>=.95
def begin(i,j):
    valid=[r["start"] for r in rows[i:j] if r.get("start") is not None]
    if not valid: raise RuntimeError(f"No timed words for scene range {i}:{j}")
    return min(valid)
starts=[];i=0
for k,group in enumerate(groups,1):
    w=words(" ".join(group));j=i+len(w)
    start=0 if k==1 else 30.0 if k==2 else begin(i,j)
    if k==2 and not 29.8<=begin(i,j)<=31.8:
        raise RuntimeError(f"Approved intro boundary deviates from actual continuation: {begin(i,j)}")
    starts.append((k,start,i,j,w[:6]))
    i=j
fend=math.ceil(float(doc["duration_seconds"])*30)
results=[]
for n,(k,start,a,b,tokens) in enumerate(starts):
    first=round(start*30);last=round(starts[n+1][1]*30) if n+1<len(starts) else fend
    if first>=last: raise RuntimeError((k,first,last))
    result=dict(scene=k,start_frame=first,end_frame_exclusive=last,duration=round((last-first)/30,3),start_word_index=a,end_word_index_exclusive=b,anchor_words=" ".join(tokens))
    result["timing_review_required"]=(not 19<=result["duration"]<=44)
    results.append(result)
assert results[0]["end_frame_exclusive"]==900
out.write_text(json.dumps({"fps":30,"total_frames":fend,"voice_sha256":doc.get("voice_sha256"),"scenes":results},ensure_ascii=False,indent=2)+"\n")
print(f"{len(results)} semantic scenes, {fend} frames, {fend/30:.2f} seconds")
