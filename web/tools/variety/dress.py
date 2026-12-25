"""What people in Nepal add to their cars, laid on by touching the car's own surface. The same for every car.
Options (src/fleetlooks.js): 1 garland 2 load under a tarpaulin 3 sacks, gas and mattress 4 dashboard cloth, figure, flags 5 mud flaps 6 window visors 7 stickers 8 bumper guard 9 roof carrier 10 taxi sign 11 lemon and chillies 12 side steps 13 spare wheel at the back 14 taped lamp and lost wheel cap 15 learner's sheet"""
from veh import *
mat('lemon',hexc('e8d23a'),.5);mat('chili',hexc('3f8f2a'),.4);mat('gas',hexc('b8201c'),.45);mat('rustd',(.045,.026,.017),.9);mat('tape',hexc('b99a62'),.6);mat('matt',hexc('9a4a6a'),.95);mat('smoke',(.02,.022,.025),.12);mat('fr',hexc('c4202a'),.9);mat('fw',hexc('e9e6da'),.9);mat('fg',hexc('2a8a4a'),.9);mat('fy',hexc('e8b81e'),.9);mat('fb',hexc('2a5fb0'),.9);mat('gold',(.75,.48,.10),.35,.6)
for n in('nep','learn','panel','band','panel2','band2','gril','lens','louv','eye','horn'):mat('S:'+n,(1,1,1),dict(gril=.5,lens=.08,louv=.35).get(n,.4))
class Hit:
    """where a line meets the car"""
    def __init__(s,L):s.P=np.concatenate([q[0] for q in L]);s.N=np.concatenate([q[1] for q in L]);s.e1=s.P[:,1]-s.P[:,0];s.e2=s.P[:,2]-s.P[:,0]
    def __call__(s,o,d):
        o=A(o,float);d=unit(d);h=np.cross(d,s.e2);a=(s.e1*h).sum(1);a=np.where(abs(a)<1e-12,1e-12,a);t0=o-s.P[:,0];u=(t0*h).sum(1)/a;q=np.cross(t0,s.e1);v=(q@d)/a;t=(s.e2*q).sum(1)/a;ok=(u>-1e-6)&(v>-1e-6)&(u+v<1+1e-6)&(t>1e-4)
        if not ok.any():return None
        i=np.where(ok)[0][t[ok].argmin()];n=s.N[i,0]*(1-u[i]-v[i])+s.N[i,1]*u[i]+s.N[i,2]*v[i];n=unit(n);return o+d*t[i],n if n@d<0 else -n
def decal(g,hit,c,d,w,h,m,part,up=(0,1,0),off=.004,n=None,cut=True):
    """a picture laid on the car: seen along d at c, w wide, h high"""
    d=unit(d);u=A(up,float);r=unit(np.cross(d,u));u=np.cross(r,d);k=n or g.pick(4,2,1);k2=max(1,k//2);o=A(c,float)-d*2;G=np.zeros((k+1,k2+1,3));N=np.zeros_like(G);U=np.zeros((k+1,k2+1,2))
    for i in range(k+1):
        for j in range(k2+1):
            q=hit(o+r*(i/k-.5)*w-u*(j/k2-.5)*h,d)
            if q is None:return False
            G[i,j]=q[0]+q[1]*off;N[i,j]=q[1];U[i,j]=(i/k,j/k2)
    p=g.part;g.part=part;g.quads(G,N,m+'!' if cut and m[:2]=='S:' else m,U);g.part=p;return True
def bar(g,pts,r,m,part='body',n=(7,4,3),k=5):
    p=g.part;g.part=part;g.tube(curve(pts,g.pick(k,2,1)) if len(pts)>2 else pts,r,m,g.pick(*n));g.part=p
# where the grille of a small car is, as a part of its height
EV=dict(Compact=(.365,.505,.25),Hatch=(.455,.575,.23),SwiftA=(.40,.52,.22),TallA=(.40,.52,.22))
for k in list(MAT):
    if k[:2]=='S:':mat(k+'!',(1,1,1),.4)
def dress(g,D,W,info):
    Q=g.Q;n=Q==0;T=D['name'];L,Wd,H=D['L'],D['W'],D['H'];tr=[q[:2] for q in D['body']+D['glass']+[z for v in D['lamps'].values() for z in v]]+[(q[1],q[2]) for q in D.get('plain',[]) if q[3]=='body'];hit=Hit(tr);G=np.concatenate([q[0] for q in D['glass']]);C=G.mean(1);NG=unit(np.cross(G[:,1]-G[:,0],G[:,2]-G[:,0]));gn=np.concatenate([q[1] for q in D['glass']]).mean(1);hi=C[:,1]>.56*H;big=(T=='PickupD')
    ws=G[hi&(gn[:,0]>.22)&(abs(gn[:,2])<.75)].reshape(-1,3);rg=G[hi&(gn[:,0]<-.22)&(abs(gn[:,2])<.42)].reshape(-1,3);sd=G[hi&(gn[:,2]>.55)].reshape(-1,3)
    ctr=ws[abs(ws[:,2])<Wd*.36] if (abs(ws[:,2])<Wd*.36).any() else ws;xb,yb=ctr[ctr[:,1].argmin()][:2];xt,yt=ctr[ctr[:,1].argmax()][:2];zw=abs(ws[:,2]).max()
    rc=rg[abs(rg[:,2])<Wd*.36] if (abs(rg[:,2])<Wd*.36).any() else rg;xr,yr=rc[rc[:,1].argmin()][:2];xrt,yrt=rc[rc[:,1].argmax()][:2]
    R=W['wr2'];F=W['wf0'];r=float(D['wheels']['wf0'][1]);roof=lambda x,z:(lambda q:q[0][1] if q else H)(hit((x,H+1,z),(0,-1,0)));front=lambda y,z:(lambda q:q or (A([L/2,y,z]),A([1.,0,0])))(hit((L/2+2,y,z),(-1,0,0)));back=lambda y,z:(lambda q:q or (A([-L/2,y,z]),A([-1.,0,0])))(hit((-L/2-2,y,z),(1,0,0)));side=lambda x,y,k:(lambda q:q or (A([x,y,k*Wd/2]),A([0,0,float(k)])))(hit((x,y,k*(Wd/2+2)),(0,0,-k)))
    if T=='Hatch2':decal(g,hit,(L/2,.535,0),(-1,0,0),.93,.27,'S:gril','body',off=.010,n=8 if n else 4,cut=False)
    info['hgt']=H;info['glassbase']=[float(xb),float(yb)]
    # ---- 1 flowers over the nose, a string down each side of the bonnet
    yg=.47*H if T not in('VanHire','Mpv') else .45*H
    k=g.pick(24,8,4);p=g.part;g.part='body#1';z=np.linspace(-.40*Wd,.40*Wd,k+1);P=A([front(yg-.055*H*(1-(2*v/(.8*Wd))**2),v)[0]+A([.022,0,0]) for v in z]);zz=np.linspace(-.42*Wd,.42*Wd,49);xx=A([max(front(yg-a,v)[0][0] for a in(.01,.05)) for v in zz]);xx=A([max(xx[max(0,i-5):i+6]) if abs(v)<.30*Wd else xx[i] for i,v in enumerate(zz)]);P[:,0]=np.maximum(P[:,0],np.interp(z,zz,xx)+.012);s=np.arange(k+1)%2;g.tube(P,np.where(s,.030,.017),'mari',g.pick(6,3,3))
    if n:
        for i in range(3,k-1,5):g.tube(P[i-1:i+2]+A([.004,0,0]),[.018,.034,.018],'mariy',6)
    g.part=p
    # ---- 11 one lemon and green chillies on a thread, against the evil eye
    if Q<2 and T not in('VanHire','Mpv'):
        a,_=front(.27*H,.18*Wd);g.part='body#11';x,y,zz=a+A([.02,0,0]);g.tube([(x,y+.05,zz),(x,y-.13,zz)],.003,'black',3);g.lathe([(0,-.026),(.018,-.018),(.024,0),(.018,.018),(0,.027)],(x,y-.13,zz),(0,1,0),'lemon',g.pick(9,5),hard=80)
        for i in range(g.pick(6,3)):e=1 if i%2 else -1;g.tube([(x,y+.02-i*.020,zz),(x+.004,y+.012-i*.02,zz+e*.03),(x,y-.004-i*.02,zz+e*.052)],[.006,.006,.001],'chili',g.pick(5,3))
        g.part='body'
    # ---- 7 and 15 stickers
    if Q<2:
        ym=yr+(yrt-yr)*.23
        decal(g,hit,(xr,ym,0),(1,0,0),min(.80,Wd*.46),.115,'S:slogan','body#7')
        decal(g,hit,(xr,yr+(yrt-yr)*.55,-.27*Wd),(1,0,0),.14,.14,'S:nep','body#7');decal(g,hit,(-L/2,yr-.10*H if T!='Hatch80' else yr-.09,.24*Wd),(1,0,0),.12,.12,'S:sticker','body#7')
        decal(g,hit,(xb,yt-(yt-yb)*.10,-.30*Wd),(-1,0,0),.11,.11,'S:nep','body#7')
        decal(g,hit,(xr,yr+(yrt-yr)*.45,.24*Wd),(1,0,0),.17,.17,'S:learn','body#15');decal(g,hit,(xb+.5,yb-.04,-.22*Wd),(-1,-.6,0),.17,.17,'S:learn','body#15')
    # ---- 6 dark shields over the side windows
    if Q<2 and len(sd):
        top=sd[:,1].max();u=sd[sd[:,1]>top-.10];x0,x1=u[:,0].min()+.04,u[:,0].max()-.02;xs=np.linspace(x0,x1,g.pick(10,5));g.part='body#6'
        for e in(1,-1):
            a=[];b=[]
            for x in xs:
                t=side(x,top+.012,e)[0];v=side(x,top-.062,e)[0];a.append(t+A([0,0,e*.006]));b.append(v+A([0,0,e*.034]))
            P=A([a,b]).transpose(1,0,2);N=np.broadcast_to(A([0,.35,e*.93]),P.shape);g.quads(P,N,'smoke')
        g.part='body'
    # ---- 5 mud flaps with a saying
    if Q<2:
        zf=abs(R[2]);w=.21 if not big else .28;y0,y1=.13,.13+r*1.05;g.part='body#5'
        for wx,pic in((R[0],'S:slogan'),(F[0],None)):
            for e in(1,-1):
                x=wx-r-.045;g.box((x,(y0+y1)/2,e*zf),(.010,y1-y0,w),'rubber')
                if pic:m=(y0+y1)/2-.02;quad(g,[(x-.0065,m+.022,e*zf-w*.46),(x-.0065,m+.022,e*zf+w*.46),(x-.0065,m-.022,e*zf+w*.46),(x-.0065,m-.022,e*zf-w*.46)],pic,n=(-1,0,0))
        g.part='body'
    # ---- 9 roof carrier; the pickup has rails over its bed instead
    x1=xt-.10;x0=min(max(xrt+.12,x1-1.5),x1-1.05) if not big else -L/2+.14;zr=Wd*.33;cx=(x0+x1)/2;rt=max(roof(x1-.05,0),roof(cx,0),roof(x0+.05,0),roof(cx,zr),roof(x1-.05,zr),roof(x0+.05,zr))+.055 if not big else 0
    if big:
        bx1=xrt-.10;bx0=-L/2+.10;zz=Wd*.455;ybed=min(roof(-L/2+.7,0),roof(-L/2+1.0,.2));yr_=roof((bx0+bx1)/2,zz);h=.42;rl=lambda e,z:[(bx0,yr_-.01,z),(bx0,yr_+h,z),(bx1,yr_+h,z),(bx1,yr_-.01,z)]
        for e in(1,-1):
            z=e*zz;bar(g,[(bx0,yr_+h,z),(bx1,yr_+h,z)],.020,'blue','body#9');bar(g,[(bx0,yr_+h*.55,z),(bx1,yr_+h*.55,z)],.013,'blue','body#9')
            for x in np.linspace(bx0,bx1,g.pick(5,3,2)):bar(g,[(x,yr_-.03,z),(x,yr_+h,z)],.016,'blue','body#9')
        for y in(yr_+h,yr_+h*.55):bar(g,[(bx1,y,-zz),(bx1,y,zz)],.018,'blue','body#9')
        cx=(bx0+bx1)/2;lx=bx1-bx0-.15;tarp(g,cx,ybed+.02,0,0,0,0) if 0 else None
        g.part='body#2';g.box((cx,ybed+(yr_-ybed+.12)/2,0),(lx,yr_-ybed+.10,zz*1.8),'S:tarp' if 0 else 'blue');g.part='body';tarp(g,cx,yr_+.10,0,lx+.05,.34,zz*1.94,part='body#2')
        sacks(g,[(bx1-.35-i*.34,zc,.17,.36) for i in range(4 if Q<2 else 2) for zc in(-.38,.38)],ybed,'rope','body#3')
        if Q<2:
            g.part='body#3'
            for zc in(-.42,-.08,.26):gas(g,(bx0+.22,ybed,zc))
            g.part='body'
        info['bed']=[float(bx0),float(bx1),float(ybed)]
    else:
        for e in(1,-1):bar(g,[(x0,rt,e*zr),(x1,rt,e*zr)],.014,'dullsteel','body#9');bar(g,[(x0,rt+.085,e*zr),(x1,rt+.085,e*zr)],.011,'dullsteel','body#9')
        for x in np.linspace(x0,x1,g.pick(6,3,2)):bar(g,[(x,rt+.085,-zr),(x,rt,-zr+.001),(x,rt,zr-.001),(x,rt+.085,zr)],.011,'dullsteel','body#9',k=1)
        if n:
            for x in(x0+.1,x1-.1):
                for e in(1,-1):y=roof(x,e*zr*1.06);bar(g,[(x,rt,e*zr),(x,y-.01,e*zr*1.08)],.016,'black','body#9')
        lx=min(1.35,x1-x0-.08);tarp(g,cx,rt+.015,0,lx,.33,zr*1.85,part='body#2')
        g.part='body#3';ma=min(1.2,lx);g.box((cx,rt+.06,0),(ma,.10,zr*1.7),'matt',.04 if n else 0,seg=2);g.part='body'
        sacks(g,[(cx+.30-i*.32,-.02,.15,zr*.75) for i in range(g.pick(2,2,1))],rt+.11,'rope','body#3')
        if Q<2:
            g.part='body#3'
            for zc in(-.16,.18):gas(g,(cx-.42,rt+.11,zc))
            g.part='body'
    info['rack']=[float(x0),float(x1),float(rt)]
    # ---- 10 the lamp of a taxi
    if T in('Hatch2','Sedan','Wagon','Hatch80','Compact','Hatch','OldSaloon'):
        xx=xt-.32;y=roof(xx,0);g.part='body#10';g.box((xx,y+.07,0),(.13,.12,.46),'yellow',.02 if n else 0)
        for e,m in((1,'S:taxi'),(-1,'S:taxiN')):quad(g,[(xx+e*.067,y+.118,e*.20),(xx+e*.067,y+.118,-e*.20),(xx+e*.067,y+.022,-e*.20),(xx+e*.067,y+.022,e*.20)],m,n=(e,0,0))
        g.part='body'
    # ---- small cars: 8 = electric: a smooth nose instead of the grille, a word at the back
    if T in EV:
        ya,yb_,zw_=EV[T];zs=np.linspace(-zw_,zw_,g.pick(13,7,4))*Wd;t=np.linspace(0,1,g.pick(6,3,2));P=[]
        for z in zs:
            lo=front(ya*H,z)[0][0];up=front(yb_*H,z)[0][0];e=min(1,(1-abs(z)/(zw_*Wd))*5);row=[]
            for v in t:y=(ya+(yb_-ya)*v)*H;sx=front(y,z)[0][0];row.append((max(sx,(lo+(up-lo)*v)*1.0+.02*math.sin(math.pi*v)*0)*1.0+.007*e if e>0 else sx,y,z))
            P.append(row)
        P=A(P);N=unit(np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)));N*=np.where(N[...,:1]<0,-1,1);g.part='body#8';g.quads(P,N,'bodyA');g.part='body'
        if Q<2:decal(g,hit,(-L/2,yr-.06,-.20*Wd),(1,0,0),.34,.05,'S:elec','body#8')
    if T in('VanHire','Mpv'):
        xx=xt-.35;y=roof(xx,0);g.part='body#10';g.box((xx,y+.06,0),(.20,.10,1.0),'lgrey',.03 if n else 0);g.box((xx,y+.075,.36),(.215,.09,.26),'red',.03 if n else 0);g.box((xx,y+.075,-.36),(.215,.09,.26),'blue',.03 if n else 0);g.part='body'   # lamps of ambulance and police
        if Q<2:
            for part,big_,small,back_ in(('body#13','S:amb','S:ambN','S:ambN'),('body#14','S:polE','S:pol','S:pol'),('body#11','S:schoolE','S:school','S:school')):
                for e in(1,-1):decal(g,hit,(-.60,.445*H,e*Wd/2),(0,0,-e),1.9,.24,big_ if e>0 else small,part,n=8 if n else 4)
                decal(g,hit,(L/2-.5,yb-.09,0),(-1,-.9,0),.95,.13,small,part,n=6 if n else 3);decal(g,hit,(-L/2,yr-.13,0),(1,0,0),.80,.11,back_,part)
    if T=='Jeep' and Q<2:   # a plain grille of level bars
        ps=[front(y,z)[0][0] for y in np.linspace(.42*H,.56*H,6) for z in np.linspace(-.25,.25,9)];xg=np.percentile(ps,80);g.box((xg-.005,.49*H,0),(.02,.15*H,.60),'gloss');[g.box((xg+.010,.49*H+(i-1.5)*.036*H,0),(.02,.016*H,.58),'dullsteel',.004 if n else 0) for i in range(4)]
    # ---- 8 steel guard, 12 steps, 13 spare wheel
    if T in('Suv','PickupD','VanHire','Mpv'):
        x,y,_=front(.30*H,0)[0];xf=max(front(v,0)[0][0] for v in(.25*H,.33*H,.42*H,.5*H))+.075;y0,y1=.24*H,.50*H;z=Wd*.24
        for e in(1,-1):bar(g,[(xf-.12,y0-.05,e*z),(xf,y0+.03,e*z),(xf,y1-.03,e*z),(xf-.09,y1+.02,e*z)],.024,'steel','body#8',(9,5,3))
        for v,q in((y0+.06,Wd*.42),((y0+y1)/2+.02,z),(y1-.02,z)):bar(g,[(xf-.03 if q>z else xf,v,-q),(xf+.005,v,0),(xf-.03 if q>z else xf,v,q)],.019,'steel','body#8',(8,5,3))
    if T in('Suv','PickupD','Jeep','VanHire','Mpv'):
        a,b=F[0]-r-.12,R[0]+r+.12
        for e in(1,-1):z=e*(Wd/2+.03);bar(g,[(a,.34,e*(Wd/2-.15)),(a-.10,.33,z),(b+.10,.33,z),(b,.34,e*(Wd/2-.15))],.030,'dullsteel','body#12',(8,4,3),2)
    if T=='Suv':
        for m,P,N,u in[('T:wheel',D['wheels']['wr3'][2],D['wheels']['wr3'][3],D['wheels']['wr3'][4])]:
            M=rot((0,1,0),-math.pi/2) ;c=back(.52*H,0)[0];sg=1 if P[...,2].mean()*0>=0 else 1;P2=P@M.T;P2=P2 if abs(P2[...,0].min()-(-1)*P2[...,0].max())<9 else P2;g.part='body#13';g.add(P2+A([c[0]-(P2[...,0].max())-.01,c[1]+.02,0]),N@M.T,m,u);g.part='body'
    # ---- 14 a lamp held with tape, a wheel without its cap
    if Q<2 and T not in('VanHire','Mpv'):
        lp=np.concatenate([q[0] for q in D['lamps'].get('clear',[])]) if D['lamps'] else np.concatenate([q[1] for q in D.get('plain',[]) if q[0] in('lamp','S:lens')]);lp=lp.reshape(-1,3);lp=lp[(lp[:,0]>0)&(lp[:,2]>0)&(lp[:,1]>.40*H*.9)];c=(lp.min(0)+lp.max(0))/2;w=np.ptp(lp[:,2])*1.05;h=np.ptp(lp[:,1])
        for t in(.55,-.55):decal(g,hit,(c[0],c[1],c[2]),(-1,0,-.15),w*1.05,.035,'tape','body#14',up=(0,math.cos(t),math.sin(t)),off=.006,n=4)
        g.part='body#14';w2=W['wr3'];g.lathe([(r*.60,.004),(r*.55,-.004),(r*.30,.010),(r*.12,.016),(0,.016)],(w2[0],w2[1],D['wheels']['wr3'][2][...,2].max()+w2[2] if len(D['wheels']['wr3'])>3 else w2[2]+.07),(0,0,1),['under','dullsteel','rustd','under'],g.pick(16,8),hard=50);g.part='body'
    # ---- 4 dashboard cloth, small figure, flags; the wheel on the right, seats
    if n:
        info.update(cabin(g,D,hit,xb,yb,xt,yt,zw,Wd,H,T))
    return info
def gas(g,c):
    x,y,z=c;g.lathe([(0,0),(.13,0),(.15,.03),(.15,.30),(.12,.36),(.05,.39)],(x,y,z),(0,1,0),'gas',g.pick(12,6),hard=50)
    if g.Q==0:g.lathe([(.08,.38),(.08,.45),(.072,.45),(.072,.38)],(x,y,z),(0,1,0),'gas',10)
def cabin(g,D,hit,xb,yb,xt,yt,zw,Wd,H,T):
    yd=yb+.005;xd=xb-.10;zc=Wd*.21;w=min(zw,Wd*.42)*1.7
    g.part='body#4';P=A([[(xd-.02-.24*i/3-(.02 if i==3 else 0),yd+.018-(.09 if i==3 else 0),(j/6-.5)*w*.86) for j in range(7)] for i in range(4)]);g.quads(P,np.broadcast_to(A([0,1.,0]),P.shape),'S:cloth',A([[(j/6*.999,i/3) for j in range(7)] for i in range(4)]));f=A([xd-.12,yd+.02,-.04]);g.lathe([(.036,0),(.036,.012),(.028,.018),(.030,.034),(.018,.055),(.012,.062),(.017,.075),(.012,.092),(0,.105)],f,(0,1,0),'gold',12,hard=80);g.lathe([(.036,-.002),(.024,.003),(.036,.008)],f+A([-.012,.066,0]),(1,0,0),'brass',12)
    t=np.linspace(0,1,15);q=[]
    for i,v in enumerate(t):
        zf=(v-.5)*w*.80;a=hit((xb+2,yt-.055-.03*4*v*(1-v)*1.,zf),(-1,0,0));q.append((a[0] if a else A([xt,yt-.06,zf]))+A([-.045,-.006,0]))
    g.tube(q,.0025,'rope',3)
    for i in range(14):
        a,b=q[i]+(q[i+1]-q[i])*.1,q[i]+(q[i+1]-q[i])*.9;d=A([.0,-.052,0]);g.add([[a,b,b+d],[a,b+d,a+d]],[[A([1.,0,0])]*3]*2,('fb','fw','fr','fg','fy')[i%5])
    g.part='body';out={}
    if T!='Hatch80':
        g.box((xb-.24,yb-.13,0),(.34,.24,w*.98),'dash',.05,seg=2);c=(xb-.52,yb-.075,zc);out['helm']=helm(g,c,(-.90,.43,0),.178)
        for z in(-zc,zc):g.box((c[0]+.11,yb-.02,z) if z>0 else (c[0]+.13,yb-.10,z),(.05,.07,.26),'gloss',.015)
    else:
        P=np.concatenate([q[1] for q in D['plain'] if q[3]=='helm']).reshape(-1,3);c=P.mean(0);out['helm']=dict(c=[float(v) for v in c],axis=[-.92,.39,0])
        for i,q in enumerate(g.L):
            if q[0]=='helm' and c[2]<0:g.L[i]=(q[0],q[1],(q[2]*A([1,1,-1.]))[:,[0,2,1]],(q[3]*A([1,1,-1.]))[:,[0,2,1]],q[4])
        if c[2]<0:out['helm']['c'][2]=-out['helm']['c'][2]
    fl=yb-.62*H/1.45;xs=c[0]-.42;S=[]
    rows=[xs]+([xs-.80] if T!='PickupD' else [xs-.72])+([xs-1.55] if T in('VanHire','Mpv') else [])
    for i,x in enumerate(rows):
        if i==0:
            for z in(-zc,zc):seat(g,x,z,.47,fl+.26,'seat','seat',.62);g.box((x-.33,fl+.26+.66,z),(.09,.16,.25),'seat',.03);S.append([round(float(x),2),round(float(fl+.30),2),round(float(z),2)])
        else:seat(g,x,0,Wd*.74,fl+.26,'seat','seat',.56);S+=[[round(float(x),2),round(float(fl+.30),2),round(float(z),2)] for z in(-zc,0,zc)]
    out['seats']=S;return out
