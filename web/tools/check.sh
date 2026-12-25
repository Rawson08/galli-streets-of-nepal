#!/bin/bash
# robot rides every road in 4 parallel parts, then a summary
cd "$(dirname "$0")/.."; for i in 0 1 2 3; do timeout 110 node tools/robot.mjs $i 4 > build/r$i.json & done; wait
python - <<'P'
import json
st=[];km=0;sw=0;n=0;bad=0
for i in range(4):
    t=open(f'build/r{i}.json').read().strip()
    if not t.startswith('{'):print('part',i,'FAILED',t[:300] or 'no result');continue
    d=json.loads(t);st+=d['stuck'];km+=d['km'];sw+=d.get('swerves',0);n+=d['roads'];bad+=d['falls']+d['jumps']+d['inside']
print('roads',n,'km',round(km,1),'swerves',sw,'stuck',len(st),'falls/jumps/inside walls',bad);json.dump(st,open('build/stuck.json','w'))
P
