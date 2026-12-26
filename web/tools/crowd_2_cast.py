"""Crowd, step 2: put together the cast (body of one, head of another, sari, skin and hair tones), one picture per person. usage: python -I crowd_2_cast.py <raw> <rocketbox> <out>
Alpha of the picture says what a texel is: 0 hole, 110 hair, 135 as painted, 160 skin, 208 lower cloth (tinted), 255 upper cloth (tinted).
Also makes the sheet of faces (5 x 5): 22 faces as light and dark against plain skin, then beards, glasses, tika and masks as black and white."""
import sys,os,glob,json,numpy as np
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
from PIL import Image,ImageDraw,ImageFilter
RAW,RB,O=sys.argv[1:4];os.makedirs(O,exist_ok=True);A=1024;BODY=(0,0,560,1024);HEAD=(568,0,1024,640);HAIR=(568,648,1024,840);EXTRA=(568,848,1024,1024)
TAN=(172,124,94);BROWN=(146,100,74);FAIR=(194,144,114)
# name, sex, body from, head from, hem height (above = upper cloth), skin, options
CAST=[('hoodie','m','Male_Adult_17','Male_Adult_17',.92,None,{}),
 ('shirt','m','Male_Adult_08','Male_Adult_07',.93,TAN,{'hair':.45}),
 ('blazer','m','Male_Adult_07','Male_Adult_14',.86,TAN,{'hair':.8}),
 ('kurta','m','Male_Adult_15','Male_Adult_11',.52,BROWN,{'hair':.45}),
 ('tshirt','m','Male_Adult_09','Male_Adult_09',.93,TAN,{'hair':.7}),
 ('halfshirt','m','Male_Adult_11','Male_Adult_02',.92,BROWN,{'hair':.4}),
 ('student','m','Business_Male_07','Male_Adult_09',.98,TAN,{'hair':.6}),
 ('denim','m','Wood_Male_01','Wood_Male_01',.98,None,{}),
 ('uncle','m','Male_Adult_14','Male_Adult_08',.98,BROWN,{'hair':.35}),
 ('kurti','f','Female_Adult_01','Female_Adult_03',.45,TAN,{'hair':.8,'kurta':1}),
 ('sari','f','Female_Adult_08','Female_Adult_11',1.02,TAN,{'sari':1,'hair':.7}),
 ('jacket','f','Female_Adult_14','Female_Adult_12',.86,FAIR,{'hair':.6}),
 ('cardigan','f','Female_Adult_09','Female_Adult_09',.80,TAN,{'hair':.55}),
 ('blouse','f','Female_Adult_01','Female_Adult_05',.88,TAN,{'hair':.8}),
 ('shawl','f','Female_Adult_06','Female_Adult_06',.45,TAN,{}),
 ('sari2','f','Female_Adult_08','Female_Adult_09',1.02,BROWN,{'sari':1,'hair':.5}),
 ('boy','cm','Male_Child_01','Male_Child_01',.80,TAN,{'hair':.6}),
 ('girl','cf','Female_Child_01','Female_Child_01',.80,TAN,{'blond':1})]
ONLY=sys.argv[4:]   # names, 'faces', or 'join' (puts the lists together); nothing = everything at once
BN=['Pelvis','Spine','Spine1','Spine2','Neck','Head']+[f'{s} {b}' for s in 'LR' for b in ['Clavicle','UpperArm','Forearm','Hand','Finger2','Thigh','Calf','Foot','Toe0']];I={b:i for i,b in enumerate(BN)}
load=lambda n:dict(np.load(f'{RAW}/{n}.npz'))
def tex(n,part,kind,mode='RGB'):
    f=glob.glob(f'{RB}/Assets/Avatars/*/{n}/Textures/*_{part}_{kind}.tga');return Image.open(f[0]).convert(mode) if f else None
lum=lambda a:a@np.array([.3,.59,.11]);sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def blond_hair(hp):
    """Female_Child_01: her fair hair cannot be told from skin by colour, so the hairline is drawn: soft, broken up along the strands."""
    d=ImageDraw.Draw(m:=Image.new('L',(1024,1024),0))
    d.polygon([(0,0),(1024,0),(1024,436),(960,440),(900,420),(850,376),(812,330),(785,316),(752,322),(738,312),(712,284),(690,250),(655,214),(612,184),(578,150),(540,138),(500,146),(462,170),(425,200),(388,240),(352,280),(318,312),(284,328),(262,316),(232,316),(206,330),(186,366),(150,400),(100,414),(0,430)],fill=255)
    d.polygon([(560,1024),(600,800),(700,690),(850,676),(1024,630),(1024,1024)],fill=255)
    soft=np.array(m.filter(ImageFilter.GaussianBlur(13))).astype(float)/255
    l=lum(hp);fine=l-np.array(Image.fromarray(l.clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))).astype(float)
    h=sm(.3,.7,soft-fine/60*4*soft*(1-soft))
    pink=np.array(Image.fromarray(((hp[...,2]>hp[...,1]*.93)&(l>95)).astype(np.uint8)*255).filter(ImageFilter.MedianFilter(9)))>0;yy,xx=np.mgrid[0:1024,0:1024]
    return np.where((yy>830)&(xx>530)&pink,0,h)
def skin(px,mc,lo=.45):
    c=px/np.maximum(px.sum(-1,keepdims=True),1);m=mc/mc.sum();d=np.hypot(c[...,0]-m[0],(c[...,1]-m[1])*1.4);return (1-sm(.035,.075,d))*sm(lo-.12,lo+.08,lum(px)/lum(mc))
def fabric(w,h,seed,kurta=False):
    r=np.random.default_rng(seed);a=np.full((h,w,3),124.);yy,xx=np.mgrid[0:h,0:w];q=np.hypot((xx%22)-11,((yy+(xx//22%2)*11)%22)-11);a[q<3.2]=152;a[(q>4.6)&(q<5.8)]=108;a+=r.normal(0,4,(h,w,1));m=np.full((h,w),208,np.uint8);b=(yy>h*.86);g=np.stack([205+30*np.sin(xx*.6),160+25*np.sin(xx*.6),70+0*xx],-1);a[b]=g[b];m[b]=160
    if kurta:a[yy<=h*.86]=124;m[:]=255;half=(xx>w*.6);m[half]=208;a[half]=a[half]*.95;b=(yy>h*.9)&~half;m[b]=208;a[b]=128
    return a,m
def sari(P,N,W,T,U,M,kurta=False):
    """a wrapped skirt to the ankles and the end of the cloth over the left shoulder"""
    body=M==0;keepT=[]
    leg=W[:,[I['L Thigh'],I['R Thigh'],I['L Calf'],I['R Calf']]].sum(1)
    for t in T:
        if not kurta and body[t].all() and (P[t][:,1].max()<.99 and leg[t].mean()>.35 and W[t][:,[I['L Foot'],I['R Foot'],I['L Toe0'],I['R Toe0']]].sum(1).mean()<(.3 if P[t][:,1].mean()<.1 else 2)):continue
        keepT.append(t)
    V=[];NN=[];WW=[];UU=[];F=[];S=30;rows=[1.05,1.0,.93,.84,.7,.52,.34,.18,.05] if not kurta else [1.1,1.04,.98,.91,.84,.76,.68,.59,.5]
    for j,y in enumerate(rows):
        s=body&(np.abs(P[:,1]-y)<.05)&(np.abs(P[:,0])<.26)&(W[:,[I['L Forearm'],I['R Forearm'],I['L Hand'],I['R Hand'],I['L UpperArm'],I['R UpperArm'],I['L Finger2'],I['R Finger2']]].sum(1)<.1)
        q=P[s] if y>.8 else P[body&(np.abs(P[:,1]-.88)<.05)&(np.abs(P[:,0])<.25)]
        x0,x1,z0,z1=q[:,0].min(),q[:,0].max(),q[:,2].min(),q[:,2].max();k=1 if y>.8 else 1-.16*sm(.8,.3,y)+.1*sm(.3,.05,y) if not kurta else 1+.12*sm(.8,.5,y);cx,cz=(x0+x1)/2,(z0+z1)/2-(0 if y>.8 else .01);tight=.008 if kurta and y>1 else 0;rx,rz=(x1-x0)/2*k+.014-tight,(z1-z0)/2*k+.016-tight
        for i in range(S+1):
            a=i/S*2*np.pi;f=max(0,np.cos(a))**3;pl=f*sm(1.0,.5,y)*.013*np.cos(a*18);X=cx+np.sin(a)*(rx+pl);Z=cz+np.cos(a)*(rz+pl+.012*f*sm(1,.6,y)+(max(0,-np.cos(a))*(.075*sm(.6,.05,y) if not kurta else .05*sm(.85,.5,y))));V.append([X,y,Z]);NN.append([np.sin(a),.1,np.cos(a)])
            w=np.zeros(24);side=sm(-.13,.13,X);low=sm(1.0,.72,y);w[I['Pelvis']]=1-low*.92;c=low*.92;kn=sm(.55,.12,y)*.55
            for b,sd in(('L',side),('R',1-side)):sd=.5+(sd-.5)*.75;w[I[b+' Thigh']]+=c*sd*(1-kn);w[I[b+' Calf']]+=c*sd*kn
            WW.append(w/w.sum());UU.append([i/S,1-(1.05-y)/1.0] if not kurta else [i/S*.58,1-(1.1-y)/.6])
    for j in range(len(rows)-1):
        for i in range(S):a=j*(S+1)+i;b=a+S+1;F+=[[a,b,a+1],[a+1,b,b+1]]
    # end of the cloth: from the right hip across the chest, over the left shoulder, down the back
    tor=body&(W[:,[I['Pelvis'],I['Spine'],I['Spine1'],I['Spine2'],I['L Clavicle'],I['R Clavicle'],I['Neck']]].sum(1)>.55);Q=P[tor];QW=W[tor];n0=len(V);path=[]
    A0,A1=np.array([-.13,1.0]),np.array([.105,1.41])
    for t in np.linspace(0,1,9) if not kurta else []:c=A0+(A1-A0)*t;path.append((c,1,(.115-.05*t)*(.12+.88*sm(0,.4,t)) if not kurta else .05))
    if kurta:   # a shawl: from the back over one shoulder, a curve across the chest, over the other, down the back
        for t in np.linspace(0,1,6):path.append((np.array([-.1,1.05+.35*t]),-1,.05))
        path.append((np.array([-.1,1.455]),0,.05))
        for t in np.linspace(-1,1,13):path.append((np.array([.1*t,1.40-.2*(1-t*t)]),1,.05))
    path.append((np.array([.11 if not kurta else .1,1.455]),0,.062 if not kurta else .05))
    for t in np.linspace(0,1,8 if not kurta else 6):
        if kurta:path.append((np.array([.1,1.4-.35*t]),-1,.05));continue
        path.append((np.array([.105-.01*t,1.41-.62*t]),-1,.065+.03*t))
    d=(A1-A0)/np.linalg.norm(A1-A0);perp=np.array([-d[1],d[0]]);K=7
    for j,(c,side,hw) in enumerate(path):
        for i in range(K):
            u=(i/(K-1)-.5)*2
            if kurta and side==1:q=np.array([.1,.4*c[0]/.1*.2/.2]);q=q/np.linalg.norm(q);perp=np.array([-q[1],q[0]])
            off=perp*u*hw if side==1 else np.array([-u*hw*(-1 if kurta and c[0]<0 else 1),0]);x,y=c+off
            if side==0:
                s=np.hypot(Q[:,0]-x,Q[:,2]+.03)<.05;yy=Q[s][:,1].max()+.012 if s.any() else y;p=[x,yy,-.035];nn=[0,1,0]
            else:
                dd=np.hypot(Q[:,0]-x,Q[:,1]-y);s=(dd<.05)&(Q[:,2]*1>-.03 if side==1 else Q[:,2]<.0)
                if not s.any():s=dd<np.sort(dd)[6]
                z=(Q[s][:,2].max()+.013) if side==1 else (Q[s][:,2].min()-.014);p=[x,y,z];nn=[0,0,side]
            V.append(p);NN.append(nn);k=np.argmin(((Q-np.array(p))**2).sum(1));w=QW[k].copy();
            for b in('L UpperArm','R UpperArm'):w[I['Spine2']]+=w[I[b]];w[I[b]]=0
            WW.append(w/w.sum());UU.append([j/len(path)*1.0,.02+.98*i/(K-1)] if not kurta else [.64+.34*i/(K-1),.98-.8*j/len(path)])
    # smooth the band so that it hangs, not clings
    B=np.array(V[n0:]).reshape(len(path),K,3)
    for _ in range(2):
        C=B.copy();C[1:-1]=(B[:-2]+2*B[1:-1]+B[2:])/4;D=C.copy();D[:,1:-1]=(C[:,:-2]+2*C[:,1:-1]+C[:,2:])/4;B=np.where(np.abs(D[...,2:3])>np.abs(B[...,2:3])-.004,D,B)
    V[n0:]=[list(v) for v in B.reshape(-1,3)]
    for j in range(len(path)-1):
        for i in range(K-1):
            a=n0+j*K+i;b=a+K;p=np.cross(np.array(V[b])-V[a],np.array(V[a+1])-V[a]);F+=[[a,b,a+1],[a+1,b,b+1]] if p@np.array(NN[a])>0 else [[a,a+1,b],[a+1,b+1,b]]
    n=len(P);V=np.array(V,np.float32);UU=np.array(UU,np.float32);UU[:,1]=1-UU[:,1]*1   # v runs from the border up
    # normals from the faces
    F=np.array(F);nn=np.zeros_like(V);fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);[np.add.at(nn,F[:,k],fn) for k in range(3)];nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
    nn[:9*(S+1)][np.arange(9*(S+1))%(S+1)==S]=nn[:9*(S+1)][np.arange(9*(S+1))%(S+1)==0]
    return np.vstack([P,V]),np.vstack([N,nn]),np.vstack([W,np.array(WW,np.float32)]),np.vstack([np.array(keepT),F+n]),np.vstack([U,UU]),np.concatenate([M,np.full(len(V),3)])
closing=lambda a,k:np.array(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.MinFilter(k)))/255.
def ovl(cx,cy,rx,ry,yy,xx,a=.72,b=1.):return 1-sm(a,b,np.hypot((xx/1024-cx)/rx,(yy/1024-cy)/ry))
meta=[]
for name,sex,bn,hn,hem,tone,opt in CAST:
    if ONLY and name not in ONLY:continue
    b,h=load(bn),load(hn);P,N,U,W,M,T=[],[],[],[],[],[];n=0
    for src,parts in((b,[0]),(h,[1,2])):
        t=src['T'][np.isin(src['M'][src['T'][:,0]],parts)];
        if name in('student','tshirt') and parts!=[0]:   # short hair: without the tail at the back of the neck
            c=src['P'][t].mean(1);uv=src['U'][t].mean(1);m=src['M'][t[:,0]];v=1-uv[:,1]
            tail=(m==1)&(uv[:,0]>.44)&(v>.62)&(c[:,2]<-.03);card=(m==2)&(c[:,1]<1.64)&(c[:,2]<-.02);print(name,'tail',tail.sum(),'cards',card.sum(),c[tail].min(0) if tail.any() else '',c[tail].max(0) if tail.any() else '');t=t[~(tail|card)]
        u,inv=np.unique(t,return_inverse=True);T.append(inv.reshape(-1,3)+n);n+=len(u);[l.append(src[k][u]) for l,k in((P,'P'),(N,'N'),(U,'U'),(W,'W'),(M,'M'))]
    P,N,U,W,M,T=map(np.concatenate,(P,N,U,W,M,T));U=U.copy();U[:,1]=1-U[:,1]
    # labels for the body, painted into its picture
    S=1024;bc=tex(bn,'body','color').resize((S,S),Image.LANCZOS);lab=Image.new('L',(S,S),0);d=ImageDraw.Draw(lab);bi=np.where(M==0)[0]
    arm=W[:,[I[s+' '+k] for s in 'LR' for k in('Clavicle','UpperArm','Forearm')]].sum(1)+W[:,[I['Spine1'],I['Spine2'],I['Neck']]].sum(1);hand=W[:,[I[s+' '+k] for s in 'LR' for k in('Hand','Finger2')]].sum(1);foot=W[:,[I[s+' '+k] for s in 'LR' for k in('Foot','Toe0')]].sum(1)
    leg=W[:,[I[s+' '+k] for s in 'LR' for k in('Thigh','Calf')]].sum(1)
    _,isl=connected_components(coo_matrix((np.ones(len(T)*2),(np.concatenate([T[:,0],T[:,1]]),np.concatenate([T[:,1],T[:,2]]))),shape=(len(P),len(P))),False);kind={}
    for i in np.unique(isl[bi]):   # a piece of clothing = one patch of the picture
        v=isl==i;kind[i]=160 if hand[v].mean()>.5 or foot[v].mean()>.45 else 255 if arm[v].mean()>.12 else 208
    for t in T:
        if M[t[0]]!=0:continue
        l=kind[isl[t[0]]];q=[tuple(U[i]*S) for i in t];d.polygon(q,fill=l,outline=l)
    lab=np.array(lab);L=np.array(lab);px=np.array(bc).astype(float);hm=np.zeros((S,S),bool)
    hl=Image.new('L',(S,S),0);d=ImageDraw.Draw(hl)
    for t in T:
        if M[t[0]]==0 and hand[t].mean()>.95:d.polygon([tuple(U[i]*S) for i in t],fill=1)
    hm=np.array(hl)>0;mc=np.median(px[hm],0) if hm.any() else np.array([200,150,120.]);bare=skin(px,mc,.5)
    if bn in('Male_Adult_06','Male_Adult_08','Male_Adult_09','Male_Adult_11','Female_Adult_01','Female_Adult_08','Female_Adult_03'):   # short sleeves: the arms are skin
        fore=Image.new('L',(S,S),0);d=ImageDraw.Draw(fore)
        for t in T:
            if M[t[0]]==0 and W[t][:,[I['L Forearm'],I['R Forearm'],I['L UpperArm'],I['R UpperArm']]].sum(1).mean()>.5:d.polygon([tuple(U[i]*S) for i in t],fill=1)
        lab[(np.array(fore)>0)&(bare>.45)]=160
    if tone is not None:px=px*(1+((np.array(tone)/mc)-1)*np.where(lab==160,bare,0)[...,None])
    for l in(208,255):   # cloth keeps its folds and patterns, loses its colour
        m=lab==l
        if m.any():g=(lum(px)/255)**2.2;g=g/np.clip(g[m].mean()*.5+np.median(g[m])*.5,.012,1)*.22;g=.22*np.clip(g/.22,.02,3)**.75;g=np.clip(g,0,1)**(1/2.2)*255;px[m]=np.repeat(g[m][:,None],3,1)
    ft=Image.new('L',(S,S),0);d=ImageDraw.Draw(ft)
    for t in T:
        if M[t[0]]==0 and foot[t].mean()>.45:d.polygon([tuple(U[i]*S) for i in t],fill=1)
    lab[(np.array(ft)>0)&(lab==160)&(bare<.5)]=135
    body=np.dstack([px,np.where(L==0,160,lab)]).clip(0,255).astype(np.uint8)
    # bleed the painted parts outward so that small copies stay clean
    im=Image.new('RGBA',(A,A),(90,90,90,160));w,hh=BODY[2]-BODY[0],BODY[3]-BODY[1]
    def bleed(a,on):
        a=a.copy();on=on.copy()
        for _ in range(24):
            for ax,s in((0,1),(0,-1),(1,1),(1,-1)):
                r=np.roll(on,s,ax)&~on;a[r]=np.roll(a,s,ax)[r];on|=r
        return a
    def put(a,box):
        rs=lambda x,f:np.array(Image.fromarray(x).resize((box[2]-box[0],box[3]-box[1]),f));im.paste(Image.fromarray(np.dstack([rs(a[...,:3],Image.LANCZOS),rs(a[...,3],Image.NEAREST)])),box[:2])
    put(bleed(body,L>0),BODY)
    hp=np.array(tex(hn,'head','color').resize((S,S),Image.LANCZOS)).astype(float);fc=np.median(hp[380:460,470:560].reshape(-1,3),0);sk=skin(hp,fc,.42);print(name,'face',fc.round(),'hand',mc.round(),'skin share',sk[330:560,330:700].mean().round(2))
    face=np.zeros((S,S));yy,xx=np.mgrid[0:S,0:S];face=((xx-512)/190)**2+((yy-420)/200)**2<1;mouth=(yy>800)&(xx<360)
    if opt.get('blond'):hh_=blond_hair(hp);sk=np.minimum(1-hh_,np.where(((xx-512)/200)**2+((yy-330)/150)**2<1,np.maximum(sk,.0),1));hp=np.where(hh_[...,None]>0,hp*(1-hh_[...,None]*.6)+np.repeat(lum(hp)[...,None],3,2)*np.array([1.04,.98,.92])*hh_[...,None]*.6,hp)
    dark=opt.get('hair',.25 if opt.get('blond') else 1);hk=np.where(mouth,1,np.where(sk>.0,1-(1-dark)*(1-sk),dark));hk=np.where(face&(yy>300),1-(1-hk)*.3,hk);hp*=hk[...,None]
    if tone is not None:hp=hp*(1+((np.array(tone)/fc)-1)*np.where(mouth,0,sk)[...,None])
    sk2=np.maximum(sk,closing(np.where(((xx-512)/215)**2+((yy-345)/215)**2<1,sk,0),61));ha=np.where(sk2>.5,160,208 if hn=='Female_Adult_06' else 110)
    if hn[0]!='F':ha=np.where(((xx/1024-.5)/.15)**2+((yy/1024-.355)/(.205 if hn in('Male_Adult_17','Wood_Male_01') else .18))**2<1,160,ha)   # a painted beard is replaced by the sheet of faces
    scalp=((xx/1024-.5)/.2)**2+((yy/1024-.345)/.21)**2>1;big=np.array(Image.fromarray(((ha==160)*255).astype(np.uint8)).filter(ImageFilter.MinFilter(31)).filter(ImageFilter.MaxFilter(41)))>0;ha=np.where(scalp&(yy<590)&(ha==160)&~big,110,ha)   # light specks in the hair are not skin
    ha=np.where((xx<372)&(yy>590),135,ha);tn=np.array(tone if tone is not None else fc)
    if hn=='Female_Adult_06':hp=np.where((ha==208)[...,None],np.repeat((lum(hp)*.55)[...,None],3,2),hp)
    put(np.dstack([hp,ha]).clip(0,255).astype(np.uint8),HEAD)
    o=tex(hn,'opacity','color','RGBA')
    if o:a=np.array(o.resize((S,S),Image.LANCZOS)).astype(float);a[...,:3]*=dark;a[...,3]=np.where(a[...,3]>110,110,0);put(a.clip(0,255).astype(np.uint8),HAIR)
    if opt.get('sari') or opt.get('kurta'):P,N,W,T,U,M=sari(P,N,W,T,U,M,bool(opt.get('kurta')))
    f,m=fabric(EXTRA[2]-EXTRA[0],EXTRA[3]-EXTRA[1],1,bool(opt.get('kurta')));im.paste(Image.fromarray(np.dstack([f,m]).clip(0,255).astype(np.uint8)),EXTRA[:2])
    nm=Image.new('RGB',(A,A),(128,128,255));nm.paste(tex(bn,'body','normal').resize((w,hh),Image.LANCZOS),BODY[:2]);nm.paste(tex(hn,'head','normal').resize((HEAD[2]-HEAD[0],HEAD[3]-HEAD[1]),Image.LANCZOS),HEAD[:2])
    for k,bx in enumerate((BODY,HEAD,HAIR,EXTRA)):s=M==k;e=2;v=np.clip(U[s],0,1);U[s]=np.stack([(bx[0]+e+v[:,0]*(bx[2]-bx[0]-2*e))/A,(bx[1]+e+v[:,1]*(bx[3]-bx[1]-2*e))/A],1)
    im.save(f'{O}/{name}.png');nm.save(f'{O}/{name}_n.png')
    for s,q in((1024,82),(512,78)):im.resize((s,s),Image.BOX if s<1024 else Image.NEAREST).save(f'{O}/{name}_{s}.webp',quality=q,alpha_quality=100,method=6,exact=True)
    nm.resize((512,512),Image.LANCZOS).save(f'{O}/{name}_n.webp',quality=80,method=6)
    # drop the inside of the mouth: nobody sees it
    k=~((M[T[:,0]]==1)&(U[T].mean(1)[:,1]>(HEAD[1]+.8*(HEAD[3]-HEAD[1]))/A)&(U[T].mean(1)[:,0]<(HEAD[0]+.18*(HEAD[2]-HEAD[0]))/A));T=T[k];json.dump({'P':P.round(5).tolist(),'N':N.round(4).tolist(),'U':U.round(5).tolist(),'W':W.round(4).tolist(),'M':M.tolist(),'T':T.tolist()},open(f'{O}/{name}.json','w'))
    json.dump({'name':name,'sex':sex,'sari':opt.get('sari',0),'tone':(tn/255).round(3).tolist()},open(f'{O}/{name}_meta.json','w'));meta.append({'name':name,'sex':sex,'sari':opt.get('sari',0),'tone':(tn/255).round(3).tolist()});print(name,'tris',len(T),'files KB',[os.path.getsize(f'{O}/{name}_{s}.webp')>>10 for s in('512','1024','n')],flush=True)
if ONLY==['join']:meta=[json.load(open(f'{O}/{c[0]}_meta.json')) for c in CAST]
rest={s:load(n)['rest'].round(6).tolist() for s,n in(('m','Male_Adult_17'),('f','Female_Adult_06'),('cm','Male_Child_01'),('cf','Female_Child_01'))}
if not ONLY or ONLY==['join']:json.dump({'cast':meta,'rest':rest,'bones':BN},open(O+'/cast.json','w'))

# ---- the sheet of faces
if ONLY and 'faces' not in ONLY:sys.exit()
FACES=['Male_Adult_02','Male_Adult_05','Male_Adult_06','Male_Adult_07','Male_Adult_08','Male_Adult_09','Male_Adult_11','Male_Adult_14','Male_Adult_15','Male_Adult_17','Business_Male_07','Female_Adult_01','Female_Adult_03','Female_Adult_05','Female_Adult_06','Female_Adult_08','Female_Adult_09','Female_Adult_11','Female_Adult_14','Female_Child_01','Male_Child_01','Male_Child_02']
S=1024;yy,xx=np.mgrid[0:S,0:S];BOX=(.28,.14,.72,.56);C=204;sheet=np.zeros((A,A,3));at=lambda i:(i%5*C+2,i//5*C+2)
def cell(i,a):x,y=at(i);sheet[y:y+C-1,x:x+C-1]=np.array(Image.fromarray(a.clip(0,255).astype(np.uint8)).crop([int(v*S) for v in BOX]).resize((C-1,C-1),Image.LANCZOS))
for i,n in enumerate(FACES):
    hp=np.array(tex(n,'head','color').resize((S,S),Image.LANCZOS)).astype(float);fc=np.median(hp[380:460,470:560].reshape(-1,3),0);q=hp/fc
    if n[0]=='F':sk=skin(hp,fc,.42);k=closing(np.where(((xx-512)/215)**2+((yy-345)/225)**2<1,sk,0),61);k=np.array(Image.fromarray((k*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)))/255.;q=1+(q-1)*k[...,None]
    du=np.abs(xx/1024-.5);vv=yy/1024;ck=((vv>.31)&(vv<.37)&(du>.055)&(du<.10))|((vv>.20)&(vv<.235)&(du<.07));q/=np.median(q[ck],0)*.97;w=ovl(.5,.345,.215,.205,yy,xx,.8,1.)[...,None];g=np.array([1.,1.,1.]);q=g+(q-g)*w;cell(i,q*.62*255)
rg=np.random.default_rng(3);noise=np.array(Image.fromarray(rg.integers(0,255,(S//3,S//2),np.uint8)).resize((S,S),Image.BILINEAR))/255.
u,v=xx/1024,yy/1024;du=np.abs(u-.5)
mous=(1-sm(.010,.018,np.abs(v-(.375+du*du*3.2))))*(1-sm(.052,.066,du))*(.65+.35*noise)*(.55+.45*sm(0,.008,du))
jaw=np.hypot(du/.165,(v-.335)/.175);beard=sm(.70,.80,jaw)*(1-sm(1.0,1.14,jaw))*sm(.335,.375,v+du*.12);chin=(1-sm(.7,1.,np.hypot(du/.05,(v-.455)/.035)));ring=np.maximum(chin,(1-sm(.010,.02,np.abs(du-.062)))*sm(.37,.385,v)*(1-sm(.45,.47,v)))
lips=1-sm(.75,1.05,np.hypot(du/.052,(v-.4025)/.017));full=np.maximum(beard,np.maximum(chin,sm(.41,.425,v)*(1-sm(.6,1.,jaw))*.95))*(1-lips)*(.72+.28*noise);stub=np.clip(np.maximum(full,mous)*.9+ring*0,0,1);goat=np.maximum(mous,ring*(1-lips))*(.7+.3*noise)
inv=lambda a:np.clip(a,0,1)**(1/2.2)*255   # read back as plain numbers after the colour decoding
cell(22,np.dstack([inv(mous),inv(np.maximum(full,mous)),inv(goat)]))
ex,ey=.0545,.281;lens=np.maximum(np.abs(du-ex)/.041,np.abs(v-ey-.004)/.026);rl=(lens**4)
e4=(np.abs(du-ex)/.043)**4+(np.abs(v-ey-.004)/.028)**4;frame=np.maximum(sm(.72,.9,e4)*(1-sm(1.25,1.5,e4)),(1-sm(.003,.005,np.abs(v-.275)))*(du<.016));frame=np.maximum(frame,(1-sm(.003,.005,np.abs(v-.272)))*(du>.096)*(du<.2));lensm=1-sm(.85,1.,e4)
tika=1-sm(.75,1.,np.hypot(du/.013,(v-.232)/.024));tika=tika*(.7+.3*noise);bindi=1-sm(.8,1.,np.hypot(du/.0065,(v-.250)/.0065));tri=(1-sm(.0025,.0045,np.minimum(np.abs(v-.212),np.minimum(np.abs(v-.226),np.abs(v-.240)))))*(1-sm(.05,.062,du))
mask=sm(.300,.310,v+du*du*2.4-(1-sm(0,.03,du))*.012)*(1-sm(.98,1.05,np.hypot(du/.15,(v-.30)/.195)))
cell(23,np.dstack([inv(frame),inv(lensm),inv(tika)]));cell(24,np.dstack([inv(mask),inv(bindi),inv(tri)]))
im=Image.fromarray(sheet.clip(0,255).astype(np.uint8));im.save(O+'/faces.png')
for s,q in((1024,86),(512,84)):im.resize((s,s),Image.BOX if s<1024 else Image.NEAREST).save(f'{O}/faces_{s}.webp',quality=q,method=6)
