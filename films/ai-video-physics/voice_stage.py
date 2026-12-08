import io
import time
import json
import os
from pathlib import Path
import re
import subprocess
from difflib import SequenceMatcher

import numpy as np
from faster_whisper import WhisperModel

# Use the existing Google endpoint and Algenib voice, but do not concatenate
# prose directions to the narration. Empty style leaves only a line break.
from scripts.generate_gemini_tts import request_audio, wav_info, join_wavs

root=Path(__file__).parent
out=Path("voice")
out.mkdir(exist_ok=True)
sections=json.loads((root/"narration/sections.json").read_text())
key=os.environ.get("GEMINI_API_KEY","").strip()
if not key: raise SystemExit("Google narration credential is unavailable")
words=sum(len(s.split()) for s in sections)
if not 2400<=words<=2800 or any(len(s.split())>1000 for s in sections):
    raise SystemExit("Narration word count is outside the agreed band")
model="gemini-3.8-flash-tts"
voice="Algenib"
recognizer=WhisperModel("base.en",device="cpu",compute_type="int8",cpu_threads=4)

def normalize(s):
    return " ".join(re.findall(r"[a-z0-9]+",s.lower()))
def transcribe(wav_path, seconds=None):
    cmd=["ffmpeg","-v","error","-i",str(wav_path),"-vn"]
    if seconds:cmd+=["-t",str(seconds)]
    raw=subprocess.check_output([*cmd,"-ar","16000","-ac","1","-f","f32le","-"])
    segs,_=recognizer.transcribe(np.frombuffer(raw,dtype=np.float32),language="en",word_timestamps=True,beam_size=3,vad_filter=True)
    records=[{"start":s.start,"end":s.end,"text":s.text.strip()} for s in segs if s.text.strip()]
    return records

def opening_gate(exact,records,window=12):
    items=normalize(" ".join(r["text"] for r in records)).split()[:window]
    reference=normalize(exact).split()[:window]
    score=SequenceMatcher(None,reference,items).ratio()
    if score<.72:raise ValueError("Google audio did not begin with the supplied narration")
    return score

def spaced(exact):
    for delay in (0, 40, 100, 160):
        if delay: time.sleep(delay)
        try:
            return request_audio(key,model,voice,"",exact)
        except RuntimeError as err:
            if "429" not in str(err) or delay==160: raise
            print("Google returned a rate limit; waiting before retry",flush=True)
pilot_text="A convincing picture is not the same as a convincing prediction."
pilot=out/"pilot.wav"
pilot.write_bytes(spaced(pilot_text))
print(f"Algenib pilot opening match: {opening_gate(pilot_text,transcribe(pilot,15),9):.0%}",flush=True)
parts=[]; timings=[]; elapsed=0.0
for i,exact in enumerate(sections):
    file=out/f"part-{i+1:02}.wav"
    if file.exists():
        b=file.read_bytes()
    else:
        time.sleep(27)
        b=spaced(exact)
        file.write_bytes(b)
    _,_,length=wav_info(b)
    cues=transcribe(file)
    score=opening_gate(exact,cues)
    parts.append(b)
    timings.append({"part":i+1,"duration_seconds":length,"seconds_in":elapsed,"words":len(exact.split()),"opening_match":score,
                    "internal_timing":[{"start":elapsed+c["start"],"end":elapsed+c["end"],"text":c["text"]} for c in cues]})
    (out/"checkpoint.json").write_text(json.dumps({"blocks":timings},indent=2))
    elapsed+=length
    print(f"Algenib block {i+1}/{len(sections)}: {length:.1f}s; opening checked",flush=True)
duration=join_wavs(parts,out/"voice.wav")
(out/"timing.json").write_text(json.dumps({"duration_seconds":duration,"narrated_words":words,"parts":timings},indent=2),encoding="utf-8")
