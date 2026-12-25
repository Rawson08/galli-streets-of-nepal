"""Modelling kit of the landmarks: boxes with bevels, tubes, turned shapes, walls with real openings; then baked shade (ambient occlusion) and packing.
Frame: x east, y up, z south, metres. at(x,y,z,yaw): +z of the new frame points along heading yaw (0 = south), +x is to the right for someone who looks at that face."""
import numpy as np,math,json,gzip,sys
from contextlib import contextmanager
SURF=[2.0,3.0,4.04,2.0,2.0,1.92,2.0,2.5,1.0,1.12,2.16,.8,4.0,2.1,2.14]
PL,CO,AS,AP,GR,PV,GS,BR,BB,CI,PB,TI,DG,SG,FF,AT=range(16)   # plaster concrete asphalt smooth-tarmac gravel pavers grass brick running-bond corrugated pebbles tile-band dry-ground sand forest-floor | 15 = picture sheet
def M(lay,rgb,rough=.85,metal=0,em=0,cell=None,k=1):
    if isinstance(rgb,int):rgb=((rgb>>16)&255,(rgb>>8)&255,rgb&255)
    return dict(l=lay,c=tuple(min(255,v*k) for v in rgb),r=rough,m=metal,e=em,cell=cell)
def P_(cell,em=0,rough=.55,rgb=(255,255,255)):return M(AT,rgb,rough,0,em,cell)
def mul(m,k):return {**m,'c':tuple(max(0,min(255,v*k)) for v in m['c'])}
class Kit:
    def __init__(s,site,cells,ctr=None):
        s.d=json.load(open(site));s.H=np.array(s.d['H'],float).reshape(s.d['n'],-1);s.U=np.array(s.d['U'],float).reshape(s.d['n'],-1);s.sheet=cells;s.cells=cells['cells'];s.x0,s.z0=ctr or (s.d['x'],s.d['z']);s.y0=round(float(s.g(s.x0,s.z0)),1)
        s.T=np.eye(4);s.ch={};s.cur=('base',0);s.walls=[];s.rng=np.random.default_rng(5);s.noao=False;s.lean=False
    def g(s,x,z,low=False):
        H=s.U if low else s.H;a=np.clip(x-s.d['x']+s.d['r'],0,s.d['n']-1.001);b=np.clip(z-s.d['z']+s.d['r'],0,s.d['n']-1.001);i,j=int(a),int(b);f,g=a-i,b-j;h=lambda q,p:H[min(p,s.d['n']-1),min(q,s.d['n']-1)];return float((h(i,j)*(1-f)+h(i+1,j)*f)*(1-g)+(h(i,j+1)*(1-f)+h(i+1,j+1)*f)*g)
    def R(s,a=0,b=1):return float(s.rng.uniform(a,b))
    @contextmanager
    def at(s,x=0,y=0,z=0,yaw=0,pitch=0,roll=0,sc=1):
        o=s.T;c,n=math.cos(yaw),math.sin(yaw);A=np.array([[c,0,n,x],[0,1,0,y],[-n,0,c,z],[0,0,0,1.]])
        if pitch:c,n=math.cos(pitch),math.sin(pitch);A=A@np.array([[1,0,0,0],[0,c,-n,0],[0,n,c,0],[0,0,0,1.]])
        if roll:c,n=math.cos(roll),math.sin(roll);A=A@np.array([[c,-n,0,0],[n,c,0,0],[0,0,1,0],[0,0,0,1.]])
        if sc!=1:A=A@np.diag([sc,sc,sc,1.])
        s.T=o@A
        try:yield s
        finally:s.T=o
    @contextmanager
    def level(s,lv,name=None):
        o=s.cur;s.cur=(name or o[0],lv)
        try:yield s
        finally:s.cur=o
    def world(s,x,y,z):return tuple((s.T@np.array([x,y,z,1.]))[:3])
    def add(s,P,N,UV,m):
        """P,N (n,3,3) local, UV (n,3,2): metres, or picture pixels for the sheet"""
        P=np.asarray(P,float).reshape(-1,3,3);N=np.asarray(N,float).reshape(-1,3,3);R=s.T[:3,:3];W=P@R.T+s.T[:3,3];Q=N@R.T;Q/=np.linalg.norm(Q,axis=2,keepdims=True)+1e-12
        s.ch.setdefault(s.cur,[]).append((W,Q,np.asarray(UV,float).reshape(-1,3,2),np.tile([*m['c'],m['l'],m['r']*255,m['m']*255,m['e']*255,0 if m.get('na') or s.noao else 1],(len(P),1))))
    def uv(s,P,n):
        P=np.asarray(P,float);a=np.abs(n);x,y,z=P[...,0],P[...,1],P[...,2]
        return np.stack([x,z],-1) if a[1]>.7 else np.stack([z,-y],-1) if a[0]>a[2] else np.stack([x,-y],-1)
    def cuv(s,cell,sub=(0,0,1,1)):   # corners a b c d = bottom left, bottom right, top right, top left
        x,y,w,h=s.cells[cell];i=1.2;X=lambda t:x+i+(w-2*i)*t;Y=lambda t:y+h-i-(h-2*i)*t;u0,v0,u1,v1=sub;return np.array([[X(u0),Y(v0)],[X(u1),Y(v0)],[X(u1),Y(v1)],[X(u0),Y(v1)]])
    def quad(s,a,b,c,d,m,n=None,sub=(0,0,1,1),two=False):
        V=np.array([a,b,c,d],float);f=np.cross(V[2]-V[0],V[3]-V[1]);L=np.linalg.norm(f)
        if L<1e-9:return
        f/=L;NN=np.tile(f,(4,1)) if n is None else np.asarray(n,float).reshape(-1,3)*np.ones((4,1));U=s.cuv(m['cell'],sub) if m['l']==AT else s.uv(V,f);I=[[0,1,2],[0,2,3]]
        s.add(V[I],NN[I],U[I],m)
        if two:I=[[2,1,0],[3,2,0]];s.add(V[I],-NN[I] if n is None else NN[I],U[I],m)
    def tri(s,a,b,c,m,n=None):
        V=np.array([a,b,c],float);f=np.cross(V[1]-V[0],V[2]-V[0]);f/=np.linalg.norm(f)+1e-12;NN=np.tile(f,(3,1)) if n is None else np.array(n,float);U=np.tile(s.cuv(m['cell'])[0]+3,(3,1)) if m['l']==AT else s.uv(V,f);s.add(V[None],NN[None],U[None],m)
    def box(s,x0,y0,z0,x1,y1,z1,m,b=0,f='fkrltb',top=None):
        """faces: f front(+z) k back r right(+x) l left t top b bottom. b = bevel"""
        t=top or m
        if s.lean and s.cur[0] not in('mast','police') and (s.cur[1]==0 or max(x1-x0,y1-y0,z1-z0)>.6):b=0   # busy places: no rounded edges on trims, sills and kerbs
        if b<=0:
            if 'f' in f:s.quad((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1),m)
            if 'k' in f:s.quad((x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0),m)
            if 'r' in f:s.quad((x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),m)
            if 'l' in f:s.quad((x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0),m)
            if 't' in f:s.quad((x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0),t)
            if 'b' in f:s.quad((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1),m)
            return
        lo=np.array([x0,y0,z0],float);hi=np.array([x1,y1,z1],float);b=min(b,*(hi-lo)*.45);p=lambda sx,sy,sz,ax:np.array([(hi if q>0 else lo)[i]-(0 if i==ax else b*q) for i,q in enumerate((sx,sy,sz))])
        E=np.eye(3);quads=[]
        for ax in range(3):
            u,v=(ax+1)%3,(ax+2)%3
            for q in(1,-1):
                c=[]
                for a,e in((-1,-1),(1,-1),(1,1),(-1,1)):
                    k=[0,0,0];k[ax]=q;k[u]=a;k[v]=e;c.append(p(*k,ax))
                if q<0:c=c[::-1]
                if ax==1 and q<0 and 'b' not in f:continue
                s.quad(*c,t if ax==1 and q>0 else m,n=E[ax]*q)
        for ax in range(3):   # edges run along ax
            u,v=(ax+1)%3,(ax+2)%3
            for a in(1,-1):
                for e in(1,-1):
                    if 'b' not in f and ((u==1 and a<0) or (v==1 and e<0)):continue
                    k=[0,0,0];k[u]=a;k[v]=e;A=[];B=[]
                    for q in(-1,1):k[ax]=q;A.append(p(*k,u));B.append(p(*k,v))
                    V=[A[0],A[1],B[1],B[0]];nn=[E[u]*a,E[u]*a,E[v]*e,E[v]*e]
                    if np.dot(np.cross(V[2]-V[0],V[3]-V[1]),nn[0]+nn[2])<0:V=V[::-1];nn=nn[::-1]
                    s.quad(*V,m,n=np.array(nn))
        for sx in(1,-1):
            for sy in(1,-1):
                if sy<0 and 'b' not in f:continue
                for sz in(1,-1):
                    V=[p(sx,sy,sz,i) for i in range(3)];nn=[E[0]*sx,E[1]*sy,E[2]*sz]
                    if np.dot(np.cross(V[1]-V[0],V[2]-V[0]),sum(nn))<0:V=V[::-1];nn=nn[::-1]
                    s.tri(*V,m,n=nn)
    def tube(s,pts,r,m,n=8,cap=True):
        P=np.array(pts,float);k=len(P);r=np.broadcast_to(np.asarray(r,float),k);D=np.gradient(P,axis=0) if k>2 else np.tile(P[1]-P[0],(2,1));D/=np.linalg.norm(D,axis=1,keepdims=True)+1e-9;up=np.array([0,1.,0]) if abs(D[0,1])<.9 else np.array([1.,0,0]);A=[];Ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
        for i in range(k):
            u=np.cross(up,D[i]);u/=np.linalg.norm(u)+1e-9;v=np.cross(D[i],u);A.append([(u*math.cos(t)+v*math.sin(t)) for t in np.linspace(0,2*math.pi,n,endpoint=False)]);up=v
        A=np.array(A)
        T,N,U=[],[],[]
        for i in range(k-1):
            for j in range(n):
                q=(j+1)%n;V=[P[i]+A[i,j]*r[i],P[i]+A[i,q]*r[i],P[i+1]+A[i+1,q]*r[i+1],P[i+1]+A[i+1,j]*r[i+1]];nn=[A[i,j],A[i,q],A[i+1,q],A[i+1,j]];c=2*math.pi*max(r[i],.02)/n;uu=[[j*c,-Ln[i]],[(j+1)*c,-Ln[i]],[(j+1)*c,-Ln[i+1]],[j*c,-Ln[i+1]]]
                for t in((0,1,2),(0,2,3)):T.append([V[a] for a in t]);N.append([nn[a] for a in t]);U.append([uu[a] for a in t])
        if cap:
            for i,sg in((0,-1),(k-1,1)):
                if r[i]<.004:continue
                for j in range(1,n-1):
                    a=[0,j,j+1] if sg>0 else [0,j+1,j];T.append([P[i]+A[i,q]*r[i] for q in a]);N.append([D[i]*sg]*3);U.append([[A[i,q]@A[i,0]*r[i],A[i,q]@A[i,n//4]*r[i]] for q in a])
        if m['l']==AT:U=np.tile(s.cuv(m['cell'])[0]+4,(len(T),3,1))
        s.add(T,N,U,m)
    def lathe(s,prof,m,n=16,x=0,z=0,a0=0,a1=2*math.pi,hard=.6,mats=None,flat=False):
        """prof = [(radius, height)..] from bottom to top, outside faces out"""
        A=np.linspace(a0,a1,n+1);T,N,U=[],[],[];Pn=[]
        for (r0,y0),(r1,y1) in zip(prof,prof[1:]):l=math.hypot(r1-r0,y1-y0) or 1;Pn.append(((y1-y0)/l,-(r1-r0)/l))
        for i,((r0,y0),(r1,y1)) in enumerate(zip(prof,prof[1:])):
            if math.hypot(r1-r0,y1-y0)<1e-6:continue
            def nn(j,o):
                if 0<=o<len(Pn) and Pn[j][0]*Pn[o][0]+Pn[j][1]*Pn[o][1]>hard:q=(Pn[j][0]+Pn[o][0],Pn[j][1]+Pn[o][1]);l=math.hypot(*q);return(q[0]/l,q[1]/l)
                return Pn[j]
            n0,n1=nn(i,i-1),nn(i,i+1);T,N,U=[],[],[];up=abs(Pn[i][1])>.7
            for j in range(n):
                a,b=A[j],A[j+1];mid=(a+b)/2;f=lambda t,r,y:(x+math.sin(t)*r,y,z+math.cos(t)*r);fn=lambda t,q:(math.sin(mid if flat else t)*q[0],q[1],math.cos(mid if flat else t)*q[0]);V=[f(a,r0,y0),f(b,r0,y0),f(b,r1,y1),f(a,r1,y1)];q=[fn(a,n0),fn(b,n0),fn(b,n1),fn(a,n1)];R_=max(r0,r1);uu=[[p[0],p[2]] for p in V] if up else [[a*R_,-y0],[b*R_,-y0],[b*R_,-y1],[a*R_,-y1]]
                for t in((0,1,2),(0,2,3)):
                    if (t==(0,1,2) and r0<1e-5) or (t==(0,2,3) and r1<1e-5):continue
                    T.append([V[k] for k in t]);N.append([q[k] for k in t]);U.append([uu[k] for k in t])
            mm=mats[i] if mats else m
            if mm['l']==AT:U=np.tile(s.cuv(mm['cell'])[0]+4,(len(T),3,1))
            s.add(T,N,U,mm)
    def prism(s,poly,y0,y1,m,top=None,bottom=False,sides=True):
        """poly = [(x,z)..] any order; y may be functions of (x,z)"""
        p=[tuple(q) for q in poly];ar=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))
        if ar>0:p=p[::-1]   # so that the outside is on the right hand
        Y0=y0 if callable(y0) else lambda x,z:y0;Y1=y1 if callable(y1) else lambda x,z:y1
        if sides:
            for i,a in enumerate(p):b=p[(i+1)%len(p)];s.quad((b[0],Y0(*b),b[1]),(a[0],Y0(*a),a[1]),(a[0],Y1(*a),a[1]),(b[0],Y1(*b),b[1]),m) if 0 else s.quad((a[0],Y0(*a),a[1]),(b[0],Y0(*b),b[1]),(b[0],Y1(*b),b[1]),(a[0],Y1(*a),a[1]),m)
        import shapely.geometry as sg,shapely.ops as so
        if top is not False:
            for t in ears(p):s.tri(*[(q[0],Y1(*q),q[1]) for q in t],top or m)
            if bottom:
                for t in ears(p):s.tri(*[(q[0],Y0(*q),q[1]) for q in t[::-1]],m)
    # ---- a wall with openings: x 0..w, y y0..y1, outside = +z, at depth z
    def wall(s,w,y0,y1,holes,m,z=0,x0=0,skip=None):
        X=sorted({x0,w,*[round(min(w,max(x0,v)),4) for h in holes for v in h[:2]]});Y=sorted({y0,y1,*[round(min(y1,max(y0,v)),4) for h in holes for v in h[2:4]]})
        for j in range(len(Y)-1):
            run=None
            for i in range(len(X)):
                solid=i<len(X)-1 and not any(h[0]<=(X[i]+X[i+1])/2<=h[1] and h[2]<=(Y[j]+Y[j+1])/2<=h[3] for h in holes)
                if solid and run is None:run=X[i]
                if not solid and run is not None:s.quad((run,Y[j],z),(X[i],Y[j],z),(X[i],Y[j+1],z),(run,Y[j+1],z),m);run=None
    def reveal(s,a,b,c,d,dep,m,z=0,bottom=True):   # the four inner faces of an opening
        s.quad((a,c,z),(a,c,z-dep),(a,d,z-dep),(a,d,z),m);s.quad((b,c,z-dep),(b,c,z),(b,d,z),(b,d,z-dep),m);s.quad((a,d,z-dep),(b,d,z-dep),(b,d,z),(a,d,z),mul(m,.9))
        if bottom:s.quad((a,c,z),(b,c,z),(b,c,z-dep),(a,c,z-dep),m)
    # a solid thing the player cannot walk through: polygon in the present frame
    def solid(s,poly,y0,h):
        W=[s.world(x,0,z) for x,z in poly];Q=[(p[0],p[2]) for p in W];Q+=[((a[0]+b[0])/2,(a[1]+b[1])/2) for a,b in zip(Q,Q[1:]+Q[:1])]+[(sum(q[0] for q in Q)/len(Q),sum(q[1] for q in Q)/len(Q))]
        s.walls.append([round(y0,2),round(h,2),[round(v,2) for p in W for v in(p[0],p[2])]]+([1] if y0-max(s.g(*q) for q in Q)>2.1 else []))   # 1 = high above the ground: one walks and rides under it
    def solidbox(s,x0,z0,x1,z1,h,y=None):
        c=s.world((x0+x1)/2,0,(z0+z1)/2);s.solid([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],s.g(c[0],c[2]) if y is None else y,h)
def ears(p):
    p=list(p);out=[];cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);g=0
    while len(p)>3 and g<9999:
        g+=1;hit=False
        for i in range(len(p)):
            a,b,c=p[i-1],p[i],p[(i+1)%len(p)]
            if cr(a,b,c)>=-1e-9:continue
            if any(q not in(a,b,c) and cr(a,b,q)<=0 and cr(b,c,q)<=0 and cr(c,a,q)<=0 for q in p):continue
            out.append((a,b,c));p.pop(i);hit=True;break
        if not hit:break
    out.append(tuple(p[:3]));return out
# ---------------------------------------------------------------- shade and packing
def split(P,A,L):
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
def shade(P,N,scene,rays=40):
    """how open each corner of each triangle is, 0..1"""
    c=P.mean(1,keepdims=True);O=P+(c-P)*np.minimum(.3,.35/(np.linalg.norm(c-P,axis=2,keepdims=True)+1e-6))+N*.02;K=np.concatenate([np.round(P*100),np.round(N*8)],2).reshape(-1,6).astype(np.int32);_,first,inv=np.unique(K,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
    o=O.reshape(-1,3)[first];n=N.reshape(-1,3)[first];acc=np.zeros(len(o));wt=0;t=np.where(np.abs(n[:,:1])<.8,[[1.,0,0]],[[0,1.,0]]);u=np.cross(t,n);u/=np.linalg.norm(u,axis=1,keepdims=True)+1e-9;v=np.cross(n,u);ga=2.399963
    for i in range(rays):
        r=math.sqrt((i+.5)/rays);a=i*ga;h=math.sqrt(max(0,1-r*r));d=u*(r*math.cos(a))+v*(r*math.sin(a))+n*h
        for far,w in((.9,.35),(3.2,.35),(12,.3)):
            q=scene.run(o.astype('f4'),d.astype('f4'),dists=np.full(len(o),far,'f4'),query='OCCLUDED');acc+=w*(np.asarray(q)==-1)
    return (acc/rays)[inv].reshape(-1,3)
def pack(k,out,pid,cut=(4.6,3,3,9)):
    if k.lean:cut=(9,5,4,12)
    from embreex import rtcore_scene as rs;from embreex.mesh_construction import TriangleMesh
    allP=[];
    for (nm,lv),L in k.ch.items():
        for W,Q,U,A in L:
            if lv<3 and A[0,3]!=AT:allP.append(W)
            elif lv<3:
                pass
    # the ground and the neighbours throw shade too
    n=k.d['n'];r=k.d['r'];gx=np.arange(n)+k.d['x']-r;gz=np.arange(n)+k.d['z']-r;X,Zz=np.meshgrid(gx,gz);V=np.stack([X,k.H,Zz],2);a,b,c,d=V[:-1,:-1],V[:-1,1:],V[1:,:-1],V[1:,1:];gt=np.concatenate([np.stack([a,c,b],2).reshape(-1,3,3),np.stack([b,c,d],2).reshape(-1,3,3)]);gt[...,1]-=.03;allP.append(gt)
    import shapely.geometry as sg;mine=[sg.Polygon(np.array(w[2]).reshape(-1,2)).buffer(0) for w in k.walls if w[1]>1.5]
    for q in k.d['polys']:
        if q['h']<1.5:continue
        v=np.array(q['v']).reshape(-1,2);po=sg.Polygon(v).buffer(0)
        if any(po.intersects(w) and po.intersection(w).area>.5 for w in mine) or any(po.contains(sg.Point(h)) for h in k.hide):continue
        w=np.roll(v,-1,0);y0,y1=q['y']-1,q['y']+q['h'];A=np.stack([v[:,0],np.full(len(v),y0),v[:,1]],1);B=np.stack([w[:,0],np.full(len(v),y0),w[:,1]],1);C=B.copy();C[:,1]=y1;D=A.copy();D[:,1]=y1;allP.append(np.stack([A,B,C],1));allP.append(np.stack([A,C,D],1))
    T=np.concatenate(allP).astype('f4');sc=rs.EmbreeScene();TriangleMesh(sc,T)
    blob=b'';chunks=[];tot=0
    for (nm,lv),L in sorted(k.ch.items(),key=lambda t:(t[0][1],t[0][0])):
        P=np.concatenate([l[0] for l in L]);N=np.concatenate([l[1] for l in L]);U=np.concatenate([l[2] for l in L]);A=np.concatenate([l[3] for l in L])
        f=A[:,7]>.5;S1=split(P[f],[N[f],U[f],A[f]],cut[lv]) if f.any() else [x[f] for x in(P,N,U,A)];P,N,U,A=[np.concatenate([a,b[~f]]) for a,b in zip(S1,(P,N,U,A))];ao=shade(P,N,sc);ao=np.where(A[:,7:8]>.5,np.clip(ao*1.12,.22,1)**.85,.95);n=len(P);c0=(P.reshape(-1,3).min(0)+P.reshape(-1,3).max(0))/2;rad=float(np.linalg.norm(P.reshape(-1,3)-c0,axis=1).max())
        o=np.array([k.x0,k.y0,k.z0]);q=np.round((P-o)*200).reshape(-1,3);assert np.abs(q).max()<32767
        at=np.repeat(A[:,3]==AT,3);uv=U.reshape(-1,2).copy();W,Hh=k.sheet['W'],k.sheet['H'];tr=~A[:,3].astype(int).__eq__(AT)
        S=np.array(SURF+[1])[A[:,3].astype(int)];sh=np.floor(U.min(1)/S[:,None])*S[:,None];sh[A[:,3]==AT]=0;uv-=np.repeat(sh,3,0)
        uv=np.where(at[:,None],uv/[W,Hh]*32000,np.clip(uv*400,-32000,32000)).round();nn=np.round(N.reshape(-1,3)*127);C=np.repeat(A,3,0)
        if getattr(k,'dirt',None):C=k.dirt(P.reshape(-1,3),N.reshape(-1,3),C.astype(float))   # colour per corner: rain marks on old walls
        row=np.concatenate([q,uv,nn,C[:,:4].round(),ao.reshape(-1,1).__mul__(255).round(),C[:,4:7].round()],1).astype(np.int32);u,fi,ix=np.unique(row,axis=0,return_index=True,return_inverse=True);ix=ix.ravel()
        # vertices in the order of first use
        order=np.argsort(fi);rk=np.empty_like(order);rk[order]=np.arange(len(order));u=u[order];ix=rk[ix].astype(np.int64);t=ix.reshape(-1,3);t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];ix=t.ravel()
        nv=len(u);b=b''
        for c in range(5):d=np.diff(u[:,c],prepend=0).astype(np.int64)&65535;b+=(d&255).astype('u1').tobytes()+(d>>8).astype('u1').tobytes()
        for c in range(5,8):b+=u[:,c].astype('i1').tobytes()
        for c in range(8,16):b+=np.clip(u[:,c],0,255).astype('u1').tobytes()
        d=np.diff(ix,prepend=0);zz=((d<<1)^(d>>63)).astype(np.uint32)
        for q_ in range(3):b+=((zz>>(8*q_))&255).astype('u1').tobytes()
        chunks.append(dict(n=nm,l=lv,o=len(blob),v=nv,t=len(t),c=[round(float(x),1) for x in c0],r=round(rad,1)));blob+=b;tot+=len(t);print(f'  {pid} {nm}/{lv}: {len(t)} tris {nv} verts r {rad:.0f}')
    z=gzip.compress(blob,9);open(f'{out}/{pid}.bin','wb').write(z);print(pid,'tris',tot,'KB',len(z)//1024)
    return dict(id=pid,x=k.x0,y=k.y0,z=k.z0,b=len(z),ch=chunks)
