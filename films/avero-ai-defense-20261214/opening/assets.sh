#!/bin/bash
set -euo pipefail
media="$1"; here="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$media" "$here/fonts"
grab(){
  local path="$1" url="$2" hash="$3"
  curl -fsSL --retry 4 --retry-all-errors --max-time 150 "$url" -o "$path.part"
  printf '%s  %s\n' "$hash" "$path.part" | sha256sum -c -
  mv "$path.part" "$path"
}
grab "$media/typing.webm" 'https://upload.wikimedia.org/wikipedia/commons/d/d0/Hunt_and_peck_typing_%E2%80%94_Monkeytype_benchmark.webm' 140499a8c858187989f7b855474285611d30fee509d0cef83c9ea92b444866c4
grab "$media/burrito.jpg" 'https://upload.wikimedia.org/wikipedia/commons/a/a4/California_Burrito_from_Chuy%27s_1_of_2.jpg' f9a26edea6a3dfc8f4ff5bc51019c38bf7c4f8324880176759353f99e3bfa573
font='https://raw.githubusercontent.com/IBM/plex/master/packages/plex-sans/fonts/complete/ttf'
grab "$here/fonts/Regular.ttf" "$font/IBMPlexSans-Regular.ttf" b47ebd72b5ce53b60f909033ff84d6fc12358cc147e2981f8c321ad3f36246b6
grab "$here/fonts/Medium.ttf" "$font/IBMPlexSans-Medium.ttf" a494d5a69fa094f7071a9ffbc98e86c85337d1a29f3fc1ff7c2e1c46161ddf27
grab "$here/fonts/SemiBold.ttf" "$font/IBMPlexSans-SemiBold.ttf" c51119b25f4a296da2b66edf3201b9aa1735091ed7efc1fca0313346f3851a4d
ffmpeg -v error -nostdin -i "$media/typing.webm" -t 12 -vf 'fps=30,scale=1920:1080' -q:v 3 "$media/typing-%06d.jpg"
