#!/bin/sh
# Compile C++ + facade/clutter rebuild + UE world build + screenshot tour + automated drive and vehicle tests.
# Usage:  sh Tools/run_vehicle_build.sh
. "$(dirname "$0")/_env.sh"
galli_guard
LEVEL="$ROOT/Content/Butwal/L_Butwal.umap"
echo "== compile"; "$UE_BUILD_BAT" GalliPoCEditor Win64 Development -Project="$UPROJECT" -WaitMutex > "$L/compile_vehicles.log" 2>&1
grep -q "Result: Succeeded" "$L/compile_vehicles.log" || { echo "COMPILE FAILED"; grep -E "error" "$L/compile_vehicles.log" | head -15; exit 6; }
echo "compile OK"
echo "== facades/parts/clutter + UE build"
cp "$LEVEL" "$ROOT/Saved/L_Butwal_prevehicles.umap.bak"
sh "$T/run_facade_rebuild.sh" > "$L/vehicle_rebuild_pipeline.log" 2>&1
grep -E "BUILD EXIT|BLOCKED|Traceback|FAIL" "$L/vehicle_rebuild_pipeline.log" | head
if ! grep -q "GALLI DONE" "$L/build_world.log" || [ ! -e "$LEVEL" ]; then
  echo "BUILD FAILED - restoring previous level"; [ -e "$LEVEL" ] && mv "$LEVEL" "$ROOT/Saved/L_Butwal_failed.umap"
  cp "$ROOT/Saved/L_Butwal_prevehicles.umap.bak" "$LEVEL"; grep "Error" "$L/build_world.log" | head -10 | cut -c1-200; exit 5; fi
grep -E "GALLI (DONE|clutter|street props)|vehicle|Vehicle" "$L/build_world.log" | grep -v Warning | cut -c40-200 | tail -15
echo "== tour"; powershell.exe -NoProfile -File "$(cygpath -w "$T/tour.ps1" 2>/dev/null || echo "$T/tour.ps1")" 2>&1 | tail -34
echo "usage-flag warnings: $(grep -c 'missing usage flag' "$L/GalliPoC.log")"
run_game() {  # $1 = extra args, waits up to 30 min
  "$UE_EDITOR" "$UPROJECT" /Game/Butwal/L_Butwal -game -windowed -ResX=1920 -ResY=1080 $1
}
echo "== drive test";   run_game "-GalliDriveTest=43,44,45,46,47,48 -GalliDriveCar=Swift"
DIR=$(ls -td "$ROOT"/Saved/Tour/*/ | head -1); echo "drive dir $DIR"; head -60 "$DIR/drive.txt" 2>/dev/null
echo "== vehicle test"; run_game "-GalliVehicleTest=45"
DIR=$(ls -td "$ROOT"/Saved/Tour/*/ | head -1); echo "vehicle dir $DIR"; head -40 "$DIR/vehicles.txt" 2>/dev/null
