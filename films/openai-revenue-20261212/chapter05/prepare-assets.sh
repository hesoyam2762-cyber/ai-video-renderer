#!/usr/bin/env bash
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true
p=/tmp/avero-revenue-ch05-assets
mkdir -p "$p"
a=${AVERO_RANGE_A:-19603}; b=${AVERO_RANGE_B:-27598}
needed() { (( a < $2 && b > $1 )); }
plate() {
  local name=$1 url=$2 offset=$3 frames=$4 shape=${5:-landscape} vf
  mkdir -p "$p/$name"
  if [[ "$offset" == .* ]]; then offset="0$offset"; fi
  echo "Preparing credited $name plate"
  curl -fLsS --retry 2 --max-time 95 "$url" -o "$p/$name.mp4"
  if [[ "$shape" == portrait ]]; then vf='fps=30,scale=810:1440:flags=lanczos'; else vf='fps=30,scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080'; fi
  ffmpeg -y -v error -xerror -ss "$offset" -i "$p/$name.mp4" -an -vf "$vf" -frames:v "$frames" -q:v 2 -start_number 0 "$p/$name/$name%04d.jpg"
  test "$(find "$p/$name" -name "$name*.jpg" | wc -l)" -eq "$frames"
}
if needed 19603 19873; then plate exchange 'https://videos.pexels.com/video-files/4319342/4319342-hd_1920_1080_30fps.mp4' .4 270; fi
if needed 19873 20073; then plate street 'https://videos.pexels.com/video-files/13801266/13801266-uhd_2160_3840_24fps.mp4' .7 200 portrait; fi
if needed 20220 20640; then plate cashb 'https://videos.pexels.com/video-files/6266423/6266423-uhd_3840_2160_25fps.mp4' 2.4 420; fi
if needed 20764 21034; then plate phone 'https://videos.pexels.com/video-files/946147/946147-hd_1920_1080_30fps.mp4' 3.1 270; fi
if needed 21034 21530; then plate rack 'https://videos.pexels.com/video-files/5028622/5028622-uhd_3840_2160_25fps.mp4' 14.8 496; fi
if needed 21530 21765; then plate bank1 'https://videos.pexels.com/video-files/8135874/8135874-hd_1920_1080_25fps.mp4' .5 235; fi
if needed 21765 22164; then plate bank2 'https://videos.pexels.com/video-files/7504241/7504241-uhd_3840_2160_25fps.mp4' .5 399; fi
if needed 22164 22494; then plate office 'https://videos.pexels.com/video-files/38826215/16503885_1920_1080_25fps.mp4' .5 330; fi
if needed 22992 23182; then plate cafe 'https://videos.pexels.com/video-files/20559735/20559735-hd_1920_1080_60fps.mp4' 1.0 190; fi
if needed 23182 23368; then plate waiter 'https://videos.pexels.com/video-files/8922353/8922353-uhd_4096_2160_25fps.mp4' 3.0 186; fi
if needed 24060 24595; then plate planner 'https://videos.pexels.com/video-files/5364818/5364818-uhd_4096_2160_30fps.mp4' 1.0 535; fi
if needed 24770 24995; then plate calendar1 'https://videos.pexels.com/video-files/6173155/6173155-hd_1920_1080_30fps.mp4' .4 225; fi
if needed 25266 25476; then plate calendar2 'https://videos.pexels.com/video-files/7844929/7844929-hd_1920_1080_30fps.mp4' .35 210; fi
if needed 25725 25965; then plate cashflow 'https://videos.pexels.com/video-files/6146720/6146720-uhd_3840_2160_25fps.mp4' 2.4 240; fi
if needed 25965 26265; then plate construction 'https://videos.pexels.com/video-files/5715632/5715632-uhd_3840_2160_25fps.mp4' 15.0 300; fi
if needed 26441 27105; then plate mobile 'https://videos.pexels.com/video-files/9898435/9898435-uhd_2160_4096_25fps.mp4' .6 664 portrait; fi
