#!/usr/bin/env python3
"""Align the actual narration WAV against its script, never invent timings."""
from __future__ import annotations
import argparse, difflib, hashlib, json, re, unicodedata, wave, shutil, subprocess, tempfile
from pathlib import Path
TOKEN = re.compile(r"[^\W_]+(?:'[^\W_]+)*", re.UNICODE)

ONES="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS="zero ten twenty thirty forty fifty sixty seventy eighty ninety".split()
def int_words(n):
    if n < 20: return [ONES[n]]
    if n < 100: return [TENS[n//10]] + (int_words(n%10) if n%10 else [])
    if n < 1000: return int_words(n//100)+["hundred"]+(int_words(n%100) if n%100 else [])
    if 2001 <= n <= 2009: return ["twenty","oh"]+int_words(n-2000)
    if 2010 <= n <= 2099: return ["twenty"]+int_words(n-2000)
    if 1900 <= n <= 1999: return ["nineteen"]+(int_words(n-1900) if n!=1900 else ["hundred"])
    if n<10000:return int_words(n//1000)+["thousand"]+(int_words(n%1000) if n%1000 else [])
    return list(str(n))

NUMTOK=re.compile(r"(?<!\w)(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?%?|(?<!\w)\.\d+%?|[^\W_]+(?:'[^\W_]+)*",re.UNICODE)
def words(s):
    out=[]
    s=unicodedata.normalize("NFKC",s).lower().replace("’","'")
    s=re.sub(r'\ba\.\s*c\.\s*r\.?', 'a c r', s)
    aliases={"acr":["a","c","r"], "uk":["united","kingdom"], "u.k.":["united","kingdom"],"tcl":["t","c","l"],"lg":["l","g"]}
    for token in NUMTOK.findall(s):
        if token in aliases:
            out.extend(aliases[token]);continue
        raw=token.rstrip("%").replace(",","")
        if raw and (raw[0].isdigit() or raw.startswith(".")):
            p,sep,q=raw.partition(".")
            if p:out.extend(int_words(int(p)))
            if sep:out.extend(["point"]+[ONES[int(c)] for c in q])
            if token.endswith("%"):out.append("percent")
        elif token=="and":
            out.append(token)
        else: out.append(token)
    return out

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

def decode_pcm(path):
    """Read WAV independently of the PyAV API used by Faster Whisper."""
    import numpy as np
    ffmpeg=shutil.which("ffmpeg")
    if ffmpeg is None:raise RuntimeError("FFmpeg is missing; install it before narration")
    pcm=subprocess.run([ffmpeg,"-v","error","-nostdin","-i",str(path),"-map","0:a:0",
                        "-ac","1","-ar","16000","-f","f32le","-"],check=True,stdout=subprocess.PIPE).stdout
    audio=np.frombuffer(pcm,dtype="<f4").astype(np.float32,copy=True)
    if not audio.size or not np.isfinite(audio).all():raise ValueError("Invalid or empty narration PCM")
    return audio

def preflight():
    import math, struct
    from faster_whisper import WhisperModel
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)/"test.wav"
        for rate in (22050,24000):
            with wave.open(str(path),"wb") as w:
                w.setparams((1,2,rate,0,"NONE","not compressed"))
                w.writeframes(struct.pack(f"<{rate//4}h",*(int(12000*math.sin(math.tau*440*i/rate)) for i in range(rate//4))))
            result=decode_pcm(path)
            if result.shape != (4000,) or not .1<float(abs(result).max())<.6:
                raise RuntimeError(f"WAV decoder smoke test failed for {rate} Hz")
    print("Preflight passed: WAV decoding at 22050 and 24000 Hz; Faster Whisper imports")

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--preflight",action="store_true")
    a.add_argument("voice",type=Path,nargs="?");a.add_argument("sections",type=Path,nargs="?");a.add_argument("output",type=Path,nargs="?")
    p=a.parse_args()
    if p.preflight: return preflight()
    if not all((p.voice,p.sections,p.output)): a.error("voice, sections and output are required")
    from faster_whisper import WhisperModel
    payload=json.loads(p.sections.read_text(encoding="utf-8"))
    sections=payload if isinstance(payload,list) else payload["sections"]
    expected=words(" ".join(sections))
    if not expected:raise SystemExit("Empty narration script")
    with wave.open(str(p.voice),"rb") as wav:
        duration=wav.getnframes()/wav.getframerate()
    audio=decode_pcm(p.voice)
    if abs(len(audio)/16000-duration)>.025:raise ValueError("Decoded audio duration differs from WAV header")
    model=WhisperModel("small.en",device="cpu",compute_type="int8")
    segments,_=model.transcribe(audio,language="en",word_timestamps=True,beam_size=5,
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
    data=dict(schema=1,engine="faster-whisper/small.en",language="en",voice_sha256=sha(p.voice),
              script_sha256=sha(p.sections),duration_seconds=duration,match_ratio=ratio,words=rows,recognized=recognized)
    p.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if ratio<.95:raise SystemExit(f"Only {ratio:.1%} of script/recognized words agree; review actual narration")
    print(f"Matched {ratio:.1%}; {duration:.3f}s")
if __name__=="__main__":main()
