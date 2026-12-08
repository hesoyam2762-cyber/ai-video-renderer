#!/usr/bin/env python3
"""Measure words in delivered narration; match the recognized stream to the script."""
import json,re,sys,unicodedata,subprocess
import numpy as np
from difflib import SequenceMatcher
from pathlib import Path
from faster_whisper import WhisperModel

def norm(s):
    s=unicodedata.normalize("NFKC",s).lower().replace("’","'")
    return re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)?",s)
voice, script, path=sys.argv[1:]
sections=json.loads(Path(script).read_text())
recognizer=WhisperModel("base.en",device="cpu",compute_type="int8",cpu_threads=4)
raw=subprocess.check_output(["ffmpeg","-v","error","-i",voice,"-vn","-ar","16000","-ac","1","-f","f32le","-"])
segments,_=recognizer.transcribe(np.frombuffer(raw,dtype=np.float32),language="en",word_timestamps=True,beam_size=3,vad_filter=True,condition_on_previous_text=False)
heard=[]
for seg in segments:
    for word in seg.words or []:
        tokens=norm(word.word)
        for t in tokens:
            heard.append(dict(word=t,start=round(word.start,3),end=round(word.end,3),prob=round(word.probability,3)))
expected=[];section_ends=[]
for sec in sections:
    expected+=norm(sec);section_ends.append(len(expected))
target=[w["word"] for w in heard]
m=SequenceMatcher(None,expected,target,autojunk=False); matches={}
for block in m.get_matching_blocks():
    for idx in range(block.size):matches[block.a+idx]=heard[block.b+idx]
if not heard or len(matches)/len(expected)<.85:
    raise ValueError(f"Too few aligned words: {len(matches)}/{len(expected)}")
a=[]
for i,w in enumerate(expected):
    x=matches.get(i)
    a.append(dict(index=i,word=w,start=x["start"] if x else None,end=x["end"] if x else None))
Path(path).write_text(json.dumps(dict(words=a,section_ends=section_ends,matched=len(matches),expected=len(expected),coverage=len(matches)/len(expected)),indent=2))
print(f"Word timing: {len(matches)} of {len(expected)} script tokens backed by recorded speech")
