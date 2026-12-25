# The whole Tinau, z -1280..1024, in pieces of 512 m: public/data/river/{i}.bin, i = floor(z/512). The middle (z -500..500) is taken as tools/make_river.py made it (build/river.npz); the ends are shaped and
# filled with water here in the same way and run over into it. usage: python tools/make_river_long.py <heights.npz from tools/river_heights.py> <river.npz of the middle> <folder for pictures> [n|s|x: only the shape of one end | cut: only write the files]
# A piece (gzip): u32 length + json {x0,z0,w,h (1 m grid), rows: runs of 4 m cells}, then planes: ground i16 (1/100 m), level i16 on a 4 m grid (1/200 m), flow i8 x/z on a 2 m grid (1/40 m/s). Neighbours share their border row
import sys,json,gzip,os,numpy as np
from scipy.ndimage import gaussian_filter as gf,gaussian_filter1d as g1,distance_transform_edt as edt,binary_dilation as bd,binary_closing,binary_opening,label
from scipy.spatial import cKDTree
from PIL import Image
XA,XB,ZA,ZB=-512,-48,-1280,1024   # the strip of the map that holds the river
A=np.load(sys.argv[1]);x0,z0=int(A['x0']),int(A['z0']);cut=lambda a,za=ZA,zb=ZB,xa=XA,xb=XB:a[za-z0:zb-z0+1,xa-x0:xb-x0+1]
out=sys.argv[3];mode=sys.argv[4] if len(sys.argv)>4 else ''
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));smin=lambda a,b,k:-np.log(np.exp(-a/k)+np.exp(-b/k))*k
# the stream before it was shaped: points down the middle of the map's own channel
NOR=[(-127,-1300),(-131,-1220),(-136,-1160),(-126,-1080),(-127,-1020),(-130,-970),(-147,-930),(-166,-860),(-172,-780),(-179,-680),(-186,-580),(-209,-500),(-234,-450),(-247,-420),(-262,-380)]
SOU=[(-225,395),(-230,425),(-235,460),(-239,500),(-248,540),(-263,600),(-280,660),(-300,720),(-318,775),(-345,830),(-375,880),(-404,920),(-440,970),(-484,1024),(-500,1044)]
def line(c,s1=3):
    c=np.array(c,float);l=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];s=np.arange(0,l[-1],1.);c=np.stack([g1(np.interp(s,l,c[:,a]),s1,mode='nearest') for a in(0,1)],1);d=np.gradient(c,axis=0);d/=np.hypot(*d.T)[:,None];return c,d
def n1d(n,sc,seed):r=np.random.RandomState(seed);g=g1(r.randn(n+400),sc)[200:-200];return g/g.std()
O=np.load(sys.argv[2])
def end(nm,pts,za,zb,xa,xb,join,strips,side,Q,seed):   # join = the 40 m of z over which this end goes over into the middle
    H0=cut(A['H'],za,zb,xa,xb).astype(float);h,w=H0.shape;Z,X=np.mgrid[za:zb+1,xa:xb+1].astype(float);bed=cut(A['RB'],za,zb,xa,xb)/255.;keep=cut(A['HS']|A['RD'],za,zb,xa,xb)
    def near(c,d):
        D_,q=cKDTree(c).query(np.c_[X.ravel(),Z.ravel()]);r=np.c_[X.ravel(),Z.ravel()]-c[q];return q.reshape(h,w),(D_*np.sign(r[:,0]*d[q,1]-r[:,1]*d[q,0]+1e-9)).reshape(h,w)
    def fbm(sc,sd,o=3):
        r=np.random.RandomState(sd+seed);a=np.zeros((h,w));k=1.;t=0
        for i in range(o):g=gf(r.randn(h,w),sc/2**i,mode='wrap');a+=g/g.std()*k;t+=k;k*=.5
        return a/t
    rib,rd=line(pts,12);SR,TR=near(rib,rd);strip=np.zeros((h,w),bool)
    for a,b in strips:strip|=(Z>a)&(Z<b)
    keep=keep&~(strip&(gf(bed,(14,1))>.2));grey=gf(np.where(strip,1.*(np.abs(TR)<60)*(gf(bed,(14,1))>.3),bed),1.5)>.45;reg=np.pad(grey|(np.abs(TR)<15),8,mode='edge');reg=binary_opening(binary_closing(reg,iterations=4),iterations=3)[8:-8,8:-8];l,k=label(reg);m=rib[len(rib)//2];reg=l==l[int(m[1])-za,int(m[0])-xa]
    # the stream wanders in its bed: the map has it straight along one side
    lo=np.full(h,np.nan);hi=lo.copy()
    for j in range(h):
        f=np.flatnonzero(reg[j])
        if len(f):lo[j],hi[j]=f[0]+xa,f[-1]+xa
    lo,hi=(g1(np.interp(np.arange(h),np.flatnonzero(~np.isnan(a)),a[~np.isnan(a)]),14) for a in(lo,hi));zz=np.clip(rib[:,1]-za,0,h-1);l_,h_=np.interp(zz,np.arange(h),lo),np.interp(zz,np.arange(h),hi);n=len(rib);jo=sum(join)/2;free=sm(20,150,np.abs(rib[:,1]-jo))
    t=(l_+h_)/2+np.clip(.62*n1d(n,52,3+seed),-1,1)*np.maximum((h_-l_)/2-20,0)*.95;c=rib.copy();c[:,0]+=free*(t-c[:,0]);c,d=line(c,10);S,T=near(c,d);n=len(c)
    rega=reg|(np.abs(T)<17);reg=rega&~bd(keep,iterations=2);l,k=label(reg);sz=np.bincount(l.ravel());sz[0]=0;reg=np.isin(l,np.flatnonzero(sz>300));ins=edt(np.pad(rega,1,mode='edge'))[1:-1,1:-1];insg=edt(np.pad(reg,1,mode='edge'))[1:-1,1:-1]
    bad=(np.abs(TR)<15)|strip&rega;g=~bad;Ht=gf(np.where(g,H0,0),7)/np.maximum(gf(g*1.,7),1e-4);Ht=np.where(gf(g*1.,7)<1e-3,H0,Ht);k=sm(0,5,edt(g));terr=H0*k+Ht*(1-k);k=sm(3,9,ins);terr=terr*(1-k)+gf(terr,4)*k
    med=np.array([np.median(H0[(SR==i)&(np.abs(TR)<5)&~strip]) if ((SR==i)&(np.abs(TR)<5)&~strip).any() else np.nan for i in range(len(rib))]);ok=~np.isnan(med);bz=lambda z:np.interp(z,rib[ok,1],med[ok]);b0=g1(bz(c[:,1]),22)
    P=70.;ph=np.maximum.accumulate(np.arange(n)+13*n1d(n,55,3+seed))/P;saw=ph%1;step=-np.gradient(b0).mean()*P;sill=np.floor(ph)+1;crest=np.interp(sill*P,np.arange(n),b0);lref=crest+.50;top=np.interp(np.floor(ph)*P,np.arange(n),b0)+.50;lev0=lref+(top-lref)*np.interp(saw,[0,.26],[1,0])
    W=np.clip(14.5+2.4*n1d(n,38,5+seed)+2.*np.cos(ph*2*np.pi),11.5,19);cur=g1(np.gradient(np.unwrap(np.arctan2(d[:,1],d[:,0]))),12)*100;off=np.clip(2.6*n1d(n,45,7+seed),-5,5);u=(T-off[S])/W[S];sk=np.clip(cur[S]*.9,-.6,.6);ub=np.abs(u)*(1+sk*np.sign(u));wob=fbm(5,21)*.16
    pool=2.0+.5*sm(.15,.7,np.abs(cur))+.25*n1d(n,80,9+seed);run_=1.12+.16*n1d(n,30,13+seed);dig=np.interp(saw,[0,.20,.27,.38,.50,.64,.80,.93,1.],[0,0,.35,1,1,.25,.0,0,0]);base=np.interp(saw,[0,.20,.31,.78,.92,1.],[.44,.48,1,1,.48,.44]);dep=g1(np.clip(np.where(base>.46,base*run_,base)*(1-dig)+pool*dig,.40,2.9),2.5)
    sl=g1(np.repeat(np.random.RandomState(4+seed).uniform(-.75,.75,n//70+3),70)[:n],12);Sd=S+np.clip(T,-22,22)*sl[S]+7*fbm(7,61);i0=np.clip(np.floor(Sd).astype(int),0,n-2);fr=np.clip(Sd-i0,0,1);at=lambda a:a[i0]*(1-fr)+a[i0+1]*fr
    Hc=at(lev0)-.02-at(dep)*sm(1.02,.35,ub+wob*.35)+1.05*sm(.78,1.55,ub+wob*.6);H=smin(terr,np.where(ub>1.6,Hc+(ub-1.6)*2.,Hc),.07);rng=np.random.RandomState(11+seed)
    for p,wd,dp in side:
        cc,_=line(p,9);q=cKDTree(cc).query(np.c_[X.ravel(),Z.ravel()])[0].reshape(h,w)/(wd*(1+.35*fbm(9,31)));H=smin(H,b0[S]+dp-.32+1.1*sm(.35,1.8,q)+np.clip(q-1.8,0,9)*2,.06)
    for i in range(24,n-20,41):
        r=rng.rand
        if dep[min(n-1,i+4)]>.8 and r()<.85:continue
        L=8+9*r();wd=2.2+2.0*r();o=off[i]+(r()-.5)*1.1*W[i];ii=i+int(8*r());q=np.sqrt(((S-ii)/L)**2+((T-o)/wd)**2)+wob*.9;H=np.where(q<1.7,np.maximum(H,b0[S]+(.52+.24*r())+.10*wob-.75*sm(.15,1.7,q)-3*sm(1.2,1.7,q)),H)
    j=np.zeros((h,w),bool);j[1:]|=np.abs(np.diff(S,axis=0))>7;j[:,1:]|=np.abs(np.diff(S,axis=1))>7;k=gf(bd(j,iterations=4)*1.,2);H=H*(1-k)+gf(H,3)*k   # inside a tight bend, where the nearest point of the middle line jumps
    H+=(fbm(3.2,41)*.030+fbm(1.1,43,1)*.018)*sm(0,3,ins)
    def finish(H,ins):
        k=sm(0,5,ins);H=H0*(1-k)+H*k
        for _ in range(60):
            for ax in(0,1):
                for s in(1,-1):
                    q=np.roll(H,s,ax);q[(0 if s>0 else -1) if ax==0 else slice(None),(0 if s>0 else -1) if ax==1 else slice(None)]=99;H=np.where((ins>1),np.minimum(H,q+.62),H)
        return H
    Hg=finish(H,insg);H=finish(H,ins)   # the water is worked out for the whole bed; the game's bed ends in front of roads and houses
    # over into the middle
    ja,jb=join;k=sm(ja,jb,Z);Om=np.full((h,w),np.nan);Ol=Om.copy();Or=np.zeros((h,w),bool);a,b=max(za,-500),min(zb,500);oh=O['H'][a+512:b+513];n_=min(w,-112-xa+1);Om[a-za:b-za+1,:n_]=oh[:,xa+512:xa+512+n_];Or[a-za:b-za+1,:n_]=O['reg'][a+512:b+513,xa+512:xa+512+n_];Ow=np.isnan(Om);Om[Ow]=H0[Ow];H=H*(1-k)+Om*k;Hg=Hg*(1-k)+Om*k;reg=np.where(k>.5,Or,reg);rega|=Or&(k>0)
    print(nm,'depth along',' '.join(f'{v:.1f}' for v in dep[::12]),'nan',np.isnan(H).sum(),'keep in bed',(rega&bd(keep,iterations=2)).sum(),flush=True)
    R=dict(H=H,H0=H0,reg=reg,za=za,zb=zb,xa=xa,xb=xb)
    if mode in('n','s','x'):pic(H,H*0-99,reg,reg*0>1,0*H,out+f'/end_{nm}.png');return
    def run(Q,secs,k,D=None):
        zb_=H[::k,::k].astype('f4');rg=rega[::k,::k];t_=T[::k,::k];zb_=np.where(rg,zb_,np.maximum(zb_,H0[::k,::k])+2);hh,ww=zb_.shape;dt=.11*k;g=9.81
        if D is None:D=(np.clip(lev0[S[::k,::k]]-zb_,0,None)*(np.abs(t_)<15)).astype('f4')
        qx=np.zeros((hh,ww+1),'f4');qz=np.zeros((hh+1,ww),'f4');nn=.042**2;src=np.zeros((hh,ww),'f4');row=zb_[1]+99*(~rg[1]);ks=np.argsort(row)[:14//k];src[1:3,ks]=Q/(2*len(ks)*k*k);bx=np.maximum(zb_[:,1:],zb_[:,:-1]);bz_=np.maximum(zb_[1:],zb_[:-1])
        for it in range(int(secs/dt)):
            e=zb_+D
            for q,bb,A_,B_ in((qx[:,1:-1],bx,e[:,1:],e[:,:-1]),(qz[1:-1],bz_,e[1:],e[:-1])):
                hf=np.clip(np.maximum(A_,B_)-bb,0,None);hh_=np.maximum(hf,.01);q0=q.copy();q0[1:-1,1:-1]=.86*q[1:-1,1:-1]+.035*(q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:]);v=(q0-g*hf*dt*np.clip((A_-B_)/k,-.25,.25))/(1+g*dt*nn*np.abs(q)/(hh_*hh_*np.cbrt(hh_)));m=hf*np.sqrt(g*hh_)*1.1;q[...]=np.where(hf>.005,np.clip(v,-m,m),0)
            qz[-1]=np.maximum(0,qz[-2]);qx[:,0]=np.minimum(0,qx[:,1])
            o=(np.clip(qx[:,1:],0,None)-np.clip(qx[:,:-1],None,0)+np.clip(qz[1:],0,None)-np.clip(qz[:-1],None,0))*dt/k;f=np.minimum(1,D/np.maximum(o,1e-6));fx=np.ones((hh,ww+2),'f4');fx[:,1:-1]=f;qx*=np.where(qx>0,fx[:,:-1],fx[:,1:]);fz=np.ones((hh+2,ww),'f4');fz[1:-1]=f;qz*=np.where(qz>0,fz[:-1],fz[1:]);D=np.clip(D+dt*((qx[:,:-1]-qx[:,1:]+qz[:-1]-qz[1:])/k+src),0,None)
        ux=(qx[:,:-1]+qx[:,1:])/2/np.maximum(D,.05);uz=(qz[:-1]+qz[1:])/2/np.maximum(D,.05);print(nm,'wet m2',(D>.03).sum()*k*k,'mean',D[D>.03].mean(),'max',D.max(),'out',qz[-1].sum()*k,-qx[:,0].sum()*k,flush=True);return D,ux,uz
    D,ux,uz=run(Q,1800,2);e=np.repeat(np.repeat(D,2,0),2,1)[:h,:w];D,ux,uz=run(Q,150,1,e.astype('f4'));D=D.astype(float);wet=D>.03;l,_=label(wet);sz=np.bincount(l.ravel());sz[0]=0;wet=np.isin(l,np.flatnonzero(sz>60));e=H+D;m=wet*1.;L=np.where(wet,e,0)
    for sc in(1.2,3,8,20):a=gf(L*m,sc);q=gf(m,sc);new=a/np.maximum(q,1e-9);f=(m<.5)&(q>.02);L=np.where(f,new,L);m=np.where(f,1.,m)
    L=gf(np.where(m>.5,L,H-3),1.2);H=np.where(k>.5,H,np.maximum(Hg,L+.12-np.clip(insg-2,0,99)*.25));R.update(H=H,L=L,ux=ux,uz=uz,wet=wet);np.savez_compressed(out+f'/river_{nm}.npz',**R);pic(H,L,reg,wet,np.hypot(ux,uz),out+f'/end_{nm}.png')
def pic(H,L,reg,wet,sp,f):
    hs=np.clip(150+110*(np.roll(H,1,0)-np.roll(H,-1,0)+np.roll(H,1,1)-np.roll(H,-1,1)),0,255);im=np.stack([hs*.95,hs*.88,hs*.8],-1);im[~reg]=im[~reg]*.45+90;dp=np.clip((L-H)/2.5,0,1)[...,None];s=np.clip(sp-1.0,0,1)[...,None];col=np.array([90,140,150])*(1-dp*.85)*(1-s)+255*s;im=np.where(((L>H)&bd(wet,iterations=2))[...,None],col,im);h,w=H.shape;Image.fromarray(im.clip(0,255).astype('uint8')).resize((w*2,h*2)).save(f)
if mode!='cut':
    if mode!='s':end('n',NOR,-1280,-400,-300,-48,(-500,-460),[(-686,-666),(-1140,-1120)],[([(-100,-1110),(-88,-1080),(-92,-1040),(-108,-1005),(-124,-985)],3.2,.06),([(-140,-840),(-124,-800),(-122,-740),(-136,-690),(-160,-655)],3.4,.05)],16,100)
    if mode!='n':end('s',SOU,400,1024,-512,-130,(500,460),[],[([(-196,470),(-184,520),(-186,580),(-206,640),(-236,690)],3.8,.08),([(-290,680),(-250,720),(-236,780),(-262,840),(-310,890)],3.6,.10),([(-330,900),(-318,950),(-350,1000),(-400,1030)],3.4,.08)],16,200)
    if mode in('n','s','x'):sys.exit()
# ---- everything together
H=cut(A['H']).astype(float).copy();h,w=H.shape;L=H-3;ux=np.zeros((h,w));uz=ux.copy();wet=np.zeros((h,w),bool);reg=wet.copy();Z=np.arange(ZA,ZB+1)[:,None]*np.ones((1,w))
s=np.s_[-512-ZA:512-ZA+1,:401];H0m=H[s].copy();q=O['reg'];k=sm(0,5,edt(q));H[s]=np.where(q,O['H']*k+H0m*(1-k),H[s]);L[s]=O['L'];ux[s]=O['ux'];uz[s]=O['uz'];wet[s]=O['wet'];reg[s]=q
for nm,(ja,jb),jh in(('n',(-476,-464),-460),('s',(428,416),416)):   # the water changes over on a riffle, where both runs agree; the bed is already one
    R=np.load(out+f'/river_{nm}.npz');za,zb,xa,xb=(int(R[k]) for k in('za','zb','xa','xb'));s=np.s_[za-ZA:zb-ZA+1,xa-XA:xb-XA+1];k=sm(ja,jb,Z[s]);mid=k>=1;ours=Z[s]<jh if nm=='n' else Z[s]>jh
    dl=np.abs(R['L']-L[s])[(k>0)&(k<1)&R['wet']&wet[s]];print(nm,'levels differ at the join by',np.percentile(dl,[50,95]).round(3))
    H[s]=np.where(ours,R['H'],H[s])
    for a,b in((L,R['L']),(ux,R['ux']),(uz,R['uz'])):a[s]=np.where(mid,a[s],a[s]*k+b*(1-k))
    wet[s]=np.where(k>.5,wet[s],R['wet']);reg[s]=np.where(k>.5,reg[s],R['reg'])
reg[:, -4:]=False;keep=cut(A['HS']|A['RD']);np.savez_compressed(out+'/river_all.npz',H=H,L=L,wet=wet,reg=reg,ux=ux,uz=uz);pic(H,L,reg,wet,np.hypot(ux,uz),out+'/river_all.png')
# single points that stand out of the bed or sink into it by more than 1 m (left over between kept and new ground)
from scipy.ndimage import median_filter
for _ in range(3):
    M=median_filter(H,5);alone=sum(np.roll(H,(a,b),(0,1))>H-1 for a in(-1,0,1) for b in(-1,0,1))<4;bad=reg&(np.abs(H-M)>1)|alone&(H-M>1.5);   # and those that a bridge left in the map
    print('spikes',int(bad.sum()));H=np.where(bad,M,H)
for a,b in((-686,-666),(-1140,-1120)):keep[a-ZA:b-ZA]&=~reg[a-ZA:b-ZA]
R4=reg[:h-1,:w-1].reshape((h-1)//4,4,(w-1)//4,4).any((1,3));R4=bd(R4)&~bd(keep)[:h-1,:w-1].reshape((h-1)//4,4,(w-1)//4,4).any((1,3))
old=O['reg'];q=json.load(open(out+'/rows_mid.json')) if os.path.exists(out+'/rows_mid.json') else None
if q:   # the middle keeps the cells it had
    M=np.zeros((256,(w-1)//4),bool)
    for j,r in enumerate(q):
        for a,b in zip(r[::2],r[1::2]):M[j,a:b]=1
    R4[(-496-ZA)//4:(496-ZA)//4]=M[4:252]
Gq=np.round(H*100).astype(int);Lq=np.round(L*200).astype(int);v2=lambda a:np.clip(np.round(gf(np.where(wet,a,0),1.)*40),-127,127).astype(int);UX,UZ=v2(ux),v2(uz);WU=bd(wet[::2,::2],iterations=2)
def up(a,u):
    a=a.copy();p=np.zeros_like(a);p[1:]=a[:-1];pl=np.zeros_like(a);pl[:,1:]=a[:,:-1];uu=np.zeros_like(u);uu[1:]=u[:-1];ul=np.zeros_like(u);ul[:,1:]=u[:,:-1];ud=np.zeros_like(u);ud[1:,1:]=u[:-1,:-1];pd=np.zeros_like(a);pd[1:,1:]=a[:-1,:-1];pr=np.where(uu&ul&ud,p+pl-pd,np.where(uu,p,np.where(ul,pl,0)));return (a-pr)[u]
def b16(a):a=a.astype('<i2');z=((a.astype(int)<<1)^(a.astype(int)>>15))&65535;return (z&255).astype('u1').tobytes()+(z>>8).astype('u1').tobytes()
DECKS=[[-206,-678,-118,-669.5,2.3]]   # the footbridge in the north
os.makedirs('public/data/river',exist_ok=True)
for i in range(-3,2):
    zp=i*512;a=max(zp,ZA);b=min(zp+512,ZB);c4=R4[(a-ZA)//4:(b-ZA)//4];rows=[]
    for r in c4:rows.append(np.flatnonzero(np.diff(np.r_[0,r*1,0])).tolist())
    n=b-a;use=np.zeros((n+1,w),bool);use[:n,:w-1]=np.repeat(np.repeat(c4,4,0),4,1);use=bd(use);s=np.s_[a-ZA:b-ZA+1];u4=bd(use[::4,::4]);wu=WU[s][::1] if 0 else WU[(a-ZA)//2:(b-ZA)//2+1]
    head=json.dumps({'x0':XA,'z0':a,'w':w,'h':n+1,'decks':[d for d in DECKS if a<=d[1]<b],'rows':rows},separators=(',',':')).encode();head+=b' '*(-len(head)%4)
    raw=np.array([len(head)],'<u4').tobytes()+head+b16(up(Gq[s],use))+b16(up(Lq[s][::4,::4],u4))+np.packbits(wu.ravel()).tobytes()+UX[s][::2,::2][wu].astype('i1').tobytes()+UZ[s][::2,::2][wu].astype('i1').tobytes();z=gzip.compress(raw,9,mtime=0);open(f'public/data/river/{i}.bin','wb').write(z);print('piece',i,'z',a,b,'cells',int(c4.sum()),'raw',len(raw),'file',len(z),flush=True)
