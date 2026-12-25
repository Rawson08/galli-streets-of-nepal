#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BLENDER="${BLENDER:-blender}"
BLEND="$ROOT/Galli_CompactHatchback_01_v001_r008.blend"
for SHOT in front_threequarter rear_threequarter side_profile front_detail cabin_detail; do
 SUFFIX=""; if [ "$SHOT" = side_profile ]; then SUFFIX="_r3"; fi
 "$BLENDER" -b "$BLEND" -t 4 --python "$ROOT/source/render_previews.py" -- --shot "$SHOT" --suffix "$SUFFIX"
done
"$BLENDER" -b "$BLEND" -t 4 --python "$ROOT/source/render_variants_and_lods.py"
