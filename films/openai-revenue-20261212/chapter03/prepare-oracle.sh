#!/usr/bin/env bash
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true
p=/tmp/avero-revenue-ch03-assets
mkdir -p "$p"
curl -fLsS --retry 2 --max-time 50 'https://d18rn0p25nwr6d.cloudfront.net/CIK-0001341439/461fdc14-9ec3-424f-b4fa-96fe6ff788ec.pdf' -o "$p/oracle-source.pdf"
pdftotext -layout -f 9 -l 9 "$p/oracle-source.pdf" "$p/oracle9.txt"
grep -Fq 'Remaining performance obligations were $664 billion' "$p/oracle9.txt"
grep -Fq 'approximately 13%' "$p/oracle9.txt"
pdftoppm -f 9 -l 9 -r 180 -singlefile -png "$p/oracle-source.pdf" "$p/oracle-page9"
# 180 dpi, crop two intact original text lines at PDF points 14..598 by 145..172.
ffmpeg -v error -xerror -y -i "$p/oracle-page9.png" -vf 'crop=1460:68:35:362' -frames:v 1 "$p/oracle-p9-rpo.png"

# Tight callouts, still raster crops of the actual filing (not re-typeset).
ffmpeg -v error -xerror -y -i "$p/oracle-page9.png" -vf 'crop=520:37:37:365' -frames:v 1 "$p/oracle-664.png"
ffmpeg -v error -xerror -y -i "$p/oracle-page9.png" -vf 'crop=435:37:1054:365' -frames:v 1 "$p/oracle-13.png"
