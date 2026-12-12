set -euo pipefail
mkdir -p work/inside work/highway
base='AVERO editorial tooling; Wikimedia CC0 asset'
curl -A "$base" -fsSL --retry 4 --max-time 100 'https://upload.wikimedia.org/wikipedia/commons/d/db/Inside_Waymo%2C_DTLA%2C_Jan_2026.webm' -o inside.webm
curl -fsSL --retry 4 --max-time 100 'https://videos.pexels.com/video-files/14359967/14359967-hd_1920_1080_30fps.mp4' -o highway.mp4
curl -fsSL --retry 4 --max-time 100 'https://www.ntsb.gov/investigations/PublishingImages/HWY26FH007-diagram%20image.png' -o work/map.png
curl -fsSL --retry 4 --max-time 100 'https://images.pexels.com/photos/11905963/pexels-photo-11905963.jpeg?auto=compress&cs=tinysrgb&w=1920' -o work/bus.jpg
echo '7b993b24f95eefeed0b09802f4e5b272a9902ea4  inside.webm' | sha1sum -c
sha256sum inside.webm highway.mp4 work/map.png work/bus.jpg >work/source_sha256.txt
ffmpeg -v error -threads 2 -i inside.webm -t 9.5 -vf 'fps=30,scale=720:-2' -q:v 3 -start_number 0 work/inside/p%04d.jpg
ffmpeg -v error -threads 2 -i highway.mp4 -t 9.5 -vf 'fps=30,scale=1280:-2' -q:v 3 -start_number 0 work/highway/p%04d.jpg
test "$(find work/inside -name 'p*.jpg'|wc -l)" -gt 210
test "$(find work/highway -name 'p*.jpg'|wc -l)" -gt 210
