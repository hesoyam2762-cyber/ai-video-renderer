#!/usr/bin/env bash
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true
p=/tmp/avero-revenue-ch03-assets
mkdir -p "$p"
bash prepare-oracle.sh
prepare() {
  local name=$1 url=$2 offset=$3 frames=$4
  mkdir -p "$p/$name"
  curl -fLsS --retry 2 --max-time 80 "$url" -o "$p/$name.mp4"
  ffmpeg -y -v error -xerror -ss "$offset" -i "$p/$name.mp4" -an -vf 'fps=30,scale=1920:1080:flags=lanczos' -frames:v "$frames" -q:v 2 -start_number 0 "$p/$name/$name%04d.jpg"
  test "$(find "$p/$name" -name "$name*.jpg" | wc -l)" -eq "$frames"
}
# Composited illustrative video only, not stock redistribution. https://www.pexels.com/license/
prepare rack 'https://videos.pexels.com/video-files/5028622/5028622-uhd_3840_2160_25fps.mp4' 1.6 330
prepare grid 'https://videos.pexels.com/video-files/32443952/13836927_1920_1080_30fps.mp4' 2.4 208
prepare land 'https://videos.pexels.com/video-files/5715632/5715632-uhd_3840_2160_25fps.mp4' 2.0 160
prepare kitchen 'https://videos.pexels.com/video-files/8901982/8901982-hd_1920_1080_25fps.mp4' 7.5 205
