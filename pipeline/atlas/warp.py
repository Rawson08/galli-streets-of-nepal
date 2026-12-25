# atlas-1: scaled ARAP mesh, determinant barrier, guarded export, offline queries.
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bootstrap
import argparse,json,math,struct,time
import numpy as np
from scipy.spatial import Delaunay,cKDTree
from scipy.sparse import coo_matrix,kron,eye
from scipy.sparse.linalg import factorized
from shapely.geometry import Point,Polygon,LineString
from shapely import contains_xy
from build_corridors import xy,ll,PROJ,UNPROJ
from boundary import boundary_line, outline, densify
ROOT,OUT=bootstrap.ROOT,bootstrap.OUT

class Targets:
    def __init__(self):
        self.cfg=json.loads((ROOT/'zones.json').read_text(encoding='utf8'))
        self.zones=self.cfg['zones'];self.centers=np.array([xy(z['center_ll']) for z in self.zones])
        self.polys={i:Polygon([xy(p) for p in z['polygon_ll']]) for i,z in enumerate(self.zones) if z['shape']=='polygon'}
        c=json.loads((OUT/'corridors_real.json').read_text(encoding='utf8'))
        self.routes={r['id']:np.array([xy(p) for p in r['ll']]) for r in c['routes']}
        self.trees={k:cKDTree(v[::max(1,len(v)//4500)]) for k,v in self.routes.items()}
        rings=outline();self.country=Polygon(max(rings,key=len))
        self.border_tree=cKDTree(np.concatenate([densify(r,1000.) for r in rings]))
    def evaluate(self,p):
        p=np.asarray(p);owner=np.full(len(p),-1,dtype=int)
        def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
        inside=contains_xy(self.country,p[:,0],p[:,1]);border_distance=self.border_tree.query(p)[0]
        outline_band=1.-smooth((border_distance-3000.)/12000.)
        # The fixed silhouette needs area. Give its border transition the area
        # budget, rather than let it silently inflate ALL countryside. Outside
        # Nepal is padding at the uniform boundary metric, not countryside.
        s=np.where(inside,self.cfg['default_scale']+(self.cfg['boundary_scale']-self.cfg['default_scale'])*outline_band,self.cfg['boundary_scale'])
        importance=np.where(inside,1.+699.*(1.-outline_band),1.)
        for k,tree in self.trees.items():
            d=tree.query(p)[0];w=1-smooth((d-self.cfg['corridor_buffer_m'])/self.cfg['corridor_transition_m'])
            v=self.cfg['default_scale']+(self.cfg['corridor_scale'][k]-self.cfg['default_scale'])*w
            s=np.maximum(s,v);importance=np.maximum(importance,1+9*w)
        for i,z in sorted(enumerate(self.zones),key=lambda iz:iz[1]['scale']):
            if z['shape']=='circle':d=np.linalg.norm(p-self.centers[i],axis=1)-z['radius_m']
            else:
                from shapely import points,distance
                poly=self.polys[i];d=np.asarray(distance(points(p),poly));d[contains_xy(poly,p[:,0],p[:,1])]=-1
            w=1-smooth(d/z['transition_m']);v=s+(z['scale']-s)*w
            hit=(v>s)&(w>0);s[hit]=v[hit];owner[hit]=i
            interior=(d<=0)&(s<=z['scale']*1.001)
            importance[interior]=150000
        return s,importance,owner
    def interior(self,i,p):
        z=self.zones[i]
        if z['shape']=='circle':return np.linalg.norm(p-self.centers[i],axis=1)<=z['radius_m']*z['interior_fraction']
        poly=self.polys[i];core=poly.buffer(-min(z['radius_m']*.12,50));return contains_xy(core,p[:,0],p[:,1])

def make_grid(t):
    return make_dyadic_grid(t)

def make_dyadic_grid(t):
    # Dyadic square refinements avoid arbitrarily thin triangles where unrelated
    # city and corridor point grids overlap. All source coordinates share a lattice.
    lo=xy([31,79.7]);hi=xy([26,88.5]);cell=8192.
    xmin=math.floor(min(lo[0],hi[0])/cell)*cell;xmax=math.ceil(max(lo[0],hi[0])/cell)*cell
    ymin=math.floor(min(lo[1],hi[1])/cell)*cell;ymax=math.ceil(max(lo[1],hi[1])/cell)*cell
    corners=set();routecloud=np.concatenate([r[::max(1,len(r)//1000)] for r in t.routes.values()]);rtree=cKDTree(routecloud)
    border_tree=cKDTree(np.concatenate([densify(r,1000) for r in outline()]))
    def visit(x,y,size):
        center=np.array([x+size/2,y+size/2]);want=8192.
        d=float(rtree.query(center)[0])
        if d<9000+size*.71:want=2048.
        if border_tree.query(center)[0]<3000+size*.71:want=min(want,2048.)
        for i,z in enumerate(t.zones):
            dist=np.linalg.norm(center-t.centers[i]);radius=z['radius_m']
            if dist<radius+z['transition_m']+size*.71:want=min(want,512.)
            if dist<radius+size*.71:want=min(want,64. if radius<150 else (128. if z['kind'] in ('site','town','hill') else 256.))
        if size>want:
            half=size/2
            for dx,dy in [(0,0),(half,0),(0,half),(half,half)]:visit(x+dx,y+dy,half)
        else:
            corners.update([(x,y),(x+size,y),(x,y+size),(x+size,y+size)])
    for x in np.arange(xmin,xmax,cell):
        for y in np.arange(ymin,ymax,cell):visit(x,y,cell)
    p=np.array(sorted(corners));dt=Delaunay(p);f=dt.simplices.copy()
    mat=np.transpose(p[f[:,1:]]-p[f[:,0,None]],(0,2,1));neg=np.linalg.det(mat)<0;f[neg]=f[neg][:,[0,2,1]]
    fixed=(np.isclose(p[:,0],xmin)|np.isclose(p[:,0],xmax)|np.isclose(p[:,1],ymin)|np.isclose(p[:,1],ymax))
    # Freeze every triangle touched by densely sampled real country outline.
    # Country strip and outer padding share ONE similarity, preserving the
    # injective disk boundary and making the country silhouette a hard constraint.
    samples=np.concatenate([densify(r,64.) for r in outline()])
    hit=dt.find_simplex(samples)
    if (hit<0).any():raise ValueError('Country outline outside mesh domain')
    fixed[np.unique(dt.simplices[hit])]=True
    print('atlas-1 dyadic mesh',len(p),'vertices',len(f),'triangles',flush=True)
    return p,f,fixed

def jacobians(p,q,f):
    # Columns are edge vectors, preserving south-positive x,z handedness.
    a=np.transpose(p[f[:,1:]]-p[f[:,0,None]],(0,2,1))
    b=np.transpose(q[f[:,1:]]-q[f[:,0,None]],(0,2,1))
    return b@np.linalg.inv(a)

def precision_guard(p,q,f,frozen):
    # Open sub-millimetre slivers enough that Godot float32 vertex storage cannot
    # change their orientation. Corrections are local and bounded, never hidden.
    original=q.copy();fixed=np.zeros(len(q),dtype=bool);fixed[frozen]=True
    for iteration in range(600):
        quant=q.astype('float32').astype('float64');a,b,c=quant[f[:,0]],quant[f[:,1]],quant[f[:,2]]
        cross=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])
        if np.all(cross>0) and np.linalg.det(jacobians(p,q,f)).min()>0:break
        spacing=np.max(np.spacing(np.maximum(np.abs(quant[f]),1).astype('float32')),axis=(1,2)).astype(float)
        perimeter=np.linalg.norm(b-a,axis=1)+np.linalg.norm(c-a,axis=1)
        target=np.maximum(1e-8,6*spacing*perimeter)
        # Repair actual quantized folds only. Moving every positive sliver in
        # the disk can displace unrelated, already valid transition vertices.
        bad=cross<=0
        if not bad.any():break
        triangles=f[bad];aa=q[triangles[:,0]];bb=q[triangles[:,1]];cc=q[triangles[:,2]]
        gradients=np.stack([np.c_[bb[:,1]-cc[:,1],cc[:,0]-bb[:,0]],np.c_[cc[:,1]-aa[:,1],aa[:,0]-cc[:,0]],np.c_[aa[:,1]-bb[:,1],bb[:,0]-aa[:,0]]],axis=1)
        gradients[fixed[triangles]]=0;norm=np.sum(gradients**2,axis=(1,2))
        if (norm==0).any():raise RuntimeError('Precision guard cannot move a frozen triangle')
        delta=(target[bad]-cross[bad])*1.5/norm;changes=gradients*delta[:,None,None]
        accum=np.zeros_like(q);counts=np.bincount(triangles.ravel(),minlength=len(q))
        for axis in [0,1]:accum[:,axis]=np.bincount(triangles.ravel(),weights=changes[:,:,axis].ravel(),minlength=len(q))
        q+=accum/np.maximum(1,counts[:,None]);q[fixed]=original[fixed]
        if np.linalg.norm(q-original,axis=1).max()>.1:raise RuntimeError('Precision corrections exceed 10 cm; refine/re-solve instead')
    if iteration==599:raise RuntimeError('Float32 precision guard did not converge')
    if np.linalg.det(jacobians(p,q,f)).min()<=0:raise RuntimeError('Precision correction introduced a fold')
    return q,{'iterations':iteration,'moved_vertices':int(np.count_nonzero(np.linalg.norm(q-original,axis=1)>0)),'max_displacement_m':float(np.linalg.norm(q-original,axis=1).max())}

def solve(maxiter=600,resume=False,checkpoint=False):
    t=Targets();p,f,fixed=make_grid(t);cent=p[f].mean(axis=1);s,w,owners=t.evaluate(cent)
    # Units km for conditioning; both frames use the same factor, so Jacobians remain dimensionless.
    pkm=p/1000;pinv=np.linalg.inv(np.transpose(pkm[f[:,1:]]-pkm[f[:,0,None]],(0,2,1)))
    # Weighted Dirichlet energy; fine zone triangles retain much higher fidelity than country transitions.
    area=np.abs(np.linalg.det(np.transpose(pkm[f[:,1:]]-pkm[f[:,0,None]],(0,2,1))))*.5
    weights=w*area;weights/=weights.sum()
    # Gradients of barycentric basis at the three vertices.
    grad=np.empty((len(f),3,2));grad[:,1,:]=pinv[:,0,:];grad[:,2,:]=pinv[:,1,:];grad[:,0,:]=-grad[:,1:,:].sum(axis=1)
    boundary_scale=float(t.cfg.get('boundary_scale',.01))
    free=np.flatnonzero(~fixed);q=pkm*boundary_scale;history=[];mu=5.;det_floor=1e-8
    background=(owners<0)&(s<=t.cfg['default_scale']*1.01)
    bm=np.where(w>=100000,100.,np.where(background,30.,mu))
    arap=np.where((w>=100000)&np.isclose(s,1.),25.,1.)
    if checkpoint:
        state=np.load(OUT/'solver_checkpoint.npz',allow_pickle=False)
        if str(state['generator'])!='atlas-1' or not np.array_equal(state['source_xz'],p):raise ValueError('Checkpoint source mesh differs')
        q=state['game_km'].copy();resume=True
    elif resume:
        previous=json.loads((OUT/'warp_mesh.json').read_text(encoding='utf8'))
        if not np.array_equal(np.array(previous['source_xz']),p):raise ValueError('Resume source mesh differs; rebuild cold')
        th=previous['rotation_rad'];rr=np.array([[math.cos(th),-math.sin(th)],[math.sin(th),math.cos(th)]])
        q=(np.array(previous['game_xz'])-previous['offset_xz'])@rr/1000
        q[fixed]=pkm[fixed]*boundary_scale
    # Source-barycentric road sampling gives an exact differentiable road-length
    # objective on the affine mesh; preserve bend vertices while thinning <80 m.
    road_matrices=[];source_dt=Delaunay(p)
    for route in t.routes.values():
        cumulative=np.r_[0,np.cumsum(np.linalg.norm(np.diff(route,axis=0),axis=1))]
        select=[0];last=0.
        for i,d in enumerate(cumulative):
            if d-last>=80:select.append(i);last=d
        if select[-1]!=len(route)-1:select.append(len(route)-1)
        rp=route[select];jj=source_dt.find_simplex(rp);bb=np.einsum('nij,nj->ni',source_dt.transform[jj,:2],rp-source_dt.transform[jj,2]);bb=np.c_[bb,1-bb.sum(axis=1)]
        road_matrices.append(coo_matrix((bb.ravel(),(np.repeat(np.arange(len(rp)),3),source_dt.simplices[jj].ravel())),shape=(len(rp),len(p))).tocsr())
    length_weight=0.
    def road_terms(qq):
        values=[];gradients=[]
        for C in road_matrices:
            gp=C@qq;delta=np.diff(gp,axis=0);length=np.linalg.norm(delta,axis=1);direction=delta/np.maximum(length[:,None],1e-12)
            local=np.zeros_like(gp);local[:-1]-=direction;local[1:]+=direction
            values.append(float(length.sum()));gradients.append(np.asarray(C.T@local))
        return values,gradients
    stiffness=np.einsum('tva,twa->tvw',grad,grad)*weights[:,None,None]*2
    rows=np.broadcast_to(f[:,:,None],(len(f),3,3)).ravel();cols=np.broadcast_to(f[:,None,:],(len(f),3,3)).ravel()
    L=coo_matrix((stiffness.ravel(),(rows,cols)),shape=(len(p),len(p))).tocsc()
    free2=np.array([[2*n,2*n+1] for n in free]).ravel()
    Hbase=kron(L,eye(2),format='csc')
    dofs=np.stack([2*f,2*f+1],axis=2).reshape(len(f),6)
    hrows=np.broadcast_to(dofs[:,:,None],(len(f),6,6)).ravel();hcols=np.broadcast_to(dofs[:,None,:],(len(f),6,6)).ravel()
    B=np.zeros((len(f),4,6));B[:,0,0::2]=grad[:,:,0];B[:,1,0::2]=grad[:,:,1];B[:,2,1::2]=grad[:,:,0];B[:,3,1::2]=grad[:,:,1]
    P=np.array([[1.,0,0,1],[0,-1,1,0]]);Q=np.array([[0.,0,0,1],[0,0,-1,0],[0,-1,0,0],[1,0,0,0]])
    def energy(v,target,record=False):
        qq=q.copy();qq[free]=v.reshape(-1,2)
        J=np.einsum('tva,tvb->tab',qq[f],grad);det=np.linalg.det(J)
        if np.any(det<=det_floor):return math.inf,np.zeros_like(v)
        u=J[:,0,0]+J[:,1,1];vrot=J[:,1,0]-J[:,0,1];norm=np.hypot(u,vrot)
        R=np.zeros_like(J);R[:,0,0]=R[:,1,1]=u/norm;R[:,1,0]=vrot/norm;R[:,0,1]=-vrot/norm
        residual=J-target[:,None,None]*R
        ratio=(det-det_floor)/target**2
        E=np.sum(weights*(arap*np.sum(residual**2,axis=(1,2))+bm*target**2*(ratio-np.log(ratio)-1)))
        cof=np.empty_like(J);cof[:,0,0]=J[:,1,1];cof[:,1,1]=J[:,0,0];cof[:,0,1]=-J[:,1,0];cof[:,1,0]=-J[:,0,1]
        G=weights[:,None,None]*(2*arap[:,None,None]*residual+bm[:,None,None]*(1-target**2/(det-det_floor))[:,None,None]*cof)
        local=np.einsum('tab,tvb->tva',G,grad);full=np.zeros_like(qq)
        for c in range(2):full[:,c]=np.bincount(f.ravel(),weights=local[:,:,c].ravel(),minlength=len(p))
        if length_weight:
            lengths,rg=road_terms(qq)
            for length,gradient in zip(lengths,rg):
                E+=length_weight*(length-10.4)**2;full+=2*length_weight*(length-10.4)*gradient
        return float(E),full[free].ravel()
    # Homotopy helps the solver expand multiple site cores without crossing det=0.
    stages=[1.] if checkpoint else (np.linspace(.2,1.,5) if resume else np.linspace(.05,1.,20))
    for stage,a in enumerate(stages):
        target=s if resume else boundary_scale*(1-a)+s*a
        length_weight=.03*a
        # Sparse-Laplacian preconditioned nonlinear descent. Armijo backtracking tests
        # every triangle before accepting a step; an invalid trial is never exported.
        v=q[free].ravel();E,g=energy(v,target);pairs=[];converged=False;iteration=-1
        for iteration in range(maxiter):
            # Gauss-Newton barrier Hessian: rank-one determinant gradients per
            # triangle prevent a collapsing transition from dictating tiny steps.
            if iteration%5==0:
                qq=q.copy();qq[free]=v.reshape(-1,2)
                j=np.einsum('tva,tvb->tab',qq[f],grad);dd=np.linalg.det(j)
                cof=np.empty_like(j);cof[:,0,0]=j[:,1,1];cof[:,1,1]=j[:,0,0];cof[:,0,1]=-j[:,1,0];cof[:,1,0]=-j[:,0,1]
                flat=j.reshape(-1,4);polar=flat@P.T;nn=np.linalg.norm(polar,axis=1);rr=(polar@P)/nn[:,None]
                dR=(P.T@P)[None,:,:]/nn[:,None,None]-np.einsum('ti,tj->tij',rr,rr)/nn[:,None,None]
                Hj=arap[:,None,None]*(2*np.eye(4)[None,:,:]-2*target[:,None,None]*dR)
                cf=cof.reshape(-1,4);gap=dd-det_floor
                Hj+=(bm*target**2/gap**2)[:,None,None]*np.einsum('ti,tj->tij',cf,cf)
                Hj+=(bm*(1-target**2/gap))[:,None,None]*Q[None,:,:]
                ev,vec=np.linalg.eigh(Hj);ev=np.maximum(ev,1e-5)
                Hj=np.einsum('tik,tk,tjk->tij',vec,ev,vec)
                hh=np.einsum('tai,tab,tbj->tij',B,Hj,B)*weights[:,None,None]
                H=coo_matrix((hh.ravel(),(hrows,hcols)),shape=Hbase.shape).tocsc()
                precondition=factorized(H[free2][:,free2])
                _,roadgrad=road_terms(qq)
                U=np.stack([np.sqrt(2*length_weight)*gg[free].ravel() for gg in roadgrad],axis=1)
                PU=precondition(U);woodbury=np.eye(len(roadgrad))+U.T@PU
            pg=precondition(g);direction=-(pg-PU@np.linalg.solve(woodbury,U.T@pg));dot=float(np.dot(g,direction))
            step=1.
            for backtrack in range(65):
                nv=v+step*direction;ne,ng=energy(nv,target)
                if math.isfinite(ne) and ne<=E+1e-4*step*dot:break
                step*=.5
            if backtrack==64:break
            ds=nv-v;dg=ng-g;curvature=float(np.dot(ds,dg))
            if curvature>1e-16:
                pairs.append((ds,dg,1/curvature));pairs=pairs[-8:]
            improvement=E-ne;v,E,g=nv,ne,ng
            if iteration%100==0:print('atlas-1 solve',stage,iteration,'energy',round(E,8),'step',round(step,7),flush=True)
            if improvement<1e-12 and np.max(np.abs(g))<1e-8:converged=True;break
        candidate=q.copy();candidate[free]=v.reshape(-1,2)
        determinant=np.linalg.det(jacobians(pkm,candidate,f))
        if determinant.min()<=1e-12:raise RuntimeError('Solver returned folded geometry; export refused')
        q=candidate
        np.savez(OUT/'solver_checkpoint.npz',generator=np.array('atlas-1'),source_xz=p,game_km=q,triangles=f)
        history.append({'stage':stage,'fraction':a,'iterations':iteration+1,'energy':E,'min_det':float(determinant.min()),'converged':converged,'message':'sparse-preconditioned guarded descent'})
        print('atlas-1 ARAP stage',stage,'iterations',iteration+1,'min determinant',round(float(determinant.min()),9),flush=True)
    q*=1000
    # Rigid alignment: place Kalanki exactly, rotate Butwal north vector toward current game anchor.
    anchors=json.loads((OUT/'anchors.json').read_text(encoding='utf8'));dt=Delaunay(p)
    def interp(at):
        j=dt.find_simplex(at);b=dt.transform[j,:2]@(at-dt.transform[j,2]);b=np.r_[b,1-b.sum()];return b@q[dt.simplices[j]]
    pa=interp(xy(anchors['Kalanki']['ll']));pb=interp(xy(anchors['Butwal north stub']['ll']))
    old=np.array(anchors['Butwal north stub']['game'])-anchors['Kalanki']['game'];new=pb-pa
    theta=math.atan2(old[1],old[0])-math.atan2(new[1],new[0]);R=np.array([[math.cos(theta),-math.sin(theta)],[math.sin(theta),math.cos(theta)]])
    offset=np.array(anchors['Kalanki']['game'])-R@pa;q=q@R.T+offset
    anchor_face=dt.simplices[dt.find_simplex(xy(anchors['Kalanki']['ll']))]
    q,precision=precision_guard(p,q,f,np.r_[np.flatnonzero(fixed),anchor_face])
    J=jacobians(p,q,f);det=np.linalg.det(J);sing=np.linalg.svd(J,compute_uv=False)
    metadata={'generator':'atlas-1b','projection':'EPSG:32644','axes':'source easting,south=-northing; game x,z metres','method':'scaled ARAP with positive determinant barrier; fixed real-country outline strip and convex outer rectangle share one similarity; projected PSD Newton Hessian; float32 guard','barrier_mu':mu,'determinant_floor':det_floor,'history':history,'rotation_rad':theta,'offset_xz':offset.tolist(),'elevation_formula':'See elevation.py: integrated road grade potential plus unscaled nearby DEM residual; smooth local and far-field blend','min_det':float(det.min()),'boundary_scale':boundary_scale,'outline_similarity':{'uniform_scale':boundary_scale,'rotation_rad':theta,'translation_xz':offset.tolist(),'max_hausdorff_fraction_width':.02,'source_sample_spacing_m':64.},'private_data':'Contains derived private-zone geometry; keep mesh and zones local until privacy review'}
    metadata['precision_guard']=precision;metadata['route_length_objective']={'target_km':10.4,'weight':length_weight,'sampling_m':80,'note':'Final validation measures denser 40 m warped segments and original OSM bends'}
    metadata['resume']=resume;metadata['max_iterations_per_stage']=maxiter
    metadata['core_barrier_mu']=100.;metadata['site_arap_multiplier']=25.;metadata['checkpoint_resume']=checkpoint
    metadata['background_barrier_mu']=30.
    metadata['outline_transition']={'fixed_strip_sample_spacing_m':64.,'border_core_m':3000.,'fade_end_m':15000.,
                                   'interior_background_stiffness':700.,'padding_scale':boundary_scale,
                                   'note':'Border transition absorbs the silhouette area budget; only interior default-country cells target 0.004'}
    data={**metadata,'source_xz':p.tolist(),'game_xz':q.tolist(),'triangles':f.tolist(),'target_scale':s.tolist(),'local_scale':np.sqrt(det).tolist(),'singular_values':sing.tolist()}
    (OUT/'warp_mesh.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf8')
    # Binary: magic 8 bytes, counts uint32 LE, source and game float64 pairs, faces uint32 triples.
    with (OUT/'warp_mesh.bin').open('wb') as fp:
        fp.write(b'ATLAS1\0\0');fp.write(struct.pack('<II',len(p),len(f)));fp.write(np.asarray(p,dtype='<f8').tobytes());fp.write(np.asarray(q,dtype='<f8').tobytes());fp.write(np.asarray(f,dtype='<u4').tobytes())
    (OUT/'solver_stats.json').write_text(json.dumps(metadata,indent=2),encoding='utf8')
    print('atlas-1 mesh exported',len(p),'vertices',len(f),'triangles',flush=True)

class Warp:
    def __init__(self,path=None):
        d=json.loads(Path(path or OUT/'warp_mesh.json').read_text(encoding='utf8'));self.data=d
        self.p=np.array(d['source_xz']);self.q=np.array(d['game_xz']);self.f=np.array(d['triangles']);self.scale=np.array(d['local_scale'])
        self.real=Delaunay(self.p)
        # Match Delaunay's triangle numbering to the exported source numbering.
        lookup={tuple(sorted(v)):i for i,v in enumerate(self.f)};self.real_index=np.array([lookup[tuple(sorted(v))] for v in self.real.simplices])
        # Game triangulation must use the original connectivity, NOT retriangulate the warped vertices.
        from shapely.strtree import STRtree
        self.polygons=np.array([Polygon(self.q[t]) for t in self.f]);self.index=STRtree(self.polygons)
        self.gameinv=np.linalg.inv(np.transpose(self.q[self.f[:,1:]]-self.q[self.f[:,0,None]],(0,2,1)))
    def fwd_many(self,points):
        points=np.asarray(points);j=self.real.find_simplex(points)
        if np.any(j<0):raise ValueError('Atlas query outside supported rectangle')
        b=np.einsum('nij,nj->ni',self.real.transform[j,:2],points-self.real.transform[j,2]);b=np.c_[b,1-b.sum(axis=1)]
        out=np.einsum('ni,nij->nj',b,self.q[self.real.simplices[j]])
        return out,self.scale[self.real_index[j]]
    def fwd(self,lat,lon):
        p,s=self.fwd_many(np.array([xy([lat,lon])]))
        return float(p[0,0]),float(p[0,1]),float(s[0])
    def split_line(self,coords):
        """Split a source polyline at every mesh edge: exact affine bends."""
        if not hasattr(self,'source_edge_tree'):
            from shapely.strtree import STRtree
            edges=np.unique(np.sort(np.concatenate([self.f[:,[0,1]],self.f[:,[1,2]],self.f[:,[2,0]]]),axis=1),axis=0)
            self.source_edges=np.array([LineString(self.p[e]) for e in edges]);self.source_edge_tree=STRtree(self.source_edges)
        coords=np.asarray(coords);result=[coords[0]]
        def ends(g):
            if g.is_empty:return []
            if g.geom_type=='Point':return [np.array(g.coords[0])]
            if g.geom_type=='LineString':return [np.array(g.coords[0]),np.array(g.coords[-1])]
            return [p for child in g.geoms for p in ends(child)]
        for a,b in zip(coords[:-1],coords[1:]):
            v=b-a;norm=float(v@v)
            if norm==0:continue
            line=LineString([a,b]);u=[0.,1.]
            for j in self.source_edge_tree.query(line,predicate='intersects'):
                u.extend(np.clip(float((point-a)@v/norm),0.,1.) for point in ends(line.intersection(self.source_edges[j])))
            uu=np.array(sorted(u));uu=uu[np.r_[True,np.diff(uu)>1e-10]]
            result.extend(a+uu[1:,None]*v)
        return np.array(result)
    def inv(self,x,z):
        p=np.array([x,z]);cand=self.index.query(Point(x,z))
        for i in cand:
            b=self.gameinv[i]@(p-self.q[self.f[i,0]]);weights=np.r_[1-b.sum(),b]
            if weights.min()>=-1e-8:return tuple(ll(weights@self.p[self.f[i]]))
        raise ValueError('Atlas inverse query outside warped domain')
    @staticmethod
    def elevation_scale(s):return max(.001,s*(.8+.2*math.sqrt(s)))
_default=None
def fwd(lat,lon):
    global _default
    if _default is None:_default=Warp()
    return _default.fwd(lat,lon)
def inv(x,z):
    global _default
    if _default is None:_default=Warp()
    return _default.inv(x,z)
def elev(lat,lon):
    # Lazy import keeps horizontal placement independent of vertical bake state.
    from elevation import elev as terrain_elev
    return terrain_elev(lat,lon)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--maxiter',type=int,default=180);ap.add_argument('--resume',action='store_true');ap.add_argument('--checkpoint',action='store_true');a=ap.parse_args();solve(a.maxiter,a.resume,a.checkpoint)
