import subprocess, sys, wave
from pathlib import Path
src,dst=map(Path,sys.argv[1:])
with wave.open(str(src),"rb") as wav:
    dur=wav.getnframes()/wav.getframerate()
rate=dur/599.7
if not .72 <= rate <= 1.25:
    raise SystemExit(f"Narration is too far from the requested runtime ({dur:.1f} seconds)")
subprocess.run(["ffmpeg","-v","error","-y","-i",str(src),"-af",f"atempo={rate:.7f},apad","-t","600","-c:a","pcm_s16le",str(dst)],check=True)
