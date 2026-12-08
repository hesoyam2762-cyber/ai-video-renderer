#!/usr/bin/env python3
"""Build a frame-perfect physics edit from observed narration timing and licensed assets."""
import json, math, sys, urllib.parse, urllib.request, re
from pathlib import Path
FPS=30
BUCKET="https://storage.googleapis.com/physics-iq-benchmark/"
INDEX="https://storage.googleapis.com/storage/v1/b/physics-iq-benchmark/o?prefix=full-videos%2Ftake-1%2F30FPS%2F&maxResults=250"
SITE="https://physics-iq.github.io/"
LICENSE="CC BY 4.0, Physics-IQ / Motamed et al.; edited excerpt"
# Each list follows the subjects introduced in the chapter. Center angles only.
REAL=[
 [194,191,188,197,173,182,2],
 [32,29,179,20,8,11,23,26],
 [131,65,68,89,71,185,86,128],
 [176,122,119,74,77,80,83,155],
 [5,14,47,50,53,95,98,101],
 [35,104,161,170,134,137,143,158]
]
COMPARE=[[(194,"pika_weight","weight")],[],
         [(131,"sora_paint","paint"),(131,"runway_paint","paint")],
         [(176,"sora_teapot","teapot"),(176,"runway_teapot","teapot")],
         [],[]]
CH=["THE PILLOW TEST","FOLLOW THE CONTACT","TRACE THE PAINT","ONE RIGID OBJECT","SAME INPUT, DIFFERENT TEST","WATCH THE CAUSE"]
WORDS=[("Weight","Contact","The sheet"),("Approach","Contact","Response"),("Brush","Paint","The trail"),
       ("Handle","Body","Spout"),("Starting state","Continuation","Evaluation"),("Object","Cause","Consequence")]
STILLS=[[194,197,2,191,20],[32,194,188,8,23,26],[131,65,89,71,185,86],[176,122,74,77,80,155],[14,47,50,53,95,98],[143,194,176,35,104,161]]
ANCHORS=[
 ["weight","pillow","green","camera","model","lighting","research","causal"],
 ["rolling","balls","contact","camera","pillow","paper","duck","green"],
 ["paint","brush","patch","area","glass","tray","spill","stream"],
 ["teapot","rotation","spout","mirror","reflect","lamp","shadow","motion blur"],
 ["starting","multiple frames","speed","camera takes","verified","score","models","state"],
 ["brush","paint","weight","pillow","teapot","handle","simulation","prediction"]]

KEYS=[
 (r"green|sheet|pillow|fabric|cloth", [194,191]),
 (r"paint|bristle|brush|dollop|patch", [131]),
 (r"teapot|spout|handle", [176,122]),
 (r"mirror|reflection", [122,119,155]),
 (r"lamp|shadow|highlight", [74,77,80,83]),
 (r"liquid|pour|dispenser|rim|spill|stream", [65,89,71,185,86]),
 (r"tray|overfill", [89]),
 (r"duck", [8,62,197,56]),
 (r"rolling|two balls|collision|tennis|pipes", [32,29,20,23,26]),
 (r"weight|heavy", [194,188,191,197]),
 (r"domino|track|block", [35,47,50,53,104,161,182,2]),
 (r"magnet|wrench", [95,98,101])
]
def choose(sources,cue,source,kind):
 if kind not in ("video","still") or not source:return source
 low=cue.lower()
 candidates=[k for rx,ii in KEYS if re.search(rx,low) for k in ii]
 if source in candidates or not candidates:return source
 candidates=[k for k in candidates if k in sources]
 return candidates[0] if candidates else source

def mul(n,x):return int(round(n*x))
def allocate(total,n,weights,cap=None):
 w=sum(weights[:n]);out=[math.floor(total*k/w) for k in weights[:n]]
 for i in range(total-sum(out)):out[i%n]+=1
 if cap and max(out)>cap:
  for i in range(n):
   extra=max(out[i]-cap,0);out[i]-=extra
   while extra:
    q=min(range(n),key=lambda j:out[j]);out[q]+=1;extra-=1
 return out
def anchor(cues,center):
 opts=[x for x in cues if x["start"]<=center<x["end"]] or sorted(cues,key=lambda x:abs(x["start"]-center))[:1]
 return opts[0]["text"].strip()

def word_align(shots, alignment):
 if not alignment:return 0
 words=[w for w in alignment["words"] if w["start"] is not None]
 total=0
 for i,s in enumerate(shots):
  if i==0:continue
  old=s["cut"];prev=shots[i-1]
  near=[w for w in words if abs(round(w["start"]*FPS)-old)<=21]
  near.sort(key=lambda w:abs(round(w["start"]*FPS)-old)- (4 if re.search(r"ball|paint|brush|teapot|weight|pillow|mirror|paper|liquid|glass|light|stream|handle|spout|tray|model|contact",w["word"]) else 0))
  for w in near:
   new=round(w["start"]*FPS)
   d=new-old
   if prev["frames"]+d<70 or s["frames"]-d<70:continue
   if (prev["kind"]=="video" and prev["frames"]+d>238) or (s["kind"]=="video" and s["frames"]-d>238):continue
   if (prev["kind"]=="compare" or s["kind"]=="compare") and abs(d)>7:continue
   prev["frames"]+=d;s["frames"]-=d;s["cut"]=new
   s["anchor_word_idx"]=w["index"];s["anchor_word"]=w["word"];s["anchor_seconds"]=w["start"]
   total+=1
   break
 return total

def main(timing,out,words=None):
 q=json.loads(Path(timing).read_text()); end=round(q["duration_seconds"]*FPS)
 with urllib.request.urlopen(INDEX,timeout=40) as f:raw=json.load(f)
 db={int(x["name"].split("/")[-1][:4]):BUCKET+urllib.parse.quote(x["name"],safe="/") for x in raw["items"]}
 shots=[]
 plan_cues=[]
 used=set()
 def candidate(k,take=1):
  u=db[k]
  return u if take==1 else u.replace("take-1","take-2").replace(f"/{k:04}_",f"/{k+198:04}_")
 for i,p in enumerate(q["parts"]):
  lo=round(p["seconds_in"]*FPS)
  hi=round(q["parts"][i+1]["seconds_in"]*FPS) if i+1<len(q["parts"]) else end
  n=hi-lo;cues=p["internal_timing"];plan_cues.extend(cues)
  vs=allocate(mul(n,.342),len(REAL[i]),[1,1,1.04,.98,1,1.03,1.06,1],240)
  ss=allocate(mul(n,.235),len(STILLS[i]),[1,.9,1,1.05,1,1],270)
  comps=COMPARE[i]; ac=[126]*len(comps)
  mc=n-sum(vs)-sum(ss)-sum(ac)
  nm=7 if n>=3850 else 6
  ms=allocate(mc,nm,[.96,1.0,1.11,1.03,1.04,.98,1.02])
  slots={"video":[(k,d,None) for k,d in zip(REAL[i],vs)],
         "still":[(k,d,None) for k,d in zip(STILLS[i],ss)],
         "compare":[(k,d,(a,c)) for (k,a,c),d in zip(comps,ac)],
         "motion":[(None,d,None) for d in ms]}
  # Different transitions per chapter. Compare follows the relevant subject.
  patterns=[
     "v s c m v m s v v s m v s m v v m s m",
     "v v m s c v s m v v s m v s v m s m",
     "s v c m v c s v v m s v m s v s m v m",
     "v s m c v m s c v s v m s v m s v v m",
     "m s v m v s v s m v v m s v s m v s m",
     "v m c s v s v m v s m v s v m s v m"]
  order=list(patterns[i].replace(" ",""));m={"v":"video","s":"still","c":"compare","m":"motion"}
  order+=[c for _ in range(8) for c in "vmsc"]
  cur=lo;seq=0
  for c in order:
   kind=m[c];b=slots[kind]
   if not b:continue
   source,frames,cmp=b.pop(0)
   middle=(cur+frames/2)/FPS;cue=anchor(cues,middle)
   if source and kind in ("video","still"):
    chosen=choose([source]+[j[0] for j in b],cue,source,kind)
    if chosen!=source:
     j=next(j for j,x in enumerate(b) if x[0]==chosen)
     b[j]=(source,*b[j][1:])
     source=chosen
   shot=dict(i=len(shots),section=i,seq=seq,kind=kind,cut=cur,frames=frames,cue=cue,chapter=CH[i],terms=WORDS[i])
   if source:
    # Each excerpt and freeze frame is selected from a distinct source file.
    # A comparison may use the same physical setup but a different take or perspective.
    possible=[source] if kind=="video" else ([source-1,source+1,source] if kind=="still" else [source+1,source-1])
    selected=next(((k,t,candidate(k,t)) for t in (1,2) for k in possible if k in db and candidate(k,t) not in used),None)
    if selected is None:raise ValueError(f"No unused source for {kind} {source}")
    k,t,url=selected;used.add(url)
    shot.update(source_id=source,source_variant=k,source_take=t,url=url,source_license=LICENSE,real_pixels=[3840,2160])
   if kind=="motion":
    pn=cue.lower()
    groups=[(key,ids) for key,ids in KEYS if re.search(key,pn)]
    guide=tuple(k for _,ids in groups for k in ids)+tuple(STILLS[i])+tuple(REAL[i])
    shot.update(design_id=f"chapter-{i+1}-cue-{seq}",motion_guide=list(dict.fromkeys(guide)),subject_terms=[x[0] for x in groups])
   if kind=="compare":
    name,case=cmp;shot.update(example=SITE+case+"/"+name+".gif",model={"pika":"Pika 1.0","sora":"Sora (image to video)","runway":"Runway Gen 3"}[name.split("_")[0]],case=case)
   if source and kind in ("video","still"):
    shot["source_seek"]=round((((i+3)*17+(seq+1)*11)%23)/30,3)
   shots.append(shot)
   seq+=1;cur+=frames
  assert cur==hi
 anchors=word_align(shots,json.loads(Path(words).read_text()) if words else None)
 # Allocate motion backplates last; no camera source already used by another shot.
 # Reserve the exact sources for the narrated examples, before filling transitional
 # context shots. Tag the physical family of each insert, not a random word.
 priority={3:[194],44:[131],66:[176],109:[131]}
 for s in sorted(shots,key=lambda x:(x["i"] not in priority,x["i"])):
  if s["kind"]!="motion":continue
  if s["i"] in priority:s["motion_guide"]=priority[s["i"]]+s["motion_guide"]
  options=[(k,v,t,candidate(v,t)) for k in s["motion_guide"] for t in (1,2) for v in (k-1,k+1,k) if v in db and candidate(v,t) not in used]
  if not options:raise ValueError(f"No unique motion evidence for {s['design_id']}")
  k,v,t,url=options[0]
  used.add(url)
  s.update(evidence_id=k,source_variant=v,source_take=t,evidence_url=url,source_license=LICENSE,real_pixels=[3840,2160])
 assert len(used)==len(shots)
 assert len({s['design_id'] for s in shots if s['kind']=='motion'})==sum(s['kind']=='motion' for s in shots)
 assert sum(x["frames"] for x in shots)==end
 cats={c:sum(x["frames"] for x in shots if x["kind"]==c)/end for c in ["video","still","compare","motion"]}
 assert .30<=cats["video"]<=.35, cats
 assert all(s["frames"]<=300 for s in shots if s["kind"]=="video")
 # Split only between shots. Runtime balance, no splice through a graphic.
 batches=[];remaining=shots.copy();used=0
 for i in range(12):
  b=[];bound=end*(i+1)/12
  while remaining and (not b or used+remaining[0]["frames"]/2<bound or i==11):
   s=remaining.pop(0);b.append(s);used+=s["frames"]
  assert b;batches.append(b)
 if remaining:raise ValueError("unassigned shots")
 r=dict(narration=q["narrated_words"],duration=q["duration_seconds"],frames=end,categories=cats,batches=batches,word_linked_cuts=anchors)
 Path(out).write_text(json.dumps(r,indent=2));print(f"{len(shots)} shots, {end} frames, mix={cats}")
if __name__=="__main__":main(*sys.argv[1:])
