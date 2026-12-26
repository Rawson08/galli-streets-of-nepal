"""Crowd, step 6: heads for the player, who is seen from near: the whole mesh, the picture at 1024, soft hairline, brown eyes, and beards taken from the photographs.
Out: data/c/w/<id>.bin (mesh), <id>_1024.webp + _512.webp (top 2/3 the head, bottom 1/3 hair cards), <id>_n.webp, beards_*.webp, heads.json.
Alpha: 0 hole, 60 as painted (eyes), 128..255 how much of it is skin and not hair.   usage: python -I crowd_6_heads.py <raw> <rocketbox> <rocketbox of Male_Adult_10> <out>"""
import sys,os,glob,json,gzip,struct,numpy as np
from PIL import Image,ImageFilter
RAW,RB,RB10,O=sys.argv[1:5];ONLY=sys.argv[5:];os.makedirs(O,exist_ok=True);S=1024
# id, sex, the model that gives skull, hair and neck, the faces mixed into it (all Rocketbox heads share one picture layout, so shapes and skins can be mixed point by point), and whose wrinkles are laid on it
A='Male_Adult_';F='Female_Adult_'
HEADS=[('m1','m',A+'10',None,None),('m2','m',A+'07',{A+'09':1},None),('m3','m',A+'07',{A+'10':.65,A+'09':.2,A+'07':.15},None),('m4','m',A+'08',{A+'10':.62,A+'08':.38},None),('m5','m',A+'10',{A+'09':.55,A+'07':.45},None),('m6','m',A+'14',{A+'14':.5,A+'10':.5},None),('m7','m','Business_Male_07',{'Business_Male_07':.6,A+'10':.4},None),
 ('f1','f',F+'03',None,None),('f2','f',F+'11',None,None),('f3','f',F+'05',{F+'11':.5,F+'05':.5},None),('f4','f',F+'08',{F+'03':.45,F+'11':.3,F+'08':.25},None),('f5','f',F+'09',{F+'11':.45,F+'09':.3,F+'03':.25},None),('f6','f',F+'09',{F+'11':.55,F+'09':.45},('Business_Male_07',.85))]
def tex(n,part,kind,mode='RGB'):
    f=sorted(glob.glob(f'{RB10 if n=="Male_Adult_10" else RB}/Assets/Avatars/*/{n}/Textures/*_{part}_{kind}.tga'));return Image.open(f[0]).convert(mode) if f else None
lum=lambda a:a@np.array([.3,.59,.11])
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
blur=lambda a,r:np.array(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)))/255.
yy,xx=np.mgrid[0:S,0:S]/S
def raw(n):
    if os.path.exists(f'{RAW}/{n}.npz'):return dict(np.load(f'{RAW}/{n}.npz'))
    a=sys.argv;sys.argv=['x',RB10,O+'/..'];sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import crowd_5_hands as H;sys.argv=a
    t=H.fbx(glob.glob(f'{RB10}/Assets/Avatars/*/{n}/Export/{n}.fbx')[0]);ob=next(k for k in t if k[0]=='Objects')[2];g=next(k for k in ob if k[0]=='Geometry' and H.kid(k,'Vertices'));mats=[k[1][1].split(b'\0')[0].decode().lower() for k in ob if k[0]=='Material']
    v,w,k,m=H.read(n)[0];G=(np.c_[v,np.ones(len(v))]@m.T)[:,:3];C=(np.eye(3) if np.ptp(G[:,1])>np.ptp(G[:,2]) else np.array([[1,0,0],[0,0,1],[0,-1,0]]))*.01;V=G@C.T
    Rn=C@m[:3,:3];Rn=Rn/np.linalg.norm(Rn,axis=0)   # the directions turn with the points
    A=np.zeros((len(v),24));
    for b,(ix,wt) in w.items():
        s=b.replace('Bip01 ','');s=s if s in H.B else 'Head' if not any(q in s for q in('Finger','Hand')) else 'L Hand'
        A[ix,H.B.index(s)]+=wt
    I=np.array(H.kid(g,'PolygonVertexIndex')[1][0]);UVl=H.kid(g,'LayerElementUV');uv=np.array(H.kid(UVl,'UV')[1][0]).reshape(-1,2);ui=np.array(H.kid(UVl,'UVIndex')[1][0]);Nl=H.kid(g,'LayerElementNormal');nn=np.array(H.kid(Nl,'Normals')[1][0]).reshape(-1,3);ni=H.kid(Nl,'NormalsIndex');nn=nn[np.array(ni[1][0])] if ni else nn;ml=np.array(H.kid(H.kid(g,'LayerElementMaterial'),'Materials')[1][0])
    print(n,'materials',mats,np.bincount(ml));P,N,U,W,M,T,key=[],[],[],[],[],[],{};poly=[];f=0;kind=lambda q:1 if 'head' in q else 2 if 'opac' in q else 0
    for c,i in enumerate(I):
        poly.append(c)
        if i<0:
            q=[]
            for c2 in poly:
                vi=I[c2] if I[c2]>=0 else ~I[c2];k2=(vi,ui[c2],tuple(np.round(nn[c2],2)))
                if k2 not in key:key[k2]=len(P);P.append(V[vi]);N.append(Rn@nn[c2]);U.append(uv[ui[c2]]);W.append(A[vi]);M.append(kind(mats[ml[f] if len(ml)>1 else ml[0]]))
                q.append(key[k2])
            for j in range(2,len(q)):T.append([q[0],q[j-1],q[j]])
            poly=[];f+=1
    return {k:np.array(q) for k,q in dict(P=P,N=N,U=U,W=W,M=M,T=T).items()}
meta=[]
# where each point of the picture lies on the head
def place(n,_={}):
    if n in _:return _[n]
    r=raw(n);uv=r['U'].copy();uv[:,1]=1-uv[:,1];Q=np.zeros((S,S,3));on=np.zeros((S,S),bool);px=uv*S
    for t in r['T'][r['M'][r['T'][:,0]]==1]:
        x,y=px[t].T;x0,x1,y0,y1=int(max(0,x.min())),int(min(S-1,x.max()+1)),int(max(0,y.min())),int(min(S-1,y.max()+1));D=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if abs(D)<1e-9 or x1<x0 or y1<y0:continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));a=((y[1]-y[2])*(gx-x[2])+(x[2]-x[1])*(gy-y[2]))/D;b=((y[2]-y[0])*(gx-x[2])+(x[0]-x[2])*(gy-y[2]))/D;c=1-a-b;m=(a>-.001)&(b>-.001)&(c>-.001)
        if m.any():Q[gy[m],gx[m]]=np.stack([a[m],b[m],c[m]],1)@r['P'][t];on[gy[m],gx[m]]=True
    for _i in range(10):
        for ax,d in((0,1),(0,-1),(1,1),(1,-1)):h=np.roll(on,d,ax)&~on;Q[h]=np.roll(Q,d,ax)[h];on|=h
    _[n]=(Q,on);return _[n]
FACE=1-sm(.86,1.25,np.hypot((xx-.5)/.165,(yy-.35)/.18))
def pupil(z,g):   # where the pupil of the left or right eye is
    u=z['U'].copy();u[:,1]=1-u[:,1];k=np.where((z['M']==1)&(z['P'][:,0]*g>0))[0];d=np.hypot(u[k,0]-.2632,u[k,1]-.9311);o=np.argsort(d)[:3];w=1/(d[o]+1e-4);return (z['P'][k[o]]*w[:,None]).sum(0)/w.sum()
EYE=lambda q,n_:(n_==1)&(q[:,1]>.84)&(q[:,0]<.33)
BARE=[F+'03']   # hair is painted on her forehead: her shape is used, not her skin
def tone(im):return np.median(im[380:460,470:560].reshape(-1,3),0)
for id,sex,n,mixed,old_ in HEADS:
    if ONLY and id not in ONLY and n not in ONLY:continue
    r=raw(n);uv=r['U'].copy();uv[:,1]=1-uv[:,1];T=r['T'];M=r['M'];c=uv[T].mean(1);k=np.isin(M[T[:,0]],[1,2])&~((M[T[:,0]]==1)&(c[:,1]>.62)&(c[:,0]<.18));T=T[k]
    if n==F+'05':c=uv[T].mean(1);T=T[~((M[T[:,0]]==2)&(c[:,0]>.48)&(c[:,1]>.755)&(c[:,1]<.855))]   # one thin strand hangs over the eye
    if n=='-':   # short hair: without the tail at the back of the neck
        c=r['P'][T].mean(1);q=uv[T].mean(1);m=M[T[:,0]];T=T[~((m==1)&(q[:,0]>.44)&(q[:,1]>.62)&(c[:,2]<-.03)|(m==2)&(c[:,1]<1.64)&(c[:,2]<-.02))]
    pic=lambda q,k='color':np.array(tex(q,'head',k).resize((S,S),Image.LANCZOS)).astype(float)/255
    im=pic(n);nm=tex(n,'head','normal')
    if mixed:
        f=FACE[...,None];t0=tone(im);sk_={q:w for q,w in mixed.items() if q not in BARE};ws=sum(sk_.values());im=im*(1-f)+f*sum(w/ws*pic(q)*(t0/tone(pic(q))) for q,w in sk_.items());h0,on=place(n);sh=sum(w*(place(q)[0]-h0)*(place(q)[1]&on)[...,None] for q,w in mixed.items())*f
        ii=(np.c_[uv[:,1],uv[:,0]]*S).astype(int).clip(0,S-1);r['P']=r['P'].copy();h=(M==1)&(uv[:,1]<.62);r['P'][h]+=sh[ii[h,0],ii[h,1]]
        # the two eyes lie on the same place of the picture: each is moved as one piece
        e0=EYE(uv,M)
        for q,w in mixed.items():
            z=raw(q);zu=z['U'].copy();zu[:,1]=1-zu[:,1];e1=EYE(zu,z['M'])
            for g in(-1,1):a_=e0&(raw(n)['P'][:,0]*g>0);r['P'][a_]+=w*(pupil(z,g)-pupil(raw(n),g))
        nm=Image.fromarray(((pic(n,'normal')*(1-f)+f*sum(w*pic(q,'normal') for q,w in mixed.items()))*255).astype(np.uint8))
    if n==F+'09':   # a chain is painted on her neck
        a_,b_=int(.655*S),int(.712*S);t=((np.arange(a_,b_)-a_)/(b_-a_))[:,None,None];new=im.copy();new[a_:b_]=im[a_-3][None]*(1-t)+im[b_+3][None]*t;g=(sm(.33,.36,xx)*(1-sm(.67,.70,xx)))[...,None];im=im*(1-g)+new*g
    if old_:   # the wrinkles of an old face: what is darker or lighter there than its surroundings
        o=lum(pic(old_[0]));d=(o/np.maximum(blur(o,16),.03)).clip(.55,1.3);m=1-sm(.75,1.15,np.hypot((xx-.5)/.19,(yy-.35)/.21));m*=1-np.exp(-((yy-.43)/.022)**2-((xx-.5)/.07)**2);im=im*(1+(d-1)*old_[1]*m)[...,None]
        if nm:nm=Image.fromarray(((np.array(nm.resize((S,S))).astype(float)*(1-m[...,None]*.7)+pic(old_[0],'normal')*255*m[...,None]*.7)).astype(np.uint8))
    fc=np.median(im[380:460,470:560].reshape(-1,3),0)
    # skin or hair: by colour and light, softly; the middle of the face always counts as skin (brows, lips, lashes)
    ch=im/np.maximum(im.sum(-1,keepdims=True),.02);f0=fc/fc.sum();d=np.hypot(ch[...,0]-f0[0],(ch[...,1]-f0[1])*1.4);l=lum(im)/lum(fc);sk=(1-sm(.05,.12,d))*sm(.30,.62,l) if n!='Female_Adult_01' else sm(.0,.06,((xx-.5)/.21)**2*0+1-np.hypot((xx-.5)/.20,(yy-.345)/.235))
    wide=blur((sk>.5)*1.,14);sk=np.where(yy<.55,sk*sm(.18,.42,wide),sk);e=np.hypot((xx-.5)/.155,(yy-.35)/.165);sk=np.maximum(sk,1-sm(.82,1.05,e));lo=(yy>.42)&(np.abs(xx-.5)<np.where((yy>.5)&(yy<.62),.31,.2));sk=np.where(lo,np.maximum(sk,sm(.42,.47,yy)),sk);sk=blur(sk,1.2)
    # eyes: the ball lies by itself in the picture
    ei=(M[T[:,0]]==1)&(uv[T][:,:,1].min(1)>.872)&(uv[T][:,:,0].max(1)<.322);w=r['W'];eb=uv[np.unique(T[ei])] if ei.any() else np.zeros((1,2))
    a=(128+127*sk);cx,cy=.242,.918;ey=(np.abs(xx-cx)<.085)&(np.abs(yy-cy)<.085)
    big=np.array(im);R=np.hypot(xx-cx,yy-cy)
    if ei.any():
        sat=im.max(-1)-im.min(-1);g=lum(im);px,py=.2632,.9311;R=np.hypot(xx-px,yy-py);iris=1-sm(.0170,.0195,R);br=np.clip(g*.72,0,1)[...,None]*np.array([1.05,.62,.36]);big=im*(1-iris[...,None])+br*iris[...,None]
        white=ey&(R>.0195)&(R<.05);big=np.where(white[...,None],lum(big)[...,None]*np.array([1.0,.97,.94])*.65+big*.35,big);a=np.where(ey,60,a);print('  eye at',round(px,3),round(py,3),'uv box',eb.min(0).round(3),eb.max(0).round(3))
    hair=sk<.15;hair&=~ey&(yy<.6)&(im.sum(-1)>.02);hl=float(np.median(lum(im)[hair])) if hair.sum()>2000 else .12
    im=big;out=np.zeros((S+S//2,S,4));out[:S,:,:3]=im;out[:S,:,3]=a/255
    o=tex(n,'opacity','color','RGBA')
    if o and (M[T[:,0]]==2).any():
        q=np.array(o.resize((S,S//2),Image.LANCZOS)).astype(float)/255;on=q[...,3]>.35;b=q[...,:3].copy();m=on.copy()
        for _ in range(12):
            for ax,s in((0,1),(0,-1),(1,1),(1,-1)):h=np.roll(m,s,ax)&~m;b[h]=np.roll(b,s,ax)[h];m|=h
        out[S:,:,:3]=b;out[S:,:,3]=q[...,3]*.5
    img=Image.fromarray((out.clip(0,1)*255).round().astype(np.uint8));
    for s,q in((1024,84),(512,80)):img.resize((s,s*3//2),Image.LANCZOS if s<1024 else Image.NEAREST).save(f'{O}/{id}_{s}.webp',quality=q,alpha_quality=90,method=6,exact=True)
    nm.resize((512,512),Image.LANCZOS).save(f'{O}/{id}_n.webp',quality=82,method=6) if nm else print('no normal')
    u,inv=np.unique(T,return_inverse=True);T=inv.reshape(-1,3);P=r['P'][u];N=r['N'][u];m=M[u];V=uv[u].clip(0,1);V[:,1]=np.where(m==2,(2+V[:,1])/3,V[:,1]*2/3)
    # strips of hair lie in all directions; lit as if they were the round of the head, or some of them would be dark bands
    cd=m==2;C=np.array([0,P[~cd][:,1].max()-.115,(P[~cd][:,2].max()+P[~cd][:,2].min())/2]);r_=P-C;r_/=np.maximum(np.linalg.norm(r_,axis=1,keepdims=True),1e-6);N=np.where(cd[:,None],N*.12*np.sign((N*r_).sum(1,keepdims=True)+1e-9)+r_,N)
    W=w[u];t=np.argsort(-W,1)[:,:4];q=np.take_along_axis(W,t,1);q=np.round(q/np.maximum(q.sum(1,keepdims=True),1e-6)*255).astype(int);q[:,0]+=255-q.sum(1)
    part=np.where(m==2,2,1);evt=np.zeros(len(u),bool);ek=ei[:] if len(ei)==len(T) else None;evt[np.unique(T[ek])]=True;part=np.where(evt,3,part)
    pad=lambda b:b+b'\0'*(-len(b)%4);b=struct.pack('<II',len(u),T.size)+b''.join(pad(x.tobytes()) for x in((P*16000).round().astype('<i2'),(V*65535).round().astype('<u2'),T.astype('<u2').ravel(),(N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6)*127).round().astype('i1'),t.astype('u1'),q.astype('u1'),part.astype('u1')))
    z=gzip.compress(b,9,mtime=0);open(f'{O}/{id}.bin','wb').write(z);meta.append({'id':id,'sex':sex,'tone':(fc).round(3).tolist(),'hair':round(hl,4),'low':round(float(P[:,1].min()),3)})
    print('  eyes at',P[part==3].mean(0).round(4),'top',P[:,1].max().round(3));print(id,n,'tris',len(T),'verts',len(u),'mesh KB',len(z)>>10,'pic KB',[os.path.getsize(f'{O}/{id}_{s}.webp')>>10 for s in('1024','512','n')],'face',(fc*255).round(),'hair light',round(hl,3),'neck y',P[:,1].min().round(3),flush=True)
f=O+'/heads.json';old={h['id']:h for h in json.load(open(f))} if os.path.exists(f) else {}
for h in meta:old[h['id']]=h
json.dump([old[h[0]] for h in HEADS if h[0] in old]+[old[k] for k in old if old[k].get('garment')],open(f,'w'),separators=(',',':'))
# ---- beards from the photographs: R a chin strap, G a small one round the mouth, B a full one; how much hair hides the skin at each dot. Place in the head's picture: u .28..72, v .33..57
if not ONLY or 'beards' in ONLY:
    B=[]
    for n in('Male_Adult_15','Male_Adult_17','Male_Adult_05'):
        im=np.array(tex(n,'head','color').crop((573,676,1475,1167)).resize((1024,558),Image.LANCZOS)).astype(float)/255;h,w=im.shape[:2];v,u=np.mgrid[0:h,0:w];u=.28+u/w*.44;v=.33+v/h*.24;du=np.abs(u-.5);l=lum(im);jaw=np.hypot(du/.168,(v-.335)/.185);lips=1-sm(.80,1.08,np.hypot(du/.050,(v-.4035)/.0165))
        if n!='Male_Adult_05':
            sk=np.median(l[(v>.335)&(v<.36)&(du>.06)&(du<.1)]);sh=sk*(1-.35*sm(.42,.56,v));a=sm(.36,.80,1-l/sh);a*=sm(.366,.376,v+du*.6);a*=.72+.28*np.clip(.5-(l-blur(l,5))*14,0,1)*2*.5+.0
            if n.endswith('17'):a*=1-sm(.86,1.08,np.hypot(du/.085,(v-.448)/.092))
        else:
            fine=l-blur(l,9);sat=(im[...,0]-im[...,2])/np.maximum(im[...,0],.05);m=blur((1-sm(.30,.44,sat))*sm(.60,.72,jaw)*(1-sm(1.02,1.16,jaw))*1.,7);m=np.maximum(m,1-sm(.80,1.1,np.hypot(du/.115,(v-.462)/.078)));m=np.maximum(m,(1-sm(.75,1.1,np.hypot(du/.082,(v-.40)/.028))));m*=sm(.368,.380,v+du*.45);a=np.clip(sm(.25,.7,m)*(.80+fine*4.2),0,1)
        a*=(1-lips);a*=1-sm(.545,.568,v);a*=1-sm(.19,.215,du);B.append(np.clip(a,0,1))
    im=Image.fromarray((np.dstack(B)**(1/2.2)*255).astype(np.uint8))
    for s,q in((1024,82),(512,80)):im.resize((s,s*558//1024),Image.LANCZOS).save(f'{O}/beards_{s}.webp',quality=q,method=6)
    print('beards KB',[os.path.getsize(f'{O}/beards_{s}.webp')>>10 for s in(1024,512)])
# ---- today's jacket, trousers and shoes as one garment more (track), so that every face can wear them. Picture = that of the player's model as it is painted (data/p/Male_Adult_10.glb)
if not ONLY or 'track' in ONLY:
    import io;g=open(O+'/../../p/Male_Adult_10.glb','rb').read();n=struct.unpack_from('<I',g,12)[0];j=json.loads(g[20:20+n]);bin_=g[28+n:]
    def pic(t):v=j['bufferViews'][j['images'][t]['bufferView']];return Image.open(io.BytesIO(bin_[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])).convert('RGB')
    src=lambda i:(j['textures'][i].get('source',j['textures'][i].get('extensions',{}).get('EXT_texture_webp',{}).get('source')));m=next(m for m in j['materials'] if 'body' in m['name']);bc=pic(src(m['pbrMetallicRoughness']['baseColorTexture']['index']));bn=pic(src(m['normalTexture']['index'])) if 'normalTexture' in m else tex('Male_Adult_10','body','normal')
    a=sys.argv;sys.argv=['x',RB10,O+'/..'];sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import crowd_5_hands as H;sys.argv=a
    r=raw('Male_Adult_10');T=r['T'][r['M'][r['T'][:,0]]==0];u,inv=np.unique(T,return_inverse=True);T=inv.reshape(-1,3);P=r['P'][u];N=r['N'][u];uv=r['U'][u].clip(0,1);uv[:,1]=1-uv[:,1]
    v,w,k,mm=H.read('Male_Adult_10')[0];A=np.zeros((len(v),54))
    for b,(ix,wt) in w.items():
        s=b.replace('Bip01 ','');q=24+H.FB.index(s) if s in H.FB else H.B.index(s) if s in H.B else 5
        A[ix,q]+=wt
    G=(np.c_[v,np.ones(len(v))]@mm.T)[:,:3];C=(np.eye(3) if np.ptp(G[:,1])>np.ptp(G[:,2]) else np.array([[1,0,0],[0,0,1],[0,-1,0]]))*.01;V=G@C.T;W=np.array([A[((V-p)**2).sum(1).argmin()] for p in P])
    hand=W[:,[9,10,18,19]+list(range(24,54))].sum(1);px=np.array(bc.resize((1024,1024),Image.LANCZOS)).astype(float);from PIL import ImageDraw;im=Image.new('L',(1024,1024),0);d=ImageDraw.Draw(im)
    for t in T:
        if hand[t].mean()>.6:d.polygon([tuple(uv[i]*1024) for i in t],fill=1,outline=1)
    bx=(slice(500,561),slice(468,556));q=px[bx];rd=sm(1.8,2.6,q[...,0]/np.maximum(q[...,1],1))[...,None]*(q[...,0:1]>35);px[bx]=q*(1-rd)+np.median(px[520:556,390:450].reshape(-1,3),0)*rd   # the two red blocks beside the zip, always under the scarf before, are as dark as the shoulders
    dk=np.median(px[520:556,390:450].reshape(-1,3),0);q=px[444:496,370:654];g=sm(1.12,1.35,lum(q)/lum(dk))[...,None];px[444:496,370:654]=q*(1-g)+dk*g   # ragged grey scraps on the shoulders
    hm=np.array(im)>0;mc=np.median(px[hm],0);ch=px/np.maximum(px.sum(-1,keepdims=True),1);f0=mc/mc.sum();dd=np.hypot(ch[...,0]-f0[0],(ch[...,1]-f0[1])*1.4);al=np.where(hm&(dd<.07)&(lum(px)>lum(mc)*.4),160,135);print('track hand',mc.round(),'skin dots',int((al==160).sum()))
    at=Image.new('RGBA',(1024,1024),(90,90,90,135));R=lambda x,f:np.array(Image.fromarray(x.astype(np.uint8)).resize((560,1024),f));at.paste(Image.fromarray(np.dstack([R(px,Image.LANCZOS),R(al,Image.NEAREST)]).astype(np.uint8)),(0,0));nm=Image.new('RGB',(1024,1024),(128,128,255));nm.paste(bn.resize((560,1024),Image.LANCZOS),(0,0))
    for s,q in((1024,84),(512,80)):at.resize((s,s),Image.NEAREST if s>512 else Image.BOX).save(f'{O}/track_{s}.webp',quality=q,alpha_quality=100,method=6,exact=True)
    nm.resize((512,512),Image.LANCZOS).save(f'{O}/track_n.webp',quality=80,method=6);uv=np.stack([(2+uv[:,0]*556)/1024,(2+uv[:,1]*1020)/1024],1)
    t=np.argsort(-W,1)[:,:4];q=np.take_along_axis(W,t,1);q=np.round(q/np.maximum(q.sum(1,keepdims=True),1e-6)*255).astype(int);q[:,0]+=255-q.sum(1);pad=lambda b:b+b'\0'*(-len(b)%4)
    b=struct.pack('<III',1,len(u),T.size)+b''.join(pad(x.tobytes()) for x in((P*16000).round().astype('<i2'),(uv*65535).round().astype('<u2'),T.astype('<u2').ravel(),(N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6)*127).round().astype('i1'),t.astype('u1'),q.astype('u1')))
    z=gzip.compress(b,9,mtime=0);open(O+'/track_h.bin','wb').write(z);f=O+'/heads.json';h=[x for x in json.load(open(f)) if x['id']!='track'];h.append({'id':'track','garment':1,'sex':'m','tone':(mc/255).round(3).tolist()});json.dump(h,open(f,'w'),separators=(',',':'))
    print('track tris',len(T),'verts',len(u),'KB',len(z)>>10,[os.path.getsize(f'{O}/track_{s}.webp')>>10 for s in(1024,512,'n')],'low',P.min(0).round(3))
