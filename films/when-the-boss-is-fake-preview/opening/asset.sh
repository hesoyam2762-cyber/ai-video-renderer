#!/usr/bin/env bash
set -euo pipefail
dst="$1"; mkdir -p "$dst"
get() {
  local sum="$1" name="$2" url="$3"
  if ! printf '%s  %s\n' "$sum" "$dst/$name" | sha256sum --status -c -; then
    curl -fsSL --retry 3 "$url" -o "$dst/$name"
    printf '%s  %s\n' "$sum" "$dst/$name" | sha256sum -c -
  fi
}
get cf08d6dc121f3754986dd28116a309a3de6be3b063ecd4f7c5ca0480eaf7ea64 hk.mp4 https://videos.pexels.com/video-files/19836663/19836663-hd_1920_1080_30fps.mp4
get c86534a2f2c79b79b32b1405039ba4ec19fd5cd8af2786aff997dd1284588b42 desk.mp4 https://videos.pexels.com/video-files/4629683/4629683-hd_1920_1080_25fps.mp4
get ba49e62863ed0987be7a521ff5d9bbab6fc97d2e42ab7bc12d6ef91ea2e3b35f sydney.jpg https://upload.wikimedia.org/wikipedia/commons/4/45/MC_Sydney_Opera_House.jpg
get 3b031aa4216174205bd8471f88a49b91f093169e9e87bd5262242bc5967fe2e3 plex.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexsans/IBMPlexSans%5Bwdth,wght%5D.ttf
for v in "$dst"/*.mp4; do ffmpeg -hide_banner -loglevel error -i "$v" -an -frames:v 1 -f null -; done
