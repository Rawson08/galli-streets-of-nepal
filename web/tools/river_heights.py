# Heights, houses and river bed of an exported map (tools/export_world.py) as plain grids of 1 m, for tools/make_river_long.py. H = ground (under the bridges), TOP = what one walks on
# usage: python tools/river_heights.py <export folder> <out.npz>
import sys,gzip,struct,json,numpy as np
from PIL import Image,ImageDraw
W,O=sys.argv[1]+'/',sys.argv[2];man=json.load(open(W+'world.json'));x0,x1,z0,z1=man['bounds']
w=int(x1-x0)+1;h=int(z1-z0)+1;H=np.full((h,w),np.nan);TOP=H.copy();polys=[]
for k,v in man['tiles'].items():
    tx,tz=map(int,k.split('_'));b=gzip.open(W+f't/{k}.bin').read();p=0;s=[]
    for i in range(8):n=struct.unpack_from('<I',b,p)[0];s.append(b[p+4:p+4+n]);p+=4+n+(-n%4)
    q=s[6];n=129*129;d=lambda q:np.frombuffer(q[:2*n],'u1').reshape(2,n).T.copy().view('<i2').reshape(129,129).astype(int)
    a=d(q);a[:,0]=np.cumsum(a[:,0]);a=np.cumsum(a,1);u=np.cumsum(d(q[2*n+2052:]),1) if struct.unpack_from('<I',q,2*n+2048)[0] else 0*a
    j,i=int(tz*128-z0),int(tx*128-x0);TOP[j:j+129,i:i+129]=a/50+v[1];H[j:j+129,i:i+129]=(a-u)/50+v[1]
    q=s[7];p=4
    for _ in range(struct.unpack_from('<I',q)[0]):m,y,hh=struct.unpack_from('<Iff',q,p);p+=12;polys.append((np.frombuffer(q[p:p+8*m],'<f4').reshape(-1,2),hh));p+=8*m
im=Image.new('1',(w,h));dr=ImageDraw.Draw(im)
for xy,hh in polys:
    if hh>1.5 and len(xy)>2:dr.polygon([(a-x0,b-z0) for a,b in xy],fill=1,outline=1)
ro=Image.new('1',(w,h));dr=ImageDraw.Draw(ro)
for e in json.load(open(W+'roads.json')):
    p=[(e['p'][i]-x0,e['p'][i+1]-z0) for i in range(0,len(e['p']),2)];dr.line(p,fill=1,width=int(e['w']+4))
m=np.asarray(Image.open(W+'maps.webp').convert('L'))[2*(h-1):3*(h-1)];RB=np.pad(m,((0,1),(0,w-m.shape[1])),mode='edge')
np.savez_compressed(O,H=H.astype('f4'),TOP=TOP.astype('f4'),HS=np.asarray(im),RD=np.asarray(ro)&(TOP-H<.5),RB=RB,x0=x0,z0=z0);print(H.shape,'missing',np.isnan(H).sum())
