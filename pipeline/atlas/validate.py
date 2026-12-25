# atlas-1: independent fold, scale, length, query, topology and precision checks.
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bootstrap
import argparse,csv,json,math,time,struct
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import LogNorm
from shapely.geometry import Polygon
from warp import Warp,Targets,jacobians
from build_corridors import xy
from boundary import outline,densify
OUT,REPORT=bootstrap.OUT,bootstrap.REPORT
def outline():
    bounds=json.loads((OUT/'boundaries_real.json').read_text(encoding='utf8'))['data']['features']
    candidates=[b for b in bounds if b['properties'].get('admin_level')=='2' and b.get('geometry')]
    if candidates:
        from shapely.geometry import shape
        geom=max((shape(b['geometry']) for b in candidates),key=lambda g:g.area)
        polys=list(geom.geoms) if geom.geom_type=='MultiPolygon' else [geom]
        return [np.array([xy([la,lo]) for lo,la in p.exterior.coords]) for p in polys]
    # Geofabrik extract clipping polygon is explicitly identified as a fallback.
    path=bootstrap.ROOT/'dl/geofabrik_nepal_20261011/nepal.poly';rings=[];ring=[]
    for line in path.read_text().splitlines()[1:]:
        cols=line.split()
        if len(cols)==2:
            try:lo,la=map(float,cols);ring.append(xy([la,lo]))
            except ValueError:pass
        elif line.strip()=='END' and ring:rings.append(np.array(ring));ring=[]
    return rings
def validate(diagnostic=False):
    w=Warp();t=Targets();p,q,f=w.p,w.q,w.f;J=jacobians(p,q,f);det=np.linalg.det(J);s=np.sqrt(det);sv=np.linalg.svd(J,compute_uv=False)
    edges=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);unique,count=np.unique(edges,axis=0,return_counts=True)
    border=unique[count==1];adj={}
    for a,b in border:adj.setdefault(int(a),[]).append(int(b));adj.setdefault(int(b),[]).append(int(a))
    cycle=[int(border[0,0])];prev=-1;cur=cycle[0]
    while True:
        nxt=next(n for n in adj[cur] if n!=prev)
        if nxt==cycle[0]:break
        cycle.append(nxt);prev,cur=cur,nxt
        if len(cycle)>len(adj)+1:raise AssertionError('Boundary is not a disk')
    boundary=Polygon(q[cycle]);cent=p[f].mean(axis=1);targets,importance,owner=t.evaluate(cent)
    zone_stats=[]
    for i,z in enumerate(t.zones):
        mask=t.interior(i,cent)
        vals=s[mask];directional=sv[mask]
        effective=targets[mask]
        stats={'zone':z['id'],'kind':z['kind'],'target':z['scale'],'effective_target_min':float(effective.min()) if len(vals) else None,'effective_target_max':float(effective.max()) if len(vals) else None,'interior_triangles':int(mask.sum()),'scale_min':float(vals.min()) if len(vals) else None,'scale_max':float(vals.max()) if len(vals) else None,'scale_median':float(np.median(vals)) if len(vals) else None,'directional_min':float(directional.min()) if len(vals) else None,'directional_max':float(directional.max()) if len(vals) else None,'max_relative_effective_scale_error':float(np.max(abs(vals/effective-1))) if len(vals) else None,'pass':bool(len(vals) and np.all(np.abs(vals/effective-1)<=.25))}
        if z.get('private'):stats['zone']='Private zone (coordinate withheld)'
        if z['kind']=='site':
            stats['directional_pass']=bool(len(vals) and np.all(np.abs(directional/z['scale']-1)<=.25))
            stats['pass'] &= stats['directional_pass']
        zone_stats.append(stats)
    rng=np.random.default_rng(1047);idx=rng.choice(len(f),min(600,len(f)),replace=False);b=rng.dirichlet([1,1,1],len(idx));rp=np.einsum('ni,nij->nj',b,p[f[idx]])
    gp,scale=w.fwd_many(rp);errors=[]
    for a,g in zip(rp,gp):errors.append(float(np.linalg.norm(xy(w.inv(*g))-a)))
    floatdet=np.linalg.det(jacobians(p,q.astype('float32').astype('float64'),f))
    q32=q.astype('float32');edge32a=q32[f[:,1]]-q32[f[:,0]];edge32b=q32[f[:,2]]-q32[f[:,0]]
    cross32=edge32a[:,0]*edge32b[:,1]-edge32a[:,1]*edge32b[:,0]
    raw=(OUT/'warp_mesh.bin').read_bytes();nv,nt=struct.unpack_from('<II',raw,8)
    binary_pass=raw[:8]==b'ATLAS1\0\0' and len(raw)==16+32*nv+12*nt and nv==len(p) and nt==len(f)
    binary_pass &= np.array_equal(np.frombuffer(raw,dtype='<f8',count=2*nv,offset=16).reshape(-1,2),p)
    binary_pass &= np.array_equal(np.frombuffer(raw,dtype='<f8',count=2*nv,offset=16+16*nv).reshape(-1,2),q)
    binary_pass &= np.array_equal(np.frombuffer(raw,dtype='<u4',count=3*nt,offset=16+32*nv).reshape(-1,3),f)
    anchors=json.loads((OUT/'anchors.json').read_text(encoding='utf8'));kal=anchors['Kalanki'];anchor_error=math.dist(w.fwd(*kal['ll'])[:2],kal['game'])
    c=json.loads((OUT/'corridors.json').read_text(encoding='utf8')) if (OUT/'corridors.json').exists() else None
    lengths={r['id']:{'real_km':r['real_m']/1000,'game_km':r['game_m']/1000,'pass':9000<=r['game_m']<=12000} for r in c['routes']} if c else {}
    shared=False
    if c:
        mug=[next(a for a in r['waypoints'] if a['name']=='Mugling') for r in c['routes']];shared=all(mug[0][k]==mug[1][k] for k in ['osm_node','x','z'])
        prefix=c['shared_nodes']-1
        point_count=c['routes'][0]['segments'][prefix-1]['point_range'][1]+1
        shared &= c['routes'][0]['points_xzy'][:point_count]==c['routes'][1]['points_xzy'][:point_count]
        shared &= c['routes'][0]['segments'][:prefix]==c['routes'][1]['segments'][:prefix]
        route_ends=[r['waypoints'][-1] for r in c['routes']]
        distinct_ends=route_ends[0]['osm_node']!=route_ends[1]['osm_node'] and math.dist([route_ends[0]['x'],route_ends[0]['z']],[route_ends[1]['x'],route_ends[1]['z']])>1
        with (REPORT/'waypoint_distances.csv').open('w',newline='',encoding='utf8') as fp:
            writer=csv.writer(fp);writer.writerow(['atlas-1 route','waypoint','real cumulative km','game cumulative km','real leg km','game leg km','x','z','local scale','OSM hint snap m'])
            for r in c['routes']:
                a=b=0
                for wp in r['waypoints']:
                    aa,bb=wp['real_cumulative_m']/1000,wp['game_cumulative_m']/1000
                    writer.writerow([r['id'],wp['name'],round(aa,4),round(bb,4),round(aa-a,4),round(bb-b,4),round(wp['x'],3),round(wp['z'],3),round(wp['local_scale'],5),round(wp['hint_snap_m'],1)]);a,b=aa,bb
    from boundary import outline as real_outline
    country_rings=real_outline();country=Polygon(max(country_rings,key=len))
    from shapely import contains_xy
    country_mask=contains_xy(country,cent[:,0],cent[:,1]);rest=country_mask&(owner<0)&(targets<t.cfg['default_scale']*1.01)
    va=p[f[:,1]]-p[f[:,0]];vb=p[f[:,2]]-p[f[:,0]]
    source_area=np.abs(va[:,0]*vb[:,1]-va[:,1]*vb[:,0])*.5
    order=np.argsort(s[rest]);values=s[rest][order];areas=source_area[rest][order];cumulative=np.cumsum(areas)/areas.sum()
    quantiles=[float(values[min(np.searchsorted(cumulative,k),len(values)-1)]) for k in [.1,.5,.9]]
    coverage=float(areas.sum()/source_area[country_mask].sum());area25=float(source_area[rest&(abs(s/t.cfg['default_scale']-1)<=.25)].sum()/areas.sum())
    area50=float(source_area[rest&(abs(s/t.cfg['default_scale']-1)<=.5)].sum()/areas.sum())
    # Countryside is a soft target, separate from strict zone-core acceptance.
    # Keep a geographic coverage gate so a small hand-selected mask cannot pass.
    background={'target':t.cfg['default_scale'],'triangles':int(rest.sum()),'source_area_km2':float(areas.sum()/1e6),
                'coverage_country_fraction':coverage,'scale_p10':float(np.quantile(s[rest],.1)),
                'scale_median':float(np.median(s[rest])),'scale_p90':float(np.quantile(s[rest],.9)),
                'area_weighted_p10_median_p90':quantiles,'area_fraction_within_25_percent':area25,'area_fraction_within_50_percent':area50,
                'gate':'coverage >=60% of Nepal; area median within25%; >=90% eligible area within50% of0.004',
                'pass':bool(coverage>=.6 and abs(quantiles[1]/t.cfg['default_scale']-1)<=.25 and area50>=.9)}
    convex=abs(boundary.convex_hull.area-boundary.area)<1e-5*boundary.area
    stats={'generator':'atlas-1','triangles':len(f),'vertices':len(p),'flipped_triangles':int((det<=0).sum()),'jacobian_min':float(det.min()),'jacobian_max':float(det.max()),'float32_game_flipped_triangles':int((floatdet<=0).sum()),'float32_game_min_det':float(floatdet.min()),'manifold_edges':bool(count.max()<=2),'boundary_simple':bool(boundary.is_valid and boundary.exterior.is_simple),'boundary_convex':bool(convex),'euler_characteristic':int(len(p)-len(unique)+len(f)),'boundary_vertices':len(cycle),'inverse_roundtrip_max_m':max(errors),'zone_interiors':zone_stats,'background_country_scale':background,'corridors':lengths,'shared_mugling_and_prefix':bool(shared),'local_scale_definition':'sqrt(det J); singular values reported separately to expose anisotropy','global_injectivity_argument':'Continuous affine triangulated disk, all det>0, one simple convex fixed boundary => homeomorphism; no triangle overlap','scale_targets_all_pass':all(z['pass'] for z in zone_stats)}
    stats['pass']=bool(det.min()>0 and floatdet.min()>0 and stats['manifold_edges'] and stats['boundary_simple'] and convex and stats['euler_characteristic']==1 and max(errors)<.01 and stats['scale_targets_all_pass'] and len(lengths)==2 and all(a['pass'] for a in lengths.values()) and shared)
    stats['binary_roundtrip_pass']=bool(binary_pass);stats['kalanki_anchor_error_m']=anchor_error
    stats['float32_arithmetic_nonpositive_cross_products']=int((cross32<=0).sum())
    stats['float32_arithmetic_min_cross_m2']=float(cross32.min())
    stats['pass'] &= bool(np.all(cross32>0))
    boundary32=Polygon(q32[cycle]);stats['float32_boundary_simple']=bool(boundary32.is_valid and boundary32.exterior.is_simple)
    stats['pass'] &= stats['float32_boundary_simple']
    stats['distinct_butwal_stubs']=bool(c and distinct_ends)
    stats['pass'] &= bool(binary_pass and anchor_error<1e-6 and c and distinct_ends)
    from shapely.geometry import LineString,MultiLineString
    rings_dense=[w.split_line(r) for r in country_rings]
    rotation=w.data['rotation_rad'];R=np.array([[math.cos(rotation),-math.sin(rotation)],[math.sin(rotation),math.cos(rotation)]])
    reference=[r@R.T*w.data['boundary_scale']+w.data['offset_xz'] for r in rings_dense]
    warped_dense=[w.fwd_many(r)[0] for r in rings_dense]
    real_lines=MultiLineString([LineString(r) for r in reference]);game_lines=MultiLineString([LineString(r) for r in warped_dense])
    # Matching split vertices bound the CONTINUOUS Hausdorff deviation: both
    # curves are linear between each pair, so difference peaks at an endpoint.
    deviation_bound=float(max(np.linalg.norm(a-b,axis=1).max() for a,b in zip(reference,warped_dense)))
    from shapely.strtree import STRtree
    from shapely import points
    def directed_vertices_to_segments(a,b):
        lines=[LineString([u,v]) for r in b for u,v in zip(r[:-1],r[1:]) if np.any(u!=v)]
        _,dist=STRtree(lines).query_nearest(points(np.concatenate(a)),return_distance=True)
        return float(dist.max())
    deviation=max(directed_vertices_to_segments(reference,warped_dense),directed_vertices_to_segments(warped_dense,reference))
    map_width=float(np.ptp(np.concatenate(reference)[:,0]))
    stats['outline_constraint']={'hausdorff_m':deviation,'map_width_m':map_width,'deviation_fraction_width':deviation/map_width,
                                 'continuous_hausdorff_upper_bound_m':deviation_bound,
                                 'limit_fraction_width':.02,'sampling':'all original outline vertices plus every source mesh-edge intersection',
                                 'pass':bool(deviation_bound<.02*map_width),
                                 'similarity':w.data['outline_similarity']}
    stats['pass'] &= stats['outline_constraint']['pass']
    stats['outline_constraint']['float32_continuous_upper_bound_m']=deviation_bound+float(np.linalg.norm(q-q32.astype(float),axis=1).max())
    stats['pass'] &= stats['outline_constraint']['float32_continuous_upper_bound_m']<.02*map_width
    fig,ax=plt.subplots(figsize=(15,8))
    for i,(ref,warped_ring) in enumerate(zip(reference,warped_dense)):
        ax.plot(ref[:,0]/1000,ref[:,1]/1000,color='#203b69',lw=2.5,label='Uniformly scaled real Nepal' if i==0 else None)
        ax.plot(warped_ring[:,0]/1000,warped_ring[:,1]/1000,color='#e88734',ls='--',lw=1.1,label='Warped country outline' if i==0 else None)
    for r in c['routes']:
        gp=np.array(r['points_xzy']);ax.plot(gp[:,0]/1000,gp[:,1]/1000,color=r['color'],lw=.8,alpha=.7)
    ax.set_title(f'Galli: Streets of Nepal · outline Hausdorff deviation {deviation:.6g} m ({100*deviation/map_width:.6g}% of width)')
    ax.set_aspect('equal');ax.invert_yaxis();ax.set_xlabel('Game x (km)');ax.set_ylabel('Game z (km)');ax.grid(alpha=.15);ax.legend();fig.tight_layout()
    fig.savefig(REPORT/'outline_overlay.png',dpi=170);plt.close(fig)
    from vertical_checks import check as check_vertical
    try:
        stats['vertical']=check_vertical(diagnostic)
    except AssertionError as exc:
        stats['vertical']={'model_pass':False,'failure':str(exc),'source_clearance_acceptance':False}
        if not diagnostic:raise
    stats['pass'] &= stats['vertical']['model_pass']
    stats['geometry_model_pass']=stats['pass']
    stats['pass'] &= background['pass']
    stats['owner_requirements_fully_verified']=False
    stats['unresolved_source_requirements']='Actual road/deck heights, bridge clearances and tunnel/cutting survey data; cities/roads exact-rise conflict'
    (REPORT/'validation.json').write_text(json.dumps(stats,indent=2),encoding='utf8')
    # Display country only; padded mesh boundary stays out of the plots.
    rings=country_rings;allp=np.concatenate(rings);realbox=[allp.min(axis=0),allp.max(axis=0)];warped=[w.fwd_many(r)[0] for r in rings]
    colors={'site':'#e6a223','city':'#3998d4','town':'#a74dd0','hill':'#4caa65'}
    fig,axs=plt.subplots(1,2,figsize=(16,7))
    from matplotlib.patches import Patch
    for ax,ww,title in zip(axs,[False,True],['Real Nepal (UTM kilometres)','Warped Nepal (game kilometres)']):
        for r in (warped if ww else rings):ax.plot(r[:,0]/1000,r[:,1]/1000,color='#243542',lw=1)
        for i,z in enumerate(t.zones):
            if z.get('private'):continue
            if i in t.polys:ring=np.array(t.polys[i].exterior.coords)
            else:
                theta=np.linspace(0,2*math.pi,80);ring=t.centers[i]+np.c_[np.cos(theta),np.sin(theta)]*z['radius_m']
            if ww:ring=w.fwd_many(ring)[0]
            ax.fill(ring[:,0]/1000,ring[:,1]/1000,color=colors[z['kind']],alpha=.6)
        ax.set_title('atlas-1 · '+title);ax.set_aspect('equal');ax.invert_yaxis();ax.grid(alpha=.15)
    axs[0].legend(handles=[Patch(facecolor=color,label=kind.title()) for kind,color in colors.items()],loc='lower left')
    fig.tight_layout();fig.savefig(REPORT/'nepal_real_vs_warped.png',dpi=160,metadata={'Software':'atlas-1'});plt.close(fig)
    display_scale=s.copy()
    # Mask the whole public Butwal city box, not a patch centred on a private place whose shape
    # would itself reveal the private center. Numeric validation remains complete.
    bi=next(i for i,z in enumerate(t.zones) if z['id']=='Butwal')
    private_mask=np.all(np.abs(cent-t.centers[bi])<5000,axis=1);display_scale[private_mask]=.1
    fig,ax=plt.subplots(figsize=(13,8));coll=PolyCollection(p[f]/1000,array=display_scale,cmap='turbo',norm=LogNorm(.001,1),edgecolors='none');ax.add_collection(coll)
    ax.set_xlim(realbox[0][0]/1000,realbox[1][0]/1000);ax.set_ylim(realbox[1][1]/1000,realbox[0][1]/1000)
    for ring in rings:ax.plot(ring[:,0]/1000,ring[:,1]/1000,color='black',lw=.8)
    ax.set_aspect('equal');ax.set_title('atlas-1 · local scale sqrt(det J) · public Butwal box masked for privacy');fig.colorbar(coll,ax=ax,label='local scale');fig.tight_layout();fig.savefig(REPORT/'local_scale_heatmap.png',dpi=160,metadata={'Software':'atlas-1'});plt.close(fig)
    if c:
        fig,axs=plt.subplots(1,2,figsize=(18,9))
        seen=set()
        for r in c['routes']:
            real=json.loads((OUT/'corridors_real.json').read_text(encoding='utf8'))['routes'];rr=next(a for a in real if a['id']==r['id']);rp=np.array([xy(a) for a in rr['ll']])/1000;gp=np.array(r['points_xzy'])[:,:2]/1000
            axs[0].plot(rp[:,0],rp[:,1],color=r['color'],lw=2,label=r['id']);axs[1].plot(gp[:,0],gp[:,1],color=r['color'],lw=2,label=f"{r['id']}: {r['game_m']/1000:.2f} km")
            for j,wp in enumerate(r['waypoints']):
                if wp['name'] in seen:continue
                seen.add(wp['name'])
                for ax,pt in [(axs[0],xy(wp['lat_lon'])/1000),(axs[1],np.array([wp['x'],wp['z']])/1000)]:
                    offset=(10,-4) if wp['name']=='Butwal north stub' else ((10,8) if wp['name']=='Butwal east stub' else ((-64,-4) if wp['name']=='Benighat' else ((8,10) if wp['name']=='Malekhu' else (4,6 if j%2 else -11))))
                    ax.plot(*pt,'o',color=r['color'],ms=3);ax.annotate(wp['name'],pt,xytext=offset,textcoords='offset points',fontsize=7,color=r['color'])
        for ax,title in zip(axs,['Real OSM corridors (km)','Warped corridors (km)']):ax.invert_yaxis();ax.set_aspect('equal');ax.margins(.13);ax.grid(alpha=.15);ax.set_title('atlas-1 · '+title);ax.legend()
        fig.tight_layout();fig.savefig(REPORT/'corridors_waypoints.png',dpi=170,metadata={'Software':'atlas-1'});plt.close(fig)
    print('atlas-1 validation',json.dumps({k:stats[k] for k in ['pass','flipped_triangles','jacobian_min','inverse_roundtrip_max_m','scale_targets_all_pass','corridors']}),flush=True)
    failing=[z['zone'] for z in zone_stats if not z['pass']];print('atlas-1 failing zone names only:',failing,flush=True)
    if not diagnostic:assert stats['pass'],'Atlas validation failed; inspect validation.json, never ship failed mesh'
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--diagnostic',action='store_true');a=ap.parse_args();validate(a.diagnostic)
