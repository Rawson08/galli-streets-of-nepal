# The other vehicles' places: motorbike, scooter, bicycle, car, bus, truck. Same frame as bake.py: x = ahead, y = left, z = up.
def setup(g):globals().update({k:v for k,v in g.items() if not k.startswith('__')})
def mirror(K,name,c,z,w,h,side,m,parent=None,col=0x141516,round_=True,k='plain',deep=.02,org=None):
    # a mirror in its shell; c = middle, z = where it looks, w and h = half sizes. org = where the parent stands
    f=frame(c,z);n=26;a=np.linspace(0,2*np.pi,n+1);e=2. if round_ else 5.;P=lambda s:np.stack([np.sign(np.cos(a))*np.abs(np.cos(a))**(2/e)*w*s,np.sign(np.sin(a))*np.abs(np.sin(a))**(2/e)*h*s],1)
    R=[(1.0,.0035),(1.06,.004),(1.10,-.001),(1.06,-deep*.5),(.80,-deep),(.0,-deep*1.12)];m.sheet(lambda u,v:np.concatenate([np.interp(v,np.linspace(0,1,6),[q[0] for q in R])[...,None]*P(1)[np.round(u*n).astype(int)],np.interp(v,np.linspace(0,1,6),[q[1] for q in R])[...,None]],-1),n+1,6,at=f,col=col,r=.38,k=k,w=.3)
    q=K.node(name,f if org is None else f,parent,side=float(side));p=P(1.01)[:-1];V=np.concatenate([[(0,0,.0045)],np.concatenate([p,0*p[:,:1]+.003],1)]);i=np.arange(n)+1;q.add(V,[(0,0,1)]*len(V),np.stack([0*i,i,i%n+1],1),uv=np.stack([V[:,0]/(2.04*w)+.5,.5-V[:,1]/(2.04*h)],1),k='mirror',r=.06,occ=False)
def moto():
    K=Kit();b=K.node('base');o=A(.36,0,.96);ax=nrm(A(-.42,0,1));st=K.node('steer',T(*o),axis=[float(ax[0]),float(ax[2]),0.])
    # tank: wide shoulders, cut in at the knees
    def tank(u,v):
        x=-.13+.47*u;w=np.interp(u,[0,.18,.45,.75,1],[.060,.098,.150,.158,.105]);t=np.interp(u,[0,.12,.4,.7,.92,1],[.875,.905,.965,.985,.965,.925]);a=(v-.5)*2*1.75;c=np.sign(np.sin(a))*np.abs(np.sin(a))**.72;z=t-.17*(1-np.sign(np.cos(a))*np.abs(np.cos(a))**.62)-.05*np.maximum(0,np.abs(v-.5)*2-.8);return np.stack([x,-c*w,z],-1)
    b.sheet(tank,34,33,k='paint',col=0xffffff,r=.20,w=lambda u,v:.10+.25*(u>.93))
    for s in(-1,1):
        b.sheet(lambda u,v:tank(.32+.46*u,.5+s*(.20+.10*v))+A(0,-s*.0025,.0022),12,4,flip=s<0,uv=uvr('diamonds'),col=0xffffff,r=.3,occ=False)
        b.sheet(lambda u,v:tank(.02+.42*u,.5+s*(.33+.16*v))+A(0,-s*.004,0),9,5,flip=s<0,col=0x151617,r=.8,k='rubber')
    b.sheet(lambda u,v:tank(.03+.50*u,.5+.085*(v-.5)*(1.4-u))+A(0,0,.0035),10,5,col=0x141515,r=.55,k='vinyl');b.pic('tLove',.055,.052,frame(tank(np.array([[.30]]),np.array([[.5]]))[0,0]+A(0,0,.006),(-.18,0,1),(1,0,0)))
    cp=frame(tank(np.array([[.68]]),np.array([[.5]]))[0,0]+A(0,0,-.002),(-.03,0,1),(1,0,0));b.lathe([(.047,0),(.047,.005),(.043,.009),(.034,.0105),(.031,.0085),(0,.009)],30,at=cp,col=CHR,r=.2,m=1.,wear=.5);b.box(.012,.030,.004,at=cp@T(0,0,.010),r=.0015,col=0x26282a)
    for i in range(6):a=i*math.pi/3;screw(b,(cp@A(.039*math.cos(a),.039*math.sin(a),.009,1))[:3],(0,0,1),.0035)
    b.sheet(lambda u,v:(-.10-.55*u,(.5-v)*2*np.interp(u,[0,.3,1],[.075,.13,.14]),.905-.02*np.sin(u*3)-.05*np.abs(v-.5)**2.4*6),18,13,flip=False,col=0x17181a,r=.62,k='vinyl',w=.3)
    for s in(1,-1):b.sheet(lambda u,v:(-.05+.45*u,s*(.112+.030*np.sin(u*3)),.80-.16*v),10,5,flip=s<0,k='paint',col=0xd0d0d0,r=.35)
    b.box(.5,.13,.10,at=T(.12,0,.74),r=.02,col=0x121314)
    for s in(1,-1):
        P=spline([A(-.30,s*.12,.97),A(-.10,s*.185,.985),A(.10,s*.235,.93),A(.13,s*.245,.86),A(.02,s*.22,.62),A(-.10,s*.20,.44)],6);t=np.linspace(0,1,len(P));b.tube(P,np.interp(t,[0,.35,.55,.7,1],[.092,.078,.064,.058,.050]),14,col=JEAN,r=.93,k='fabric')
    chest(b,-.46,1.12)
    # ---- the front end turns; everything here is measured from the steering head
    r=lambda *v:A(*v)-o
    st.tube([ax*-.25,ax*.03],.030,14,col=0x202224,r=.5,m=.4);st.box(.075,.215,.020,at=T(0,0,.045)@rot('y',-23),r=.008,seg=2,col=0x3a3d40,m=.6,wear=.9)
    for s in(1,-1):
        c=A(-.005,s*.088,.045);st.tube([c-ax*.30,c],.0175,14,col=CHR,r=.2,m=1.,wear=.3);st.lathe([(.024,-.016),(.024,.008),(.019,.012),(.012,.012),(.010,.015),(0,.015)],20,at=frame(c+ax*.008,ax),col=0xb9bcc0,r=.3,m=.9,wear=.6);st.box(.04,.036,.05,at=T(*(A(-.025,s*.045,.082)))@rot('y',-23),r=.008,col=0x2b2e31,m=.5,wear=.7)
    B=[(-.115,.385,.118),(-.085,.285,.128),(-.060,.20,.125),(-.032,.115,.110),(-.024,.05,.098)];P=spline([A(*q) for q in B]+[A(q[0],-q[1],q[2]) for q in B[::-1]],6);st.tube(P,.0112,12,col=0x222426,r=.32,m=.7,wear=.45)
    for s in(1,-1):
        d=nrm(A(-.030,s*.10,-.010));e=A(-.115,s*.385,.118);p0=e-d*.125;p1=e+d*.004;rubber(st,p0,p1,.0165);st.lathe([(0,0),(.016,.001),(.0165,.018),(.012,.022),(0,.022)],16,at=frame(p1,d),col=CHR,r=.25,m=.95)
        grip(K,'steer','grip'+('L' if s>0 else 'R'),hold(p0+d*.062,d*s,(-.25,0,1)))
        q=p0-d*.026;st.box(.050,.052,.046,at=frame(q,d),r=.009,seg=2,col=0x191a1c,wear=.6)
        for i,c in enumerate((0xd8d8d8,0xc3122a,0xf2a51a) if s>0 else (0xc3122a,0xd8d8d8)):st.box(.011,.013,.008,at=T(*(q-d*(.013-.013*i)+A(-.022,0,.013-.008*(i%2))))@rot('y',-60),r=.002,col=c)
        pv=p0-d*.058;st.box(.034,.036,.030,at=frame(pv+A(.008,0,0),d),r=.006,col=0x25272a,m=.4,wear=.8);lever(st,pv+A(.024,0,-.004),d,nrm(A(1,0,-.22)),(0,0,1),.165)
        cable(st,[pv+A(.030,-s*.004,-.002),pv+A(.085,-s*.05,.030),A(.105,s*.13,.045),A(.07,s*.075,-.05),A(.03,s*.06,-.16)],.0042)
        if s<0:st.box(.052,.040,.034,at=T(*(pv+A(.010,.016,.030))),r=.006,col=0x1b1c1e);st.pic('emblem',.020,.020,frame(pv+A(.010,.016,.0475),(-.1,0,1),(1,0,0)))
        # mirrors
        c=A(-.030,s*.385,.318);st.tube(spline([pv+A(0,0,.012),pv+A(.012,s*.03,.09),pv+A(.03,s*.085,.155),c+A(.022,-s*.012,-.030)],7),.0058,8,col=0x191a1c,r=.35,m=.5,wear=.4);mirror(K,'mir0' if s>0 else 'mir1',c,(-.95,-s*.24,.06),.066,.046,s,st,'steer',round_=False,deep=.034)
    # clocks in their hood, with a small tinted screen before them
    ck=frame(A(.075,0,.150),(-.72,0,.70));st.box(.255,.118,.05,at=ck@T(0,0,-.030),r=.022,seg=3,col=0x1a1b1d,wear=.5)
    dial(K,'steer',ck@T(-.058,.004,0),'needle0',.049,'dMoto','speed',140,bez=0x8d9296);dial(K,'steer',ck@T(.058,.004,0),'needle1',.040,'dTach','rpm',1,bez=0x8d9296)
    for i,c in enumerate((0x2fd06a,0x3b8cff,0xffb020)):st.lathe([(.0045,0),(.0045,.002),(0,.003)],10,at=ck@T(.004,.030-.026*i,-.003),col=c,k='glow',r=.3)
    st.pic('dFuel',.024,.024,ck@T(.004,-.047,-.004))
    def hood(u,v):
        a=(u-.5)*2.3;return np.stack([.105+.085*np.cos(a)*(1-.45*v)-.055*v+.02,np.sin(a)*.150*(1-.25*v),.085+.150*v],-1)
    st.sheet(hood,21,9,k='paint',col=0xffffff,r=.22,w=.2);st.sheet(lambda u,v:hood(u,1+.32*v)+A(.004,0,0),21,4,col=0x14181c,r=.08);st.tube(hood(np.linspace(0,1,21)[:,None],np.full((21,1),1.32))[:,0],.003,6,col=0x101112,k='rubber')
    k0=frame(A(-.045,0,.062),(-.42,0,1));st.lathe([(.017,0),(.017,.008),(.013,.010),(0,.010)],18,at=k0,col=CHR,r=.25,m=.95);st.box(.022,.004,.028,at=k0@T(0,0,.022),r=.001,col=0x2b2b2b);st.tube([(k0@A(.008,0,.03,1))[:3],(k0@A(.02,-.02,.0,1))[:3]],.0012,4,col=0xc3122a);st.ball((k0@A(.022,-.022,-.004,1))[:3],.007,8,6,col=0x178a49)
    phone(K,frame(A(-.030,-.150,.180),(-.80,.10,.60),(0.6,0,.8)),'steer',.072,.150);st.tube(spline([A(-.030,-.12,.112),A(-.012,-.135,.140),A(-.006,-.146,.168)],5),.006,8,col=0x1b1c1e)
    th=np.linspace(0,2*np.pi,14);st.marigold(np.stack([-.020+.020*np.cos(th),.158+0*th,.116+.022*np.sin(th)],1),.0085);st.tube(spline([A(-.030,.152,.102),A(-.046,.158,.050),A(-.040,.150,-.005)],6),np.linspace(.004,.009,13),6,col=0xc3122a,k='fabric',r=.9,sq=.4)
    K.save('moto',boxes([(-.7,-.42,-.25,.25,.9,1.5)]))
def scooter():
    K=Kit();b=K.node('base');o=A(.36,0,.86);ax=nrm(A(-.40,0,1));st=K.node('steer',T(*o),axis=[float(ax[0]),float(ax[2]),0.])
    # leg shield with its pocket, floor and seat
    sh=lambda u,v:np.stack([.395-.055*v-.05*np.abs(u-.5)**2*4+.06*np.exp(-v*9),(.5-u)*2*np.interp(v,[0,.2,.7,1],[.105,.175,.195,.17]),.83-.46*v],-1)
    b.sheet(sh,21,16,flip=True,k='paint',col=0xf6efdf,r=.26,w=lambda u,v:.12+.5*(np.abs(u-.5)>.47));L=np.array([sh(np.array([[0.02]]),np.array([[q]]))[0,0] for q in np.linspace(0,1,14)]);
    for s in(1,-1):b.tube(L*A(1,s,1),.009,8,col=CHR,r=.22,m=1.,wear=.4)
    b.box(.05,.20,.10,at=T(.355,0,.66)@rot('y',8),r=.02,seg=2,k='paint',col=0xe4dcc8);b.tube(spline([(.34,0,.755),(.315,0,.74),(.312,0,.715),(.335,0,.705)],6),.0045,8,col=CHR,r=.2,m=1.);b.pic('tSlow',.13,.038,frame((.329,0,.66),(-1,0,.10)))
    b.box(.42,.34,.03,at=T(.12,0,.335),r=.01,col=0x2a2c2e,k='rubber');[b.box(.38,.012,.006,at=T(.12,y,.353),r=.002,col=0x1a1b1c,k='rubber') for y in np.linspace(-.14,.14,8)]
    b.sheet(lambda u,v:(-.02-.62*u,(.5-v)*2*np.interp(u,[0,.25,1],[.08,.14,.15]),.775+.012*np.sin(u*5)-.05*np.abs(v-.5)**2.4*6),18,13,col=0x7a3f34,r=.5,k='vinyl',w=.4)
    legs(b,(-.18,.845),(.24,.80),(.17,.42),.09,.13,.12);chest(b,-.44,1.02)
    hd=lambda u,v:(lambda a,y:np.stack([np.cos(a)*(.050+.034*np.exp(-(y/.06)**2))*np.where(np.abs(u-.5)>.499,.5,1.)-.30*np.abs(y)**1.7,y,np.sin(a)*(.028+.030*np.exp(-(y/.07)**2))*np.where(np.abs(u-.5)>.499,.5,1.)+.135],-1))(v*2*np.pi,(1-2*u)*.165)
    st.sheet(hd,31,25,k='paint',col=0xf6efdf,r=.24,w=lambda u,v:.15+.5*(np.abs(u-.5)>.44));st.tube([(.03,0,-.05),(0,0,.10)],.036,16,k='paint',col=0xf6efdf,r=.3)
    for s in(1,-1):
        a=A(-.022,s*.155,.137);e=A(-.105,s*.345,.128);d=nrm(e-a);st.tube([a-d*.02,e],.011,10,col=CHR,r=.25,m=.95);p0=a+d*.055;rubber(st,p0,p0+d*.135,.0165);st.box(.046,.048,.044,at=frame(a+d*.022,d),r=.008,seg=2,col=0x1b1c1e,wear=.5);grip(K,'steer','grip'+('L' if s>0 else 'R'),hold(p0+d*.066,d*s,(-.25,0,1)));lever(st,a+d*.030+A(.024,0,-.004),d,nrm(A(1,0,-.2)),(0,0,1),.155)
        for i,c in enumerate((0xd8d8d8,0xc3122a) if s>0 else (0xf2a51a,0xd8d8d8)):st.box(.011,.013,.008,at=T(*(a+d*(.014+.017*i)+A(-.013,0,.022))),r=.002,col=c)
        c=A(-.035,s*.335,.350);st.tube(spline([a+d*.02+A(.01,0,.02),a+A(.02,s*.03,.10),c+A(.02,-s*.05,-.10),c+A(.014,-s*.01,-.05)],7),.005,8,col=CHR,r=.2,m=1.);mirror(K,'mir0' if s>0 else 'mir1',c,(-.95,-s*.24,.05),.058,.058,s,st,'steer',col=CHR,deep=.026)
    dial(K,'steer',frame((.004,0,.200),(-.66,0,.75)),'needle0',.052,'dScoot','speed',100,ink=0xc3122a);st.lathe([(.062,-.05),(.063,-.012)],30,at=frame((.004,0,.200),(-.66,0,.75)),k='paint',col=0xf6efdf,r=.25);f2=frame((-.030,.100,.185),(-.55,0,.83));st.lathe([(.021,-.02),(.021,.002),(.018,.003)],20,at=f2,col=CHR,r=.2,m=1.);st.pic('dFuel',.036,.036,f2,off=.0015)
    phone(K,frame(A(-.028,-.160,.232),(-.80,.10,.60),(.6,0,.8)),'steer',.072,.150);st.tube(spline([A(-.030,-.13,.165),A(-.012,-.145,.190),A(-.006,-.156,.220)],5),.006,8,col=0x1b1c1e)
    th=np.linspace(0,2*np.pi,26);st.marigold(np.stack([.01+.092*np.cos(th),.075+0*th,.135+.060*np.sin(th)],1),.0115);st.pic('emblem',.030,.030,frame((-.052,0,.128),(-1,0,.35)))
    K.save('scooter',boxes([(-.7,-.42,-.25,.25,.8,1.4)]))
def bike():
    K=Kit();b=K.node('base');o=A(.34,0,.80);ax=nrm(A(-.31,0,.951));st=K.node('steer',T(*o),axis=[float(ax[0]),float(ax[2]),0.])
    b.tube([(-.24,0,.70),(.33,0,.735)],.0165,14,k='paint',col=0xffffff,r=.3,wear=.5);b.tube([(-.08,0,.30),(.35,0,.66)],.019,14,k='paint',col=0xffffff,r=.3,wear=.5);b.tube([(.30,0,.62)+0*ax,(.345,0,.80)],.021,14,k='paint',col=0xffffff,r=.3);b.pic('diamonds',.20,.022,frame((.06,.0168,.717),(0,1,0),(-.06,0,1)));b.pic('diamonds',.20,.022,frame((.06,-.0168,.717),(0,-1,0),(-.06,0,1)))
    P=spline([A(-.36,.10,.93),A(-.14,.13,.90),A(.07,.15,.79),A(.09,.15,.73),A(.02,.13,.50)],6)
    chest(b,-.50,1.10)
    st.tube([ax*-.05,ax*.10],.0135,12,col=CHR,r=.2,m=1.,wear=.4);st.box(.09,.030,.030,at=T(-.012,0,.115)@rot('y',14),r=.009,seg=2,col=0x25272a,m=.5,wear=.8)
    B=[(-.175,.285,.165),(-.12,.235,.176),(-.045,.17,.178),(.015,.10,.155),(.022,.04,.122)];st.tube(spline([A(*q) for q in B]+[A(q[0],-q[1],q[2]) for q in B[::-1]],6),.0112,12,col=CHR,r=.2,m=1.,wear=.45)
    for s in(1,-1):
        d=nrm(A(-.055,s*.05,-.011));e=A(-.175,s*.285,.165);p0=e-d*.055;p1=e+d*.055;rubber(st,p0,p1,.0158,12);grip(K,'steer','grip'+('L' if s>0 else 'R'),hold(e+d*.004,d*s,(-.25,0,1)));q=p0-d*.025;st.box(.026,.026,.026,at=frame(q,d),r=.005,col=0x2a2c2f,m=.5,wear=.8);lever(st,q+A(.014,0,-.006),d,nrm(A(.8,s*.35,-.35)),(0,0,1),.12);cable(st,[q+A(.02,0,0),q+A(.10,-s*.04,.035),A(.13,s*.06,.05),A(.06,s*.02,-.10),A(.03,0,-.2)],.0028,0x8d2020 if s>0 else 0x202020)
    bl=frame(A(-.020,.135,.200),(-.25,0,1));st.lathe([(.030,-.006),(.031,0),(.027,.012),(.018,.020),(.006,.023),(0,.0235)],26,at=bl,col=CHR,r=.12,m=1.);st.tube([(bl@A(.028,-.004,-.004,1))[:3],(bl@A(.045,-.016,-.004,1))[:3]],.003,6,col=CHR,r=.2,m=1.)
    phone(K,frame(A(-.020,-.070,.222),(-.80,.05,.60),(.6,0,.8)),'steer',.066,.138);st.tube([A(-.002,-.070,.160),A(.004,-.070,.215)],.006,8,col=0x1b1c1e);th=np.linspace(0,2*np.pi,12);st.marigold(np.stack([.008+.018*np.cos(th),0*th-.02,.128+.020*np.sin(th)],1),.0085)
    K.save('bike',boxes([(-.7,-.45,-.25,.25,.8,1.4)]))
def swheel(K,c,z,R,kind):
    f=frame(c,z);thick=.0165 if kind=='car' else .0145;m=wheel(K,f,R,thick,kind)
    if kind=='car':
        m.ball((0,-.004,-.014),.062,24,10,sc=(1,.86,.42),col=0x191a1c,r=.55);m.pic('emblem',.030,.030,T(0,0,.0125))
        for a in(8,172,270):
            d=A(math.cos(rad(a)),math.sin(rad(a)),0);p=spline([d*.045+A(0,0,-.010),d*R*.55+A(0,0,-.006),d*R],5);m.tube(p,np.linspace(.030,.016,len(p)),10,col=0x1c1d1f if a==270 else 0x7d8286,r=.45,m=.0 if a==270 else .5,sq=.36,wear=.3)
    else:
        m.lathe([(.050,-.05),(.050,-.004),(.042,.008),(.020,.012),(0,.012)],24,col=0x18191b,r=.5);m.lathe([(.024,.011),(.022,.016),(0,.017)],18,col=0xc3122a,r=.35)
        for a in(35,145,215,325):d=A(math.cos(rad(a)),math.sin(rad(a)),0);m.tube([d*.045+A(0,0,-.012),d*R*.6+A(0,0,-.010),d*R],.0085,8,col=0x232527,r=.4,m=.3,wear=.5)
        a=np.linspace(rad(200),rad(255),14);m.tube(np.stack([np.cos(a)*R,np.sin(a)*R,0*a],1),thick*1.12,10,col=0xc3122a,k='fabric',r=.9);a=np.linspace(rad(60),rad(95),10);m.tube(np.stack([np.cos(a)*R,np.sin(a)*R,0*a],1),thick*1.12,10,col=0xffc21a,k='fabric',r=.9)
    # hands at ten to two: the thumbs point up round the rim
    for s,a in((1,148),(-1,32)):
        d=A(math.cos(rad(a)),math.sin(rad(a)),0);t=A(-math.sin(rad(a)),math.cos(rad(a)),0)*(-1 if s>0 else 1);n=nrm(d*.55+A(0,0,.85));x=-t*s;K.node('grip'+('L' if s>0 else 'R'),hold(d*R,x,n),'steer',mesh=False)
    return m
def slats(m,at,w,h,n=5,frame_=0x303336):
    m.box(w,h,.012,at=at@T(0,0,-.012),r=.003,col=0x08090a);[m.box(w*.94,.0035,.012,at=at@T(0,-h/2+h*(i+.5)/n,-.001)@rot('x',28),r=.001,col=0x222427) for i in range(n)]
    P=rrect(w/2,h/2,min(w,h)*.28,4);m.tube((np.concatenate([P,0*P[:,:1]+.003,0*P[:,:1]+1],1)@at.T)[:,:3],.0042,6,closed=True,col=frame_,r=.35,m=.6)
def car():
    K=Kit();b=K.node('base');D=-.35   # D = the driver's side: the right
    X,Z=[1.06,.86,.72,.635,.60,.605,.64,.70,.78],[.955,.968,.960,.925,.875,.80,.70,.58,.44]
    def dash(u,v):
        y=(1-2*u)*.74;q=v*(len(X)-1);x=np.interp(q,range(len(X)),X);z=np.interp(q,range(len(Z)),Z);return np.stack([x+.05*(y/.74)**2*(v>.1)-.02*np.exp(-(y/.17)**2)*(v>.25),y,z],-1)
    b.sheet(dash,41,49,flip=True,col=lambda u,v:np.where(((v>.44)&(v<.60))[:,None],lin(0x3b3d40),lin(0x1b1c1e)),r=.72,k='vinyl',w=.12)
    tr=np.array([dash(np.array([[u]]),np.array([[.61]]))[0,0]+A(-.004,0,0) for u in np.linspace(.02,.98,31)]);b.tube(tr,.0055,8,col=0x9aa0a5,r=.3,m=.8)
    # the hood over the clocks
    hx=lambda u,v:np.stack([.80-.235*v,D+(1-2*u)*(.165-.02*v),.955+.060*np.sin(u*np.pi)**.45-.012*v],-1);b.sheet(hx,21,9,flip=True,col=0x1a1b1d,r=.75,k='vinyl');b.tube(hx(np.linspace(0,1,21)[:,None],np.ones((21,1)))[:,0],.007,8,col=0x141517,k='rubber');b.box(.02,.31,.10,at=T(.70,D,.93),r=.004,col=0x070809)
    n=(-.93,0,.36);dial(K,'base',frame((.665,D+.068,.945),n),'needle0',.050,'dCar','speed',180,bez=0x7d8388);dial(K,'base',frame((.665,D-.072,.945),n),'needle1',.040,'dCar2','rpm',1,bez=0x7d8388);b.pic('dFuel',.028,.028,frame((.670,D-.004,.970),n))
    for y in(.085,-.085):slats(b,frame((.592,y,.885),(-1,0,.10)),.135,.055)
    for y in(.655,-.655):slats(b,frame((.628,y,.880),(-1,-y*.25,.10)),.10,.062)
    b.pic('radio',.19,.064,frame((.578,0,.812),(-1,0,-.06)),r=.3);b.box(.02,.205,.076,at=T(.592,0,.812),r=.006,col=0x0d0e0f);b.pic('knobs',.19,.057,frame((.590,0,.735),(-1,0,-.34)),r=.45);b.pic('keys',.10,.028,frame((.598,D+.0,.735),(-1,0,-.3)))
    b.box(1.95,1.46,.03,at=T(.10,0,.27),r=.004,col=0x1c1b1a,k='rubber',sub=.2);b.box(.03,1.46,.36,at=T(1.0,0,.44),r=.004,col=0x141415,k='rubber',sub=.2)
    # tunnel, gear lever, hand brake, seats
    b.box(.75,.20,.24,at=T(.42,0,.40),r=.035,seg=2,col=0x1d1e20,wear=.4);b.lathe([(.055,0),(.035,.035),(.012,.075),(.008,.13)],16,at=T(.42,0,.52)@rot('y',-10),col=0x141516,k='vinyl');b.ball((.395,0,.665),.026,16,10,sc=(1,1,1.1),col=0x121314,r=.4);b.pic('gear',.030,.030,T(.394,0,.6935),off=.0012);b.tube([(.10,.02,.53),(.27,.02,.60)],.013,10,col=0x1b1c1e,k='vinyl')
    for y in(.35,-.35):
        b.sheet(lambda u,v:(-.30+.56*u,y+(.5-v)*.50,.545+.035*np.sin(u*3)+.05*np.abs(v-.5)**2*4),12,11,col=0x3a3d42,r=.95,k='fabric');b.box(.10,.48,.56,at=T(-.36,y,.80)@rot('y',-14),r=.045,seg=2,col=0x34373b,k='fabric');b.box(.08,.25,.17,at=T(-.46,y,1.17)@rot('y',-10),r=.035,seg=2,col=0x34373b,k='fabric')
    # screen pillars, roof lining, sun flaps, doors
    top=1.375;hdr=.30
    for s in(1,-1):
        b.tube(spline([(1.05,s*.735,.955),(.70,s*.665,1.18),(hdr,s*.575,top),(-.25,s*.565,1.40),(-.9,s*.555,1.37)],7),.029,10,col=0x9b968b,r=.8,k='fabric',sq=1.35);b.tube([(-.27,s*.72,.86),(-.30,s*.575,1.40)],.035,10,col=0x8f8a80,r=.8,k='fabric')
        b.sheet(lambda u,v:(.98-1.35*u,s*(.735+.02*np.sin(v*2.2)),.915-.55*v),20,14,flip=s>0,col=lambda u,v:np.where(((v>.35)&(v<.62)&(u>.12)&(u<.9))[:,None],lin(0x6f6a60),lin(0x1e1f21)),r=.8,k='vinyl',w=.1);b.tube([(1.0,s*.738,.918),(-.35,s*.738,.925)],.012,8,col=0x141516,k='rubber');b.box(.40,.055,.035,at=T(.20,s*.70,.72),r=.014,seg=2,col=0x232527,k='vinyl');b.box(.10,.012,.03,at=T(.40,s*.722,.80),r=.005,col=0x9aa0a5,m=.8,ro=.3);b.pic('speaker',.14,.14,frame((.62,s*.728,.56),(0,-s,0)),off=.004)
        b.box(.17,.40,.014,at=T(hdr-.075,s*.30,top+.005)@rot('y',14),r=.006,col=0xa59f92,k='fabric')
        # outside mirrors on the doors
        c=A(.66,s*.905,.985);b.tube([(.74,s*.75,.94),c+A(.04,-s*.06,-.03)],.018,8,k='paint',col=0xffffff,r=.25);mirror(K,'mir1' if s<0 else 'mir2',c,(-.95,-s*.32,.04),.090,.058,s,b,round_=False,k='paint',col=0xffffff,deep=.075)
    b.sheet(lambda u,v:(hdr+.03-1.25*u,.585*(1-2*v),top+.018+.030*(1-(1-2*v)**2)*np.sin(np.clip(u*3,0,1.57))),12,13,flip=True,col=0xa39d90,r=.95,k='fabric');b.box(.06,1.12,.03,at=T(hdr+.02,0,top+.008),r=.012,col=0x9b968b,k='fabric')
    b.box(.07,.10,.018,at=T(.17,0,top+.022),r=.006,col=0xd9d6cc)
    # mirror in the middle, with things hanging from it
    c=A(.345,-.03,1.300);b.tube([(.40,0,1.375),c+A(.02,0,.012)],.008,8,col=0x17181a);mirror(K,'mir0',c,(-.93,-.33,-.06),.115,.032,0,b,round_=False,deep=.030)
    g=K.node('dangle0',T(.352,-.02,1.268));g.tube([(0,0,.01),(0,0,-.075)],.0010,4,col=0xc3122a)
    for i in range(9):g.ball((0,0,-.012-.0095*i),.0048,8,6,col=[0x5b3417,0x6d4220][i%2],r=.5)
    g.lathe([(.002,-.098),(.009,-.102),(.011,-.116),(.0145,-.122),(.013,-.123),(0,-.106)],14,col=0xd9a93a,r=.22,m=1.)
    for i in range(9):a=i*.7;g.tube([(.003*math.cos(a),.003*math.sin(a),-.121),(.008*math.cos(a),.008*math.sin(a),-.165)],.0014,4,col=0xd5182b,k='fabric')
    swheel(K,(.415,D,.875),(-.90,0,.44),.183,'car');b.lathe([(.034,0),(.040,.10)],18,at=frame((.60,D,.785),(-.90,0,.44)),col=0x161719,r=.6)
    for s in(1,-1):b.tube([(.50,D+s*.03,.84),(.47,D+s*.12,.865),(.462,D+s*.155,.87)],.0075,8,col=0x18191b,r=.5)
    
    for s in(1,-1):
        P=spline([A(-.62,D+s*.10,.62),A(-.12,D+s*.10,.66),A(.12,D+s*.13,.685),A(.34,D+s*.15,.665),A(.42,D+s*.14,.58),A(.66,D+s*.11,.36)],6);b.tube(P,np.interp(np.linspace(0,1,len(P)),[0,.25,.6,.77,1],[.10,.09,.066,.058,.048]),14,col=JEAN,r=.93,k='fabric')
    m=Mesh();chest(m,-.44,.84);[a.__setitem__((slice(None),1),a[:,1]+D) for a in m.V];b.V+=m.V;b.N+=m.N;b.F+=[f+b.n for f in m.F];b.C+=m.C;b.M+=m.M;b.U+=m.U;b.occ+=m.occ;b.n+=m.n
    # on the dashboard: woven dhaka cloth, a garland, a phone in its holder, stickers
    b.sheet(lambda u,v:dash(.36+.24*u,.06+.20*v)+A(0,0,.0035),9,5,flip=True,uv=uvr('dhaka'),col=0xffffff,r=.95,k='fabric',occ=False);b.marigold(spline([(.86,.20,.982),(.80,.10,.984),(.79,-.02,.984),(.84,-.10,.982)],10),.0125);b.lathe([(.022,0),(.026,.006),(.016,.014),(.011,.030),(.017,.038),(.012,.050),(.004,.060),(0,.066)],18,at=T(.84,.05,.972),col=0xd9a93a,r=.25,m=1.)
    phone(K,frame((.61,-.115,1.02),(-.95,-.18,.22)),None,.078,.162);b.tube([(.64,-.115,1.02),(.70,-.115,.965)],.007,8,col=0x17181a)
    b.pic('tPermit',.060,.074,frame((.93,.62,1.03),(-.52,0,-.85),(-.85,0,.52)));b.pic('tTrip',.22,.047,frame((.42,.36,1.315),(-.52,0,-.85),(-.85,0,.52)));b.pic('tBelt',.10,.028,frame((.603,.40,.86),(-1,0,.08)))
    gl=K.node('glass');gl.sheet(lambda u,v:np.stack([.30+.74*(1-v),(1-2*u)*(.57+.16*(1-v)),top-.01-.41*(1-v)],-1),9,7,uv=(0,0,1,1),r=.1,occ=False)
    K.save('car',boxes([(-.62,-.55,-.7,.7,.4,1.4),(-.6,.3,-.6,.6,1.45,1.5),(-.6,1.0,-.78,.78,.25,.3)]))
def big(name,truck):
    # bus and truck: a flat front, a wheel like a tray, cloth, garlands and painted boards all round
    K=Kit();b=K.node('base');D=-.58;W=1.12;fx=5.36;z0,z1=1.52,2.47;wall=0xffffff
    # front wall under the glass, and the dashboard
    def dash(u,v):
        y=(1-2*u)*W;q=v*6;x=np.interp(q,range(7),[fx,5.22,5.10,5.06,5.08,5.16,5.25])-.05*np.exp(-((y-D)/.33)**4)*(v>.2);z=np.interp(q,range(7),[z0-.02,1.505,1.495,1.44,1.25,1.0,.72]);return np.stack([x,y,z],-1)
    b.sheet(dash,49,31,flip=True,k='paint' if truck else 'vinyl',col=wall if truck else 0x3a3d3f,r=.5 if truck else .7,w=.35)
    b.sheet(lambda u,v:dash(u,.50+.09*v)+A(-.004,0,0),41,3,flip=True,uv=None,col=0xc9a227 if truck else 0x8f9498,r=.35,m=.7)
    for i in range(5):b.sheet(lambda u,v:dash((i+u)/5,.62+.17*v)+A(-.006,0,0),7,3,flip=True,uv=uvr('band'),col=0xffffff,r=.5,occ=False)
    # clocks in a raised board before the driver
    n=(-.93,0,.36);b.box(.05,.62,.20,at=T(5.075,D,1.575)@rot('y',-21),r=.02,seg=2,col=0x1c1d1f,wear=.6);dial(K,'base',frame((5.044,D+.08,1.59),n),'needle0',.072,'dTruck','speed',120,bez=0xa9adb0);
    for i,(y,p,w) in enumerate(((D-.075,'dAir','air'),(D-.185,'dFuel','fuel'))):dial(K,'base',frame((5.046,y,1.585),n),f'needle{i+1}',.040,p,w,1,a0=-130 if w=='air' else -60,a1=130 if w=='air' else 60,bez=0xa9adb0)
    dial(K,'base',frame((5.046,D+.215,1.585),n),'needle3',.044,'dTach','rpm',1,bez=0xa9adb0);b.pic('keys',.22,.060,frame((5.036,D-.02,1.455),(-1,0,.10)))
    # window frames: a post in the middle, corner posts, header, all with painted trim
    zf=lambda z:fx-.10*(z-z0)
    for y in(0,):b.tube([(zf(z0),y,z0),(zf(z1),y,z1)],.022,10,k='paint',col=0xffffff,r=.4,wear=.7)
    for s in(1,-1):
        b.box(.09,.10,1.05,at=T(fx-.06,s*(W+.005),(z0+z1)/2)@rot('y',-5.7),r=.03,seg=2,k='paint',col=0xffffff,wear=.6)
        for i in range(8):b.pic('diamonds',.115,.026,frame((fx-.115-.0125*i*.95,s*(W-.012),z0+.08+i*.115),(-1,-s*.35,0),(0,1,0)),off=.003)
        # side: door with its window, rail and cloth
        b.sheet(lambda u,v:(fx-.05-1.65*u,s*(W+.05),z0-.02-1.0*v),20,12,flip=s>0,k='paint',col=0xffffff,r=.5,w=.3);b.tube([(fx-.05,s*(W+.045),z0),(3.7,s*(W+.045),z0)],.020,8,col=0x3b3d40,r=.4,m=.6,wear=.9);b.tube([(4.32,s*(W+.045),z0),(4.32,s*(W+.03),z1)],.026,8,k='paint',col=0xffffff,r=.4,wear=.7);b.tube([(fx-.1,s*(W+.035),z1),(3.7,s*(W+.035),z1)],.026,8,k='paint',col=0xffffff,r=.4,wear=.6)
        b.hang('fringe',[(fx-.16,s*(W+.005),z1+.02),(4.4,s*(W+.005),z1+.02),(3.7,s*(W+.005),z1+.02)],.14,9)
        # curtain gathered at the post
        b.sheet(lambda u,v:np.stack([4.44-.22*u,s*(W-.01+.018*np.sin(u*28)),z1-.01-.90*v*(1-.0*u)],-1),29,7,flip=s>0,col=0xa3121e if truck else 0x274b8f,r=.95,k='fabric')
        for i in range(3):b.sheet(lambda u,v:(fx-.25-.42*(i+u),s*(W+.044),1.36-.075*v),4,3,flip=s>0,uv=uvr('band'),col=0xffffff,r=.5,occ=False)
        c=A(5.42,s*1.40,2.02);b.tube(spline([(fx,s*1.16,2.35),(5.44,s*1.33,2.32),(5.45,s*1.41,2.20)],6),.011,8,col=0x26282a,m=.5,r=.4);b.tube(spline([(fx,s*1.16,1.72),(5.44,s*1.33,1.74),(5.45,s*1.41,1.84)],6),.011,8,col=0x26282a,m=.5,r=.4);mirror(K,'mir1' if s<0 else 'mir2',c,(-.93,-s*.36,-.02),.095,.180,s,b,round_=False,deep=.05)
    # header board above the glass with painted panels, roof
    b.sheet(lambda u,v:np.stack([zf(z1)-.03-.26*v,(1-2*u)*W,z1+.02+.17*v],-1),30,6,flip=True,k='paint',col=0xffffff,r=.45,w=.25);hy=lambda y,v:A(zf(z1)-.03-.26*v,y,z1+.02+.17*v);hn=nrm(A(-.17,0,-.26))
    pic=lambda nm,y,w,h,v=.5:b.pic(nm,w,h,frame(hy(y,v)+hn*.004,(-.55,0,-.84),(-.84,0,.55)))
    if truck:pic('tDanda',D,.46,.13);pic('scene',D+.38,.17,.13);pic('tHorn',.28,.40,.13);pic('eye',-.0,.20,.11);pic('eye',.60,.20,.11);pic('scene',.86,.17,.13);pic('tLove',-.96,.13,.12)
    else:pic('tRoute',D,.56,.115);pic('tTalk',.20,.42,.094);pic('scene',.60,.17,.13);pic('tTrip',.88,.30,.065);pic('tLove',-.97,.13,.12);pic('tSmoke',-.16,.10,.118)
    b.sheet(lambda u,v:np.stack([zf(z1)-.28-1.5*u,(1-2*v)*(W+.03),z1+.19+.10*(1-(1-2*v)**2)],-1),14,17,flip=True,k='vinyl',col=0x7a1c22 if truck else 0xb7b09f,r=.8);
    for i in range(3):x=zf(z1)-.5-.42*i;y=np.linspace(-W,W,15);b.tube(np.stack([0*y+x,y,z1+.18+.10*(1-(y/W)**2)],1),.013,8,col=0xb99a3a if truck else 0x8f9498,r=.4,m=.6,wear=.6)
    b.hang('fringe',[(zf(z1)-.045,y,z1+.035) for y in np.linspace(W-.06,-W+.06,15)],.15,14);t=np.linspace(-1,1,90);b.marigold(np.stack([0*t+zf(z1)-.075,t*(W-.10),z1+.02-.13*(1-((t*2)%1*2-1)**2)],1),.022,cols=(0xff9500,0xffc21a,0xd5182b))
    b.hang('lace',[dash(np.array([[u]]),np.array([[.40]]))[0,0]+A(-.030,0,.030) for u in np.linspace(.03,.97,15)],.10,14,col=0xc9c2b4)
    b.hang('flags',[(zf(1.6)-.03,y,1.605-.03*(1-(y/W)**2)) for y in np.linspace(W-.08,-W+.08,17)],.055,8)
    # engine cover with a woven cloth, long gear lever, seat, floor
    b.box(1.05,.52,.50,at=T(4.62,.02,.98),r=.07,seg=3,col=0x4a2c1c if truck else 0x2c2e30,k='vinyl',wear=.6)
    for i in range(2):b.pic('dhaka',.46,.24,T(4.45+.25*i,.02,1.232)@rot('z',-90),off=.002)
    b.tube(spline([(4.86,-.22,.95),(4.82,-.23,1.18),(4.72,-.25,1.38)],7),.010,10,col=STEEL,r=.35,m=.8,wear=.5);b.ball((4.715,-.25,1.405),.030,16,10,col=0xe8262f,r=.18);b.pic('gear',.034,.034,frame((4.708,-.25,1.434),(-.2,0,1)))
    b.box(.46,.52,.12,at=T(4.36,D,1.16),r=.05,seg=2,col=0x7a1c22,k='vinyl');b.box(.12,.50,.60,at=T(4.10,D,1.50)@rot('y',-10),r=.05,seg=2,col=0x7a1c22,k='vinyl');b.box(1.7,2.3,.03,at=T(4.6,0,.70),r=.005,col=0x2a2623,k='rubber',sub=.2)
    b.box(.46,.50,.12,at=T(4.36,.62,1.10),r=.05,seg=2,col=0x7a1c22,k='vinyl');b.box(.12,.50,.60,at=T(4.10,.62,1.44)@rot('y',-10),r=.05,seg=2,col=0x7a1c22,k='vinyl')
    for s in(1,-1):
        P=spline([A(3.88,D+s*.10,1.24),A(4.40,D+s*.11,1.27),A(4.62,D+s*.15,1.29),A(4.84,D+s*.20,1.25),A(4.90,D+s*.19,1.16),A(5.02,D+s*.14,.84)],6);b.tube(P,np.interp(np.linspace(0,1,len(P)),[0,.25,.6,.77,1],[.10,.09,.068,.058,.048]),14,col=JEAN,r=.93,k='fabric')
    m=Mesh();chest(m,4.02,1.52);[a.__setitem__((slice(None),1),a[:,1]+D) for a in m.V];b.V+=m.V;b.N+=m.N;b.F+=[f+b.n for f in m.F];b.C+=m.C;b.M+=m.M;b.U+=m.U;b.occ+=m.occ;b.n+=m.n
    swheel(K,(4.86,D,1.40),(-.62,0,.78),.235,name);b.lathe([(.026,0),(.030,.30)],16,at=frame((5.12,D,1.09),(-.62,0,.78)),col=0x1b1c1e,r=.5,wear=.4)
    # inside mirror, fan, small shrine shelf without a figure: brass bell, flowers and a lamp
    c=A(5.02,-.10,2.36);b.tube([(5.10,-.10,2.50),c+A(.02,0,.05)],.008,8,col=0x17181a);mirror(K,'mir0',c,(-.90,-.42,-.12),.150,.052,0,b,round_=False,deep=.035)
    f=frame((5.10,.22,1.66),(-.95,-.30,.10));b.tube([(5.16,.22,1.50),(5.13,.22,1.62)],.010,8,col=0x26282a);[b.tube((np.stack([np.cos(np.linspace(0,6.283,25)[:-1])*q,np.sin(np.linspace(0,6.283,25)[:-1])*q,np.zeros(24)+w,np.ones(24)],1)@f.T)[:,:3],.0022,5,closed=True,col=CHR,r=.25,m=.9) for q,w in((.075,0),(.078,.02),(.045,.028),(.020,.030))];[b.sheet(lambda u,v:np.stack([np.cos(a+.7*v)*(.015+.052*u),np.sin(a+.7*v)*(.015+.052*u),.010+.010*(v-.5)],-1),4,4,at=f,col=0x2b7fc2,r=.4) for a in np.arange(3)*2.094];b.lathe([(.022,-.05),(.024,-.005),(.012,.006),(0,.007)],16,at=f,col=0x2b7fc2,r=.4)
    b.lathe([(.030,0),(.036,.008),(.022,.020),(.015,.045),(.024,.056),(.016,.074),(.005,.088),(0,.096)],20,at=T(5.18,.52,1.50),col=0xd9a93a,r=.25,m=1.)
    for i in range(7):a=i*.9;b.ball((5.17+.055*math.cos(a),.52+.075*math.sin(a),1.512),.017,12,6,sc=(1,1,.6),bump=.25,col=[0xd5182b,0xffc21a,0xff9500][i%3],r=.85)
    phone(K,frame((5.00,D+.335,1.66),(-.95,-.26,.18)),None,.086,.182);b.tube([(5.03,D+.335,1.64),(5.10,D+.335,1.52)],.008,8,col=0x17181a)
    for i,(y,c2) in enumerate(((.10,0xd5182b),(-.92,0xffc21a))):
        g=K.node(f'dangle{i}',T(zf(z1)-.12,y,z1+.02));g.tube([(0,0,0),(0,0,-.16)],.0016,4,col=0xc3122a);[g.ball((0,0,-.03-.017*j),.0080,8,6,col=[0xc3122a,0xffc21a,0x178a49,0x274b8f][j%4],r=.25) for j in range(8)];g.lathe([(.003,-.168),(.016,-.175),(.020,-.200),(.027,-.212),(.024,-.213),(0,-.180)],16,col=0xd9a93a,r=.22,m=1.);[g.tube([(.006*math.cos(a),.006*math.sin(a),-.21),(.017*math.cos(a),.017*math.sin(a),-.29)],.0026,4,col=c2,k='fabric') for a in np.arange(11)*.571]
    gl=K.node('glass');gl.sheet(lambda u,v:np.stack([zf(z1-(z1-z0)*v),(1-2*u)*W,z1-(z1-z0)*v],-1),9,5,uv=(0,0,1,1),r=.1,occ=False)
    K.save(name,boxes([(3.6,3.7,-1.2,1.2,.7,2.7),(3.6,5.0,-1.2,1.2,2.80,2.85)]),R=.8)
def bus():big('bus',False)
def truck():big('truck',True)
# Open vehicles: roof, windscreen, floor and bonnet stay the ones of the outside model (it is cut away only in a box round the bars, see SEATS in src/cockpit.js); here is just what is close to the eyes.
def erick():
    # e-rickshaws and the delivery ones: wide bars on a long neck, a box with two clocks, square mirrors on tall rods
    K=Kit();b=K.node('base');o=A(1.03,0,1.10);ax=nrm(A(-.42,0,.91));st=K.node('steer',T(*o),axis=[float(ax[0]),float(ax[2]),0.]);r=lambda *v:A(*v)-o
    legs(b,(.24,1.03),(.70,1.00),(.86,.55),.10,.19,.16);chest(b,.225,1.455)
    st.tube([r(1.10,0,.98),r(1.00,0,1.16),r(.985,0,1.20)],.021,14,col=0x26292c,r=.4,m=.5,wear=.6);st.box(.060,.15,.026,at=T(*r(.975,0,1.205))@rot('y',-25),r=.007,seg=2,col=0x3a3d40,m=.6,wear=.9)
    B=[(.765,.375,1.293),(.835,.215,1.300),(.890,.150,1.285),(.955,.080,1.235),(.972,.030,1.222)];st.tube(spline([r(*q) for q in B]+[r(q[0],-q[1],q[2]) for q in B[::-1]],7),.0125,12,col=CHR,r=.22,m=1.,wear=.45)
    for s in(1,-1):
        e=r(.765,s*.375,1.293);d=nrm(e-r(.835,s*.215,1.300));p1=e+d*.006;p0=p1-d*.128;rubber(st,p0,p1,.0172);grip(K,'steer','grip'+('L' if s>0 else 'R'),hold(p0+d*.063,d*s,(-.28,0,1)))
        q=p0-d*.027;st.box(.050,.052,.046,at=frame(q,d),r=.009,seg=2,col=0x17181a,wear=.6)
        for i,c in enumerate((0xc3122a,0xe8e8e8,0x178a49) if s>0 else (0xf2a51a,0xc3122a)):st.box(.011,.012,.008,at=T(*(q-d*(.013-.013*i)+A(-.023,0,.012-.008*(i%2))))@rot('y',-60),r=.002,col=c)
        pv=p0-d*.056;st.box(.034,.036,.030,at=frame(pv+A(.008,0,0),d),r=.006,col=0x25272a,m=.4,wear=.8);lever(st,pv+A(.024,0,-.004),d,nrm(A(1,0,-.20)),(0,0,1),.160)
        cable(st,[pv+A(.030,-s*.004,-.002),pv+A(.085,-s*.03,.010),r(1.02,s*.09,1.235),r(1.07,s*.05,1.14),r(1.10,s*.03,1.00)],.0042)
        c=r(.80,s*.350,1.445);st.tube(spline([pv+A(0,0,.012),pv+A(.006,s*.02,.050),r(.835,s*.285,1.375),c+A(.022,-s*.016,-.030)],7),.0058,8,col=0x191a1c,r=.35,m=.5,wear=.5);mirror(K,'mir0' if s>0 else 'mir1',c,(-.95,-s*.25,.07),.050,.062,s,st,'steer',round_=False,deep=.024)
    # the box with speed and battery, a switch for the fan and one for the radio
    ck=frame(r(.950,0,1.268),(-.66,0,.75));st.box(.205,.098,.060,at=ck@T(0,0,-.034),r=.014,seg=3,col=0x17191b,wear=.6);st.pic('band',.19,.012,ck@T(0,-.040,-.0032),k='plain')
    dial(K,'steer',ck@T(-.047,.006,0),'needle0',.036,'dSafari','speed',60);dial(K,'steer',ck@T(.047,.006,0),'needle1',.036,'dFuel','fuel',1,a0=-60,a1=60)
    for i,c in enumerate((0x2fd06a,0x3b8cff,0xffb020)):st.lathe([(.004,0),(.004,.002),(0,.003)],10,at=ck@T(0,.024-.018*i,-.003),col=c,k='glow',r=.3)
    k0=frame(r(.925,.118,1.285),(-.42,0,1));st.lathe([(.015,-.02),(.015,.008),(.011,.010),(0,.010)],18,at=k0,col=CHR,r=.25,m=.95);st.box(.020,.004,.026,at=k0@T(0,0,.021),r=.001,col=0x2b2b2b)
    st.tube(spline([(k0@A(.008,0,.028,1))[:3],(k0@A(.020,-.012,.004,1))[:3],(k0@A(.022,-.014,-.045,1))[:3]],5),.0035,6,col=0xc3122a,k='fabric',r=.9)
    phone(K,frame(r(.900,-.168,1.392),(-.82,.12,.56),(.6,0,.8)),'steer',.070,.146);st.tube(spline([r(.872,-.166,1.305),r(.898,-.170,1.345),r(.912,-.170,1.378)],5),.006,8,col=0x1b1c1e)
    # marigolds from mirror to mirror and a red cloth with a golden edge
    q=[(.822,.300,1.392),(.872,.200,1.338),(.900,.100,1.322),(.893,.0,1.335),(.900,-.095,1.322),(.880,-.215,1.330),(.822,-.300,1.392)];P=spline([r(*v) for v in q],7);st.marigold(P,.0125);st.marigold(spline([r(.822,.300,1.392),r(.816,.306,1.34),r(.815,.304,1.285)],5),.0115,cols=(0xd5182b,0xff9500,0xffc21a))
    st.tube(spline([r(.822,-.300,1.395),r(.810,-.292,1.345),r(.806,-.290,1.275),r(.812,-.284,1.205)],7),np.interp(np.linspace(0,1,22),[0,.15,1],[.006,.012,.021]),7,col=0xc3122a,k='fabric',r=.9,sq=.35)
    K.save('erick',boxes([(-.1,.05,-.4,.4,.9,1.6)]))
def tractor():
    # a flat wheel over a small board with clocks, levers between the knees and by the thigh; the bonnet beyond is the outside model's
    K=Kit();b=K.node('base');legs(b,(-.80,1.18),(-.38,1.17),(-.22,.80),.12,.27,.25);chest(b,-.835,1.590)
    n=(-.62,0,.785);ck=frame((-.185,0,1.262),n);b.box(.42,.150,.10,at=ck@T(0,0,-.052),r=.022,seg=3,col=0x202326,wear=.7);b.box(.10,.40,.34,at=T(-.095,0,1.09),r=.02,seg=2,col=0x26292c,wear=.6);b.pic('band',.39,.014,ck@T(0,-.064,-.0016))
    dial(K,'base',ck@T(-.128,.004,0),'needle0',.050,'dSafari','speed',60,bez=0xa9adb0);dial(K,'base',ck@T(.128,.004,0),'needle1',.050,'dTach','rpm',1,bez=0xa9adb0);dial(K,'base',ck@T(0,.018,0),'needle2',.036,'dFuel','fuel',1,a0=-60,a1=60,bez=0xa9adb0)
    for i,c in enumerate((0x2fd06a,0xc3122a,0xffb020)):b.lathe([(.0055,0),(.0055,.002),(0,.0035)],10,at=ck@T(-.022+.022*i,-.040,-.001),col=c,k='glow',r=.3)
    for s in(1,-1):b.lathe([(.013,-.004),(.013,.008),(.009,.011),(0,.011)],14,at=ck@T(s*.186,-.030,0),col=0x141516,r=.4)
    # cover of the bonnet's back edge, cloth on it and a garland
    top=lambda u,v:np.stack([-.155+.17*u,(1-2*v)*(.215+.02*u),1.350+.012*np.sin(u*3)-.030*(1-2*v)**4],-1);b.sheet(top,9,17,flip=True,k='paint',col=0xffffff,r=.35,w=.3);b.sheet(lambda u,v:top(.12+.72*u,.20+.60*v)+A(0,0,.004),8,11,flip=True,uv=uvr('dhaka'),col=0xffffff,r=.95,k='fabric',occ=False)
    b.marigold(spline([(-.150,.205,1.335),(-.165,.10,1.348),(-.168,0,1.352),(-.165,-.10,1.348),(-.150,-.205,1.335)],7),.0125);b.marigold(spline([(-.150,.205,1.335),(-.170,.222,1.28),(-.168,.225,1.215)],6),.0115);b.marigold(spline([(-.150,-.205,1.335),(-.170,-.222,1.28),(-.168,-.225,1.215)],6),.0115)
    phone(K,frame((-.150,-.115,1.452),(-.84,.14,.52)),None,.078,.162);b.tube(spline([(-.125,-.110,1.345),(-.120,-.112,1.390),(-.132,-.114,1.440)],5),.007,8,col=0x17181a)
    # wheel on its column
    c=A(-.318,0,1.392);swheel(K,c,(-.50,0,.866),.193,'truck');b.lathe([(.022,0),(.026,.20)],16,at=frame(c+A(.50,0,-.866)*.225,(-.50,0,.866)),col=0x1b1c1e,r=.5,wear=.4)
    # hand throttle right of the column, gear lever between the knees, two levers of the lift by the right thigh
    b.tube(spline([(-.225,-.050,1.245),(-.265,-.130,1.285),(-.290,-.205,1.300)],6),.006,8,col=CHR,r=.25,m=.95);b.ball((-.294,-.214,1.301),.014,12,8,col=0xf2a51a,r=.3)
    b.box(.34,.24,.20,at=T(-.40,0,.88),r=.05,seg=2,col=0x2b2e31,wear=.8);b.lathe([(.036,0),(.030,.020),(.016,.034),(.012,.040)],16,at=T(-.42,-.03,.975),col=RUB,k='rubber',r=.8)
    b.tube(spline([(-.42,-.03,.98),(-.425,-.035,1.08),(-.455,-.040,1.175)],7),.0095,10,col=STEEL,r=.35,m=.8,wear=.5);b.ball((-.458,-.040,1.195),.026,16,10,col=0x17181a,r=.25);b.pic('gear',.030,.030,frame((-.466,-.040,1.2185),(-.3,0,1)),k='plain')
    b.box(.30,.075,.05,at=T(-.70,-.355,1.17),r=.012,seg=2,col=0x26292c,wear=.8)
    for i,cc in enumerate((0xc3122a,0xf2c51a)):b.tube(spline([(-.66-.055*i,-.352,1.18),(-.645-.055*i,-.352,1.25),(-.62-.055*i,-.350,1.315)],5),.0065,8,col=STEEL,r=.35,m=.8,wear=.5);b.ball((-.617-.055*i,-.350,1.326),.018,12,8,col=cc,r=.25)
    # the mirror on its rod, where the outside model has it, and one on the other side
    for i,s in enumerate((-1,1)):c=A(-.070,s*.512,1.690);b.tube(spline([(-.035,s*.20,1.20),(-.035,s*.33,1.30),(-.040,s*.425,1.50),c+A(.022,-s*.02,-.03)],7),.0085,8,col=0x191a1c,r=.4,m=.5,wear=.5);mirror(K,f'mir{i}',c,(-.95,-s*.30,.05),.078,.064,s,b,round_=False,deep=.026)
    K.save('tractor',boxes([(-1.0,-.9,-.4,.4,1.1,1.8)]))
