#!/usr/bin/env bash
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true
p=/tmp/avero-revenue-ch03-assets
mkdir -p "$p"
a=${AVERO_RANGE_A:-5968}; b=${AVERO_RANGE_B:-12655}
needed() { (( a < $2 && b > $1 )); }
if needed 8875 9360 || needed 10018 10302; then bash prepare-oracle.sh; fi
prepare() {
  local name=$1 url=$2 offset=$3 frames=$4
  mkdir -p "$p/$name"
  curl -fLsS --retry 2 --max-time 80 "$url" -o "$p/$name.mp4"
  ffmpeg -y -v error -xerror -ss "$offset" -i "$p/$name.mp4" -an -vf 'fps=30,scale=1920:1080:flags=lanczos' -frames:v "$frames" -q:v 2 -start_number 0 "$p/$name/$name%04d.jpg"
  test "$(find "$p/$name" -name "$name*.jpg" | wc -l)" -eq "$frames"
}
# Composited illustrative video only, not stock redistribution. https://www.pexels.com/license/
if needed 5968 6490 || needed 10647 10754; then prepare rack 'https://videos.pexels.com/video-files/5028622/5028622-uhd_3840_2160_25fps.mp4' 1.6 330; fi
if needed 10439 10647; then prepare grid 'https://videos.pexels.com/video-files/32443952/13836927_1920_1080_30fps.mp4' 2.4 208; fi
if needed 6140 6490 || needed 10302 10439; then prepare land 'https://videos.pexels.com/video-files/5715632/5715632-uhd_3840_2160_25fps.mp4' 2.0 160; fi
if needed 8100 8305; then prepare kitchen 'https://videos.pexels.com/video-files/8901982/8901982-hd_1920_1080_25fps.mp4' 7.5 205; fi
if needed 6490 7215; then prepare ledger 'https://videos.pexels.com/video-files/8298013/8298013-hd_1920_1080_25fps.mp4' 1.0 725; fi
