#!/bin/sh
# Bounded review build: facades/parts from the current Data + corrections. NO traffic/clutter repopulation,
# NO vehicle pack import, NO C++ compile. The old level is MOVED to .trash/.
# Usage:  sh Tools/run_review_build.sh
set -e
. "$(dirname "$0")/_env.sh"
$PY "$T/ingest_survey.py"
$PY "$T/make_facade_specs.py" 20000
$PY "$T/render_signs.py"
"$GALLI_BLENDER" -b --factory-startup -P "$T/blender_facades.py" -- "$D/facades/index.json" "$D/facades/glb" --parts > "$L/blender_facades.log" 2>&1
$PY "$T/make_parts.py"
$PY "$T/test_character_zones.py"
galli_guard
ST=$(date -u +%Y%m%d_%H%M%S); mkdir -p "$TRASH/level_$ST"
mv "$ROOT/Content/Butwal/L_Butwal.umap" "$TRASH/level_$ST/" 2>/dev/null || true
GALLI_BOUNDED=1 "$UE_CMD" "$UPROJECT" -run=pythonscript -script="$T/ue_build_world.py" -abslog="$L/build_world.log" -unattended -nop4 -nosplash
echo "BUILD EXIT $?"
