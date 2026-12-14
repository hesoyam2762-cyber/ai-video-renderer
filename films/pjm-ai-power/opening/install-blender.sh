#!/bin/bash
set -euo pipefail
cache="$HOME/.cache/avero-render"
root="$RUNNER_TEMP/avero-blender"
archive="$cache/blender-4.3.2-linux-x64.tar.xz"
checksum=4da1c956673c0485e63054e563ee69198cc8f80d8157dd7592dffc8a6a5592e6
mkdir -p "$cache" "$root"
verify(){ printf '%s  %s\n' "$checksum" "$archive" | sha256sum -c -; }
if [[ ! -s "$archive" ]] || ! verify; then
 curl --fail --location --silent --show-error --retry 3 --max-time 240 'https://download.blender.org/release/Blender4.3/blender-4.3.2-linux-x64.tar.xz' -o "$archive.part"
 mv "$archive.part" "$archive"
 verify
fi
tar -xJf "$archive" -C "$root" --strip-components=1
sudo apt-get update -qq
sudo apt-get install -y --no-install-recommends libxi6 libxfixes3 libxrender1 libxkbcommon0 libgl1 libxrandr2 libglu1-mesa libxext6 libxxf86vm1
"$root/blender" -v | head -2
