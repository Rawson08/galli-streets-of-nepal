"""The school row west of the Tinau bridge: a long school on the low ground whose upper floor meets the highway as a row of shops, with an unfinished brick storey on top; a stone faced platform with steps and a foot bridge to the road;
the grey block with the workshop and the tattoo shop, the house with the brick pattern and the red roof beside it; school court, gate and yellow wall; two flights of stairs down to the lane.
Sizes follow a hand-made model. Frame: u along the highway (6 degrees), f away from it, heights are the real ones. The heights one walks on go to src/school_ground.json."""
import json
from parts import *
CENTRE=(-588,-250)
O=(-629,-258);AN=math.radians(6);G0,F1,F2,RF,TP=11.83,14.45,17.07,20.12,22.97;PL_=16.38
UV=lambda u,f:(O[0]+u*math.cos(AN)-f*math.sin(AN),O[1]+u*math.sin(AN)+f*math.cos(AN))
YEL,YE2=M(PL,0xc9a13c,.85),M(PL,0xb98f30,.85);REDP=M(PL,0x9c2f27,.8);REDL=M(PL,0x8a2f28,.8);BRI=M(BR,0xb0573a,.95);GREY=M(CO,0x8c8a82,.92);DGR=M(CO,0x6f6e69,.92);TINR=M(CI,0x9aa3a6,.55,.4);STO=M(BB,0x9b958a,.95);REDT=M(CI,0x8e2b26,.6,.2);BLU=M(PL,0x2b5f94,.6);SLAB=M(CO,0x9d988e,.9);REDB=M(CO,0xa39c90,.9)
def steps(k,u0,u1,f0,f1,y0,y1,n,m,side=True):
    """n steps up from f0 (height y0) to f1 (height y1)"""
    for i in range(n):
        a=f0+(f1-f0)*i/n;b=f0+(f1-f0)*(i+1)/n;y=y0+(y1-y0)*(i+1)/n;lo,hi=min(a,b),max(a,b);k.box(u0,y-(y1-y0)/n-(.9 if side else .1),lo,u1,y,hi,m,f='frlt' if f1<f0 else 'krlt')
def rail(k,p,q,m,h=(.5,1.02),posts=None,r=.022,solid=True):
    """thin metal rail from p to q (u,y,f)"""
    for d in h:k.tube([(p[0],p[1]+d,p[2]),(q[0],q[1]+d,q[2])],r,m,5,False)
    L=math.dist(p,q);n=posts or max(1,round(L/2))
    for i in range(n+1):t=i/n;a=[p[j]+(q[j]-p[j])*t for j in range(3)];k.tube([(a[0],a[1]-.03,a[2]),(a[0],a[1]+h[-1],a[2])],r*1.15,m,5)
    if solid:
        d=np.array([q[0]-p[0],q[2]-p[2]]);d=d/np.linalg.norm(d)*.05;e=(-d[1],d[0]);k.solid([(p[0]+e[0],p[2]+e[1]),(q[0]+e[0],q[2]+e[1]),(q[0]-e[0],q[2]-e[1]),(p[0]-e[0],p[2]-e[1])],min(p[1],q[1])-.1,1.15)
def build(k):
    FR=lambda u,f:k.at(u,0,f,math.pi)      # a front that looks to the highway: local x runs from u to the left (west), outside = towards the road
    BK=lambda u,f:k.at(u,0,f)              # a front that looks to the court
    gy=lambda u,f:k.g(*UV(u,f))
    with k.at(O[0],0,O[1],-AN):
        # ---------------- the long school row, u 15.5 .. 63.95
        U0,U1,F0,FB=15.51,63.95,1.63,10.97;W=U1-U0;bay=W/10
        k.cur=('row',0)
        with BK(U0,FB):   # court side: two yellow floors with barred windows and red bands, the shop floor above plain
            f=Face(k,W,YEL)
            for y in(G0,F1):
                for i in range(10):
                    if i in(3,7) and y==G0:f.win(i*bay+1.6,y+.02,1.15,2.1,'win',M(PL,0x6b4a2c,.8),1,sill=False)
                    else:
                        f.win(i*bay+.75,y+.85,1.35,1.25,'win',WHITE,2,grille=True);f.win(i*bay+2.75,y+.85,1.35,1.25,'win',WHITE,2,grille=True)
            for i in range(0,10,2):f.win(i*bay+1.7,F2+1.0,1.3,1.1,'win',WHITE,2)
            f.done(G0-.4,RF)
            for y in(F1-.3,F2-.3):k.box(0,y,0,W,y+.22,.05,REDL,f='ftb')
        for u,s in((U0,-1),(U1,1)):   # gable ends
            with k.at(u,0,FB if s>0 else F0,s*math.pi/2):k.wall(FB-F0,G0-.4 if s>0 else F2,RF,[],YEL)
        with FR(U1,F0+.17):   # highway side: ten shops behind yellow posts
            f=Face(k,W,YE2)
            pics=[(0,None),(8,'n_shoes'),None,(1,'n_cloth'),(1,'n_silai'),None,(0,'n_khusi'),(5,'n_comp'),None,(11,'n_lunch')]
            for i,p in enumerate(pics):
                x=i*bay+.22;w=bay-.44
                if p:f.shop(x,w,p[0],2.42,dep=2.2,y=F2+.03);
                else:f.shop(x,w,None,2.42,y=F2+.03)
                if p and p[1]:f.board(x,F2+2.5,w,.62,p[1],.1,.35)
                else:k.box(x,F2+2.5,0,x+w,F2+2.98,.07,(REDL,WHITE)[i%2],f='fltrb')
            f.done(F2-.4,RF)
            k.quad((0,G0-.4,0),(W,G0-.4,0),(W,F2-.4,0),(0,F2-.4,0),GREY)
            k.box(0,F2-.16,0,W,F2,1.2,SLAB,f='frlt')          # walk in front of the shops
            # tin roof over the walk
            k.quad((0,19.72,1.75),(W,19.72,1.75),(W,19.95,-.02),(0,19.95,-.02),TINR,two=True);k.box(0,19.64,1.7,W,19.72,1.76,RUST,f='fbk')
            with k.level(1):
                for i in range(11):x=min(W-.05,max(.05,i*bay));k.tube([(x,19.66,1.7),(x,19.2,.02)],.02,RUST,4,False)
        # unfinished storey: concrete posts and beams, brick between them, openings one sees the sky through, tin over both ends
        def brick(u0,u1,f_,y0,y1,n,back):
            w=(u1-u0)/n;H=[(i*w+w*.24,i*w+w*.80,y0+.42,y0+1.98) for i in range(n)]
            for s in(0,1):
                with (BK(u0,f_+(.12)) if s else FR(u1,f_-.12)):k.wall(u1-u0,y0,y1,H if s else [(u1-u0-b,u1-u0-a,c,d) for a,b,c,d in H][::-1],BRI);
            with BK(u0,f_+.12):
                for a,b,c,d in H:k.reveal(a,b,c,d,.24,mul(BRI,.85))
        for f_ in(F0+.13,FB-.13):
            brick(U0,U1,f_,RF,TP-.12,12,f_>5);k.box(U0,TP-.14,f_-.16,U1,TP+.1,f_+.16,SLAB,f='fktb')
            for i in range(13):u=U0+.16+i*(W-.32)/12;k.box(u-.16,RF,f_-.17,u+.16,TP+.1,f_+.17,SLAB,f='fkrl')
            with k.level(1):
                for i in range(13):
                    u=U0+.16+i*(W-.32)/12
                    for d in(-.08,.08):k.tube([(u+d,TP,f_-d),(u+d*1.3,TP+.55+.25*((i*7)%3)/2,f_-d)],.012,RUST,3,False)
        for u in(U0+.1,U1-.1):
            with k.at(u,0,FB,math.pi/2):
                k.quad((0,RF,0),(FB-F0,RF,0),(FB-F0,TP,0),(0,TP,0),BRI,two=True)
        k.quad((U0,RF,FB),(U1,RF,FB),(U1,RF,F0),(U0,RF,F0),SLAB)
        for a,b in((U0,28.1),(51.9,U1)):
            for s in(0,1):k.quad((a-.1,TP+.35-s*.0,6.3),(b+.1,TP+.35,6.3),(b+.1,TP+.12,(F0-.2,FB+.2)[s]),(a-.1,TP+.12,(F0-.2,FB+.2)[s]),TINR,two=True)
        k.solid([(U0,F0+.17),(U1,F0+.17),(U1,FB),(U0,FB)],G0-.6,TP-G0+.6)
        # ---------------- the west end, its front bends back from the road
        k.cur=('west',0);A,B=(.83,2.95),(15.5,1.62);ln=math.dist(A,B);an=math.atan2(B[1]-A[1],B[0]-A[0]);C_,D_=(15.5,10.97),(.22,10.97)
        with k.at(B[0],0,B[1],math.pi-an):
            f=Face(k,ln,YEL)
            for i in range(3):
                x=.65+i*4.95
                for y in(G0,F1):f.win(x,y+.85,3.2,1.3,'win',WHITE,3,grille=True)
            f.done(G0-.5,F2)
            f=Face(k,ln,REDP)
            for i in range(3):
                x=.55+i*4.95;f.shop(x,3.3,(None,0,None)[i],2.5,dep=2.0,y=F2+.05)
            f.done(F2,RF);w=ln/3;H=[(i*w+w*.25,i*w+w*.78,RF+.5,RF+2.1) for i in range(3)];k.wall(ln,RF,TP-.1,H,BRI)
            for h in H:k.reveal(*h,.24,mul(BRI,.85))
            k.box(0,TP-.14,-.2,ln,TP+.05,.06,SLAB,f='ftb')
        with BK(D_[0],D_[1]):
            f=Face(k,C_[0]-D_[0],YEL)
            for i in range(3):
                for y in(G0,F1):f.win(.95+i*5.05,y+.85,3.2,1.3,'win',WHITE,3,grille=True)
            f.done(G0-.4,RF);w=(C_[0]-D_[0])/3;H=[(i*w+w*.25,i*w+w*.78,RF+.5,RF+2.1) for i in range(3)];k.wall(C_[0]-D_[0],RF,TP-.1,H,BRI)
            for h in H:k.reveal(*h,.24,mul(BRI,.85))
        L_=math.dist(A,D_)
        with k.at(A[0],0,A[1],-math.atan2(D_[1]-A[1],D_[0]-A[0])):   # west gable
            f=Face(k,L_,YEL)
            for i in range(3):
                for y in(G0,F1):f.win(.5+i*2.6,y+.85,1.6,1.3,'win',WHITE,2,grille=True)
            f.done(G0-.5,RF);H=[(i*2.6+.7,i*2.6+2.0,RF+.5,RF+2.1) for i in range(3)];k.wall(L_,RF,TP-.1,H,BRI)
            for h in H:k.reveal(*h,.24,mul(BRI,.85))
        k.prism([A,B,C_,D_],TP-.14,TP+.03,SLAB,bottom=True,sides=False);k.prism([A,B,C_,D_],RF,RF+.02,SLAB,sides=False);k.solid([A,B,C_,D_],G0-.6,TP-G0+.6)
        # ---------------- stone faced platform before the shops, small bridges to the west end, foot bridge to the road
        k.cur=('front',0);P0,P1,PF=.7,63.95,-4.03;B0,B1,BF=45.4,47.8,-20.86
        poly=[(P0,F0+.3),(P0,PF),(B0,PF),(B0,BF),(B1,BF),(B1,PF),(P1,PF),(P1,F0+.3)]
        lo=lambda x,z:gy(x,z)-.7
        def face(a,b,m=STO):   # stone from the ground up to the slab, cut so that it follows the slope
            n=max(1,round(math.dist(a,b)/2.5));Q=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
            for p,q in zip(Q,Q[1:]):k.quad((p[0],lo(*p),p[1]),(q[0],lo(*q),q[1]),(q[0],PL_-.07,q[1]),(p[0],PL_-.07,p[1]),m,two=True)
        def hold(a,b):   # nobody walks up the stone: walls along its foot, as wide as the felt height rises. Their top stays under the slab: who steps or jumps off from above is over them and comes out in front
            L=math.dist(a,b);d=((b[0]-a[0])/L,(b[1]-a[1])/L);o=(d[1],-d[0]);n=max(1,round(L/2.5));at=lambda t,q:(a[0]+d[0]*t+o[0]*q,a[1]+d[1]*t+o[1]*q)
            for i in range(n):
                t0,t1=L*i/n-(.7 if i==0 else 0),L*(i+1)/n+(.7 if i==n-1 else 0);k.solid([at(t0,0),at(t1,0),at(t1,.75),at(t0,.75)],11.5,PL_-.06-11.5)   # where the ground is less than half a metre lower one steps over it
        for a,b in zip(poly[:-1],poly[1:]):face(a,b);hold(a,b)
        k.prism(poly,PL_-.09,PL_,SLAB)
        with k.level(1):   # black and yellow lip along the edge
            for i in range(26):
                x=P0+i*2.44
                if B0-2.5<x<B1 or x+1.2>P1:continue
                k.quad((x,PL_-.085,PF-.004),(x,PL_+.003,PF-.004),(x+1.2,PL_+.003,PF-.004),(x+1.2,PL_-.085,PF-.004),M(PL,0xe0b21c,.7),two=True)
        for i in range(10):   # steps up to every shop
            u=U0+i*bay+1.47
            steps(k,u,u+1.9,-1.05,F0+.17-1.2,PL_,F2-.02,4,SLAB)
        ST=M(PL,0x6f767b,.45,.7)
        for i in range(0,10,1):
            u=U0+i*bay+1.47
            with k.level(1):
                for x in(u-.06,u+1.96):rail(k,(x,PL_,-1.05),(x,F2,.45),ST,(.95,),1,solid=False)
        for u in(2.1,7.1,12.1):k.box(u,F2-.12,F0-1.0,u+1.9,F2,3.3-(u-2)*.09,SLAB,f='fkrltb');steps(k,u,u+1.9,-.9,F0-1.0,PL_,F2-.12+.1,4,SLAB)
        rail(k,(P0+.05,PL_,PF+.05),(P0+.05,PL_,F0),RUST);rail(k,(P1-.05,PL_,PF+.05),(P1-.05,PL_,F0-1.4),RUST)
        # ---------------- grey block with workshop and tattoo shop
        k.cur=('grey',0);E0,E1,Z0,Z1=64.49,73.1,-18.57,10.93;W=E1-E0
        with FR(E1,Z0):
            f=Face(k,W,DGR)
            for y in(G0,F1):
                for x in(.8,5.1):f.win(x,y+.82,2.75,1.35,'win',RUST,3,grille=True)
            f.shop(.35,3.7,None,2.55,y=F2+.05);f.shop(4.5,3.75,13,2.32,dep=2.3,y=F2+.05);f.done(G0-.5,RF)
            k.box(.1,F2+2.4,.02,W-.1,F2+2.95,.1,BLU,f='ftbrl');k.quad((.12,F2+2.42,.105),(4.3,F2+2.42,.105),(4.3,F2+2.93,.105),(.12,F2+2.93,.105),M(PL,0x121417,.6))
            k.quad((1.2,F2+2.43,.11),(3.24,F2+2.43,.11),(3.24,F2+2.92,.11),(1.2,F2+2.92,.11),P_('u_tattoo',.35,.45));k.quad((4.3,F2+2.42,.105),(W-.12,F2+2.42,.105),(W-.12,F2+2.93,.105),(4.3,F2+2.93,.105),P_('u_work',.35,.45))
            k.box(0,PL_-.09,0,W,PL_,2.45,SLAB,f='frlt')
            for a,b in(((0,2.45),(W,2.45)),((W,2.45),(W,0)),((0,0),(0,2.45))):k.quad((a[0],14.6,a[1]),(b[0],14.6,b[1]),(b[0],PL_-.09,b[1]),(a[0],PL_-.09,a[1]),STO)
            rail(k,(W-.05,PL_,2.4),(W-2.7,PL_,2.4),RUST);rail(k,(W-.05,PL_,.05),(W-.05,PL_,2.4),RUST);rail(k,(.05,PL_,2.4),(1.6,PL_,2.4),RUST)
            k.box(.4,PL_,0,W-.1,PL_+.34,.75,SLAB,f='frlt');k.box(.4,PL_+.34,0,W-.1,F2+.03,.38,SLAB,f='frlt')
        with BK(E0,Z1):
            f=Face(k,W,GREY)
            for y in(G0,F1):
                for x in(.8,5.0):f.win(x,y+.82,2.75,1.35,'win',RUST,3,grille=True)
            f.done(G0-.4,RF)
        with k.at(E0,0,Z0,-math.pi/2):f=Face(k,Z1-Z0,GREY);f.win(3.2,F2+1.0,1.3,1.1,'win',RUST,2);f.win(8.6,F2+1.0,1.3,1.1,'win',RUST,2);f.done(G0-.5,RF)
        with k.at(E1,0,Z1,math.pi/2):
            f=Face(k,Z1-Z0,GREY)
            for x in(14.0,17.4):
                for y in(G0,F1,F2):f.win(x,y+.9,2.0,1.5,'win',WHITE,2,grille=True)
            f.done(G0-.5,RF)
            x=Z1+9.07;k.box(x,17.62,.0,x+8.7,19.02,.09,WHITE,f='ftbrl');k.quad((x,17.62,.1),(x+8.7,17.62,.1),(x+8.7,19.02,.1),(x,19.02,.1),P_('u_white',.25,.5))
        with BK(E0,Z1):
            k.quad((0,RF,0),(W,RF,0),(W,RF,Z0-Z1),(0,RF,Z0-Z1),SLAB)
            for a in((0,-.18,W,0),(0,Z0-Z1,W,Z0-Z1+.18),(0,Z0-Z1+.18,.18,-.18),(W-.18,Z0-Z1+.18,W,-.18)):k.box(a[0],RF,a[1],a[2],RF+.52,a[3],BRI,f='fkrlt')
        k.box(69.4,RF,-1.2,71.7,RF+2.2,1.0,GREY,f='fkrlt');k.box(69.2,RF+2.2,-1.4,71.9,RF+2.32,1.2,SLAB,f='fkrltb')
        k.solid([(E0,Z0),(E1,Z0),(E1,Z1),(E0,Z1)],G0-.6,RF-G0+1.1)
        # ---------------- the house with the brick pattern and the red roof
        k.cur=('pattern',0);H0,H1,Q0,Q1=73.75,87.0,-9.6,7.0;W=H1-H0;PAT=M(AT,(235,235,235),.85,0,0,'b_stone')
        def pat(w,y0,y1,holes):   # the pattern is a picture: tiles of 3 m
            X=sorted({0,w,*np.arange(0,w,3.),*[v for h in holes for v in h[:2]]});Y=sorted({y0,y1,*np.arange(y0,y1,3.),*[v for h in holes for v in h[2:4]]})
            for a,b in zip(X,X[1:]):
                for c,d in zip(Y,Y[1:]):
                    if b-a<.01 or d-c<.01 or any(h[0]<=(a+b)/2<=h[1] and h[2]<=(c+d)/2<=h[3] for h in holes):continue
                    s0=((a+.001)%3)/3;t0=((c-y0+.001)%3)/3;k.quad((a,c,0),(b,c,0),(b,d,0),(a,d,0),PAT,sub=(s0,t0,min(1,s0+(b-a)/3),min(1,t0+(d-c)/3)))
        fl=(12.3,15.4,18.5);TOP=21.55
        for fr,w,n in((FR(H1,Q0),W,4),(BK(H0,Q1),W,3),(k.at(H1,0,Q1,math.pi/2),Q1-Q0,4),(k.at(H0,0,Q0,-math.pi/2),Q1-Q0,2)):
            with fr:
                f=Face(k,w,PAT);q=w/n
                for y in fl:
                    for i in range(n):f.win(i*q+(q-2.1)/2,y+.85,2.1,1.7,'win',WHITE,2,grille=True)
                pat(w,G0-.5,TOP,f.h)
                if n==4 and w==W:
                    for y in(15.32,18.42):
                        k.box(0,y-.12,0,w,y,.75,PALE,f='frltb')
                        with k.level(1):rail(k,(.05,y,.7),(w-.05,y,.7),DARK,(.3,.6,.9),7,solid=False)
        k.box(H0-.05,TOP-.02,Q0-.05,H1+.05,TOP+.12,Q1+.05,PALE,f='fkrlt')
        for u in(H0+.3,(H0+H1)/2,H1-.3):
            for f_ in(Q0+.3,Q1-.3):k.tube([(u,TOP,f_),(u,TOP+(2.55 if abs(u-(H0+H1)/2)<1 else 1.9),f_)],.05,DARK,5)
        m=(H0+H1)/2
        for a in(H0-.8,H1+.8):
            v=[(m,TOP+2.6,Q0-.9),(m,TOP+2.6,Q1+.9),(a,TOP+1.85,Q1+.9),(a,TOP+1.85,Q0-.9)];k.quad(*(v if a>m else v[::-1]),REDT,two=True)
        k.solid([(H0,Q0),(H1,Q0),(H1,Q1),(H0,Q1)],G0-.6,TOP-G0+.6)
        # evergreen before that house
        k.cur=('tree',0);tu,tf=81.0,-11.0;ty=gy(tu,tf);k.tube([(tu,ty-.3,tf),(tu,ty+4,tf),(tu,ty+8.6,tf)],[.13,.09,.03],WOOD,6,False);GN=M(PL,0x47733f,.95)
        for i in range(12):
            y=ty+.9+i*.63;r=1.95*(1-i/13.5)
            for j in range(8):
                a=j*math.pi/4+i*.39;c,s=math.cos(a),math.sin(a);w=.16*r+.08;p=(tu+c*r,y-.32*r,tf+s*r);k.tri((tu-s*w,y+.1,tf+c*w),(tu+s*w,y+.1,tf-c*w),p,mul(GN,.8+.05*((i+j)%5)));k.tri((tu+s*w,y+.1,tf-c*w),(tu-s*w,y+.1,tf+c*w),p,mul(GN,.6))
        k.solid([(tu-.15,tf-.15),(tu+.15,tf-.15),(tu+.15,tf+.15),(tu-.15,tf+.15)],ty-.3,5)
        # ---------------- gate and wall of the school
        k.cur=('gate',0);y0=11.35;Z=32.25
        for a,b in((37.22-.7,37.22),(42.62,43.32)):k.box(a,y0,31.8,b,15.31,32.7,BRI,f='fkrl');k.solid([(a,31.8),(b,31.8),(b,32.7),(a,32.7)],y0,4)
        k.box(36.22,15.16,31.33,43.62,15.36,33.17,PALE,f='fkrltb');k.box(36.12,15.36,31.27,43.72,15.56,33.23,REDP,.03)
        for q,s in((32.7,0),(31.8,1)):
            with (BK(36.67,q) if not s else FR(43.17,q)):k.box(0,14.66,0,6.5,15.16,.05,BLU,f='ftbrl');k.quad((.1,14.7,.055),(6.4,14.7,.055),(6.4,15.12,.055),(.1,15.12,.055),P_('u_blue',.2,.5))
        for u,s in((37.24,1),(42.6,-1)):   # the leaves stand open into the court
            for h in(11.8,13.6,14.25):k.box(u-.025,h,29.85,u+.025,h+.05,32.17,BLU,f='fkrltb')
            k.box(u-.02,12.2,29.88,u+.02,13.6,32.1,BLU,f='rlfk')
            with k.level(1):
                for f_ in np.arange(29.9,32.2,.19):k.box(u-.012,13.6,f_,u+.012,14.45,f_+.024,BLU,f='rlfk')
            k.solid([(u-.05,29.85),(u+.05,29.85),(u+.05,32.0),(u-.05,32.0)],y0,2.8)
        for a,b in((14.6,36.52),(43.32,64.5)):
            k.box(a,y0,32.09,b,13.36,32.40,YEL,f='fkrl');k.box(a-.03,13.36,32.03,b+.03,13.49,32.47,PALE,f='fkrltb');k.solid([(a,32.05),(b,32.05),(b,32.45),(a,32.45)],y0,2.1)
            for u in np.arange(a+.3,b,4.):k.box(u,y0,32.02,u+.32,13.53,32.48,YE2,f='fkrlt')
        # paved court
        k.cur=('court',0);CP=lambda px,py:tuple(((px/12.4138-660-O[0])*math.cos(AN)+(py/12.4138-300-O[1])*math.sin(AN),-(px/12.4138-660-O[0])*math.sin(AN)+(py/12.4138-300-O[1])*math.cos(AN)))
        court=[CP(*p) for p in((562,680),(1160,742),(1160,757),(1091,750),(1070,960),(882,944),(868,985),(850,1000),(850,1030),(811,1026),(811,1000),(795,975),(790,934),(750,927),(757,827),(648,820),(659,705),(562,694))]
        k.prism(court,11.2,11.78,M(CO,0xa8a398,.9),sides=True)
    # ---------------- two flights down to the lane, open steps in the grass
    k.cur=('stairs',0);AS_=math.radians(10);SO=(-533,-268);SM=M(CO,0xa09b91,.92)
    with k.at(SO[0],0,SO[1],-AS_):steps(k,1.58,5.22,10.15,3.63,11.99,14.62,16,SM);steps(k,1.58,5.21,3.63,-.18,14.62,16.39,11,SM);k.box(1.58,15.3,-.18,5.21,16.39,-.17,SM,f='k')
    SW=lambda u,f:(SO[0]+u*math.cos(AS_)-f*math.sin(AS_),SO[1]+u*math.sin(AS_)+f*math.cos(AS_))
    # ---------------- heights one walks on, one a metre
    import shapely.geometry as sg
    pol=lambda L,fn=UV:sg.Polygon([fn(*p) for p in L]);PT=pol(poly).buffer(.35);CT=pol(court);stp=pol([(1.4,-.6),(5.4,-.6),(5.4,10.5),(1.4,10.5)],SW)
    walk=pol([(U0,F0-1.35),(U1,F0-1.35),(U1,F0+1),(U0,F0+1)]);wk2=pol([(1.6,F0-1.2),(15.5,F0-1.2),(15.5,3.4),(1.6,3.4)]);terr=pol([(E0,Z0-2.6),(E1,Z0-2.6),(E1,Z0+.5),(E0,Z0+.5)]);R=[]
    inv=lambda x,z:((x-O[0])*math.cos(AN)+(z-O[1])*math.sin(AN),-(x-O[0])*math.sin(AN)+(z-O[1])*math.cos(AN));sin_=lambda x,z:((x-SO[0])*math.cos(AS_)+(z-SO[1])*math.sin(AS_),-(x-SO[0])*math.sin(AS_)+(z-SO[1])*math.cos(AS_))
    for z in range(-292,-214):
        for x in range(-634,-524):
            s=sg.Point(x,z);h=None;pv=0
            if walk.contains(s):h=F2
            elif wk2.contains(s) and any(abs(inv(x,z)[0]-c)<1.3 for c in(3.05,8.05,13.05)):h=F2
            elif PT.contains(s):
                u,f=inv(x,z);h=PL_
                if -1.3<f<.5 and u>U0:h=PL_+(F2-PL_)*min(1,max(0,(f+1.05)/1.5)) if abs((u-U0)%bay-2.42)<1.2 else PL_
            elif terr.contains(s):h=PL_
            elif stp.contains(s):f=sin_(x,z)[1];h=float(np.interp(f,[-.18,3.63,10.15],[16.36,14.6,11.99]))
            elif CT.contains(s):h=11.79
            if h:R.append([x,z,round(h*50)])
    json.dump(R,open('src/school_ground.json','w'),separators=(',',':'));print('walk points',len(R))
    k.clear=[[round(v,1) for p in L for v in p] for L in([UV(*p) for p in((-1,-21.5),(64,-21.5),(64,-22),(88.5,-22),(88.5,12),(-1,12))],[UV(*p) for p in((14,12),(66,12),(66,34.5),(14,34.5))],[SW(*p) for p in((-.5,-3),(9,-3),(9,12.5),(-.5,12.5))])]
