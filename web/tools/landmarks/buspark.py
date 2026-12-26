"""Butwal Bus Park as Street View shows it (May, June and September 2024): the grey and blue glass building, two vaulted halls with red-brown roofs, the brick counters behind a blue railing,
green roofed waiting sheds, the brick toilet with the red letters, the forecourt with the tall lamp mast, notice boards and advertisement frames. The buses are painted with made-up names."""
from parts import *
CENTRE=(76,790)
P=lambda c,r=.8,**q:M(PL,c,r,**q)
GR=P(0x9b9ea4,.6);GR2=P(0x7f838b,.6);WH=P(0xdcdcd8,.7);BRK=M(BR,0xa06b56,.9);FASC=M(CO,0xa59d90,.92);RR=M(CI,0x8e3f2a,.65,.1);BEI=P(0xcdbf9f,.88);RED=P(0xa5241f,.75);GRN=M(CI,0x2f5648,.7,.1);BRAIL=M(AT,0xffffff,.6,.2,0,'b_bluerail');GL=lambda e=.05:P_('b_glass',e,.32,(112,120,152))
def quadn(k,x0,y0,x1,y1,z,m,nx=1,sub=(0,0,1,1)):
    for i in range(nx):k.quad((x0+(x1-x0)*i/nx,y0,z),(x0+(x1-x0)*(i+1)/nx,y0,z),(x0+(x1-x0)*(i+1)/nx,y1,z),(x0+(x1-x0)*i/nx,y1,z),m,sub=sub)
def mall(k):
    """L-shaped look: ground floor with shutters, three storeys of blue glass between grey walls, a rounded gable in the middle"""
    k.cur=('mall',0);y=k.g(109,770);x0,x1,z0,z1=97.8,119.4,752,787.6;W=z1-z0;D=x1-x0;H=11.6;S=[(0,1.6,'g'),(1.6,12.2,'b'),(12.2,14.6,'w'),(14.6,16.4,'n'),(16.4,19.2,'r'),(19.2,21,'n'),(21,23.4,'w'),(23.4,34,'b'),(34,35.6,'g')]
    def long(shops):
        f=Face(k,W,GR)
        # ground floor
        n=8;b=(W-1.2)/n
        for i in range(n):
            a=.6+i*b+.18;sh=shops.get(i)
            if sh:f.shop(a,b-.36,sh[0],2.7,awn=sh[2]);f.board(a-.05,3.0,b-.26,.72,sh[1],.2,.35)
            else:f.shop(a,b-.36,None,2.9)
        for a,c,t in S:
            if t=='b':
                m=int((c-a)//3.5);f.h.append((a,c,4.1,H-.7))
                for i in range(m):
                    for j in range(2):yy=4.1+j*3.4;xx=a+(c-a)*i/m;k.quad((xx,yy,-.1),(xx+(c-a)/m,yy,-.1),(xx+(c-a)/m,yy+3.4,-.1),(xx,yy+3.4,-.1),{**GL(k.R(.03,.4) if k.R()<.3 else .04),'na':1})
                k.reveal(a,c,4.1,H-.7,.12,GR2)
            if t=='n':f.h.append((a,c,4.1,H-.7));quadn(k,a,4.1,c,H-.7,-.1,GL(),1,(0,0,.5,1));k.reveal(a,c,4.1,H-.7,.12,GR2)
            if t=='w':
                k.box(a,4.1,-.02,c,H-.5,.06,WH,f='frltb');[f.k.quad((a+.35+q*.95,4.7+j*1.75,.065),(a+1.1+q*.95,4.7+j*1.75,.065),(a+1.1+q*.95,5.75+j*1.75,.065),(a+.35+q*.95,5.75+j*1.75,.065),P_('win',.04 if k.R()<.6 else .6,.12)) for q in range(2) for j in range(3)]
            if t=='r':[k.box(a+.25+q*.85,4.1,-.02,a+.75+q*.85,H+.9,.3,GR2,f='frlt') for q in range(3)]
        f.done(-.8,H);
        for i in range(6):a,b_=i*W/6,(i+1)*W/6;k.box(a,3.75,-.02,b_,4.1,.55,GR2,f='fktb'+('l' if i==0 else 'r' if i==5 else ''));(a>12 and b_<24) or k.box(a,H-.7,-.02,b_,H+.5,.4,GR,f='fktb'+('l' if i==0 else 'r' if i==5 else ''))
        # rounded gable
        A=[(W/2+math.cos(t)*5.6,H+.1+math.sin(t)*1.9) for t in np.linspace(math.pi,0,11)]
        for (a,b1),(c,d) in zip(A,A[1:]):k.quad((a,H-.7,.42),(c,H-.7,.42),(c,d,.42),(a,b1,.42),GR);k.quad((a,b1,.42),(c,d,.42),(c,d,-.5),(a,b1,-.5),WH);k.quad((c,H-.7,-.5),(a,H-.7,-.5),(a,b1,-.5),(c,d,-.5),GR2)
        k.quad((12,H-.7,.4),(12,H-.7,-.02),(24,H-.7,-.02),(24,H-.7,.4),GR2)
    with k.at(x1,y,z1,math.pi/2):put(k,W,D,H);long({4:(9,'n_ezzy',None),5:(7,'n_lunch',0xc8321f),6:(0,'n_khusi',0xc8321f),7:(10,'n_mob',None)});k.quad((21.4,H-3.0,.44),(27,H-3.0,.44),(27,H-2.2,.44),(21.4,H-2.2,.44),P_('b_gibl',.35))
    with k.at(x0,y,z0,-math.pi/2):long({1:(7,'n_lunch',0x2b63b0),2:(10,'n_mob',None),4:(0,'n_khusi',None),5:(6,None or 'n_lunch',0xc8321f)})
    with k.at(x0,y,z0,math.pi) if 0 else k.at(x1,y,z0,math.pi):   # north end, towards the forecourt
        f=Face(k,D,GR)
        for i,(p,c,a) in enumerate(((10,'n_mob',0xb3402f),(0,'n_khusi',0xb3402f),(7,'n_lunch',0xb3402f),(None,'b_atm',None))):f.shop(.6+i*5.2,4.7,p,2.6,awn=a);f.board(.7+i*5.2,2.95,4.5 if c!='b_atm' else 1.3,.8,c,.2,.4)
        for a,c in((.8,9.4),(12.2,20.8)):f.h.append((a,c,4.1,H-.7));k.reveal(a,c,4.1,H-.7,.12,GR2);[quadn(k,a,4.1+j*3.4,c,7.5+j*3.4,-.1,GL(.25 if j==0 else .04),2) for j in range(2)]
        for q in range(3):k.box(9.8+q*.8,4.1,-.02,10.3+q*.8,H+.5,.35,WH,f='frlt')
        f.done(-.8,H);k.box(0,3.75,-.02,D,4.1,.5,GR2,f='frltb');k.box(-.4,H-.7,-.02,D+.4,H+.5,.4,GR,f='frltbk');k.quad((1,H-.55,.42),(9.4,H-.55,.42),(9.4,H+.4,.42),(1,H+.4,.42),P_('b_gibl',.4));k.quad((12.4,H-.55,.42),(20.8,H-.55,.42),(20.8,H+.4,.42),(12.4,H+.4,.42),P_('b_gibl',.4))
        with k.level(1):[acbox(k,9.5+q*1.0,4.4,.0) for q in range(3)]
    with k.at(x0,y,z1,0):   # south end with the stair tower behind brown louvres
        f=Face(k,D,GR);f.h.append((9.0,20.6,4.1,H-.7));k.reveal(9,20.6,4.1,H-.7,.12,GR2);[quadn(k,9,4.1+j*3.4,20.6,7.5+j*3.4,-.1,GL(.04+.3*j),3) for j in range(2)];f.h.append((9.8,12.6,0,2.9));quadn(k,9.8,0,12.6,2.9,-.1,P_('b_louvre',0,.7),2);f.win(14.4,1.2,1.4,1.2,'win',WH,2,grille=True);f.done(-.8,H)
        k.box(8.6,3.75,-.02,D,4.1,.6,GR2,f='frltb');k.box(8.2,H-.7,-.02,D+.4,H+.5,.4,GR,f='frltb');k.box(14.6,4.1,-.02,15.2,H,.25,WH,f='frl')
        k.box(.2,-.8,-3.4,7.8,H+2.2,1.4,GR,f='frl');[quadn(k,.7,.0+4.2+j*3.5,3.8,7.1+j*3.5,1.42,P_('b_louvre',0,.7),1) for j in range(3)];[quadn(k,4.3,4.2+j*3.5,7.3,7.1+j*3.5,1.42,P_('b_louvre',0,.7),1) for j in range(3)]
        with k.at(.19,0,-3.4,-math.pi/2):[quadn(k,.6,4.2+j*3.5,4.3,7.1+j*3.5,.02,P_('b_louvre',0,.7),1) for j in range(3)]
        k.quad((-.4,H+3.1,2.2),(8.4,H+2.3,2.2),(8.4,H+2.3,-4),(-.4,H+3.1,-4),M(CI,0x7d6152,.7),two=True);k.solidbox(.2,-3.4,7.8,1.4,H+1,y)
    with k.at(x0,y,z1,0):
        roof(k,D,W,H,GR,.5,top=M(CO,0x8f8a80,.92));[tank(k,6+q*2.1,-12-q*3,H,0x1c1d20 if q%2 else 0x2d8a56) for q in range(4)];k.box(8,H,-22,14,H+2.7,-16,GR2,f='fkrlt',top=CON)
def hall(k,xc,z0,z1,half,ap,office):
    """vaulted hall: a red-brown tin barrel over plaster gables, its edges low above a row of slanting struts"""
    y=k.g(xc,(z0+z1)/2);n=14;zz=z1-z0;e=1.5;yb=3.0;w=half-2.5;Q=[(math.cos(t)*half,yb+math.sin(t)*(ap-yb)) for t in np.linspace(0,math.pi,n+1)]
    with k.at(xc,y,z1):
        put_=[(-w,0),(w,0),(w,-zz),(-w,-zz)];k.solid(put_,y-1,yb+3.5)
        for (a,b),(c,d) in zip(Q,Q[1:]):
            N=lambda p,q:np.array([p/half,(q-yb)/(ap-yb)+.15,0]);nn=[N(a,b),N(a,b),N(c,d),N(c,d)]
            for i in range(4):
                za,zb=e-(zz+2*e)*i/4,e-(zz+2*e)*(i+1)/4;k.quad((a,b,za),(a,b,zb),(c,d,zb),(c,d,za),RR,n=np.array(nn));k.quad((a*.985,b-.12,zb),(a*.985,b-.12,za),(c*.985,d-.12,za),(c*.985,d-.12,zb),mul(RR,.5),n=-np.array(nn))
            for z,s in((e,1),(-zz-e,-1)):   # red rim
                r=lambda p,q,o:(p*(1-o/half),yb+(q-yb)*(1-o/(ap-yb)),z);v=[r(a,b,.75),r(a,b,0),r(c,d,0),r(c,d,.75)];k.quad(*(v if s>0 else v[::-1]),RED)
        for s,yaw,z in((1,0,0),(-1,math.pi,-zz)):   # gables
            with k.at(0,0,z,yaw):
                ho=[(-1.9,1.9,0,3.0),(-2.4,2.4,4.1,6.4),(-w+.7,-2.9,1.0,3.1),(2.9,w-.7,1.0,3.1)];k.wall(w,-.8,yb,ho,BEI,x0=-w);prev=None
                top=lambda x:yb+(ap-yb)*math.sqrt(max(0,1-(x/half)**2))-.2;X=sorted({-w,w,-2.4,2.4,*np.linspace(-w,w,9).round(2)})
                for a,b in zip(X,X[1:]):
                    if abs((a+b)/2)<2.4:k.quad((a,yb,0),(b,yb,0),(b,4.1,0),(a,4.1,0),BEI) ;k.quad((a,6.4,0),(b,6.4,0),(b,top(b),0),(a,top(a),0),BEI)
                    else:k.quad((a,yb,0),(b,yb,0),(b,top(b),0),(a,top(a),0),BEI)
                k.reveal(-2.4,2.4,4.1,6.4,1.6,mul(BEI,.8));k.quad((-2.4,4.1,-1.6),(2.4,4.1,-1.6),(2.4,6.4,-1.6),(-2.4,6.4,-1.6),P_('win',.3 if office else .04))
                for a,b in((-w+.7,-2.9),(2.9,w-.7)):
                    k.reveal(a,b,1,3.1,.2,BEI);pane(k,a,b,1,3.1,-.18,'win')
                    with k.level(1):[k.box(a+(b-a)*i/5-.03,1,-.16,a+(b-a)*i/5+.03,3.1,-.1,WH,f='frl') for i in range(6)];k.box(a,2.2,-.16,b,2.26,-.1,WH,f='ftb')
                    c=(a+b)/2;m=1 if c>0 else -1;V=[(c-1.7*1,5.0+(.55 if m<0 else 1.15)-.35,.02),(c+1.7,5.0+(1.15 if m<0 else .55)-.35,.02),(c+1.5,5.0+(2.1 if m<0 else 1.2)-.3,.02),(c-1.5,5.0+(1.2 if m<0 else 2.1)-.3,.02)];k.quad(*V,P_('win',.05,.1))
                k.reveal(-1.9,1.9,0,3,1.2,mul(BEI,.7));k.quad((-1.9,0,-1.2),(1.9,0,-1.2),(1.9,3,-1.2),(-1.9,3,-1.2),P_('b_louvre',0,.7));k.box(-2.6,3.95,-.02,2.6,4.1,.9,PALE,f='frltb')
                with k.level(1):balcony(k,-2.5,2.5,4.1,.85,'grille',PALE)
                if s<0:   # concrete hood like a shell over the door, sign of the office
                    H_=[(math.cos(t)*2.3,.2+math.sin(t)*3.9) for t in np.linspace(0,math.pi,9)];C=M(CO,0x9c9486,.92)
                    for (a,b),(c,d) in zip(H_,H_[1:]):k.quad((a*1.0,b,2.4),(a,b,0),(c,d,0),(c*1.0,d,2.4),C,two=True);k.quad((a,b,2.4),(c,d,2.4),(c*.72,.2+(d-.2)*.76,2.4),(a*.72,.2+(b-.2)*.76,2.4),C,two=True)
                    [k.solidbox(q-.25,0,q+.25,2.4,2.5) for q in(-2.1,2.1)]
                    if office:k.box(-2.7,6.7,-.02,2.7,8.4,.1,WH,f='rltb');k.quad((-2.7,6.7,.11),(2.7,6.7,.11),(2.7,8.4,.11),(-2.7,8.4,.11),P_('b_revenue',.3))
        for s in(-1,1):   # side walls and struts
            with k.at(s*w,0,0 if s>0 else -zz,s*math.pi/2):
                f=Face(k,zz,BEI)
                for i in range(int(zz//4.6)):f.win(1.6+i*4.5,1.0,2.4,1.7,'win',WH,3,sill=True)
                f.done(-.8,yb+3.4)
                for i in range(int(zz//3.4)+1):x=.3+i*3.35;k.quad((x-.12,-.4,.1),(x+.12,-.4,.1),(x+.12,yb+.1,2.4),(x-.12,yb+.1,2.4),RED,two=True);k.quad((x,-.4,.1),(x,-.4,.4),(x,yb,2.45),(x,yb,2.1),RED,two=True)
def bus(k,x,z,yaw,i):
    y=k.g(x,z);L,w,h=9.6,1.24,3.15
    with k.at(x,y,z,yaw):
        b=.55;s=P_('bus_s%d'%i,.03,.35);k.quad((w,b,L/2),(w,b,-L/2),(w,h,-L/2),(w,h,L/2),s);k.quad((-w,b,-L/2),(-w,b,L/2),(-w,h,L/2),(-w,h,-L/2),s)
        k.quad((-w,b-.1,L/2),(w,b-.1,L/2),(w,h,L/2-.15),(-w,h,L/2-.15),P_('bus_f%d'%i,.03,.3));k.quad((w,b-.1,-L/2),(-w,b-.1,-L/2),(-w,h,-L/2),(w,h,-L/2),P_('bus_b%d'%i,.03,.4))
        R_=P(0xd9dad6,.6);q=.28;V=[(-w,h,L/2-.15),(w,h,L/2-.15),(w,h,-L/2),(-w,h,-L/2)];U=[(-w+q,h+.2,L/2-.6),(w-q,h+.2,L/2-.6),(w-q,h+.2,-L/2+.4),(-w+q,h+.2,-L/2+.4)];k.quad(*U,R_);[k.quad(V[j],V[(j+1)%4],U[(j+1)%4],U[j],R_) for j in range(4)]
        k.quad((-w,b-.1,-L/2),(w,b-.1,-L/2),(w,b-.1,L/2),(-w,b-.1,L/2),BLACK)
        for a in(-1,1):
            for c in(L/2-1.9,-L/2+2.3):
                P_2=[(math.sin(t)*.5,.5+math.cos(t)*.5) for t in np.arange(10)*.6283];X=a*(w+.02)
                for j in range(1,9):t=[(X,P_2[0][1],c+P_2[0][0]),(X,P_2[j][1],c+P_2[j][0]),(X,P_2[j+1][1],c+P_2[j+1][0])];k.tri(*(t if a>0 else t[::-1]),P(0x1a1b1d,.8))
                k.box(X-.02 if a>0 else X-.03,.32,c-.18,X+.03 if a>0 else X+.02,.68,c+.18,P(0x9a9c9e,.5,metal=.4),f='rl')
        k.box(-.9,h+.2,-2.6,.9,h+.42,1.4,P(0x4a4e52,.6,metal=.4),f='fkrl');k.solidbox(-w,-L/2,w,L/2,h+.2)
def shed(k,pts,w,h=3.1,seats=True):
    """waiting shed: low green gable roof on steel posts over a raised floor"""
    for a,b in zip(pts,pts[1:]):
        a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);t=(b-a)/L;yaw=math.atan2(-t[1],t[0]);n=max(1,round(L/4.6));Y=max(k.g(*a),k.g(*b),k.g(*((a+b)/2)))
        with k.at(a[0],Y,a[1],yaw):
            for i in range(n):
                p,q=L*i/n,L*(i+1)/n;k.quad((p,h-.35,w/2+.35),(q,h-.35,w/2+.35),(q,h+.25,0),(p,h+.25,0),mul(GRN,k.R(.85,1.15)));k.quad((q,h-.35,-w/2-.35),(p,h-.35,-w/2-.35),(p,h+.25,0),(q,h+.25,0),mul(GRN,k.R(.85,1.15)));k.quad((q,h-.38,w/2+.35),(p,h-.38,w/2+.35),(p,h+.2,0),(q,h+.2,0),{**mul(GRN,.55),'e':.12});k.quad((p,h-.38,-w/2-.35),(q,h-.38,-w/2-.35),(q,h+.2,0),(p,h+.2,0),{**mul(GRN,.55),'e':.12});k.box(p,-.5,-w/2,q,.2,w/2,CON,f='fkt'+('l' if i==0 else '')+('r' if i==n-1 else ''),top={**CON,'e':.10})
                if seats and i%2==0:
                    with k.level(1):k.box(p+.6,.2,-.22,q-.6,.62,.22,CON,.03,f='fkrlt')
                    k.solidbox(p+.6,-.22,q-.6,.22,.62)
            for i in range(n+1):
                for s in(-1,1):x=min(L-.06,max(.06,L*i/n));k.box(x-.05,.2,s*(w/2-.15)-.05,x+.05,h-.3,s*(w/2-.15)+.05,P(0x3d5a50,.6),f='fkrl')
            k.solidbox(0,-w/2,L,w/2,.2)
            with k.level(1):
                for i in range(0,n,2):
                    c='b_count%d'%(int(L+i)%4);[k.quad(*v,P_(c,.15)) for v in([(L*i/n+.8,h-.95,w/2),(L*i/n+3.6,h-.95,w/2),(L*i/n+3.6,h-.4,w/2),(L*i/n+.8,h-.4,w/2)],[(L*i/n+3.6,h-.95,w/2-.03),(L*i/n+.8,h-.95,w/2-.03),(L*i/n+.8,h-.4,w/2-.03),(L*i/n+3.6,h-.4,w/2-.03)])]
def brick(k,x0,z0,x1,z1,h,fas,name=None,front=1):
    """one-storey brick house with a wide concrete band; name is written on the band"""
    y=k.g((x0+x1)/2,(z0+z1)/2);w,d=x1-x0,z1-z0
    with k.at(x0,y,z1,0):
        put(k,w,d,h)
        for yaw,x,z,W in((0,0,0,w),(math.pi/2,w,0,d),(-math.pi/2,0,-d,d),(math.pi,w,-d,w)):
            with k.at(x,0,z,yaw):
                f=Face(k,W,BRK)
                for i in range(int(W//2.8)):f.h.append((.8+i*2.7,2.0+i*2.7,1.7,2.35));k.reveal(.8+i*2.7,2+i*2.7,1.7,2.35,.2,BRK);k.quad((.8+i*2.7,1.7,-.18),(2+i*2.7,1.7,-.18),(2+i*2.7,2.35,-.18),(.8+i*2.7,2.35,-.18),P_('b_louvre',0,.7),sub=(0,0,1,.5))
                f.done(-.6,h-.6)
                k.box(-.55,h-.6,-.02,W+.55,h+.05,.55,fas,f='frltb')
                if name and yaw in(math.pi/2,math.pi):k.quad((W/2-2.6,h-.58,.56),(W/2+2.6,h-.58,.56),(W/2+2.6,h+.03,.56),(W/2-2.6,h+.03,.56),P_(name,.03,.9))
        k.quad((-.5,h+.05,.5),(w+.5,h+.05,.5),(w+.5,h+.05,-d-.5),(-.5,h+.05,-d-.5),M(CO,0x857f74,.95))
def counters(k):
    """the long brick counter house behind the blue railing, with wide eaves"""
    k.cur=('counters',0);x0,x1,z0,z1=42.5,83,709.6,714.6;y=k.g(62,712);w,d=x1-x0,z1-z0;h=3.0
    with k.at(x0,y,z1,0):
        put(k,w,d,h)
        for yaw,x,z,W in((0,0,0,w),(math.pi/2,w,0,d),(-math.pi/2,0,-d,d),(math.pi,w,-d,w)):
            with k.at(x,0,z,yaw):
                f=Face(k,W,BRK);n=int(W//4)
                for i in range(n):
                    a=.8+i*4
                    if W<8 or i%3==1:f.h.append((a,a+1.1,0,2.2));k.reveal(a,a+1.1,0,2.2,.5,BRK);k.quad((a,0,-.5),(a+1.1,0,-.5),(a+1.1,2.2,-.5),(a,2.2,-.5),P_('curtain',.6))
                    else:
                        f.win(a,1.05,2.2,1.05,'win',P(0x3a2f2a,.7),2,sill=True,grille=True);k.quad((a+.06,1.1,-.1),(a+2.14,1.1,-.1),(a+2.14,2.04,-.1),(a+.06,2.04,-.1),M(PL,(214,190,140),.7,0,.5))
                        with k.level(1):k.quad((a-.1,2.22,.04),(a+2.3,2.22,.04),(a+2.3,2.68,.04),(a-.1,2.68,.04),P_('b_count%d'%(i%4),.55))
                f.done(-.7,h)
        R1=M(CI,0x7d4434,.8);e=1.1;A=[(-e,2.85,e),(w+e,2.85,e),(w+e,2.85,-d-e),(-e,2.85,-d-e)];B=[(2,3.75,-d/2),(w-2,3.75,-d/2)]
        for i in range(8):p,q=-e+(w+2*e)*i/8,-e+(w+2*e)*(i+1)/8;P0=min(w-2,max(2,p));Q0=min(w-2,max(2,q));k.quad((p,2.85,e),(q,2.85,e),(Q0,3.75,-d/2),(P0,3.75,-d/2),R1,two=True);k.quad((q,2.85,-d-e),(p,2.85,-d-e),(P0,3.75,-d/2),(Q0,3.75,-d/2),R1,two=True)
        k.tri(A[1],A[2],B[1],R1);k.tri(A[3],A[0],B[0],R1);k.box(-e,2.72,e-.06,w+e,2.86,e,P(0x5a3428,.8),f='fkb')
        with k.at(w,0,-d,math.pi):k.quad((13,3.3,1.25),(20,3.3,1.25),(20,4.6,1.25),(13,4.6,1.25),P_('b_park',.6),two=True);[k.box(q,2.8,1.15,q+.08,4.6,1.22,STEEL,f='fkrl') for q in(13,19.9)]
def bluefence(k,pts):
    for a,b in zip(pts,pts[1:]):
        a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);n=max(1,round(L/1.9));t=(b-a)/L;yaw=math.atan2(-t[1],t[0])
        for i in range(n):
            p=a+(b-a)*i/n;y=k.g(*p);l=L/n
            with k.at(p[0],y,p[1],yaw):
                k.quad((0,.4,0),(l,.4,0),(l,2.0,0),(0,2.0,0),BRAIL,two=True)
                if i%2==0:k.box(0,-.4,-.13,min(2*l,L-i*l),.4,.13,CON,f='fkrlt');k.box(-.05,.4,-.05,.05,2.15,.05,P(0x2c6da3,.6),f='fkrlt')
        k.solid([tuple(a-[t[1]*.13,-t[0]*.13]),tuple(b-[t[1]*.13,-t[0]*.13]),tuple(b+[t[1]*.13,-t[0]*.13]),tuple(a+[t[1]*.13,-t[0]*.13])],min(k.g(*a),k.g(*b))-.5,2.6)
def sign(k,x,z,yaw,w,h,y0,cell,post=STEEL,back=None):
    y=k.g(x,z)
    with k.at(x,y,z,yaw):
        k.quad((-w/2,y0,.05),(w/2,y0,.05),(w/2,y0+h,.05),(-w/2,y0+h,.05),P_(cell,.12));k.quad((w/2,y0,.02),(-w/2,y0,.02),(-w/2,y0+h,.02),(w/2,y0+h,.02),P(0x8a9094,.6));[k.box(q-.05,-.3,-.06,q+.05,y0+h,.02,post,f='fkrl') for q in(-w/2+.2,w/2-.2)];k.solidbox(-w/2,-.1,w/2,.1,y0+h) if y0<1.9 else [k.solidbox(q-.1,-.1,q+.1,.1,3) for q in(-w/2+.2,w/2-.2)]
def court(k):
    """the open forecourt at the highway"""
    k.cur=('court',0)
    # lamp mast
    x,z=94,719;y=k.g(x,z)
    with k.at(x,y,z):
        k.box(-.7,-.3,-.7,.7,.5,.7,CON,f='fkrlt');k.tube([(0,.4,0),(0,10,0),(0,19.5,0)],[.24,.17,.1],P(0xc9cdd0,.5,metal=.5),8);k.solidbox(-.7,-.7,.7,.7,6)
        for a in np.arange(6)*1.047:
            with k.at(math.sin(a)*.75,19.3,math.cos(a)*.75,a,.5):lamp_head(k,0,0,0,1.6)
        k.lathe([(.0,19.2),(.7,19.25),(.7,19.35),(0,19.5)],STEEL,10)
    # one advertisement on a round pillar, one empty frame
    x,z=113,741;y=k.g(x,z)
    with k.at(x,y,z,.62+math.pi):
        pass
    with k.at(x,y,z,2.55):
        k.tube([(0,-.3,0),(0,5.2,0)],.42,M(CO,0x9d988e,.9),10,False);k.solidbox(-.45,-.45,.45,.45,5);k.box(-3.3,4.9,-.35,3.3,9,.35,P(0x4c5054,.6),f='rltb')
        for s,c in((0,'bill1'),(math.pi,'bill3')):
            with k.at(0,0,0,s):k.quad((-3.3,4.9,.36),(3.3,4.9,.36),(3.3,9,.36),(-3.3,9,.36),P_(c,.4),sub=(0,0,1,1))
    x,z=102.5,737;y=k.g(x,z)
    with k.at(x,y,z,2.5):
        k.tube([(0,-.3,0),(0,8,0)],.5,M(CO,0x9d988e,.9),10,False);k.solidbox(-.5,-.5,.5,.5,5);F=P(0x6c6f72,.6,metal=.4)
        for q in(-.8,.8):
            for h in(6,8.6,11.6):k.box(-5.6,h,q-.05,5.6,h+.1,q+.05,F,f='fktb')
            for i in range(8):k.box(-5.6+i*1.585,6,q-.04,-5.5+i*1.585,11.6,q+.04,F,f='fkrl')
        with k.level(1):[k.box(-5.6+i*1.585,h,-.8,-5.52+i*1.585,h+.08,.8,F,f='rlt') for i in range(8) for h in(6,11.5)]
    sign(k,108,716.5,2.0,3.6,2.2,2.0,'b_route');sign(k,99.5,712.5,1.9,3.4,1.9,1.7,'b_notice')
    # blue railing round the bus yard
    bluefence(k,[(58,703.6),(83.5,703.8)]);bluefence(k,[(85.1,710.6),(85.1,715.2)]);bluefence(k,[(85.35,739.6),(85.6,749)])   # open where the three lanes of the yard lead out (z 707, 719, 735);bluefence(k,[(40,703.4),(52,703.5)])
    # island with a peepal, a round sign and a blue roofed stand
    x0,x1,z0,z1=102,119,701.2,705.4;y=k.g(110,703);T=P(0x4f86a8,.5);k.box(x0,y-.4,z0,x1,y+.35,z1,CON,.04,f='fkrlt',top=M(PV,0xb3a898,.9));k.solidbox(x0,z0,x1,z1,.35)
    for a,b,c,d in((x0,z0,x0+11,z0+.18),(x0,z1-.18,x0+11,z1),(x0,z0,x0+.18,z1)):k.box(a,y+.35,b,c,y+1.05,d,T,f='fkrlt',top=PALE);k.solidbox(a,b,c,d,1.1)
    for a in(103.5,107):
        for b in(702,704.6):k.box(a-.07,y+.35,b-.07,a+.07,y+3,b+.07,PALE,f='fkrl')
    c=(105.25,703.3);B_=[(102.9,701.4),(107.6,701.4),(107.6,705.2),(102.9,705.2)]
    for a,b in zip(B_,B_[1:]+B_[:1]):k.tri((b[0],y+2.95,b[1]),(a[0],y+2.95,a[1]),(c[0],y+4.3,c[1]),M(CI,0x2d6fc0,.6),)
    for a,b in zip(B_,B_[1:]+B_[:1]):k.tri((a[0],y+2.93,a[1]),(b[0],y+2.93,b[1]),(c[0],y+4.25,c[1]),M(CI,0x1c4576,.7),)
    k.box(104.2,y+.35,702.7,106.3,y+.85,703.9,PALE,.03,f='fkrlt');k.solidbox(104.2,702.7,106.3,703.9,.9)
    k.tube([(116,y,703.3),(116,y+6.2,703.3)],.06,STEEL,6)
    with k.at(116,y,703.3,math.pi/2):k.quad((-.55,3.6,.08),(.55,3.6,.08),(.55,5.1,.08),(-.55,5.1,.08),P_('lamp0',.1),two=True);k.quad((-.55,2.2,.08),(.55,2.2,.08),(.55,3.4,.08),(-.55,3.4,.08),P_('lamp1',.1),two=True)
def rest(k):
    # sheds: the crooked long one in the west, four short ones between the bays
    k.cur=('sheds',0);shed(k,[(27.2,733),(48.6,786.3)],3.6);shed(k,[(49.2,789),(49,817)],3.6);shed(k,[(48.9,817.5),(48,871.5)],3.6)
    k.cur=('sheds2',0)
    for z,x0,x1 in((722.4,47.5,83),(731,50,82),(741,53.5,82),(750.6,57.5,84.8)):shed(k,[(x0,z),(x1,z)],2.4,seats=z>723)
    k.cur=('toilet',0);brick(k,67.4,797.4,77.6,806.2,3.3,FASC,'b_toilet');brick(k,54.4,790.4,64.8,794.8,3.1,FASC);brick(k,54.4,794.8,58,799,3.0,FASC);brick(k,109,800.8,114.6,804.8,3.0,M(CI,0x6b3a2a,.8));sign(k,80.8,804.5,2.2,3.0,1.6,.9,'b_notice')
    # low red and white wall round the halls, black fence and painted kerb along the road
    k.cur=('halls',0);hall(k,106.6,818.6,849.4,10.4,10.8,True);hall(k,106.8,854.2,876.4,10.8,10.2,False)
    k.cur=('hallwall',0);PT=[(95.6,877),(95.6,860),(95.6,840),(95.6,820),(95.6,807.5),(97.2,802.2),(100.6,799.2),(105,798.0),(116.5,798.0)]
    for a,b in zip(PT,PT[1:]):
        a,b=np.array(b,float),np.array(a,float);L=np.linalg.norm(b-a);t=(b-a)/L;y=min(k.g(*a),k.g(*b));gap=abs(a[0]-105)<.1 or abs(b[0]-105)<.1
        with k.at(a[0],y,a[1],math.atan2(-t[1],t[0])+math.pi):
            k.box(-L,-.4,-.14,0,.62,.14,RED,f='fkrl');k.box(-L,.62,-.13,0,1.2,.13,FASC,f='fkrlt');k.solidbox(-L,-.16,0,.16,1.2)
    WHk=P(0xddd8ca,.85)
    for i in range(27):z=800+i*2.85;y=k.g(93.9,z);k.box(93.7,y-.2,z,94.0,y+.22,z+2.8,RED if i%2 else WHk,.03,f='fkrlt')
    for i in range(19):
        z=804+i*3.9;y=k.g(94.5,z);k.box(94.45,y-.3,z-.05,94.55,y+1.7,z+.05,DARK,f='fkrlt');k.lathe([(.06,1.7),(.09,1.8),(0,1.9)],WHk,6,94.5,z) if 0 else None
        if i<18:
            with k.at(94.5,y,z+3.9,math.pi/2):k.quad((0,.1,0),(1.95,.1,0),(1.95,1.6,0),(0,1.6,0),M(AT,0xffffff,.6,.3,0,'b_link'),two=True);k.quad((1.95,.1,0),(3.9,.1,0),(3.9,1.6,0),(1.95,1.6,0),M(AT,0xffffff,.6,.3,0,'b_link'),two=True)
    k.solid([(94.4,804),(94.6,804),(94.6,875),(94.4,875)],k.g(94.5,840)-.6,2.2)
    # bulbs in the sheds and tubes under the eaves of the counters, lit after dark (parked buses, carts and people: src/yards.js)
    k.cur=('lamps',0);L_=M(PL,(255,244,214),.4,0,1);T_=M(PL,(226,240,255),.4,0,1)
    for z,x0,x1 in((722.4,47.5,83),(731,50,82),(741,53.5,82),(750.6,57.5,84.8)):
        for i in range(4):x=x0+(x1-x0)*(i+.5)/4;y=k.g(x,z)+2.86;k.box(x-.6,y,z-.04,x+.6,y+.07,z+.04,T_ if i%2 else L_)
    for i in range(7):x=46+i*5.6;y=k.g(62,712);k.box(x-.6,y+2.62,715.2,x+.6,y+2.7,715.28,T_)
    for x,z in((67.2,801),(78,801),(54,793),(108.6,803)):y=k.g(x,z);k.box(x-.08,y+2.5,z-.08,x+.08,y+2.7,z+.08,L_)
def build(k):
    k.hide=[(105,801),(111,804.5),(116,806),(71,750.5),(67,741),(66,731),(65,722),(38,759),(49,800),(48,845)];k.clear=[[50,814,78,814,78,845,50,845],[52,726,86,726,86,790,52,790],[26,732,50,732,52,818,44,818],[95,797,118,797,118,818,95,818],[97,698,122,698,122,708,97,708],[92,710,116,710,116,745,92,745]]
    mall(k);court(k);counters(k);rest(k)
