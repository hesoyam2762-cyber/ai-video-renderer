#!/usr/bin/env python3
"""Align the actual narration WAV against its script, never invent timings."""
from __future__ import annotations
import argparse, difflib, hashlib, json, re, unicodedata, wave
from pathlib import Path
TOKEN = re.compile(r"[^\W_]+(?:'[^\W_]+)*", re.UNICODE)

def words(s):
    return TOKEN.findall(unicodedata.normalize("NFKC",s).lower().replace("’","'").replace("ё","е"))

def sha(path):
    with open(path,"rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def align(expected, recognized, duration):
    observed=[item["word"] for item in recognized]
    rows=[dict(index=i,word=w,start=None,end=None) for i,w in enumerate(expected)]
    blocks=difflib.SequenceMatcher(a=expected,b=observed,autojunk=False).get_matching_blocks()
    for a,b,n in blocks:
        for i in range(n):
            t=recognized[b+i]
            rows[a+i].update(start=t["start"],end=t["end"])
    matched=sum(z["start"] is not None for z in rows)
    return rows, matched/max(len(expected),len(observed),1)

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--language",choices=("en","ru"),default="en")
    a.add_argument("voice",type=Path);a.add_argument("sections",type=Path);a.add_argument("output",type=Path)
    p=a.parse_args()
    from faster_whisper import WhisperModel
    payload=json.loads(p.sections.read_text(encoding="utf-8"))
    sections=payload if isinstance(payload,list) else payload["sections"]
    expected=words(" ".join(sections))
    if not expected:raise SystemExit("Empty narration script")
    with wave.open(str(p.voice),"rb") as wav:
        duration=wav.getnframes()/wav.getframerate()
    checkpoint="small.en" if p.language=="en" else "medium"
    model=WhisperModel(checkpoint,device="cpu",compute_type="int8")
    segments,_=model.transcribe(str(p.voice),language=p.language,word_timestamps=True,beam_size=5,
                                vad_filter=False,condition_on_previous_text=False)
    recognized=[]
    for s in segments:
        for w in s.words or ():
            for token in words(w.word):
                lo=max(0.0,float(w.start));hi=min(duration,float(w.end))
                if hi>=lo:
                    recognized.append(dict(word=token,start=round(lo,6),end=round(hi,6)))
    rows,ratio=align(expected,recognized,duration)
    p.output.parent.mkdir(exist_ok=True,parents=True)
    data=dict(schema=1,engine="faster-whisper/"+checkpoint,language=p.language,voice_sha256=sha(p.voice),
              script_sha256=sha(p.sections),duration_seconds=duration,match_ratio=ratio,words=rows)
    p.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if ratio<.95:raise SystemExit(f"Only {ratio:.1%} of script/recognized words agree; review actual narration")
    print(f"Matched {ratio:.1%}; {duration:.3f}s")
if __name__=="__main__":main()
