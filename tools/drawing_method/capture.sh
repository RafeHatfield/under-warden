#!/bin/bash
# One picture of a room, lit by the ratified lamp, exactly as the review build shows it.
#
#   tools/drawing_method/capture.sh <scene.json> <out.png>
#
# GODOT is the engine (default: the Mac app). On a machine with no screen, run it under xvfb-run.
set -euo pipefail
cd "$(dirname "$0")/../.."
SCENE=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); OUT=$2; A=res://src/Presentation/assets
GODOT="${GODOT:-/Applications/Godot_mono.app/Contents/MacOS/Godot}"
"$GODOT" --path "$PWD" --audio-driver Dummy --resolution 750x1334 --art-scene-capture \
  --capture-out "$OUT" --capture-width 750 --capture-height 1334 --corridor-scene "$SCENE" \
  --tile-theme-config $A/tier1_ashlar/tile_themes_tier1_ashlar.yaml --tile-size 32 --tile-scale 2.0 \
  --light-ambient 1a1a22 --light-color ffb066 --light-energy 1.6 --light-radius-tiles 6.0 --light-falloff 1.0 \
  --light-ambient-level 1.5 --floor-overlays $A/tier1_floors/MANIFEST.json --ashlar-floor $A/tier1_ashlar/MANIFEST.json \
  --boundary-wall $A/tier1_walls/MANIFEST.json --void-ring 0 --wall-bindings $A/tier1_bindings/MANIFEST.json \
  --wall-cap $A/tier1_cap/MANIFEST.json --occluders all --shadow-softness 12.0 --shadow-darkness 0.8 \
  --fire-flicker 1 > "$OUT.log" 2>&1
