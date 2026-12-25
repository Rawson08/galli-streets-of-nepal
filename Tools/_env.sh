#!/bin/sh
# Shared settings for the Tools/*.sh build scripts (sourced, not run).
# Override any of these in your shell or in a git-ignored Tools/_env.local.sh.
#   GALLI_UE_DIR   Unreal Engine 5.8 install folder (contains Engine/Binaries/Win64)
#   GALLI_PYTHON   python with the pipeline requirements (see pipeline/requirements.txt)
#   GALLI_BLENDER  Blender 5.x executable
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/.." && pwd)
[ -f "$HERE/_env.local.sh" ] && . "$HERE/_env.local.sh"
: "${GALLI_UE_DIR:=/c/Program Files/Epic Games/UE_5.8}"
: "${GALLI_PYTHON:=python}"
: "${GALLI_BLENDER:=blender}"
export GALLI_ROOT="$ROOT"
PY="$GALLI_PYTHON -I"
T="$ROOT/Tools"
D="$ROOT/Data"
L="$ROOT/Saved/Logs"
TRASH="$ROOT/.trash"           # old outputs are MOVED here, never deleted (git-ignored)
UPROJECT="$ROOT/GalliPoC.uproject"
UE_CMD="$GALLI_UE_DIR/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
UE_EDITOR="$GALLI_UE_DIR/Engine/Binaries/Win64/UnrealEditor.exe"
UE_BUILD_BAT="$GALLI_UE_DIR/Engine/Build/BatchFiles/Build.bat"
mkdir -p "$L" "$TRASH"
# Refuse to run while the editor/game is open (it locks the level file).
galli_guard() {
  if tasklist 2>/dev/null | grep -qi "unrealeditor"; then echo "BLOCKED: Unreal Editor is running"; exit 3; fi
  grep -q "^r.RayTracing=False" "$ROOT/Config/DefaultEngine.ini" || { echo "BLOCKED: r.RayTracing must stay False (HW ray tracing crashes this project)"; exit 4; }
}
