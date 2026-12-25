"""Common parts of our cars: skins of the lower body and the cabin, bonnet, roof, arches, wheels, lamps, seats. The cars themselves: cars.py"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')).replace('\\','/')
def ip(P):x=[p[0] for p in P];y=[p[1] for p in P];o=np.argsort(x);return lambda v:np.interp(v,A(x,float)[o],A(y,float)[o])
class Car:
    """c: plan = half outline from above, front, side, back = [(set in, share of the height)..] from below upwards, low(x), top(x) = lower edge and shoulder;
    cab = columns of the cabin [(foot, head)], from the middle of the windscreen round to the middle of the back window"""
    def __init__(s,Q,**c):
        s.g=Geo(Q);s.Q=Q;s.near=Q==0;s.__dict__.update(c);g=s.g;P=s.plan;net=[];k=len(P)
        for i,p in enumerate(P):
            a,b=A(P[max(0,i-1)],float),A(P[min(k-1,i+1)],float);t=unit(b-a);n=A([-t[1],t[0]]);n=n if n@A(p)>0 else -n
            if i in(0,k-1):n=A([1. if i==0 else -1.,0.])
            f=n[0]**2;E=s.front if n[0]>0 else s.back;lo,to=s.low(p[0]),s.top(p[0]);col=[]
            for (d,h),(d2,h2) in zip(s.side,E):D=d*(1-f)+d2*f;H=h*(1-f)+h2*f;q=A(p,float)-n*D;col.append((q[0],lo+(to-lo)*H,0 if i in(0,k-1) else max(0,q[1])))
            net.append(col)
        s.S=Ring(net);W=s.wheels;s.RA=s.R+s.gap;fl,cr=s.flare,s.crease
        def bump(P):
            x,y=P[...,0],P[...,1];o=0*x
            for wx in W:r=np.hypot(x-wx,y-s.wy);o=o+fl*np.exp(-(np.maximum(r-s.RA,0)/.075)**2)*(np.abs(P[...,2])>s.wid*.3)
            for yc,h,w,x0,x1 in cr:o=o+h*np.exp(-((y-yc(x))/w)**2)*smooth(x0-.12,x0+.12,x)*(1-smooth(x1-.12,x1+.12,x))*(np.abs(P[...,2])>s.wid*.3)
            return o
        s.S.bump=bump
        cn=[]
        for foot,head,bu in s.cab:
            a,b=A(foot,float),A(head,float);d=b-a;o=A([d[1]*0,0,0]);h=unit([a[0]-s.cx,0,a[2]*1.4]) if a[2]>.01 else A([1. if a[0]>s.cx else -1.,0,0]);col=[a+d*t+h*bu*4*t*(1-t) for t in(-.07,.22,.45,.68,.88)]+[b,b-h*s.rr*.45+A([0,s.rr*.42,0]),b-h*s.rr*1.35+A([0,s.rr*.62,0]),b-h*s.rr*2.1+A([0,s.rr*.70,0])]
            if a[2]<=.01:
                for q in col:q[2]=0
            cn.append(col)
        s.T=Ring(cn)
    # places on the skins
    def sd(s,q,S=None):return (S or s.S).inv(q,'z')
    def fr(s,q,S=None):
        S=S or s.S;q=A(q,float);r=S.inv(np.stack([np.abs(q[:,0]),q[:,1]],1),'x');r[:,0]*=np.where(q[:,0]<0,-1,1);return r
    def bk(s,q,S=None):
        S=S or s.S;q=A(q,float);S.front=-1;r=S.inv(np.stack([np.abs(q[:,0]),q[:,1]],1),'x',.1201);S.front=1;r[:,0]=np.where(q[:,0]<0,2*S.W-r[:,0],r[:,0]);return r
    def at(s,x,z=None,front=True):
        """how far round the car a place is: from its x on the side, or its z on the front or back"""
        y=(s.low(x)+s.top(x))/2 if z is None else s.ym
        return (s.sd([(x,y)])[0,0]) if z is None else (s.fr([(z,y)]) if front else s.bk([(z,y)]))[0,0]
    def pt(s,q,S=None):S=S or s.S;q=A(q,float).reshape(-1,2);return S.p(q[:,0],q[:,1]),S.n(q[:,0],q[:,1])
    def both(s,i0):s.g.mirror(i0)
    def arches(s,n0=20,n1=11):
        """holes for the wheels, with an edge turned in, and the wells behind"""
        R=[];g=s.g;n=g.pick(n0,n1)
        for wx in s.wheels:
            a0=math.asin(np.clip((s.low(wx)+.012-s.wy)/s.RA,-1,1));c=circle((wx,s.wy),s.RA,n,a0,math.pi-a0);c=s.sd(c);c=np.concatenate([[(c[0,0],-.06)],c,[(c[-1,0],-.06)]]);R.append(reg(c,None,0,'gap',lip=.05))
            i0=g.mark();zz=s.wz-s.ww-.05;zo=s.wid/2-.055;a=np.linspace(a0,math.pi-a0,g.pick(12,6));r=s.RA;P=np.stack([np.stack([wx+r*np.cos(a),s.wy+r*np.sin(a),0*a+z],1) for z in(zo,zz)]);N=np.stack([np.stack([-np.cos(a),-np.sin(a),0*a],1)]*2);g.quads(P,N,'gap');g.flat(circle((0,0),r,g.pick(12,6),a0,math.pi-a0),[],(wx,s.wy,zz),(1,0,0),(0,1,0),'gap');s.both(i0)
        return R
    def lower(s,regs,lines,m='paint',nx=(7,3,2),ny=(9,5)):
        g=s.g;S=s.S;lo=min(s.wheels);xs=[0]
        c0,c1=S.inv([(s.corner[0],s.ym)],'z',.05)[0,0],S.inv([(s.corner[1],s.ym)],'z',.05)[0,0];a=np.linspace(0,c0,g.pick(8,5));b=np.linspace(c0,c1,g.pick(22,7));c=np.linspace(c1,S.W,g.pick(7,4));xs=sorted(set([*a,*b,*c]));xs[-1]=S.W
        ys=list(np.interp(np.linspace(0,1,g.pick(19,6))**1,[0,1],[0,S.H]));i0=g.mark();patch(g,S,xs,ys,m,regs,lines);s.both(i0)
    def bonnet(s,xc,regs=(),lines=(),cowl=.10,up=.02):
        """from the front edge to the foot of the windscreen at xc in the middle; the last bit is the black panel with the wipers"""
        g=s.g;S=s.S;n=36;ac=s.at(s.corner[0]);e=lambda a,b:S.p(np.linspace(a,b,n),np.full(n,S.H));k=S.inv([(s.xside,s.ym)],'z')[0,0];F=e(0,ac);D=e(ac,k);t=np.linspace(0,1,n);B=np.stack([xc+(D[-1,0]-xc)*t**2.2,s.yc+(D[-1,1]-s.yc)*t**2,D[-1,2]*t],1)
        M=np.stack([F[0,0]+(xc-F[0,0])*t,F[0,1]+(s.yc-F[0,1])*(1-(1-t)**1.6)+up*np.sin(math.pi*t),0*t],1);C=s.C=Coons(F,B,M,D);C.bump=s.hood if hasattr(s,'hood') else None;i0=g.mark();v=C.W*(1-cowl/(F[0,0]-xc));R=[reg([(v,-.1),(C.W+.1,-.1),(C.W+.1,C.H+.1),(v,C.H+.1)],'black',.012,'black')]+list(regs)
        L=list(lines)
        if s.near:L+=[groove(C,[(0.012,-.01),(.012,C.H*.80),(.03,C.H*.93),(.10,C.H*.972),(C.W*.5,C.H*.985),(v-.01,C.H*.985)],.007,.010)]
        else:L+=[groove(C,[(.012,-.01),(.012,C.H*.86),(.08,C.H*.97),(v,C.H*.985)],.012,0)]
        patch(g,C,np.linspace(0,C.W,g.pick(11,5)),np.linspace(0,C.H,g.pick(9,4)),'paint',R,L);s.both(i0);return C
    def cabin(s,regs,lines=(),m='paint'):
        g=s.g;T=s.T;xs=np.linspace(0,T.W,g.pick(30,12));ys=np.linspace(0,T.H,g.pick(11,6));i0=g.mark();patch(g,T,xs,ys,m,regs,lines);s.both(i0)
    def roof(s,up=.02,m='paint',regs=(),lines=()):
        g=s.g;T=s.T;n=30;e=lambda a,b:T.p(np.linspace(a,b,n),np.full(n,T.H));a,b=s.rc;a=T.inv([(a,s.yr)],'z',.02)[0,0];b=T.inv([(b,s.yr)],'z',.02)[0,0];F,D,B=e(0,a),e(a,b),e(T.W,b);t=np.linspace(0,1,n);M=np.stack([F[0,0]+(B[0,0]-F[0,0])*t,F[0,1]+(B[0,1]-F[0,1])*t+up*np.sin(math.pi*t),0*t],1);C=s.Rf=Coons(F,B,M,D);i0=g.mark();patch(g,C,np.linspace(0,C.W,g.pick(11,5)),np.linspace(0,C.H,g.pick(7,4)),m,regs,lines);s.both(i0);return C
    def glass(s,poly,where,rim=.022,d=.006,m='glass',frame='rubber',r=.03,step=.25,seg=None):
        """a window with its black seal. where = sd, fr or bk"""
        g=s.g;f={'sd':s.sd,'fr':s.fr,'bk':s.bk}[where];q=rpoly(poly,r,seg or g.pick(4,1));q=dens(q,step if s.near else step*2);o=dens(rpoly(offset(rpoly(poly,0),rim),np.asarray(r)*1.2+rim*.5,seg or g.pick(4,1)),step if s.near else step*2);out=[]
        if frame:out.append(reg(f(o,s.T),frame))
        out.append(reg(f(q,s.T),m,d,frame or 'rubber'));return out
    def under(s,y=.20):
        g=s.g;a,b=s.wheels;zz=s.wz-s.ww-.05;e=s.plan[0][0]-.12;f=s.plan[-1][0]+.12;r=s.RA;g.box(((e+f)/2,y,0),(e-f,.02,zz*2),'under',skip='xXzZ')
        for x0,x1 in((e,a+r),(a-r,b+r),(b-r,f)):
            if x0-x1>.03:
                k=.10 if x1>f+.01 and x0<e-.01 else .20;x0-=(k-.05)*.8 if x0==e else 0;x1+=(k-.05)*.8 if x1==f else 0
                i0=g.mark();g.box(((x0+x1)/2,y,(zz+s.wid/2-k)/2),(x0-x1,.02,s.wid/2-k-zz),'under',skip='zZ');s.both(i0)
        if s.near:g.tube([(a-.2,y-.02,.1),(b+.4,y-.03,.12),(b-.25,y-.01,s.wid*.27)],.022,'dullsteel',6);g.lathe([(0,-.24),(.055,-.23),(.07,-.1),(.07,.1),(.055,.23),(0,.24)],(b-.32,y+.0,.05),(0,0,1),'dullsteel',10);g.tube([(b-.3,y+.0,s.wid*.27),(f-.13,y+.015,s.wid*.27)],.02,'dullsteel',8)
    # ---- inside
    def inside(s,floor=.28,dash=(.62,.95),seat='seat',seat2='seat2',cloth=None,rows=1,lining='liner',door='dash2',wins=()):
        g=s.g;n=s.near;S,T=s.S,s.T;w=s.wid/2
        if not n:return
        # linings: doors below the windows, frames round them, roof
        L=Moved(T,.022);i0=g.mark();patch(g,L,np.linspace(0,T.W,14),np.linspace(0,T.H,5),lining,[reg(p,None) for p in wins]);s.both(i0)
        x0,x1=s.sd([(dash[0]+.12,s.ym)])[0,0],s.sd([(s.wheels[1]+s.RA+.03,s.ym)])[0,0];L=Moved(S,.055);yy=[np.interp(v,S.p(np.full(300,(x0+x1)/2),np.linspace(0,S.H,300))[:,1],np.linspace(0,S.H,300)) for v in(floor,(floor+s.ym)/2,s.ym+.1)]+[S.H];i0=g.mark();patch(g,L,np.linspace(x0,x1,6),yy,door);s.both(i0)
        C=s.Rf;L=Moved(C,.03);i0=g.mark();patch(g,L,np.linspace(0,C.W,4),np.linspace(0,C.H,4),lining);s.both(i0)
        for i in range(0):pass
        g.box(((dash[0]+s.back_x)/2,floor,0),(dash[0]-s.back_x+.4,.02,w*1.7),'carpet',skip='xXzZy')
        # dashboard: a shape drawn from the side, drawn out across the car
        dx,dy=dash;pr=curve([(dx+.32,dy-.02),(dx+.18,dy+.005),(dx+.05,dy-.01),(dx-.03,dy-.06),(dx-.02,dy-.14),(dx+.05,dy-.22),(dx+.07,dy-.34),(dx+.12,dy-.42)],3);zz=np.linspace(-(w-.10),w-.10,7);t=unit(np.gradient(pr,axis=0));N=np.stack([t[:,1],-t[:,0]],1);N=N*np.where((N@A([-1,.6]))[:,None]<0,-1,1);P=np.stack([np.stack([pr[:,0]-.05*0+(-.03*(z/w)**2)*-1,pr[:,1],0*pr[:,0]+z],1) for z in zz]);g.quads(P,np.broadcast_to(np.concatenate([N,0*N[:,:1]],1),P.shape),'dash')
        h,hd=s.seat['h'],s.seat['g'];zc=h[2]
        # clocks in their hood, vents, radio, lever
        i0=g.mark();g.lathe([(.0,.0),(.105,.0),(.112,.05),(.095,.055)],(dx+.03,dy+.0,zc),(-1,.25,0),'dash',14,a0=0,a1=2*math.pi)
        for q,r in((-.055,.034),(.03,.045)):g.lathe([(r,0),(r*.96,.006),(0,.005)],(dx+.0,dy+.012,zc+q),(-1,.35,0),['chrome','white'],14)
        g.box((dx-.015,dy-.13,0),(.05,.16,.24),'gloss',.012);g.box((dx-.044,dy-.10,0),(.004,.045,.18),'lampd');
        for q in(-.06,0,.06):g.lathe([(.016,0),(.014,.018),(0,.018)],(dx-.04,dy-.18,q),(-1,0,0),'steel',8)
        for q in(-w+.22,w-.22,-.17,.17):
            if abs(q-zc)>.14:g.box((dx-.022,dy-.075,q),(.03,.05,.09),'gloss',.01)
        xl=(h[0]+hd[0])/2+.10;g.tube([(xl,floor,0),(xl-.05,floor+.24,.0)],.012,'black',6);g.lathe([(0,-.03),(.02,-.02),(.026,.005),(.016,.03),(0,.034)],(xl-.055,floor+.26,0),(-.1,1,0),'gloss',10);g.box((xl-.12,floor+.04,0),(.6,.09,.17),'dash',.03)
        # seats: cushion, back and head rest with a rounded front
        def chair(x,z,y,wd,m,m2,tall=.60,rest=True):
            g.box((x+.02,y-.055,z),(.50,.15,wd),m,.05,rot((0,0,1),.10),2);g.box((x+.03,y+.012,z),(.42,.035,wd*.56),m2,.016,rot((0,0,1),.10));R=rot((0,0,1),.24);u=R@A([0,1,0]);b=A([x-.24,y-.03,z]);g.box(b+u*tall*.5,(.13,tall,wd),m,.05,R,2);g.box(b+u*tall*.52+R@A([.062,0,0]),(.02,tall*.72,wd*.54),m2,.009,R)
            if rest:g.box(b+u*(tall+.10),(.09,.15,wd*.52),m,.04,R,2);[g.tube([b+u*(tall-.02)+A([0,0,q]),b+u*(tall+.06)+A([0,0,q])],.007,'steel',5,caps=False) for q in(-.05,.05)]
            g.box((x,y-.17,z),(.40,.12,wd*.8),'black')
        for z in(zc,-zc):chair(h[0]-.0,z,h[1]-.055,.46 if s.wid<1.6 else .50,seat,seat2)
        y=h[1]-.05
        for k in range(rows):x=h[0]-.80-.72*k;W_=s.wid*.72;g.box((x,y-.05,0),(.48,.16,W_),seat,.05,rot((0,0,1),.08),2);R=rot((0,0,1),.26);u=R@A([0,1,0]);b=A([x-.25,y-.03,0]);g.box(b+u*.29,(.13,.58,W_),seat,.05,R,2);[g.box((b+u*.60+A([0,0,q])),(.08,.12,.24),seat,.035,R) for q in(-W_*.28,W_*.28)]
        g.box((s.back_x+.13,s.yc-.02,0),(.26,.02,s.wid*.76),'dash') if s.shelf else None
        # mirror, visors
        x,yy_=s.mir;g.box((x,yy_,0),(.025,.055,.20),'gloss',.012);g.tube([(x+.01,yy_+.02,0),(x+.05,yy_+.07,0)],.008,'black',5)
        s.helm(hd,zc)
    def helm(s,hd,zc,r=.182):
        g=s.g;i0=g.mark();c=A([hd[0]+.055,hd[1]-.055,zc]);ax=unit([-.86,.50,0]);u=unit(np.cross(ax,[0,0,1]));u=u if u[1]>0 else -u;v=A([0,0,1.]);t=np.linspace(0,2*math.pi,29)[:-1];g.tube(c+r*(np.cos(t)[:,None]*u+np.sin(t)[:,None]*v),.0145,'gloss',8,closed=True)
        for k in(1.75,-1.75,math.pi):e=math.cos(k)*u+math.sin(k)*v;g.tube([c-ax*.018+e*.04,c-ax*.012+e*r*.6,c+e*r],[.017,.013,.011],'dash',6,caps=False,squash=(.55,ax))
        g.lathe([(.062,-.035),(.066,-.01),(.05,.008),(0,.014)],c,ax,'dash',16);g.tag(i0,'helm');s.hc=dict(c=[float(q) for q in c],axis=[float(q) for q in ax]);g.tube([c-ax*.03,c-ax*.30],.03,'dash',8)
        for q in(-1,1):g.tube([c-ax*.05+v*q*.03,c-ax*.045+v*q*.17+u*.02],.007,'black',5)
    # ---- small things outside
    def handle(s,x,y,m='paint',l=.17):
        g=s.g;p,n=s.pt(s.sd([(x,y)]));p,n=p[0],n[0]
        i0=g.mark()
        if s.near:g.box(p+n*.018,(l,.028,.014),m,.006,rot((1,0,0),0));[g.box(p+n*.006+A([q,0,0]),(.022,.024,.024),m) for q in(-l/2+.014,l/2-.014)];g.box(p-n*.004+A([0,0,0]),(l*.62,.05,.012),'gap',.004)
        else:g.box(p+n*.010,(l,.03,.02),m if m!='paint' else 'black',skip='z')
        s.both(i0)
    def mirror(s,x,y,m='paint',w=.17,h=.115,out=.10,deep=.085):
        """door mirror: a soft shell with the glass set in its back"""
        g=s.g;i0=g.mark();p,n=s.pt(s.sd([(x,y)],s.T),s.T);p=p[0];c=p+A([.02,h*.45,out]);nu,nv=g.pick(12,6),g.pick(8,4);u=np.linspace(0,math.pi*.5,nv);v=np.linspace(0,2*math.pi,nu+1);e=.62;sp=lambda q,k:np.sign(q)*np.abs(q)**k
        X=np.stack([np.stack([deep*np.cos(a)**.8+0*v,h/2*math.sin(a)**.7*sp(np.sin(v),e),w/2*math.sin(a)**.7*sp(np.cos(v),e)],1) for a in u]);N=unit(X/A([deep,h/2,w/2])**2+1e-6);g.quads(c+X,N,m);q=X[-1][:-1,[2,1]]*.90;g.flat(q[::-1],[],c+A([-.004,0,0]),(0,0,-1),(0,1,0),'chrome');rim=X[-1][:-1];g.add([[c+rim[i],c+rim[(i+1)%nu],c+rim[(i+1)%nu]*.90+A([-.004,0,0])] for i in range(nu)]+[[c+rim[i],c+rim[(i+1)%nu]*.90+A([-.004,0,0]),c+rim[i]*.90+A([-.004,0,0])] for i in range(nu)],[[(-1,0,0)]*3]*(2*nu),'black')
        g.tube([p-A([0,-.0,.02]),c+A([.01,-h*.30,-w*.3])],.022 if s.near else .02,'black',g.pick(7,4));s.both(i0)
    def wipers(s,feet,l=.46,back=None,lean=.30):
        g=s.g
        if s.Q>1:return
        for z in feet:
            y0=s.yw;a,na=s.pt(s.fr([(z,y0+.015)],s.T),s.T);b,nb=s.pt(s.fr([(z-l*.86,y0+l*.30)],s.T),s.T);c,nc=s.pt(s.fr([(z-l*.36,y0+l*.17)],s.T),s.T);g.tube([a[0]+na[0]*.012-A([0,.03,0]),a[0]+na[0]*.014,c[0]+nc[0]*.013],.006,'black',g.pick(5,3));k=[];
            for t in np.linspace(0,1,g.pick(6,3)):p,n=s.pt(s.fr([(z+.05+(-l*.95)*t,y0+.03+l*lean*t)],s.T),s.T);k.append(p[0]+n[0]*.005)
            g.tube(k,.0065,'rubber',g.pick(4,3))
    def lamp(s,poly,f=None,d=.045,eyes=(),amber=None,m='lampd',clear=True,rim='chrome'):
        """head lamp cut into the skin (metres round the car, height): bowl, reflectors and the clear cover"""
        S=s.S;q=S.way(poly);g=s.g;R=[]
        if s.near:
            R=[reg(offset(q,.004),'gap'),reg(q,m,d,'lamp')];i0=g.mark()
            for a,y,r,k in eyes:
                p,n=s.pt(S.way([(a,y)]));p,n=p[0],unit(n[0]*A([1,.25,.55])+A([.55,0,0]));c=p-unit(s.pt(S.way([(a,y)]))[1][0])*(d-.002);g.lathe([(r*1.08,-.01),(r*1.08,.016),(r,.020),(r*.93,.012),(r*.55,.004),(r*.42,.012),(r*.34,.026),(0,.034)],c,n,['steel','chrome','chrome','lamp','lamp','chrome','bulb'] if k else ['steel','chrome','chrome','amber','amber','amber','amber'],18)
            s.both(i0)
            if clear:
                i0=g.mark();X,Y=q[:,0],q[:,1];T_,V=cut2d(q);
                Pc=S.p(V[:,0],V[:,1]);Nc=S.n(V[:,0],V[:,1]);g.add((Pc-Nc*.002)[T_],Nc[T_],'clear');s.both(i0)
        else:
            R=[reg(q,'lamp',.004)]
            for a,y,r,k in eyes:c=S.way([(a,y)])[0];R.append(reg(circle(c,r*.95,7),'lampd' if k else 'amber',.004));R.append(reg(circle(c,r*.45,5),'bulb' if k else 'amber',.004))
        return R
def wheelset(s,cover,pos=None):
    """four wheels; cover(g, rim radius, face z) draws the outside of the rim"""
    g=s.g
    for nm,x,z in(('wf0',s.wheels[0],s.wz),('wf1',s.wheels[0],-s.wz),('wr2',s.wheels[1],s.wz),('wr3',s.wheels[1],-s.wz)):
        i0=g.mark();r,n=wheel(g,s.R,s.ww,{'rim':s.rim});w=s.ww
        g.lathe([(r*1.03,w*.80),(r*1.0,w*.86),(r*.955,w*.80),(r*.93,w*.35)],(0,0,0),(0,0,1),s.rimm,n,hard=50);g.lathe([(r*.93,w*.30),(0,w*.30)],(0,0,0),(0,0,1),'under',n);g.lathe([(0,-w*.6),(r,-w*.6)],(0,0,0),(0,0,-1),'under',max(6,n//2))
        if s.near:g.lathe([(r*.72,w*.33),(0,w*.34)],(0,0,0),(0,0,1),'dullsteel',18)
        cover(g,r*.955,w,n)
        if z<0:g.move(i0,rot((0,1,0),math.pi))
        g.move(i0,t=(x,s.wy,z));g.tag(i0,nm)
def dome(g,i0,f):
    for i in range(i0,len(g.L)):
        p,m,P,N,uv=g.L[i];P=P.copy();r=np.hypot(P[...,0],P[...,1]);P[...,2]+=f(r);e=1e-3;k=(f(r+e)-f(np.maximum(r-e,0)))/(2*e);N=N.copy();fl=N[...,2]>.7;u=P[...,:2]/np.maximum(r,1e-6)[...,None];N[...,0]=np.where(fl,-k*u[...,0],N[...,0]);N[...,1]=np.where(fl,-k*u[...,1],N[...,1]);g.L[i]=(p,m,P,unit(N),uv)
def spokes(g,r,z,n,k,inner=.26,outer=.90,gapw=.5,m='alloy',depth=.022,f=None,seg=5,twist=0,hub='steel',nuts=0):
    """a face with k openings; gapw = share of the angle that is open at the rim"""
    i0=g.mark();H=[]
    for i in range(k):
        a=2*math.pi*(i+.5)/k;w=math.pi/k*gapw*1.0;o=[]
        ro,ri=r*outer,r*inner;wi=w*.30
        for t in np.linspace(-1,1,g.pick(seg,3)):o.append((ro*math.cos(a+w*t+twist),ro*math.sin(a+w*t+twist)))
        for t in(1,-1):o.append((ri*1.35*math.cos(a+wi*t),ri*1.35*math.sin(a+wi*t)))
        H.append(rpoly(o,r*.05,2) if g.Q==0 else A(o))
    g.flat(circle((0,0),r,n),H,(0,0,z),(1,0,0),(0,1,0),m,depth if g.Q==0 else 0,wall=m)
    if f:dome(g,i0,f)
    zc=z+(f(np.zeros(1))[0] if f else 0);g.lathe([(r*.20,-.005),(r*.19,.008),(0,.012)],(0,0,zc),(0,0,1),hub,g.pick(14,6),hard=60)
    if nuts and g.Q==0:
        for i in range(nuts):a=2*math.pi*i/nuts;g.lathe([(r*.04,0),(r*.04,.012),(0,.013)],(r*.32*math.cos(a),r*.32*math.sin(a),zc-.004),(0,0,1),'dullsteel',6)
def out(name,make,**info):
    g=make(0);m=make(1);c=g;w=c.wheels;write(f'{ROOT}/build/own/{name}.own',{'near':g.g,'mid':m.g},dict(name=name,flip=False,wheels={'wf0':[w[0],c.wy,c.wz],'wf1':[w[0],c.wy,-c.wz],'wr2':[w[1],c.wy,c.wz],'wr3':[w[1],c.wy,-c.wz]},helm=c.hc,**info))
