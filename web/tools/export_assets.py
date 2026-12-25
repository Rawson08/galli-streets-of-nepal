"""The far skyline (the pictures of doors, windows and railings come from bake_facades.py). usage: python export_assets.py <repo> <build> <out>"""
import sys,json,gzip,struct,math,numpy as np
R,B,O=sys.argv[1:4]
E0,N0,Z0=-232.25,-21.89,170.;rec=[]
for (cx,cy),fp,fz,h,col in json.load(open(B+'/footprints.json')):
    x,zz=cx-E0,-(cy-N0)
    if math.hypot(x,zz)>2600:continue   # the houses of the map itself are there too: the game shows these boxes where the plain town is not loaded
    p=np.array(fp);e=np.roll(p,-1,0)-p;i=np.hypot(*e.T).argmax();u=e[i]/np.hypot(*e[i]);v=np.array([-u[1],u[0]]);a,b=p@u,p@v;c=(a.max()+a.min())/2*u+(b.max()+b.min())/2*v
    rec.append((x+c[0],fz-Z0,zz-c[1],a.max()-a.min(),b.max()-b.min(),h,math.atan2(u[1],u[0]),*[int(col[j:j+2],16) for j in(1,3,5)]))
# big ones first: from afar phones draw only those
rec.sort(key=lambda r:-r[3]*r[4]*(r[5]+3));r=np.array(rec);q=np.round(np.stack([r[:,0]*10,r[:,1]*10,r[:,2]*10,r[:,3]*10,r[:,4]*10,r[:,5]*10,r[:,6]*10000],1)).clip(-32768,32767).astype('<i2')
open(O+'/skyline.bin','wb').write(gzip.compress(q.T.tobytes()+r[:,7:].astype('u1').T.tobytes(),9,mtime=0))
json.dump({'skyline':len(r)},open(O+'/assets.json','w'),separators=(',',':'));print('skyline',len(r),{f:__import__('os').path.getsize(O+'/'+f) for f in('skyline.bin',)})
