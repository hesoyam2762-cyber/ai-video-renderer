import argparse, difflib, hashlib, json, wave
from pathlib import Path
C=((11.920,328.460),(338.980,660.060),(671.570,957.740))
SIG="ce6e8c7262c79ead628eb79389ee54c329115ee24a24f57b4235808e9ad4cf43"
a=argparse.ArgumentParser()
a.add_argument("source",type=Path); a.add_argument("output",type=Path)
p=a.parse_args(); p.output.mkdir(parents=True,exist_ok=True)
def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
original=p.source/"voice.wav"
assert digest(original)==SIG
with wave.open(str(original),"rb") as r:
    assert r.getframerate()==24000 and r.getnchannels()==1 and r.getsampwidth()==2
    params=r.getparams()
    assert r.getnframes()==round(C[-1][1]*24000)
    out=[]
    for lo,hi in C:
        r.setpos(round(lo*24000))
        out.append(r.readframes(round(hi*24000)-round(lo*24000)))
outf=p.output/"voice.wav"
with wave.open(str(outf),"wb") as w:
    w.setparams(params)
    w.writeframes(b"".join(out))
with wave.open(str(outf),"rb") as r:
    assert r.readframes(r.getnframes())==b"".join(out)
    duration=r.getnframes()/r.getframerate()
prev=json.loads((p.source/"words.json").read_text())
obs=json.loads((p.source/"alignment-diagnostic.json").read_text())["medium.en"]["recognized"]
offset=0; observed=[]
for lo,hi in C:
    for x in obs:
        if x["start"]>=lo and x["end"]<=hi:
            observed.append(dict(word=x["word"],start=round(x["start"]-lo+offset,6),end=round(x["end"]-lo+offset,6)))
    offset+=hi-lo
assert [x["word"] for x in observed[:4]]==["a","company","in","oregon"]
assert [x["word"] for x in observed[-6:]]==["you","know","exactly","who","i","mean"]
assert "do not speak this direction" not in " ".join(x["word"] for x in observed)
expected=[x["word"] for x in prev["words"]]
blocks=difflib.SequenceMatcher(a=expected,b=[x["word"] for x in observed],autojunk=False).get_matching_blocks()
rows=[dict(index=i,word=w,start=None,end=None) for i,w in enumerate(expected)]
for ia,ib,n in blocks:
    for i in range(n):
        rows[ia+i].update(start=observed[ib+i]["start"],end=observed[ib+i]["end"])
ratio=sum(x["start"] is not None for x in rows)/max(len(observed),len(expected))
assert ratio>=.95
sha=digest(outf)
new=dict(prev,engine="faster-whisper/medium.en",voice_sha256=sha,duration_seconds=duration,match_ratio=ratio,words=rows)
(p.output/"words.json").write_text(json.dumps(new,ensure_ascii=False,indent=2)+"\n")
(p.output/"cut-recognized.json").write_text(json.dumps(observed,ensure_ascii=False,indent=2)+"\n")
meta=json.loads((p.source/"narration.json").read_text())
meta.update(source_narration_hash=SIG,final_sha256=sha,voice_sha256=sha,final_duration_seconds=duration,stage="verified instruction-removal cut",kept_source_spans_seconds=C)
(p.output/"narration.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2)+"\n")
print(json.dumps(dict(match_ratio=ratio,duration=duration,sha256=sha,kept=C)))
