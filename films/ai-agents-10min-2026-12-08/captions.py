from faster_whisper import WhisperModel
from pathlib import Path
import subprocess
import numpy as np
import sys
audio,out=sys.argv[1:]
def stamp(sec):
    ms=round(sec*1000)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}.{ms%1000:03}"
m=WhisperModel("base.en",device="cpu",compute_type="int8",cpu_threads=4)
pcm=subprocess.check_output(["ffmpeg","-v","error","-i",audio,"-vn","-ac","1","-ar","16000","-f","f32le","-"])
segments,_=m.transcribe(np.frombuffer(pcm,dtype=np.float32),language="en",word_timestamps=True,vad_filter=True,beam_size=3)
lines=["WEBVTT",""]
for seg in segments:
    words=[w for w in (seg.words or []) if w.word.strip()]
    current=[]
    for w in words:
        if current and (len("".join(x.word for x in current)+w.word)>72 or w.end-current[0].start>5):
            lines.extend([f"{stamp(current[0].start)} --> {stamp(current[-1].end)}","".join(x.word for x in current).strip(),""])
            current=[]
        current.append(w)
    if current:
        lines.extend([f"{stamp(current[0].start)} --> {stamp(current[-1].end)}","".join(x.word for x in current).strip(),""])
if len(lines)<5: raise SystemExit("No English captions were transcribed")
Path(out).write_text("\n".join(lines)+"\n",encoding="utf-8")
