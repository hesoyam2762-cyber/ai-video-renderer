"""Per-worker detector for lost or stuck Blender renders."""
from pathlib import Path
import subprocess,os,signal,time,sys
folder=Path(sys.argv[1]);folder.mkdir(exist_ok=True)
p=subprocess.Popen(sys.argv[2:],start_new_session=True)
start=time.monotonic();last=start;current=0
while p.poll() is None:
 time.sleep(20)
 n=sum(1 for _ in folder.glob('f*.jpg'))
 if n>current:
  current=n;last=time.monotonic()
  print(f'AVERO worker heartbeat: {n} frames saved',flush=True)
 if time.monotonic()-last>280:
  print(f'::error::No frames were saved for 280s; preserved {current} frames',flush=True)
  os.killpg(p.pid,signal.SIGTERM)
  try:p.wait(20)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL)
  sys.exit(71)
sys.exit(p.returncode)
