#!/usr/bin/env bash
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true
root=/tmp/avero-revenue-ch02-assets
mkdir -p "$root/florist"
curl -fLsS --retry 2 --max-time 50 -A 'AVERO documentary editorial asset retrieval' 'https://upload.wikimedia.org/wikipedia/commons/0/0b/Sarah_Friar_MoneyConf_2018_%28cropped%29.jpg' -o "$root/friar-source.jpg"
ffmpeg -v error -xerror -y -i "$root/friar-source.jpg" -vf 'scale=1200:-2:flags=lanczos' -frames:v 1 -q:v 1 "$root/friar.jpg"
curl -fLsS --retry 2 --max-time 70 'https://videos.pexels.com/video-files/5756290/5756290-uhd_3840_2160_24fps.mp4' -o "$root/florist.mp4"
ffmpeg -v error -xerror -y -ss 1.2 -i "$root/florist.mp4" -an -vf 'fps=30,scale=1920:1080:flags=lanczos' -frames:v 230 -q:v 2 -start_number 0 "$root/florist/bouquet%04d.jpg"
test "$(find "$root/florist" -name 'bouquet*.jpg' | wc -l)" -eq 230

# Ivan S / Pexels #8901982, cropped excerpt for the explicit restaurant example.
mkdir -p "$root/salmon"
curl -fLsS --retry 2 --max-time 55 'https://videos.pexels.com/video-files/8901982/8901982-hd_1920_1080_25fps.mp4' -o "$root/salmon.mp4"
ffmpeg -v error -xerror -y -ss 2.4 -i "$root/salmon.mp4" -an -vf 'fps=30,scale=1920:1080:flags=lanczos' -frames:v 84 -q:v 2 -start_number 0 "$root/salmon/salmon%04d.jpg"
test "$(find "$root/salmon" -name 'salmon*.jpg' | wc -l)" -eq 84
