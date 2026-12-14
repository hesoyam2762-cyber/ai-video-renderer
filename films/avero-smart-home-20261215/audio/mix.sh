#!/bin/bash
set -euo pipefail
[[ $# == 4 ]] || { echo 'voice.wav stem-directory combined.wav duration-seconds'; exit 2; }
voice=$1; stems=$2; out=$3; duration=$4
# Sidechain only the music, not the voice. The effects stem is already mixed and time-locked.
# Archive stems separately; this mix may be recomputed without resynthesis.
ffmpeg -v error -y -i "$voice" -i "$stems/original-continuous-score.wav" \
  -i "$stems/opening-effects-cue-stem.wav" -t "$duration" \
  -filter_complex "[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,asplit=2[voice][side];[1:a]aresample=48000,volume=1.36[music];[music][side]sidechaincompress=threshold=0.020:ratio=4:attack=23:release=450[duck];[2:a]aresample=48000[effects];[voice][duck][effects]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.90:level=false:latency=true[mixed]" \
  -map '[mixed]' -c:a pcm_s24le "$out"
