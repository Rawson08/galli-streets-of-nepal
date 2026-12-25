"""3. The new electric microbus: one smooth box, closed face with a line of light, big curved windscreen, sliding door on the left, high seats for fourteen."""
from veh import *
L=5.45;WX=(1.72,-1.50);WR=.345
def lean(y):return np.interp(y,[.25,.6,.95,1.15,1.6,2.0,2.2],[.05,0,.07,.18,.56,.88,1.12])
def tail(y):return np.interp(y,[.25,1.0,1.8,2.2],[.03,0,.05,.13])
PLAN=[(2.72,0),(2.70,.36),(2.63,.66),(2.48,.85),(2.22,.93),(1.7,.945),(.6,.95),(-.9,.95),(-2.0,.945),(-2.45,.92),(-2.64,.80),(-2.71,.50),(-2.73,0)]
ROWS=[(.27,.07),(.32,.015),(.55,-.004),(.85,-.006),(1.12,.012),(1.5,.035),(1.85,.065),(2.02,.095),(2.12,.15),(2.19,.24),(2.22,.36)]
FLOOR=.58;SEATS=[]
for i,x in enumerate((.35,-.42,-1.19)):
    for z in((-.62,-.18,.62) if i else (-.18,.62)):SEATS.append([x,FLOOR+.40,z])
def build(Q):
    s=Body(Q,PLAN,ROWS,lean,tail,(1.5,2.55),(-2.0,-2.62),.035,seam=-2.42);g=s.g;n=s.near;s.arch=[(x,.42) for x in WX];st=g.pick(.35,1.2,5)
    for k in(1,-1):s.deco(-1.35,.62,.55,.90,'S:name',k)
    # ---- one dark band of glass from the windscreen to the back
    for k in(1,-1):
        b=[(1.66,1.16),(-2.36,1.22),(-2.30,1.86),(1.10,1.90),(1.32,1.72)];s.add(s.side(dens(rpoly(b,[.05,.10,.10,.08,.05],g.pick(4,2,1)),st),k),'gloss',.006 if n else 0,'rubber' if n else None)
        if Q<2:
            for a,c,t in((.72,1.56,1),(-.42,.64,0),(-1.36,-.50,0),(-2.28,-1.44,0)):
                q=[(c,1.20),(a,1.21),(a,1.85),(c-(.40 if t else 0),1.86)];s.add(s.side(dens(rpoly(q,.05,g.pick(3,1)),st),k),'glass',.012 if n else 0)
    # ---- windscreen and face
    ws=[(-.86,1.10),(.86,1.10),(.80,1.55),(.70,1.92),(-.70,1.92),(-.80,1.55)];s.add(s.fr(dens(rpoly(ws,[.08,.08,.02,.10,.10,.02],g.pick(4,2,1)),g.pick(.16,.5,2))),'gloss',.004 if n else 0,'rubber' if n else None)
    s.add(s.fr(dens(rpoly([(-.80,1.15),(.80,1.15),(.745,1.55),(.65,1.87),(-.65,1.87),(-.745,1.55)],[.07,.07,.02,.09,.09,.02],g.pick(4,2,1)),g.pick(.16,.5,2))),'glass' if Q<2 else 'gloss',.010 if n else 0)
    s.add(s.fr(dens(rpoly([(-.80,.80),(.80,.80),(.76,.90),(-.76,.90)],.045,g.pick(4,1)),g.pick(.14,.6,2))),'gloss',.008 if n else 0,'black' if n else None)
    for k in(1,-1):
        z=sorted((.52*k,.78*k));s.add(s.fr(dens(rpoly([(z[0],.66),(z[1],.66),(z[1],.765),(z[0],.765)],.03,g.pick(4,1)),g.pick(.1,1))),'screen',.022 if n else 0,'chrome' if n else None)
    s.add(s.fr(dens(rpoly([(-.62,.36),(.62,.36),(.56,.50),(-.56,.50)],.04,g.pick(3,1)),.3)),'under',.04 if n else 0,'black' if n else None)
    if Q<2:s.line(s.fr(dens([(-.86,.60),(.86,.60)],.2,False)),.007,.008);s.fdeco(-.42,1.93,.42,2.03,'S:led',.004,.2)
    # ---- doors: front pair, sliding door left with its rail, back
    D=(-.46,.62);dp=dens(rect(D[0],.40,D[1],1.90,.06,None,g.pick(3,1)),.4 if n else 1.5)
    if n:s.add(s.side(dp,-1),None,0,'black',lip=.05)
    elif Q==1:s.line(s.side(dp,-1),.014,0,True)
    if Q<2:
        for k in(1,-1):
            s.line(s.side(rpoly([(1.62,.42),(.68,.42),(.68,1.88),(1.18,1.90),(1.62,1.16)],.05),k),.007,.008,True);s.add(s.side(rect(.76,1.00,.92,1.03,.012),k),'dullsteel',-.014 if n else 0,'dullsteel' if n else None)
            s.add(s.side(dens(rect(-2.4,.285,2.3,.345),1.2),k),'black')
        s.line(s.side(dens([(-2.35,1.10),(-.5,1.10)],.4,False),-1),.012,.014);s.line(s.side(rect(-2.10,.72,-1.90,.92,.03),1),.006,.006,True)
    s.add(s.rr(dens(rpoly([(-.74,1.26),(.74,1.26),(.68,1.84),(-.68,1.84)],.08,g.pick(4,1)),.4 if n else 3)),'gloss',.005 if n else 0,'rubber' if n else None)
    s.add(s.rr(dens(rpoly([(-.69,1.31),(.69,1.31),(.635,1.79),(-.635,1.79)],.06,g.pick(4,1)),.4 if n else 3)),'glass' if Q<2 else 'gloss',.010 if n else 0)
    if Q<2:s.fdeco(-.40,1.02,.40,1.18,'S:slogan',0,.4,True);s.line(s.rr(dens(rect(-.78,.52,.78,1.88,.07),.4)),.008,.010,True);s.add(s.rr(dens(rect(-.70,.36,.70,.44,.03),.4)),'black')
    for k in(1,-1):
        z=sorted((.74*k,.885*k));s.add(s.rr(rect(z[0],.80,z[1],1.24,.03)),'red',.005 if n else 0,'black' if n else None)
        if Q<2:s.add(s.rr(rect(z[0]+.02,.84,z[1]-.02,.93,.015)),'amber')
    if n:s.add(s.rr(dens(rect(-.80,.99,.80,1.010),.3)),'red')
    for x in WX:s.wheelhole(x,.425,WR+.01,.52,trim=('black',.03))
    s.skin((9,14,8),[.27,.32,.52,.75,1.0,1.2,1.45,1.7,1.9,2.02,2.12,2.19,2.22] if n else None);s.roof();s.under(.34)
    # ---- the line of light, lamps, wiper, badge-free nose
    if Q<2:
        q=[s.fx(.905+.02*abs(z),z)[0]+A([.006,0,0]) for z in np.linspace(-.84,.84,g.pick(13,5))];g.tube(q,.011,'ledw',g.pick(6,3))
        for k in(1,-1):
            for z in(.59,.71):p,nn=s.fx(.712,z*k);s.lamp(p-nn*.02,unit(nn+A([1.,0,0])),.040)
            p=[s.fx(.60+.0*t,z*k)[0]+A([.012,0,0]) for t,z in((0,.58),(1,.80))];g.tube(p,.010,'amber',g.pick(5,3))
    else:
        for k in(1,-1):p,nn=s.fx(.712,.65*k);g.lathe([(.05,.02),(0,.02)],p,(1,0,0),'lamp',6)
    if n:
        for a,b in((.70,.0),(-.04,-.66)):
            p0=s.fx(1.13,a)[0]+A([.02,0,.0]);p1=s.fx(1.22,(a+b)/2)[0]+A([.03,.0,0]);g.tube([p0,p1],.008,'black',5);g.tube([s.fx(1.19+.06*t,a-.05+(b-a+.1)*t)[0]+A([.016,.004,0]) for t in np.linspace(0,1,7)],.007,'rubber',4)
    for k in(1,-1):
        c=A([1.46,1.24,k*1.10]);p=s.on(1.40,1.17,k)[0];g.tube([p,c],.020,'black',g.pick(6,3));g.box(c+A([.02,.06,0]),(.11,.20,.21),'livery' if Q<2 else 'black',.035 if n else 0,seg=2)
        if Q<2:g.box(c+A([-.037,.06,0]),(.004,.165,.17),'chrome',skip='X')
    g.box((-.55,2.255,0),(1.25,.08,1.05),'livery',.035 if n else 0,seg=2)
    for wx,z,w in((WX[0],.80,.20),(WX[1],.80,.20)):s.flap(wx,.42,z,w,y0=.12,y1=.40)
    if Q<2:garland(g,s.fx(1.86,-.66)[0]+A([.04,0,0]),s.fx(1.86,.66)[0]+A([.04,0,0]),.13,r=.024)
    if n:
        g.part='door';dq=offset(dp,-.007);xx=s.side([(D[0]-.01,1.2),(D[1]+.01,1.2)],-1)[:,0];w=s.side(rect(D[0]+.05,1.21,D[1]-.05,1.84,.05,.4),-1)
        patch(g,s.S,np.linspace(xx.min(),xx.max(),5),np.interp([.39,.7,1.0,1.4,1.92],s._y,s._h),'livery',[reg(offset(w,.03),'gloss'),reg(w,'glass',.004)],area=s.side(dq,-1));p=s.on(D[1]-.10,1.02,-1)[0];g.box(p-A([0,0,.012]),(.03,.14,.02),'dullsteel',.006);g.part='body'
    # ---- inside
    if Q<2:
        if n:s.inner(-2.5,1.5,FLOOR,2.02,[(-2.36,1.16,1.60,1.90,0),(D[0],.4,D[1],1.90,-1)],'cream')
        g.box((-.45,FLOOR,0),(3.9,.03,1.80),'carpet',skip='xXzZy' if not n else 'y');g.box((-.7,2.05,0),(3.2,.02,1.55),'cream',skip='xXzZY')
        for i,x in enumerate((.35,-.42,-1.19)):
            seat(g,x,.62,.44,FLOOR+.40,'seatg',tall=.66,cover='white')
            if i:seat(g,x,-.40,.86,FLOOR+.40,'seatg',tall=.66,cover='white')
            else:seat(g,x,-.18,.42,FLOOR+.40,'seatg',tall=.66,cover='white')
        seat(g,-1.98,0,1.62,FLOOR+.40,'seatg',tall=.66,cover='white');seat(g,1.12,.46,.50,FLOOR+.30,'seatb',tall=.66);seat(g,1.12,-.40,.62,FLOOR+.30,'seatb',tall=.66)
        px=[(2.02,1.14),(1.88,1.21),(1.72,1.19),(1.64,1.08),(1.66,.80)];zz=np.linspace(-.84,.84,7);pr=curve(px,3);t=unit(np.gradient(pr,axis=0));N=np.stack([t[:,1],-t[:,0]],1);N*=np.where((N@A([-.6,1.]))[:,None]<0,-1,1);g.quads(np.stack([np.stack([pr[:,0]-.10*abs(z)**2,pr[:,1],0*pr[:,0]+z],1) for z in zz]),np.stack([np.stack([N[:,0],N[:,1],0*N[:,0]],1)]*len(zz)),'dash')
        if n:g.box((1.72,1.28,.02),(.02,.15,.26),'gloss',.008);g.box((1.68,1.25,.46),(.03,.09,.24),'gloss',.01);g.tube([(1.6,.62,.06),(1.58,.98,.08)],.012,'black',6)
        s.hl=helm(g,(1.50,1.27,.46),(-.80,.60,0),.19)
        g.part='body#4'
        for k in(1,-1):
            for x in(.56,-.46,-1.40):
                m=g.pick(9,4);t=np.linspace(-.10,.10,m);P=np.stack([np.stack([x+t*(1+.2*y_),0*t+1.86-.62*y_,k*(.85+.03*y_+.010*np.sin(t*110))],1) for y_ in(0,.55,1)]);u=np.stack([np.stack([(t+.1)/.2,0*t+y_],1) for y_ in(0,.5,1)]);g.quads(P,np.broadcast_to(A([0,0,1.*k]),P.shape),'S:cloth',u)
        g.part='body'
    def face(g,r,z,n_):
        for i in range(g.pick(8,5,4)):
            a=2*math.pi*i/g.pick(8,5,4);e=A([math.cos(a),math.sin(a),0]);f=A([-math.sin(a),math.cos(a),0]);g.quads(np.stack([np.stack([e*r*.16+f*r*.13+A([0,0,z]),e*r*.16-f*r*.13+A([0,0,z])]),np.stack([e*r+f*r*.20+A([0,0,z]),e*r-f*r*.20+A([0,0,z])])]),np.broadcast_to(A([0,0,1.]),(2,2,3)),'alloy')
        g.lathe([(r*.24,z),(r*.22,z+.012),(0,z+.012)],(0,0,0),(0,0,1),'gloss',g.pick(12,6,4))
    wheels(s,WHEELS,WR,.10,.215,'alloy',alloy=face)
    return s
WHEELS={'wf0':(WX[0],WR,.80),'wf1':(WX[0],WR,-.80),'wr2':(WX[1],WR,.80),'wr3':(WX[1],WR,-.80)}
if __name__=='__main__':
    b=[build(q) for q in(0,1,2)]
    write2('EMicro',dict(zip(('near','mid','low'),[x.g for x in b])),dict(flip=False,glass=.55,len=L,wid=1.9,hgt=2.3,paint=(.8,.8,.78),wheels={k:list(v) for k,v in WHEELS.items()},wr=WR,ww=[.10,.10],helm=b[0].hl,door={'axis':[1,0,0],'slide':[-1.12,0,-.07],'x':[-.46,.62],'side':-1},seats=[[1.12,FLOOR+.30,.46],[1.12,FLOOR+.30,-.40]]+SEATS+[[-1.98,FLOOR+.40,z] for z in(-.60,-.2,.2,.60)],crew=[.35,FLOOR+.40,-.62],aisle={'x':[-1.6,.9],'y':FLOOR,'w':.34},steps=[[.08,FLOOR-.14]]))
