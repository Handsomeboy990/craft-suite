#!/usr/bin/env bash
# Re-render the Craft Suite demo from its sources and the recorded traces.
#
#   bash docs/demo/render.sh <demo kit> [music file]
#
# The demo kit holds the traces of the real runs, the demo project and the
# Control Center captures; it stays outside the repository because the raw
# traces name the recording machine before they are cleaned. Needs python3,
# node, ffmpeg, and Playwright with a Chromium: set NODE_PATH to the
# node_modules that holds playwright, and CHROME_EXE when its own browser
# download does not match.
set -euo pipefail
DEMO="${1:?usage: render.sh <demo kit> [music file]}"
MUSIC="${2:-}"
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$DEMO/render"
SEG="$OUT/segments"
mkdir -p "$SEG"
python3 "$HERE/src/segments.py" "$DEMO" "$HERE/src/replay-template.html" "$SEG"
for s in s1 s2 s3 s4 s5; do
  trace="$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['trace'])" "$SEG/$s.json")"
  python3 "$HERE/src/replay.py" "$trace" "$SEG/$s.json" "$SEG/$s.html"
done
python3 "$HERE/src/cards.py" "$DEMO" "$SEG"
node "$HERE/src/record.js" "$SEG" "$OUT" c0 s1 s2 s3 s4 s5 c5 c6 c7
python3 "$HERE/src/assemble.py" "$SEG" "$OUT" "$OUT/craft-suite-demo.mp4" ${MUSIC:+"$MUSIC"}
