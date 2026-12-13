#!/usr/bin/env bash
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true
# RDNE Stock project, "Close-Up Video of a Waiter Handing Menu to Customers".
# https://www.pexels.com/video/close-up-video-of-a-waiter-handing-menu-to-customers-4920382/
# Pexels License https://www.pexels.com/license/. Only in-context composited frames are distributed.
mkdir -p /tmp/avero-restaurant
clip=/tmp/avero-restaurant/source.mp4
curl --fail --silent --show-error --location --retry 2 --max-time 50 'https://videos.pexels.com/video-files/4920382/4920382-hd_1920_1080_30fps.mp4' -o "$clip"
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height -of compact "$clip"
ffmpeg -v error -xerror -ss 1.1 -i "$clip" -an -vf 'fps=30,scale=1920:1080:flags=lanczos' -frames:v 164 -q:v 1 -start_number 0 /tmp/avero-restaurant/cafe%04d.jpg
test "$(find /tmp/avero-restaurant -name 'cafe*.jpg' | wc -l)" -eq 164
