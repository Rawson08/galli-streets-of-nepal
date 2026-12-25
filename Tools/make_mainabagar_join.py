"""Create a bounded model-surface connector from existing pavement elevations.

No geographic control points or terrain data are edited. The additional review
surface is removable. Recreate after changing road data; the builder hash-checks
its road inputs. All dimensions here are interpolation bounds, not survey data.
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
from pathlib import Path
import json,hashlib,struct,sys,math
import numpy as np
import shapely
ROOT=Path(gp(""));DATA=ROOT/'Data'
sys.path.insert(0,str(ROOT/'Tools'))
import make_meshes as mm
OUT=Path(gp("Saved/MainabagarJoin"))
roadfile=DATA/'road_centrelines.json';roads=json.loads(roadfile.read_text())['parts']
main=np.array(next(r for r in roads if r['id']=='609341381_0')['p']).reshape(-1,3)
hwrec=next(r for r in roads if r['id']=='363539157_0');hw=np.array(hwrec['p']).reshape(-1,3)
hs=hwrec['w']/2
line=shapely.LineString(hw[:,:2]);ms=np.r_[0,np.cumsum(np.linalg.norm(np.diff(main[:,:2],axis=0),axis=1))]
hwss=np.r_[0,np.cumsum(np.linalg.norm(np.diff(hw[:,:2],axis=0),axis=1))]
u=main[1,:2]-main[0,:2];u/=np.linalg.norm(u);v=np.array([-u[1],u[0]])
roi=shapely.Polygon([main[0,:2]+u*x+v*y for x,y in [(-1,-20),(18,-20),(18,20),(-1,20)]])
entry=next(r for r in json.loads((DATA/'gmesh_index.json').read_text()) if r['name']=='T_098_100')
raw=Path(entry['path']).read_bytes();version,nv,nt,ns=struct.unpack_from('<IIII',raw,4);assert version==1
existing=DATA/'mainabagar_join.json'
if existing.exists():
    previous=json.loads(existing.read_text())
    if previous.get('seated_tile_sha256')==hashlib.sha256(raw).hexdigest() and previous.get('roads_sha256')==hashlib.sha256(roadfile.read_bytes()).hexdigest():
        print('Current connector and seated input already recorded; no files changed.')
        raise SystemExit(0)
pivot=np.array(struct.unpack_from('<ddd',raw,20));at=44;slots=[]
for _ in range(ns):
    n=struct.unpack_from('<H',raw,at)[0];at+=2;slots.append(raw[at:at+n].decode());at+=n
dt=np.dtype([('p','<f4',3),('n','<f4',3),('uv','<f4',2),('c','u1',4)])
verts=np.frombuffer(raw,dtype=dt,count=nv,offset=at);at+=nv*dt.itemsize
tri=np.frombuffer(raw,dtype='<u4',count=nt*3,offset=at).reshape(-1,3);at+=nt*12
mat=np.frombuffer(raw,dtype='<u2',count=nt,offset=at)
xyz=((verts['p'].astype(float)+pivot)/100)[:,[1,0,2]]
t=xyz[tri[mat==slots.index('Road')]]
lo,hi=t[:,:,:2].min(axis=1),t[:,:,:2].max(axis=1)
rb=roi.bounds;select=(hi>np.array(rb[:2])-3).all(axis=1)&(lo<np.array(rb[2:])+3).all(axis=1)
t=t[select];a=t[:,0,:2];ab=t[:,1,:2]-a;ac=t[:,2,:2]-a
den=ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0];valid=abs(den)>1e-8
t,a,ab,ac,den=t[valid],a[valid],ab[valid],ac[valid],den[valid]
domain=shapely.intersection(shapely.union_all([shapely.Polygon(p[:,:2]) for p in t]),roi)
def oldz(pt):
    d=pt-a;b=(d[:,0]*ac[:,1]-d[:,1]*ac[:,0])/den;c=(ab[:,0]*d[:,1]-ab[:,1]*d[:,0])/den
    hit=(b>=-1e-6)&(c>=-1e-6)&(b+c<=1+1e-6)
    zz=t[:,0,2]+b*(t[:,1,2]-t[:,0,2])+c*(t[:,2,2]-t[:,0,2])
    return float(zz[hit].max()) if hit.any() else None
def hwz(pt):
    s=shapely.line_locate_point(line,shapely.Point(pt))
    return float(np.interp(s,hwss,hw[:,2]))
# Derive the mesh lifts from the actual paved surface, never assume an elevation.
center_s=shapely.line_locate_point(line,shapely.Point(main[0,:2]))
samples=[];reference=[]
for ds in np.arange(-19.,19.01,.5):
    pt=np.array(shapely.line_interpolate_point(line,center_s+ds).coords[0]);z=oldz(pt)
    if z is not None:samples.append(z-hwz(pt));reference.append((float(center_s+ds),z))
assert len(samples)>=3,samples
lift_hw=float(np.median(samples));assert max(samples)-min(samples)<.1,samples
def highway_paved_z(pt):
    s=shapely.line_locate_point(line,shapely.Point(pt))
    return float(np.interp(s,[r[0] for r in reference],[r[1] for r in reference]))
pt=main[0,:2]+u*17;side_lift=oldz(pt)-float(np.interp(17,ms,main[:,2]))
assert 0<=side_lift<.15,side_lift
def surface(pt):
    original=oldz(pt)
    assert original is not None,pt
    station=float((pt-main[0,:2])@u)
    d=shapely.distance(line,shapely.Point(pt));q=float(np.clip((d-hs)/12,0,1));w=1-q*q*(3-2*q)
    side=float(np.interp(station,ms,main[:,2]))+side_lift
    target=(1-w)*side+w*highway_paved_z(pt)
    return max(original,target)+.003
mm.tiles.clear();count=0;max_raise=0
for x in np.arange(math.floor(rb[0]*2)/2,rb[2],.5):
    for y in np.arange(math.floor(rb[1]*2)/2,rb[3],.5):
        cell=shapely.intersection(domain,shapely.box(x,y,x+.5,y+.5))
        if cell.is_empty or cell.area<1e-9:continue
        for poly in shapely.get_parts(cell):
            if not isinstance(poly,shapely.Polygon):continue
            for triangle in shapely.get_parts(shapely.constrained_delaunay_triangles(poly)):
                c=np.array(triangle.exterior.coords)[:3]
                ab2,ac2=c[1]-c[0],c[2]-c[0]
                if ab2[0]*ac2[1]-ab2[1]*ac2[0]<0:c=c[::-1]
                p=[np.r_[xy,surface(xy)] for xy in c]
                normal=np.cross(p[1]-p[0],p[2]-p[0]);normal/=np.linalg.norm(normal)
                tile=mm.tiles[mm.tile_of(p[0][0],p[0][1])]
                ids=[tile.vert(pt,tuple(normal),(pt[0]/4,pt[1]/4)) for pt in p];tile.add_tri(*ids,'Road');count+=1
                max_raise=max(max_raise,max(pt[2]-oldz(pt[:2]) for pt in p))
assert len(mm.tiles)==1
tag=hashlib.sha256(raw+roadfile.read_bytes()).hexdigest()[:12]
dest=DATA/'junction_patches'/('MainabagarJoin_'+tag+'.gmesh');dest.parent.mkdir(exist_ok=True)
assert not dest.exists(),'Join already exists; do not overwrite versioned data'
next(iter(mm.tiles.values())).write(str(dest))
receipt=dict(path=str(dest),name=dest.stem,triangles=count,roads_sha256=hashlib.sha256(roadfile.read_bytes()).hexdigest(),base_tile_sha256=hashlib.sha256(raw).hexdigest(),highway_mesh_lift_m=lift_hw,side_mesh_lift_m=side_lift,highway_lift_samples_m=samples,max_model_surface_raise_m=max_raise,blend_length_m=12,grid_m=.5,basis='Existing model pavement only; no measured elevation claim; island and terrain untouched')
(DATA/'mainabagar_join.json').write_text(json.dumps(receipt,indent=2));(OUT/'mainabagar_join_receipt.json').write_text(json.dumps(receipt,indent=2))
print(json.dumps(receipt,indent=2))
