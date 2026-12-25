"""Heights of brick, running bond and tiles (red, green, blue of deep.webp), worked out from their bump pictures. usage: python bake_heights.py <repo> <out>"""
import sys,numpy as np
from PIL import Image
R,O=sys.argv[1:3];S=1024;out=[]
def solve(p,q):   # height whose slopes are closest to p (right) and q (down); the pictures repeat, so Fourier fits exactly
    u=np.fft.fftfreq(S)[None]*2j*np.pi;v=np.fft.fftfreq(S)[:,None]*2j*np.pi;P,Q=np.fft.fft2(p),np.fft.fft2(q);d=-(u*u+v*v);d[0,0]=1;Z=-(u*P+v*Q)/d;Z[0,0]=0
    e=np.abs(P-u*Z)**2+np.abs(Q-v*Z)**2;return np.fft.ifft2(Z).real,float(e[1:,1:].sum()/(np.abs(P)**2+np.abs(Q)**2)[1:,1:].sum())
for n in('red_bricks_04','running_bond_brick','ceramic_tiled_band'):
    a=np.asarray(Image.open(f'{R}/Data/pbr/{n}/nrm.png').convert('RGB').resize((S,S),Image.LANCZOS),float)/127.5-1;z=np.sqrt(np.clip(1-a[...,0]**2-a[...,1]**2,.05,1));p,q=-a[...,0]/z,-a[...,1]/z
    A,B=solve(p,q),solve(p,-q);h=min(A,B,key=lambda t:t[1])[0]
    lo=np.fft.ifft2(np.fft.fft2(h)*np.exp(-(np.hypot(np.fft.fftfreq(S)[None],np.fft.fftfreq(S)[:,None])*S/(14 if n=='red_bricks_04' else 2.2))**2)).real;h=h-lo   # no slow waves across the wall
    l,t=np.percentile(h,[3,82]);h=np.clip((h-l)/(t-l),0,1);print(n,'misfit y down %.3f, y up %.3f'%(A[1],B[1]),'mean',h.mean().round(2));out.append((h*255).astype('u1'))
Image.fromarray(np.dstack(out)).save(O+'/deep.webp',quality=84,method=6);Image.fromarray(np.hstack(out)).resize((1536,512)).save('build/_deep.png')
