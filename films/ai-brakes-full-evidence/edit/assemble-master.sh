#!/usr/bin/env bash
# Run only in hosted Actions after all exact Blender frames and source QA pass.
# Do not publish, do not modify approved intro.
set -euo pipefail
export LC_ALL=C
film=${1:?film edit directory}
opener=${2:?approved original mp4}
voice=${3:?exact source voice}
out=${4:?output dir}
test -s "$opener";test -s "$voice"
echo "fe075bf085b3a09ebc821b4a0cb5cc0c9ba8afd26ce396b231229a9486bf35aa  $opener" | sha256sum -c
echo "fa5f8e6327ce1caf87f218550f4dbf13c475b6e04975b00ce40d0a0e98d65bed  $voice" | sha256sum -c
mkdir -p "$out/qc"
lo=900;total=28533; body=$((total-lo))
for i in $(seq 1 20); do
  start=$((lo+body*(i-1)/20));end=$((lo+body*i/20));n=$((end-start))
  test "$(jq -r '.start' "coverage-$i.json")" -eq "$start"
  test "$(jq -r '.end_exclusive' "coverage-$i.json")" -eq "$end"
  test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "body-$i.mp4")" -eq "$n"
  printf "file '%s/body-%s.mp4'\n" "$PWD" "$i"
done > "$out/body.concat"
bodyseconds=$(python -c "print($body/30)")
sr=$(ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate -of csv=p=0 "$opener")
ch=$(ffprobe -v error -select_streams a:0 -show_entries stream=channels -of csv=p=0 "$opener")
test "$sr" -ge 24000;test "$ch" -ge 1
python "$film/score-two-cases.py" "$film/timed-edit-all.json" "$out/body-bed.wav"
ffmpeg -v error -nostdin -f concat -safe 0 -i "$out/body.concat" -i "$voice" -i "$out/body-bed.wav" \
  -filter_complex "[1:a]atrim=start=30,asetpts=PTS-STARTPTS,aresample=48000,volume=1.10[voice];[2:a]aresample=48000,volume=0.82[score];[voice][score]amix=inputs=2:duration=first:normalize=0,apad=whole_dur=$bodyseconds,alimiter=limit=0.86:level=false:latency=true[a]" \
  -map 0:v:0 -map '[a]' -c:v copy -c:a aac -b:a 160k -ar "$sr" -ac "$ch" -t "$bodyseconds" -movflags +faststart "$out/bodysound.mp4"
clean_opener=$(realpath "$opener"); clean_body=$(realpath "$out/bodysound.mp4")
printf "file '%s'\nduration 30.000000\nfile '%s'\n" "$clean_opener" "$clean_body" > "$out/master.concat"
ffmpeg -v error -nostdin -f concat -safe 0 -i "$out/master.concat" -map 0:v:0 -map 0:a:0 -c copy -movflags +faststart "$out/AVERO-Two-Cases-Master.mp4"
master="$out/AVERO-Two-Cases-Master.mp4"
ffprobe -v error -show_streams -show_format -of json "$master" > "$out/qc/probe.json"
jq -e --arg n "$total" '.streams[] | select(.codec_type=="video") | .width==1920 and .height==1080 and .nb_frames==$n and .r_frame_rate=="30/1"' "$out/qc/probe.json" >/dev/null
# Pixel/frame equality for exactly the 900 approved picture frames; timestamps may change container scale.
ffmpeg -v error -nostdin -i "$opener" -an -frames:v 900 -f framemd5 - | grep -v '^#' | awk -F, '{gsub(/[ \t]/,"",$NF);print $NF}' > "$out/qc/opener-frame-hash.txt"
ffmpeg -v error -nostdin -i "$master" -an -frames:v 900 -f framemd5 - | grep -v '^#' | awk -F, '{gsub(/[ \t]/,"",$NF);print $NF}' > "$out/qc/master-opener-frame-hash.txt"
cmp "$out/qc/opener-frame-hash.txt" "$out/qc/master-opener-frame-hash.txt"
test "$(wc -l < "$out/qc/opener-frame-hash.txt")" -eq 900
# Listen in independent editorial QA as well; this check is signal-level only.
ffmpeg -hide_banner -nostats -nostdin -v info -xerror -i "$master" -vf blackdetect=d=0.12:pix_th=0.035 -af ebur128=peak=true -f null - 2>"$out/qc/decode.log"
if grep -E 'black_start:' "$out/qc/decode.log"; then echo 'Black-gap gate failed'; exit 21;fi
for i in $(seq 1 5); do
  read -r start end < <(jq -r ".parts[$((i-1))] | \"\(.start_frame) \(.end_frame_exclusive)\"" "$film/semantic-parts.json")
  period=$(python -c "print(($end-$start)/30)")
  at=$(python -c "print($start/30)")
  ffmpeg -v error -nostdin -ss "$at" -i "$master" -t "$period" -frames:v "$((end-start))" -map 0:v:0 -map 0:a:0 -c:v libx264 -preset fast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 144k -movflags +faststart "$out/AVERO-Two-Cases-$i-of-5.mp4"
  count=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$out/AVERO-Two-Cases-$i-of-5.mp4")
  test "$count" -eq "$((end-start))"
done
cp "$film/Two-Cases-en.srt" "$out/AVERO-Two-Cases-en.srt"
(cd "$out"; sha256sum AVERO-Two-Cases-* > qc/SHA256SUMS.txt)
