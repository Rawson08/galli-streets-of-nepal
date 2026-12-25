"""Galli: Streets of Nepal, browser version: turn the generated city data into small streamable tiles.
usage: python export_world.py <repo> <build folder> <out folder> [area in tiles: x0,x1,z0,z1, default -4,4,-4,4; both ends must be a multiple of 1 tile]
Frame: x = east, y = up, z = south, metres, origin at Traffic Chowk."""
import sys,os,json,struct,math,gzip,glob,collections,time
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from PIL import Image
R,B,O=sys.argv[1:4];TX0,TX1,TZ0,TZ1=[int(v) for v in (sys.argv[4] if len(sys.argv)>4 else '-4,4,-4,4').split(',')]
D=R+'/Data/';T=128.0;E0,N0,Z0=-232.25,-21.89,170.0
t0=time.time();log=lambda *a:print(f'{time.time()-t0:5.1f}s',*a,flush=True)
os.makedirs(O+'/t',exist_ok=True)
s2l=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
l2s=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-9,None)**(1/2.4)-.055)
# ---------- surface textures: one array texture, neutral (mean = mid), colour comes from the vertices
LAY=['painted_plaster_wall','concrete_floor_worn_001','asphalt_04','asphalt_pit_lane','gravel_road','concrete_pavers','sparse_grass','red_bricks_04','running_bond_brick','corrugated_iron','ganges_river_pebbles','ceramic_tiled_band','dry_ground_01','sandy_gravel','forest_floor']
PB=json.load(open(D+'pbr/index.json'));MEAN={};size=[];S=512
for i,n in enumerate(LAY):
    im=np.asarray(Image.open(D+f'pbr/{n}/alb.png').convert('RGB').resize((S,S),Image.LANCZOS),np.float32)/255;l=s2l(im);MEAN[n]=l.mean((0,1));size.append(PB[n]['size_m'])
def slot(tex,tint):return LAY.index(tex),l2s(np.clip(MEAN[tex]*np.array(tint),0,1))
c1='concrete_floor_worn_001';pl='painted_plaster_wall'
M={'Road':slot('asphalt_04',(.22,.22,.225)),'RoadMinor':slot('asphalt_pit_lane',(.78,.86,.98)),'Track':slot('gravel_road',(.8,.79,.76)),'RiverBed':slot('ganges_river_pebbles',(.62,.62,.6)),'Footpath':slot('concrete_pavers',(.95,)*3),
 'BridgeSide':slot(c1,(.6,.58,.55)),'Wall_OldBrick':slot('red_bricks_04',(.8,.78,.76)),'Wall_Bazaar':slot(pl,(.33,.38,.44)),'Roof':slot(c1,(.4,.39,.37)),'Kerb':slot(c1,(.62,)*3),'ConcretePale':slot(c1,(.78,.77,.72)),'IslandGrass':slot('sparse_grass',(.60,.70,.46)),
 'RoofTin':slot('corrugated_iron',(.55,.56,.58)),'Brick':slot('red_bricks_04',(1.15,1.05,1)),'BrickRunning':slot('running_bond_brick',(1,1,1)),'Slab':slot(c1,(.6,.58,.55)),'AwningTin':slot('corrugated_iron',(.6,.6,.62)),
 'Terrain':slot('sparse_grass',(.5,.82,.36))}
M['BridgeDeck']=M['Road'];M['RoadPatch']=slot('asphalt_04',(.17,.17,.175));M['RoadDust']=slot('gravel_road',(.62,.60,.56))
for k,v in {'MetalDark':(.04,.04,.045),'MetalGrey':(.3,.31,.32),'Bronze':(.3,.2,.1),'StoneDark':(.16,.15,.14),'StatueGrey':(.36,.4,.44),'KerbYellow':(.85,.65,.05),'LampHead':(.9,.9,.85),'BandRed':(.55,.05,.04),'BandWhite':(.85,.85,.82),'BandBlue':(.04,.08,.3),'AdBox':(.75,.75,.7),'PoliceBlue':(.12,.3,.62),'SignWhite':(.9,.9,.9),'BenchBrown':(.25,.12,.05),'SeatTeal':(.05,.4,.4),'ConeOrange':(.95,.25,.02),'GateGreen':(.04,.3,.1),'MapPanel':(.8,.82,.7),'SolarPanel':(.03,.05,.1),'PedestalOchre':(.78,.55,.16),'Garland':(1,.45,.05),
 'Rail':(.04,.04,.045),'SignBoard':(.08,.08,.09),'Tank':(.02,.02,.025),'Cable':(.02,.02,.02),'CrateYellow':(.8,.55,.05),'CrateGreen':(.05,.35,.1),'CrateRed':(.6,.06,.04),'CrateBlue':(.05,.15,.5),'Sack':(.6,.5,.33),'AwningBlue':(.05,.2,.55),'AwningRed':(.6,.07,.05),'AwningGreen':(.06,.35,.14),'SignFrame':(.1,.1,.1),
 'MarkWhite':(.8,.8,.78),'MarkYellow':(.8,.55,.06),'MarkBlack':(.03,.03,.03),'SignBlue':(.03,.12,.5),'SignRed':(.6,.04,.04),'Pole':(.35,.35,.36),'SignLakshmi':(.6,.1,.1)}.items():M[k]=(1,l2s(np.array(v)*.9))
for i,c in enumerate([(.95,.79,.3),(.95,.55,.61),(.5,.72,.9),(.56,.83,.69),(.96,.66,.42),(.96,.95,.92)]):M[f'Wall_Pastel{i}']=slot(pl,[.9*v for v in c])
for k in('MarkWhite','MarkYellow','MarkBlack'):M[k]=(17,M[k][1])
hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
for k,f in {'Road':1.5,'RoadMinor':.95,'RoadPatch':1.45,'Terrain':1.3,'IslandGrass':1.2,'BridgeDeck':1}.items():M[k]=(M[k][0],l2s(np.clip(s2l(M[k][1])*f,0,1)))   # lighter than the Unreal version: no bounce light here
missing=collections.Counter()
def mat(n):
    if n in M:return M[n]
    k,_,h=n.partition('_')
    try:
        if k=='Wall':r=slot(pl,.92*hx(h))
        elif k in('ACP','Trim'):r=slot(pl,.8*hx(h))
        elif k=='Shutter':r=slot('corrugated_iron',.8*hx(h))
        else:raise ValueError
    except ValueError:missing[n]+=1;r=slot(c1,(.5,.5,.5))
    M[n]=r;return r
# ---------- readers
def gmesh(p):
    b=open(p,'rb').read();_,nv,nt,ns=struct.unpack_from('<IIII',b,4);piv=struct.unpack_from('<ddd',b,20);at=44;s=[]
    for _ in range(ns):n=struct.unpack_from('<H',b,at)[0];at+=2;s.append(b[at:at+n].decode());at+=n
    v=np.frombuffer(b,np.dtype([('p','<f4',3),('n','<f4',3),('uv','<f4',2),('c','u1',4)]),nv,at);at+=nv*36
    tri=np.frombuffer(b,'<u4',nt*3,at).reshape(-1,3);at+=nt*12;mi=np.frombuffer(b,'<u2',nt,at)
    P=v['p'].astype('f8')+piv;P=np.stack([P[:,1]/100-E0,P[:,2]/100-Z0,-(P[:,0]/100-N0)],1);N=np.stack([v['n'][:,1],v['n'][:,2],-v['n'][:,0]],1)
    return P,N,v['uv'],tri,mi,s
def glb(p):
    b=open(p,'rb').read();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);bn=28+n
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        return np.frombuffer(b,{5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']],a['count']*k,bn+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    return j,acc
def cut_long(P,*A,L=60.):   # tiles store positions within +-163 m of their centre, so nothing may be longer than this
    out=[]
    while len(P):
        e=np.linalg.norm(P[:,[1,2,0]]-P,axis=2);k=e.argmax(1);big=e.max(1)>L;out.append([P[~big]]+[a[~big] for a in A]);P,A,k=P[big],[a[big] for a in A],k[big]
        if not len(P):break
        r=np.arange(len(P));i,j,o=k,(k+1)%3,(k+2)%3;new=[]
        for a in[P]+list(A):
            if a.ndim<3:new.append(np.concatenate([a,a]));continue
            m=(a[r,i]+a[r,j])/2;new.append(np.concatenate([np.stack([a[r,i],m,a[r,o]],1),np.stack([m,a[r,j],a[r,o]],1)]))
        P,A=new[0],new[1:]
    return [np.concatenate(x) for x in zip(*out)]
class Soup(list):   # triangle batches: P(n,3,3) N(n,3,3) UV(n,3,2) col(n,3) layer(n)
    def put(s,P,N,UV,col,lay):
        if len(P):s.append(tuple(cut_long(P.astype('f4'),N.astype('f4'),UV.astype('f4'),np.broadcast_to(col,(len(P),3)).astype('f4'),np.broadcast_to(lay,len(P)).astype('i4'))))
    def cat(s):return [np.concatenate(x) for x in zip(*s)] if s else None
ground,build,detail,signs,cable=Soup(),Soup(),Soup(),Soup(),Soup()
X0,X1,Z0_,Z1=TX0*T,TX1*T,TZ0*T,TZ1*T;nx,nz=round(X1-X0),round(Z1-Z0_);ZX=np.array([Z0_,X0]);NZX=np.array([nz,nx]);XZ=np.array([X0,Z0_])
within=lambda x,z,m=0:(x>X0-m)&(x<X1+m)&(z>Z0_-m)&(z<Z1+m);inbox=lambda P,m=0:within(P[...,0],P[...,2],m);core=lambda x,z:np.maximum(np.abs(x),np.abs(z))<542;age=lambda x,z:0 if core(x,z) else 1 if -1054<x<1054 and -1310<z<1054 else 2   # houses of the first square come first, then those of the second map, then what was added in the west: each keeps its number and so its looks. core: the first square; its houses keep their number, so that they keep their looks
GROUND={'Road','RoadMinor','Track','Footpath','BridgeDeck','IslandGrass','RiverBed','RoadPatch','RoadDust','Kerb','MarkWhite','MarkYellow','MarkBlack'}
soilP=[];walkP,deckP,paleP,barP=[],[],[],[]   # surfaces to stand on; bridge decks; their raised footways; long thin bars (railings)
def thin(Q):   # shortest height of each triangle
    e=np.linalg.norm(Q[:,[1,2,0]]-Q,axis=2);return np.linalg.norm(np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]),axis=1)/np.maximum(e.max(1),1e-6),e.max(1)
def take(paths,dst,lift=0):
    for p in paths:
        P,N,uv,tri,mi,s=gmesh(p);c=P[tri].mean(1);k=inbox(c);
        if not k.any():continue
        for i,nm in enumerate(s):
            q=k&(mi==i)
            if not q.any():continue
            t=tri[q]
            if nm not in GROUND and dst is None:
                for x_,z_,r_,y_ in OPEN:t=t[~((np.hypot(P[t].mean(1)[:,0]-x_,P[t].mean(1)[:,2]-z_)<r_)&(P[t].mean(1)[:,1]>y_)&(P[t].mean(1)[:,1]<y_+2))]
                if not len(t):continue
            if nm=='Water':water.append(P[t]);continue
            if nm=='SignAtlas':signs.put(P[t],N[t],uv[t]*[1,.5],(1,1,1),0);continue
            if BASE[0] is not None and nm in('MarkYellow','MarkBlack','MarkWhite'):
                h_=floating(P[t]);HANG.append(P[t][h_].mean(1));t=t[~h_]
                if not len(t):continue
            elif BASE[0] is None:UPS.append(P[t])
            l,col=mat(nm);d=dst if dst is not None else(ground if nm in GROUND else build)
            if nm=='BridgeDeck':deckP.append(P[t])
            elif nm=='IslandGrass':soilP.append(P[t])
            elif d is ground:walkP.append(P[t])
            elif d is not cable:
                Q=P[t];w_,l_=thin(Q);upf=np.abs(np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0])[:,1])>.95*w_*l_
                if nm=='ConcretePale':paleP.append(Q[upf&(w_>.6)])
                barP.append(Q[upf&(w_<.36)&(l_>1.7)])
            A=P[t].copy();A[...,1]+=lift*(3 if nm.startswith('Mark') else 1);d.put(A,N[t],uv[t],col,l)
OPEN=[(-519,-21.2,2.4,10.16)]   # railings left out where a street joins a bridge from the side (x, z, metres round it, above this height)
water=[];UPS=[];HANG=[];BASE=[None]
def base():   # everything that lies flat, sorted into squares of 2 m, to see what is under the paint
    Q=np.concatenate(UPS);n=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);Q=Q[np.abs(n[:,1])>.7*np.linalg.norm(n,axis=1)+1e-12];G=collections.defaultdict(list);a=np.floor(Q[...,[0,2]].min(1)/2).astype(int);b=np.floor(Q[...,[0,2]].max(1)/2).astype(int)
    for i in range(len(Q)):
        for u in range(a[i,0],b[i,0]+1):
            for w in range(a[i,1],b[i,1]+1):G[u,w].append(i)
    BASE[0]=(Q,{k:np.array(v) for k,v in G.items()})
def floating(T):   # paint of a kerb that is not there: it hangs more than 8 cm above the highest thing under it (the rings round the crossings run on over the mouths of the roads)
    Q,G=BASE[0];o=np.zeros(len(T),bool)
    for i,c in enumerate(T.mean(1)):
        g=G.get((int(np.floor(c[0]/2)),int(np.floor(c[2]/2))))
        if g is None:continue
        A,B_,C=Q[g,0],Q[g,1],Q[g,2];d=(B_[:,2]-C[:,2])*(A[:,0]-C[:,0])+(C[:,0]-B_[:,0])*(A[:,2]-C[:,2]);d=np.where(np.abs(d)<1e-9,1e-9,d);u=((B_[:,2]-C[:,2])*(c[0]-C[:,0])+(C[:,0]-B_[:,0])*(c[2]-C[:,2]))/d;v=((C[:,2]-A[:,2])*(c[0]-C[:,0])+(A[:,0]-C[:,0])*(c[2]-C[:,2]))/d
        k=(u>-.02)&(v>-.02)&(u+v<1.02);y=(u*A[:,1]+v*B_[:,1]+(1-u-v)*C[:,1])[k];y=y[y<c[1]+.05]
        if len(y):o[i]=.08<c[1]-y.max()<.8
    return o
take(sorted(glob.glob(D+'gmesh/*.gmesh')),None);base();take(sorted(glob.glob(D+'markings/tiles/*.gmesh')),None,.008);
BASE[0]=None;hg=np.concatenate(HANG);cl={}
for q in hg:cl.setdefault((round(q[0]/40),round(q[2]/40)),[]).append(q)
log('paint hanging in the air left out',len(hg),[(int(np.mean([q[0] for q in v])),int(np.mean([q[2] for q in v])),len(v)) for v in sorted(cl.values(),key=len,reverse=True)][:60])
lines_=[]
for p in sorted(glob.glob(D+'clutter/gmesh/W_*.gmesh')):
    P,N,uv,tri,mi,s=gmesh(p);c=P[tri].mean(1)
    if not inbox(c).any():continue
    e=np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]);d=np.linalg.norm(P[e[:,0]]-P[e[:,1]],axis=1);k=d<.13;_,lb=connected_components(coo_matrix((np.ones(k.sum()),(e[k,0],e[k,1])),(len(P),)*2),directed=False);nc=lb.max()+1;ct=np.bincount(lb,minlength=nc)
    mid_=np.stack([np.bincount(lb,P[:,a],nc)/ct for a in range(3)],1);sg=np.unique(np.sort(lb[e[~k]],1),axis=0);sg=sg[sg[:,0]!=sg[:,1]];q=np.stack([mid_[sg[:,0]],mid_[sg[:,1]]],1);l_=np.linalg.norm(q[:,0]-q[:,1],axis=1);lines_.append(q[inbox(q.mean(1))&(l_<60)&(l_>.05)])
lines_=np.concatenate(lines_);print('cable lines',len(lines_),'longest',np.linalg.norm(lines_[:,0]-lines_[:,1],axis=1).max().round(1))
log('meshes',[sum(len(x[0]) for x in s) for s in(ground,build,detail,signs,cable)])
nshell=len(build)   # houses are not drawn here: src/facades.js builds them from the records written below
# ---------- terrain: right-triangulated, 2 m base, fine where it matters, cut away under roads
hm=np.memmap(D+'butwal_height.r16','<u2','r',shape=(8383,9653))   # [east+5432, north+5372]
def Z(e,n):   # local x,z grids -> height (bilinear)
    a=np.clip(e+E0+5432,0,8381.99);b=np.clip(n+N0+5372,0,9651.99);i=a.astype(int);k=b.astype(int);f=a-i;g=b-k;h=lambda x,y:hm[x,y].astype('f8')
    q=(h(i,k)*(1-f)+h(i+1,k)*f)*(1-g)+(h(i,k+1)*(1-f)+h(i+1,k+1)*f)*g;return (q-32768)/128*1.8890390563904307+611.26096964261524-Z0
X,Zs=np.meshgrid(np.arange(nx+1)+X0,np.arange(nz+1)+Z0_,indexing='xy')
RD=json.load(open(D+'road_centrelines.json'))['parts'];RL=[(r['cls'],r['w'],np.stack([np.array(r['p']).reshape(-1,3)[:,0]-E0,-(np.array(r['p']).reshape(-1,3)[:,1]-N0)],1)) for r in RD]
def along(p,step=1.):
    d=np.r_[0,np.hypot(*np.diff(p,axis=0).T).cumsum()];q=np.arange(0,d[-1]+1e-6,step);q=np.stack([np.interp(q,d,p[:,0]),np.interp(q,d,p[:,1])],1);return q,np.arange(len(q))*step
# where a small lane meets the end of a bridge that lies metres higher: a ramp of 1 in 6 on both sides, with banks. (x, z, height of the bridge's end)
RAMP=[(-522.5,-17,9.9)]
HT=Z(X,-Zs);SLOPE=.165
for x_,z_,h_ in RAMP:
    if not within(x_,z_):continue
    from scipy.spatial import cKDTree as KT_
    LN_=[]
    for c_,w_,p in RL:
        if c_ in('trunk','primary','secondary'):continue
        q,d=along(p,.5);k=np.hypot(*(q-[x_,z_]).T)
        if k.min()<3:LN_.append(np.c_[q,np.abs(d-d[k.argmin()])])
    LN_=np.concatenate(LN_);LN_=LN_[LN_[:,2]<40];kt=KT_(LN_[:,:2]);near_=np.hypot(X-x_,Zs-z_)<45;d,i=kt.query(np.stack([X[near_],Zs[near_]],1));HT[near_]=np.maximum(HT[near_],h_-.15-SLOPE*np.maximum(0,LN_[i,2]-5.5)-np.maximum(0,d-3.2)*.7)
    for A in[b[0] for b,l in((b,b[4][0]) for b in ground) if l in(M['RoadMinor'][0],M['Track'][0])]+walkP:   # drawn and walked surface alike
        near2=np.hypot(A[...,0]-x_,A[...,2]-z_)<45
        if near2.any():d,i=kt.query(A[near2][:,[0,2]]);y=A[near2];y[:,1]=np.where((d<4.5)&(y[:,1]<h_-.02),np.maximum(y[:,1],h_-SLOPE*np.maximum(0,LN_[i,2]-5.5)),y[:,1]);A[near2]=y
# HT[row=z][col=x], 1 m
top=HT.copy()+0;cov=np.zeros_like(top,bool)      # what you stand on; cov = covered by paved surface
def raster(P,mark,cov=cov):
    a=P[...,0]-X0;b=P[...,2]-Z0_
    for (x0,x1,x2),(y0,y1,y2),(h0,h1,h2) in zip(a,b,P[...,1]):
        d=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(d)<1e-6:continue
        i0,i1=max(0,math.ceil(min(x0,x1,x2)-.01)),min(nx,math.floor(max(x0,x1,x2)+.01));j0,j1=max(0,math.ceil(min(y0,y1,y2)-.01)),min(nz,math.floor(max(y0,y1,y2)+.01))
        if i1<i0 or j1<j0:continue
        x=np.arange(i0,i1+1)[None];y=np.arange(j0,j1+1)[:,None];u=((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/d;v=((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/d;k=(u>=-.01)&(v>=-.01)&(u+v<=1.01);h=u*h0+v*h1+(1-u-v)*h2
        s=top[j0:j1+1,i0:i1+1];k&=(h>s-1.5);s[k]=np.maximum(s[k],h[k]) if not mark else h[k];cov[j0:j1+1,i0:i1+1]|=k
walk={M[k][0] for k in('Road','RoadMinor','Track','Footpath')}
def flat(P):
    up=np.abs(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])[:,1]);a=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1);return P[(up>.5*a)&(a>1e-5)]
from scipy.spatial import cKDTree
# a lane that dips under a bridge approach is cut into the ground: lower the ground to it first
dkt=cKDTree(np.concatenate(deckP).reshape(-1,3)[:,[0,2]]);w_=flat(np.concatenate(walkP));w_=w_[dkt.query(w_.mean(1)[:,[0,2]])[0]<14];keep=top.copy();cut=np.zeros_like(cov);top[:]=-1e3;raster(w_,False,cut);cut=cut&(top<keep-1.4);keep[cut]=top[cut];top[:]=keep;log('cells cut for lanes',int(cut.sum()))
for P in walkP:raster(flat(P),False)
# a road that the city's ground forgot (the slopes up to a few bridges): a strip of tarmac on the ground, over the whole gap
kd=top.copy();dc=np.zeros_like(cov);raster(flat(np.concatenate(deckP)),False,dc);top[:]=kd;have=cov|dc;gapm=0
for c_,w_,p in RL:
    if c_=='track' or not within(p[:,0],p[:,1],-2).any():continue
    q,_=along(p);k=within(q[:,0],q[:,1],-2);ii=np.clip((q[:,::-1]-ZX).round().astype(int),0,NZX);b=k&~have[ii[:,0],ii[:,1]];e_=np.flatnonzero(np.diff(np.r_[0,b.astype(int),0]))
    for i0,i1 in zip(e_[::2],e_[1::2]):
        if i1-i0<3:continue
        i0=max(0,i0-2);i1=min(len(q)-1,i1+2);s_=q[i0:i1+1];t_=np.gradient(s_,axis=0);t_/=np.hypot(*t_.T)[:,None]+1e-9;n_=np.stack([-t_[:,1],t_[:,0]],1);V_=s_[:,None]+n_[:,None]*(np.linspace(-.5,.5,5)*w_)[None,:,None];jj=np.clip((V_[...,::-1]-ZX).round().astype(int),0,NZX);y=HT[jj[...,0],jj[...,1]]+.07;pv=cov[jj[...,0],jj[...,1]];y[pv]=np.maximum(y,top[jj[...,0],jj[...,1]]+.012)[pv];V_=np.stack([V_[...,0],y,V_[...,1]],2)
        a_,b_,c2,d_=V_[:-1,:-1],V_[1:,:-1],V_[:-1,1:],V_[1:,1:];t3=np.concatenate([np.stack([a_,c2,b_],2).reshape(-1,3,3),np.stack([b_,c2,d_],2).reshape(-1,3,3)]);up=np.cross(t3[:,1]-t3[:,0],t3[:,2]-t3[:,0])[:,1]<0;t3[up]=t3[up][:,::-1]
        l_,col_=M['Road' if c_ in('trunk','trunk_link','primary','secondary','tertiary') else 'RoadMinor'];ground.put(t3,np.broadcast_to([0,1.,0],t3.shape),t3[...,[0,2]]/4,col_,l_);walkP.append(t3);raster(t3,False);gapm+=i1-i0;print('road laid',c_,s_[0].round(),s_[-1].round())
log('road laid over gaps, metres',gapm)
from scipy.ndimage import maximum_filter,minimum_filter,binary_dilation
soil=flat(np.concatenate(soilP));sd=cKDTree(np.concatenate(deckP).reshape(-1,3)[:,[0,2]]).query(soil.mean(1)[:,[0,2]])[0];raster(soil[sd>14],False)
base=top.copy();lane=cov.copy();dg=np.zeros_like(cov);raster(soil[sd<=14],False,dg);low_=dg&lane&(top-base<=2.4);top[low_]=base[low_];dm=np.zeros_like(cov);   # a bank leaning over the lane's edge does not close the lane
dk=cut_long(flat(np.concatenate(deckP)),L=4.)[0];raster(dk,False,dm)
pale=cut_long(np.concatenate(paleP),L=4.)[0];dd,di=cKDTree(dk.mean(1)).query(pale.mean(1));dz=pale[...,1].mean(1)-dk[di][...,1].mean(1);raster(pale[(dd<6)&(dz>-.1)&(dz<.6)],False,dm)
# carry the deck one cell past its edge, so that the ground never slopes away before the railing
hi=np.where(dm&(top-base>1.2),top,-1e3);ring=binary_dilation(hi>-999,np.ones((3,3)))&~dm&(hi<-999);top[ring]=np.maximum(top,maximum_filter(hi,3))[ring];dm|=ring
for q,b in enumerate(ground):   # soil over an underpass lies exactly at road height: sink it below the deck
    if b[4][0]!=M['IslandGrass'][0]:continue
    P=b[0];ii=np.clip((P[...,[2,0]]-ZX).round().astype(int),0,NZX);t_=top[ii[...,0],ii[...,1]];P[...,1]-=np.where(dm[ii[...,0],ii[...,1]]&(np.abs(t_-P[...,1])<.35),.3,0)
dg&=(top-base>2.4);under=np.where((dm|(dg&binary_dilation(lane)))&(top-base>2.4),base,top);cov|=dg;covT=cov|(dm&(top-base<1.5));cov|=dm;log('deck cells',int(dm.sum()),'open below',int((under<top).sum()))
log('walk surface',cov.mean().round(3))
W=np.zeros_like(cov);
for P in water:
    pass
low=HT.copy()
from numpy.lib.stride_tricks import sliding_window_view as sw
road=np.where(covT,np.where(under<top,base,top),1e3);gap=np.where(covT,np.minimum(HT,minimum_filter(road,5)-.17),HT);near=binary_dilation(covT,np.ones((5,5)));low=np.where(near,np.minimum(gap,HT-.02),HT)   # soil stays under the tarmac
allc=sw(np.pad(covT,1),(3,3)).all((2,3))
g=low[::2,::2];cc=allc[::2,::2];mz,mx=g.shape[0]-1,g.shape[1]-1;ERR=.12;TOP=64     # cells of 2 m; the area is laid out with squares of 64 cells, whose edges always split alike
# bottom-up error with parent propagation
s=2
E=np.zeros_like(g)
while s<=TOP:
    h=s//2
    # edge midpoints (belong to diamonds between s-squares)
    for dj,di in((0,h),(h,0)):
        J,I=np.meshgrid(np.arange(0 if dj==0 else h,mz+1,s),np.arange(0 if di==0 else h,mx+1,s),indexing='ij')
        e=np.abs(g[J,I]-(g[J-dj,I-di]+g[J+dj,I+di])/2)
        if s>2:
            q=h//2
            for a,b in((-q,-q),(-q,q),(q,-q),(q,q)):
                jj,ii=J+a,I+b;ok=(jj>=0)&(jj<=mz)&(ii>=0)&(ii<=mx);x=np.zeros_like(e);x[ok]=E[jj[ok],ii[ok]];e=np.maximum(e,x)
        E[J,I]=e
    J,I=np.meshgrid(np.arange(h,mz,s),np.arange(h,mx,s),indexing='ij');par=((J//s+I//s)%2)==0
    m=np.where(par,(g[J-h,I-h]+g[J+h,I+h])/2,(g[J-h,I+h]+g[J+h,I-h])/2);e=np.abs(g[J,I]-m)
    for a,b in((-h,0),(h,0),(0,-h),(0,h)):e=np.maximum(e,E[J+a,I+b])
    E[J,I]=e;s*=2
tris=[]
lim=np.full_like(E,ERR)
def split(a,b,c):   # arrays of index pairs; hypotenuse a-b, apex c
    while len(a):
        m=(a+b)//2;leaf=np.abs(a-b).max(1)<2;big=np.abs(a-b).max(1)>32
        sp=~leaf&((E[m[:,0],m[:,1]]>ERR)|big);tris.append(np.stack([a[~sp],b[~sp],c[~sp]],1));a,b,c,m=a[sp],b[sp],c[sp],m[sp];a,b,c=np.concatenate([c,b]),np.concatenate([a,c]),np.concatenate([m,m])
q0=np.stack(np.meshgrid(np.arange(0,mz,TOP),np.arange(0,mx,TOP),indexing='ij'),2).reshape(-1,2);ev=((q0.sum(1)//TOP)%2==0)[:,None];c_=[q0,q0+[0,TOP],q0+TOP,q0+[TOP,0]];A_,B2=np.where(ev,c_[0],c_[1]),np.where(ev,c_[2],c_[3]);split(np.concatenate([A_,B2]),np.concatenate([B2,A_]),np.concatenate([np.where(ev,c_[3],c_[2]),np.where(ev,c_[1],c_[0])]))
t=np.concatenate(tris);hid=cc[t[...,0],t[...,1]].all(1);tm=t.mean(1).round().astype(int);hid&=cc[tm[:,0],tm[:,1]]
for u_ in range(9):   # a big triangle may hold an open spot between its corners
    for w_ in range(9-u_):
        q=(t[:,0]*2*u_+t[:,1]*2*w_+t[:,2]*2*(8-u_-w_))/8;q=np.minimum(q.round().astype(int),[allc.shape[0]-1,allc.shape[1]-1]);hid&=allc[q[:,0],q[:,1]]
t=t[~hid]
P=np.stack([t[...,1]*2+X0,g[t[...,0],t[...,1]],t[...,0]*2+Z0_],2);fl=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])[:,1]<0;P[fl]=P[fl][:,::-1]
gy,gxg=np.gradient(HT[::2,::2],2.0);nn=np.stack([-gxg,np.ones_like(gxg),-gy],2);nn/=np.linalg.norm(nn,axis=2,keepdims=True)
idx=((P[...,2]-Z0_)/2).round().astype(int),((P[...,0]-X0)/2).round().astype(int);l,col=M['Terrain'];col=col*.55+np.array([.50,.47,.34])*.45   # dusty town ground, not lawn
rng=np.random.default_rng(1);k=rng.normal(1,.05,(nz//14+3,nx//14+3));cx=(P.mean(1)[:,0]-X0)/14;cz=(P.mean(1)[:,2]-Z0_)/14;v=k[cz.astype(int),cx.astype(int)]
sl=1-nn[idx][...,1].mean(1);dirt=np.clip((sl-.08)*6,0,.75)[:,None];ground.put(P,nn[idx],np.zeros(P.shape[:2]+(2,)),col*(1-dirt)+np.array([.42,.36,.27])*dirt,l);log('terrain tris',len(P))
# where a road stands clear of the ground beside it, a wall of stone and cement closes the side: the ground under roads is cut away, one would look under the road at the sky
Q=flat(np.concatenate(walkP)).astype('f8');Q=Q[within(Q[...,0].mean(1),Q[...,2].mean(1))];v_=np.unique(np.round(Q.reshape(-1,3)/[.03,.06,.03]).astype(np.int64),axis=0,return_inverse=True)[1].reshape(-1,3);e=np.concatenate([v_[:,[0,1]],v_[:,[1,2]],v_[:,[2,0]]]);pa=np.concatenate([Q[:,0],Q[:,1],Q[:,2]]);pb=np.concatenate([Q[:,1],Q[:,2],Q[:,0]]);pc=np.concatenate([Q[:,2],Q[:,0],Q[:,1]])
s_=np.sort(e,1);_,iv,ct=np.unique(s_,axis=0,return_inverse=True,return_counts=True);k=(ct[iv.ravel()]==1)&(e[:,0]!=e[:,1]);pa,pb,pc=pa[k],pb[k],pc[k]
n_=np.stack([-(pb-pa)[:,2],(pb-pa)[:,0]],1);n_/=np.hypot(*n_.T)[:,None]+1e-9;n_*=np.where(((pc-pa)[:,[0,2]]*n_).sum(1)>0,-1,1)[:,None]
def gz(p):   # the drawn ground there
    a=np.clip((p[:,0]-X0)/2,0,mx-1e-6);b=np.clip((p[:,1]-Z0_)/2,0,mz-1e-6);i,j=a.astype(int),b.astype(int);u,w=a-i,b-j;return (g[j,i]*(1-u)+g[j,i+1]*u)*(1-w)+(g[j+1,i]*(1-u)+g[j+1,i+1]*u)*w
oa,ob=pa[:,[0,2]]+n_*.3,pb[:,[0,2]]+n_*.3;mo=(oa+ob)/2+n_*.5;jj=np.clip((mo[:,::-1]-ZX).round().astype(int),0,NZX);ya,yb_=gz(oa),gz(ob);tp=top[jj[:,0],jj[:,1]];my=(pa[:,1]+pb[:,1])/2
k=(np.maximum(pa[:,1]-ya,pb[:,1]-yb_)>.3)&~(cov[jj[:,0],jj[:,1]]&(np.abs(tp-my)<.3));pa,pb,n_,ya,yb_=pa[k],pb[k],n_[k],ya[k],yb_[k];t_=(pb-pa)/(np.linalg.norm(pb-pa,axis=1)[:,None]+1e-9)*.15;pa,pb=pa-t_,pb+t_;da,db=pa.copy(),pb.copy();da[:,1]=np.minimum(ya,pa[:,1])-.5;db[:,1]=np.minimum(yb_,pb[:,1])-.5
t3=np.concatenate([np.stack([pa,pb,db],1),np.stack([pa,db,da],1)]);n3=np.concatenate([n_,n_]);n3=np.stack([n3[:,0],np.zeros(len(n3)),n3[:,1]],1);fl=(np.cross(t3[:,1]-t3[:,0],t3[:,2]-t3[:,0])*n3).sum(1)<0;t3[fl]=t3[fl][:,::-1]
ground.put(t3,np.repeat(n3[:,None],3,1),np.zeros(t3.shape[:2]+(2,)),np.array([.46,.45,.42]),np.where(np.tile(pa[:,1]-da[:,1]>1.4,2),LAY.index('ganges_river_pebbles'),LAY.index(c1)));log('walls under road edges, metres',np.hypot(*(pb-pa)[:,[0,2]].T).sum().round(),'highest',(pa[:,1]-da[:,1]).max().round(1) if len(pa) else 0)
# ---------- parts (windows, doors, pillars...) as instances
def ginst(p):
    b=open(p,'rb').read();a=np.frombuffer(b,'<f4',struct.unpack_from('<I',b,8)[0]*6,12).reshape(-1,6).astype('f8');P=np.stack([a[:,1]/100-E0,a[:,2]/100-Z0,-(a[:,0]/100-N0)],1);return P,a[:,3]%360,a[:,4],a[:,5].astype(int)
KIND=['window16','window_timber','door_steel','door_wood','shutter30','shutter27','shopglass','rail','gate','stairhead','solar','dish','clothes_line','parapet','beam','beam_tile','beam_acp','pillar','tank','tank_blue','tank_white','tank_stand','roof_canopy','stub30','stub55','stub80','rebar30','rebar55','rebar80','col_cap']
ROOFTOP=['stairhead','solar','dish','clothes_line','tank','tank_blue','tank_white','tank_stand','roof_canopy','stub30','stub55','stub80','rebar30','rebar55','rebar80','col_cap']   # the rest is placed by src/facades.js
inst=[]   # kind, P, yaw, scale
PI=json.load(open(D+'parts/index.json'))
for i,kd in enumerate(KIND):
    if kd not in ROOFTOP:continue
    P,y,s,_=ginst(D+f'parts/{kd}.ginst');k=inbox(P);inst.append((np.full(k.sum(),i),P[k],y[k],s[k]))
SM=json.load(open(D+'street_meshes.json'));VEH=['WagonR','Swift','Maruti800','Scorpio','Innova','HiAce','IndianBus','Tata2515','AutoRickshaw','TukTuk','Pulsar135','TVS_Apache','FZ16','RX100','Vino','Bicycle']
OB=VEH+['pole','bush','tree_a','tree_b'];NO=100
def alt(n,r):   # the model the game data asks for, or the nearest detailed one that may be shared
    if n in VEH:return n
    pick=lambda *a:a[r%len(a)]
    if 'Pulsar' in n:return 'Pulsar135'
    if 'Apache' in n:return 'TVS_Apache'
    if n=='Perkoz' or 'Motorbike' in n:return pick('RX100','FZ16','Vino')
    if 'Pole' in n:return 'pole'
    if n=='RollingShutter':return None
    if 'Bus' in n:return 'IndianBus'
    if 'Truck' in n or n=='Tractor':return 'Tata2515'
    if 'Rickshaw' in n or 'EV_' in n:return pick('AutoRickshaw','TukTuk')
    if any(x in n for x in('SUV','Bolero','Cruiser','Seltos','Creta','Luxury','Emergency')):return pick('Scorpio','Innova')
    return pick('WagonR','Swift','Maruti800','Swift')
veh=[];LONG_Y={'Pulsar135','Pulsar135_Red','Pulsar135_Blue','Pulsar135_White','Pulsar135_Maroon','BoleroCamper', 'ElectricPole', 'Bolero', 'HiAce', 'AutoRickshaw', 'Tractor', 'IndianBus'}   # these source models face sideways and carry a -90 turn; the replacements face forward
for f in('street.ginst','clutter/bikes.ginst'):
    P,y,s,m=ginst(D+f);k=np.flatnonzero(inbox(P))
    for q in k:
        a=alt(SM[m[q]],int(q*7919%97))
        if a:veh.append((NO+OB.index(a),P[q],(y[q]+(90 if SM[m[q]] in LONG_Y else 0))%360,1.0))
BUSY=[v[2] for v in veh if v[0]==NO+OB.index('IndianBus') and 45<v[1][0]<85 and 815<v[1][2]<845]
for v in veh:
    if v[0]==NO+OB.index('IndianBus') and 45<v[1][0]<85 and 815<v[1][2]<845:print('bus in the park',v[1].round(1),round(v[2]))
P,y,s,m=ginst(D+'vegetation.ginst')
for q in np.flatnonzero(inbox(P)):veh.append((NO+OB.index(['tree_b','tree_a','tree_a','tree_b'][m[q]]),P[q],y[q],min(1.6,s[q])))
P,y,s,m=ginst(D+'median_plants.ginst')
for q in np.flatnonzero(inbox(P)):veh.append((NO+OB.index('bush'),P[q],y[q],s[q]))
YARDS=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'yards.json')))   # open yards: trodden ground, hardly a tree (trees_place.mjs reads it too), buses standing in rows
for yd in YARDS:
    for i,(x_,z_) in enumerate(yd.get('buses',[])):
        if within(x_,z_):veh.append((NO+OB.index('IndianBus'),np.array([x_,float(top[int(round(z_-Z0_)),int(round(x_-X0))]),z_]),BUSY[i%len(BUSY)] if BUSY else 0.,1.0))
inst.append((np.array([v[0] for v in veh]),np.array([v[1] for v in veh]),np.array([v[2] for v in veh]),np.array([v[3] for v in veh])))
IK,IP,IY,IS=[np.concatenate(x) for x in zip(*inst)];log('instances',len(IK),collections.Counter(OB[k-NO] for k in IK if k>=NO).most_common())
# ---------- collision: building outlines
FC=B+'/footprints.json'      # 45,000 small files: read once (in parallel), then reuse
if not os.path.exists(FC):
    from concurrent.futures import ThreadPoolExecutor
    def rd1(e):
        try:s=json.load(open(D+'facades/'+e['osm_id']+'.json',encoding='utf-8'));return [s['centroid'],s['footprint'],s['floor_z'],s['storeys']*s['storey_h'],s['colour']]
        except FileNotFoundError:return None
    with ThreadPoolExecutor(24) as ex:json.dump([x for x in ex.map(rd1,json.load(open(D+'facades/index.json')),chunksize=64) if x],open(FC,'w'))
polys=[];FL=[f for f in json.load(open(FC)) if within(f[0][0]-E0,N0-f[0][1],30)];FL.sort(key=lambda f:age(f[0][0]-E0,N0-f[0][1]))
for (cx,cy),fp,fz,h,_ in FL:
    if 1:fp=np.array(fp)+[cx,cy];polys.append((np.stack([fp[:,0]-E0,-(fp[:,1]-N0)],1),fz-Z0,h))
log('buildings',len(polys))
bars=np.concatenate(barP);e=np.linalg.norm(bars[:,[1,2,0]]-bars,axis=2).argmax(1);r=np.arange(len(bars));A,B_=bars[r,e],bars[r,(e+1)%3];seg=np.stack([A,B_],1);mid=seg.mean(1);seen=set();nr=0
for (a,b) in seg:
    ts=np.linspace(.1,.9,5)[:,None];q=a+(b-a)*ts;ii=np.clip((q[:,[2,0]]-ZX).round().astype(int),0,NZX);h=q[:,1]-top[ii[:,0],ii[:,1]]
    if not(.45<np.median(h)<1.5):continue
    k=tuple(sorted((tuple((a[[0,2]]*4).round()),tuple((b[[0,2]]*4).round()))))
    if k in seen:continue
    seen.add(k);d=(b-a)[[0,2]];d/=np.linalg.norm(d)+1e-9;o=np.array([-d[1],d[0]])*.06;a2,b2=a[[0,2]],b[[0,2]];polys.append((np.array([a2+o,b2+o,b2-o,a2-o]),float(min(a[1],b[1]))-np.median(h),1.3));nr+=1
log('railings',nr)
# ---------- buildings: which wall belongs to which house, and what each house looks like
SP=B+f'/specs2_{TX0}_{TX1}_{TZ0}_{TZ1}.json'
if not os.path.exists(SP):
    o=[]
    for e in json.load(open(D+'facades/index.json')):
        try:q=json.load(open(D+'facades/'+e['osm_id']+'.json',encoding='utf-8'))
        except FileNotFoundError:continue
        if within(q['centroid'][0]-E0,N0-q['centroid'][1],30):o.append({k:q.get(k) for k in('centroid','footprint','floor_z','storeys','storey_h','colour','trim','material','kind','surveyed','roof_colour','open_top','parapet','roof_canopy','brick_type','seed','frontage','shutters','sign','unfinished_top')})
    json.dump(o,open(SP,'w'))
spec=json.load(open(SP));spec.sort(key=lambda q:age(q['centroid'][0]-E0,N0-q['centroid'][1]));from PIL import ImageDraw as _D
idm=Image.new('I',(4*nx,4*nz));dr=_D.Draw(idm);foot=[]
for i,q in enumerate(spec):fp=np.array(q['footprint'])+q['centroid'];fp=np.stack([fp[:,0]-E0,-(fp[:,1]-N0)],1);foot.append(fp);dr.polygon([tuple((v-XZ)*4) for v in fp],fill=i+1)
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf
idm=np.asarray(idm);ex_=edt(idm==0,return_distances=False,return_indices=True);idn=idm[ex_[0],ex_[1]]-1;at_=lambda x,z:(np.clip(((z-Z0_)*4).astype(int),0,4*nz-1),np.clip(((x-X0)*4).astype(int),0,4*nx-1))
wdist=edt(idm[2::4,2::4]==0);tar=np.zeros_like(cov);[raster(flat(b[0][np.isin(b[4],[M[k][0] for k in('Road','RoadMinor','Track','Footpath')])]),False,tar) for b in ground if len(b[0])];tar=tar[:nz,:nx]|dm[:nz,:nx];sd=edt(~tar)-edt(tar)     # 1 m maps: metres to the nearest wall; metres outside (+) or inside (-) the paved area
rnd=lambda i,k:((np.asarray(i,'i8')*2654435761+k*40503*7919)%4294967296*2246822519%4294967296)/4294967296
assert all(np.allclose(polys[i][0],foot[i],atol=.02) for i in range(0,len(spec),97))   # house i = outline i
# every wall: what stands opposite, how far, and which road it looks at
sign_=np.array([1 if np.sum(f[:,0]*np.roll(f[:,1],-1)-np.roll(f[:,0],-1)*f[:,1])>0 else -1 for f in foot]);cnt=np.array([len(f) for f in foot]);own=np.repeat(np.arange(len(foot)),cnt);eA=np.concatenate(foot);eB=np.concatenate([np.roll(f,-1,0) for f in foot]);el=np.hypot(*(eB-eA).T);ed=(eB-eA)/np.maximum(el,1e-6)[:,None];en=np.stack([ed[:,1],-ed[:,0]],1)*sign_[own][:,None];em=(eA+eB)/2
CL=np.full((len(el),5),12.)
for c,t_ in enumerate((.08,.29,.5,.71,.92)):
    q=eA+(eB-eA)*t_;opn=np.ones(len(q),bool)
    for d_ in np.arange(.4,12,.25):
        w=idm[at_(*(q+en*d_).T)]-1;h_=opn&(w>=0)&(w!=own);CL[h_,c]=d_;opn&=~h_
near_=CL.min(1);party=(CL<.75).sum(1)>=3
RS=[];
for r in json.load(open(D+'road_centrelines.json'))['parts']:
    p=np.array(r['p']).reshape(-1,3);x=np.stack([p[:,0]-E0,-(p[:,1]-N0)],1)
    for a,b in zip(x[:-1],x[1:]):
        if within(*a,60) or within(*b,60):RS.append(np.concatenate([np.linspace(a,b,max(2,int(np.hypot(*(b-a))/1.5)+1)),np.full((max(2,int(np.hypot(*(b-a))/1.5)+1),1),r['w'])],1))
RS=np.concatenate(RS);rt_=cKDTree(RS[:,:2]);dq,iq=rt_.query(em+en*.5,k=24,distance_upper_bound=24);ok_=np.isfinite(dq);iq=np.where(ok_,iq,0);v_=RS[iq][...,:2]-em[:,None];d0=np.linalg.norm(v_,axis=2);face=(v_*en[:,None]).sum(2)/np.maximum(d0,.1);rw_=RS[iq][...,2];gap_=np.maximum(0,d0-rw_/2);see=ok_&(face>.55)&(gap_<np.where(rw_>=14,16,7))&(gap_<np.median(CL,1)[:,None]+.6);sc_=np.where(see,rw_**.8/(1+gap_*.25),0);bi=sc_.argmax(1);ei=np.arange(len(el));rs=sc_[ei,bi];rw=np.where(rs>0,rw_[ei,bi],0);rg_=np.where(rs>0,gap_[ei,bi],99)
fr=np.concatenate([(q['frontage'] or [False]*len(q['footprint'])) for q in spec]).astype(bool);first=np.concatenate([[0],np.cumsum(cnt)[:-1]]);cls=np.where(party,0,np.where(near_<1.5,4,3))   # 0 against a neighbour, 1 on a street, 2 front on a yard or path, 3 open side, 4 side with little room
for i,q in enumerate(spec):
    e=np.arange(first[i],first[i]+cnt[i]);w=rs[e]*np.minimum(el[e],9)**.6*(near_[e]>1.2)
    if w.max()>0:
        m=e[w.argmax()];f_=(rs[e]>0)&(near_[e]>1.2)&(el[e]>1.6)&((rs[e]>rs[m]*.5)|(en[e]@en[m]>.9));cls[e[f_]]=1;cls[m]=1
    else:
        w=np.minimum(near_[e],5)*np.minimum(el[e],8)*(1+fr[e]);m=e[w.argmax()];cls[m]=2
pol=np.array([v[1] for v in veh if v[0] in(NO+OB.index('pole'),NO+OB.index('tree_a'),NO+OB.index('tree_b'))]);lim=np.minimum(1.25,np.maximum(0,(near_-1.1)*.5));lim=np.where((cls==1)&(rw>=6.5),np.minimum(lim,rg_+.35),lim)
for p in pol[:,[0,2]]:
    for k in np.flatnonzero(np.abs(em-p).max(1)<el/2+2):
        u_=(p-eA[k])@ed[k];z_=(p-eA[k])@en[k]
        if -.6<u_<el[k]+.6 and -.4<z_<lim[k]+.35:lim[k]=max(0,z_-.35)
lim[cls==0]=0
# what each house looks like: neighbours never get the same paint or the same way of building
PAL=[(3,(.93,.86,.70)),(3,(.95,.90,.78)),(2,(.93,.78,.46)),(1.4,(.95,.85,.55)),(2.6,(.90,.68,.63)),(2.2,(.94,.75,.68)),(2,(.87,.55,.43)),(2.6,(.94,.77,.61)),(1.8,(.71,.85,.75)),(1.3,(.60,.77,.66)),(1.8,(.67,.82,.91)),(1.2,(.50,.69,.83)),(2.2,(.93,.92,.88)),(1.2,(.73,.40,.28)),(.9,(.78,.72,.86)),(.7,(.36,.61,.60)),(1.1,(.80,.58,.31)),(.8,(.62,.26,.22)),(1.2,(.83,.84,.80))]
PW=np.array([p[0] for p in PAL]);PC=np.array([p[1] for p in PAL]);roofc=np.array([(.62,.60,.56),(.55,.53,.50),(.70,.68,.63),(.48,.47,.45),(.60,.42,.34),(.42,.54,.46),(.66,.62,.54),(.52,.50,.46)])
CEM=np.array([.60,.585,.555]);BRK=np.array([.63,.42,.34]);hexc=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
cen=np.array([f.mean(0) for f in foot]);nb=cKDTree(cen).query(cen,k=7,distance_upper_bound=17)[1];pick_=np.full(len(spec),-1);arch=np.full(len(spec),-1);house=[];wallc=np.zeros((len(spec),3));sidec=np.zeros((len(spec),3));roofp=np.zeros((len(spec),3));stat=collections.Counter()
for i,q in enumerate(spec):
    r=np.random.default_rng([int(q['seed']) if q['seed'] else 0,i]);e=np.arange(first[i],first[i]+cnt[i]);F_=e[(cls[e]==1)|(cls[e]==2)];m=F_[(rs[F_]*np.minimum(el[F_],9)+el[F_]*.01).argmax()];w=rw[m];st=q['storeys'];nn=[k for k in nb[i][1:] if k<len(spec)]
    com=r.random()<(.93 if w>=14 else .85 if w>=7 else .5 if w>=6 else .27 if w>=5 else .09 if w>=3 else .03)+(.35 if q['kind'] in('mixed','shop_1st') or q['shutters'] else 0) and el[m]>2.6
    if q['surveyed'] and not q['shutters']:com=False
    k_=PW.copy();k_[[pick_[n_] for n_ in nn if pick_[n_]>=0]]=0
    if com and w>=7:k_[[2,6,13,15,17]]*=1.8
    c=r.choice(len(PAL),p=k_/k_.sum());pick_[i]=c;wc=np.clip(PC[c]+r.normal(0,.018,3)+r.normal(0,.02),.05,.96)
    if q['surveyed']:wc=hexc(q['colour'])*.94
    # 0 balcony along every floor, 1 upper floors built out, 2 flat with sunshades, 3 concrete frame filled with brick, 4 glass and panels, 5 bays built out with balconies between, 6 single storey
    if st==1:a=6
    else:
        p=np.array([.31,.25,.09,.12,.10 if st>2 and el[m]>5.5 and w>=7 else 0,.16]) if com else np.array([.25,.11,.27,.17,0,.20])
        for n_ in nn[:3]:
            if 0<=arch[n_]<6:p[arch[n_]]*=.25
        if lim[m]<.45:p[[0,1,5]]*=.12
        a=r.choice(6,p=p/p.sum())
    arch[i]=a;poor=w<5 and not q['surveyed'];ff=0;x=r.random()
    if a==3:ff=2
    elif a!=4 and q['material']=='brick' and x<.6:ff=2
    elif a!=4 and x>(.84 if poor else .95):ff=1
    y=r.random();fs=ff if ff else(0 if y<.38 else 1 if y<.61 else 2 if y<.87 else 3)      # finish of front and sides: 0 paint 1 cement 2 brick 3 faded paint
    if ff==2 and r.random()<.3:fs=1
    kc=.88+.2*r.random();front=[wc,CEM*kc,BRK*kc][ff];side=[wc*.97,CEM*(.84+.25*r.random()),BRK*(.86+.22*r.random()),wc*.72+np.array([.62,.60,.55])*.26][fs]
    t_=r.random();lum=wc.mean();tr=np.array([.92,.91,.86]) if t_<.36 else wc*.66 if t_<.56 else np.array([.55,.24,.18]) if t_<.72 else np.clip(wc*1.18+.05,0,.95) if t_<.86 else PC[r.integers(len(PC))]
    if ff:tr=np.array([.66,.645,.61]) if t_<.55 else np.array([.90,.88,.82]) if t_<.8 else wc
    ac=[(.10,.27,.50),(.08,.36,.34),(.50,.12,.10),(.12,.40,.20),(.62,.63,.62),(.70,.71,.69),(.20,.42,.62),(.42,.24,.13),(.80,.42,.12)][int(rnd(i,31)*9)]
    rc=roofc[int(r.random()**1.4*len(roofc))]*(.9+.2*r.random());fl=int(com)|{None:0,'none':0,'front':1,'full':2}[q['parapet']]<<1|(8 if q['roof_canopy'] else 0)|(16 if st>1 and st<5 and r.random()<(.085 if poor else .06) else 0)|(32 if q['surveyed'] else 0)|(64 if w>=14 else 0)|(128 if w<5 else 0)
    wallc[i],sidec[i],roofp[i]=front,side,rc;stat[('arch',int(a))]+=1;stat['shops']+=int(com);stat[('front',ff)]+=1
    u1=lambda v:bytes(np.round(np.clip(v,0,1)*255).astype('u1'));house.append(struct.pack('<BBBBHBB',st,a,fl,ff|fs<<4,int(r.integers(65536)),int(cnt[i]),0)+u1(front)+u1(side)+u1(tr)+u1(rc)+u1(ac)+bytes(int(cls[k])|(int(min(15,round(rw[k]*.7)))<<4) for k in e)+bytes(int(min(255,round(lim[k]*100))) for k in e))
log('houses',len(spec),sorted(stat.items(),key=str),'walls by kind',np.bincount(cls))
# ---------- write tiles
def pack(sp,o,yb,signs=False):   # -> bytes: counts, then byte-plane separated streams (gzip friendly)
    P,N,UV,col,lay=sp;nt=len(P);p=np.round((P.reshape(-1,3)-[o[0],yb,o[1]])*200).clip(-32768,32767).astype('<i2');nn=np.round(N.reshape(-1,3)*127).clip(-127,127).astype('i1');c=np.repeat(np.round(col*255).clip(0,255).astype('u1'),3,0);ly=np.repeat(lay.astype('u1'),3)
    uv=np.round(UV.reshape(-1,2).clip(0,1)*65535).astype('<u2') if signs else np.zeros((nt*3,2),'<u2')
    rec=np.zeros(nt*3,np.dtype([('p','<i2',3),('n','i1',3),('l','u1'),('c','u1',3),('uv','<u2',2)]));rec['p'],rec['n'],rec['l'],rec['c'],rec['uv']=p,nn,ly,c,uv
    u,first,inv=np.unique(rec,return_index=True,return_inverse=True);order=np.argsort(first);rank=np.empty_like(order);rank[order]=np.arange(len(order));u=u[order];ix=rank[inv].reshape(-1,3);ix=ix[(ix[:,0]!=ix[:,1])&(ix[:,1]!=ix[:,2])&(ix[:,0]!=ix[:,2])]
    d=lambda a:np.diff(a.astype('i4'),axis=0,prepend=np.zeros((1,)+a.shape[1:],'i4')).astype('<i2')
    pl=lambda a:a.reshape(len(a),-1).view('u1').reshape(len(a),-1).T.tobytes()
    fx=np.diff(ix.ravel().astype('i8'),prepend=0).astype('<i4');z=((fx<<1)^(fx>>31)).astype('<u4')
    return struct.pack('<IIII',len(u),len(ix),1 if signs else 0,0)+pl(d(u['p']))+pl(u['n'].copy())+u['l'].tobytes()+pl(u['c'].copy())+(pl(d(u['uv'])) if signs else b'')+pl(z)
def split_by(k):   # rows of each tile
    o=np.argsort(k,kind='stable');u,a=np.unique(k[o],return_index=True);return dict(zip(u.tolist(),np.split(o,a[1:])))
cats=[s.cat() for s in(ground,build,detail,signs)];cats=[c if c else None for c in cats];tid=lambda q:np.floor(q[:,0]/T).astype(int)*1000+np.floor(q[:,1]/T).astype(int);cat_t=[split_by(tid(c[0].mean(1)[:,[0,2]])) if c else {} for c in cats];IT=np.floor(IP[:,[0,2]]/T).astype(int)
man={'tile':T,'bounds':[X0,X1,Z0_,Z1],'origin':[E0,N0,Z0],'surf':{'layers':len(LAY),'size_m':size},'kinds':KIND,'objects':OB,'obj0':NO,'tiles':{}}
tot=collections.Counter();PT={}
for i,x in enumerate(polys):PT.setdefault((math.floor(x[0][:,0].mean()/T),math.floor(x[0][:,1].mean()/T)),[]).append(i)
for tx in range(TX0,TX1):
    for tz in range(TZ0,TZ1):
        ox,oz=tx*T+T/2,tz*T+T/2;j0,i0=round(tz*T-Z0_),round(tx*T-X0);hh=top[j0:j0+129,i0:i0+129];yb=float(np.floor(hh.min()))
        body=b'';names=[]
        for nm,c,ct in zip(('ground','build','detail','signs'),cats,cat_t):
            q=ct.get(tx*1000+tz,[]);b=pack([a[q] for a in c],(ox,oz),yb,nm=='signs') if len(q) else b'';body+=struct.pack('<I',len(b))+b+b'\0'*(-len(b)%4);tot[nm]+=len(q);names.append(len(q))
        q=(np.floor(lines_.mean(1)[:,[0,2]]/T)==[tx,tz]).all(1);a=np.round((lines_[q].reshape(-1,3)-[ox,yb,oz])*200).clip(-32768,32767).astype('i4');d=np.diff(a,axis=0,prepend=np.zeros((1,3),'i4')).astype('<i2');b=struct.pack('<I',len(a))+(d.view('u1').reshape(len(a),-1).T.tobytes() if len(a) else b'');body+=struct.pack('<I',len(b))+b+b'\0'*(-len(b)%4);names.append(int(q.sum()))
        q=(IT==[tx,tz]).all(1);k=np.argsort(IK[q],kind='stable');p=IP[q][k];n_=len(k);a=np.round((p-[ox,yb,oz])*200).clip(-32768,32767).astype('<i2')
        b=struct.pack('<I',n_)+IK[q][k].astype('u1').tobytes()+a.view('u1').reshape(n_,-1 if n_ else 1).T.tobytes()+np.round(IY[q][k]/360*65536).astype('i8').astype('<u2').view('u1').reshape(n_,-1 if n_ else 1).T.tobytes()+np.round(IS[q][k]*100).clip(1,255).astype('u1').tobytes();body+=struct.pack('<I',len(b))+b+b'\0'*(-len(b)%4)
        hq=np.round((hh-yb)*50).clip(0,65535).astype('i4');dh=np.diff(hq,axis=1,prepend=0);dh[:,0]=np.diff(hq[:,0],prepend=0);b=dh.astype('<i2').view('u1').reshape(-1,2).T.tobytes()+np.packbits(cov[j0:j0+128,i0:i0+128]).tobytes()+b'\0'*0;uh=under[j0:j0+129,i0:i0+129];uq=np.where(uh<hh-1,np.round((hh-uh)*50),0).astype('i4');du=np.diff(uq,axis=1,prepend=0);b+=struct.pack('<I',int(uq.any()))+(du.astype('<i2').view('u1').reshape(-1,2).T.tobytes() if uq.any() else b'');body+=struct.pack('<I',len(b))+b+b'\0'*(-len(b)%4)
        ph=PT.get((tx,tz),[]);pp=[polys[i] for i in ph]
        b=struct.pack('<I',len(pp))+b''.join(struct.pack('<Iff',len(x),y,h)+x.astype('<f4').tobytes() for x,y,h in pp);body+=struct.pack('<I',len(b))+b+b'\0'*(-len(b)%4)
        hs=[(k,i) for k,i in enumerate(ph) if i<len(house)];b=struct.pack('<I',len(hs))+b''.join(struct.pack('<H',k)+house[i] for k,i in hs);body+=struct.pack('<I',len(b))+b
        z=gzip.compress(body,9,mtime=0);open(f'{O}/t/{tx}_{tz}.bin','wb').write(z);man['tiles'][f'{tx}_{tz}']=[len(z),yb,*names];tot['bytes']+=len(z)
# ---------- far backdrop: hills and the rest of the valley, 48 m grid, plus far building blocks
st=48;ex=np.arange(-5400,2930,st);ny=np.arange(-5340,4270,st);G=Z(*np.meshgrid(ex-E0,ny-N0,indexing='xy'));fh=np.round((G+60)*50).clip(0,65535).astype('<u2')
open(O+'/far.bin','wb').write(gzip.compress(fh.view('u1').reshape(-1,2).T.tobytes(),9,mtime=0));man['far']={'x0':float(ex[0]-E0),'z0':float(-(ny[0]-N0)),'step':st,'nx':len(ex),'nz':len(ny),'y0':-60,'k':50}
wt=np.concatenate(water)
from PIL import ImageDraw
from scipy.ndimage import gaussian_filter,distance_transform_edt
wm=Image.new('L',(2*nx,2*nz));dr=ImageDraw.Draw(wm);wy=np.full((nz+1,nx+1),np.nan);[dr.polygon([((p[0]-X0)*2,(p[2]-Z0_)*2) for p in t],fill=255) for t in wt]
for t in wt:
    ii=np.clip((t[:,[2,0]]-ZX).round().astype(int),0,NZX);wy[ii[:,0],ii[:,1]]=t[:,1];m_=t.mean(0);wy[min(nz,max(0,round(m_[2]-Z0_))),min(nx,max(0,round(m_[0]-X0)))]=m_[1]
ix_=distance_transform_edt(np.isnan(wy),return_distances=False,return_indices=True);wy=gaussian_filter(wy[ix_[0],ix_[1]],3);sm=gaussian_filter(np.asarray(wm,'f4')/255,5)   # shoreline smoothed over 2.5 m
Image.fromarray((sm[::2,::2]*255).astype('u1')).save(O+'/shore.webp',quality=90)
g1=maximum_filter(sm[::2,::2],9)[:nz:4,:nx:4]>.05;J,I=np.nonzero(g1);v=lambda j,i:np.stack([i+X0,wy[j,i],j+Z0_],1);a_,b_,c_,d_=v(J*4,I*4),v(J*4+4,I*4),v(J*4+4,I*4+4),v(J*4,I*4+4);wt=np.concatenate([np.stack([a_,b_,c_],1),np.stack([a_,c_,d_],1)])
open(O+'/water.bin','wb').write(gzip.compress(wt.astype('<f4').tobytes(),9,mtime=0))
lines=[]
for r in RD:
    p=np.array(r['p']).reshape(-1,3);x=np.stack([p[:,0]-E0,-(p[:,1]-N0)],1)
    x=np.concatenate([np.linspace(a,b,max(2,int(np.hypot(*(b-a))/3)+1))[:-1] if not(within(*a,-6) and within(*b,-6)) else a[None] for a,b in zip(x[:-1],x[1:])]+[x[-1:]]);inn=within(x[:,0],x[:,1],-5);cutp=np.flatnonzero(np.diff(np.concatenate([[0],inn,[0]])))   # only the part inside the square
    for a,b in zip(cutp[::2],cutp[1::2]):
        if b-a>1 and np.hypot(*np.diff(x[a:b],axis=0).T).sum()>4:lines.append({'c':r['cls'],'w':r['w'],'p':x[a:b].round(1).ravel().tolist()})
# ---------- lanes that end in the middle of nowhere: a trodden path to the nearest road that belongs to the rest
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
def pieces():   # joined the same way as src/graph.js: an end within 6 m of another road joins it
    L=[np.array(r['p']).reshape(-1,2) for r in lines];par=list(range(len(L)))
    def f(i):
        while par[i]!=i:i=par[i]
        return i
    al=np.concatenate(L);own=np.repeat(range(len(L)),[len(x) for x in L])
    for a_,b_ in cKDTree(al).query_pairs(.7):par[f(own[a_])]=f(own[b_])   # points in common
    U=np.concatenate([x[:-1] for x in L]);DV=np.concatenate([x[1:]-x[:-1] for x in L]);ow=np.repeat(range(len(L)),[len(x)-1 for x in L]);LL=np.maximum((DV*DV).sum(1),1e-9)
    for i,a_ in enumerate(L):
        for e in(a_[0],a_[-1]):   # an end joins the one nearest road
            t=np.clip(((e-U)*DV).sum(1)/LL,0,1);m_=np.hypot(*(U+DV*t[:,None]-e).T);m_[ow==i]=99;j=m_.argmin()
            if m_[j]<6:par[f(i)]=f(ow[j])
    g={}
    for i in range(len(L)):g.setdefault(f(i),[]).append(i)
    return L,sorted(g.values(),key=lambda k:-sum(np.hypot(*np.diff(L[i],axis=0).T).sum() for i in k))
gx,gz=nx//2,nz//2;Q=lambda a:a[:nz:2,:nx:2];wetb=np.asarray(Image.open(O+'/shore.webp').convert('L').resize((gx,gz)))>40;hh=Q(HT);sy,sx=np.gradient(hh,2.);slo=np.hypot(sx,sy)
free=(Q(wdist)>.6)&~wetb&(slo<1.0);free|=Q(tar);ids=np.arange(gx*gz).reshape(gz,gx)
cost=1+slo*slo*16+np.where(Q(tar),0,.4)+np.where(Q(wdist)<3,.8,0)+np.where(Q(wdist)<1.8,3,0)
def edges():
    I,J_,V=[],[],[]
    for dj,di in((0,1),(1,0),(1,1),(1,-1)):
        a=ids[:gz-dj,max(0,-di):gx-max(0,di)];b=ids[dj:,max(0,di):gx+min(0,di)];ok=free.ravel()[a]&free.ravel()[b]&(np.abs(hh.ravel()[a]-hh.ravel()[b])<2.1);w=(cost.ravel()[a]+cost.ravel()[b])*math.hypot(di,dj);I.append(a[ok]);J_.append(b[ok]);V.append(w[ok])
    I,J_,V=map(np.concatenate,(I,J_,V));return coo_matrix((V,(I,J_)),(gx*gz,)*2).tocsr()
GR=edges();cell=lambda q:np.clip(((q[:,1]-Z0_)/2).astype(int),0,gz-1)*gx+np.clip(((q[:,0]-X0)/2).astype(int),0,gx-1);made=0;lost=set()
for _ in range(200):
    L,g=pieces();done=True;main=np.concatenate([np.concatenate([np.linspace(a,b,max(2,int(np.hypot(*(b-a))/2))) for a,b in zip(L[i][:-1],L[i][1:])]) for i in g[0]]);main=main[within(main[:,0],main[:,1],-8)];mc=np.unique(cell(main))
    mc=mc[~Q(under<top-1.5).ravel()[mc]]   # a bridge passing overhead is no junction
    for k in g[1:]:
        if k[0] in lost:continue
        pt=np.concatenate([np.concatenate([np.linspace(a,b,max(2,int(np.hypot(*(b-a))/2))) for a,b in zip(L[i][:-1],L[i][1:])]) for i in k]);pt=pt[within(pt[:,0],pt[:,1],-8)]
        if len(pt)<8:lost.add(k[0]);continue   # only a corner of it is inside the map
        src=np.unique(cell(pt));src=src[free.ravel()[src]]
        if not len(src):lost.add(k[0]);print('no ground under lane',pt.mean(0).round());continue
        D_,pre,_s=dijkstra(GR,directed=False,indices=src,return_predecessors=True,min_only=True,limit=900);e=mc[np.argmin(D_[mc])]
        if not np.isfinite(D_[e]):
            if 'dbg' in sys.argv:
                from scipy.spatial import cKDTree as KT
                d_,i_=KT(main).query(pt);j_=d_.argmin();np.savez(B+'/dbg.npz',free=free,hh=hh,D=D_,pt=pt,main=main);print('no way',len(pt),'closest',d_.min().round(1),pt[j_],main[i_[j_]],np.isfinite(D_).sum())
            lost.add(k[0]);print('no way for lane at',pt.mean(0).round(),'points',len(pt));continue
        way=[e]
        while pre[way[-1]]>=0:way.append(pre[way[-1]])
        way=np.array(way);xy=np.stack([way%gx*2+X0+1,way//gx*2+Z0_+1],1).astype(float)
        if len(xy)<2:   # the two already touch
            c0=xy[0];xy=np.stack([main[np.argmin(np.hypot(*(main-c0).T))],pt[np.argmin(np.hypot(*(pt-c0).T))]])
            if np.hypot(*(xy[1]-xy[0]))<1.2:xy[1]=pt[np.argsort(np.hypot(*(pt-xy[0]).T))[min(1,len(pt)-1)]]
        for _k in range(3):xy[1:-1]=(xy[:-2]+xy[1:-1]*2+xy[2:])/4
        keep=[0]
        for i in range(1,len(xy)):
            if np.hypot(*(xy[i]-xy[keep[-1]]))>5 or i==len(xy)-1:keep.append(i)
        ends=[main[np.argmin(np.hypot(*(main-xy[0]).T))],*xy[keep],pt[np.argmin(np.hypot(*(pt-xy[-1]).T))]];lines.append({'c':'track','w':3,'p':np.round(ends,1).ravel().tolist()});print('path',np.round(ends[0]),'->',np.round(ends[-1]),round(np.hypot(*np.diff(ends,axis=0).T).sum()),'m');made+=1;done=False;break
    if done:break
log('paths made',made,'pieces left',len(pieces()[1]))
# ---------- maps of the square, 1 m per dot, three grey pictures below each other: metres to a wall (0..8), metres to the tarmac's edge (-8..8), river bed (soft edge), trodden paths
pm=Image.new('L',(2*nx,2*nz));dr=ImageDraw.Draw(pm)
for r in lines[-made:] if made else []:
    q=[tuple((v-XZ)*2) for v in np.array(r['p']).reshape(-1,2)];dr.line(q,fill=255,width=6,joint='curve')
for yd in YARDS:dr.polygon([tuple((np.array(q)-XZ)*2) for q in yd['poly']],fill=225)
rb=Image.new('L',(2*nx,2*nz));dr=ImageDraw.Draw(rb)
for b in ground:
    k=b[4]==M['RiverBed'][0]
    for t in b[0][k]:dr.polygon([((p[0]-X0)*2,(p[2]-Z0_)*2) for p in t],fill=255)
h2=lambda im,sg:gaussian_filter(np.asarray(im,'f4')/255,sg)[::2,::2]
bed=h2(rb,7);mp=np.concatenate([np.clip(edt(idm[2::4,2::4]==0)-.5,0,8)*31,np.clip(sd*15.5+128,0,255),bed*255,h2(pm,2)*255]).astype('u1');Image.fromarray(mp).save(O+'/maps.webp',quality=70,method=6)
# phones: the same at 2 m per dot
sm_=[m.reshape(nz//2,2,nx//2,2).mean((1,3)) for m in np.split(mp.astype('f4'),4)];sm_[0]=np.minimum(sm_[0],5*31);Image.fromarray(np.concatenate(sm_).round().astype('u1')).save(O+'/maps_s.webp',quality=50,method=6)
# ---------- every house as a plain block, for the view from afar and from the air
tk=[]
for i,k in enumerate(KIND):
    if k in('tank','tank_blue','tank_white','stairhead'):
        q=IK==i;tk.append(np.concatenate([IP[q],IY[q][:,None],np.full((q.sum(),1),('tank','tank_blue','tank_white','stairhead').index(k))],1))
tk=np.concatenate(tk);dkb=np.concatenate([b[0][b[4]==M['BridgeSide'][0]] for b in build[:nshell] if 1]+[np.concatenate(deckP)]);dkb=dkb[np.linalg.norm(np.cross(dkb[:,1]-dkb[:,0],dkb[:,2]-dkb[:,0]),axis=1)>6];print('bridge pieces',len(dkb));CB={};cb=b'';cen=np.array([f.mean(0) for f in foot]);ti=np.floor(cen/T).astype(int);tt=np.floor(tk[:,[0,2]]/T).astype(int);sm=b''
for tx in range(TX0,TX1):
    for tz in range(TZ0,TZ1):
        q=np.flatnonzero((ti==[tx,tz]).all(1));k=np.flatnonzero((tt==[tx,tz]).all(1));o=np.array([(tx+.5)*T,(tz+.5)*T]);V=[]
        for i in q:
            f=foot[i];a2=np.sum(f[:,0]*np.roll(f[:,1],-1)-np.roll(f[:,0],-1)*f[:,1]);V.append(np.round(((f if a2>0 else f[::-1])-o)*10).astype('i4'))
        v=np.concatenate(V) if V else np.zeros((0,2),'i4');dv=np.diff(v,axis=0,prepend=np.zeros((1,2),'i4')).astype('<i2');u1=lambda a:a.astype('u1').tobytes();u2=lambda a:np.round(a).astype('<i2').view('u1').reshape(len(a),-1).T.tobytes() if len(a) else b''
        cb+=struct.pack('<HHH',len(q),len(v),len(k))+u1(np.array([len(x) for x in V]))+u2(np.array([(spec[i]['floor_z']-Z0)*20 for i in q]))+u1(np.array([min(255,spec[i]['storeys']*spec[i]['storey_h']*8) for i in q]))+u1(np.array([int(bool(spec[i]['roof_canopy']))+2*(spec[i]['parapet'] not in (None,'none')) for i in q]))+u1((wallc[q]*255).clip(0,255).T)+u1((sidec[q]*255).clip(0,255).T)+u1((roofp[q]*255).clip(0,255).T)+(dv.view('u1').reshape(len(v),-1).T.tobytes() if len(v) else b'')+b''.join(bytes(int(c in(1,2)) for c in (cls[first[i]:first[i]+cnt[i]] if sign_[i]>0 else np.roll(cls[first[i]:first[i]+cnt[i]][::-1],-1))) for i in q)
        w=tk[k];cb+=u2(np.stack([(w[:,0]-o[0])*10,w[:,1]*20,(w[:,2]-o[1])*10],1)) if len(k) else b'';cb+=u1(w[:,3]/360*256%256)+u1(w[:,4])
        h8=np.round((np.minimum(HT,low)[round(tz*T-Z0_):round(tz*T-Z0_)+129:8,round(tx*T-X0):round(tx*T-X0)+129:8]-.12+60)*50).astype('<u2');cb+=h8.view('u1').reshape(-1,2).T.tobytes()
        q=(np.floor(dkb.mean(1)[:,[0,2]]/T)==[tx,tz]).all(1);a=np.round((dkb[q].reshape(-1,3)-[o[0],0,o[1]])*[10,20,10]).astype('<i2');cb+=struct.pack('<H',len(a))+(a.view('u1').reshape(len(a),-1).T.tobytes() if len(a) else b'');CB[tx,tz]=cb;cb=b''
# in pieces of 2 x 2 tiles, tx first; the game fetches those near the player
tw=0
for a in range(TX0//2,(TX1+1)//2):
    for b in range(TZ0//2,(TZ1+1)//2):
        cb=b''.join(CB.get((tx,tz),b'') for tx in(2*a,2*a+1) for tz in(2*b,2*b+1));cb=gzip.compress(cb,9,mtime=0);tw+=len(cb);open(f'{O}/t/r{a}_{b}.bin','wb').write(cb)
log('town',tw,'maps',os.path.getsize(O+'/maps.webp'))
# ---------- the valley around the square, painted: 1024 dots over 5.6 km
LH=2800.;LN=1024;LS=LN/(2*LH);px=(np.arange(LN)+.5)/LS-LH;XX,ZZ=np.meshgrid(px,px);hz=Z(XX,-ZZ);gy,gx_=np.gradient(gaussian_filter(hz,1.5),1/LS);sl=np.hypot(gx_,gy);rg=np.random.default_rng(5);ns=lambda sg:(lambda a:(a-a.min())/(a.max()-a.min()))(gaussian_filter(rg.random((LN,LN)),sg,mode='wrap'))
pts=[];big=Image.new('L',(2*LN,2*LN));db=ImageDraw.Draw(big);wa=Image.new('L',(2*LN,2*LN));dw=ImageDraw.Draw(wa);be=Image.new('L',(2*LN,2*LN));de=ImageDraw.Draw(be);to=lambda a:[tuple(v) for v in (np.asarray(a)+LH)*2*LS]
for (cx,cy),fp,fz,h,col in json.load(open(FC)):
    x,zz=cx-E0,-(cy-N0)
    if max(abs(x),abs(zz))<LH:db.polygon(to(np.stack([np.array(fp)[:,0]+x,zz-np.array(fp)[:,1]],1)),fill=255);pts.append((x,zz))
for f in sorted(glob.glob(D+'gmesh/*.gmesh')):
    P,N,uv,tri,mi,s=gmesh(f)
    for i,nm in enumerate(s):
        if nm in('Water','RiverBed'):
            for t in P[tri[mi==i]]:
                if np.abs(t[:,[0,2]]).max()<LH+60:(dw if nm=='Water' else de).polygon(to(t[:,[0,2]]),fill=255)
hf=lambda im,s=.7:gaussian_filter(np.asarray(im,'f4')/255,s*2)[::2,::2];dens=np.clip(hf(big,9)*3.2,0,1);bl=hf(big,.8);wt_=hf(wa,1.0);bd=hf(be,1.2)
from scipy.spatial import cKDTree as _T
sd_=rg.uniform(-LH,LH,(5200,2));an=.35;Rm=np.array([[math.cos(an),-math.sin(an)],[math.sin(an),math.cos(an)]]);xz=np.stack([XX,ZZ],2).reshape(-1,2)@Rm;d2,cid=_T(sd_@Rm*[1,1.9]).query(xz*[1,1.9],k=2);cid0=cid[:,0].reshape(LN,LN);edge=(d2[:,1]-d2[:,0]).reshape(LN,LN)
fc=np.array([(.45,.50,.27),(.52,.52,.30),(.40,.48,.24),(.58,.54,.35),(.36,.45,.23),(.50,.47,.33),(.47,.54,.28)])[rg.integers(0,7,5200)][cid0]*(.93+.14*rg.random(5200)[cid0])[...,None]*np.where(edge<5,.86,1)[...,None]
hill=np.clip((sl-.16)*6+(hz-65)/50,0,1)[...,None];t1=ns(1.2);t2=ns(5);fo=np.array([.235,.31,.165])*(.72+.6*t1)[...,None]+np.array([.16,.13,.05])*np.clip((t2-.62)*5,0,1)[...,None]
dust=np.array([.60,.545,.45])*(.90+.2*ns(2))[...,None];cv_=fc*(1-hill)+fo*hill;cv_=cv_*(1-dens[...,None]*(1-hill))+dust*(dens[...,None]*(1-hill));gt=np.clip((ns(1.6)-.56)*7,0,1)[...,None]*(1-hill)*.55;cv_=cv_*(1-gt)+np.array([.33,.40,.22])*gt
rm_=Image.new('L',(4*LN,4*LN));dr=ImageDraw.Draw(rm_);rt=Image.new('L',(4*LN,4*LN));dt=ImageDraw.Draw(rt)
for r in RD:
    p=np.array(r['p']).reshape(-1,3);q=[tuple(v) for v in (np.stack([p[:,0]-E0,-(p[:,1]-N0)],1)+LH)*4*LS];(dt if r['cls']=='track' else dr).line(q,fill=255,width=max(3,round(r['w']*4*LS)))
q4=lambda im:gaussian_filter(np.asarray(im,'f4')/255,1.5)[::4,::4][...,None]
for m_,c_ in((q4(rt),(.62,.55,.43)),(bd[...,None],(.60,.585,.55)),(q4(rm_),(.40,.39,.385)),(wt_[...,None],(.27,.36,.35))):cv_=cv_*(1-np.clip(m_*1.25,0,1))+np.array(c_)*np.clip(m_*1.25,0,1)
cv_*=(1-.35*np.clip(gaussian_filter(bl,1.2)-0*bl,0,1))[...,None];Image.fromarray((cv_*255).clip(0,255).astype('u1')).save(O+'/land.webp',quality=62,method=6);man['land']=LH;log('land',os.path.getsize(O+'/land.webp'))
for r in lines:q=np.round(np.array(r['p']).reshape(-1,2)*10).astype(int);r['p']=np.r_[q[:1],np.diff(q,axis=0)].ravel().tolist()   # first point, then steps, in decimetres
json.dump({'d':lines},open(O+'/roads.json','w'),separators=(',',':'));json.dump(man,open(O+'/world.json','w'),separators=(',',':'))
for f in('far','water'):tot[f]=os.path.getsize(f'{O}/{f}.bin')
log('done',dict(tot),'water',len(wt),'roads',len(lines))
