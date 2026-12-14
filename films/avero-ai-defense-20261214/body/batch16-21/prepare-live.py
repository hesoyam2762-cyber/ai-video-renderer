import json,subprocess
from pathlib import Path
out=Path("live");out.mkdir(exist_ok=True)
s=json.loads((Path(__file__).parent/"schedule.json").read_text())
for c in s["scenes"]:
 if "source_start" not in c: continue
 name=c["id"]; count=c["stop"]-c["start"]
 source=c["source"]; assert source in {"train","phone","business","cafe","close"}
 src=Path(source+".mp4"); assert src.is_file()
 subprocess.run(["ffmpeg","-v","error","-nostdin","-ss",str(c["source_start"]),"-i",str(src),"-vf","fps=30,scale=1920:1080:force_original_aspect_ratio=increase:flags=bicubic,crop=1920:1080","-frames:v",str(count),"-q:v","3","-threads","3",str(out/f"{name}-%06d.jpg")],check=True)
 assert sorted(x.name for x in out.glob(f"{name}-*.jpg"))==[f"{name}-{i:06d}.jpg" for i in range(1,count+1)]
