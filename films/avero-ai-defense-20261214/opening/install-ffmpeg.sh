#!/bin/bash
set -euo pipefail
if ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null; then
  options=(-o Acquire::Retries=3)
  if [[ -s /etc/apt/sources.list.d/ubuntu.sources ]]; then
    options+=(-o Dir::Etc::sourcelist=/etc/apt/sources.list.d/ubuntu.sources -o Dir::Etc::sourceparts=-)
  fi
  sudo apt-get "${options[@]}" -qq update
  sudo apt-get "${options[@]}" -qq install --no-install-recommends -y ffmpeg
fi
command -v ffmpeg
command -v ffprobe
