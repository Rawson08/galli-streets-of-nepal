#!/bin/bash
# everything in public/data/l, from nothing: animals, printed things, shop pictures.   usage: tools/bake_life.sh [animals|print|shops|pack]
# Needs: GALLI_SRC (its life/rb holds the Rocketbox animals), BPY_PYTHON (a Python with bpy), PYTHON (with numpy, pillow).
cd "$(dirname "$0")/.."; V=${GALLI_VENVS:?folder with the python environments}; B=$V/bpyvenv/Scripts/python.exe; P=$V/ossvenv/Scripts/python.exe; R=build/src/life; S=build/src/life
w=${1:-all}; mkdir -p $S/work public/data/l
[[ $w == all || $w == animals ]] && "$B" -I tools/bake_life_animals.py $S/rb $R/public/data/l 2>&1 | grep -v "^FBX\|^$"
[[ $w == all || $w == print ]] && node tools/bake_life_print.mjs $S/work
[[ $w == all || $w == shops ]] && { node tools/bake_shop_labels.mjs $S/work2; "$B" -I tools/bake_life_shops.py $S/work2 ${2:-shops,ctrs} 2>&1 | grep -v "^Fra\|^$\|Saved\|Time:"; "$P" -I tools/bake_shop_pack.py $S/work2 public/data/l 44; }   # the people behind the counters: tools/bake_shop_keepers.mjs, needs a running game
[[ $w == all || $w == pack ]] && "$P" -I tools/bake_life_pack.py $S $R/public/data/l
exit 0
