#!/bin/bash
# Builds one vehicle and packs it: PYB=<python with bpy> bash tools/ownveh/make.sh <script without .py> <name> [out folder]
cd "$(dirname "$0")/../.."; ${PYB:-python} tools/ownveh/$1.py $2 </dev/null && node tools/ownveh/pack.mjs $2 ${3:-public/data}
