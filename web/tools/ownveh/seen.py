"""Used by bring.mjs: which triangles can be seen from anywhere outside? Parts that lie inside other parts are left out before thinning. seen.py <file in> <file out>"""
import sys,bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
raw=open(sys.argv[1],'rb').read();n=np.frombuffer(raw[:4],'<u4')[0];P=np.frombuffer(raw[4:4+n*36],'<f4').reshape(n,3,3).astype(float);thru=np.frombuffer(raw[4+n*36:4+n*37],np.uint8)
s=P[thru==0];t=BVHTree.FromPolygons([tuple(p) for p in s.reshape(-1,3).tolist()],[(i,i+1,i+2) for i in range(0,len(s)*3,3)])
k=np.arange(48)+.5;ph=np.arccos(1-2*k/48);th=np.pi*(1+5**.5)*k;D=np.stack([np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)],1);D=D[D[:,1]>-.6]   # nobody looks from under the road
out=np.zeros(n,np.uint8);W=np.array([[1/3,1/3,1/3],[.8,.1,.1],[.1,.8,.1],[.1,.1,.8]]);N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
for i in range(n):
    f=D@N[i];d=D[f>.08]
    for w in W:
        a=Vector(w@P[i]+N[i]*.0012)
        if any(t.ray_cast(a,Vector(r),4)[0] is None for r in d):out[i]=1;break
open(sys.argv[2],'wb').write(out.tobytes());print('seen',int(out.sum()),'of',n)
