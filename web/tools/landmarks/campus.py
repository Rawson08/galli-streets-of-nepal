"""Butwal Multiple Campus as Street View shows it from the highway and from the lane in the north (May 2024, docs/streetview_butwal.json): the peach gate with a red tile roof and royal palms beside it, the little bank counter,
two dark red notice cloths, the low brick wall with concrete posts and rusty rails, a grass strip and a black and white kerb; inside a wide lawn under big mango trees, a low blue house, and the long pink blocks of three
storeys with dark red frames. The corridors to the yard are from the project's notes of an owner photo of 2022 (map_data/landmarks.json: bmc). A Greater Nepal mural stands on the inner side of the wall (owner's wish)."""
from parts import *
from hat import ground
CENTRE=(418,-1010)
P=lambda c,r=.8,**q:M(PL,c,r,**q)
PK=P(0xd9a99c,.88);DR=P(0x8f2f33,.8);PCH=P(0xeab183,.85);TIL=P(0x9c3530,.75);WOOD=P(0x3e2a26,.75);OLD=M(CO,0x8f877a,.95);OLD2=M(CO,0xb0a898,.95);BRK=M(BR,0xa8694c,.95);IRON=P(0x6a3028,.7,metal=.3);CREAM=P(0xe6dcc6,.85);SKY=P(0x9cc6dc,.85)
def fr(k,A,B):
    A,B=np.array(A,float),np.array(B,float);t=B-A;L=np.linalg.norm(t);return L,math.atan2(-t[1],t[0])
def block(k,name,x0,x1,z0,z1,n=3,cor=None,H=3.45):
    """pink block; cor = the side with open corridors: 's' south, 'w' west"""
    k.cur=(name,0);y=max(k.g(x,z) for x in(x0,x1) for z in(z0,z1))+.35;w,d=x1-x0,z1-z0;T=n*H
    with k.at(x0,y,z1,0):
        if cor=='s':k.solid([(0,-2.2),(w,-2.2),(w,-d),(0,-d)],y-1.5,T+1.6);k.box(0,-1,-2.2,w,0,0,OLD2,f='frlt');k.solid([(0,0),(w,0),(w,-2.2),(0,-2.2)],y-1,1);k.box(0,-1,0,w,-.18,.4,OLD,f='frlt')
        elif cor=='w':k.solid([(2.2,0),(w,0),(w,-d),(2.2,-d)],y-1.5,T+1.6);k.box(0,-1,-d,2.2,0,0,OLD2,f='fkrlt');k.solid([(0,0),(2.2,0),(2.2,-d),(0,-d)],y-1,1);k.box(-.4,-1,-d,0,-.18,0,OLD,f='fklt')
        else:put(k,w,d,T)
        for yw,x,z,W,side in((0,0,0,w,'s'),(math.pi/2,w,0,d,'e'),(-math.pi/2,0,-d,d,'w'),(math.pi,w,-d,w,'n')):
            with k.at(x,0,z,yw):
                m=max(1,round(W/3.8));b=W/m
                if side==cor:
                    k.cur=(name+'c',0)
                    f=Face(k,W,CREAM,-2.2)
                    for q in range(n):
                        for i in range(m):
                            a=i*b;yy=q*H
                            if i%2==0:f.h.append((a+.5,a+1.6,yy,yy+2.25));k.quad((a+.5,yy,-2.3),(a+1.6,yy,-2.3),(a+1.6,yy+2.25,-2.3),(a+.5,yy+2.25,-2.3),WOOD)
                            f.h.append((a+1.95,a+b-.35,yy+.95,yy+2.3));k.quad((a+1.95,yy+.95,-2.3),(a+b-.35,yy+.95,-2.3),(a+b-.35,yy+2.3,-2.3),(a+1.95,yy+2.3,-2.3),P_('m_slat',.0,.8))
                        if q:
                            k.box(0,q*H-.2,-2.2,W,q*H,.1,PK,f='frltb');k.box(0,q*H,-.06,W,q*H+.95,.06,CREAM,f='fkt');k.box(0,q*H-.22,.08,W,q*H+.08,.14,DR,f='ftb')
                    f.done(-.5,T)
                    for i in range(m+1):x_=min(W-.4,max(0,i*b-.2));k.box(x_,-.4,-.25,x_+.4,T,.16,DR if i%1==0 else PK,f='fkrl');k.solidbox(x_,-.25,x_+.4,.16,T) if i%2==0 else None
                    k.quad((0,T-.02,-2.2),(W,T-.02,-2.2),(W,T-.02,.1),(0,T-.02,.1),CREAM)
                    k.cur=(name,0)
                else:
                    f=Face(k,W,PK)
                    for q in range(n):
                        for i in range(m):
                            a=i*b;yy=q*H+1.0;ww=min(2.3,b-1.1);c=a+(b-ww)/2
                            f.h.append((c,c+ww,yy,yy+1.6));k.reveal(c,c+ww,yy,yy+1.6,.14,PK);k.quad((c,yy,-.12),(c+ww,yy,-.12),(c+ww,yy+1.6,-.12),(c,yy+1.6,-.12),P_('m_slat',.0,.8))
                            for u in(c-.24,c+ww+.06):k.box(u,yy-.3 if q else yy-.1,0,u+.18,yy+1.95,.09,DR,f='frltb')
                            k.box(c-.24,yy-.24,0,c+ww+.24,yy-.06,.12,DR,f='frltb');k.box(c-.35,yy+1.75,0,c+ww+.35,yy+1.86,.5,OLD,f='frltb')
                        if q:k.box(-.05,q*H-.1,-.02,W+.05,q*H+.12,.16,DR,f='frltb')
                    for i in range(m+1):
                        for o in(-.3,.12):x_=min(W-.2,max(0,i*b+o));k.box(x_,H,0,x_+.18,T,.1,DR,f='frl')
                    f.done(-1,T)
        k.box(-.35,T,-d-.35,w+.35,T+.16,.45,OLD2,f='fkrltb');k.box(-.1,T+.16,-d-.1,w+.1,T+.75,.1,PK,f='fkrl');k.quad((0,T+.17,0),(w,T+.17,0),(w,T+.17,-d),(0,T+.17,-d),OLD2)
        for x_,c in((w*.25,0x1c1d20),(w*.8,0x1c1d20)):tank(k,x_,-d*.55,T+.17,c)
def edge(z):return float(np.interp(z,[-1072,-1054,-1036,-1018,-1000,-982,-964,-946,-928],[341.6,346.6,351.6,356.6,361.6,366.6,371.6,376.6,381.6]))
def wall(k,A,B,H=.95,post=2.0,gap=None):
    """low brick wall with plastered foot, concrete posts and rusty rails"""
    L,yw=fr(k,A,B);n=max(1,round(L/3.2));A,B=np.array(A,float),np.array(B,float)
    for i in range(n):
        p,q=A+(B-A)*i/n,A+(B-A)*(i+1)/n;y=min(k.g(*p),k.g(*q))
        with k.at(p[0],y,p[1],yw):
            l=L/n;k.box(0,-.5,-.12,l,H,.12,BRK,f='fkt',top=OLD2);k.box(-.14,-.4,-.14,.14,post,.14,OLD2,f='fkrlt')
            for h in(1.2,1.5,1.8):k.box(.14,h,-.02,l-.14,h+.045,.02,IRON,f='fkt')
            with k.level(1):[k.box(.14+j*(l-.28)/9,H,-.012,.17+j*(l-.28)/9,1.86,.012,IRON,f='fk') for j in range(1,9)]
            k.solidbox(0,-.13,l,.13,2.0)
def front(k):
    k.cur=('front',0);GZ=-944.6   # on the lane of the map: the pictures of Street View lie some 10-14 m too far north here (the pale blue house shows it)
    X=lambda z:edge(z)+13.2
    for a,b in((-1062,-1030),(-1030,-1000),(-1000,-959.2)):wall(k,(X(a),a),(X(b),b))
    wall(k,(X(GZ+4.4),GZ+4.4),(X(GZ+12),GZ+12))
    # kerb black and white, worn pavement, open drain with slabs in the grass strip
    for zs in(np.linspace(-1068,GZ-4.6,25),np.linspace(GZ+4.6,-928,4)):kerb(k,[(edge(z)+.4,z) for z in zs],P(0xd9d5ca,.85),P(0x3a3a3b,.85),.2,.2,.8,None,False,0)   # open at the way in
    ground(k,[(z,edge(z)+.6,edge(z)+4.6) for z in(-1068,-1000,-928)],M(AS,0xb3a999,.95),.09,2.6)
    for a,b in((-1062,-1020),(-1020,-978)):
        for s in(8.9,9.7):
            n=8;[k.box(0,0,0,0,0,0,OLD) if False else k.quad(*[(edge(z)+s+o,k.g(edge(z)+s,z)+.13,z) for z,o in((a+(b-a)*(i+1)/n,-.1),(a+(b-a)*(i+1)/n,.1),(a+(b-a)*i/n,.1),(a+(b-a)*i/n,-.1))],OLD2) for i in range(n)]
    # the gate: two broad peach pillars, a beam with the name, red tile roof, iron leaves open, clear of the lane, a paved way in
    y=k.g(X(GZ),GZ);L,yw=fr(k,(X(GZ+4.4),GZ+4.4),(X(GZ-4.4),GZ-4.4))   # front looks to the highway (west): +x goes ... south to north turned round
    with k.at(X(GZ-4.4),y,GZ-4.4,yw+math.pi):
        for x in(.1,L-.95):k.box(x,-.3,-.45,x+.85,4.0,.45,PCH,.03,f='fkrlt');k.box(x-.08,-.3,-.53,x+.93,.45,.53,PCH,f='fkrlt');k.box(x-.06,3.55,-.51,x+.91,3.75,.51,TIL,f='fkrltb');k.solidbox(x,-.45,x+.85,.45,4)
        k.box(0,3.75,-.35,L,4.55,.35,PCH,f='fkrltb')
        for s in(0,math.pi):
            with k.at(L/2,0,0,s):k.quad((-L/2+.9,3.62,.4),(L/2-.9,3.62,.4),(L/2-.9,4.42,.4),(-L/2+.9,4.42,.4),P_('m_campus',.35));k.quad((-L/2-.8,4.5,1.05),(L/2+.8,4.5,1.05),(L/2+.3,5.15,0),(-L/2-.3,5.15,0),TIL);k.quad((L/2+.8,4.47,1.05),(-L/2-.8,4.47,1.05),(-L/2-.8,4.5,0),(L/2+.8,4.5,0),mul(TIL,.55))
        for x in(0,L):s=-1 if x==0 else 1;v=[(x+s*.8,4.5,1.05*s),(x+s*.8,4.5,-1.05*s),(x+s*.3,5.15,0)];k.tri(*v,TIL)
        for x,a in((.95,1.3),(L-.95,math.pi-1.3)):   # leaves of the gate
            with k.at(x,0,0,a):k.quad((0,.1,0),(3.0,.1,0),(3.0,2.2,0),(0,2.2,0),{**M(AT,(190,110,90),.7,.3,0,'irongate'),'na':1},two=True)
        with k.level(1):[k.box(x+.2,1.4,.46,x+.6,1.9,.47,P(0xe9e6dc,.7),f='f') for x in(.1,L-.95)]
    ground(k,[(GZ-3.4,edge(GZ)+.6,X(GZ)+30),(GZ+3.4,edge(GZ)+1,X(GZ)+30)],M(PV,0xb9ab99,.95),.07,1.6)
    # bank counter: small peach house, red hip roof, board over two shutters and a glass door, west front
    k.cur=('bank',0);z1=-952.2;L=6.6;x=X(z1-3)+.2;y=k.g(x,z1-3)+.25
    with k.at(x,y,z1-L,-math.pi/2):
        put(k,L,5,3.2);f=Face(k,L,PCH);f.shop(1.9,4.2,None,2.4,y=.03);f.h.append((.35,1.4,.03,2.3));k.quad((.35,.03,-.06),(1.4,.03,-.06),(1.4,2.3,-.06),(.35,2.3,-.06),P_('win2',.5,.2));f.done(-.8,3.0);f.board(.2,2.5,L-.4,.8,'m_bank',.25,.4)
        for yw,xx,z,W in((math.pi/2,L,0,5),(-math.pi/2,0,-5,5),(math.pi,L,-5,L)):
            with k.at(xx,0,z,yw):f=Face(k,W,PCH);f.win(W/2-.6,1,1.2,1.2);f.done(-.8,3.0)
        e=.8;A=[(-e,2.95,e),(L+e,2.95,e),(L+e,2.95,-5-e),(-e,2.95,-5-e)];C=(L/2,4.7,-2.5)
        for i in range(4):k.tri(A[i],A[(i+1)%4],C,TIL);
        k.quad(A[3],A[2],A[1],A[0],mul(TIL,.5))
    # two blue boards on posts right behind the wall, south of the gate (Street View, May 2024)
    k.cur=('front',0)
    for z,c,W in((-938.6,'m_campus2',2.4),(-934.6,'m_union',2.7)):
        x=X(z)+.7;y=k.g(x,z)
        with k.at(x,y,z,-math.pi/2):h=W/2;k.quad((-h,1.95,0),(h,1.95,0),(h,3.45,0),(-h,3.45,0),P_(c,.05,.6));k.quad((h,1.95,-.03),(-h,1.95,-.03),(-h,3.45,-.03),(h,3.45,-.03),P(0x6f7f8c,.7));[k.box(q-.04,-.3,-.09,q+.04,3.5,-.03,IRON,f='fkrl') for q in(-h+.2,h-.2)]
    # two dark red cloths with announcements on iron posts behind the wall
    k.cur=('front',0)
    for z,c in((-963.2,'m_notice0'),(-968.8,'m_notice1')):
        x=X(z)+.9;y=k.g(x,z)
        with k.at(x,y,z,-math.pi/2):k.quad((-2.1,1.7,.0),(2.1,1.7,.0),(2.1,3.5,.0),(-2.1,3.5,.0),P_(c,.05,.8));k.quad((2.1,1.7,-.02),(-2.1,1.7,-.02),(-2.1,3.5,-.02),(2.1,3.5,-.02),P(0x6d1c22,.9));[k.box(q-.04,-.3,-.06,q+.04,3.6,-.02,IRON,f='fkrl') for q in(-2.1,0,2.1)]
def low(k):
    """the pale blue house and the red one near the gate"""
    for nm,x0,x1,z0,z1,m,h in(('blue',394,406,-967,-958.6,SKY,3.2),('red',411,431,-962,-955,BRK,6.6)):
        k.cur=(nm,0);y=max(k.g(x,z) for x in(x0,x1) for z in(z0,z1))+.25;w,d=x1-x0,z1-z0
        with k.at(x0,y,z1,0):
            put(k,w,d,h)
            for yw,x,z,W in((0,0,0,w),(math.pi/2,w,0,d),(-math.pi/2,0,-d,d),(math.pi,w,-d,w)):
                with k.at(x,0,z,yw):
                    f=Face(k,W,m);n=int(W//3.2)
                    for q in range(1 if h<4 else 2):
                        for i in range(n):f.win(.9+i*(W-1)/n,q*3.3+1,1.3,1.35,fr=P(0xf0efe8,.6)) if (i+q)%4 else (f.h.append((.9+i*(W-1)/n,2.0+i*(W-1)/n,q*3.3,q*3.3+2.2)),k.quad((.9+i*(W-1)/n,q*3.3,-.08),(2.0+i*(W-1)/n,q*3.3,-.08),(2.0+i*(W-1)/n,q*3.3+2.2,-.08),(.9+i*(W-1)/n,q*3.3+2.2,-.08),WOOD))
                    f.done(-1,h)
            RT=M(CI,0xa8483a,.75,.05);e=.7
            for s in(0,1):
                z=e if s==0 else -d-e;v=[(-e,h-.1,z),(w+e,h-.1,z),(w+e,h+1.3,-d/2),(-e,h+1.3,-d/2)];k.quad(*(v if s==0 else [v[1],v[0],v[3],v[2]]),RT,two=True)
            for x in(0,w):v=[(x,h-.05,0),(x,h-.05,-d),(x,h+1.2,-d/2)];k.tri(*(v if x else v[::-1]),m)
def north(k):
    """mossy wall with barbed wire along the lane, seen in Street View"""
    k.cur=('north',0);MO=M(CO,0x6f685a,.98);A,B=(372,-1065.6),(466,-1066.4);L,yw=fr(k,A,B);n=24
    for i in range(n):
        x=A[0]+(B[0]-A[0])*i/n;z=A[1]+(B[1]-A[1])*i/n;y=min(k.g(x,z),k.g(x+L/n,z))
        if 404<x<409:continue
        with k.at(x,y,z,yw):
            l=L/n;k.box(0,-.5,-.12,l,1.75+.05*(i%3),.12,MO,f='fkrlt');k.solidbox(0,-.13,l,.13,1.8)
            with k.level(1):
                k.box(.1,1.7,-.05,.2,2.0,.05,OLD2,f='fkrl');k.quad((.1,1.95,.05),(.2,1.95,.05),(.2,2.55,-.4),(.1,2.55,-.4),OLD2,two=True)
                for h,o in((2.05,0),(2.25,-.15),(2.45,-.3)):k.tube([(0,h,o),(l/2,h-.04,o),(l,h,o)],.008,P(0x5a4438,.8,metal=.4),3,False)
def yard(k):
    k.cur=('yard',0)
    # slabs before the long block, benches, a flag, the mural on its own wall
    ground(k,[(-1046.4,396,441),(-1043.8,396,441)],M(PV,0xb3a696,.95),.07,1.3)
    x,z=417,-1036;y=k.g(x,z)
    with k.at(x,y,z):k.box(-1.3,-.2,-1.3,1.3,.3,1.3,OLD2,f='fkrlt');k.box(-.8,.3,-.8,.8,.6,.8,PK,f='fkrlt');k.solidbox(-1.3,-1.3,1.3,1.3,.6);k.tube([(0,.6,0),(0,8.6,0)],.05,STEEL,6);k.quad((.06,6.6,0),(1.6,6.6,.25),(1.6,8.5,.25),(.06,8.5,0),P_('flag',.05,.9),two=True) if 'flag' in k.cells else None
    for x,z,a in((410,-1022,.4),(404,-1008,.6),(428,-1026,-1.2),(434,-1012,-1.5)):
        with k.at(x,k.g(x,z),z,a):k.box(-.9,.38,-.2,.9,.46,.2,OLD2,f='fkrltb');k.box(-.7,-.1,-.15,-.5,.38,.15,OLD2,f='fkrl');k.box(.5,-.1,-.15,.7,.38,.15,OLD2,f='fkrl');k.solidbox(-.9,-.2,.9,.2,.46)
    x,z=391,-1019;y=k.g(x,z)
    with k.at(x,y,z,math.pi/2+.1):
        k.box(-2.7,-.5,-.12,2.7,2.7,.1,CREAM,f='fkrlt',top=OLD2);k.box(-2.85,2.7,-.2,2.85,2.85,.2,OLD2,f='fkrltb');k.quad((-2.35,.3,.11),(2.35,.3,.11),(2.35,2.62,.11),(-2.35,2.62,.11),P_('m_greater',.03,.9));k.solidbox(-2.7,-.15,2.7,.15,2.8)
def build(k):
    k.hide=[(380,-1054),(454,-1057),(418,-1055),(452,-1028),(400,-963),(421,-958)]
    e=lambda z,o:edge(z)+o
    k.clear=[[e(-1068,0),-1068,e(-1068,15),-1068,e(-929,15),-929,e(-929,0),-929],[371,-1068,467,-1068,467,-1043,371,-1043],[441,-1046,468,-1046,468,-1000,441,-1000],[385,-1024,394,-1024,394,-1014,385,-1014],[374,-950,420,-950,420,-939,374,-939],[413,-1040,421,-1040,421,-1032,413,-1032]]
    block(k,'nw',395,441.5,-1061.5,-1048.5,3,'s');block(k,'ne',446.4,462,-1063.6,-1050,3);block(k,'east',448,466.4,-1048.6,-1002.4,3,'w');block(k,'west',375,394.4,-1060,-1049.4,2)
    front(k);low(k);north(k);yard(k)
