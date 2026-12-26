"""Builds the landmarks: python tools/bake_landmarks.py [ids]   (GALLI_WORK = folder with sheet.png and cells.json from bake_landmarks_print.mjs, default build/landmarks; needs build/site/*.json from bake_landmarks_site.mjs and the sheet from bake_landmarks_print.mjs)
-> public/data/h/<id>.bin, index.json, sheet.webp, sheet_s.webp; src/landmarks_data.json = houses taken away, walls to bump into"""
import sys,os,json,importlib
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools/landmarks');os.chdir(R)
import shapely.geometry as sg,numpy as np
from kit import Kit,pack
from PIL import Image
W=os.environ.get('GALLI_WORK','build/landmarks').rstrip('/')+'/';O='public/data/h';os.makedirs(O,exist_ok=True);cells=json.load(open(W+'cells.json'))
IDS={'tc':'chowk','bridge':'bridge','fort':'fort','obelisk':'obelisk','mandir':'mandir','masjid':'masjid','amar':'amar','temple':'temple','buddha':'buddha','hospital':'hospital','buspark':'buspark','mouth':'mouth','school':'school'}
if sys.argv[1:2]==['m']:O='public/data/m';os.makedirs(O,exist_ok=True);cells=json.load(open(W+'cells_m.json'));IDS={'hat':'hat','golpark':'golpark','campus':'campus','fulbari':'fulbari','telecom':'telecom','bhupi':'bhupi','works':'works','hw1':'hwy','hw2':'hwy','hw3':'hwy','hw4':'hwy'}   # second set with its own sheet
ids=[a for a in sys.argv[1:] if a in IDS] or list(IDS)
im=Image.open(W+('sheet_m.png' if O.endswith('/m') else 'sheet.png')).convert('RGBA');im.save(O+'/sheet.webp',quality=84,method=6);im.resize((1024,im.height//2),Image.LANCZOS).save(O+'/sheet_s.webp',quality=80,method=6)
D='src/landmarks_data.json';J=json.load(open(D)) if os.path.exists(D) else {'hide':{},'walls':{},'gone':{}};X=O+'/index.json';I=json.load(open(X)) if os.path.exists(X) else {'places':{}}
J.setdefault('gone',{})
for i in ids:
    if not os.path.exists(f'tools/landmarks/{IDS[i]}.py'):continue
    m=importlib.import_module(IDS[i]);k=Kit(f'build/site/{i}.json',cells,getattr(m,'CENTRE',None));k.hide=[];k.clear=[];k.lean=i in('tc','amar','mouth','school','hospital','buspark','hat','golpark','campus','fulbari','telecom','bhupi','works','hw1','hw2','hw3','hw4');m.build(k);mine=[sg.Polygon(np.array(w[2]).reshape(-1,2)).buffer(.3) for w in k.walls if w[1]>1.5 and len(w[2])>=8];H=[];G=[]
    for q in k.d['polys']:
        if q['h']<1.5:continue
        P=sg.Polygon(np.array(q['v']).reshape(-1,2)).buffer(0);a=sum(P.intersection(w).area for w in mine if w.intersects(P)) if getattr(m,'HIDE',True) else 0
        if a>1.0 or any(P.contains(sg.Point(h)) for h in k.hide):c=P.representative_point();H.append([round(c.x,1),round(c.y,1)]);G.append((P,c))
    # what is left of a hidden house is cut away up to 1.6 m around it, but never into a neighbour that stays
    away=[P for P,_ in G];stay=[p for p in(sg.Polygon(np.array(q['v']).reshape(-1,2)).buffer(0) for q in k.d['polys'] if q['h']>1.5) if not any(p.intersection(w).area>.5*p.area for w in away)];O_=[]
    for P,_ in G:
        B=P.buffer(1.6,join_style=2)
        for p in stay:
            if p.intersects(B):B=B.difference(p.buffer(.25,join_style=2))
        B=max(getattr(B,'geoms',[B]),key=lambda t:t.area).simplify(.15);O_.append([round(t,1) for p in list(B.exterior.coords)[:-1] for t in p])
    G=O_;k.hide=H;J['hide'][i]=H;J['gone'][i]=G;J['walls'][i]=k.walls;J.setdefault('clear',{})[i]=[[round(t,1) for p in list(sg.Polygon(np.array(w[2]).reshape(-1,2)).buffer(.5,join_style=2).simplify(.2).exterior.coords)[:-1] for t in p] for w in k.walls if w[1]>2.4 and sg.Polygon(np.array(w[2]).reshape(-1,2)).area>12]+[[round(t,1) for t in v] for v in k.clear];I['places'][i]=pack(k,O,i);print(i,'houses away',H)
json.dump(J,open(D,'w'),separators=(',',':'));json.dump(I,open(X,'w'),separators=(',',':'))
