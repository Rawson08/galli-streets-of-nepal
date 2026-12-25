#!/bin/bash
# Detailed vehicles: full model for close up, simplified textured copy for further away.
cd "$(dirname "$0")/.."; mkdir -p public/data/v build/vlog
# Needs the vehicle models of the main repository (GALLI_REPO, default the folder above web/): scripts/setup_content.py
one(){ n=$1; A=${GALLI_REPO:-..}/Data/assets_norm/$n.glb; C="--compress meshopt --texture-compress webp --instance false --palette true"
 npx gltf-transform optimize $A public/data/v/$n.glb $C --texture-size 1024 --simplify false > build/vlog/$n.txt 2>&1
 npx gltf-transform optimize $A public/data/v/${n}_m.glb $C --texture-size 256 --simplify true --simplify-ratio 0.12 --simplify-error 0.02 >> build/vlog/$n.txt 2>&1
 echo $n $(stat -c %s public/data/v/$n.glb public/data/v/${n}_m.glb); }
export -f one; echo ${@:-WagonR Swift Scorpio Innova FZ16 Pulsar135 TVS_Apache RX100 Vino Bicycle AutoRickshaw TukTuk IndianBus Tata2515 HiAce MangoTree Maruti800} | tr ' ' '\n' | xargs -P 6 -I{} bash -c 'one {}'
