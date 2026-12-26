"""Crowd, step 5: the fingers. The people of the street have one bone for all fingers of a hand; the player grips with every one, so for him the weights
of each finger are read back from the originals (FBX) and laid beside the packed meshes: public/data/c/hands.bin, used by src/body.js. Run again after step 4.
usage: python -I crowd_5_hands.py <rocketbox folder> <data/c folder>"""
import sys,struct,zlib,gzip,json,glob,re,os,numpy as np
RB,O=sys.argv[1:3]
FROM=dict(re.findall(r"\('(\w+)','\w+','(\w+)'",open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'crowd_2_cast.py'),encoding='utf-8').read()))
FB=[f'{s} Finger{f}{j}' for s in 'LR' for f in '01234' for j in ('','1','2')]   # bones 24..53
B=['Pelvis','Spine','Spine1','Spine2','Neck','Head']+[f'{s} {b}' for s in 'LR' for b in ['Clavicle','UpperArm','Forearm','Hand','Finger2','Thigh','Calf','Foot','Toe0']]
def fbx(f):
    b=open(f,'rb').read();ver=struct.unpack_from('<I',b,23)[0];big=ver>=7500;H=('<QQQB',24) if big else ('<IIIB',12)
    def prop(p):
        t=chr(b[p]);p+=1
        if t in 'YCIFDL':s={'Y':'h','C':'b','I':'i','F':'f','D':'d','L':'q'}[t];return struct.unpack_from('<'+s,b,p)[0],p+struct.calcsize(s)
        if t in 'SR':n=struct.unpack_from('<I',b,p)[0];return b[p+4:p+4+n],p+4+n
        n,e,c=struct.unpack_from('<III',b,p);d=b[p+12:p+12+c];d=zlib.decompress(d) if e else d;return np.frombuffer(d,{'f':'<f4','d':'<f8','i':'<i4','l':'<i8','b':'i1'}[t]),p+12+c
    def nodes(p,end):
        out=[]
        while p<end:
            e,n,l,k=struct.unpack_from(H[0],b,p)
            if e==0:break
            name=b[p+H[1]+1:p+H[1]+1+k].decode();q=p+H[1]+1+k;P=[]
            for _ in range(n):v,q=prop(q);P.append(v)
            out.append((name,P,nodes(q,e) if q<e else []));p=e
        return out
    return nodes(27,len(b))
kid=lambda n,k:next((c for c in n[2] if c[0]==k),None)
def read(name):
    t=fbx(glob.glob(f'{RB}/Assets/Avatars/*/{name}/Export/{name}.fbx')[0]);ob=next(n for n in t if n[0]=='Objects')[2];co=next(n for n in t if n[0]=='Connections')[2]
    nm={n[1][0]:n[1][1].split(b'\0')[0].decode() for n in ob if n[0]=='Model'};up={};dn={}
    for c in co:up.setdefault(c[1][2],[]).append(c[1][1]);dn.setdefault(c[1][1],[]).append(c[1][2])
    skin={n[1][0]:dn[n[1][0]][0] for n in ob if n[0]=='Deformer' and n[1][2]==b'Skin'};L=[]
    for g in [n for n in ob if n[0]=='Geometry' and kid(n,'Vertices')]:
        V=np.array(kid(g,'Vertices')[1][0]).reshape(-1,3);W={};K={};M=None
        for c in [n for n in ob if n[0]=='Deformer' and n[1][2]==b'Cluster']:
            if not any(skin.get(s)==g[1][0] for s in dn[c[1][0]]):continue
            bone=next(nm[u] for u in up[c[1][0]] if u in nm);K[bone]=np.array(kid(c,'TransformLink')[1][0]).reshape(4,4).T;M=K[bone]@np.array(kid(c,'Transform')[1][0]).reshape(4,4).T
            if kid(c,'Indexes'):W[bone]=(kid(c,'Indexes')[1][0],kid(c,'Weights')[1][0])
        if K:L.append((V,W,K,M))
    return L
if __name__=='__main__':
    J=json.load(open(O+'/people.json'));head={'names':[],'bones':FB,'rest':{}};out=[];off=0
    C=np.array([[1,0,0],[0,0,1],[0,-1,0]])
    for c in J['cast']:
        if c['sex'] in('cm','cf'):continue
        n=c['name'];z=gzip.decompress(open(f'{O}/{n}_h.bin','rb').read());L,nv,ni=struct.unpack_from('<III',z);p=4+L*8;al=lambda q:(q+3)&~3
        P=np.frombuffer(z,'<i2',nv*3,p).reshape(-1,3)/16000;p=al(p+nv*6);p=al(p+nv*4);p=al(p+ni*2);p=al(p+nv*3);bi=np.frombuffer(z,'u1',nv*4,p).reshape(-1,4);p=al(p+nv*4);bw=np.frombuffer(z,'u1',nv*4,p).reshape(-1,4)
        V=[];W=[];K={}
        for v,w,k,m in read(FROM[n]):
            pre=re.sub(r'(Pelvis|Spine\d?|Head|Neck)$','',next(b for b in k if re.search(r'(Pelvis|Spine\d?|Head|Neck)$',b)))
            g=(np.c_[v,np.ones(len(v))]@m.T)[:,:3];a=np.zeros((len(v),54))
            for b,(ix,wt) in w.items():
                s=b.replace(pre,'');j=24+FB.index(s) if s in FB else B.index(s) if s in B else -1
                if j>=0:a[ix,j]+=wt
            V.append(g);W.append(a);K.update({b.replace(pre,''):q for b,q in k.items()})
        V=np.concatenate(V);W=np.concatenate(W);hi=V.max(0);ax=1 if hi[1]>hi[2] else 2;R=(np.eye(3) if ax==1 else C)*(.01 if hi[ax]>10 else 1);V=V@R.T
        def near(A,p=P[::37]):
            q=((A[None]-p[:,None])**2).sum(2);return q.min(1),A[q.argmin(1)]
        if np.median(near(V)[0])>1e-6:   # one original stands lower
            V=V+(P[P[:,0].argmax()]-V[V[:,0].argmax()]);H=P[np.abs(P[:,0])>.45]
            for _ in range(40):q,a=near(V,H);o=q<=np.median(q);V=V+(H-a)[o].mean(0)
        ix=np.where((bw*np.isin(bi,[9,10,18,19])).sum(1)>40)[0];d=[];rec=np.zeros((len(ix),10),np.uint8)
        for r,i in enumerate(ix):
            q=((V-P[i])**2).sum(1);k=int(q.argmin());d.append(q[k]**.5);w=W[k];t=np.argsort(-w)[:4];u=np.round(w[t]/w[t].sum()*255).astype(int);u[0]+=255-u.sum();rec[r,:2]=i&255,i>>8;rec[r,2:6]=t;rec[r,6:]=u
        print(n,FROM[n],'hand points',len(ix),'furthest mm',round(max(d)*1000,2),'finger bones',len(set(rec[:,2:6][rec[:,6:]>0].tolist())-set(range(24))))
        if c['sex'] not in head['rest']:
            M=[]
            for b in FB:
                q=K.get(b)
                if q is None:print('  no',b);M.append(None);continue
                r=R@q[:3,:3];r=r/np.linalg.norm(r,axis=0);M.append([round(float(x),5) for x in [*(R@q[:3,3]),*r.ravel()]])
            head['rest'][c['sex']]=M
            for t in('L Hand','L Finger2','R Forearm'):
                if t in K:print('   check',t,np.round(R@K[t][:3,3],3),J['rest'][c['sex']][B.index(t)][:3])
        head['names'].append([n,nv,off,len(ix)]);off+=rec.size;out.append(rec.T.tobytes())
    h=json.dumps(head,separators=(',',':')).encode();h+=b' '*(-len(h)%4);z=gzip.compress(struct.pack('<I',len(h))+h+b''.join(out),9,mtime=0);open(O+'/hands.bin','wb').write(z);print('KB',len(z)>>10)
