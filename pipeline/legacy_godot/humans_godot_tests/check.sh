#!/bin/sh
# parse-check GDScript files of the v6_humans copy (fails fast instead of hanging a runner slot)
for f in "$@"; do
  python -I "$GALLI_GODOT_RUN" "$GALLI_GODOT_PROJECT" --timeout 90 -- --headless --check-only --script "$f" 2>&1 | grep -E "SCRIPT ERROR|Parse Error|error" | head -5
done
echo CHECKED
