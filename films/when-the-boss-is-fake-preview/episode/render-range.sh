#!/usr/bin/env bash
set -euo pipefail
ep="$1";media="$2";timeline="$3";blender="$4";work="$5";first="$6";last="$7";idx="$8";p="$9"
mkdir -p "$work" "$p"; work="$(realpath "$work")"; p="$(realpath "$p")"
: > "$work/list.txt"; i=0
for ((a=first;a<=last;a+=144)); do
 b=$((a+143)); (( b<=last )) || b="$last"
 d="$work/segment"; rm -rf -- "$d"; mkdir -p "$d"
 python "$ep/body-plates.py" "$media" "$timeline" "$d" "$a" "$b"
 "$blender" -b -t 4 --python-exit-code 1 --python "$ep/blender-vse.py" -- "$d" "$a" "$b" > "$work/last-render.log" 2>&1 || { tail -30 "$work/last-render.log"; exit 1; }
 printf -v z '%02d' "$i"
 ffmpeg -y -v error -framerate 30 -start_number "$((a+1))" -i "$d/render/%04d.png" -frames:v "$((b-a+1))" -an -c:v libx264 -preset fast -crf 15 -pix_fmt yuv420p -threads 4 "$work/p$z.mp4"
 test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$work/p$z.mp4")" -eq "$((b-a+1))"
 printf "file '%s'\n" "$work/p$z.mp4" >> "$work/list.txt"
 echo "Checkpoint: kept rendered frames $a through $b"
 i=$((i+1))
done
printf -v id '%02d' "$idx"
ffmpeg -v error -y -safe 0 -f concat -i "$work/list.txt" -c copy "$p/p$id.mp4"
test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$p/p$id.mp4")" -eq "$((last-first+1))"
