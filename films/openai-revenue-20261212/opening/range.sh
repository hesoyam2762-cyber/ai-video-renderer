set -euo pipefail
test "${GITHUB_ACTIONS}" = true
i=$1
a=$((930*i/20))
b=$((930*(i+1)/20))
if ((a<246));then
  ffmpeg -loglevel error -threads 4 -i assets/NYC.mkv -vf "select='between(n,$a,$((b-1)))',scale=1920:1080:flags=lanczos" -fps_mode passthrough -threads 3 -q:v 1 -start_number "$a" /tmp/NYC%04d.jpg
fi
if ((b>582 && a<645));then
  ffmpeg -loglevel error -threads 4 -i assets/GPU.mkv -vf 'scale=1920:1080:flags=lanczos' -frames:v 74 -threads 3 -q:v 1 -start_number 0 /tmp/GPU%04d.jpg
fi
echo "Blender frame range [$a,$b)"
blender -b -t 4 --python-exit-code 17 -P scene.py -- "$a" "$b" | grep -E 'Saved:|Error|Exception|Blender |Traceback|line |Warning|failure'
mkdir -p pieces
name=$(printf 'pieces/r%02d' "$i")
sha256sum /tmp/shot*.jpg > "$name.sha"
test "$(wc -l < "$name.sha")" = "$((b-a))"
ffmpeg -loglevel warning -framerate 30 -start_number "$a" -i /tmp/shot%04d.jpg -frames:v "$((b-a))" -c:v libx264 -preset slow -threads 4 -bf 0 -g 30 -crf 15 -maxrate 13M -bufsize 9M -pix_fmt yuv420p -video_track_timescale 90000 "$name.mp4"
