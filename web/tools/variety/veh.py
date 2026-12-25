"""Common parts of the many vehicles (buses, vans, trucks): one smooth skin round the body cut by outlines, wells, floors, wheels, lamps, mirrors, seats.
Frame: x ahead, y up, z right. Levels: 0 near and driving, 1 phones and further away, 2 far.
Materials: bodyA (the vehicle's own paint), livery (paint with its stripes), bodyB, bodyC (second and third colour), S:<slot> (a cell of the shared sheet, src/suit.js).
Part names may end in #n: that piece is only there when option n is fitted (src/fleetlooks.js)."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../ownveh'))
from kit import *
import kit
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')).replace('\\','/')
OPT=dict(garland=1,loadA=2,loadB=3,curtain=4,flaps=5,skirt=6,sticker=7,horns=8,rack=9,board=10,x1=11,x2=12,x3=13,x4=14,x5=15)
for n in('bodyA','livery','bodyB','bodyC'):mat(n,(1,1,1),.30)
for n in('name','led','board','slogan','art','win','cloth','sticker','load','sand','hay','box','brick','tail','tarp','seat','check','marks','school','schoolE','amb','ambN','pol','polE','elec','elecN','taxi','taxiN','tour','nosmoke','stop','care','emer','power'):mat('S:'+n,(1,1,1),.4 if n not in('sand','hay','brick','tarp','cloth','check','box','seat') else .95)
mat('mari',hexc('f08a0c'),.9);mat('mariy',hexc('f7c21a'),.9);mat('leaf',hexc('2f7a2c'),.8);mat('ledw',(.95,.97,1.),.15);mat('screen',(.02,.022,.026),.12);mat('grey',hexc('8a8d90'),.6);mat('lgrey',hexc('b9bbb9'),.6);mat('cream',hexc('e4dccb'),.8);mat('wood',hexc('7a5a38'),.85);mat('rope',hexc('c9b68e'),.95);mat('yellow',hexc('e8b414'),.45);mat('rust',hexc('6a3a22'),.95);mat('brass',(.6,.42,.12),.3,.8);mat('blue',hexc('1d5fa8'),.8);mat('seatr',hexc('7a1f2a'),.9);mat('seatb',hexc('24406e'),.9);mat('seatg',hexc('4a4d55'),.9);mat('skin',hexc('8a5a3c'),.8)
def rect(a,b,c,d,r=0,st=None,seg=3):
    q=[(a,b),(c,b),(c,d),(a,d)];q=rpoly(q,r,seg) if np.any(np.asarray(r)>0) else A(q,float);return dens(q,st) if st else q
class Body:
    """plan: half outline from above, front to back. rows: (height, how far in). lean(y) / tail(y): how far the front / the back leans in"""
    def __init__(s,Q,plan,rows,lean=lambda y:0*y,tail=lambda y:0*y,nose=(3,5),rump=(-3,-5),up=.05,seam=None):
        s.g=Geo(Q);s.Q=Q;s.near=Q==0;net=[];n=len(plan);y=A([r[0] for r in rows]);d=A([r[1] for r in rows])
        for i,(x,z) in enumerate(plan):
            a=A(plan[max(0,i-1)],float);b=A(plan[min(n-1,i+1)],float);t=unit(b-a);nn=A([-t[1],t[0]]) if i not in(0,n-1) else A([1. if i==0 else -1.,0]);nn=nn if nn@A([x,z])>0 else -nn
            w=float(smooth(nose[0],nose[1],x));v=float(smooth(-rump[0],-rump[1],-x));net.append([(x-nn[0]*e-w*float(lean(h))+v*float(tail(h)),h,max(0,z-nn[1]*e) if z else 0) for h,e in zip(y,d)])
        s.S=Ring(net);s.plan=plan;s.up=up;s.regs=[];s.lines=[];s.x0,s.x1=plan[-1][0],plan[0][0];s.y0,s.y1=y[0],y[-1];s.wid=max(p[1] for p in plan)*2;s.seamx=seam or s.x0+.32;s.arch=[]
        s._h=np.linspace(0,s.S.H,400);s._y=s.S.p(np.full(400,s.S.W*.5),s._h)[:,1]
    def side(s,q,k):r=s.S.inv(q,'z');return r*A([k,1.])
    def fr(s,q):q=A(q,float);r=s.S.inv(np.stack([np.abs(q[:,0]),q[:,1]],1),'x');r[:,0]*=np.where(q[:,0]<0,-1,1);return r
    def rr(s,q):
        q=A(q,float);S=s.S;S.front=-1;r=S.inv(np.stack([np.abs(q[:,0]),q[:,1]],1),'x',.121);S.front=1;r=r*1.;r[:,0]=np.where(q[:,0]<0,2*S.W-r[:,0],r[:,0]);return r
    def add(s,poly,m,d=0,wall=None,**k):s.regs.append(reg(poly,m,d,wall,**k))
    def line(s,q,w=.008,d=.008,closed=False):s.lines.append(groove(s.S,q,w if s.near else max(w,.014),d if s.near else 0,closed=closed))
    def P(s,q):q=A(q,float).reshape(-1,2);return s.S.p(q[:,0],q[:,1]),s.S.n(q[:,0],q[:,1])
    def on(s,x,y,k=1):p,n=s.P(s.side([(x,y)],k));return p[0],n[0]
    def fx(s,y,z=0):p,n=s.P(s.fr([(z,y)]));return p[0],n[0]
    def bx(s,y,z=0):p,n=s.P(s.rr([(z,y)]));return p[0],n[0]
    # a picture or words on the side, readable from outside: q = x from, y from, x to, y to
    def deco(s,x0,y0,x1,y1,m,k,step=1.2):
        f=lambda P:np.stack([np.clip(((x1-P[...,0]) if k<0 else (P[...,0]-x0))/(x1-x0),0,1),np.clip((y1-P[...,1])/(y1-y0),0,1)],-1);s.add(s.side(dens(rect(x0,y0,x1,y1),step if s.near else 3),k),m,uv=f)
    def fdeco(s,z0,y0,z1,y1,m,d=0,step=.5,back=False):
        f=lambda P:np.stack([np.clip(((z1-P[...,2]) if not back else (P[...,2]-z0))/(z1-z0),0,1),np.clip((y1-P[...,1])/(y1-y0),0,1)],-1);s.add((s.rr if back else s.fr)(dens(rect(z0,y0,z1,y1),step if s.near else 2)),m,d,uv=f,**({'flatn':None} if 0 else {}))
    def wheelhole(s,wx,r,wy,inner,sides=(1,-1),edge=.10,trim=None):
        """opening in the skin with its lip, and the well behind"""
        g=s.g;n=g.pick(20,10,5);lo=s.y0+.012
        for k in sides:
            a0=math.asin(np.clip((lo-wy)/r,-1,1));c=circle((wx,wy),r,n,a0,math.pi-a0)
            if trim and s.Q<2:c2=circle((wx,wy),r+trim[1],n,math.asin(np.clip((lo-wy)/(r+trim[1]),-1,1)),math.pi-math.asin(np.clip((lo-wy)/(r+trim[1]),-1,1)));s.add(s.side(c2,k),trim[0],-.012 if s.near else 0,trim[0] if s.near else None)
            s.add(s.side(c,k),None,0,'under' if s.Q<2 else None,lip=edge)
        a=np.linspace(-.05*math.pi,1.05*math.pi,g.pick(12,6,4));o=s.wid/2-.07;i0=g.mark();P=np.stack([np.stack([wx+r*np.cos(a),wy+r*np.sin(a),0*a+z],1) for z in(o,inner)]);N=np.stack([np.stack([-np.cos(a),-np.sin(a),0*a],1)]*2);g.quads(P,N,'under');g.flat(circle((0,0),r,g.pick(12,6,4),-.05*math.pi,1.05*math.pi),[],(wx,wy,inner),(1,0,0),(0,1,0),'under');g.mirror(i0)
    def skin(s,xs=(9,12,9),ys=None,m='livery',front=None,back=None):
        """all of the skin with what was cut into it"""
        g=s.g;S=s.S;X=S.W;yc=(s.y0+s.y1)*.42;pk=g.pick;a=s.x1-.9;b=s.x0+.9
        c0,c1=S.inv([(s.wid*.40,yc)],'x')[0,0],S.inv([(a,yc)],'z')[0,0];d1=S.inv([(b,yc)],'z')[0,0];d0=s.rr([(s.wid*.40,yc)])[0,0]
        f=[0,*np.linspace(c0,c1,pk(xs[0],5,3)),*np.linspace(c1,d1,pk(xs[1],4,2))[1:-1],*np.linspace(d1,d0,pk(xs[2],5,3)),X];seam=S.inv([(s.seamx,yc)],'z')[0,0];lo,hi=-seam,2*X-seam;al=sorted(set([-v for v in f]+f+[2*X-v for v in f]));al=[v for v in al if lo+.03<v<hi-.03]+[lo,hi]
        h=ys if ys is not None else np.linspace(s.y0,s.y1,pk(11,7,5));h=list(np.interp(h,s._y,s._h));h[0]=0;h[-1]=S.H;patch(g,S,al,h,m,s.regs,s.lines)
    def roof(s,m='livery',regs=(),lines=()):
        g=s.g;S=s.S;n=g.pick(24,10,5);e=lambda a,b:S.p(np.linspace(a,b,n),np.full(n,S.H));yc=(s.y0+s.y1)*.42;xc=S.inv([(s.x1-.45,yc)],'z',.02)[0,0];xb=S.inv([(s.x0+.35,yc)],'z',.02)[0,0];F,B=e(0,xc),e(S.W,xb);sd=e(xc,xb);t=np.linspace(0,1,n);M=np.stack([F[0,0]+(B[0,0]-F[0,0])*t,F[0,1]+(B[0,1]-F[0,1])*t+s.up*np.sin(math.pi*t)**.5,0*t],1);M[0]=F[0];M[-1]=B[0];C=s.C=Coons(F,B,M,sd);i0=g.mark();patch(g,C,np.linspace(0,C.W,g.pick(12,5,3)),np.linspace(0,C.H,g.pick(5,3,2)),m,regs,lines);g.mirror(i0);return C
    def inner(s,x0,x1,y0,y1,holes,m='cream',d=.05,n=6):
        """lining of the side walls; holes = [(x0,y0,x1,y1,side)..]"""
        g=s.g;L=Moved(s.S,d);e0,e1=s.S.inv([(x1,1.2)],'z')[0,0],s.S.inv([(x0,1.2)],'z')[0,0];yy=np.interp([y0,(y0+y1)/2,y1],s._y,s._h)
        for k in(1,-1):
            i0=g.mark();patch(g,L,sorted(k*v for v in np.linspace(e0,e1,n)),yy,m,[reg(s.side(rect(a,b,c,e),k),None) for a,b,c,e,q in holes if q in(0,k)])
            for i in range(i0,len(g.L)):p,mm,P,N,u=g.L[i];g.L[i]=(p,mm,P[:,::-1],-N[:,::-1],u)
    # ---- loose parts
    def lamp(s,c,n,r,kind='lamp',rim='chrome',deep=.03):
        g=s.g;q=g.pick(18,8,5)
        if s.Q<2:g.lathe([(r*1.16,-.02),(r*1.16,deep*.7),(r*1.04,deep),(r,deep*.7)],c,n,rim,q)
        if kind=='lamp':g.lathe([(r,deep*.6),(r*.9,deep*.7),(r*.45,deep*1.5),(r*.40,deep*1.4),(r*.15,deep*1.6),(0,deep*1.6)] if s.near else [(r,deep*.7),(r*.45,deep*1.2),(0,deep*1.2)],c,n,['lamp','lamp','lampd','lamp','bulb'] if s.near else ['lamp','bulb'],q,hard=25)
        else:g.lathe([(r,deep*.6),(r*.6,deep*1.2),(0,deep*1.4)],c,n,kind,q,hard=70)
    def under(s,y=.5,w=.8):
        g=s.g;ex=[s.x1-.25]
        for wx,r in s.arch:ex+=[wx+r,wx-r]
        ex.append(s.x0+.25);g.box(((ex[0]+ex[-1])/2,y,0),(ex[0]-ex[-1],.03,w),'under',skip='xXzZ' if s.Q else '')
        for i in range(0,len(ex),2):
            for k in(1,-1):g.box(((ex[i]+ex[i+1])/2,y,k*(w/2+(s.wid/2-.06-w/2)/2)),(ex[i]-ex[i+1],.03,s.wid/2-.06-w/2),'under',skip='zZ')
    def flap(s,wx,r,z,w,y0=.14,y1=.58,m='rubber',opt=True,pic=None):
        g=s.g
        if s.Q>1:return
        p=g.part;g.part='body#5' if opt else 'body'
        for k in(1,-1):
            x=wx-r-.03;g.box((x,(y0+y1)/2,k*z),(.012,y1-y0,w),m)
            if pic:
                P=A([[[x-.0075,y1-(y1-y0)*b,k*z+(a-.5)*w] for b in(0,1)] for a in(0,1)]);g.quads(P,np.broadcast_to(A([-1.,0,0]),P.shape),pic,A([[[a,b] for b in(0.,1.)] for a in(0.,1.)]))
        g.part=p
    def bigmirror(s,root,tip,h=.40,w=.20,m='black',arm=.018,mid=None):
        """root on the body, tip = middle of the mirror; both sides"""
        g=s.g;i0=g.mark();r,t=A(root,float),A(tip,float);c=A(mid,float) if mid is not None else (r+t)/2+A([.12,.08,.05]);q=curve([r,c,t+A([0,h*.52,0])],g.pick(5,2,1));g.tube(q,arm,m,g.pick(7,4,3));g.box(t,(.085,h,w),m,.035 if s.near else 0,seg=2)
        if s.Q<2:g.box(t-A([.044,0,0]),(.004,h*.86,w*.82),'chrome',skip='X')
        g.mirror(i0)
def quad(g,P,m,uv=((0,0),(1,0),(1,1),(0,1)),n=None):
    """one flat picture: corners top left, top right, bottom right, bottom left as one looks at it"""
    P=A(P,float);n=unit(np.cross(P[2]-P[0],P[1]-P[0])) if n is None else A(n,float);u=A(uv,float);g.add([[P[0],P[1],P[2]],[P[0],P[2],P[3]]],[[n]*3]*2,m,[[u[0],u[1],u[2]],[u[0],u[2],u[3]]])
def garland(g,p,q,sag,r=.03,part='body#1',step=.036):
    k=g.pick(max(4,int(np.linalg.norm(A(q,float)-A(p,float))/step/2)),6,3);t=np.linspace(0,1,k*2+1);P=lerp(p,q,t[:,None]);P[:,1]-=sag*4*t*(1-t);o=g.part;g.part=part;g.tube(P,np.where(np.arange(len(t))%2,r,r*.6),'mari',g.pick(6,3,3))
    if g.Q==0:
        for i in range(5,len(t)-1,8):g.tube(P[i-1:i+2],[r*.7,r*1.15,r*.7],'mariy',6)
    g.part=o
def seat(g,x,zc,w,y,m='seatb',m2=None,tall=.70,cover=None,lean=.22,rest=True):
    """a bench or chair: hips at (x,y); real enough to sit on"""
    n=g.Q==0;R=rot((0,0,1),lean);b=.045 if n else 0;u=R@A([0,1,0]);o=A([x-.22,y-.04,zc]);g.box((x+.02,y-.06,zc),(.46,.13,w),m,b,skip='' if n else 'yx');g.box(o+u*tall*.5,(.10,tall,w*.98),m,b,R,skip='' if n else 'y')
    if n:
        if cover:g.box(o+u*(tall-.12),(.115,.26,w*.94),cover,.03,R)
        for q in(1,-1):g.box((x,y-.24,zc+q*w*.38),(.36,.26,.03),'dullsteel')
        g.box(o+u*tall*.72+A([-.075,0,0]),(.02,.03,w*.6),'dullsteel',.008,R)
def tyre(g,R,w,rim):
    n=g.pick(30,14,8);h=w
    pr=[(rim,-h*.80),(rim*1.05,-h*.93),(rim+(R-rim)*.45,-h),(R*.955,-h*.86),(R*.99,-h*.66),(R,-h*.35),(R,h*.35),(R*.99,h*.66),(R*.955,h*.86),(rim+(R-rim)*.45,h),(rim*1.05,h*.93),(rim,h*.80)] if g.Q==0 else [(rim,-h*.8),(R*.96,-h*.85),(R,-h*.4),(R,h*.4),(R*.96,h*.85),(rim,h*.8)] if g.Q==1 else [(R,-h*.7),(R,h*.7),(rim,h*.75)]
    g.lathe(pr,(0,0,0),(0,0,1),'rubber',n,hard=50);return n
def wheels(s,W,R,w,rim,face='steel',hub='dullsteel',dual=None,alloy=None,nuts=8,cap='chrome',back=True):
    """W = {name:(x,y,z)}; face = colour of the disc; dual = {name} with two tyres; alloy(g,r,z,n) draws its own face"""
    g=s.g;near=g.Q==0
    for nm,(x,y,z) in W.items():
        i0=g.mark();dl=dual and nm in dual;zo=w*.92 if dl else 0;n=tyre(g,R,w,rim);g.move(i0,t=(0,0,zo))
        if dl and g.Q<2:j=g.mark();tyre(g,R,w,rim);g.move(j,t=(0,0,-w*1.18))
        if alloy:g.lathe([(rim*1.03,w*.80),(rim,w*.86),(rim*.95,w*.80),(rim*.93,w*.3)],(0,0,zo),(0,0,1),face,n,hard=50);g.lathe([(rim*.93,w*.25),(0,w*.25)],(0,0,zo),(0,0,1),'under',n);alloy(g,rim*.95,zo+w*.78,n)
        else:
            d=.55 if dl else -.10   # how far the disc lies inside
            z0=zo+w*.80;zi=zo+w*(.80-d*1.0) if dl else zo+w*.72;g.lathe([(rim*1.02,z0),(rim*.96,z0+.012),(rim*.88,zi-.01),(rim*.66,zi-.025),(rim*.50,zi+(.02 if not dl else .01))],(0,0,0),(0,0,1),['steel',face,face,face],n,hard=50)
            g.lathe([(rim*.50,zi+.01),(rim*.36,zi+.03),(rim*.32,zi+(.09 if dl else .05)),(rim*.15,zi+(.11 if dl else .065)),(0,zi+(.112 if dl else .067))],(0,0,0),(0,0,1),[face,hub,hub,cap],g.pick(18,8,5),hard=50)
            if near:
                for k in range(nuts):a=k*2*math.pi/nuts;g.lathe([(rim*.045,0),(rim*.045,.028),(0,.03)],(rim*.43*math.cos(a),rim*.43*math.sin(a),zi+.012),(0,0,1),'dullsteel',6)
                for k in range(nuts):a=(k+.5)*2*math.pi/nuts;g.lathe([(rim*.085,0),(0,.0008)],(rim*.76*math.cos(a),rim*.76*math.sin(a),zi-.012),(0,0,1),'gap',8)
        if back and g.Q<2:g.lathe([(0,-w*.5),(rim,-w*.5)],(0,0,-w*1.18 if dl else 0),(0,0,-1),'under',max(6,n//2))
        if z<0:g.move(i0,rot((0,1,0),math.pi))
        g.move(i0,t=(x,y,z));g.tag(i0,nm)
def helm(g,c,ax,R,m='gloss'):
    i0=g.mark();c=A(c,float);ax=unit(ax);u=unit(np.cross(ax,[0,0,1]));u=u if u[1]>0 or abs(u[1])<.2 and u[0]>0 else -u;v=A([0,0,1.]);t=np.linspace(0,2*math.pi,g.pick(29,12,7))[:-1];g.tube(c+R*(np.cos(t)[:,None]*u+np.sin(t)[:,None]*v),.015,m,g.pick(8,4,3),closed=True)
    for k in(1.75,-1.75,math.pi):e=math.cos(k)*u+math.sin(k)*v;g.tube([c-ax*.02+e*.04,c-ax*.012+e*R*.6,c+e*R],.012,'dash',g.pick(6,3,3),caps=False)
    g.lathe([(R*.32,-.035),(R*.34,-.01),(R*.26,.008),(0,.014)],c,ax,'dash',g.pick(16,6,5));g.tag(i0,'helm');g.tube([c-ax*.03,c-ax*.34],.03,'dash',g.pick(8,4,3));return dict(c=[float(q) for q in c],axis=[float(q) for q in ax])
def tarp(g,x,y,z,l,h,w,m='S:tarp',seed=3,part=None,ropes=3):
    """a load under a cloth"""
    o=g.part;g.part=part or o;n=g.pick(17,7,4);k=g.pick(11,5,3);u,v=np.meshgrid(np.linspace(-1,1,n),np.linspace(-1,1,k),indexing='ij');s=seed;f=lambda u,v:h*np.clip(1-np.abs(u)**6,0,1)*np.clip(1-np.abs(v)**6,0,1)*(1+.13*np.sin(u*5+s)+.10*np.cos(v*6+u*3+s));P=np.stack([x+u*l/2+.02*np.sin(v*9+s),y+f(u,v),z+v*w/2+.02*np.sin(u*11+s)],-1);N=unit(np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)));N*=np.where(N[...,1:2]<0,-1,1);g.quads(P,N,m,np.stack([(u+1)/2,(v+1)/2],-1))
    if g.Q==0:
        for a in np.linspace(-.7,.7,ropes):t=np.linspace(-1,1,17);g.tube(np.stack([0*t+x+a*l/2+.03*np.sin(t*4),y+f(a+0*t,t)+.012,z+t*w/2],1),.008,'rope',4)
    g.part=o
def sacks(g,items,y,m='rope',part=None):
    o=g.part;g.part=part or o
    for x,z,r,l in items:g.lathe([(0,-l),(.6*r,-l*.95),(r*.95,-l*.7),(r,0),(r*.96,l*.65),(.55*r,l*.9),(.35*r,l*1.05),(0,l*1.07)],(x,y+r*.8,z),(.15,0,1),m,g.pick(12,6,4),hard=80)
    g.part=o
def write2(name,levels,info):
    """levels: {'near':Geo,'mid':Geo,'low':Geo}"""
    for g in levels.values():
        for i,q in enumerate(g.L):
            if q[1]=='paint':g.L[i]=(q[0],'bodyA')+q[2:]
    info['name']=name;write(f'{ROOT}/build/own/{name}.own',levels,info)
