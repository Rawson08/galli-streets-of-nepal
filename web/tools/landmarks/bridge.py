from parts import *
CENTRE=(-238.2,-241.1);HIDE=False
A0=np.array([-355.41,-252.46]);A1=np.array([-120.95,-229.66]);L=float(np.linalg.norm(A1-A0));TH=math.atan2(-(A1-A0)[1],(A1-A0)[0]);ZD=18.57   # deck top
W=M(PL,0xe4e2d8,.8);WB=M(PL,0xd3d0c4,.85);BK=M(PL,0x222226,.7);WP=M(PL,0xe9e7df,.65);PIPE=M(PL,0x9ba1a5,.45,.6);BLUE=M(PL,0x2466ae,.55)
def build(k):
    k.hide=[];HC,HW=3.905,5.425;N=102;P=L/N;SEG=4
    with k.at(A0[0],0,A0[1],TH):   # +x = east along the bridge, +z = south
        for sd in(-1,1):   # north, south
            for g in range(SEG):
                k.cur=('rail%d'%g,1)
                a,b=N*g//SEG,N*(g+1)//SEG
                for i in range(a,b+(g==SEG-1)):
                    x=i*P;z=sd*(HW+.10);y=ZD+.25
                    k.box(x-.17,y,z-.17,x+.17,y+1.08,z+.17,W,0,f='fkrl');k.box(x-.21,y+1.08,z-.21,x+.21,y+1.17,z+.21,W,.03)
                    if i<N:
                        x0,x1=x+.17,x+P-.17;k.box(x0,y+.9,z-.11,x1,y+1.05,z+.11,W,0,f='fktb');k.box(x0,y+.02,z-.1,x1,y+.17,z+.1,WB,0,f='fkt');u=(x1-x0)/4
                        for j in range(4):
                            c=x0+u*(j+.5)
                            for q in(-1,1):k.box(c+q*.13-.045,y+.17,z-.06,c+q*.13+.045,y+.9,z+.06,W,0,f='fkrl')
                            for yy in(.34,.62):k.box(c-.085,y+yy,z-.045,c+.085,y+yy+.1,z+.045,WB,0,f='fkt')
                    # inner rail on the kerb: painted posts and three pipes
                    z2=sd*(HC+.14);xx=x+P/2
                    if i<N:
                        k.box(xx-.075,y,z2-.075,xx+.075,y+.36,z2+.075,BK,0,f='fkrl');k.box(xx-.075,y+.36,z2-.075,xx+.075,y+.68,z2+.075,WP,0,f='fkrl');k.box(xx-.075,y+.68,z2-.075,xx+.075,y+1.0,z2+.075,BK,0,f='fkrlt')
                for yy in(.24,.56,.88):k.tube([(a*P,ZD+.25+yy,sd*(HC+.14)),(b*P,ZD+.25+yy,sd*(HC+.14))],.034,{**PIPE,'na':1},6,False)
                # kerb stones on the road side, black and white
                n=int((b-a)*P/1.2);l=(b-a)*P/n
                for i in range(n):x=a*P+i*l;k.quad((x+l,ZD+.01,sd*HC-sd*.012),(x,ZD+.01,sd*HC-sd*.012),(x,ZD+.25,sd*HC-sd*.012),(x+l,ZD+.25,sd*HC-sd*.012),(BK if i%2 else WP)) if sd>0 else k.quad((x,ZD+.01,-HC+.012),(x+l,ZD+.01,-HC+.012),(x+l,ZD+.25,-HC+.012),(x,ZD+.25,-HC+.012),(BK if i%2 else WP))
                # joints of the footway slabs and holes where a slab is broken
                with k.level(2):
                    for i in range(int(a*P/1.5),int(b*P/1.5)):
                        x=i*1.5;k.box(x-.012,ZD+.25,sd*4.75-.68,x+.012,ZD+.256,sd*4.75+.68,BLACK,f='t')
                        if k.R()<.10:k.box(x+.3,ZD+.25,sd*4.75-.12,x+.52,ZD+.258,sd*4.75+.12,M(CO,0x3b3833,1),f='t')
                        if k.R()<.25:leaves(k,x+k.R(0,1),ZD+.36,sd*(HW-.12),.16,'g_grass',2)
            # flat stand-in of the outer railing for far away
            k.cur=('card'+'ns'[sd>0],3);n=N//2;z=sd*(HW+.1);m={**M(AT,(240,238,230),.8,0,0,'balu'),'na':1}
            for i in range(N):x=i*P;k.quad((x-.17,ZD+.22,z),(x+P-.17,ZD+.22,z),(x+P-.17,ZD+1.4,z),(x-.17,ZD+1.4,z),m,two=True)
            for i in range(24):x=i*L/24;k.quad((x,ZD+.75,sd*(HC+.14)),(x+L/24,ZD+.75,sd*(HC+.14)),(x+L/24,ZD+.81,sd*(HC+.14)),(x,ZD+.81,sd*(HC+.14)),PIPE,two=True)
            k.solid([(0,sd*(HW-.05)),(L,sd*(HW-.05)),(L,sd*(HW+.25)),(0,sd*(HW+.25))],ZD+.2,1.2);k.solid([(0,sd*(HC+.07)),(L,sd*(HC+.07)),(L,sd*(HC+.21)),(0,sd*(HC+.21))],ZD+.2,1.0)
        # lamps on the north footway
        k.cur=('lamps',0);x=9.0;i=0
        while x<L-6:
            z=-(HW-.2);y=ZD+.25;m=WP
            k.lathe([(.16,0),(.16,.06),(.085,.08),(.082,1.5)],BLUE,8,x,z) if 0 else None
            with k.at(x,y,z):
                k.lathe([(.17,0),(.17,.05),(.09,.08),(.088,1.5)],BLUE,8)
                for a in range(4):k.lathe([(.088-.002*a,1.5+a*.3),(.086-.002*a,1.8+a*.3)],WP if a%2==0 else BLUE,8)
                k.lathe([(.08,2.7),(.055,7.6)],WP,8);k.tube([(0,7.1,0),(0,7.55,.35),(0,7.75,1.3)],.035,WP,6,False);k.box(-.13,7.62,1.15,.13,7.76,1.75,M(PL,0x54595e,.5,.4),.02);k.quad((-.1,7.615,1.7),(-.1,7.615,1.2),(.1,7.615,1.2),(.1,7.615,1.7),M(PL,0xfff0cc,.3,0,1))
                with k.at(0,7.75,0,0,-.35):k.box(-.55,0,-.4,.55,.045,.4,M(PL,0x17233f,.18,.3),.01);
                k.box(-.36,3.3,.10,.36,4.3,.15,M(PL,0xdfe0dc,.5),f='fkrltb');k.quad((-.33,3.33,.156),(.33,3.33,.156),(.33,4.27,.156),(-.33,4.27,.156),P_('lamp%d'%(i%2),.15));k.quad((.33,3.33,.094),(-.33,3.33,.094),(-.33,4.27,.094),(.33,4.27,.094),P_('lamp%d'%((i+1)%2),.15))
                for yy in(3.35,4.2):k.tube([(0,yy,0),(0,yy,.12)],.018,RUST,4)
            x+=35.7;i+=1
        # prayer flags tied from lamp to lamp over the footway, only on the middle part
        k.cur=('flags',1)
        for a,b in((44.7,80.4),(80.4,116.1),(116.1,151.8)):flagstring(k,(a,ZD+5.4,-(HW-.2)),(b,ZD+5.4,-(HW-.2)),1.5,20,'flags',.36)
        # the name at both ends: a board bolted to the outer face of the end block and reaching away from the footway. Nothing stands on the footway
        k.cur=('boards',0)
        for x,yaw,sd in((-.55,-math.pi/2,-1),(L+.55,math.pi/2,1)):
            with k.at(x,ZD,sd*(HW+.74),yaw):
                k.box(-.6,1.02,.0,.6,1.77,.05,M(PL,0xdedacb,.7),.01);k.quad((-.58,1.04,.054),(.58,1.04,.054),(.58,1.75,.054),(-.58,1.75,.054),P_('pul',.1))
                for q in(-.42,.42):k.quad((q+.05,1.04,-.004),(q-.05,1.04,-.004),(q-.05,1.75,-.004),(q+.05,1.75,-.004),RUST)
        # end blocks
        for x in(-.55,L+.1):
            for sd in(-1,1):k.box(x,ZD,sd*(HW+.1)-.32,x+.45,ZD+1.75,sd*(HW+.1)+.32,W,.04,f='fkrlt');k.box(x-.06,ZD+1.75,sd*(HW+.1)-.38,x+.51,ZD+1.9,sd*(HW+.1)+.38,WB,.04)
    # where the road of the map meets the deck: its end is cut at a slant, which left a slit 18 cm deep. Tarmac a finger's breadth below both fills it, with a dark joint; the footways come down 7 cm on a short ramp
        k.cur=('joint',0);TAR=M(AS,0x57575a,.95)
        for x0,d in((0,-1),(L,1)):
            q=lambda a,b,z0,z1,ya,yb,m:k.quad(*((lambda P:P if d>0 else P[::-1])([(x0+d*a,ya,z1),(x0+d*b,yb,z1),(x0+d*b,yb,z0),(x0+d*a,ya,z0)])),m)
            q(-.6,1.6,-HC,HC,ZD-.022,ZD-.03,TAR);q(-.05,.03,-HC,HC,ZD-.004,ZD-.004,BLACK)
            for z0,z1 in((-HW-.3,-HC),(HC,HW+.3)):
                q(-.04,1.9,z0,z1,ZD+.246,ZD+.165,CON);z=z0 if z0>0 else z1;s=1 if z0>0 else -1   # the side towards the road
                P=[(x0-d*.04,ZD-.05,z),(x0+d*1.9,ZD-.05,z),(x0+d*1.9,ZD+.165,z),(x0-d*.04,ZD+.246,z)];k.quad(*(P if s*d<0 else P[::-1]),CON)
    # approach rails: thick black and white posts with two pipes
    k.cur=('approach',1)
    for (cx,cz),d in((A0,-1),(A1,1)):
        u=(A1-A0)/L*d;n=np.array([-u[1],u[0]])
        for sd in(-1,1):
            pr=None
            for i in range(9):
                p=np.array([cx,cz])+u*(1.4+i*2.4)+n*sd*(5.6+min(i*.05,.3));y=k.g(p[0],p[1])
                if y<ZD-1.6:break
                with k.at(p[0],y,p[1],TH):
                    for q in range(4):k.box(-.13,q*.25-.02*(q==0),-.13,.13,(q+1)*.25,.13,WP if q%2 else BK,.0 if q<3 else .02,f='fkrlt' if q==3 else 'fkrl')
                if pr is not None:
                    for h in(.42,.82):k.tube([(pr[0],pr[1]+h,pr[2]),(p[0],y+h,p[1])],.045,PIPE,6,False)
                    k.walls.append([round(min(y,pr[1]),2),1.05,[round(float(v),2) for v in(pr[0]-.1*n[0],pr[2]-.1*n[1],p[0]-.1*n[0],p[1]-.1*n[1],p[0]+.1*n[0],p[1]+.1*n[1],pr[0]+.1*n[0],pr[2]+.1*n[1])]])
                pr=(p[0],y,p[1])
    # the washing place on the gravel: flat stones, clothes drying, tubs, soap
    k.cur=('wash',1);ST=M(CO,0x8b8a84,.85);low=lambda x,z:k.g(x,z,True)
    for i in range(7):
        x,z=-288.8+k.R(-.5,.6),-228+i*2.0;y=low(x,z);r=k.R(.38,.6);q=k.rng.uniform(.8,1.2,9);R2=lambda t:r*q[int(t/6.2832*9)%9]
        with k.at(x,y-.06,z,k.R(0,6)):k.prism([(math.sin(t)*R2(t)*1.35,math.cos(t)*R2(t)) for t in np.linspace(0,6.2832,9,endpoint=False)],0,.24,ST);
        if i%2:
            with k.at(x+1.0,y,z+.2):k.lathe([(.2,0),(.27,.02),(.31,.2),(.32,.21),(.29,.2),(.26,.06),(0,.05)],M(PL,[0x2a7fc2,0xc22c5e,0x2f9a55][i//2%3],.4),14);k.lathe([(.27,.1),(.18,.2),(0,.24)],M(PL,[0xd9c6a2,0x3f5fa8,0xb83a3a][i//2%3],.95),9)
    for x,z,yaw,p,a,b,c in((-287.9,-226,-1.7,'wash',0xa85a62,0x4c6a86,0xc9a868),(-288.0,-222,-1.4,'wash',0x5f8a74,0x7a4c66,0xb0604f),(-287.2,-218.6,-1.2,'wring',0xc7b48c,0x94474d,0x6d90a8)):woman(k,x,low(x,z),z,yaw,p,a,b,c)
    C=['cloth2','dhaka','fabric','cloth5','cloth1','fabric','cloth0','cloth2','cloth5']
    for i in range(9):
        x,z=-284.8+(i%3)*1.9+k.R(-.2,.2),-226+(i//3)*3.1+k.R(-.3,.3);a=k.R(-.5,.5);y=low(x,z);w,h=(.62,1.9) if C[i].startswith('cloth') else(1.25,1.7)
        with k.at(x,0,z,a):
            p=lambda u,v:(u,max(y,low(x+u,z+v))+.05+k.R(0,.04),v);k.quad(p(-w/2,h/2),p(w/2,h/2),p(w/2,-h/2),p(-w/2,-h/2),{**P_(C[i],0,.95),'na':1})
    for (ax,az),(bx,bz) in (((-282.6,-216.5),(-277.1,-217.2)),):   # a rope between two poles
        ya,yb=low(ax,az),low(bx,bz);k.tube([(ax,ya-.2,az),(ax,ya+1.9,az)],.035,WOOD,6);k.tube([(bx,yb-.2,bz),(bx,yb+1.9,bz)],.035,WOOD,6);wire(k,(ax,ya+1.85,az),(bx,yb+1.85,bz),.18,.008)
        for i,c in enumerate(('cloth0','cloth2','cloth3','cloth1','cloth5','cloth7')):
            t=(i+.6)/6.4;x,z=ax+(bx-ax)*t,az+(bz-az)*t;y=ya+(yb-ya)*t+1.85-.72*t*(1-t);k.quad((x-.24,y-1.35,z+.05),(x+.24,y-1.35,z),(x+.24,y,z),(x-.24,y,z),{**P_(c,.05,.9),'na':1},two=True)
