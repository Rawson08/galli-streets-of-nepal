"""Our own older models from the archive (procedural, CC0, first made for the big version): long-nose truck, long bus with carrier, high-roof ambulance, jeep, microbus, pickup.
Each has 24 to 40 plain colours and its own three levels; here they get our frame (x ahead, z right), our paint codes, words and extras, and become one piece per level.
python tools/variety/found.py <folder with the glb files> <name[,name]|all>"""
import json,sys
from veh import *
from glbread import Glb
from dress import Hit,decal,sacks,gas
C3=lambda h,r=.6,m=0:(hexc(h),r,m)
for k,v in dict(f_red=C3('c3201a',.45),f_yellow=C3('e8b41c',.45),f_green=C3('157a45',.45),f_blue=C3('1f55b4',.45),f_orange=C3('ea7418',.45),f_pink=C3('e06aa0',.45),f_wood=C3('6d4a2c',.85),f_canvas=C3('3f6a4c',.9),f_vinyl=C3('5a2c1c',.7),f_steel=C3('8c8f92',.5,.6),f_disc=C3('6c6e72',.55,.5),f_seat=C3('7c2320',.8)).items():mat(k,*v)
M=dict(paint='bodyA',paint2='bodyB',paint_b='bodyA',glass='glass',headlight='lamp',head_reflector='chrome',taillight='red',taillight_dark='red',amber='amber',reflector='red',reverse='white',chrome='chrome',mirror='chrome',plastic='black',grille='gap',rubber='rubber',tyre='rubber',underbody='under',steel='f_steel',steel_black='dash2',gunmetal='f_disc',mesh_dark='gap',disc='f_disc',caliper='f_disc',white='white',black='black',
  art_red='f_red',art_yellow='bodyB',art_green='bodyC',art_blue='f_blue',art_orange='f_orange',art_pink='f_pink',wood='f_wood',tarp='f_canvas',green_canvas='f_canvas',tassel_red='f_red',tassel_gold='f_yellow',mudflap='rubber',battery='black',fabric='seatg',dash='dash',vinyl='seat',vinyl_brown='f_vinyl',carpet='carpet',gauge='gloss',seat_red='f_seat',fabric_beige='cream',fabric_grey='seatg',vinyl_beige='cream',seat_blue='seatb',alu='f_steel',engine='under',engine_red='under',radiator='gap',siren_red='red',siren_blue='blue')
# file, our name, length, width, height, wheel radius, where the windows begin, where the real lamps are
CAR=dict(TruckNose=('truck_tata',2.45,.51),BusLong=('bus_long',2.5,.50),VanHigh=('ambulance',1.70,.33),JeepLong=('jeep_police',1.74,.355),Micro2=('microbus',1.70,.33),PickupS=('pickup',1.74,.355))
def make(src,name):
    f,wid,R=CAR[name];G=Glb(f'{src}/{f}.glb');mt=[m['name'].split('.')[0] for m in G.j['materials']];F=lambda P:np.stack([P[...,2],P[...,1],-P[...,0]],-1);node={w[0]:(i,w) for i,w in G.world.items()}
    W={}
    for a,b in(('wheel_fr','wf0'),('wheel_fl','wf1'),('wheel_rr','wr2'),('wheel_rl','wr3')):W[b]=[float(v) for v in F(node[a][1][1][:3,3])]
    st=F(node['steering'][1][1][:3,3]);lv={};info={}
    for lev,Q in(('near',0),('mid',1),('low',2)):
        g=Geo(Q);T=[]
        for nm,(i,w) in node.items():
            if (nm.startswith('lod') and nm!=f'lod{Q}') or (Q and not nm.startswith('lod')) or nm=='engine':continue
            for t in G.tris(i):
                m=mt[t[0]];P=F(t[1]);N=F(t[2])
                if nm in('interior','steering') and m=='glass':continue   # panes of the dials
                T.append((nm,m,P,N))
        for nm,m,P,N in T:
            c=P.mean(1);k=M[m]
            if m=='glass':
                lens=c[:,1]<(1.0 if name in('TruckNose','BusLong') else .92)
                for s,kk in((lens,'clear'),(~lens,'glass')):
                    if s.any():g.add(P[s],N[s],kk)
                continue
            if name=='BusLong' and nm!='interior':   # front of our own below: grille with slats, lamps in frames
                e=(c[:,0]>5.3)&(c[:,1]<1.12)&(m in('grille','headlight','head_reflector','chrome'))
                if e.any():P,N,c=P[~e],N[~e],c[~e]
                if not len(P):continue
            if name=='TruckNose' and m=='grille':k='gap'
            if m=='paint2':   # the stripes end in torn corners where they run round the nose: painted over there
                e=c[:,0]>dict(BusLong=4.75,VanHigh=1.35,Micro2=1.25,JeepLong=1.55).get(name,9)
                if e.any():g.add(P[e],N[e],'bodyA')
                P,N,c=P[~e],N[~e],c[~e]
                if not len(P):continue
            part=np.full(len(P),'body',object)
            if nm.startswith('wheel'):part[:]={'wheel_fr':'wf0','wheel_fl':'wf1','wheel_rr':'wr2','wheel_rl':'wr3'}[nm]
            elif nm=='steering':part[:]='helm'
            elif Q and m in('tyre','gunmetal','steel','mesh_dark','art_red','disc','caliper'):
                for w,q in W.items():part[(np.hypot(c[:,0]-q[0],c[:,1]-q[1])<R*1.03)&(abs(c[:,2]-q[2])<(.36 if name in('TruckNose','BusLong') else .17))]=w
            for p in set(part):
                s=part==p;g.part=p;kk=k if p not in W else {'f_red':'bodyC'}.get(k,k);g.add(P[s],N[s],kk)
        g.part='body';lv[lev]=g
        sol=[q for q in g.L if q[1] not in('glass','clear') and q[0]=='body'];hit=Hit([(q[2],q[3]) for q in sol]+[(q[2],q[3]) for q in g.L if q[1]=='glass']);X=np.concatenate([q[2] for q in g.L]).reshape(-1,3);x0,x1=float(X[:,0].min()),float(X[:,0].max());extra(name,g,hit,x0,x1,wid,W,R)
        if Q==0:info=dict(len=round(2*max(x1,-x0),2),hgt=round(float(np.percentile(X[:,1],99.8)),2));print(name,'x',x0,x1,'top',X[:,1].max(),'z',np.abs(X[:,2]).max(),'glass from',[round(float(q[2][...,1].min()),2) for q in g.L if q[1]=='glass'][:6]);near=lambda k:(lambda a:a[a[:,2]>0])(np.concatenate([q[2] for q in g.L if q[1]==k and q[0]=='body']).reshape(-1,3));[print('  ',k,np.round(near(k).min(0),2),np.round(near(k).max(0),2)) for k in('lamp','red','amber') if any(q[1]==k and q[0]=='body' for q in g.L)]
    d=dict(c=[float(v) for v in st],axis=[-.80,.60,0]);seats=[]
    for nm,(i,w) in node.items():
        if nm.startswith('seat_'):seats.append([round(float(v),2) for v in F(w[1][:3,3])])
    info.update(flip=False,glass=.45,wid=wid,paint=(.6,.6,.6),wheels=W,wr=R,ww=[.14,.30] if name in('TruckNose','BusLong') else [.10,.10],helm=d,seats=seats);write2(name,lv,info);print(name,{k:v.tris() for k,v in lv.items()},'seats',seats[:4])
def extra(T,g,hit,x0,x1,w,W,R):
    Q=g.Q;n=Q==0;H=dict(TruckNose=1.95,BusLong=1.55,VanHigh=1.05,JeepLong=1.0,Micro2=1.0,PickupS=.95)[T];r=W['wr2']
    fr=lambda y,z=0:(lambda q:q or (A([x1,y,z]),A([1.,0,0])))(hit((x1+2,y,z),(-1,0,0)));bk=lambda y,z=0:(lambda q:q or (A([x0,y,z]),A([-1.,0,0])))(hit((x0-2,y,z),(1,0,0)))
    yg=dict(TruckNose=1.25,BusLong=1.05,VanHigh=.95,JeepLong=.92,Micro2=.95,PickupS=.92)[T];z=w*.33;a,b=fr(yg+.02,-z)[0],fr(yg+.02,z)[0];x=max(fr(yg-.06,q)[0][0] for q in(-z*.6,0,z*.6))+.03;garland(g,(max(a[0],x),yg+.02,-z),(max(b[0],x),yg+.02,z),.10,r=.026)
    if Q<2:
        big=T in('TruckNose','BusLong');g.part='body#5'
        for e in(1,-1):
            x=r[0]-R-.10;fw=.42 if big else .22;y0=.20 if big else .13;y1=R*1.25;g.box((x,(y0+y1)/2,e*abs(r[2])),(.012,y1-y0,fw),'rubber');m=(y0+y1)/2;c=e*abs(r[2]);quad(g,[(x-.008,m+.05,c-fw*.46),(x-.008,m+.05,c+fw*.46),(x-.008,m-.05,c+fw*.46),(x-.008,m-.05,c-fw*.46)],'S:slogan',n=(-1,0,0))
        g.part='body'
        if T=='TruckNose':   # painted by hand, bay by bay between the posts, as such trucks are
            z=w/2+.0;zo=1.222;B=[(-3.66,-2.81),(-2.74,-1.89),(-1.82,-.96),(-.89,-.04),(.03,.88)]
            for e in(1,-1):
                f=lambda a,b,y0,y1,m,zz=zo:quad(g,[(a if e>0 else b,y1,e*zz),(b if e>0 else a,y1,e*zz),(b if e>0 else a,y0,e*zz),(a if e>0 else b,y0,e*zz)],m,n=(0,0,e))
                for i,(a,b) in enumerate(B):
                    f(a+.02,b-.02,1.86,2.48,'S:panel2' if i%2 else 'S:panel');f(a+.02,b-.02,2.54,2.75,'S:band')
                    if i in(0,4):f(a+.02,b-.02,1.50,1.71,'S:band2')
                g.box(((B[1][0]+B[3][1])/2,1.61,e*(1.236)),(B[3][1]-B[1][0]-.04,.34,.012),'bodyB');f(B[1][0]+.05,B[3][1]-.05,1.47,1.75,'S:name!',1.246)
                decal(g,hit,(1.72,1.60,e*w/2),(0,0,-e),.44,.44,'S:art','body')
                k=4 if n else 2;E=[]   # an eye on each side of the bonnet
                for i in range(k+1):
                    for j in range(2):
                        x=2.50+.62*i/k;y=1.52-.30*j;t=hit((x,y,e*3),(0,0,-e)) or (A([x,y,e*.9]),A([0,0,float(e)]));E.append((t[0]+t[1]*.008,t[1],((.0+.5*(1-i/k)) if e>0 else .5+.5*i/k,.36+.28*j)))
                E=[[E[i*2+j] for j in range(2)] for i in range(k+1)];g.quads(A([[c[0] for c in r_] for r_ in E]),A([[c[1] for c in r_] for r_ in E]),'S:eye!',A([[c[2] for c in r_] for r_ in E]))
            g.part='body';bk_=lambda z0,z1,y0,y1,m,x=-3.765:quad(g,[(x,y1,z0),(x,y1,z1),(x,y0,z1),(x,y0,z0)],m,n=(-1,0,0))
            bk_(-.98,.98,1.80,2.66,'S:tail');bk_(-1.13,0,2.70,2.94,'S:band');bk_(0,1.13,2.70,2.94,'S:band')
            for q in(-1,1):bk_(min(q*1.13,q*1.0),max(q*1.13,q*1.0),1.80,2.66,'bodyC')
            bk_(-1.0,.0,1.42,1.72,'S:horn!',-3.768);bk_(.02,1.08,1.42,1.72,'S:slogan!',-3.768)
            for i in range(3):   # board over the cab
                a=-1.08+i*.72;quad(g,[(1.016,3.205,a+.72),(1.016,3.205,a),(1.016,2.985,a),(1.016,2.985,a+.72)],'S:band',n=(1,0,0))
            t=fr(1.2,0)[0];quad(g,[(t[0]+.012,1.345,.40),(t[0]+.012,1.345,-.40),(t[0]+.012,1.02,-.40),(t[0]+.012,1.02,.40)],'S:louv',n=(1,0,0))
        elif T=='BusLong':
            X=5.535;fp=lambda z0,z1,y0,y1,m,x:quad(g,[(x,y1,z1),(x,y1,z0),(x,y0,z0),(x,y0,z1)],m,n=(1,0,0))
            def frame(z0,z1,y0,y1,x,m='chrome',t=.022):
                for y in(y0,y1):g.box((x,y,(z0+z1)/2),(.03,t,z1-z0+t),m,skip='x')
                for z in(z0,z1):g.box((x,(y0+y1)/2,z),(.03,y1-y0,t),m,skip='x')
            g.box((X+.002,.715,0),(.02,.29,2.16),'black',skip='x')
            fp(-.60,.60,.86,1.10,'S:louv',X+.016);frame(-.60,.60,.86,1.10,X+.02)
            for e in(1,-1):
                for a in(.44,.76):
                    z=e*(a+.13);fp(z-.13,z+.13,.63,.80,'lamp',X+.022);frame(z-.135,z+.135,.625,.805,X+.026)
                    if Q<2:g.lathe([(.062,0),(.05,.012),(0,.018)],(X+.022,.715,z),(1,0,0),'white',g.pick(14,8,5))
            decal(g,hit,(x1,2.765,0),(-1,0,0),1.5,.19,'S:board','body',n=8);decal(g,hit,(x0,1.45,0),(1,0,0),1.7,.24,'S:slogan','body')
            for e in(1,-1):decal(g,hit,(.45,.84,e*w/2),(0,0,-e),3.5,.44,'S:name','body',n=8 if n else 4)
        elif T in('VanHigh','JeepLong'):
            a,b=('S:amb','S:ambN') if T=='VanHigh' else ('S:polE','S:pol');p='body#13' if T=='VanHigh' else 'body#14'
            for e in(1,-1):decal(g,hit,(-.9 if T=='VanHigh' else -.75,1.42 if T=='VanHigh' else .80,e*w/2),(0,0,-e),1.7 if T=='VanHigh' else 1.1,.24 if T=='VanHigh' else .16,a if e>0 else b,p,n=6)
            decal(g,hit,(x0,1.2 if T=='VanHigh' else .92,.10),(1,0,0),.9 if T=='VanHigh' else .7,.14,b,p)
        elif T=='Micro2':
            decal(g,hit,(x0,.98,0),(1,0,0),.9,.13,'S:slogan','body#7');decal(g,hit,(x1,1.72,-.0),(-1,-.3,0),.8,.12,'S:board','body#10',n=6)
        else:decal(g,hit,(x0,.86,0),(1,0,0),.95,.13,'S:slogan','body#7')
        for e in(.33,):decal(g,hit,(x0,H+.25,e*w),(1,0,0),.15,.15,'S:nep','body#7')
    if T=='PickupS':
        bx0,bx1=x0+.18,-.42;yb=.74;tarp(g,(bx0+bx1)/2,yb+.36,0,bx1-bx0-.05,.34,1.36,part='body#2');g.part='body#2';g.box(((bx0+bx1)/2,yb+.20,0),(bx1-bx0-.08,.36,1.30),'blue');g.part='body';sacks(g,[(bx1-.35-i*.36,zc,.17,.34) for i in range(4 if Q<2 else 2) for zc in(-.34,.34)],yb,'rope','body#3')
    if T=='TruckNose':   # sand, or sacks under a cloth, on the bed
        bx0,bx1=x0+.25,.62;yb=1.45;g.part='body#2';g.box(((bx0+bx1)/2,yb+.45,0),(bx1-bx0,.9,2.1),'S:tarp' if 0 else 'blue');g.part='body';tarp(g,(bx0+bx1)/2,yb+.88,0,bx1-bx0,.7,2.15,part='body#2')
        k=g.pick(13,7,4);u,v=np.meshgrid(np.linspace(-1,1,k),np.linspace(-1,1,k),indexing='ij');P=np.stack([(bx0+bx1)/2+u*(bx1-bx0)/2,yb+.55+.55*(1-u**2)*(1-v**2)+.05*np.sin(u*9+v*5),v*1.07],-1);N=unit(np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)));N*=np.where(N[...,1:2]<0,-1,1);o=g.part;g.part='body#3';g.quads(P,N,'S:sand',np.stack([(u+1)/2*.99,(v+1)/2*.99],-1));g.part=o
if __name__=='__main__':
    for n in(CAR if sys.argv[2]=='all' else sys.argv[2].split(',')):make(sys.argv[1],n)
