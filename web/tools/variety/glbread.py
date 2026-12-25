"""Reads a plain glb into triangles with world places, by node and material. Only numbers and pictures are taken from the file."""
import json,struct,io
import numpy as np
A=np.asarray
T={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32};K={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
class Glb:
    def __init__(s,f):
        b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];s.j=json.loads(b[20:20+n]);s.b=b[28+n:];s.world={}
        for r in s.j['scenes'][s.j.get('scene',0)]['nodes']:s.walk(r,np.eye(4),None)
    def walk(s,i,M,up):
        n=s.j['nodes'][i];L=np.eye(4)
        if 'matrix' in n:L=A(n['matrix'],float).reshape(4,4).T
        else:
            x,y,z,w=n.get('rotation',[0,0,0,1]);R=A([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]);L[:3,:3]=R*A(n.get('scale',[1,1,1]));L[:3,3]=n.get('translation',[0,0,0])
        M=M@L;s.world[i]=(n.get('name',''),M,up,n.get('mesh'))
        for c in n.get('children',[]):s.walk(c,M,i)
    def acc(s,i):
        a=s.j['accessors'][i];v=s.j['bufferViews'][a['bufferView']];t=T[a['componentType']];k=K[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);sz=np.dtype(t).itemsize*k;st=v.get('byteStride',sz);r=np.frombuffer(s.b,np.uint8,count=st*(a['count']-1)+sz,offset=o);r=np.lib.stride_tricks.as_strided(r,(a['count'],sz),(st,1)).copy().view(t).reshape(a['count'],k)
        return r.astype(float)/np.iinfo(t).max if a.get('normalized') else r
    def tris(s,i):
        """[(material number, P(n,3,3), N, UV or None)..] of node i"""
        nm,M,up,m=s.world[i];out=[]
        if m is None:return out
        W=np.linalg.inv(M[:3,:3]).T;fl=np.linalg.det(M[:3,:3])<0
        for p in s.j['meshes'][m]['primitives']:
            a=p['attributes'];P=s.acc(a['POSITION'])@M[:3,:3].T+M[:3,3];N=s.acc(a['NORMAL'])@W.T;N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);I=s.acc(p['indices']).astype(int).reshape(-1,3) if 'indices' in p else np.arange(len(P)).reshape(-1,3);I=I[:,::-1] if fl else I;out.append((p.get('material',-1),P[I],N[I],s.acc(a['TEXCOORD_0']).astype(float)[I] if 'TEXCOORD_0' in a else None))
        return out
    def under(s,name):
        """numbers of the nodes with this name and of all below"""
        r=[i for i,w in s.world.items() if w[0]==name]
        for i,w in s.world.items():
            if w[2] in r and i not in r:r.append(i)
        return r
    def image(s,i):
        from PIL import Image
        v=s.j['bufferViews'][s.j['images'][i]['bufferView']];o=v.get('byteOffset',0);return Image.open(io.BytesIO(s.b[o:o+v['byteLength']])).convert('RGB')
