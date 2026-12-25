# Small modelling kit: rounded boxes, tubes, turned parts, sheets and stickers with colour, wear and soft shade stored in every corner.
# Frame while building: x = ahead, y = left, z = up. The file is written with y = up, z = right, like the driving models.
import bpy, numpy as np, json, struct, math, os
HERE=os.path.dirname(os.path.abspath(__file__)); ATL=json.load(open(HERE+'/rects.json'))
rng=np.random.default_rng(5)
A=lambda *v:np.array(v,float)
def lin(h):
    c=np.array([(h>>16)&255,(h>>8)&255,h&255])/255.; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def T(x=0,y=0,z=0): m=np.eye(4); m[:3,3]=x,y,z; return m
def rot(ax,deg):
    a=math.radians(deg); u=nrm(A(*ax)) if not isinstance(ax,str) else A(*[float(ax==k) for k in'xyz']); K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]); m=np.eye(4); m[:3,:3]=np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K; return m
def frame(o,z,up=(0,0,1)):
    # local z looks along `z`, local y as near to `up` as possible
    z=nrm(A(*z)); x=np.cross(A(*up),z); x=nrm(x) if np.linalg.norm(x)>1e-6 else A(0,1,0); m=np.eye(4); m[:3,0]=x; m[:3,1]=np.cross(z,x); m[:3,2]=z; m[:3,3]=o; return m
def uvr(name,flip=False):
    x,y,w,h=ATL['r'][name]; return (x+1)/ATL['W'],(y+1)/ATL['H'],(x+w-1)/ATL['W'],(y+h-1)/ATL['H']
_w=uvr('white'); WHITE=((_w[0]+_w[2])/2,(_w[1]+_w[3])/2)
KIND=dict(plain=0,paint=1,screen=2,cloth=3,skin=4,fabric=5,rubber=6,vinyl=7,glow=8,mirror=9)
class Mesh:
    def __init__(s): s.V=[];s.N=[];s.F=[];s.C=[];s.M=[];s.U=[];s.n=0;s.occ=[]
    def add(s,V,N,F,col=0x808080,r=.6,m=0.,w=0.,k='plain',uv=None,at=None,occ=True,wear=None):
        if wear is not None:w=wear
        V=np.asarray(V,float);N=nrm(np.asarray(N,float));F=np.asarray(F,int)
        if at is not None:
            R=at[:3,:3];V=V@R.T+at[:3,3];N=nrm(N@np.linalg.inv(R))
            if np.linalg.det(R)<0:F=F[:,::-1]
        n=len(V);c=lin(col) if isinstance(col,int) else np.asarray(col,float);c=np.broadcast_to(c,(n,3)).copy()
        M=np.zeros((n,4));M[:,0]=r;M[:,1]=m;M[:,2]=w;M[:,3]=KIND[k]
        U=np.broadcast_to(np.array(WHITE),(n,2)).copy() if uv is None else np.asarray(uv,float)
        s.V.append(V);s.N.append(N);s.F.append(F+s.n);s.C.append(c);s.M.append(M);s.U.append(U);s.occ.append(np.full(len(F),occ));s.n+=n
    def get(s): return dict(V=np.concatenate(s.V),N=np.concatenate(s.N),F=np.concatenate(s.F),C=np.concatenate(s.C),M=np.concatenate(s.M),U=np.concatenate(s.U),occ=np.concatenate(s.occ))
    # ---- shapes
    def box(s,sx,sy,sz,at=None,r=.004,seg=1,sub=.09,mg=.006,wear=1.,ro=.6,**k):
        h=A(sx,sy,sz)/2;r=min(r,h.min()*.98);L=[]
        for a in range(3):
            q=h[a]-r;c=list(np.linspace(q,h[a],seg+2)[1:]);inner=[q]
            if q>mg*2.5: inner=[*np.linspace(0,q-mg,max(2,int(math.ceil((q-mg)/sub))+1)),q]
            else: inner=[0,q] if q>1e-5 else [0]
            p=np.array(inner+c);L.append(np.concatenate([-p[:0:-1],p]))
        for a in range(3):
            b,d=(a+1)%3,(a+2)%3;U,W=np.meshgrid(L[b],L[d],indexing='ij');nu,nv=U.shape
            for sg in(1,-1):
                P=np.zeros((nu*nv,3));P[:,a]=sg*h[a];P[:,b]=U.ravel();P[:,d]=W.ravel();q=np.clip(P,-(h-r),h-r);dv=P-q;n=nrm(dv);e=(np.abs(P)>h-r+1e-7).sum(1)>=2
                i=(np.arange(nu-1)[:,None]*nv+np.arange(nv-1)).ravel();F=np.concatenate([np.stack([i,i+nv,i+nv+1],1),np.stack([i,i+nv+1,i+1],1)])
                if sg<0:F=F[:,::-1]
                s.add(q+r*n,n,F,w=e*wear,at=at,r=ro,**k)
    def tube(s,P,R=.01,n=8,closed=False,cap=True,at=None,wear=0.,sq=1.,**k):
        P=np.asarray(P,float);m=len(P);R=np.broadcast_to(np.asarray(R,float),(m,));D=nrm(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else nrm(np.gradient(P,axis=0))
        u=np.cross(D[0],A(0,0,1));u=nrm(u) if np.linalg.norm(u)>.05 else A(0,1,0);Us=[]
        for d in D: u=nrm(u-d*(u@d));Us.append(u)
        Us=np.array(Us);Ws=np.cross(D,Us)
        if closed:   # spread the twist
            tw=math.atan2(np.cross(Us[-1],Us[0])@D[0],Us[-1]@Us[0]);a=np.linspace(0,tw,m)[:,None];Us,Ws=Us*np.cos(a)+Ws*np.sin(a),Ws*np.cos(a)-Us*np.sin(a)
        th=np.linspace(0,2*np.pi,n,endpoint=False);nn=Us[:,None]*np.cos(th)[None,:,None]+Ws[:,None]*np.sin(th)[None,:,None]*sq;V=P[:,None]+nn*R[:,None,None];g=0 if closed else 1
        i,j=np.meshgrid(np.arange(m-g),np.arange(n),indexing='ij');i=i.ravel();j=j.ravel();i2=(i+1)%m;j2=(j+1)%n;F=np.concatenate([np.stack([i*n+j,i2*n+j2,i2*n+j],1),np.stack([i*n+j,i*n+j2,i2*n+j2],1)])
        V=V.reshape(-1,3);N=nrm(nn).reshape(-1,3);col=k.pop('col',0x808080)
        if callable(col): col=col(np.repeat(np.linspace(0,1,m),n),np.tile(th,m))
        s.add(V,N,F,at=at,w=wear,col=col,**k)
        if cap and not closed:
            c0=col if isinstance(col,int) else np.asarray(col)[0]
            for e,sg in((0,-1),(m-1,1)):
                V2=np.concatenate([V[e*n:e*n+n],P[e:e+1]+D[e]*sg*R[e]*.35]);N2=np.concatenate([nrm(nn[e]+D[e]*sg*.8),D[e:e+1]*sg]);q=np.arange(n);F2=np.stack([q,(q+1)%n,np.full(n,n)],1)
                s.add(V2,N2,F2 if sg>0 else F2[:,::-1],at=at,w=wear,col=c0,**k)
    def lathe(s,prof,n=24,at=None,sharp=38,wear=0.,**k):
        P=np.asarray(prof,float);d=np.diff(P,axis=0);sn=nrm(np.stack([d[:,1],-d[:,0]],1));th=np.linspace(0,2*np.pi,n+1);c,q=np.cos(th),np.sin(th)
        for i in range(len(d)):
            n0=n1=sn[i]
            if i and sn[i]@sn[i-1]>math.cos(math.radians(sharp)):n0=nrm(sn[i]+sn[i-1])
            if i+1<len(d) and sn[i]@sn[i+1]>math.cos(math.radians(sharp)):n1=nrm(sn[i]+sn[i+1])
            V=[];N=[]
            for p,m in((P[i],n0),(P[i+1],n1)):V.append(np.stack([p[0]*c,p[0]*q,np.full(n+1,p[1])],1));N.append(np.stack([m[0]*c,m[0]*q,np.full(n+1,m[1])],1))
            j=np.arange(n);o=n+1;s.add(np.concatenate(V),np.concatenate(N),np.concatenate([np.stack([j,j+1,j+o+1],1),np.stack([j,j+o+1,j+o],1)]),at=at,w=wear,**k)
    def sheet(s,fn,nu,nv,flip=False,at=None,col=0x808080,w=0.,uv=None,**k):
        u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij');P=fn(u,v);P=np.stack([np.broadcast_to(p,u.shape) for p in P],-1).astype(float) if isinstance(P,tuple) else P
        n=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1));n=nrm(n);i=(np.arange(nu-1)[:,None]*nv+np.arange(nv-1)).ravel();F=np.concatenate([np.stack([i,i+nv,i+nv+1],1),np.stack([i,i+nv+1,i+1],1)])
        if flip:F=F[:,::-1];n=-n
        if callable(col):col=col(u.ravel(),v.ravel())
        if callable(w):w=w(u.ravel(),v.ravel())
        if uv is not None:uv=np.stack([uv[0]+(uv[2]-uv[0])*u.ravel(),uv[1]+(uv[3]-uv[1])*v.ravel()],1)
        s.add(P.reshape(-1,3),n.reshape(-1,3),F,at=at,col=col,w=w,uv=uv,**k)
    def ball(s,c,rr,nu=8,nv=6,bump=0.,sc=(1,1,1),at=None,col=0x808080,**k):
        u,v=np.meshgrid(np.linspace(0,2*np.pi,nu+1),np.linspace(0,np.pi,nv+1),indexing='ij');q=1+bump*np.cos(u*nu/2)*np.sin(v) if bump else 1.
        d=np.stack([np.sin(v)*np.cos(u),np.sin(v)*np.sin(u),np.cos(v)],-1);P=d*A(*sc)*rr*(q[...,None] if bump else 1)+A(*c);i=(np.arange(nu)[:,None]*(nv+1)+np.arange(nv)).ravel();F=np.concatenate([np.stack([i,i+nv+2,i+nv+1],1),np.stack([i,i+1,i+nv+2],1)])
        s.add(P.reshape(-1,3),nrm(d/A(*sc)).reshape(-1,3),F,at=at,col=col,**k)
    # a picture from the sheet, lying in the local xy plane, x to the right and y up when seen from +z
    def pic(s,name,w,h,at,off=.0008,uv=None,r=.5,k='plain',col=0xffffff,nx=1,bend=None,**kw):
        U=uvr(name) if uv is None else uv;x=np.linspace(-.5,.5,nx+1);V=[];N=[];Q=[]
        for y,v in((.5,U[1]),(-.5,U[3])):
            for q in x:V.append([q*w,y*h,off+(bend(q) if bend else 0)]);N.append([0,0,1]);Q.append([U[0]+(U[2]-U[0])*(q+.5),v])
        n=nx+1;i=np.arange(nx);F=np.concatenate([np.stack([i,i+n,i+n+1],1),np.stack([i,i+n+1,i+1],1)]);s.add(V,N,F,at=at,uv=Q,r=r,k=k,col=col,occ=False,**kw)
    # cloth that hangs from a line, the picture repeated along it; wear = how much it swings
    def hang(s,name,P,drop,rep,out=(0,0,0),k='cloth',col=0xffffff,rows=3,wave=.0):
        P=np.asarray(P,float);U=uvr(name);per=4;tot=rep*per;t=np.linspace(0,1,len(P));B=np.stack([np.interp(np.linspace(0,1,tot+1),t,P[:,i]) for i in range(3)],1);d=nrm(np.gradient(B,axis=0));n=nrm(np.cross(d,A(0,0,1)))
        for a in range(rep):
            V=[];N=[];Q=[];W=[];Fs=[]
            for r in range(rows+1):
                f=r/rows
                for j in range(per+1):
                    i=a*per+j;V.append(B[i]-A(0,0,drop*f)+A(*out)*f+n[i]*wave*math.sin(i*1.57)*f);N.append(n[i]);Q.append([U[0]+(U[2]-U[0])*j/per,U[1]+(U[3]-U[1])*f]);W.append(f)
            for r in range(rows):
                for j in range(per):q=r*(per+1)+j;Fs+=[[q,q+per+1,q+per+2],[q,q+per+2,q+1]]
            s.add(V,N,Fs,uv=Q,w=np.array(W),k=k,r=.85,col=col,occ=False)
    def marigold(s,P,r=.017,cols=(0xff9500,0xffc21a,0xff7a00),jit=.25,step=1.45):
        P=np.asarray(P,float);L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]);n=max(2,int(L[-1]/(r*step)));t=np.linspace(0,L[-1],n)
        for i,q in enumerate(t):
            c=A(*[np.interp(q,L,P[:,a]) for a in range(3)])+rng.normal(0,r*jit*.5,3);rr=r*(1+rng.uniform(-jit,jit)*.5);col=lin(cols[i%len(cols)] if rng.random()>.2 else cols[rng.integers(len(cols))]);R=rot(rng.normal(size=3),rng.uniform(0,360))
            nu,nv=12,6;u,v=np.meshgrid(np.linspace(0,2*np.pi,nu+1),np.linspace(0,np.pi,nv+1),indexing='ij');pet=np.clip(.5+.5*np.cos(u*6)*np.cos(v*3.1)*1.2+rng.normal(0,.16,u.shape),0,1);pet[-1]=pet[0];b=1+.30*(pet-.4)*np.sin(v)**.5;d=np.stack([np.sin(v)*np.cos(u),np.sin(v)*np.sin(u),.72*np.cos(v)],-1);V=d*b[...,None]*rr
            k=(.22+.85*pet**1.3)[...,None]*np.ones(3)*col;ii=(np.arange(nu)[:,None]*(nv+1)+np.arange(nv)).ravel();F=np.concatenate([np.stack([ii,ii+nv+2,ii+nv+1],1),np.stack([ii,ii+1,ii+nv+2],1)]);s.add(V.reshape(-1,3),d.reshape(-1,3),F,col=k.reshape(-1,3),r=.8,k='fabric',at=T(*c)@R)
def spline(P,k=6,closed=False):
    P=np.asarray(P,float);n=len(P);O=[]
    for i in range(n if closed else n-1):
        a,b,c,d=[P[(i+j)%n] if closed else P[min(n-1,max(0,i+j))] for j in(-1,0,1,2)]
        for t in np.arange(k)/k:O.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    if not closed:O.append(P[-1])
    return np.array(O)
def rrect(w,h,r,n=5):
    # outline of a rounded rectangle, half sizes w,h, going round once
    P=[]
    for cx,cy,a in((w-r,h-r,0),(-w+r,h-r,90),(-w+r,-h+r,180),(w-r,-h+r,270)):
        for q in np.linspace(a,a+90,n+1):P.append([cx+r*math.cos(math.radians(q)),cy+r*math.sin(math.radians(q))])
    return np.array(P)
# ---- soft shade: how much of the sky each corner sees, near things count most
def shade(nodes,extra=None,rays=36,R=.55,floor=.22):
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    V=[];F=[];o=0
    for g in nodes:
        q=g['F'][g['occ']];V.append(g['W']);F.append(q+o);o+=len(g['W'])
    if extra:
        for v,f in extra:V.append(np.asarray(v,float));F.append(np.asarray(f,int)+o);o+=len(v)
    b=BVHTree.FromPolygons([Vector(v) for v in np.concatenate(V)],[tuple(map(int,f)) for f in np.concatenate(F)]);r1=np.random.default_rng(1);u=(np.arange(rays)+.5)/rays;ph=np.arange(rays)*2.39996;H=np.stack([np.sqrt(u)*np.cos(ph),np.sqrt(u)*np.sin(ph),np.sqrt(1-u)],1)
    for g in nodes:
        key={};ao=np.ones(len(g['W']))
        for i,(p,n) in enumerate(zip(g['W'],g['WN'])):
            q=tuple(np.round(p*800).astype(int))+tuple(np.round(n*4).astype(int))
            if q in key:ao[i]=key[q];continue
            t=nrm(np.cross(n,A(1,0,0) if abs(n[0])<.8 else A(0,1,0)));D=H[:,:1]*t+H[:,1:2]*np.cross(n,t)+H[:,2:]*n;s=0.;P=Vector(p+n*.0016)
            for d in D:
                h=b.ray_cast(P,Vector(d),R)
                if h[0] is not None:s+=1-h[3]/R
            ao[i]=key[q]=floor+(1-floor)*(1-s/rays)
        g['ao']=ao
# ---- file
def write(path,nodes,extras):
    J=dict(asset=dict(version='2.0',generator='galli cockpit'),scene=0,scenes=[dict(nodes=[],extras=extras)],nodes=[],meshes=[],accessors=[],bufferViews=[],buffers=[],materials=[dict(name='kit',doubleSided=True)]);B=bytearray();S=np.array([[1,0,0],[0,0,1],[0,-1,0]],float);ix={}
    def acc(a,ct,ty,norm=False,tgt=34962):
        while len(B)%4:B.append(0)
        J['bufferViews'].append(dict(buffer=0,byteOffset=len(B),byteLength=a.nbytes,target=tgt));B.extend(a.tobytes());d=dict(bufferView=len(J['bufferViews'])-1,componentType=ct,count=len(a),type=ty)
        if norm:d['normalized']=True
        if ty=='VEC3' and ct==5126:d['min']=a.min(0).tolist();d['max']=a.max(0).tolist()
        J['accessors'].append(d);return len(J['accessors'])-1
    tris=0
    for nd in nodes:
        m=nd['at'];R=S@m[:3,:3]@S.T;o=S@m[:3,3];q=dict(name=nd['name'],translation=o.tolist())
        from mathutils import Matrix
        qq=Matrix(R.tolist()).to_quaternion();q['rotation']=[qq.x,qq.y,qq.z,qq.w]
        if nd.get('extras'):q['extras']=nd['extras']
        if 'g' in nd:
            g=nd['g'];V=np.round((g['V']@S.T)*20000)/20000;N=np.round(nrm(g['N']@S.T)*127).astype(np.int8);N=np.concatenate([N,np.zeros((len(N),1),np.int8)],1);C=np.concatenate([np.sqrt(np.clip(g['C'],0,1)),g['ao'][:,None]],1);M=g['M'].copy();M[:,3]/=15;C=np.round(np.clip(C,0,1)*255).astype(np.uint8);M=np.round(np.clip(M,0,1)*255).astype(np.uint8);U=np.round(np.clip(g['U'],0,1)*65535).astype(np.uint16);X=[C,M]
            if 'X' in g:X.append(np.round(np.clip(g['X'],0,1)*255).astype(np.uint8))
            K=np.concatenate([np.round(V*20000).astype(np.int64),N.astype(int),U.astype(int),*[x.astype(int) for x in X]],1);_,i,inv=np.unique(K,axis=0,return_index=True,return_inverse=True);F=inv.ravel()[g['F']];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];tris+=len(F)
            at=dict(POSITION=acc(V[i].astype(np.float32),5126,'VEC3'),NORMAL=acc(N[i],5120,'VEC4',True),TEXCOORD_0=acc(U[i],5123,'VEC2',True),_C=acc(C[i],5121,'VEC4',True),_M=acc(M[i],5121,'VEC4',True))
            J['accessors'][at['NORMAL']]['type']='VEC3';J['bufferViews'][J['accessors'][at['NORMAL']]['bufferView']]['byteStride']=4
            if 'X' in g:at['_X']=acc(X[2][i],5121,'VEC4',True)
            J['meshes'].append(dict(primitives=[dict(attributes=at,indices=acc(F.astype(np.uint32).ravel(),5125,'SCALAR',tgt=34963),material=0)]));q['mesh']=len(J['meshes'])-1
        J['nodes'].append(q);ix[nd['name']]=len(J['nodes'])-1;p=nd.get('parent')
        if p:J['nodes'][ix[p]].setdefault('children',[]).append(ix[nd['name']])
        else:J['scenes'][0]['nodes'].append(ix[nd['name']])
    while len(B)%4:B.append(0)
    J['buffers']=[dict(byteLength=len(B))];j=json.dumps(J).encode();j+=b' '*(-len(j)%4);open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(B))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x4E4942)+bytes(B));return tris
