"""1. The modern long-distance coach: high floor, huge curved windscreen, dark glass glued on, luggage flaps, LED lamps."""
from veh import *
L=12.0;WX=(3.22,-2.72);WR=.505
def lean(y):return np.interp(y,[.3,1.15,1.6,2.1,2.6,3.0,3.3,3.5],[.03,0,.05,.19,.42,.68,.95,1.2])
def tail(y):return np.interp(y,[.3,1.5,2.4,3.1,3.5],[0,0,.05,.13,.25])
PLAN=[(6.02,0),(6.01,.45),(5.96,.86),(5.80,1.12),(5.45,1.245),(4.8,1.272),(3.6,1.275),(2.2,1.275),(.6,1.275),(-1.2,1.275),(-3,1.275),(-4.7,1.272),(-5.45,1.255),(-5.78,1.16),(-5.93,.88),(-5.97,.45),(-5.98,0)]
ROWS=[(.34,.12),(.38,.035),(.55,.0),(.95,-.004),(1.4,0),(1.8,.006),(2.3,.022),(2.8,.05),(3.08,.078),(3.24,.12),(3.34,.20),(3.39,.33),(3.41,.48)]
SEATS=[];FLOOR=1.22
for i in range(10):
    for z in(-.98,-.56,.56,.98):
        if i==0 and z<0:continue
        SEATS.append([round(3.55-i*.86,2),FLOOR+.47,z])
def build(Q):
    s=Body(Q,PLAN,ROWS,lean,tail,(4.3,5.7),(-4.6,-5.7),.07,seam=-5.52);g=s.g;n=s.near;S=s.S;far=Q==2;s.arch=[(x,.62) for x in WX];st=g.pick(.5,1.5,6)
    # words first: they lie on the painted side
    for k in(1,-1):
        s.deco(-1.9,1.22,2.1,1.68,'S:name',k)
        if Q<2:s.deco(-5.2,3.0,-3.4,3.20,'S:slogan',k)
    # ---- dark band of glass, its lower edge rising to the back, cut by two slanting pillars
    for k in(1,-1):
        band=[(5.42,1.72),(4.62,1.66),(3.0,1.72),(-3.2,1.80),(-5.35,2.02),(-5.28,2.55),(-4.9,2.93),(4.62,2.96),(4.86,2.90)];s.add(s.side(dens(rpoly(band,[.05,.1,.1,.1,.12,.25,.2,.1,.05],g.pick(4,2,1)),st*1.6),k),'gloss')
        px=[4.42,3.02,1.62,.22,-1.18,-2.58,-3.98,-5.22]
        if Q<2:
            for i in range(7):
                a,b=px[i+1]+.02,px[i]-.02
                if k<0 and i==0:b=4.38
                lo=lambda x:float(np.interp(x,[-5.35,-3.2,3,4.62],[2.03,1.81,1.73,1.68]))+.035;q=[(b,lo(b)),(a,lo(a)),(a,2.90 if i<6 else 2.80),(b,2.92)];s.add(s.side(dens(rpoly(q,.05,g.pick(3,1)),st*2),k),'glass',.004,'rubber' if n else None)
        # slanting pillars in the colour of the body
        for x,w in((2.92,.20),(-3.05,.34)):s.add(s.side(dens([(x+.02,1.60),(x-w,1.60),(x-w-.62,3.02),(x-.62,3.02)],st*2),k),'livery',-.006 if n else 0,'livery' if n else None)
    # ---- windscreen: wraps round to the side glass
    ws=[(-1.17,1.36),(1.17,1.36),(1.18,2.2),(1.13,2.92),(-1.13,2.92),(-1.18,2.2)];s.add(s.fr(dens(rpoly(ws,[.12,.12,.02,.16,.16,.02],g.pick(4,2,1)),g.pick(.16,.5,2))),'gloss');q=[(-1.10,1.44),(1.10,1.44),(1.12,2.2),(1.07,2.86),(-1.07,2.86),(-1.12,2.2)];s.add(s.fr(dens(rpoly(q,[.10,.10,.02,.12,.12,.02],g.pick(4,2,1)),g.pick(.14,.5,2))),'glass',.006 if Q<2 else 0,'rubber' if n else None)
    if Q<2:
        for k in(1,-1):   # front corner glass in front of the doors
            s.add(s.side(dens(rpoly([(5.40,1.78),(5.02,1.75),(5.0,2.86),(5.06,2.84)],.04,g.pick(3,1)),st),k),'glass',.004)
    # lit board over the windscreen
    s.fdeco(-.92,2.97,.92,3.17,'S:led',.006,.3)
    # ---- the passenger door, front left, and the driver's little door on the right
    D=(4.02,4.86);dp=rect(D[0],.47,D[1],2.88,.07,.5 if n else 1.5,g.pick(4,2,1))
    if n:s.add(s.side(offset(rect(D[0],.47,D[1],2.88,.07,.5,4),.012),-1),'gap',.0);s.add(s.side(dp,-1),None,0,'black',lip=.07)
    else:s.add(s.side(dp,-1),'livery');s.line(s.side(dp,-1),.02,0,True)
    if not n and Q<2:s.add(s.side(rect(D[0]+.07,1.30,D[1]-.07,2.78,.08,1),-1),'glass')
    if Q<2:s.line(s.side(rect(4.05,.62,4.80,1.62,.06,.6),1),.007,.008,True)
    # ---- luggage flaps and service doors
    if Q<2:
        for k in(1,-1):
            fl=[(2.52,1.42),(1.38,.28),(.24,-.86),(-.90,-2.02)]+([(-3.42,-4.32),(-4.38,-5.3)])
            for a,b in fl:
                s.line(s.side(rect(b,.50,a,1.16,.04,.6 if n else None),k),.008,.009,True)
                if n:s.add(s.side(rect((a+b)/2-.09,.56,(a+b)/2+.09,.61,.02),k),'gap',.02,'dullsteel')
            s.add(s.side(dens(rect(-5.45,.39,5.45,.44),2),k),'black')
        for y in np.linspace(.66,1.02,g.pick(7,4)):s.add(s.side(rect(-5.18,y-.016,-4.5,y+.016),1),'gap',.012 if n else 0,'black' if n else None)
    # orange side markers and reflectors
    if n:
        for k in(1,-1):
            for x in(4.0,1.9,-.3,-3.6,-5.2):s.add(s.side(rect(x-.05,1.19,x+.05,1.215),k),'amber',-.006,'black')
    # ---- face: slanting lamp clusters, a slim intake, bumper
    for k in(1,-1):
        lp=[(.60*k,.86),(1.115*k,1.0),(1.14*k,1.26),(1.02*k,1.20),(.66*k,.98)];lp=lp if k>0 else lp[::-1];q=s.fr(dens(rpoly(lp,.035,g.pick(3,1)),g.pick(.12,1)));s.add(q,'screen',.03 if n else 0,'chrome' if n else None)
        s.add(s.fr(rect(*sorted([.62*k,1.02*k])[:1],.50,sorted([.62*k,1.02*k])[1],.62,.03)),'screen',.03 if n else 0,'black' if n else None)
    s.add(s.fr(dens(rpoly([(-.52,.80),(.52,.80),(.60,.98),(-.60,.98)],.04),.4)),'under',.05 if n else 0,'black' if n else None)
    if Q<2:s.add(s.fr(dens(rpoly([(-.95,1.10),(.95,1.10),(.98,1.30),(-.98,1.30)],.05),.4)),'gloss');s.line(s.fr(dens([(-1.12,.745),(1.12,.745)],.3,False)),.010,.012)
    # ---- back
    s.add(s.rr(dens(rpoly([(-.94,2.30),(.94,2.30),(.88,2.88),(-.88,2.88)],.12),.4 if n else 3)),'gloss');s.add(s.rr(dens(rpoly([(-.88,2.35),(.88,2.35),(.83,2.83),(-.83,2.83)],.1),.4 if n else 3)),'glass',.006 if n else 0)
    if Q<2:
        s.fdeco(-.80,2.02,.80,2.25,'S:name',0,.5,True);s.add(s.rr(dens(rect(-.82,.92,.82,1.52,.05),.5)),'black',.02 if n else 0,'black' if n else None);s.line(s.rr(dens(rect(-.90,.80,.90,1.98,.06),.5)),.008,.01,True)
    for k in(1,-1):
        z0,z1=sorted((.98*k,1.13*k));s.add(s.rr(rect(z0-.01,1.14,z1+.01,2.16,.04)),'gloss')
        for a,b,m in((1.16,1.42,'amber'),(1.45,1.92,'red'),(1.95,2.13,'white')):s.add(s.rr(rect(z0+.012,a,z1-.012,b,.02)),m,.004 if n else 0)
        if Q<2:s.add(s.rr(rect(*sorted((.62*k,1.0*k))[:1],.52,sorted((.62*k,1.0*k))[1],.58)),'red')
    for x in WX:s.wheelhole(x,.62,WR+.02,.62 if x>0 else .42,trim=('black',.03))
    s.skin((9,16,9),[.34,.40,.75,1.2,1.7,2.2,2.7,3.0,3.17,3.27,3.35,3.39,3.41] if n else None);s.roof()
    s.under(.47)
    # ---- parts on the face
    for k in(1,-1):
        for t,r in((.22,.062),(.55,.066),(.84,.05)):
            z=.60+.52*t;y=.93+.175*t;p,nn=s.fx(y,z*k);p=p-nn*.022
            if n:g.lathe([(r,-.0),(r,.012),(r*.86,.016),(r*.80,.004),(r*.3,.0),(0,.004)],p,unit(nn+A([.6,0,0])),['chrome','chrome','chrome','lamp','bulb'],18,hard=30)
            elif Q==1:g.lathe([(r,.028),(0,.034)],p,unit(nn+A([.6,0,0])),'bulb' if t!=.84 else 'lamp',6)
        if Q<2:   # the white line of light under the lamps
            q=[s.fx(y,z*k)[0]+A([.008,0,0]) for z,y in((.62,.885),(.80,.93),(.98,.985),(1.10,1.04))];g.tube(q,.011,'ledw',g.pick(5,3))
            p,nn=s.fx(.56,.82*k);g.lathe([(.05,-.02),(.05,.0),(.04,.004),(0,.0)],p-nn*.012,nn,['chrome','chrome','lamp'],g.pick(14,6))
    if n:
        for y in(.84,.88,.92,.96):p=s.fx(y,0)[0];g.tube([s.fx(y,z)[0]-A([.02,0,0]) for z in np.linspace(-.56,.56,7)],.007,'chrome',5,caps=False)
        for i in range(9):y=.96+i*.062;p=s.bx(y,0)[0];g.box(p+A([.012,0,0]),(.02,.022,1.56),'dullsteel',.005)
        # wipers, one from each corner
        for a,b,c in((1.0,.10,1.46),(-.12,-1.0,1.46)):
            q=[s.fx(1.40,a)[0]+A([.02,0,0]),s.fx(1.46,(a+b)/2+.1)[0]+A([.035,0,0]),s.fx(1.50,b+.2)[0]+A([.025,0,0])];g.tube(q,.009,'black',5);g.tube([s.fx(1.475+.03*t,b+.85*t)[0]+A([.014,0,0]) for t in np.linspace(0,1,6)],.008,'rubber',4)
    # ---- roof: cooling unit, hatches, front marker lamps
    zz=.86;y=3.47;g.box((-.4,y+.06,0),(2.9,.20,1.72),'livery' if Q<2 else 'lgrey',.075 if n else (.05 if Q==1 else 0),seg=2)
    if n:
        for x in(.55,-.15,-.85,-1.3):
            for k in(1,-1):g.lathe([(.20,0),(.20,.012),(.18,.012),(.17,-.01),(0,-.01)],(x,y+.16,k*.42),(0,1,0),['dullsteel','dullsteel','gap','under'],18)
        for x in(2.7,-3.4):g.box((x,y+.01,0),(.78,.07,.70),'lgrey',.03,seg=2)
    if Q<2:
        for z in(-.75,-.25,.25,.75):p,nn=s.fx(3.235,z);g.box(p,(.05,.025,.10),'amber',.008 if n else 0)
    # mirrors like horns
    s.bigmirror((5.08,3.02,1.12),(5.93,2.30,1.44),.46,.22,arm=.032,mid=(5.75,3.05,1.40))
    for wx,z,w in((WX[0],1.0,.34),(WX[1],.94,.60)):s.flap(wx,.64,z,w,y0=.15,y1=.55,opt=True)
    # garland over the windscreen and on the face
    if Q<2:garland(g,s.fx(2.95,-1.05)[0]+A([.05,0,0]),s.fx(2.95,0)[0]+A([.05,0,0]),.13);garland(g,s.fx(2.95,0)[0]+A([.05,0,0]),s.fx(2.95,1.05)[0]+A([.05,0,0]),.13);garland(g,s.fx(1.20,-1.0)[0]+A([.05,0,0]),s.fx(1.20,1.0)[0]+A([.09,0,0]),.03)
    # ---- the door as a piece of its own
    if n:
        g.part='door';dq=offset(dp,-.008);gl=s.side(rect(D[0]+.07,1.30,D[1]-.07,2.78,.08,.5),-1);g2=s.side(rect(D[0]+.10,.62,D[1]-.10,1.16,.06,.5),-1);xx=s.side([(D[0]-.01,1.5),(D[1]+.01,1.5)],-1)[:,0];patch(g,S,np.linspace(xx.min(),xx.max(),4),np.interp([.46,1.2,2.0,2.9],s._y,s._h),'livery',[reg(offset(gl,.02),'gloss'),reg(gl,'glass',.004),reg(g2,'livery',.01,'livery')],area=s.side(dq,-1));p=s.on(D[0]+.05,1.2,-1)[0];g.tube([p+A([0,-.1,-.03]),p+A([0,.35,-.035])],.013,'chrome',7);g.part='body'
    # ---- inside
    if Q<2:
        holes=[(-5.2,1.86,4.35,2.88,1),(-5.2,1.86,3.95,2.88,-1),(D[0],.47,D[1],2.88,-1),(4.98,1.75,5.45,2.88,0)]
        if n:s.inner(-5.4,5.3,1.22,3.02,holes,'cream')
        g.box((-.95,FLOOR,0),(9.3,.03,2.42),'carpet',skip='xXzZy' if not n else 'y');g.box((-.4,3.03,0),(9.6,.02,2.24),'cream',skip='xXzZY')
        for i in range(10):
            for k in(1,-1):
                if i==0 and k<0:continue
                seat(g,3.55-i*.86,k*.77,.86,FLOOR+.47,'seatb' if i%2 else 'seatr',tall=.78,cover='white')
        seat(g,-4.98,0,2.2,FLOOR+.47,'seatb',tall=.78,cover='white')
        if n:
            for k in(1,-1):   # shelves for bags, with a line of light
                g.box((-.7,2.80,k*1.02),(8.8,.05,.36),'lgrey',.02);g.tube([(3.6,2.84,k*.84),(-5.1,2.84,k*.84)],.012,'ledw',5)
            for i in range(3):g.box((4.05+.27*i,FLOOR-.18-.26*i,-.80),(.27,.03,.70),'dash2');
            g.box((3.66,FLOOR+.45,-.77),(.05,.9,.86),'cream',.02);g.tube([(3.75,FLOOR+.1,-.36),(3.75,FLOOR+1.0,-.36),(4.0,FLOOR+1.0,-.36)],.016,'chrome',7)
            quad(g,[(4.36,2.98,.35),(4.36,2.98,-.35),(4.36,2.80,-.35),(4.36,2.80,.35)],'S:nosmoke',n=(1,0,0)) if 0 else None
        # driver's place, lower than the rows behind; the conductor's folding seat beside the door
        g.box((4.75,.88,.0),(1.7,.03,2.3),'carpet',skip='y');g.box((3.95,1.05,.35),(.04,.36,1.7),'cream');seat(g,4.42,.62,.52,1.36,'seatg',tall=.78);seat(g,4.02,-.02,.40,1.36,'seatg',tall=.45)
        px=[(5.52,1.40),(5.30,1.52),(5.12,1.50),(5.02,1.38),(5.04,1.15),(5.10,.90)];zz=np.linspace(-1.12,1.12,9);pr=curve(px,3);t=unit(np.gradient(pr,axis=0));N=np.stack([t[:,1],-t[:,0]],1);N*=np.where((N@A([-.6,1.]))[:,None]<0,-1,1);g.quads(np.stack([np.stack([pr[:,0]-.25*(np.abs(z)/1.12)**3,pr[:,1],0*pr[:,0]+z],1) for z in zz]),np.broadcast_to(np.concatenate([N,0*N[:,:1]],1),(len(zz),len(pr),3)),'dash')
        g.box((5.02,1.52,.62),(.16,.14,.46),'dash',.04 if n else 0)
        if n:
            for q in(-.12,.02,.14):g.lathe([(.055,0),(.05,.01),(0,.01)],(4.95,1.53,.62+q),(-1,.35,0),['chrome','white'],14)
            g.box((4.99,1.42,.1),(.03,.16,.26),'gloss',.01);g.tube([(4.75,.9,.18),(4.72,1.32,.20)],.012,'black',6);g.lathe([(0,-.03),(.028,-.01),(.028,.02),(0,.035)],(4.72,1.34,.20),(0,1,0),'gloss',10)
        s.hl=helm(g,(4.78,1.52,.62),(-.42,.90,0),.23)
        # curtains
        g.part='body#4'
        for k in(1,-1):
            for x in(3.02,1.62,.22,-1.18,-2.58,-3.98):
                m=g.pick(13,5);t=np.linspace(-.24,.24,m);P=np.stack([np.stack([x+t*(1+.25*y_),0*t+2.86-1.0*y_,k*(1.17-.02*y_+.016*np.sin(t*70))],1) for y_ in(0,.55,1)]);u=np.stack([np.stack([(t+.24)/.48,0*t+y_],1) for y_ in(0,.5,1)]);g.quads(P,np.broadcast_to(A([0,0,1.*k]),P.shape),'S:cloth',u)
        g.part='body'
    wheels(s,WHEELS,WR,.145,.29,'alloy' if 0 else 'steel','dullsteel',{'wr2','wr3'},nuts=10)
    return s
WHEELS={'wf0':(WX[0],WR,1.02),'wf1':(WX[0],WR,-1.02),'wr2':(WX[1],WR,.95),'wr3':(WX[1],WR,-.95)}
if __name__=='__main__':
    b=[build(q) for q in(0,1,2)]
    write2('Coach',dict(zip(('near','mid','low'),[x.g for x in b])),dict(flip=False,glass=.74,len=L,wid=2.55,hgt=3.62,paint=(.7,.7,.68),wheels={k:list(v) for k,v in WHEELS.items()},wr=WR,ww=[.15,.33],helm=b[0].hl,door={'axis':[1,0,0],'slide':[-.95,0,-.10],'x':[4.02,4.86],'side':-1},seats=SEATS+[[-4.98,FLOOR+.47,z] for z in(-.88,-.44,0,.44,.88)],crew=[4.02,1.36,-.02],aisle={'x':[-4.7,4.5],'y':FLOOR,'w':.46},steps=[[4.05,FLOOR-.18],[4.32,FLOOR-.44],[4.59,FLOOR-.70]]))
