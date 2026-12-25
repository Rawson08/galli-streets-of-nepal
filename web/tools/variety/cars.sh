#!/bin/bash
# The reworked cars: bash tools/variety/cars.sh <Name,..|all> [sheet]
cd "$(dirname "$0")/../.."; N=$1; [ "$N" = all ] && N=Compact,Hatch,Sedan,Wagon,VanHire,PickupD,Suv,Jeep,Hatch80
[ "$2" = sheet ] && python -I tools/variety/carspec.py && node -e "import('sharp').then(async({default:s})=>{const f='tools/variety/cars.webp';await s('build/cars.png').toColourspace('b-w').webp({quality:88}).toFile(f);await s('build/cars.png').metadata();console.log(require('fs').statSync(f).size>>10,'KB')})" && node tools/variety/carparts.mjs
${PYB:-${GALLI_VENVS:?folder with the python environments}/bpyvenv/Scripts/python.exe} -I tools/variety/cars.py $N </dev/null && node tools/variety/pack.mjs $N | grep -v "prune\|quantize"
