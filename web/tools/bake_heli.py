# Builds the helicopter of "Galli Air" (own shapes, no outside model) -> data file public/data/d/Heli.glb
# Run with a python that has bpy (only used to turn letters into triangles):  python tools/bake_heli.py out.glb  ; then node tools/bake_heli.mjs out.glb public/data/d/Heli.glb packs it.
# Space: x ahead, y up, z to the right, metres. 0,0,0 = on the ground right below the mast.
import sys,json,struct,math,numpy as np,bpy
S=lambda *c:tuple(c)
WHITE=(.93,.93,.9);RED=(.72,.035,.05);GOLD=(.95,.58,.06);DARK=(.035,.038,.045);GREY=(.33,.35,.37);METAL=(.55,.56,.58);SEAT=(.16,.05,.05);GLASS=(.05,.085,.1);YEL=(.95,.7,.05);BLACK=(.015,.015,.018);LAMP=(1,.96,.85)
def pch(xs,ys,x):   # smooth curve through points, never overshooting
    xs=np.array(xs,float);ys=np.array(ys,float);h=np.diff(xs);d=np.diff(ys)/h;m=np.zeros(len(xs));m[0]=d[0];m[-1]=d[-1]
    for i in range(1,len(xs)-1):m[i]=0 if d[i-1]*d[i]<=0 else 3*(h[i-1]+h[i])/((2*h[i]+h[i-1])/d[i-1]+(h[i]+2*h[i-1])/d[i])
    i=np.clip(np.searchsorted(xs,x)-1,0,len(xs)-2);t=(x-xs[i])/h[i];return (1+2*t)*(1-t)**2*ys[i]+t*(1-t)**2*h[i]*m[i]+t*t*(3-2*t)*ys[i+1]+t*t*(t-1)*h[i]*m[i+1]
class Mesh:
    def __init__(s):s.p=[];s.n=[];s.c=[]
    def tri(s,P,N,col,r=.4,m=0):
        for a,b in zip(P,N):s.p.append(a);s.n.append(b);s.c.append((*col,r,m))
    def quad(s,P,N,col,r=.4,m=0):s.tri([P[0],P[1],P[2]],[N[0],N[1],N[2]],col,r,m);s.tri([P[0],P[2],P[3]],[N[0],N[2],N[3]],col,r,m)
    def flat(s,P,col,r=.6,m=0):
        P=[np.array(q,float) for q in P];n=np.cross(P[1]-P[0],P[2]-P[0]);n/=np.linalg.norm(n)+1e-12
        for i in range(1,len(P)-1):s.tri([P[0],P[i],P[i+1]],[n]*3,col,r,m)
    def box(s,c,h,col,r=.6,m=0,rot=None,taper=(1,1)):
        R=np.eye(3) if rot is None else rot;c=np.array(c,float);V={}
        for a in(-1,1):
            for b in(-1,1):
                for d in(-1,1):k=taper if b>0 else(1,1);V[a,b,d]=c+R@np.array([a*h[0]*k[0],b*h[1],d*h[2]*k[1]])
        for f in([(1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)],[(-1,-1,1),(-1,1,1),(-1,1,-1),(-1,-1,-1)],[(-1,1,-1),(-1,1,1),(1,1,1),(1,1,-1)],[(-1,-1,1),(-1,-1,-1),(1,-1,-1),(1,-1,1)],[(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],[(1,-1,-1),(-1,-1,-1),(-1,1,-1),(1,1,-1)]):s.flat([V[k] for k in f],col,r,m)
    def tube(s,path,rad,col,k=6,r=.4,m=.6,cap=True):
        path=[np.array(q,float) for q in path];rad=rad if hasattr(rad,'__len__') else[rad]*len(path);rings=[]
        for i,q in enumerate(path):
            t=path[min(i+1,len(path)-1)]-path[max(i-1,0)];t/=np.linalg.norm(t);u=np.cross(t,[0,0,1] if abs(t[2])<.9 else[0,1,0]);u/=np.linalg.norm(u);v=np.cross(t,u);rings.append([(q+(u*math.cos(a)+v*math.sin(a))*rad[i],u*math.cos(a)+v*math.sin(a)) for a in np.arange(k)*2*math.pi/k])
        for A,B in zip(rings,rings[1:]):
            for j in range(k):a,b,c,d=A[j],A[(j+1)%k],B[(j+1)%k],B[j];s.quad([a[0],b[0],c[0],d[0]],[a[1],b[1],c[1],d[1]],col,r,m)
        if cap:
            for R,g in((rings[0],1),(rings[-1],-1)):s.flat([q[0] for q in(R[::-1] if g>0 else R)],col,r,m)
    def fixwind(s):   # every triangle faces the way of its own normals
        P=np.array(s.p).reshape(-1,3,3);N=np.array(s.n).reshape(-1,3,3).sum(1);g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);bad=(g*N).sum(1)<0;ok=np.linalg.norm(g,axis=1)>1e-9
        o=np.arange(len(s.p)).reshape(-1,3);o[bad]=o[bad][:,[0,2,1]];o=o[ok].ravel();s.p=[s.p[i] for i in o];s.n=[s.n[i] for i in o];s.c=[s.c[i] for i in o]
# ---- the hull: half width, bottom, top, squareness along x
HX=[-6.55,-5.6,-4.2,-3.0,-2.2,-1.55,-.9,-.2,.6,1.2,1.7,2.15,2.5,2.72,2.8]
HW=[.105,.13,.18,.24,.36,.6,.83,.9,.9,.88,.82,.68,.46,.21,.02]
HB=[1.86,1.80,1.70,1.52,1.20,.86,.66,.6,.6,.62,.66,.74,.88,1.03,1.12]
HT=[2.12,2.12,2.12,2.12,2.14,2.2,2.28,2.33,2.35,2.32,2.19,1.93,1.62,1.36,1.22]
HN=[2,2,2,2,2.1,2.4,2.8,3,3,2.8,2.5,2.25,2.1,2,2]
def sec(x):return[pch(HX,q,x) for q in(HW,HB,HT,HN)]
def hull(x,a):   # a = angle from the top (0) over the right side (90) to the bottom (180), degrees
    w,b,t,n=sec(x);c=(b+t)/2+.02*(1 if x>-1.5 else 0);sa,ca=math.sin(math.radians(a)),math.cos(math.radians(a));f=lambda v:math.copysign(abs(v)**(2/n),v);return np.array([x,c+f(ca)*((t-c) if ca>0 else(c-b)),w*f(sa)])
def side(x,y):
    w,b,t,n=sec(x);c=(b+t)/2+.02*(1 if x>-1.5 else 0);h=t-c if y>c else c-b;return w*max(0,1-abs((y-c)/h)**n)**(1/n)
def nor(x,a):
    e=.012;p=hull(x,a);u=hull(min(2.795,x+e),a)-hull(max(-6.54,x-e),a);v=hull(x,a+1.5)-hull(x,a-1.5);n=np.cross(u,v);l=np.linalg.norm(n);n=n/l if l>1e-9 else np.array([1,0,0.]);s=max(0,x-1.8)/1.0;o=np.array([s*.9,p[1]-(sec(x)[1]+sec(x)[2])/2,p[2]]);return n if np.dot(n,o)>=0 or abs(np.dot(n,o))<1e-6 else-n
def body(M,Gl,fine):
    if fine:X=[-6.55,-5.6,-4.4,-3.2,-2.5,-2.05,-1.65,-1.25,-.86,-.78,-.4,.0,.08,.5,.92,1.02,1.32,1.62,1.9,2.14,2.34,2.5,2.63,2.73,2.795];X=[v for a,b in zip(X,X[1:]) for v in([a,(a+b)/2] if a>-4.6 and b-a>.13 else[a])]+[X[-1]];A=[0,3,16,31,44,53,60,72,84,95,103,109,122,140,160,180]
    else:X=[-6.55,-4.2,-2.4,-1.5,-.8,.05,.95,1.7,2.25,2.6,2.795];A=[0,24,53,95,109,140,180]
    def mat(x,a):
        front=x>1.02 and x<2.66
        if fine:
            if front and(3<a<53 or 60<a<95) and x>1.02+.0*a and(x<2.5 or a<53 or a<84):return'g'
            if front and 109<a<140 and 1.32<x<2.34:return'g'   # chin windows
            if(-.78<x<0 or .08<x<.92) and 53<a<95 and True:return'g'
            if .08<x<.92 and 3<a<31:return'g'                   # roof windows
        elif(x>.95 and x<2.6 and a<95) or(-.8<x<.95 and 53<a<95):return'k'
        if a>109:return'r'
        if a>103 or not fine and a>95:return'y'
        if x<-5.6:return'r'
        return'w'
    MT={'w':(WHITE,.27,0),'r':(RED,.27,0),'y':(GOLD,.3,0),'k':(GLASS,.12,0)}
    for i in range(len(X)-1):
        for j in range(len(A)-1):
            xm,am=(X[i]+X[i+1])/2,(A[j]+A[j+1])/2;k=mat(xm,am)
            ds=2 if fine and X[i]>-4.6 else 1
            for d in range(ds):
                a0,a1=A[j]+(A[j+1]-A[j])*d/ds,A[j]+(A[j+1]-A[j])*(d+1)/ds;P=[hull(X[i],a0),hull(X[i+1],a0),hull(X[i+1],a1),hull(X[i],a1)];N=[nor(X[i],a0),nor(X[i+1],a0),nor(X[i+1],a1),nor(X[i],a1)]
                for z in(1,-1):
                    F=np.array([1,1,z]);Q=[p*F for p in P];R=[n*F for n in N]
                    if k=='g':Gl.quad(Q,R,GLASS,.05,0)
                    else:M.quad(Q,R,*MT[k])
def cowl(M,fine):   # engine housing on the roof
    X=[1.05,.97,.85,.65,.45,.15,-.1,-.45,-.8,-1.15,-1.5,-1.8,-2.05,-2.4] if fine else[1.05,.4,-.9,-2.4];K=14 if fine else 5
    w=lambda x:pch([-2.4,-1.6,-.4,.5,1.05],[.2,.42,.5,.42,.12],x);t=lambda x:pch([-2.4,-1.6,-.6,.4,.85,1.05],[2.3,2.68,2.86,2.78,2.5,2.28],x);b=lambda x:2.02
    P=lambda x,a:np.array([x,b(x)+(t(x)-b(x))*max(0,math.sin(a))**.62,w(x)*math.copysign(abs(math.cos(a))**.62,math.cos(a))])
    for i in range(len(X)-1):
        for j in range(K):
            a0,a1=[math.pi*q/K for q in(j,j+1)];x0,x1=X[i],X[i+1];Q=[P(x0,a0),P(x1,a0),P(x1,a1),P(x0,a1)];N=[]
            for x,a in((x0,a0),(x1,a0),(x1,a1),(x0,a1)):
                e=1e-2;a=min(max(a,.02),math.pi-.02);n=np.cross(P(min(1.05,x+e),a)-P(max(-2.4,x-e),a),P(x,a+e)-P(x,a-e));n/=np.linalg.norm(n)+1e-9;c=np.array([x,2.2,0]);N.append(n if np.dot(n,P(x,a)-c)>0 else-n)
            side_=j<K*.3 or j>=K*.7;M.quad(Q,N,*((DARK,.7,.2) if fine and side_ and i in(4,5) else(RED,.27,0) if i>=len(X)-4 else(WHITE,.27,0)))
    if fine:
        for z in(.2,-.2):M.tube([(-1.75,2.5,z),(-2.2,2.62,z*1.15),(-2.5,2.74,z*1.4)],[.11,.12,.13],(.2,.17,.14),8,.5,.8,False);M.tube([(-2.44,2.71,z*1.36),(-2.49,2.735,z*1.39)],[.1,.02],BLACK,8,.9,0,False)
        # grille bars
        for k in range(4):
            for z in(1,-1):M.box((.17-.13*k,2.42,z*.475),(.012,.14,.012),GREY,.5,.5)
def wing(M,pts,th,col,r=.3):   # a thin flat plate: outline of four points, with thickness along its normal
    P=[np.array(p,float) for p in pts];n=np.cross(P[1]-P[0],P[3]-P[0]);n/=np.linalg.norm(n);A=[p+n*th/2 for p in P];B=[p-n*th/2 for p in P];M.flat(A,col,r);M.flat(B[::-1],col,r)
    for i in range(4):j=(i+1)%4;M.flat([A[i],B[i],B[j],A[j]],col,r)
def tail(M,fine):
    wing(M,[(-5.85,2.05,0),(-6.55,2.05,0),(-7.15,3.0,0),(-6.68,3.0,0)],.07,RED);wing(M,[(-6.0,1.9,0),(-6.55,1.9,0),(-6.9,1.3,0),(-6.6,1.3,0)],.06,RED)
    if fine:wing(M,[(-6.5,2.62,0),(-6.72,2.98,0),(-7.14,2.98,0),(-6.9,2.62,0)],.074,GOLD)
    wing(M,[(-4.35,1.98,-1.2),(-4.35,1.98,1.2),(-4.85,1.98,1.2),(-4.85,1.98,-1.2)],.05,WHITE)
    for z in(1.2,-1.2):wing(M,[(-4.25,1.86,z),(-4.9,1.86,z),(-4.98,2.24,z),(-4.5,2.24,z)],.035,RED)
    if fine:M.tube([(-6.45,2.14,0),(-6.45,2.14,.3)],[.09,.06],GREY,7);M.tube([(-6.2,1.72,0),(-6.75,1.22,0),(-6.95,1.2,0)],.025,GREY,5);M.tube([(-6.93,3.0,0),(-6.93,3.09,0)],[.05,.04],(.9,.06,.03),7,.3,0)
    if fine:   # housing of the drive shaft on the boom
        for a,b in((-2.3,-4.2),(-4.2,-6.3)):M.tube([(a,2.13,0),(b,2.12,0)],.055,WHITE,6,.3,0)
def legs(M,fine):
    k=7 if fine else 4
    for z in(1.06,-1.06):
        path=[(-1.75,.055,z),(1.45,.055,z),(1.75,.09,z),(2.0,.2,z),(2.12,.34,z)] if fine else[(-1.75,.055,z),(1.5,.055,z),(2.1,.32,z)];M.tube(path,.048,GREY,k,.45,.6)
        for x in(.8,-.95):M.tube([(x,.1,z),(x,.36,z*.93),(x,.6,z*.72),(x,.7,z*.4),(x,.7,0)] if fine else[(x,.1,z),(x,.62,z*.7),(x,.68,0)],.042,GREY,k-1,.45,.6,False)
        if fine:M.box((.75,.42,z*1.0),(.34,.018,.1),DARK,.8,.2);M.tube([(.45,.42,z*.98),(.45,.62,z*.8)],.018,GREY,4)
def inside(M):
    M.flat([(2.3,.86,.45),(2.3,.86,-.45),(-.95,.78,-.8),(-.95,.78,.8)],(.06,.06,.065),.95)
    M.flat([(-.95,.75,-.8),(-.95,2.2,-.74),(-.95,2.2,.74),(-.95,.75,.8)],(.2,.19,.18),.95);M.flat([(1.0,2.27,.6),(1.0,2.27,-.6),(-.95,2.2,-.7),(-.95,2.2,.7)][::-1],(.2,.19,.18),.95)
    c,s=math.cos(.2),math.sin(.2);R=np.array([[c,-s,0],[s,c,0],[0,0,1]])   # backs lean aft
    for z in(.42,-.42):
        for x in(.62,-.62) if True else():
            M.box((x,1.12,z),(.24,.07,.23),SEAT,.9);M.box((x,.96,z),(.18,.1,.18),DARK,.9);M.box((x-.27,1.47,z),(.05,.32,.22),SEAT,.9,0,R.T if False else R);M.box((x-.36,1.86,z),(.045,.08,.12),SEAT,.9,0,R)
    # panel: a pillar and a hood; the dials are a picture of their own
    M.box((1.72,1.04,0),(.12,.24,.13),DARK,.85);M.box((1.78,1.44,.12),(.1,.15,.5),DARK,.85);M.box((1.73,1.6,.12),(.17,.014,.53),BLACK,.95)
    for z in(.42,-.42):M.tube([(1.02,.88,z),(1.1,1.12,z),(1.04,1.33,z)],[.013,.013,.022],BLACK,5,.6,0);M.box((1.62,.95,z+.1),(.02,.06,.04),METAL,.4,.8);M.box((1.62,.95,z-.1),(.02,.06,.04),METAL,.4,.8)
def bits(M):
    # hub, mast, push rods
    M.tube([(0,2.7,0),(0,3.12,0)],[.09,.07],METAL,8,.35,.9);M.tube([(0,2.9,0),(0,2.95,0)],.17,GREY,10,.4,.8)
    # landing light, search light, winch on the right
    M.tube([(1.75,.66,0),(1.83,.6,0)],[.09,.1],GREY,8,.4,.6);M.tube([(1.835,.598,0),(1.84,.594,0)],[.085,.085],LAMP,8,.1,0)
    M.box((-.35,2.36,.93),(.16,.075,.09),YEL,.45);M.tube([(-.3,2.4,.62),(.1,2.42,1.02)],.03,GREY,5);M.tube([(.1,2.4,1.02),(.1,2.2,1.02)],.008,BLACK,3);M.box((.1,2.17,1.02),(.025,.035,.02),METAL,.3,.9)
    for z in(1,-1):
        for x in(.86,-.72):M.box((x-.12,1.33,z*(side(x-.12,1.33)+.012)),(.075,.014,.014),DARK,.4,.4)   # door handles
        M.tube([(1.55,1.86,z*.72),(1.72,1.98,z*1.06)],.012,DARK,4);M.box((1.72,1.97,z*1.08),(.025,.08,.055),DARK,.4) if False else None
    M.tube([(-3.4,2.17,0),(-3.5,2.6,0)],[.016,.006],DARK,4,.6,0);M.tube([(2.1,.72,.0),(2.5,.7,.0)],.012,METAL,4)
def seams(M):   # thin dark lines round the doors
    for x in(1.0,.04,-.82):
        a=[58,72,84,95,109,124,138] if x!=1.0 else[56,72,84,95,109,122]
        for u,v in zip(a,a[1:]):
            for z in(1,-1):
                P=[hull(x-.006,u),hull(x+.006,u),hull(x+.006,v),hull(x-.006,v)];N=[nor(x,u),nor(x,u),nor(x,v),nor(x,v)];F=np.array([1,1,z]);M.quad([(p+n*.009)*F for p,n in zip(P,N)],[n*F for n in N],BLACK,.8,0)
def letters(M,txt,x,y,size,col,z):   # text on the side, x = its middle
    bpy.ops.object.text_add();o=bpy.context.object;o.data.body=txt;o.data.size=size;o.data.resolution_u=1;o.data.align_x='CENTER';o.data.offset=size*.022;o.data.shear=.18;bpy.ops.object.convert(target='MESH');m=o.data;m.calc_loop_triangles();V=[v.co for v in m.vertices]
    n=0
    for t in m.loop_triangles:
        P=[];N=[]
        for i in t.vertices:
            u=x-z*-1*V[i].x*(1 if z>0 else 1)*(1) if False else x+(V[i].x if z>0 else-V[i].x);yy=y+V[i].y;d=side(u,yy);P.append((u,yy,z*(d+(.02 if size>.25 else .032))));e=.02;N.append(np.array([0,(side(u,yy-e)-side(u,yy+e))/(2*e)*1.,z]))
        N=[q/np.linalg.norm(q) for q in N];M.tri(P,N,col,.4,0);n+=1
    bpy.data.objects.remove(o);return n
def blades(M,k,r0,r1,ch,droop,col,tip,n=7,plane='y'):
    for q in range(k):
        a=2*math.pi*q/k;c,s=math.cos(a),math.sin(a);prev=None
        for i in range(n+1):
            r=r0+(r1-r0)*i/n;w=ch*(.55 if i==0 else 1)/2;y=-droop*(r/r1)**2;tw=.12*(1-r/r1);ring=[(r,y+w*tw,w),(r,y+.02*(1.3-r/r1),w*.35),(r,y-w*tw,-w),(r,y-.012,w*.3)];ring=[(c*p[0]-s*p[2],p[1],s*p[0]+c*p[2]) for p in ring]
            if prev:
                for j in range(4):
                    A,B,C,D=prev[j],prev[(j+1)%4],ring[(j+1)%4],ring[j];M.flat([A,B,C,D],tip if i==n else col,.55)
            prev=ring
        M.flat(prev,tip);
        M.box((c*r0*.7,0,s*r0*.7),(r0*.45,.035,.06),METAL,.4,.8,np.array([[c,0,-s],[0,1,0],[s,0,c]]))
def pack(M):
    M.fixwind();P=np.round(np.array(M.p),5);N=np.round(np.array(M.n),3);C=np.array(M.c);q=np.clip(C[:,:3],0,1)**.5;rm=np.round(np.clip(C[:,3],0,1)*15)*16+np.round(np.clip(C[:,4],0,1)*15);A=np.hstack([P,N,np.round(q*255),rm[:,None]]);u,inv=np.unique(A,axis=0,return_inverse=True);inv=inv.ravel();return u[:,:3].astype('f4'),u[:,3:6].astype('f4'),u[:,6:].astype('u1'),inv.astype('u2')
def main(out):
    bodyM,glass,low,rot,tr,dial=[Mesh() for _ in range(6)]
    body(bodyM,glass,1);cowl(bodyM,1);tail(bodyM,1);legs(bodyM,1);inside(bodyM);bits(bodyM);seams(bodyM);n=0
    for z in(1,-1):n+=letters(bodyM,'GALLI AIR',.06,.825,.3,WHITE,z);n+=letters(bodyM,'9N-GLI',-3.55,1.79,.2,RED,z)
    body(low,None,0);cowl(low,0);tail(low,0);legs(low,0);low.tube([(0,2.7,0),(0,3.1,0)],.08,METAL,4)
    blades(rot,3,.42,5.0,.3,.42,(.06,.065,.07),YEL,10);rot.tube([(0,-.09,0),(0,.1,0)],[.17,.1],METAL,8,.35,.9)
    blades(tr,2,.12,.88,.15,0,(.08,.085,.09),(.85,.05,.05),3);tr.tube([(0,-.05,0),(0,.06,0)],.06,METAL,6)
    f=1.2;dial.quad([(1.672,1.555,-.36),(1.672,1.555,.6),(1.655,1.31,.6),(1.655,1.31,-.36)],[(-1,.05,0)]*4,(1,1,1))
    parts=[('body',bodyM,(0,0,0),None),('glass',glass,(0,0,0),None),('low',low,(0,0,0),None),('rotor',rot,(0,3.14,0),None),('tail',tr,(-6.45,2.14,.36),[math.sin(math.pi/4),0,0,math.cos(math.pi/4)]),('dials',dial,(0,0,0),None)]
    buf=b'';J={'asset':{'version':'2.0','generator':'Galli bake_heli.py'},'extensionsUsed':['KHR_mesh_quantization'],'extensionsRequired':['KHR_mesh_quantization'],'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':'heli','children':list(range(1,len(parts)+1))}],'meshes':[],'materials':[{'name':'paint'},{'name':'glass','alphaMode':'BLEND'}],'accessors':[],'bufferViews':[]}
    def add(a,typ,ct,tgt,norm=False,mm=False):
        nonlocal buf
        while len(buf)%4:buf+=b'\0'
        J['bufferViews'].append({'buffer':0,'byteOffset':len(buf),'byteLength':a.nbytes,'target':tgt,**({'byteStride':a.itemsize*a.shape[1]} if a.ndim>1 else{})});buf+=a.tobytes();d={'bufferView':len(J['bufferViews'])-1,'componentType':ct,'count':len(a),'type':typ}
        if norm:d['normalized']=True
        if mm:d['min']=a.min(0).tolist();d['max']=a.max(0).tolist()
        J['accessors'].append(d);return len(J['accessors'])-1
    for name,M,at,q in parts:
        P,N,C,I=pack(M);print(name,'triangles',len(I)//3,'corners',len(P));at_={'POSITION':add(P,'VEC3',5126,34962,mm=True),'NORMAL':add(np.hstack([np.round(N*127),np.zeros((len(N),1))]).astype('i1'),'VEC3',5120,34962,True),'_CRM':add(C,'VEC4',5121,34962,True)}
        if name=='dials':at_['TEXCOORD_0']=add(np.stack([(P[:,2]+.36)/.96,1-(P[:,1]-1.31)/.245],1).astype('f4'),'VEC2',5126,34962)
        J['meshes'].append({'name':name,'primitives':[{'attributes':at_,'indices':add(I,'SCALAR',5123,34963),'material':1 if name=='glass' else 0}]});nd={'name':name,'mesh':len(J['meshes'])-1,'translation':list(at)}
        if q:nd['rotation']=q
        J['nodes'].append(nd)
    while len(buf)%4:buf+=b'\0'
    J['buffers']=[{'byteLength':len(buf)}];j=json.dumps(J).encode();j+=b' '*(-len(j)%4);open(out,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(buf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(buf),0x004E4942)+buf);print('letters',n,'bytes',len(buf))
main(sys.argv[1])
