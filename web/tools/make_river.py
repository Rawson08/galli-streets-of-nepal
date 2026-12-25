# The Tinau: shapes its bed (bars, pools, riffles, side channels), lets water run over it until it is steady, writes public/data/river.bin.
# usage: python tools/make_river.py <bed1.json from tools/river_bed.mjs> <old ribbons, for the middle line> <maps.webp> [folder for pictures]
# the old ribbons: an older river.bin saved as build/river_old.bin ; river_bed.mjs also writes build/keep.json, which is read here. As shipped: folder build, flow 16 (m3/s)
# river.bin (gzip): u32 length + json {x0,z0,w,h (1 m grid), runs per 4 m row}, then planes: ground i16 (1/100 m above plane), level i16 on a 4 m grid, flow i8 x/z on a 2 m grid (1/40 m/s)
import sys,json,gzip,numpy as np
from scipy.ndimage import gaussian_filter as gf,gaussian_filter1d as g1,distance_transform_edt as edt,binary_dilation as bd,binary_closing,binary_opening,label,zoom,map_coordinates
from scipy.spatial import cKDTree
from PIL import Image
H0=np.array(json.load(open(sys.argv[1])),float).reshape(1025,401);
from scipy.ndimage import median_filter;Hm=median_filter(H0,7);H0=np.where(np.abs(H0-Hm)>.7,Hm,H0)   # single points where the map gives the bridge's deck or a pole's foot
h,w=H0.shape;Z,X=np.mgrid[0:h,0:w].astype(float);X-=512;Z-=512
b=gzip.open(sys.argv[2]).read();nv,ni=np.frombuffer(b[:8],'<u4');V=np.frombuffer(b[8:8+nv*16],'<i2').reshape(8,nv).astype(float)
br=np.flatnonzero(np.diff(V[4])<-40)[0]+1
def mid(V):   # the middle of a ribbon: where "metres across" is 0
    o=[]
    for s in np.unique(V[4]):
        q=V[:,V[4]==s];k=np.argsort(q[5]);q=q[:,k]
        if q[5,0]<0<q[5,-1]:o.append([np.interp(0,q[5],q[0])/50,np.interp(0,q[5],q[1])/50])
    return np.array(o)
c=mid(V[:,:br]);cs=mid(V[:,br:]);c=np.r_[[c[0]+(c[0]-c[4])*1.2],c,[c[-1]+(c[-1]-c[-5])*1.2]];cs=np.r_[cs,[cs[-1]+(cs[-1]-cs[-5])]]
def line(c,sm=3):
    c=np.stack([g1(c[:,a],sm,mode='nearest') for a in(0,1)],1);l=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];s=np.arange(0,l[-1],1.);c=np.stack([np.interp(s,l,c[:,a]) for a in(0,1)],1);d=np.gradient(c,axis=0);d/=np.hypot(*d.T)[:,None];return c,d
c,d=line(c);cs,ds=line(cs)
def near(c,d):
    D_,q=cKDTree(c).query(np.c_[X.ravel(),Z.ravel()]);r=np.c_[X.ravel(),Z.ravel()]-c[q];return q.reshape(h,w),(D_*np.sign(r[:,0]*d[q,1]-r[:,1]*d[q,0]+1e-9)).reshape(h,w)
S,T=near(c,d);SS,TS=near(cs,ds)   # metres along, metres to the left (+ = east, looking south)
rng=np.random.RandomState(11)
def fbm(sc,seed,o=3):
    r=np.random.RandomState(seed);a=np.zeros((h,w));k=1.;t=0
    for i in range(o):g=gf(r.randn(h,w),sc/2**i,mode='wrap');a+=g/g.std()*k;t+=k;k*=.5
    return a/t
def n1d(n,sc,seed):r=np.random.RandomState(seed);g=g1(r.randn(n+400),sc)[200:-200];return g/g.std()
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
smin=lambda a,b,k:-np.log(np.exp(-a/k)+np.exp(-b/k))*k
mp=np.asarray(Image.open(sys.argv[3]).convert('L'),float)[2048:3072,:401]/255;mp=np.pad(mp,((0,1),(0,0)),mode='edge')
grey=gf(mp,1.5)>.45
trough=(np.abs(T)<17)|(np.abs(TS)<12)
reg=np.pad(grey|trough,8,mode='edge');reg=binary_opening(binary_closing(reg,iterations=3),iterations=3)[8:-8,8:-8]
l,k=label(reg);reg=l==l[int(c[300,1])+512,int(c[300,0])+512]
reg&=~((X<-352)&(Z<-140))   # the west bank by the bridge keeps its walls
keep=np.zeros(h*w,bool);keep[json.load(open('build/keep.json'))]=True;keep=keep.reshape(h,w)   # houses, and the roads by the Danav, stay on the map's own ground
reg&=~((X<-424)&(np.abs(TS)>=12))   # of the Danav only its channel
rega=reg.copy();reg=reg&~bd(keep,iterations=2);l,k=label(reg);sz=np.bincount(l.ravel());sz[0]=0;reg=np.isin(l,np.flatnonzero(sz>300))&~(X<-462)   # the water is worked out for all of rega, under the road too; the game gets reg; beyond the road the Danav is a ditch between houses, left as the map has it
ins=edt(rega);insg=edt(reg)
# ---- terrace without the trough and without two strips of road that lie across the bed in the map tiles
bad=(np.abs(T)<14)|((Z>-212)&(Z<-188)&(X>-352)&(X<-238))|((Z>156)&(Z<194)&(X>-306)&(X<-218))|((np.abs(TS)<12))
g=~bad;Ht=gf(np.where(g,H0,0),7)/np.maximum(gf(g*1.,7),1e-4);Ht=np.where(gf(g*1.,7)<1e-3,H0,Ht);k=sm(0,5,edt(g));terr=H0*k+Ht*(1-k)
n=len(c);med=np.array([np.median(H0[(S==i)&(np.abs(T)<5)]) if ((S==i)&(np.abs(T)<5)).any() else np.nan for i in range(n)])
zz=c[:,1];ok=~np.isnan(med)&~((zz>-212)&(zz<-186))&~((zz>160)&(zz<192));b0=g1(np.interp(np.arange(n),np.arange(n)[ok],med[ok]),14)
# riffles: the fall of the river is gathered into short steep stretches, with pools between
P=70.;ph=np.maximum.accumulate(np.arange(n)+13*n1d(n,55,3))/P;saw=(ph%1);step=-np.gradient(b0).mean()*P;rif=np.interp(saw,[0,.14,.62,1.],[.42,-.36,-.16,.42])*step*1.05;b1=g1(b0+rif*sm(0,30,np.arange(n)),2.2)
# pools: every riffle is a sill that holds the water back up to the riffle above; how deep the bed lies under that level goes from .45 m on the sill over a scour pool to a long run of a metre and more
sill=np.floor(ph)+1;crest=np.interp((sill*P),np.arange(n),b0);lref=crest+.50;top=np.interp(np.floor(ph)*P,np.arange(n),b0)+.50;lev0=lref+(top-lref)*np.interp(saw,[0,.26],[1,0])
W=14.5+2.4*n1d(n,38,5)+2.*np.cos(ph*2*np.pi);W=np.clip(W,11.5,19);cur=g1(np.gradient(np.unwrap(np.arctan2(d[:,1],d[:,0]))),12)*100;off=np.clip(2.6*n1d(n,45,7),-5,5)
u=(T-off[S])/W[S];sk=np.clip(cur[S]*.9,-.6,.6);ub=np.abs(u)*(1+sk*np.sign(u))   # steep outside, gentle inside of a bend
wob=fbm(5,21)*.16;prof=1.05*sm(.42,1.55,ub+wob*.6)-.16*sm(.5,0,ub);Hc=b1[S]+prof
bend=np.abs(cur);pool=2.0+.5*sm(.15,.7,bend)+.25*n1d(n,80,9);run_=1.12+.16*n1d(n,30,13);dig=np.interp(saw,[0,.20,.27,.38,.50,.64,.80,.93,1.],[0,0,.35,1,1,.25,.0,0,0]);base=np.interp(saw,[0,.20,.31,.78,.92,1.],[.44,.48,1,1,.48,.44]);dep=np.where(base>.46,base*run_,base)*(1-dig)+pool*dig
bz_=np.interp(-246.,c[60:n-60,1],np.arange(60,n-60));q=np.exp(-((np.arange(n)-bz_-3)/15.)**2);dep=np.maximum(dep,2.7*q);dep=g1(np.clip(dep,.40,2.9),2.5)   # a pool under the bridge
sl=np.repeat(np.random.RandomState(4).uniform(-.75,.75,n//70+3),70)[:n];sl=g1(sl,12);Sd=S+np.clip(T,-22,22)*sl[S]+7*fbm(7,61);i0=np.clip(np.floor(Sd).astype(int),0,n-2);fr=np.clip(Sd-i0,0,1);at=lambda a:a[i0]*(1-fr)+a[i0+1]*fr   # riffles lie slanting and ragged over the stream
shp=sm(1.02,.35,ub+wob*.35);up_=1.05*sm(.78,1.55,ub+wob*.6);Hc=at(lev0)-.02-at(dep)*shp+up_   # under water / dry bank
H=smin(terr,np.where(ub>1.6,Hc+(ub-1.6)*2.,Hc),.07)
# side channels over the gravel
def poly(pts,wd,dp):
    global H
    p=np.array(pts,float);cc,dd=line(p[np.linspace(0,len(p)-1,len(p)).astype(int)],.01);cc=np.stack([g1(cc[:,a],9,mode='nearest') for a in(0,1)],1);q=cKDTree(cc).query(np.c_[X.ravel(),Z.ravel()]);dist=q[0].reshape(h,w)/(wd*(1+.35*fbm(9,31)));H=smin(H,b0[S]+dp-.32+1.1*sm(.35,1.8,dist)+np.clip(dist-1.8,0,9)*2,.06)
poly([(-228,-432),(-214,-402),(-222,-365),(-242,-325),(-262,-300),(-282,-288)],3.4,.02)
poly([(-322,-196),(-296,-172),(-286,-140),(-290,-105),(-312,-78),(-336,-64),(-354,-50)],3.6,.05)
poly([(-338,0),(-306,6),(-284,40),(-274,80),(-276,112),(-292,132)],3.8,.10)
poly([(-262,215),(-232,240),(-214,285),(-206,330),(-216,385),(-240,425)],4.0,.08)
# long bars in the stream
for i in range(24,n-20,1):
    if (i-24)%41:continue
    r=rng.rand
    if dep[min(n-1,i+4)]>.8 and r()<.85:continue
    L=8+9*r();wd=2.2+2.0*r();o=off[i]+(r()-.5)*1.1*W[i];ii=i+int(8*r());q=((S-ii)/L)**2+((T-o)/wd)**2;q=np.sqrt(q)+wob*.9;H=np.where(q<1.7,np.maximum(H,b0[S]+(.52+.24*r())+.10*wob-.75*sm(.15,1.7,q)-3*sm(1.2,1.7,q)),H) if r()<.8 else H
H+=(fbm(3.2,41)*.030+fbm(1.1,43,1)*.018)*sm(0,3,ins)
H=np.where(((X+284.6)/4.6)**8+((Z+222)/7.5)**8<1.4,np.maximum(H0,6.4),H)   # the washing place stays as it is
for px,pz in((-277.47,-244.88),(-239.45,-241.19),(-199.19,-237.27)):k=sm(3,6,np.hypot(X-px,Z-pz));H=H*k+H0*(1-k)
# the Danav bridge and everything west of the split: only a smooth trough
k=sm(-355,-385,X)*(Z<60)*(Z>-90);bs=np.array([np.median(H0[(SS==i)&(np.abs(TS)<4)]) for i in range(len(cs))]);q=~np.isnan(bs);bs=np.interp(np.arange(len(bs)),np.arange(len(bs))[q],bs[q]);bs=np.minimum.accumulate(g1(bs,4));Hd=np.minimum(H0,bs[SS]+.95*sm(.35,1.3,np.abs(TS)/8+wob*.4));H=H*(1-k)+np.where(np.abs(T)<W[S]*1.5,np.minimum(H,Hd),Hd)*k
# scour round the pier that stands in the edge of the stream
q=np.hypot(X+277.47,Z+244.88);H=np.minimum(H,np.where(q<8,b0[S]+.5-1.9*sm(8,2.5,q),99))
print('depth along',' '.join(f'{v:.1f}' for v in dep[::12]),'at bridge',dep[int(bz_)],flush=True)
def finish(H,ins):
    k=sm(0,5,ins);H=H0*(1-k)+H*k
    # a bank a person can always walk up: nowhere steeper than 1:1.1 inside the region
    for _ in range(60):
        for ax in(0,1):
            for s in(1,-1):
                q=np.roll(H,s,ax);q[(0 if s>0 else -1) if ax==0 else slice(None),(0 if s>0 else -1) if ax==1 else slice(None)]=99;H=np.where((ins>1),np.minimum(H,q+.62),H)
    return H
Hg=finish(H,insg);H=finish(H,ins)
print('nan',np.isnan(H).sum(),'steepest',max(np.abs(np.diff(H,axis=0))[ins[1:]>1].max(),np.abs(np.diff(H,axis=1))[ins[:,1:]>1].max()),flush=True)
for ax,nm in((0,'z'),(1,'x')):
    q=np.abs(np.diff(H,axis=ax));q=np.where(ins[1:] >1 if ax==0 else ins[:,1:]>1,q,0);i=np.argwhere(q>.9);print('steeper than .9 along',nm,len(i),[(int(x)-512,int(z)-512) for z,x in i[::max(1,len(i)//10)]],flush=True)
if len(sys.argv)>6:sys.exit()   # only the shape
# ---- water: shallow water with friction (Bates 2010) until it is steady
def run(Q,secs,k=1,D=None):   # k = metres per cell
    zb=H[::k,::k].astype('f4');rg=rega[::k,::k]|(np.abs(T[::k,::k])<16);t_=T[::k,::k];zb=np.where(rg,zb,np.maximum(zb,H0[::k,::k])+2);hh,ww=zb.shape;dt=.11*k;g=9.81
    if D is None:D=np.clip(lev0[S[::k,::k]]-zb,0,None)*(np.abs(t_)<15)
    qx=np.zeros((hh,ww+1),'f4');qz=np.zeros((hh+1,ww),'f4');nn=.042**2;src=np.zeros((hh,ww),'f4');ks=np.flatnonzero(np.abs(t_[1])<7);src[1:3,ks]=Q/(2*len(ks)*k*k);kd=(X[::k,::k]<-506)&(np.abs(TS[::k,::k])<4)&rg;src[kd]=.7/(max(kd.sum(),1)*k*k)   # and the small Danav
    bx=np.maximum(zb[:,1:],zb[:,:-1]);bz=np.maximum(zb[1:],zb[:-1])
    for it in range(int(secs/dt)):
        e=zb+D
        for q,bb,A,B in((qx[:,1:-1],bx,e[:,1:],e[:,:-1]),(qz[1:-1],bz,e[1:],e[:-1])):
            hf=np.clip(np.maximum(A,B)-bb,0,None);hh_=np.maximum(hf,.01);q0=q.copy();q0[1:-1,1:-1]=.86*q[1:-1,1:-1]+.035*(q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:]);v=(q0-g*hf*dt*np.clip((A-B)/k,-.25,.25))/(1+g*dt*nn*np.abs(q)/(hh_*hh_*np.cbrt(hh_)));m=hf*np.sqrt(g*hh_)*1.1;q[...]=np.where(hf>.005,np.clip(v,-m,m),0)
        qz[-1]=np.maximum(0,qz[-2]);qx[:,0]=np.minimum(0,qx[:,1])
        o=(np.clip(qx[:,1:],0,None)-np.clip(qx[:,:-1],None,0)+np.clip(qz[1:],0,None)-np.clip(qz[:-1],None,0))*dt/k;f=np.minimum(1,D/np.maximum(o,1e-6))   # never more than there is
        fx=np.ones((hh,ww+2),'f4');fx[:,1:-1]=f;qx*=np.where(qx>0,fx[:,:-1],fx[:,1:]);fz=np.ones((hh+2,ww),'f4');fz[1:-1]=f;qz*=np.where(qz>0,fz[:-1],fz[1:])
        D=np.clip(D+dt*((qx[:,:-1]-qx[:,1:]+qz[:-1]-qz[1:])/k+src),0,None)
    ux=(qx[:,:-1]+qx[:,1:])/2/np.maximum(D,.05);uz=(qz[:-1]+qz[1:])/2/np.maximum(D,.05);sp=np.hypot(ux,uz);print('Q',Q,'wet m2',(D>.03).sum()*k*k,'mean depth',D[D>.03].mean(),'max',D.max(),'speed',sp[D>.05].mean(),np.percentile(sp[D>.05],98),'out',qz[-1].sum()*k,-qx[:,0].sum()*k,flush=True);return D,ux,uz
Q=float(sys.argv[5]) if len(sys.argv)>5 else 7.
D,ux,uz=run(Q,1800,2);e=np.repeat(np.repeat(D,2,0),2,1)[:h,:w];D,ux,uz=run(Q,150,1,e.astype('f4'));D=D.astype(float)
wet=D>.03;l,k=label(wet);sz=np.bincount(l.ravel());sz[0]=0;wet=np.isin(l,np.flatnonzero(sz>60));e=H+D
m=wet*1.;lev=e.copy();L=np.where(wet,e,0)
for sc in(1.2,3,8,20):   # carry the level on past the shore
    a=gf(L*m,sc);q=gf(m,sc);new=a/np.maximum(q,1e-9);f=(m<.5)&(q>.02);L=np.where(f,new,L);m=np.where(f,1.,m)
L=np.where(m>.5,L,H-3);L=gf(L,1.2)
H=np.maximum(Hg,L+.12-np.clip(insg-2,0,99)*.25)   # along the outer edge the land always stands above the water, so that the water ends on a bank and never on a line
reach=bd(wet,iterations=9)&reg
out=sys.argv[4]
hs=np.clip(150+110*(np.roll(H,1,0)-np.roll(H,-1,0)+np.roll(H,1,1)-np.roll(H,-1,1)),0,255);im=np.stack([hs*.95,hs*.88,hs*.8],-1);im[~reg]=im[~reg]*.45+90
dp=np.clip((L-H)/2.5,0,1)[...,None];sp=np.clip(np.hypot(ux,uz)-1.0,0,1)[...,None];wt=(L>H)&bd(wet,iterations=2);col=np.array([90,140,150])*(1-dp*.85)*(1-sp)+255*sp;im=np.where(wt[...,None],col,im);Image.fromarray(im.clip(0,255).astype('uint8')).resize((802,2050)).save(out+'/river_map.png')
np.savez_compressed(out+'/river.npz',H=H,L=L,ux=ux,uz=uz,wet=wet,reg=reg,D=D)
# ---- file. region in 4 m cells: runs of columns per row
R4=reg[:1024,:400].reshape(256,4,100,4).any((1,3));R4=bd(R4)&~bd(keep)[:1024,:400].reshape(256,4,100,4).any((1,3));use=np.repeat(np.repeat(R4,4,0),4,1);use=np.pad(use,((0,1),(0,1)));use=bd(use,iterations=1)
rows=[]
for r in R4:
    f=np.flatnonzero(np.diff(np.r_[0,r*1,0]));rows.append(f.tolist())
Gq=np.round(H*100).astype(int);big=lambda a,d1:np.diff(a,axis=1,prepend=0)
def pack(a,use):a=np.where(use,a,0);f=a[use];return np.diff(f,prepend=0)
Lq=np.round(L*200).astype(int)[::4,::4];u4=bd(use[::4,::4]);v2=lambda a:np.clip(np.round(gf(np.where(wet,a,0),1.)*40),-127,127).astype(int)[::2,::2];wu=bd(wet[::2,::2],iterations=2)
# deltas against the row above keep the numbers small
def up(a,u):
    a=a.copy();p=np.zeros_like(a);p[1:]=a[:-1];pl=np.zeros_like(a);pl[:,1:]=a[:,:-1];uu=np.zeros_like(u);uu[1:]=u[:-1];ul=np.zeros_like(u);ul[:,1:]=u[:,:-1];ud=np.zeros_like(u);ud[1:,1:]=u[:-1,:-1];pd=np.zeros_like(a);pd[1:,1:]=a[:-1,:-1];pr=np.where(uu&ul&ud,p+pl-pd,np.where(uu,p,np.where(ul,pl,0)));return (a-pr)[u]
def b16(a):a=a.astype('<i2');q=a.astype('<u2');z=((a.astype(int)<<1)^(a.astype(int)>>15))&65535;return (z&255).astype('u1').tobytes()+(z>>8).astype('u1').tobytes()
wm=np.packbits(wu.ravel()).tobytes()
head=json.dumps({'w':w,'h':h,'rows':rows},separators=(',',':')).encode();head+=b' '*(-len(head)%4)
raw=np.array([len(head)],'<u4').tobytes()+head+b16(up(Gq,use))+b16(up(Lq,u4))+wm+(v2(ux)[wu]).astype('i1').tobytes()+(v2(uz)[wu]).astype('i1').tobytes()
z=gzip.compress(raw,9,mtime=0);open('public/data/river.bin','wb').write(z);print('cells',use.sum(),'levels',u4.sum(),'raw',len(raw),'file',len(z))
