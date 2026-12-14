#!/bin/bash
set -euo pipefail
media="$1"; here="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$media" "$here/fonts"
grab(){
  local path="$1" url="$2" hash="$3"
  curl -fsSL --retry 4 --retry-all-errors --max-time 150 "$url" -o "$path.part"
  printf '%s  %s\n' "$hash" "$path.part" | sha256sum -c -
  mv "$path.part" "$path"
}
font='https://raw.githubusercontent.com/IBM/plex/master/packages/plex-sans/fonts/complete/ttf'
grab "$here/fonts/Regular.ttf" "$font/IBMPlexSans-Regular.ttf" b47ebd72b5ce53b60f909033ff84d6fc12358cc147e2981f8c321ad3f36246b6
grab "$here/fonts/Medium.ttf" "$font/IBMPlexSans-Medium.ttf" a494d5a69fa094f7071a9ffbc98e86c85337d1a29f3fc1ff7c2e1c46161ddf27
grab "$here/fonts/SemiBold.ttf" "$font/IBMPlexSans-SemiBold.ttf" c51119b25f4a296da2b66edf3201b9aa1735091ed7efc1fca0313346f3851a4d


grab "$media/deere.jpg" 'https://upload.wikimedia.org/wikipedia/commons/9/9b/John_Deere_6420_Traktor.jpg' b6ddffd1e686530f002d018634160c1d9cd1f15041cac60f0cf7d97ce74caff4
grab "$media/cummins.jpg" 'https://upload.wikimedia.org/wikipedia/commons/1/17/Cummins_Engine_01.jpg' ba2aa831a3842b045d7ce78a552218814473a6ddac76335b728155b06e7143d8
grab "$media/sharkninja.svg" 'https://upload.wikimedia.org/wikipedia/commons/e/ea/SharkNinja_logo.svg' f9ac3b9f14bba2cd7a44b24f57573b8b5414df02524bc5eaf454b70a73746bc3
ffmpeg -v error -nostdin -c:v librsvg -width 1200 -height 280 -i "$media/sharkninja.svg" -f lavfi -i color=white:s=1200x280 -filter_complex '[1:v][0:v]overlay' -frames:v 1 "$media/sharkninja.png"
