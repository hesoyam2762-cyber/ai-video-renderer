#!/usr/bin/env bash
# Body-only audio conform; leave approved opener audio/video bitstreams alone.
set -euo pipefail
input=${1:?original full Algenib voice WAV}
output=${2:?body-only 48kHz WAV}
check=${3:?JSON words from that exact take}
expected=$(jq -er .voice_sha256 "$check")
test "$(sha256sum "$input" | cut -d' ' -f1)" = "$expected"
ffmpeg -v error -nostdin -y -i "$input" -af 'atrim=start_sample=720000,asetpts=N/SR/TB,aresample=192000,alimiter=limit=0.841395:attack=4:release=40:level=false:latency=true,aresample=48000' -c:a pcm_s24le "$output"
ffprobe -v error -show_entries stream=codec_name,sample_rate,channels,duration_ts,time_base -of json "$output"
