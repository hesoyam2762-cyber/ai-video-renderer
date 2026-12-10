#!/usr/bin/env bash
set -euo pipefail
python make_mix.py
ffmpeg -v error -y -i master-mix.wav -filter_complex "[0:a]asplit=2[head][bed];[head]atrim=end=30,asetpts=PTS-STARTPTS[a];[bed]atrim=start=30,asetpts=PTS-STARTPTS,acompressor=threshold=0.15:ratio=2.2:attack=7:release=100:makeup=2.15,alimiter=limit=0.88:level=0[b];[a][b]concat=n=2:v=0:a=1[out]" -map '[out]' -c:a pcm_s16le master-sound.wav
