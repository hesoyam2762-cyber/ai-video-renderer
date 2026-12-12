set -euo pipefail
mkdir -p assets/city-seq
fetch(){ curl -fLsS --retry 4 --retry-all-errors --max-time 55 -A 'AVERO documentary research (source attribution retained)' "$1" -o "$2"; echo "$3  $2" | sha256sum -c -; }
fetch 'https://storage.courtlistener.com/recap/gov.uscourts.cand.479357/gov.uscourts.cand.479357.1.0.pdf' assets/federal.pdf cabf650266e3bfb5f6441d3b374c519a6600bc67fc8926093cf014aad6ff783f
fetch 'https://www.courthousenews.com/wp-content/uploads/2026/11/Irreplaceable-et-al-v.-Anthropic-et-al.pdf' assets/state.pdf 5236e176c9c4e504979b473ddee28656a89f7f72c861c10b9dca619df5aa4b43
fetch 'https://upload.wikimedia.org/wikipedia/commons/d/d5/City_skyline_%28time_lapse%29.webm' assets/city.webm bc62d45b515409b6a750035aa7521df993641f2bc3254f67222e5b86a04059c7
for n in federal state; do pdftoppm -f 1 -l 1 -r 95 -png -singlefile "assets/$n.pdf" "/tmp/avero-$n"; done
python3 - <<'PY'
from PIL import Image
for n,b in [('federal',(135,594,770,910)),('state',(116,391,752,723))]:
 i=Image.open('/tmp/avero-'+n+'.png').convert('RGB');i.crop(b).save('assets/'+n+'.png')
PY
ffmpeg -v error -ss 3 -i assets/city.webm -frames:v 1 -vf scale=1920:1080 assets/city.jpg
ffmpeg -v error -threads 2 -ss 2 -i assets/city.webm -t 13 -vf fps=30 -q:v 3 assets/city-seq/c-%04d.jpg
