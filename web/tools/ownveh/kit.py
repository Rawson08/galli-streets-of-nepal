"""Tools for building the project's own vehicles: smooth body skins cut by drawn outlines, tubes, turned parts, rounded boxes.
Frame while building: x = ahead, y = up, z = to the right, metres. Everything is a loose list of triangles with its own normals until pack.mjs welds it.
Q = level: 0 near and driving, 1 further away and phones, 2 far (two-wheelers)."""
import math,json,struct
import bpy   # gives mathutils
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
A=np.asarray
# name: colour (linear), roughness, metal. 'paint' is the body colour, which the game may change; 'glass' is seen through
MAT={'tex':((1,1,1),.42,0),'paint':((.5,.5,.5),.32,.0),'glass':((.012,.016,.018),.05,.0),'gap':((.006,.006,.007),.95,0),'black':((.022,.022,.024),.55,0),'gloss':((.012,.012,.013),.2,0),'rubber':((.014,.014,.015),.88,0),'under':((.016,.015,.014),1,0),
 'chrome':((.62,.63,.65),.16,1),'steel':((.36,.37,.39),.35,.9),'alloy':((.42,.43,.45),.3,.75),'dullsteel':((.17,.17,.175),.5,.6),'lamp':((.68,.70,.72),.14,.75),'lampd':((.20,.21,.22),.2,.6),'bulb':((.85,.86,.82),.2,0),'red':((.33,.012,.012),.16,0),'redd':((.12,.004,.005),.2,0),'amber':((.55,.17,.01),.18,0),'clear':((.55,.57,.58),.12,.1),
 'dash':((.045,.046,.05),.7,0),'dash2':((.16,.155,.145),.75,0),'seat':((.085,.088,.10),.9,0),'seat2':((.20,.20,.215),.9,0),'liner':((.30,.29,.27),.95,0),'carpet':((.03,.03,.032),1,0),'white':((.78,.78,.76),.4,0),'cloth':((.35,.03,.05),.95,0)}
def mat(n,c,r=.5,m=0):MAT[n]=(tuple(c),r,m);return n
def hexc(h):
    v=[int(h[i:i+2],16)/255 for i in(0,2,4)];return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)
def unit(v,axis=-1):
    v=A(v,float);l=np.linalg.norm(v,axis=axis,keepdims=True);return v/np.where(l<1e-12,1,l)
def rot(axis,a):
    x,y,z=unit(axis);c,s=math.cos(a),math.sin(a);t=1-c
    return A([[t*x*x+c,t*x*y-s*z,t*x*z+s*y],[t*x*y+s*z,t*y*y+c,t*y*z-s*x],[t*x*z-s*y,t*y*z+s*x,t*z*z+c]])
class Geo:
    def __init__(g,Q=0):g.Q=Q;g.part='body';g.L=[]
    def pick(g,*v):return v[min(g.Q,len(v)-1)]
    def add(g,P,N,m,uv=None):
        P=A(P,float).reshape(-1,3,3);N=A(N,float).reshape(-1,3,3)
        if not len(P):return
        c=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);ok=np.linalg.norm(c,axis=1)>1e-10;uv=None if uv is None else A(uv,float).reshape(-1,3,2)[ok]
        P,N,c=P[ok],N[ok],c[ok];f=(c*N.mean(1)).sum(1)<0;P[f]=P[f][:,[0,2,1]];N[f]=N[f][:,[0,2,1]]
        if uv is not None:uv[f]=uv[f][:,[0,2,1]]
        g.L.append((g.part,m,P,N,uv))
    def quads(g,P,N,m,uv=None):
        """grid of points (i,j,3) with normals -> triangles"""
        def cells(X):a,b,c,d=X[:-1,:-1],X[1:,:-1],X[1:,1:],X[:-1,1:];k=X.shape[-1];return np.concatenate([np.stack([a,b,c],2).reshape(-1,3,k),np.stack([a,c,d],2).reshape(-1,3,k)])
        g.add(cells(A(P,float)),cells(A(N,float)),m,None if uv is None else cells(A(uv,float)))
    def mark(g):return len(g.L)
    def mirror(g,i0,i1=None):
        """copy of everything since mark i0 on the other side"""
        for p,m,P,N,uv in list(g.L[i0:i1]):
            k=A([1,1,-1.]);g.L.append((p,m,(P*k)[:,[0,2,1]],(N*k)[:,[0,2,1]],None if uv is None else uv[:,[0,2,1]]))
    def move(g,i0,M=None,t=(0,0,0),c=(0,0,0)):
        for i in range(i0,len(g.L)):
            p,m,P,N,uv=g.L[i];c_=A(c,float)
            if M is not None:P=(P-c_)@A(M).T+c_;N=N@A(M).T
            g.L[i]=(p,m,P+A(t,float),N,uv)
    def tag(g,i0,part):
        for i in range(i0,len(g.L)):g.L[i]=(part,)+g.L[i][1:]
    def tris(g):return sum(len(q[2]) for q in g.L)
    # ---- simple solids
    def box(g,c,s,m,b=.0,R=None,seg=1,skip=''):
        """rounded box; skip = faces to leave out, of 'xXyYzZ' (small = the low side)"""
        c=A(c,float);h=A(s,float)/2;b=min(b,*(h*.98));P=[];N=[]
        def put(p,n):P.append(p);N.append(n)
        for ax in range(3):
            u,v=(ax+1)%3,(ax+2)%3
            for sg in(-1,1):
                if 'xyz'[ax] in skip and sg<0 or 'XYZ'[ax] in skip and sg>0:continue
                n=np.zeros(3);n[ax]=sg;q=[]
                for a,d in((-1,-1),(1,-1),(1,1),(-1,1)):p=np.zeros(3);p[ax]=sg*h[ax];p[u]=a*(h[u]-b);p[v]=d*(h[v]-b);q.append(p)
                put([q[0],q[1],q[2]],[n]*3);put([q[0],q[2],q[3]],[n]*3)
        if b>0:
            an=[i/seg*math.pi/2 for i in range(seg+1)]
            for ax in range(3):
                u,v=(ax+1)%3,(ax+2)%3
                for su in(-1,1):
                    for sv in(-1,1):
                        r=[]
                        for t in an:
                            n=np.zeros(3);n[u]=su*math.cos(t);n[v]=sv*math.sin(t);p=np.zeros(3);p[u]=su*(h[u]-b);p[v]=sv*(h[v]-b);p=p+n*b;r.append((p,n))
                        for (p,n),(q,o) in zip(r,r[1:]):
                            e=np.zeros(3);e[ax]=h[ax]-b;put([p-e,p+e,q+e],[n,n,o]);put([p-e,q+e,q-e],[n,o,o])
            for sx in(-1,1):
                for sy in(-1,1):
                    for sz in(-1,1):
                        S=A([sx,sy,sz],float);k=S*(h-b);f=lambda i,j:(lambda w:S*w)(unit([math.cos(an[i])*math.cos(an[j]),math.sin(an[j]),math.sin(an[i])*math.cos(an[j])]))
                        for i in range(seg):
                            for j in range(seg):
                                a,d,e,o=f(i,j),f(i+1,j),f(i+1,j+1),f(i,j+1);put([k+a*b,k+d*b,k+e*b],[a,d,e]);put([k+a*b,k+e*b,k+o*b],[a,e,o])
        P,N=A(P),A(N)
        if R is not None:P=P@A(R).T;N=N@A(R).T
        g.add(P+c,N,m)
    def tube(g,pts,r,m,n=6,closed=False,caps=True,squash=None):
        """round bar along points; r = one radius or one for each point; squash = (k, direction): flattened along a direction"""
        P=A(pts,float);k=len(P);r=np.broadcast_to(A(r,float),(k,))
        T=unit(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else unit(np.gradient(P,axis=0));u=np.cross(T[0],[0,1,0]) if abs(T[0][1])<.9 else np.cross(T[0],[1,0,0]);u=unit(u);U=[]
        for t in T:u=unit(u-t*np.dot(u,t));U.append(u)
        U=A(U);W=np.cross(T,U)
        if closed:   # undo the twist that is left at the end
            e=unit(U[-1]-T[0]*np.dot(U[-1],T[0]));tw=math.atan2(np.dot(e,W[0]),np.dot(e,U[0]));q=-tw*np.arange(k)/k;c,s=np.cos(q)[:,None],np.sin(q)[:,None];U,W=U*c+W*s,W*c-U*s
        an=np.arange(n+1)*2*math.pi/n;N=U[:,None]*np.cos(an)[None,:,None]+W[:,None]*np.sin(an)[None,:,None];X=P[:,None]+N*r[:,None,None]
        if squash:d=unit(squash[1]);X=X-(X-P[:,None])@d[:,None]*d*(1-squash[0]);N=unit(N+(N@d[:,None])*d*(1/squash[0]-1))
        if closed:X=np.concatenate([X,X[:1]]);N=np.concatenate([N,N[:1]])
        g.quads(X,N,m)
        if caps and not closed:
            for i,s in((0,-1),(-1,1)):g.add([[P[i],X[i][j],X[i][j+1]] for j in range(n)],[[T[i]*s]*3]*n,m)
    def lathe(g,prof,c,ax,m,n=24,hard=35,a0=0,a1=2*math.pi):
        """turned part: prof = [(radius, along the axis),..] outside on the left as one goes; m = one material or one for each piece"""
        ax=unit(ax);u=unit(np.cross(ax,[0,1,0] if abs(ax[1])<.9 else [1,0,0]));w=np.cross(ax,u);c=A(c,float);pr=A(prof,float);d=np.diff(pr,axis=0);nn=unit(np.stack([d[:,1],-d[:,0]],1));an=a0+np.arange(n+1)*(a1-a0)/n;R=u[None]*np.cos(an)[:,None]+w[None]*np.sin(an)[:,None]
        for i in range(len(d)):
            if np.linalg.norm(d[i])<1e-9:continue
            n0=n1=nn[i]
            if i and np.dot(nn[i-1],nn[i])>math.cos(math.radians(hard)):n0=unit(nn[i-1]+nn[i])
            if i<len(d)-1 and np.dot(nn[i+1],nn[i])>math.cos(math.radians(hard)):n1=unit(nn[i+1]+nn[i])
            X=np.stack([c+R*pr[j][0]+ax*pr[j][1] for j in(i,i+1)]);N=np.stack([R*q[0]+ax*q[1] for q in(n0,n1)]);g.quads(X,N,m if isinstance(m,str) else m[i])
    def flat(g,poly,holes,o,u,v,m,h=0,wall=None,uv=None,back=None):
        """flat plate: outline and holes in the plane o + a u + b v, thickness h away from its face (behind it)"""
        o,u,v=A(o,float),A(u,float),A(v,float);n=unit(np.cross(u,v));T,X=cut2d(poly,holes);P=o+X[:,:1]*u+X[:,1:]*v;g.add(P[T],np.broadcast_to(n,(len(T),3,3)),m,None if uv is None else uv(X)[T])
        if back:g.add((P-n*h)[T],np.broadcast_to(-n,(len(T),3,3)),back)
        if h:
            for k,q in enumerate([poly]+list(holes)):
                q=A(q,float);q=q if area2(q)>0 else q[::-1];q=q if k==0 else q[::-1];Pq=o+q[:,:1]*u+q[:,1:]*v;loopwall(g,Pq,Pq-n*h,n,wall or m,out=True)
def loopwall(g,Pa,Pb,n,m,out=True,closed=True,hard=40):
    """strip between two loops of points (same number); its normals look away from the loop when it runs counter-clockwise seen along -n"""
    k=len(Pa);idx=range(k if closed else k-1);n=A(n,float);n=np.broadcast_to(n,Pa.shape);E=np.roll(Pa,-1,0)-Pa;S=unit(np.cross(E,n));S=S if out else -S;tr=[];nr=[];c=math.cos(math.radians(hard))
    for i in idx:
        j=(i+1)%k;a=S[i-1] if (closed or i) else S[i];b=S[j] if (closed or j<k-1) else S[i];na=unit(a+S[i]) if np.dot(a,S[i])>c else S[i];nb=unit(b+S[i]) if np.dot(b,S[i])>c else S[i]
        tr+=[[Pa[i],Pb[i],Pb[j]],[Pa[i],Pb[j],Pa[j]]];nr+=[[na,na,nb],[na,nb,nb]]
    g.add(tr,nr,m)
def area2(q):q=A(q,float);r=np.roll(q,-1,0);return (q[:,0]*r[:,1]-q[:,1]*r[:,0]).sum()/2
def inside(p,poly):
    p=A(p,float);q=A(poly,float);r=np.roll(q,-1,0);x,y=p[:,0:1],p[:,1:2];c=((q[:,1]>y)!=(r[:,1]>y))&(x<(r[:,0]-q[:,0])*(y-q[:,1])/np.where(r[:,1]==q[:,1],1e-30,r[:,1]-q[:,1])+q[:,0]);return c.sum(1)%2==1
def segdist(p,a,b):
    p=A(p,float);out=np.full(len(p),1e9)
    for i in range(0,len(a),400):
        A0,B0=a[i:i+400],b[i:i+400];d=B0-A0;t=np.clip(((p[:,None]-A0)*d).sum(2)/np.maximum((d*d).sum(1),1e-18),0,1);q=A0+t[...,None]*d;out=np.minimum(out,np.linalg.norm(p[:,None]-q,axis=2).min(1))
    return out
def tri2d(pts,edges):
    r=delaunay_2d_cdt([Vector(map(float,p)) for p in pts],[tuple(map(int,e)) for e in edges],[],0,1e-7,True);return A([[v.x,v.y] for v in r[0]]),A([f for f in r[2] if len(f)==3],int).reshape(-1,3),r[3]
def cut2d(poly,holes=()):
    pts=[];ed=[]
    for q in[poly]+list(holes):k=len(pts);pts+=[tuple(p) for p in q];ed+=[(k+i,k+(i+1)%len(q)) for i in range(len(q))]
    X,T,_=tri2d(pts,ed);c=X[T].mean(1);ok=inside(c,poly)
    for h in holes:ok&=~inside(c,h)
    return T[ok],X
# ---- outlines
def rpoly(pts,r,seg=4):
    """corners rounded; r = one radius or one for each corner"""
    P=A([p[:2] for p in pts],float);k=len(P);r=np.broadcast_to(A(r,float),(k,));out=[]
    for i in range(k):
        a,b,c=P[i-1],P[i],P[(i+1)%k];u,v=a-b,c-b;lu,lv=np.linalg.norm(u),np.linalg.norm(v);u,v=u/lu,v/lv;co=np.clip(np.dot(u,v),-1,1);an=math.acos(co)
        if r[i]<=0 or an>3.1:out.append(b);continue
        d=min(r[i]/math.tan(an/2),lu*.48,lv*.48);p,q=b+u*d,b+v*d
        for j in range(seg+1):t=j/seg;out.append((1-t)**2*p+2*t*(1-t)*b+t*t*q)
    return A(out)
def dens(pts,step,closed=True):
    P=A(pts,float);out=[]
    for i in range(len(P) if closed else len(P)-1):
        a,b=P[i],P[(i+1)%len(P)];n=max(1,int(math.ceil(np.linalg.norm(b-a)/step)))
        for j in range(n):out.append(a+(b-a)*j/n)
    if not closed:out.append(P[-1])
    return A(out)
def offset(poly,d):
    """outline moved outwards by d (negative = inwards)"""
    P=A(poly,float);s=1 if area2(P)>0 else -1;e=unit(np.roll(P,-1,0)-P);n=np.stack([e[:,1],-e[:,0]],1)*s;m=np.roll(n,1,0);b=n+m;l=(b*b).sum(1);return P+b*(2*d/np.maximum(l,.7))[:,None]
def circle(c,r,n,a0=0,a1=2*math.pi,ry=None):
    k=n if abs(a1-a0-2*math.pi)<1e-6 else n+1;t=a0+np.arange(k)*(a1-a0)/n;return np.stack([c[0]+r*np.cos(t),c[1]+(ry or r)*np.sin(t)],1)
def curve(pts,n,closed=False):
    """smooth line through points (centripetal)"""
    P=A(pts,float);k=len(P);out=[]
    if closed:P=np.concatenate([P[-1:],P,P[:2]])
    else:P=np.concatenate([[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]])
    m=k if closed else k-1
    for i in range(m):
        p0,p1,p2,p3=P[i:i+4];t0=0;t1=t0+max(1e-6,np.linalg.norm(p1-p0))**.5;t2=t1+max(1e-6,np.linalg.norm(p2-p1))**.5;t3=t2+max(1e-6,np.linalg.norm(p3-p2))**.5
        for j in range(n):
            t=t1+(t2-t1)*j/n;a1=(t1-t)/(t1-t0)*p0+(t-t0)/(t1-t0)*p1;a2=(t2-t)/(t2-t1)*p1+(t-t1)/(t2-t1)*p2;a3=(t3-t)/(t3-t2)*p2+(t-t2)/(t3-t2)*p3;b1=(t2-t)/(t2-t0)*a1+(t-t0)/(t2-t0)*a2;b2=(t3-t)/(t3-t1)*a2+(t-t1)/(t3-t1)*a3;out.append((t2-t)/(t2-t1)*b1+(t-t1)/(t2-t1)*b2)
    if not closed:out.append(P[-2])
    return A(out)
def lerp(a,b,t):return A(a,float)+(A(b,float)-A(a,float))*t
def smooth(a,b,x):t=np.clip((A(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
# ---- skins
class Skin:
    """a surface p(X,Y) over a flat map measured in metres; bump(P) pushes it outwards"""
    bump=None
    def p(s,X,Y):
        X,Y=np.broadcast_arrays(A(X,float),A(Y,float));P=s.raw(X,Y)
        if s.bump:P=P+s.n0(X,Y)*s.bump(P)[...,None]
        return P
    def n0(s,X,Y,f=None,e=2e-3):
        f=f or s.raw;X,Y=np.broadcast_arrays(A(X,float),A(Y,float));Y0,Y1=np.clip(Y-e,0,s.H),np.clip(Y+e,0,s.H);X0,X1=(X-e,X+e) if s.ring else (np.clip(X-e,0,s.W),np.clip(X+e,0,s.W));return unit(np.cross(f(X1,Y)-f(X0,Y),f(X,Y1)-f(X,Y0)))*s.sg
    def n(s,X,Y):return s.n0(X,Y,s.p)
    def orient(s,X,Y,d):s.sg=1.;s.sg=1. if np.dot(s.n0(A([X]),A([Y]))[0],d)>0 else -1.
    def inv(s,q,ax,face=.12):
        """map places of points drawn from the side (ax='z': x,y), from the front ('x': z,y), or from above ('y': x,z)"""
        k={'z':(0,1),'x':(2,1),'y':(0,2)}[ax];d='xyz'.index(ax);q=A(q,float)
        key=(ax,face)
        if key not in s.__dict__.setdefault('_inv',{}):
            xs=np.linspace(-s.W*.12 if s.ring else 0,s.W*1.12 if s.ring else s.W,260);ys=np.linspace(0,s.H,90);X,Y=np.meshgrid(xs,ys,indexing='ij');P=s.p(X,Y);N=s.n(X,Y);w=N[...,d]
            if ax=='x':w=w*s.front
            ok=w>face;s._inv[key]=(X[ok],Y[ok],P[ok][:,k])
        gx,gy,gp=s._inv[key];out=[]
        for a in q:i=((gp-a)**2).sum(1).argmin();out.append((gx[i],gy[i]))
        Z=A(out);e=1e-3
        for _ in range(12):
            f=s.p(Z[:,0],Z[:,1])[:,k]-q;yu=np.clip(Z[:,1]+e,0,s.H);yd=np.clip(Z[:,1]-e,0,s.H);jx=(s.p(Z[:,0]+e,Z[:,1])[:,k]-s.p(Z[:,0]-e,Z[:,1])[:,k])/(2*e);jy=(s.p(Z[:,0],yu)[:,k]-s.p(Z[:,0],yd)[:,k])/(yu-yd)[:,None];D=jx[:,0]*jy[:,1]-jx[:,1]*jy[:,0];D=np.where(np.abs(D)<1e-3,1e-3,D)
            dx=(f[:,0]*jy[:,1]-f[:,1]*jy[:,0])/D;dy=(jx[:,0]*f[:,1]-jx[:,1]*f[:,0])/D;Z[:,0]-=np.clip(dx,-.1,.1);Z[:,1]=np.clip(Z[:,1]-np.clip(dy,-.1,.1),0,s.H)
        return Z
    front=1
    def way(s,q):
        """points as (metres along the map, height above ground)"""
        q=A(q,float);lo=np.zeros(len(q));hi=np.full(len(q),s.H)
        up=s.p(q[:,0],hi)[:,1]>s.p(q[:,0],lo)[:,1]
        for _ in range(26):m=(lo+hi)/2;b=(s.p(q[:,0],m)[:,1]<q[:,1])==up;lo=np.where(b,m,lo);hi=np.where(b,hi,m)
        return np.stack([q[:,0],(lo+hi)/2],1)
class Ring(Skin):
    """skin wound round the vehicle: net[c][r] = control points of the right half, from the middle of the front to the middle of the back, r = from below upwards. A cubic B-spline: smooth everywhere, a little inside its net"""
    ring=True
    def __init__(s,net,X0=None):
        K=A(net,float);k=A([1,1,-1.]);s.K=np.concatenate([K,(K[1:-1]*k)[::-1]]);s.nc=len(s.K);s.half=len(K)-1;s.nr=K.shape[1]
        a=np.linspace(-.6,1.1,2721);mid=s.ab(a,np.full(len(a),.5));d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(mid,axis=0),axis=1))]);d-=np.interp(0,a,d);s.ta,s.tx=a,d;s.W=float(np.interp(.5,a,d))
        b=np.linspace(0,1,201);h=0
        for c in(0,.06,.12,.25,.38,.44,.5):q=s.ab(np.full(201,c),b);h=h+np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))])/7
        s.tb,s.ty=b,h;s.H=float(h[-1]);s.orient(s.W*.5,s.H*.4,(0,0,1))
    def ab(s,a,b):
        def w(u):return np.stack([(1-u)**3,3*u**3-6*u*u+4,-3*u**3+3*u*u+3*u+1,u**3],-1)/6
        a,b=A(a,float),A(b,float);t=a*s.nc;i=np.floor(t).astype(int);wa=w(t-i);t=np.clip(b,0,1)*(s.nr-1);j=np.minimum(np.floor(t).astype(int),s.nr-2);wb=w(t-j);K=np.concatenate([2*s.K[:,:1]-s.K[:,1:2],s.K,2*s.K[:,-1:]-s.K[:,-2:-1]],1);o=0
        for p in range(4):
            for q in range(4):o=o+K[(i+p-1)%s.nc,j+q]*(wa[...,p]*wb[...,q])[...,None]
        return o
    def raw(s,X,Y):return s.ab(np.interp(X,s.tx,s.ta),np.interp(Y,s.ty,s.tb))
class Coons(Skin):
    """skin between four lines: front(w), back(w) with w 0 = middle .. 1 = side; mid(v), side(v) with v 0 = front .. 1 = back"""
    ring=False
    def __init__(s,front,back,mid,side,up=(0,1,0)):
        s.c=[A(q,float) for q in(front,back,mid,side)];ln=lambda q:np.linalg.norm(np.diff(q,axis=0),axis=1).sum();s.W=(ln(s.c[2])+ln(s.c[3]))/2;s.H=(ln(s.c[0])+ln(s.c[1]))/2
        def par(q):d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]);return d/d[-1]
        s.t=[par(q) for q in s.c];s.orient(s.W*.5,s.H*.5,up)
    def raw(s,X,Y):
        v,w=A(X)/s.W,A(Y)/s.H;f=lambda i,t:np.stack([np.interp(t,s.t[i],s.c[i][:,k]) for k in range(3)],-1);F,B,M,S=s.c;v1,w1=v[...,None],w[...,None]
        return (1-v1)*f(0,w)+v1*f(1,w)+(1-w1)*f(2,v)+w1*f(3,v)-((1-v1)*(1-w1)*F[0]+(1-v1)*w1*F[-1]+v1*(1-w1)*B[0]+v1*w1*B[-1])
class Moved(Skin):
    """the same skin a little further in: linings"""
    def __init__(s,o,d):s.o=o;s.d=d;s.W,s.H,s.ring,s.sg,s.front=o.W,o.H,o.ring,o.sg,o.front
    def raw(s,X,Y):return s.o.p(X,Y)-s.o.n(X,Y)*s.d
def reg(poly,m,d=0,wall=None,**k):return dict(poly=A(poly,float),m=m,d=d,wall=wall,**k)
def groove(S,line,w=.005,d=.007,ax=None,m='gap',closed=False):
    """a joint between panels along a line on the map"""
    return dict(line=A(line,float),w=w,d=d,m=m,closed=closed)
def patch(g,S,xs,ys,m,regs=(),lines=(),area=None,keep=.33,uv=None,back=None):
    """the skin as triangles. regs = outlines on its map with their own material and depth (m None = a hole); later ones win. lines = joints. xs, ys = where the plain net has its lines"""
    xs,ys=A(sorted(xs),float),A(sorted(ys),float);pts=[];ed=[]
    def loop(q,closed=True):k=len(pts);pts.extend(map(tuple,q));n=len(q);ed.extend((k+i,k+(i+1)%n) for i in range(n if closed else n-1));return range(k,k+n)
    if area is None:x0,x1,y0,y1=xs[0],xs[-1],ys[0],ys[-1];area=A([(x,y0) for x in xs[:-1]]+[(x1,y) for y in ys[:-1]]+[(x,y1) for x in xs[:0:-1]]+[(x0,y) for y in ys[:0:-1]])
    loop(area);deep=[];R=list(regs)
    for r in R:loop(r['poly'])
    for l in lines:
        q=l['line'];e=np.gradient(q,axis=0) if not l['closed'] else np.roll(q,-1,0)-np.roll(q,1,0);e=unit(e);n=np.stack([-e[:,1],e[:,0]],1)*l['w']/2
        if l['closed']:r1=reg(q+n,l['m'],0,ring=q-n);loop(q+n);loop(q-n)
        else:r1=reg(np.concatenate([q+n,(q-n)[::-1]]),l['m'],0);loop(r1['poly'])
        R.append(r1)
        if g.Q==0 and l['d']:deep.append((loop(q,l['closed']),l['d']))
    E=A(ed,int);PT=A(pts);a,b=PT[E[:,0]],PT[E[:,1]];X,Y=np.meshgrid(xs,ys,indexing='ij');G=np.stack([X.ravel(),Y.ravel()],1);G=G[inside(G,area)]
    if len(G):
        gx=np.interp(G[:,0],(xs[1:]+xs[:-1])/2,np.diff(xs));gy=np.interp(G[:,1],(ys[1:]+ys[:-1])/2,np.diff(ys));G=G[segdist(G,a,b)>keep*np.minimum(gx,gy)]
    V,T,org=tri2d(np.concatenate([PT,G]) if len(G) else PT,E);c=V[T].mean(1);ok=inside(c,area);T,c=T[ok],c[ok];own=np.full(len(T),-1)
    for i,r in enumerate(R):
        h=inside(c,r['poly'])
        if 'ring' in r:h^=inside(c,r['ring'])
        own[h]=i
    P=S.p(V[:,0],V[:,1]);N=S.n(V[:,0],V[:,1]);sink=np.zeros(len(V))
    if deep:
        inv={}
        for i,o in enumerate(org):
            for j in o:inv[j]=i
        for ids,d in deep:
            for j in ids:
                if j in inv:sink[inv[j]]=d
    for i in range(-1,len(R)):
        t=T[own==i]
        if not len(t):continue
        r=R[i] if i>=0 else None;mm=m if i<0 else r['m']
        if mm is None:continue
        d=(r.get('d',0) if r else 0)+sink[t];u=(r or {}).get('uv',uv if i<0 else None);nn=N[t]
        if r and r.get('flatn') is not None:nn=np.broadcast_to(A(r['flatn'],float),nn.shape)
        g.add(P[t]-N[t]*d[...,None],nn,mm,None if u is None else u(P[t]))
        if back and i<0:g.add(P[t]-N[t]*.004,-nn,back)
    # the walls where a piece lies deeper than what is round it
    for i,r in enumerate(R):
        if not r.get('wall') or not(r.get('d') or r.get('lip')):continue
        q=r['poly'];q=q if area2(q)>0 else q[::-1];ok=inside(q+1e-6,area)|(segdist(q,A(area),np.roll(A(area),-1,0))<1e-4);p0=r.get('from',0);Pq=S.p(q[:,0],q[:,1]);Nq=S.n(q[:,0],q[:,1]);d=r['d'] if r['m'] else r['lip'];k=len(q)
        tr=[];nr=[];e=unit(np.roll(Pq,-1,0)-Pq);sd=unit(np.cross(Nq,e))*S.sg*(-1);sg=-1 if d>p0 else 1
        for j in range(k):
            j1=(j+1)%k
            if not(ok[j] and ok[j1]):continue
            ctr=(Pq[j]+Pq[j1])/2;b2=(q[j]+q[j1])/2;ed2=unit(q[j1]-q[j]);inn=b2+A([-ed2[1],ed2[0]])*.004;dirv=unit(S.p(inn[0:1],inn[1:2])[0]-S.p(b2[0:1],b2[1:2])[0])*(1 if d>p0 else -1)
            f=lambda s_:s_ if np.dot(s_,dirv)>0 else -s_
            n1=f(sd[j]);a=f(sd[j-1]);b_=f(sd[j1]);na=unit(a+n1) if np.dot(a,n1)>.75 else n1;nb=unit(b_+n1) if np.dot(b_,n1)>.75 else n1
            A0,A1,B0,B1=Pq[j]-Nq[j]*p0,Pq[j1]-Nq[j1]*p0,Pq[j]-Nq[j]*d,Pq[j1]-Nq[j1]*d;tr+=[[A0,B0,B1],[A0,B1,A1]];nr+=[[na,na,nb],[na,nb,nb]]
        if tr:g.add(tr,nr,r['wall'])
def steps(a,b,d):n=max(1,int(round(abs(b-a)/d)));return list(np.linspace(a,b,n+1))
# ---- shade in corners, worked out once and kept in the colours (not on the body colour: that one is repainted)
def shade(g,rays=20,far=.55):
    from mathutils.bvhtree import BVHTree
    sol=[q for q in g.L if q[1] not in('glass','clear')];P=np.concatenate([q[2] for q in sol]).reshape(-1,3);t=BVHTree.FromPolygons([tuple(p) for p in P.tolist()],[(i,i+1,i+2) for i in range(0,len(P),3)]);rs=np.random.RandomState(4);u=rs.rand(rays);v=rs.rand(rays)*2*math.pi;D=np.stack([np.sqrt(u)*np.cos(v),np.sqrt(u)*np.sin(v),np.sqrt(1-u)],1);mem={};out=[]
    for p,m,Pq,N,uv in g.L:
        if m in('glass','clear','paint'):out.append(np.ones((len(Pq),3)));continue
        o=np.ones(len(Pq)*3);k3=np.concatenate([np.round(Pq.reshape(-1,3)*250),np.round(N.reshape(-1,3)*3)],1).astype(int)
        for i,(a,n) in enumerate(zip(Pq.reshape(-1,3),N.reshape(-1,3))):
            k=tuple(k3[i])
            if k not in mem:
                n=n/(np.linalg.norm(n) or 1);h=unit(np.cross(n,[0,1,0] if abs(n[1])<.9 else [1,0,0]));w=np.cross(n,h);d=D[:,:1]*h+D[:,1:2]*w+D[:,2:]*n;s=Vector(a+n*.006);c=0
                for r in d:
                    x=t.ray_cast(s,Vector(r),far)
                    if x[0] is not None:c+=1-.6*x[3]/far
                mem[k]=1-.82*c/rays
            o[i]=mem[k]
        out.append(o.reshape(-1,3))
    g.ao=out
# ---- writing: one file with all levels, read by pack.mjs
def write(path,geos,info,ao=True):
    import os
    os.makedirs(os.path.dirname(path),exist_ok=True)
    mats=sorted({q[1] for g in geos.values() for q in g.L});head={'info':info,'mats':[[m,*MAT[m]] for m in mats],'levels':{}};blob=[];at=0
    for k,g in geos.items():
        if ao:shade(g)
        o=[]
        for i,(p,m,P,N,uv) in enumerate(g.L):
            u=uv if uv is not None else np.zeros((len(P),3,2));a=g.ao[i] if ao else np.ones((len(P),3));d=np.concatenate([P.reshape(-1,3),N.reshape(-1,3),u.reshape(-1,2),a.reshape(-1,1)],1).astype('<f4').tobytes();o.append([p,mats.index(m),len(P),at,uv is not None]);blob.append(d);at+=len(d)
        head['levels'][k]=o;print(info['name'],k,g.tris(),'triangles')
    h=json.dumps(head).encode();h+=b' '*(-len(h)%4);open(path,'wb').write(struct.pack('<I',len(h))+h+b''.join(blob))
def wheel(g,R,w,style,seg=None):
    """a wheel round the origin, axle along z, outside towards +z. R = tyre radius, w = half width"""
    n=seg or g.pick(30,14,8);r=style.get('rim',R*.62);h=w
    if g.Q==0:pr=[(r,-h*.80),(r*1.05,-h*.93),(r+(R-r)*.45,-h),(R*.955,-h*.86),(R*.99,-h*.66),(R,-h*.35),(R,h*.35),(R*.99,h*.66),(R*.955,h*.86),(r+(R-r)*.45,h),(r*1.05,h*.93),(r,h*.80)]
    elif g.Q==1:pr=[(r,-h*.85),(R*.95,-h*.9),(R,-h*.45),(R,h*.45),(R*.95,h*.9),(r,h*.85)]
    else:pr=[(r,-h*.8),(R,-h*.6),(R,h*.6),(r,h*.8)]
    g.lathe(pr,(0,0,0),(0,0,1),'rubber',n,hard=50)
    return r,n
