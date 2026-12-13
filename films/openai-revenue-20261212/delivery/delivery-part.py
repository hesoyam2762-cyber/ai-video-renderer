"""Five delivery transcodes from the verified master; no changes to timing or content."""
import json,os,subprocess as sp
from pathlib import Path
assert os.environ.get("GITHUB_ACTIONS")=="true"
claim=json.loads(Path("delivery-boundaries.json").read_text())
assert len(claim["edges"])==6 and claim["fps"]==30
i=int(os.environ["PART_INDEX"]); assert i in range(5)
lo,hi=claim["edges"][i:i+2]
out=f"AVERO-OpenAI-Revenue-{i+1}-of-5.mp4"
fc=f"[0:v]trim=start_frame={lo}:end_frame={hi},setpts=PTS-STARTPTS[v];[0:a]atrim=start_sample={lo*1600}:end_sample={hi*1600},asetpts=PTS-STARTPTS[a]"
sp.check_call(["ffmpeg","-v","error","-y","-i","AVERO-OpenAI-Revenue-Master.mp4","-filter_complex",fc,"-map","[v]","-map","[a]","-c:v","libx264","-preset","fast","-crf","20","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","160k","-movflags","+faststart",out])
probe=sp.check_output(["ffprobe","-v","error","-select_streams","v:0","-count_frames","-show_entries","stream=nb_read_frames","-of","csv=p=0",out],text=True)
assert int(probe)==hi-lo
sp.check_call(["ffmpeg","-v","error","-xerror","-i",out,"-f","null","-"])

# A distinct copy for native chat playback; the 1080p cut above remains untouched.
mobile=f"AVERO-Revenue-Chat-Part-{i+1}.mp4"
duration=(hi-lo)/30
video_kbps=min(1850,int(18*1024**2*8/duration/1000)-72)
assert video_kbps>=300
common=["ffmpeg","-v","error","-y","-i",out,"-vf","scale=-2:480:flags=lanczos","-c:v","libx264","-preset","fast","-b:v",f"{video_kbps}k","-pix_fmt","yuv420p","-passlogfile","chat-2pass"]
sp.check_call(common+["-pass","1","-an","-f","null",os.devnull])
sp.check_call(common+["-pass","2","-c:a","aac","-b:a","64k","-movflags","+faststart",mobile])
assert Path(mobile).stat().st_size < 20*1024**2
probe=sp.check_output(["ffprobe","-v","error","-select_streams","v:0","-count_frames","-show_entries","stream=nb_read_frames","-of","csv=p=0",mobile],text=True)
assert int(probe)==hi-lo
sp.check_call(["ffmpeg","-v","error","-xerror","-i",mobile,"-f","null","-"])
