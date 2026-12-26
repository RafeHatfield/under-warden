#!/bin/bash
# DID THE FLOOR CHANGE? Fails if it did. The floor is settled and never changes (docs/DRAWING-METHOD.md).
#
#   tools/drawing_method/check_floor.sh
#
# The engine paints the floor, then prints a fingerprint of every floor square that has no wall beside it
# (colour and polish, before any light). This compares it with FLOOR.txt for two rooms. Light, shadow and
# the soft shade along walls are left out on purpose: they are allowed to follow the walls.
# --bless writes FLOOR.txt anew. Only on Rafe's word.
set -uo pipefail
H="$(cd "$(dirname "$0")" && pwd)"; S="$H/../../src/Presentation/assets/tier0_harness/scenes"; T=$(mktemp -d); NOW="$T/now.txt"
for r in tier1_props_review tier1_combined_review; do
  "$H/capture.sh" "$S/$r.json" "$T/$r.png"
  f=$(grep -o "open_floor=[0-9a-f:]*" "$T/$r.png.log" | head -1)
  [ -n "$f" ] || { echo "NO FINGERPRINT for $r: the floor was not painted. Log: $T/$r.png.log"; exit 2; }
  echo "$r $f" >> "$NOW"
done
if [ "${1:-}" = "--bless" ]; then cp "$NOW" "$H/FLOOR.txt"; echo "written:"; cat "$NOW"; exit 0; fi
if diff "$H/FLOOR.txt" "$NOW"; then echo "FLOOR UNCHANGED"; else echo "THE FLOOR CHANGED"; exit 1; fi
