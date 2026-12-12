#!/usr/bin/env bash
set -euo pipefail
opts=(-o Acquire::http::Timeout=15 -o Acquire::Retries=2)
attempt() {
  sudo timeout 500 apt-get "${opts[@]}" update &&
    sudo timeout 700 apt-get "${opts[@]}" install -y --no-install-recommends "$@"
}
if ! attempt "$@"; then
  sudo find /etc/apt/sources.list.d -name '*.sources' -exec sed -i -E 's#mirror\+file:/etc/apt/apt-mirrors.txt|http://[a-z0-9.-]+\.archive\.ubuntu\.com/ubuntu/?#https://archive.ubuntu.com/ubuntu/#g' {} +
  attempt "$@"
fi
