#!/usr/bin/env bash
set -euo pipefail
out="$1"; rows="$2"; voice="$3"; pieces="$4"; mkdir -p "$out"; t="$out/concat.txt"
rm -f "$t"; i=0
while read -r idx count; do
  test "$idx" -eq "$i"
  p="$(realpath "$pieces/p$(printf %02d "$idx").mp4")"
  got="$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$p")"
  test "$got" -eq "$count"
  printf "file '%s'\n" "$p" >> "$t"
  i=$((i+1))
done < <(python -c 'import json,sys; [print(r["index"],r["last"]-r["first"]+1) for r in json.load(open(sys.argv[1]))["include"]]' "$rows")
test "$i" -eq 20
python "$(dirname "$0")/mix.py" "$voice" "$rows" "$out/mix.wav"
ffmpeg -nostdin -y -v error -safe 0 -f concat -i "$t" -i "$out/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart "$out/AVERO-Bank-Fraud-Opening-master.mp4"
ffmpeg -nostdin -y -v error -i "$out/AVERO-Bank-Fraud-Opening-master.mp4" -c:v libx264 -preset slow -profile:v high -pix_fmt yuv420p -b:v 1950k -maxrate 2200k -bufsize 3000k -c:a aac -b:a 144k -movflags +faststart "$out/AVERO-Bank-Fraud-Opening.mp4"
ffmpeg -nostdin -v error -xerror -i "$out/AVERO-Bank-Fraud-Opening.mp4" -f null -
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,r_frame_rate,duration:format=duration,size -of json "$out/AVERO-Bank-Fraud-Opening.mp4" > "$out/verification.json"
python - "$rows" "$out/verification.json" <<'PY'
import json,sys
timeline,p=(json.load(open(k)) for k in sys.argv[1:])
v,a=p['streams']; assert (v['width'],v['height'],v['r_frame_rate'])==(1920,1080,'30/1');assert int(v['nb_frames'])==timeline['frames'];assert abs(float(a['duration'])-float(v['duration']))<.10
assert int(p['format']['size'])<20*1024*1024
PY
