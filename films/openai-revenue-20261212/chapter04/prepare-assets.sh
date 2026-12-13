#!/usr/bin/env bash
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true
p=/tmp/avero-revenue-ch04-assets
mkdir -p "$p"
a=${AVERO_RANGE_A:-12655}; b=${AVERO_RANGE_B:-19603}
needed() { (( a < $2 && b > $1 )); }
get() { printf 'Preparing %s\\n' "$2"; curl -fLsS --retry 2 --max-time 70 -A 'AVERO documentary editorial asset retrieval' "$1" -o "$2"; }
plate() {
  local name=$1 source=$2 offset=$3 count=$4
  mkdir -p "$p/$name"
  if [[ "$offset" == .* ]]; then offset="0$offset"; fi
  get "$source" "$p/$name.mp4"
  ffmpeg -y -v error -xerror -ss "$offset" -i "$p/$name.mp4" -an -vf 'fps=30,scale=1920:1080:flags=lanczos' -frames:v "$count" -q:v 2 -start_number 0 "$p/$name/$name%04d.jpg"
  test "$(find "$p/$name" -name "$name*.jpg" | wc -l)" -eq "$count"
}
if needed 13621 14100; then plate espresso 'https://videos.pexels.com/video-files/4074925/4074925-hd_1920_1080_25fps.mp4' 5 479; fi
if needed 14887 15175; then plate wallstreet 'https://videos.pexels.com/video-files/5630360/5630360-uhd_3840_2160_24fps.mp4' 0.15 288; fi
# Verified actual primary-source print views and credited archive photographs were prepared once.
for name in nvidia-nt bls-page seoul tokyo; do
  cp "evidence/$name.jpg" "$p/$name.jpg"
done
if needed 16118 16446; then plate review 'https://videos.pexels.com/video-files/7552482/7552482-hd_1920_1080_25fps.mp4' .5 328; fi
if needed 17240 17460; then plate overview 'https://videos.pexels.com/video-files/14609097/14609097-hd_1920_1080_60fps.mp4' 0.1 220; fi
if needed 19200 19603; then
  mkdir -p "$p/household"
  get 'https://videos.pexels.com/video-files/6919729/6919729-hd_1080_1920_30fps.mp4' "$p/household.mp4"
  ffmpeg -y -v error -xerror -ss 1.0 -i "$p/household.mp4" -an -vf 'fps=30,scale=810:1440:flags=lanczos' -frames:v 403 -q:v 2 -start_number 0 "$p/household/household%04d.jpg"
  test "$(find "$p/household" -name 'household*.jpg' | wc -l)" -eq 403
fi
