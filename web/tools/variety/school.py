"""2. The midi bus of town and valley routes: 8 m, upright face with round lamps, sliding windows with rails, roof carrier and ladder. With yellow paint and option x1 it is the school bus."""
from veh import *
L=8.05;WX=(2.42,-1.72);WR=.43
def lean(y):return np.interp(y,[.3,.7,1.25,1.5,2.0,2.5,2.75,2.95],[.05,0,.02,.06,.17,.29,.40,.55])
def tail(y):return np.interp(y,[.3,1.4,2.4,2.9],[.02,0,.04,.13])
PLAN=[(4.03,0),(4.02,.50),(3.98,.86),(3.86,1.04),(3.62,1.125),(3.1,1.145),(2.0,1.15),(0,1.15),(-2.2,1.15),(-3.3,1.145),(-3.78,1.11),(-3.95,.98),(-4.01,.70),(-4.02,0)]
ROWS=[(.36,.05),(.41,.01),(.80,0),(1.3,0),(1.7,.012),(2.1,.035),(2.45,.06),(2.62,.082),(2.72,.13),(2.79,.21),(2.83,.33)]
FLOOR=.92;SEATS=[]
for i in range(7):
    for z in(-.88,-.48,.48,.88):
        if z<0 and i==0:continue
        SEATS.append([round(1.95-i*.78,2),FLOOR+.45,z])
PX=[2.62,1.42,.22,-.98,-2.18,-3.42]
def build(Q):
    s=Body(Q,PLAN,ROWS,lean,tail,(2.7,3.7),(-3.1,-3.8),.05,seam=-3.6);g=s.g;n=s.near;s.arch=[(x,.52) for x in WX];st=g.pick(.5,1.5,6)
    for k in(1,-1):
        s.deco(-1.0,.98,1.6,1.32,'S:name',k)
        s.deco(-3.45,.92,-2.35,1.36,'S:art',k)
    # ---- side windows: one frame, two sliding panes, two rails outside
    for k in(1,-1):
        for i in range(5):
            b,a=PX[i]-.05,PX[i+1]+.05
            if k<0 and i==4 and 0:continue
            fr=dens(rect(a-.03,1.52,b+.03,2.46,.07,None,g.pick(3,1)),st)
            s.add(s.side(fr,k),'black' if Q else 'gloss',.012 if n else 0,'rubber' if n else None)
            if Q<2:
                m=(a+b)/2
                for q0,q1,d in((a,m+.02,.0),(m-.02,b,.012)):s.add(s.side(dens(rect(q0,1.56,q1,2.42,.04,None,g.pick(2,1)),st),k),'glass',.018+d if n else 0,'alloy' if n else None)
        dr=[(3.52,1.42),(2.86,1.42),(2.86,2.44),(3.30,2.44)]
        if k>0:s.add(s.side(dens(rpoly(dr,.05,g.pick(3,1)),st),k),'glass' if Q<2 else 'gloss',.012 if n else 0,'rubber' if n else None)
    # ---- windscreen in one piece, corners, lit or painted board above
    ws=[(-1.0,1.36),(1.0,1.36),(.94,2.42),(-.94,2.42)];s.add(s.fr(dens(rpoly([(a*1.03,1.33 if b<2 else 2.45) for a,b in ws],.10,g.pick(3,1)),g.pick(.2,.6,2))),'gloss' if Q else 'rubber');s.add(s.fr(dens(rpoly(ws,.08,g.pick(3,1)),g.pick(.2,.6,2))),'glass' if Q<2 else 'gloss',.012 if n else 0)
    # ---- passenger door, front left, folding; emergency door right at the back
    D=(2.76,3.46);dp=rect(D[0],.50,D[1],2.46,.05,.5 if n else 1.5,g.pick(3,1))
    if n:s.add(s.side(dp,-1),None,0,'black',lip=.06)
    else:
        s.add(s.side(dp,-1),'livery');s.line(s.side(dp,-1),.02,0,True)
        if Q<2:s.add(s.side(rect(D[0]+.06,1.24,D[1]-.06,2.38,.05,1),-1),'glass')
    if Q<2:
        s.line(s.side(rect(2.84,.62,3.50,1.34,.05,.6),1),.007,.008,True);s.line(s.side(rect(-3.38,.74,-2.24,1.44,.05,.6),1),.008,.009,True)
        for k in(1,-1):
            for a,b in((1.6,.45),(.35,-.95)):s.line(s.side(rect(b,.47,a,.86,.03,.6),k),.007,.008,True)
            for y in(1.46,.90):s.line(s.side(dens([(-3.7,y),(2.7,y)],.8,False),k),.010,.006)
            s.add(s.side(dens(rect(-3.6,.375,3.4,.415),2),k),'black')
        for y in np.linspace(.54,.80,g.pick(5,3)):s.add(s.side(rect(-3.32,y-.014,-2.8,y+.014),-1),'gap',.01 if n else 0,'black' if n else None)
    # ---- face: grille panel, round lamps on it, bumper
    s.add(s.fr(dens(rpoly([(-1.0,.78),(1.0,.78),(.98,1.10),(-.98,1.10)],.07,g.pick(3,1)),.4)),'black' if Q else 'dash',.02 if n else 0,'chrome' if n else None)
    if Q<2:
        for y in np.linspace(.84,1.04,g.pick(5,3)):s.add(s.fr(dens(rect(-.44,y-.013,.44,y+.013),.4)),'dullsteel',-.012 if n else 0,'dullsteel' if n else None)
        s.fdeco(-.42,1.14,.42,1.28,'S:slogan',0,.4)
    # ---- back: window, words, lamps, ladder
    s.add(s.rr(dens(rpoly([(-.80,1.62),(.80,1.62),(.76,2.36),(-.76,2.36)],.08,g.pick(3,1)),.5 if n else 3)),'rubber' if n else 'gloss');s.add(s.rr(dens(rpoly([(-.75,1.67),(.75,1.67),(.71,2.31),(-.71,2.31)],.06,g.pick(3,1)),.5 if n else 3)),'glass' if Q<2 else 'gloss',.01 if n else 0)
    if Q<2:s.fdeco(-.66,.72,.12,1.18,'S:tail',0,.5,True);s.line(s.rr(dens(rect(-.80,.66,.80,1.26,.05),.5)),.008,.01,True)
    for k in(1,-1):
        z0,z1=sorted((.86*k,1.0*k))
        for a,b,m in((.86,.99,'amber'),(1.0,1.16,'red'),(1.17,1.27,'white')):s.add(s.rr(rect(z0,a,z1,b,.015)),m,.004 if n else 0,'black' if n else None)
    for x in WX:s.wheelhole(x,.55,WR+.01,.60 if x>0 else .36,trim=('black',.035))
    s.skin((8,14,8),[.36,.41,.72,1.0,1.4,1.8,2.2,2.5,2.62,2.72,2.79,2.83] if n else None);s.roof();s.under(.42)
    # ---- parts on the face
    for k in(1,-1):
        for z,r in((.80,.095),(.585,.075)):
            p,nn=s.fx(.94,z*k)
            if Q<2:s.lamp(p,unit(nn+A([1.,0,0])),r)
            else:g.lathe([(r,.02),(0,.02)],p,(1,0,0),'lamp',6)
        if Q<2:p,nn=s.on(3.70,1.10,k);g.box(p,(.12,.07,.03),'amber',.01 if n else 0)
    i0=g.mark();q=[(3.60,1.17),(3.92,1.06),(4.09,.72),(4.12,0),(4.09,-.72),(3.92,-1.06),(3.60,-1.17)]
    for (xa,za),(xb,zb) in zip(q,q[1:]):
        c=A([(xa+xb)/2,.52,(za+zb)/2]);ln=math.hypot(xb-xa,zb-za);g.box(c,(.06,.19,ln*1.03),'bodyB',.015 if n else 0,rot((0,1,0),math.atan2(xb-xa,zb-za)))
    g.box((-4.04,.50,0),(.07,.17,2.2),'bodyB',.015 if n else 0)
    if n:
        for a,b in((.92,.12),(-.08,-.88)):
            q=[s.fx(1.38,a)[0]+A([.02,0,0]),s.fx(1.44,(a+b)/2)[0]+A([.04,0,0]),s.fx(1.52,b+.15)[0]+A([.03,0,0])];g.tube(q,.009,'black',5);g.tube([s.fx(1.46+.12*t,b+.7*t)[0]+A([.018,0,0]) for t in np.linspace(0,1,6)],.008,'rubber',4)
    # rails outside the side windows
    if Q<2:
        for k in(1,-1):
            for y in(1.70,1.84):
                P=[s.on(x,y,k) for x in np.linspace(2.60,-3.40,g.pick(9,3))];g.tube([p+nn*.03 for p,nn in P],.009,'chrome' if n else 'alloy',g.pick(6,3))
        g.tube([s.bx(y,.62)[0]+A([-.07,0,0]) for y in(.62,1.4,2.2,2.72)]+[A([-3.72,2.95,.62])],.017,'black',g.pick(6,3));g.tube([s.bx(y,.98)[0]+A([-.07,0,0]) for y in(.62,1.4,2.2,2.72)]+[A([-3.72,2.95,.98])],.017,'black',g.pick(6,3))
        for y in np.linspace(.72,2.7,g.pick(8,6)):p=s.bx(y,.8)[0];g.tube([(p[0]-.07,y,.62),(p[0]-.07,y,.98)],.012,'black',g.pick(5,3))
    # ---- roof: carrier (option), hatch, load under a cloth (option), marker lamps, air horns (option)
    g.part='body#9';ry=3.02
    X=np.linspace(-3.55,1.6,g.pick(8,4,2))
    for y,r in((ry,.018),(ry+.20,.018)):
        if Q==2 and y>ry+.1:continue
        g.tube([(-3.6,y,.92),(1.65,y,.92),(1.65,y,-.92),(-3.6,y,-.92)],r,'dullsteel',g.pick(6,3),closed=True)
    if Q<2:
        for x in X:
            for k in(1,-1):g.tube([(x,2.80,k*.88),(x,ry+.20,k*.92)],.013,'dullsteel',g.pick(5,3))
            g.box((x,ry,0),(.04,.02,1.84),'dullsteel')
        for z in np.linspace(-.75,.75,g.pick(7,3)):g.box((-.97,ry+.014,z),(5.2,.012,.09),'wood')
    tarp(g,-1.6,ry+.03,0,2.7,.55,1.6,part='body#2');g.part='body#8'
    if Q<2:
        for k in(1,-1):i0=g.mark();g.lathe([(.02,0),(.022,.30),(.035,.38),(.075,.46),(.02,.43)],(0,0,0),(1,0,0),'chrome',g.pick(12,6),hard=40);g.move(i0,t=(2.25,2.93,k*.30))
    g.part='body'
    g.box((2.3,2.88,0),(.62,.06,.62),'lgrey',.02 if n else 0)
    if Q<2:
        for z in(-.7,-.35,.35,.7):p,nn=s.fx(2.76,z);g.box(p+A([.0,.01,0]),(.05,.03,.08),'amber',.008 if n else 0)
    s.bigmirror((3.70,2.12,1.10),(4.02,1.78,1.34),.34,.18,arm=.014,mid=(3.92,2.12,1.30))
    for wx,z,w in((WX[0],.94,.34),(WX[1],.90,.50)):s.flap(wx,.55,z,w,y0=.13,y1=.48)
    # ---- school bus: words on both sides, front and back
    g.part='body#11'
    for k in(1,-1):
        a,b=(1.7,-.7) if k<0 else (-.7,1.7);y0,y1=1.0,1.36;c=[s.on(x,y,k) for x,y in((a,y1),(b,y1),(b,y0),(a,y0))];quad(g,[p+nn*.012 for p,nn in c],'S:school',n=(0,0,k))
    # over the windscreen and on the back, in strips that follow the bend
    for f,w,y0,y1,k in((s.fx,.62,2.49,2.71,1),(s.bx,.70,1.29,1.53,-1)):
        t=np.linspace(0,1,g.pick(8,6,3)+1);v=(0,.5,1);C=[[f(y1+(y0-y1)*b,k*w*(1-2*a)) for b in v] for a in t]
        g.quads([[p+nn*.016 for p,nn in r] for r in C],[[nn for p,nn in r] for r in C],'S:schoolE',[[(a,b) for b in v] for a in t])
    g.part='body'
    if Q<2:garland(g,s.fx(2.44,-.94)[0]+A([.05,0,0]),s.fx(2.44,0)[0]+A([.05,0,0]),.11);garland(g,s.fx(2.44,0)[0]+A([.05,0,0]),s.fx(2.44,.94)[0]+A([.05,0,0]),.11);garland(g,s.fx(1.08,-.95)[0]+A([.04,0,0]),s.fx(1.08,.95)[0]+A([.08,0,0]),.04)
    # ---- the door as a piece of its own
    if n:
        g.part='door';dq=offset(dp,-.008);a,b=D;xx=s.side([(a-.01,1.5),(b+.01,1.5)],-1)[:,0]
        w=[s.side(rect(p,1.24,q,2.38,.05,.5),-1) for p,q in((a+.05,(a+b)/2-.02),((a+b)/2+.02,b-.05))]
        patch(g,s.S,np.linspace(xx.min(),xx.max(),4),np.interp([.49,1.0,1.6,2.1,2.47],s._y,s._h),'livery',[reg(offset(q,.02),'gloss') for q in w]+[reg(q,'glass',.004) for q in w],area=s.side(dq,-1));p=s.on(a+.05,1.05,-1)[0];g.tube([p+A([0,-.1,-.03]),p+A([0,.35,-.035])],.012,'chrome',7)
        g.part='body'
    # ---- inside: benches in twos, engine cover, driver, conductor at the door
    if Q<2:
        if n:s.inner(-3.7,3.7,FLOOR,2.62,[(PX[i+1]+.05,1.56,PX[i]-.05,2.42,0) for i in range(5)]+[(D[0],.5,D[1],2.46,-1),(2.86,1.42,3.52,2.44,1)],'cream')
        g.box((-.75,FLOOR,0),(6.1,.03,2.18),'carpet',skip='xXzZy' if not n else 'y');g.box((-.2,2.66,0),(6.7,.02,1.95),'cream',skip='xXzZY')
        for i in range(7):
            for k in(1,-1):
                if i==0 and k<0:continue
                seat(g,1.95-i*.78,k*.68,.80,FLOOR+.45,'seatr' if i%3 else 'seatg',tall=.60)
        seat(g,-3.42,0,2.0,FLOOR+.45,'seatr',tall=.60)
        if n:
            for k in(1,-1):g.tube([(2.3,2.44,k*.28),(-3.4,2.44,k*.28)],.014,'chrome',6)
            for x in(1.6,.0,-1.6):
                for k in(1,-1):g.tube([(x,2.44,k*.28),(x,2.66,k*.28)],.010,'chrome',5)
            for i in range(2):g.box((2.92+.24*i,FLOOR-.17-.22*i,-.72),(.26,.03,.68),'dash2')
            g.tube([(2.62,FLOOR,-.36),(2.62,FLOOR+.95,-.36),(2.62,FLOOR+.95,-1.0)],.016,'chrome',7)
        g.box((3.15,.90,.38),(1.05,.03,1.46),'carpet',skip='y');g.box((3.28,1.05,-.02),(.66,.32,.62),'seatg',.05 if n else 0)   # engine cover
        seat(g,2.92,.58,.50,1.34,'seatg',tall=.62);seat(g,2.40,-.05,.36,FLOOR+.42,'seatg',tall=.30)
        px=[(3.86,1.30),(3.70,1.36),(3.58,1.32),(3.52,1.20),(3.54,1.0)];zz=np.linspace(-1.0,1.0,7);pr=curve(px,3);t=unit(np.gradient(pr,axis=0));N=np.stack([t[:,1],-t[:,0]],1);N*=np.where((N@A([-.6,1.]))[:,None]<0,-1,1);g.quads(np.stack([np.stack([pr[:,0]-.06*abs(z)**2,pr[:,1],0*pr[:,0]+z],1) for z in zz]),np.stack([np.stack([N[:,0],N[:,1],0*N[:,0]],1)]*len(zz)),'dash')
        if n:
            for q in(-.12,.0,.12):g.lathe([(.05,0),(.045,.01),(0,.01)],(3.56,1.33,.58+q),(-1,.5,0),['chrome','white'],14)
            g.tube([(3.35,1.18,.16),(3.24,1.42,.20)],.012,'black',6);g.lathe([(0,-.03),(.028,-.01),(.028,.02),(0,.035)],(3.24,1.44,.20),(0,1,0),'gloss',10)
        s.hl=helm(g,(3.36,1.42,.58),(-.50,.86,0),.225)
        g.part='body#4'
        for k in(1,-1):
            for x in PX[1:5]:
                m=g.pick(11,4);t=np.linspace(-.18,.18,m);P=np.stack([np.stack([x+t*(1+.2*y_),0*t+2.42-.85*y_,k*(1.06-.02*y_+.014*np.sin(t*80))],1) for y_ in(0,.55,1)]);u=np.stack([np.stack([(t+.18)/.36,0*t+y_],1) for y_ in(0,.5,1)]);g.quads(P,np.broadcast_to(A([0,0,1.*k]),P.shape),'S:cloth',u)
        g.part='body'
    wheels(s,WHEELS,WR,.115,.235,'steel','dullsteel',{'wr2','wr3'},nuts=6)
    return s
WHEELS={'wf0':(WX[0],WR,.96),'wf1':(WX[0],WR,-.96),'wr2':(WX[1],WR,.90),'wr3':(WX[1],WR,-.90)}
if __name__=='__main__':
    b=[build(q) for q in(0,1,2)]
    write2('SchoolBus',dict(zip(('near','mid','low'),[x.g for x in b])),dict(flip=False,glass=.45,len=L,wid=2.3,hgt=2.95,paint=(.7,.7,.68),wheels={k:list(v) for k,v in WHEELS.items()},wr=WR,ww=[.12,.27],helm=b[0].hl,door={'axis':[1,0,0],'slide':[-.75,0,-.07],'x':[2.76,3.46],'side':-1},seats=SEATS+[[-3.42,FLOOR+.45,z] for z in(-.8,-.4,0,.4,.8)],crew=[2.40,FLOOR+.42,-.05],aisle={'x':[-3.1,3.1],'y':FLOOR,'w':.46},steps=[[2.92,FLOOR-.17],[3.16,FLOOR-.39]]))
