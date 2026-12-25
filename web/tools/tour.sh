#!/bin/bash
# pictures from many places at once -> build/<name>.jpg   usage: tour.sh <name> '<views json>' [query]
cd "$(dirname "$0")/.."; mkdir -p build/$1; node tools/shots.mjs build/$1 "$3" "$2" 2>&1 | grep -i "err\|nan"
"${PYTHON:-python}" -I tools/grid.py build/$1 build/$1.jpg $(node -e 'console.log(JSON.parse(process.argv[1]).map(v=>v[0]).join(" "))' "$2")
