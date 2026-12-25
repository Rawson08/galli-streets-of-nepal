"""build/houses.json: every house of the map as [osm id, x, z, storeys, colour, 0.., outline (index 11), []], for the Street View notes and the shop signs.  python tools/landmarks/houses.py"""
import json,os
D='../Data/facades/';E0,N0=-232.25,-21.89;X=json.load(open(D+'index.json'));P='build/houses.json';o=json.load(open(P,encoding='utf8'));have={h[0] for h in o};n=0
from concurrent.futures import ThreadPoolExecutor
def rd(e):
    i=str(e['osm_id'])
    if i in have:return
    try:s=json.load(open(D+i+'.json',encoding='utf8'))
    except OSError:return
    cx,cy=s['centroid'];x,z=cx-E0,N0-cy
    if abs(x)<1040 and -1300<z<1040:return [i,round(x,1),round(z,1),s.get('storeys'),s.get('colour'),None,None,False,None,'',False,[[round(a+x,1),round(z-b,1)] for a,b in s['footprint']],[]]
e=X[0];print({k:e[k] for k in list(e)[:8]})
with ThreadPoolExecutor(24) as ex:
    for r in ex.map(rd,X,chunksize=64):
        if r:o.append(r);n+=1
json.dump(o,open(P,'w',encoding='utf8'),ensure_ascii=False);print('added',n,'all',len(o))
