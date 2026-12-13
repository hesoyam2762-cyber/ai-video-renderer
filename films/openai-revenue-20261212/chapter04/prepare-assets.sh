#!/usr/bin/env bash
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true
p=/tmp/avero-revenue-ch04-assets
mkdir -p "$p"
get() { curl -fLsS --retry 2 --max-time 70 -A 'AVERO documentary editorial asset retrieval' "$1" -o "$2"; }
plate() {
  local name=$1 source=$2 offset=$3 count=$4
  mkdir -p "$p/$name"
  get "$source" "$p/$name.mp4"
  ffmpeg -y -v error -xerror -ss "$offset" -i "$p/$name.mp4" -an -vf 'fps=30,scale=1920:1080:flags=lanczos' -frames:v "$count" -q:v 2 -start_number 0 "$p/$name/$name%04d.jpg"
  test "$(find "$p/$name" -name "$name*.jpg" | wc -l)" -eq "$count"
}
plate espresso 'https://videos.pexels.com/video-files/4074925/4074925-hd_1920_1080_25fps.mp4' 5 479
plate wallstreet 'https://videos.pexels.com/video-files/5630360/5630360-uhd_3840_2160_24fps.mp4' 0.15 288
get 'https://upload.wikimedia.org/wikipedia/commons/5/5f/Seoul%2C_South_Korea_%F0%9F%87%B0%F0%9F%87%B7_-_Cityscape_2026.jpg' "$p/seoul-source.jpg"
get 'https://upload.wikimedia.org/wikipedia/commons/c/c8/The_Entrance_of_Tokyo_Stock_Exchange_Main_Building_20240329.jpg' "$p/tokyo-source.jpg"
for name in seoul tokyo; do
  ffmpeg -y -v error -xerror -i "$p/$name-source.jpg" -vf 'scale=1600:-2:flags=lanczos' -frames:v 1 -q:v 1 "$p/$name.jpg"
done
get 'https://www.bls.gov/news.release/archives/empsit_12042026.pdf' "$p/bls.pdf"
pdftotext -layout -f 1 -l 1 "$p/bls.pdf" "$p/bls.txt"
grep -Fq 'essentially unchanged in November (-6,000)' "$p/bls.txt"
pdftoppm -f 1 -l 1 -r 180 -singlefile -png "$p/bls.pdf" "$p/bls-original"
ffmpeg -v error -xerror -y -i "$p/bls-original.png" -vf 'crop=1430:867:50:23' -frames:v 1 "$p/bls-page.png"
get 'https://www.sec.gov/Archives/edgar/data/1045810/000104581026000095/q3fy27nt10-q.htm' "$p/nvidia-source.html"
grep -iq 'ongoing investigation' "$p/nvidia-source.html"
sed -E ':a;N;$!ba;s/<script[^>]*>[^<]*<\/script>//g' "$p/nvidia-source.html" > "$p/nvidia-print.html"
weasyprint "$p/nvidia-print.html" "$p/nvidia-print.pdf"
pdftoppm -f 1 -l 1 -r 180 -singlefile -png "$p/nvidia-print.pdf" "$p/nvidia-nt"
