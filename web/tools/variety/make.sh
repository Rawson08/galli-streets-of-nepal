#!/bin/bash
# Builds and packs one vehicle: bash tools/variety/make.sh <script> <name[,name]> [args]
cd "$(dirname "$0")/../.."; ${PYB:-${GALLI_VENVS:?folder with the python environments}/bpyvenv/Scripts/python.exe} tools/variety/$1.py ${3:-$2} </dev/null && node tools/variety/pack.mjs $2 | grep -v "prune\|quantize"
