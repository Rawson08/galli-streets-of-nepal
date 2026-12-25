"""Outlines of the lamps of our own vehicles, read from the model itself (near level): head lamps, indicators, tail lamps -> entries for src/lampshapes.json (see tools/lamps/README.txt).
python tools/variety/lampout.py <out.json> <Type=Mesh> .."""
import json,sys,struct
import numpy as np
def read(n):
    b=open(f'build/own/{n}.own','rb').read();h=struct.unpack('<I',b[:4])[0];H=json.loads(b[4:4+h]);o=4+h;R=[]
    for part,m,k,off,*_ in H['levels']['near']:
        if part!='body':continue
        R.append((H['mats'][m][0],np.frombuffer(b,'<f4',k*27,o+off).reshape(k,3,9)))
    return R,H['info']
def hull(P):
    P=sorted(set(map(tuple,np.round(P,1).tolist())))
    if len(P)<3:return P
    f=lambda S:__import__('functools').reduce(lambda a,p:(lambda q:q+[p])(cut(a,p)),S,[])
    def cut(a,p):
        while len(a)>1 and (a[-1][0]-a[-2][0])*(p[1]-a[-2][1])-(a[-1][1]-a[-2][1])*(p[0]-a[-2][0])<=0:a=a[:-1]
        return a
    return f(P)[:-1]+f(P[::-1])[:-1]
def few(H,n=9):
    H=list(H);ar=lambda a,b,c:abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
    while len(H)>n or len(H)>4 and min(ar(H[i-1],H[i],H[(i+1)%len(H)]) for i in range(len(H)))<1.2:i=min(range(len(H)),key=lambda i:ar(H[i-1],H[i],H[(i+1)%len(H)]));H.pop(i)
    return H
def groups(T):
    """triangles (z,y in cm) that lie together"""
    B=[[t.min(0),t.max(0),[t]] for t in T];ch=True
    while ch:
        ch=False;o=[]
        for b in B:
            for q in o:
                if (b[0]<=q[1]+.8).all() and (b[1]>=q[0]-.8).all():q[0]=np.minimum(q[0],b[0]);q[1]=np.maximum(q[1],b[1]);q[2]+=b[2];ch=True;break
            else:o.append(b)
        B=o
    return [np.concatenate(b[2]) for b in B]
out={}
for a in sys.argv[2:]:
    t,n=a.split('=') if '=' in a else (a,a);R,I=read(n);e=dict(warm=.75,pow=.9 if I['wid']<2 else 1.1,x=[9.,9.]);S=dict(f=[],r=[])
    for side,sg in(('f',1),('r',-1)):
        for ms,k in((('lamp','S:lens','lampd','bulb'),'L'),(('red',),'T'),(('amber',),'B'),(('white',),'R')):
            if side=='f' and k in 'TR' or side=='r' and k=='L':continue
            L=[]
            for m,V in R:
                if m in ms:
                    c=V[...,:3].mean(1);nn=V[...,3].mean(1)*sg;s=(c[:,0]*sg>I['len']*.30)&(c[:,2]>.05)&(nn>.25);L.append(V[s][...,:3])
            if not L or not sum(map(len,L)):continue
            P=np.concatenate(L)
            for G in sorted(groups([np.stack([q[:,2]*100,q[:,1]*100],1) for q in P]),key=lambda g:-np.ptp(g[:,0])*np.ptp(g[:,1])):
                if np.ptp(G[:,0])*np.ptp(G[:,1])<6 or G[:,1].max()>.72*I['hgt']*100:continue
                H=few(hull(G));kk='H' if k=='L' and any(q[0]=='L' for q in S[side]) else k;S[side].append([kk]+[round(float(v),1) for p in H for v in p]);e['x'][0 if sg>0 else 1]=min(e['x'][0 if sg>0 else 1],round(float((P[...,0]*sg).min())-.04,2))
    order='TPLHRB';e['f']=sorted(S['f'],key=lambda q:order.index(q[0]));e['r']=sorted(S['r'],key=lambda q:order.index(q[0]));out[t]=e;print(t,e['x'],[(q[0],len(q)//2,min(q[1::2]),max(q[1::2]),min(q[2::2]),max(q[2::2])) for q in e['f']],'|',[(q[0],len(q)//2,min(q[1::2]),max(q[1::2]),min(q[2::2]),max(q[2::2])) for q in e['r']])
json.dump(out,open(sys.argv[1],'w'))
