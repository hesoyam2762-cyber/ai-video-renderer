set -euo pipefail
mkdir -p inputs assets
fetch() { curl -fLSs --retry 3 --connect-timeout 8 --max-time 30 -A 'Mozilla/5.0' "$1" -o "$2"; }
test -s inputs/federal.pdf || fetch https://pacethefrontierlawsuit.com/docket/dkt-001.pdf inputs/federal.pdf
test -s inputs/state.pdf || fetch https://www.courthousenews.com/wp-content/uploads/2026/11/Irreplaceable-et-al-v.-Anthropic-et-al.pdf inputs/state.pdf
test -s inputs/court.jpg || fetch https://upload.wikimedia.org/wikipedia/commons/6/6f/San_Francisco_County_Superior_Courthouse_Entry.jpg inputs/court.jpg
test -s inputs/plex.zip || fetch https://github.com/IBM/plex/releases/download/%40ibm/plex-sans%401.3.6/ibm-plex-sans.zip inputs/plex.zip
sha256sum -c <<'HASH'
4eadfc87e0eafb97964f1eadbb9e3db244884028f86a58bb6cb1fbbb1d45249e  inputs/federal.pdf
5236e176c9c4e504979b473ddee28656a89f7f72c861c10b9dca619df5aa4b43  inputs/state.pdf
d7e2a5a9a43952bc15060014dc7c474abf80b43bd58ca0cbd4b4e2968a3d282d  inputs/court.jpg
HASH
for f in Regular Medium SemiBold; do unzip -p inputs/plex.zip "ibm-plex-sans/fonts/complete/ttf/IBMPlexSans-$f.ttf" > "assets/IBMPlexSans-$f.ttf"; done
unzip -p inputs/plex.zip ibm-plex-sans/fonts/complete/ttf/license.txt > assets/IBM-Plex-Sans-OFL.txt
pdftoppm -r 180 -f 1 -l 4 -png inputs/federal.pdf inputs/fed
pdftoppm -r 180 -f 1 -l 2 -png inputs/state.pdf inputs/state
pdftoppm -r 180 -f 61 -l 61 -png inputs/state.pdf inputs/relief
S=$(dirname "$0")
/usr/bin/python3 "$S/prep.py"
