"""Recover previously generated Algenib takes; detect spoken directions and trim in silence."""
import difflib
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import wave
import numpy as np
from faster_whisper import WhisperModel

build = Path("build")
build.mkdir(exist_ok=True)
sections = json.loads(Path("films/pjm-ai-capacity-20261213/narration/sections.json").read_text())
parts = sorted(Path("parts").glob("*.wav"))
assert len(parts) == len(sections) == 3
model = WhisperModel("small.en", device="cpu", compute_type="int8")
tokenize = lambda s: re.findall(r"[a-z]+", s.lower().replace("’", "'"))
meta = {"model":"gemini-3.8-flash-tts", "voice":"Algenib", "source_run":49094280356,"parts":[]}
with wave.open(str(build / "voice.wav"),"wb") as output:
    for path, section in zip(parts, sections, strict=True):
        with wave.open(str(path),"rb") as source:
            rate = source.getframerate()
            assert source.getnchannels() == 1 and source.getsampwidth() == 2
            samples = np.frombuffer(source.readframes(source.getnframes()),dtype="<i2")
        pcm = subprocess.check_output(["ffmpeg","-loglevel","error","-i",str(path),"-t","50","-ar","16000","-f","f32le","-"])
        segments, _ = model.transcribe(np.frombuffer(pcm,dtype=np.float32),language="en",word_timestamps=True,condition_on_previous_text=False)
        words = [(token,w.start,w.end) for seg in segments for w in (seg.words or []) for token in tokenize(w.word)]
        print("First words",path.name[:3],[(t,round(a,2)) for t,a,b in words[:65]],flush=True)
        expected = tokenize(section)[:18]
        match = max(difflib.SequenceMatcher(None,expected,[w[0] for w in words],autojunk=False).get_matching_blocks(),key=lambda b:b.size)
        if match.a != 0 or match.size < 5:
            raise ValueError(f"Opening not aligned confidently: {expected}, {match}")
        previous = words[match.b-1][2] if match.b else 0
        first = words[match.b][1]
        origin = 0.0
        if match.b:
            # Find a quiet cut preceding the onset of narration. ASR boundaries may overlap.
            low, high = max(0,min(previous,first)-.45), first+.12
            options=[]
            for sample_start in np.arange(low,high,.01):
                i=int(sample_start*rate)
                window = samples[max(0,i-int(rate*.07)):i+int(rate*.07)].astype(float)
                rms=np.sqrt(np.mean(window**2))
                if rms<180:
                    options.append((rms+50*abs(first-.12-sample_start),sample_start))
            if not options:
                raise ValueError(f"No verified quiet boundary before {first}")
            origin = min(options)[1]
        if not meta["parts"]:
            output.setparams((1,2,rate,0,"NONE","not compressed"))
        else:
            output.writeframes(bytes(2*round(rate*.28)))
        entry={"part":len(meta["parts"])+1,"source_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"trim_before":origin,"original_duration":len(samples)/rate,"start":output.getnframes()/rate,"words":len(section.split())}
        output.writeframes(samples[round(origin*rate):].tobytes())
        entry["end"]=output.getnframes()/rate
        meta["parts"].append(entry)
meta["final_duration_seconds"]=meta["parts"][-1]["end"]
meta["final_sha256"]=hashlib.sha256((build/"voice.wav").read_bytes()).hexdigest()
(build/"narration.json").write_text(json.dumps(meta,indent=2))
print(meta,flush=True)
