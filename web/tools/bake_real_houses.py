"""Real houses (docs/streetview_butwal.json): how many storeys and which colours the map's houses along the main streets really have.
usage: python -X utf8 tools/bake_real_houses.py -> src/realhouses_data.json: [x dm, z dm, storeys, wall rgb, trim rgb or 0, finish 0 plaster 1 cement 2 brick, front 0 balconies 1 built-out glass 2 flat -1 as drawn, 1 = wide glass]"""
import json,re,collections
D=json.load(open('docs/streetview_butwal.json',encoding='utf8'))['shops'];HO={h[0]:h for h in json.load(open('build/houses.json',encoding='utf8'))}
C={'cream-yellow':'ead9a0','cream-orange':'e9c79a','cream-pink':'e6c6b4','cream brick':'d9c6a4','cream':'e6dcc2','pale yellow':'eadf9e','orange-yellow':'e2a63e','yellow-orange':'e2a63e','yellow':'dfb94a','ochre':'c9963c','beige':'d6c7a6','pale grey':'b9bcbe','dark grey':'5f6266','brown-grey':'8d8377','grey-brown':'8d8377','grey-blue':'8fa3b4','pale blue-grey':'a9b8c4','grey-green':'8fa08e','grey-white':'c9cbca','white-grey':'d3d4d1','pink-grey':'c9aeb0','grey':'9a9c9e','pale blue':'a9cbe2','light blue':'8fc0e0','sky blue':'7fb6de','dark blue':'2c4a86','blue':'4a86bd','sea green':'78b9a2','mint green':'9fd6b4','pale green':'b7d6a4','light green':'a6cf8c','bright green':'5fae4e','olive green':'8c9a58','green':'6fa070','turquoise':'5cc0b8','pinkish':'cfae9f','pink-red':'b5605a','pink-brown':'c39a8a','pale pink':'eac4c8','pink':'dba0a6','salmon-red':'c9685a','salmon':'dd9b84','orange-peach':'e0a878','peach':'e8b48e','orange-red':'c9502e','bright orange':'e27a2a','orange':'dd8a4a','brick-red':'9c4a38','dark red':'86302e','bright red':'c4312a','crimson':'a3263a','maroon':'6d2630','dark maroon':'5a2029','red':'b23c32','lilac':'b8a2cc','purple':'8a6aa8','pale brown':'c8ac94','brown':'9a7458','silver':'b9bfc4','white':'e6e4dc','brick':'a0604a','concrete':'a29d92','granite':'8a8c8e','wood':'8a5f3c'}
K=sorted(C,key=len,reverse=True);rgb=lambda h:[int(h[i:i+2],16) for i in(0,2,4)]
def words(t):
    o=[];t=re.sub(r'(roof plants|plants on[^,]*|side wall of the next house|[a-z -]*glass( bays?| fronts?| bands?| tower| squares)?)','',t)
    while t:
        m=min(((t.find(k),-len(k),k) for k in K if k in t),default=None)
        if not m:break
        o.append(m[2]);t=t[m[0]+len(m[2]):]
    return o
G=collections.defaultdict(list)
for s in D:
    if s['house'] and s['house']['away']<=8 and s['wall']:G[s['house']['osm']].append(s)
out=[]
for k,L in G.items():
    S=[s for s in L if s['sure']] or L;f=collections.Counter(s['floors'] for s in S).most_common(1)[0][0];t=collections.Counter(s['wall'] for s in S).most_common(1)[0][0];w=words(t);h=HO[k];low='tin roof shops' in t or 'tin-roof shops' in t
    fin=2 if 'brick' in t.split(',')[0] and 'yellow brick' not in t and 'cream brick' not in t else 1 if 'concrete' in t.split(',')[0] and not(w and w[0] in('cream','white')) else 0
    gl=int('glass' in t and 'glass railings' not in t);a=0 if 'balcon' in t or 'rail' in t else 1 if gl or 'panel' in t else 2 if 'arched' in t or 'windows' in t else -1
    if not w:w=['silver'] if gl else ['cream']
    p=h[11];x=(min(q[0] for q in p)+max(q[0] for q in p))/2;z=(min(q[1] for q in p)+max(q[1] for q in p))/2
    out.append([round(x*10),round(z*10),1 if low else max(1,min(6,f or h[3])),rgb(C[w[0]]),rgb(C[w[1]]) if len(w)>1 else 0,fin,a,gl])
json.dump(out,open('src/realhouses_data.json','w'),separators=(',',':'));print(len(out),'houses')
