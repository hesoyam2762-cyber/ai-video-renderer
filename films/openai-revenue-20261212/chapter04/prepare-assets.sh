#!/usr/bin/env bash
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true
p=/tmp/avero-revenue-ch04-assets
mkdir -p "$p"
get() { printf 'Preparing %s\\n' "$2"; curl -fLsS --retry 2 --max-time 70 -A 'AVERO documentary editorial asset retrieval' "$1" -o "$2"; }
plate() {
  local name=$1 source=$2 offset=$3 count=$4
  mkdir -p "$p/$name"
  get "$source" "$p/$name.mp4"
  ffmpeg -y -v error -xerror -ss "$offset" -i "$p/$name.mp4" -an -vf 'fps=30,scale=1920:1080:flags=lanczos' -frames:v "$count" -q:v 2 -start_number 0 "$p/$name/$name%04d.jpg"
  test "$(find "$p/$name" -name "$name*.jpg" | wc -l)" -eq "$count"
}
plate espresso 'https://videos.pexels.com/video-files/4074925/4074925-hd_1920_1080_25fps.mp4' 5 479
plate wallstreet 'https://videos.pexels.com/video-files/5630360/5630360-uhd_3840_2160_24fps.mp4' 0.15 288
# Verified actual primary-source print views and credited archive photographs were prepared once.
for name in nvidia-nt bls-page seoul tokyo; do
  cp "evidence/$name.jpg" "$p/$name.jpg"
done
