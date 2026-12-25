"""What is in an exported area, and what is wrong with it: weight, holes in the ground, roads without surface, houses standing on roads, steps, bridges, borders.
usage: python measure_area.py <folder written by export_world.py> [x0,x1,z0,z1 in metres: count only inside / default all]"""
import sys,json,gzip,struct,os,math,collections,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import label
O=sys.argv[1];W=json.load(open(O+'/world.json'));T=128;X0,X1,Z0,Z1=W['bounds'];C=[float(v) for v in sys.argv[2].split(',')] if len(sys.argv)>2 else W['bounds'];nx,nz=int(X1-X0),int(Z1-Z0)
H=np.full((nz+1,nx+1),np.nan);PV=np.zeros((nz,nx),bool);UN=np.zeros((nz+1,nx+1));GR=np.zeros((nz,nx),bool);BL=np.zeros((nz,nx),bool);polys=[];size=[];ntri=[];nobj=[];raw=[]
pl16=lambda b,o,n,k:np.stack([(b[o+c*2*n:o+c*2*n+n].astype('i4')|b[o+(c*2+1)*n:o+(c*2+1)*n+n].astype('i4')<<8).astype('<u2').astype('i2') for c in range(k)],1)
for key,t in W['tiles'].items():
    tx,tz=map(int,key.split('_'));z=open(f'{O}/t/{key}.bin','rb').read();d=gzip.decompress(z);b=np.frombuffer(d,'u1');size.append(len(z));raw.append(len(d));o=0;S=[]
    while o<len(d):n=struct.unpack_from('<I',d,o)[0];S.append((o+4,n));o+=4+n+(-n%4)
    i,j=int(tx*T-X0),int(tz*T-Z0);o,n=S[0];nt=0
    im=Image.new('L',(256,256));dr=ImageDraw.Draw(im)
    if n:
        nv,ni,_,_=struct.unpack_from('<IIII',d,o);p=pl16(b,o+16,nv,3).astype('i8').cumsum(0);p=((p+32768)%65536-32768)/200;q=o+16+nv*(6+3+1+3);m=ni*3
        z4=b[q:q+m].astype('u4')|b[q+m:q+2*m].astype('u4')<<8|b[q+2*m:q+3*m].astype('u4')<<16|b[q+3*m:q+4*m].astype('u4')<<24;ix=((z4>>1).astype('i8')^-(z4&1).astype('i8')).cumsum();nt=ni
        for tr in p[ix.reshape(-1,3)][:,:,[0,2]]:dr.polygon([((x+64)*2,(y+64)*2) for x,y in tr],fill=1)
    GR[j:j+128,i:i+128]=np.asarray(im).reshape(128,2,128,2).max((1,3))>0
    if S[1][1]:nt+=struct.unpack_from('<I',d,S[1][0]+4)[0]
    ntri.append(nt);nobj.append(struct.unpack_from('<I',d,S[5][0])[0])
    o=S[6][0];M=129*129;dh=(b[o:o+M].astype('i4')|b[o+M:o+2*M].astype('i4')<<8).astype('<u2').astype('i2').reshape(129,129).astype('i8');dh[:,0]=dh[:,0].cumsum();h=dh.cumsum(1)&65535;H[j:j+129,i:i+129]=h/50+t[1]
    PV[j:j+128,i:i+128]=np.unpackbits(b[o+2*M:o+2*M+2048]).reshape(128,128)
    if struct.unpack_from('<I',d,o+2*M+2048)[0]:
        q=o+2*M+2052;UN[j:j+129,i:i+129]=((b[q:q+M].astype('i4')|b[q+M:q+2*M].astype('i4')<<8).astype('<u2').astype('i2').reshape(129,129).astype('i8').cumsum(1)&65535)/50
    o=S[7][0];n=struct.unpack_from('<I',d,o)[0];o+=4
    for _ in range(n):
        c,y,hh=struct.unpack_from('<Iff',d,o);o+=12;v=np.frombuffer(d,'<f4',c*2,o).reshape(-1,2);o+=c*8;polys.append((v,y,hh))
big=Image.new('L',(nx*2,nz*2));dr=ImageDraw.Draw(big)
for v,y,h in polys:
    if h>1.5:dr.polygon([((a-X0)*2,(c-Z0)*2) for a,c in v],fill=255)
B2=np.asarray(big)>0;BL=B2.reshape(nz,2,nx,2).all((1,3))
inn=np.zeros((nz,nx),bool);inn[int(C[2]-Z0):int(C[3]-Z0),int(C[0]-X0):int(C[1]-X0)]=True
kb=lambda f:os.path.getsize(O+'/'+f)/1024
hs=[p for p in polys if p[2]>1.5 and C[0]<p[0][:,0].mean()<C[1] and C[2]<p[0][:,1].mean()<C[3]]
print('area',C,'tiles',len(size),'tile files MB %.2f'%(sum(size)/1e6),'largest KB',max(size)>>10,'unpacked MB %.1f largest %.2f'%(sum(raw)/1e6,max(raw)/1e6));print('triangles in tiles k',sum(ntri)//1000,'largest',max(ntri),'objects',sum(nobj),'houses',len(hs))
print('other files KB',{f:round(kb(f)) for f in('town.bin','maps.webp','roads.json','world.json','far.bin','land.webp','shore.webp','signs.webp') if os.path.exists(O+'/'+f)})
def spots(m,least,name):
    l,n=label(m,np.ones((3,3)));s=np.bincount(l.ravel());s[0]=0;k=[i for i in np.argsort(-s) if s[i]>=least];print(name,int(m.sum()),'m2 in',len(k),'places of at least',least,'m2:',[(int(s[i]),*(int(q) for q in (np.argwhere(l==i).mean(0)[::-1]+[X0,Z0]))) for i in k[:14]]);return l
spots(~GR&~BL&inn,3,'holes in the ground')
R=json.load(open(O+'/roads.json'));R=[{**r,'p':(np.array(r['p']).reshape(-1,2).cumsum(0)/10).ravel().tolist()} for r in R['d']] if 'd' in R else R;L=collections.Counter();miss=[];on=[];steps=[];gaps=[]
at=lambda A,x,z:A[min(nz-1,max(0,int(z-Z0))),min(nx-1,max(0,int(x-X0)))]
def hz(x,z):x=min(nx-1.001,max(0,x-X0));z=min(nz-1.001,max(0,z-Z0));i,j=int(x),int(z);f,g=x-i,z-j;return (H[j,i]*(1-f)+H[j,i+1]*f)*(1-g)+(H[j+1,i]*(1-f)+H[j+1,i+1]*f)*g
for r in R:
    p=np.array(r['p']).reshape(-1,2);last=None
    for a,c in zip(p[:-1],p[1:]):
        l=np.hypot(*(c-a))
        if l<.01:continue
        if not(C[0]<a[0]<C[1] and C[2]<a[1]<C[3]):last=None;continue
        L[r['c']]+=l;d=(c-a)/l
        for s in np.arange(0,l,1.):
            x,z=a+d*s
            if not at(PV,x,z) and r['c']!='track':miss.append((x,z))
            for o in(-.35,0,.35):
                u,w=x-d[1]*o*r['w'],z+d[0]*o*r['w'];k=B2[min(2*nz-1,max(0,int((w-Z0)*2))),min(2*nx-1,max(0,int((u-X0)*2)))]
                if k:on.append((u,w,r['w'],o))
            h=hz(x,z)
            if last is not None and abs(h-last)>.45:steps.append((round(h-last,2),int(x),int(z),r['c']))
            last=h
def group(pts,R=12):
    g=[]
    for q in pts:
        for c in g:
            if abs(c[0]-q[0])<R and abs(c[1]-q[1])<R:c[2]+=1;break
        else:g.append([int(q[0]),int(q[1]),1])
    return sorted(g,key=lambda c:-c[2])
print('road metres',{k:round(v) for k,v in L.items()},'roads',len(R))
g=group(miss);print('road without surface',len(miss),'m in',len(g),'places',g[:16]);g=group([q for q in on if q[3]==0]);print('house on the middle of a road',sum(c[2] for c in g),'m in',len(g),'places',g[:16]);g=group(on);print('house on any part of a road',len(on),'points in',len(g),'places')
g=group([(a,b) for _,a,b,_ in steps]);steps.sort(key=lambda s:-abs(s[0]));print('steps over .45 m along a road',len(steps),'in',len(g),'places, worst',steps[:12])
l,n=label(UN[:nz,:nx]>1.2);s=np.bincount(l.ravel());print('bridges, places with room below:',[(int(s[i]),*(int(q) for q in np.argwhere(l==i).mean(0)[::-1]+[X0,Z0])) for i in range(1,n+1) if s[i]>25])
f=np.frombuffer(gzip.open(O+'/far.bin').read(),'u1');F=W['far'];n=F['nx']*F['nz'];fh=((f[:n].astype(int)|f[n:].astype(int)<<8)/F['k']+F['y0']).reshape(F['nz'],F['nx'])
def far(x,z):u=(x-F['x0'])/F['step'];v=(F['z0']-z)/F['step'];i,j=int(u),int(v);a,b=u-i,v-j;return (fh[j,i]*(1-a)+fh[j,i+1]*a)*(1-b)+(fh[j+1,i]*(1-a)+fh[j+1,i+1]*a)*b
for nm,P in(('west',[(X0,z) for z in range(int(Z0),int(Z1),8)]),('east',[(X1-1,z) for z in range(int(Z0),int(Z1),8)]),('north',[(x,Z0) for x in range(int(X0),int(X1),8)]),('south',[(x,Z1-1) for x in range(int(X0),int(X1),8)])):
    a=np.array([hz(*p) for p in P]);d=np.array([hz(*p)-far(*p) for p in P]);print('border',nm,'height %.0f..%.0f'%(a.min(),a.max()),'against the far hills: median %.2f worst %.1f'%(np.median(np.abs(d)),d[np.abs(d).argmax()]),'steepest %.2f'%(np.abs(np.diff(a)).max()/8))
ends=[]
for r in R:
    p=np.array(r['p']).reshape(-1,2)
    for e in(p[0],p[-1]):
        if min(e[0]-X0,X1-e[0],e[1]-Z0,Z1-e[1])<12:ends.append((int(e[0]),int(e[1]),r['c'],r['w']))
print('roads that leave the map',len(ends),sorted(ends,key=lambda e:-e[3])[:24])
