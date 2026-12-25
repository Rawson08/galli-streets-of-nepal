#!/bin/sh
# Full rebuild: road profile + terrain + meshes + street dressing + facades/parts + clutter, then a headless
# UE world build of /Game/Butwal/L_Butwal. Previous outputs are MOVED to .trash/ (never deleted).
# Usage (Git Bash on Windows):  sh Tools/run_full_rebuild.sh
set -e
. "$(dirname "$0")/_env.sh"
galli_guard
ST=$(date -u +%Y%m%d_%H%M%S); BK="$TRASH/data_$ST"; mkdir -p "$BK"
for f in road_profile.json frontage_z.json props_tanks.ginst butwal_height.r16 butwal_height.meta.json gmesh gmesh_index.json street.ginst street_meshes.json street_poles.json minimap.png minimap.json teleports.json skipped_buildings.json; do [ -e "$D/$f" ] && mv "$D/$f" "$BK/"; done
cp "$D/vegetation.ginst" "$BK/" 2>/dev/null || true  # make_meshes reads it; overwritten in place by make_vegetation
$PY "$T/road_profile.py"
$PY "$T/make_terrain.py"
$PY "$T/make_meshes.py"
$PY "$T/make_street.py"
$PY "$T/make_vegetation.py"
$PY "$T/make_props.py"
$PY "$T/make_minimap.py"
GALLI_CHECK_OUT="$ROOT/Saved/road_profile_check" $PY "$T/test_road_profile.py"
$PY "$T/ingest_survey.py"
$PY "$T/make_facade_specs.py" 20000
$PY "$T/render_signs.py"
"$GALLI_BLENDER" -b --factory-startup -P "$T/blender_facades.py" -- "$D/facades/index.json" "$D/facades/glb" --parts > "$L/blender_facades.log" 2>&1
$PY "$T/make_parts.py"
$PY "$T/render_shop_signs.py"
$PY "$T/make_clutter.py"
$PY "$T/test_clutter.py"
$PY "$T/test_character_zones.py"
galli_guard
mkdir -p "$TRASH/level_$ST"
mv "$ROOT/Content/Butwal/L_Butwal.umap" "$TRASH/level_$ST/" 2>/dev/null || true
"$UE_CMD" "$UPROJECT" -run=pythonscript -script="$T/ue_build_world.py" -abslog="$L/build_world.log" -unattended -nop4 -nosplash
echo "BUILD EXIT $?"
