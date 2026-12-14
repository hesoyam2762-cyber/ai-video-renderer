#!/bin/bash
set -euo pipefail
mkdir -p "$RUNNER_TEMP/avero-fonts"
for f in Regular SemiBold; do
  curl -fsSL --retry 3 "https://raw.githubusercontent.com/IBM/plex/master/packages/plex-sans/fonts/complete/ttf/IBMPlexSans-$f.ttf" -o "$RUNNER_TEMP/avero-fonts/$f.ttf"
done
(
 cd "$RUNNER_TEMP/avero-fonts"
 sha256sum -c <<'END'
b47ebd72b5ce53b60f909033ff84d6fc12358cc147e2981f8c321ad3f36246b6  Regular.ttf
c51119b25f4a296da2b66edf3201b9aa1735091ed7efc1fca0313346f3851a4d  SemiBold.ttf
END
)
echo "AVERO_STUDY_FONT=$RUNNER_TEMP/avero-fonts/SemiBold.ttf" >> "$GITHUB_ENV"
echo "AVERO_STUDY_FONT_REG=$RUNNER_TEMP/avero-fonts/Regular.ttf" >> "$GITHUB_ENV"
