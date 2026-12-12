set -euo pipefail
root=films/ai-brakes-clean-slate
mkdir -p assets
cp "$root/art/"*.jpg assets/
echo '2f4ffa4973f92fdcf0df1e620a4a02cad2c53ab70d2789907d8a7a37a5ec21ed  assets/aperture.jpg' | sha256sum -c
echo 'bf27f1350d43b8229115609707fa1f3388c1cc82f0ed2b5c4d8340c610f97263  assets/scanner.jpg' | sha256sum -c
curl -fsSL --retry 3 --retry-all-errors --max-time 45 -A 'AVERO documentary production (attribution in source record)' 'https://upload.wikimedia.org/wikipedia/commons/e/e1/City_street_time_lapse.webm' -o assets/street.webm
echo '3143237288fc9479b936bce326eac1f9c9c212d35826045f06f680514464580a  assets/street.webm' | sha256sum -c
curl -fsSL --retry 3 --retry-all-errors --max-time 45 'https://github.com/IBM/plex/releases/download/%40ibm/plex-sans%401.3.6/ibm-plex-sans.zip' -o /tmp/clean-slate-plex.zip
for face in Regular Medium SemiBold; do unzip -p /tmp/clean-slate-plex.zip "ibm-plex-sans/fonts/complete/ttf/IBMPlexSans-$face.ttf" > "assets/IBMPlexSans-$face.ttf"; done
unzip -p /tmp/clean-slate-plex.zip 'ibm-plex-sans/fonts/complete/ttf/license.txt' > assets/IBM-Plex-Sans-OFL.txt
/usr/bin/python3 "$root/edit/prep.py"
printf '%s\n' 'a494d5a69fa094f7071a9ffbc98e86c85337d1a29f3fc1ff7c2e1c46161ddf27  assets/IBMPlexSans-Medium.ttf' 'b47ebd72b5ce53b60f909033ff84d6fc12358cc147e2981f8c321ad3f36246b6  assets/IBMPlexSans-Regular.ttf' 'c51119b25f4a296da2b66edf3201b9aa1735091ed7efc1fca0313346f3851a4d  assets/IBMPlexSans-SemiBold.ttf' | sha256sum -c
rm assets/street.webm
