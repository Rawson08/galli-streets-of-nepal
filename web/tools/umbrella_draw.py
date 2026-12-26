import json,sys,os,numpy as np
from PIL import Image,ImageDraw
D,O=sys.argv[1:3];L=json.load(open(D+'/list.json'));W,H=230,430;V=[('front',0),('side',-1.571),('back',3.1416)];out=Image.new('RGB',(W*3*min(3,len(L)),H*((len(L)+2)//3)));dr=ImageDraw.Draw(out)
for i,l in enumerate(L):
    r=lambda n,t,c:np.fromfile(f'{D}/{i}_{n}.bin',t).reshape(-1,c);tx=np.array(Image.open(f"public/data/c/{l['w']}_1024.webp").convert('RGB')).astype(float)/255;M=[(r('P','<f4',3),r('T','<u4',3),r('U','<f4',2),0)]
    if os.path.exists(f'{D}/{i}_gP.bin'):M.append((r('gP','<f4',3),r('gT','<u4',3),r('gU','<f4',2),1))
    for v,(vn,yaw) in enumerate(V):
        im=np.ones((H,W,3))*[.62,.67,.70];zb=np.full((H,W),1e9);c,s=np.cos(yaw),np.sin(yaw)
        for P,T,U,g in M:
            X=P[:,0]*c-P[:,2]*s;Z=P[:,0]*s+P[:,2]*c;d=6-Z;k=H*2.55;sx=W/2+X/d*k;sy=H-22-(P[:,1]-0)/d*k+0;w3=np.c_[X,P[:,1],Z]
            for t in T:
                x=sx[t];y=sy[t];x0,x1,a0,a1=int(max(0,x.min())),int(min(W-1,x.max()+1)),int(max(0,y.min())),int(min(H-1,y.max()+1))
                if x1<x0 or a1<a0:continue
                E=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
                if abs(E)<1e-9:continue
                gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(a0,a1+1));u=((y[1]-y[2])*(gx-x[2])+(x[2]-x[1])*(gy-y[2]))/E;w=((y[2]-y[0])*(gx-x[2])+(x[0]-x[2])*(gy-y[2]))/E;q=1-u-w;z=u*d[t[0]]+w*d[t[1]]+q*d[t[2]];m=(u>=-1e-6)&(w>=-1e-6)&(q>=-1e-6)&(z<zb[a0:a1+1,x0:x1+1])
                if not m.any():continue
                n=np.cross(w3[t[1]]-w3[t[0]],w3[t[2]]-w3[t[0]]);n=n/max(np.linalg.norm(n),1e-9);n=n if n[2]>=0 else -n;li=.45+.6*max(0,n@np.array([-.4,.6,.69]));uv=(u[...,None]*U[t[0]]+w[...,None]*U[t[1]]+q[...,None]*U[t[2]])
                C=(np.where(uv[...,:1]>.5,.12,np.where(np.floor(uv[...,:1]*32)%2<1,1,.75))*np.array([.55,.13,.16])) if g else np.minimum(1,tx[(uv[...,1]*1023).astype(int).clip(0,1023),(uv[...,0]*1023).astype(int).clip(0,1023)]*1.5)
                zb[a0:a1+1,x0:x1+1][m]=z[m];im[a0:a1+1,x0:x1+1][m]=(C*li)[m]
        out.paste(Image.fromarray((im.clip(0,1)*255).astype(np.uint8)),((i%3*3+v)*W,i//3*H))
    dr.text((i%3*3*W+4,i//3*H+4),l['a'],fill='black')
out.save(O,quality=90)
