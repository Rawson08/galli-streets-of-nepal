#!/bin/sh
# v6-humans: run test scenes of the v6_humans copy through the shared runner; one summary line per test.
# usage: suite.sh name=res://path.tscn ...   (name "auto" = --autotest)
for a in "$@"; do
  n=${a%%=*}; p=${a#*=}
  L=${GALLI_WORKSPACE:-.}/humans_logs/$n.log
  if [ "$n" = "auto" ]; then
    python -I "$GALLI_GODOT_RUN" "$GALLI_GODOT_PROJECT" --timeout 600 --log $L -- --headless -- --autotest >/dev/null 2>&1
  else
    python -I "$GALLI_GODOT_RUN" "$GALLI_GODOT_PROJECT" --timeout 600 --log $L -- --headless $p >/dev/null 2>&1
  fi
  echo "$n: pass=$(grep -c '^PASS' $L) fail=$(grep -c '^FAIL' $L) script_err=$(grep -c 'SCRIPT ERROR' $L) | $(grep -E 'RESULT|AUTOTEST|ALL PASS|passed' $L | tail -1 | cut -c1-100)"
done
