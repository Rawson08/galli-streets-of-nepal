"""Where a material sits. usage: python find_mats.py <repo> <material prefix>"""
import sys,glob,struct,numpy as np,os
E0,N0,Z0=-232.25,-21.89,170.0
for p in sorted(glob.glob(sys.argv[1]+'/Data/gmesh/*.gmesh')):
    b=open(p,'rb').read();_,nv,nt,ns=struct.unpack_from('<IIII',b,4);piv=struct.unpack_from('<ddd',b,20);at=44;s=[]
    for _ in range(ns):n=struct.unpack_from('<H',b,at)[0];at+=2;s.append(b[at:at+n].decode());at+=n
    if not any(x.startswith(sys.argv[2]) for x in s):continue
    v=np.frombuffer(b,np.dtype([('p','<f4',3),('n','<f4',3),('uv','<f4',2),('c','u1',4)]),nv,at);at+=nv*36;tri=np.frombuffer(b,'<u4',nt*3,at).reshape(-1,3);at+=nt*12;mi=np.frombuffer(b,'<u2',nt,at);P=v['p'].astype('f8')+piv;P=np.stack([P[:,1]/100-E0,P[:,2]/100-Z0,-(P[:,0]/100-N0)],1)
    for i,x in enumerate(s):
        if x.startswith(sys.argv[2]):
            q=P[tri[mi==i]].reshape(-1,3)
            if len(q) and np.abs(q.mean(0)[[0,2]]).max()<700:print(os.path.basename(p),x,len(q)//3,'min',q.min(0).round(1),'max',q.max(0).round(1),'all mats',s)
