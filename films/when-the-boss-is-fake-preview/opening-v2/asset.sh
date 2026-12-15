#!/usr/bin/env bash
set -euo pipefail
dst="$1"; mkdir -p "$dst"
get() {
  local sum="$1" name="$2" url="$3"
  curl -fsSL --retry 4 --retry-all-errors --max-time 100 "$url" -o "$dst/$name.part"
  printf '%s  %s\n' "$sum" "$dst/$name.part" | sha256sum -c -
  mv "$dst/$name.part" "$dst/$name"
}
get cf08d6dc121f3754986dd28116a309a3de6be3b063ecd4f7c5ca0480eaf7ea64 hk.mp4 https://videos.pexels.com/video-files/19836663/19836663-hd_1920_1080_30fps.mp4
get 56bc1ad3efd331bc755df1957ca0f56d1ffbbd964d0955094a6884f8c52f29ad laptop.mp4 https://videos.pexels.com/video-files/4629180/4629180-uhd_2560_1440_25fps.mp4
get b21a5cbfa14bdcd9d0302f4f64bd81411d30af1fc227ff64652d781a2aa9c2f3 clean-phone.mp4 https://videos.pexels.com/video-files/6278832/6278832-uhd_2560_1440_30fps.mp4
get c86534a2f2c79b79b32b1405039ba4ec19fd5cd8af2786aff997dd1284588b42 hands.mp4 https://videos.pexels.com/video-files/4629683/4629683-hd_1920_1080_25fps.mp4
get 4591ad3df616e4875dbada39cec6526724b7e47124655d7295bf0475ef4c222e phone-hands.mp4 https://videos.pexels.com/video-files/946147/946147-hd_1920_1080_30fps.mp4
get 787cdc30d6a9cac04168cb3e02079fc84ba0d9386a9883b2c7701b69cba39b7a syd.webm https://upload.wikimedia.org/wikipedia/commons/d/dd/Sydney_Opera_House_from_Ferry_video_-1.webm
get 211d7c483df17c9043586beddf3b47921040f733bb9333159035fe5b1acccc1b hk-alt.webm 'https://upload.wikimedia.org/wikipedia/commons/6/63/%E8%88%AA%E6%8B%8D%E7%B6%AD%E6%B8%AF%E5%A4%A9%E6%98%9F%E5%B0%8F%E8%BC%AA2020.webm'
get a1bc37a6255afa0f23c33c077cd6c36abf7289252c20a43365da6b080b8f6db6 server-macro.mp4 https://videos.pexels.com/video-files/7140928/7140928-hd_1920_1080_24fps.mp4
get de6748586fbbc1f3e564a1e60fe396e940afa6024ff0283e1912b47efe803156 seoul.mp4 https://videos.pexels.com/video-files/12079562/12079562-hd_1920_1080_30fps.mp4
get 0c3fc1e404f97c79531f1f40c94cdcd97eedae4a72d4a4a1ab2759524eb496d3 callback.mp4 https://videos.pexels.com/video-files/9113598/9113598-hd_1920_1080_30fps.mp4
get 3b031aa4216174205bd8471f88a49b91f093169e9e87bd5262242bc5967fe2e3 plex.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexsans/IBMPlexSans%5Bwdth,wght%5D.ttf
for v in "$dst"/*.mp4 "$dst"/*.webm; do ffmpeg -hide_banner -loglevel error -i "$v" -an -frames:v 1 -f null -; done
get 1236c64fb66628920af61d5ef895ede8fbc59659c0581dd0b009bc823cf2dd08 arup.png https://upload.wikimedia.org/wikipedia/commons/a/ae/Arup_2010_logo.png
