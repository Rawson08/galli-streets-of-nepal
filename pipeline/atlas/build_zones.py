# atlas-1: curated importance zones; never print an optional private zone centre.
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bootstrap
import json,math
from build_corridors import HINTS,xy,ll,PROJECT
ROOT,OUT=bootstrap.ROOT,bootstrap.OUT
def build():
    zones=[]
    if (OUT/'corridors_real.json').exists():
        c=json.loads((OUT/'corridors_real.json').read_text(encoding='utf8'))
        for r in c['routes']:
            for name,wp in r['waypoints'].items():
                if wp.get('place'):HINTS[name]=wp['place']['ll']
    def circle(name,center,radius,scale,kind,**extra):
        zones.append({'id':name,'kind':kind,'shape':'circle','center_ll':center,'radius_m':radius,'transition_m':max(250,radius*.65),'scale':scale,'interior_fraction':.7,**extra})
    for name,center in [('Kathmandu',[27.7045,85.315]),('Pokhara',[28.2096,83.9856]),('Butwal',[27.6995,83.4636]),('Bharatpur',[27.683,84.436]),('Tansen',HINTS['Tansen'])]:
        circle(name,center,3000 if name!='Tansen' else 1400,.1,'city')
    for name in ['Naubise','Galchhi','Benighat','Malekhu','Mugling','Dumre','Damauli','Putalibazar','Waling','Narayanghat','Bardaghat','Sunwal']:
        circle(name,HINTS[name],600,.15,'town')
    for name in ['Nagdhunga tunnel','Daunne','Siddhababa']:
        circle(name+' hills',HINTS[name],650,.2,'hill')
    for name,center in [('Kathmandu west hills',[27.743,85.230]),('Pokhara Sarangkot hills',[28.244,83.950]),('Tansen north hills',[27.891,83.550]),('Butwal Chure hills',[27.752,83.444])]:
        circle(name,center,900,.2,'hill')
    # Use all six current game module footprints as actual 1:1 polygons, not tiny point samples.
    for p in (PROJECT/'data/unesco').glob('*.json'):
        d=json.loads(p.read_text(encoding='utf8'));a,o=d['anchor_ll'];kx=d['kx'];kz=d['kz']
        poly=[[a-q[1]/kz,o+q[0]/kx] for q in d['poly']]
        zones.append({'id':d['name'],'kind':'site','shape':'polygon','polygon_ll':poly,'center_ll':d['anchor_ll'],'radius_m':max(math.dist(q,[0,0]) for q in d['poly']),'transition_m':900,'scale':1.,'interior_fraction':.8,'source':str(p),'boundary_status':'existing game UNESCO module footprint; not claimed as surveyed UNESCO legal boundary'})
    circle('Swayambhunath',[27.71494,85.29036],230,1.,'site',boundary_status='curated temple core; project review')
    circle('Lumbini sacred garden',[27.4694,83.2756],650,1.,'site',boundary_status='curated sacred-garden core; larger masterplan excluded pending project scope')
    # National parks are represented by visitor/attraction cores in this prototype.
    circle('Chitwan visitor core',[27.576,84.493],250,1.,'site',boundary_status='visitor core only; full national park 1:1 is unresolved')
    circle('Sagarmatha Namche visitor core',[27.805,86.714],350,1.,'site',boundary_status='visitor core only; full national park 1:1 is unresolved')
    # Optional private zone: only if a local, git-ignored home.json exists (never published).
    hp=PROJECT/'data/home.json'
    if hp.exists():
        h=json.loads(hp.read_text(encoding='utf8'))
        circle('Private zone',[h['lat'],h['lon']],h['core_m'],1.,'site',private=True,source='local private data/home.json',transition_m=h['warp_r_m'])
    cfg={'generator':'atlas-1','projection':'EPSG:32644; south-positive second coordinate','default_scale':.001,'boundary_scale':.01,'corridor_scale':{'red':.013,'purple':.032},'corridor_buffer_m':4500,'corridor_transition_m':3500,'priority':'site > hill > town > city > corridor > default; higher scale wins within overlapping zones','zones':zones,'note':'Zone extents are curated prototype choices. Existing UNESCO footprints preserved. Any private zone coordinate is local-only; no report or plot label may reveal it.'}
    (ROOT/'zones.json').write_text(json.dumps(cfg,indent=2),encoding='utf8')
    # Playtest step 1b is the current default, so a rebuild cannot silently restore
    # unresolved whole-park scope or discard the chosen attraction sites.
    from revise_zones_1b import revise
    revise()
    print('atlas-1 zones:',len(zones),'including any private zone, imported without logging its centre')
if __name__=='__main__':build()
