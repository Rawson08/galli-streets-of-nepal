"""Repaints the player's clothes inside the two player models: red riding jacket with dark sleeves, indigo jeans, brown boots.
usage: python -I player_dress.py <original.glb> <out.glb>   (originals: the files bake_people.py writes and rider_s.glb)"""
import sys,json,struct,io,numpy as np
from PIL import Image,ImageFilter,ImageDraw
src,out=sys.argv[1:3];b=bytearray(open(src,'rb').read());n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);base=20+n+8
im=next(i for i in j['images'] if i['name'].endswith('body_color'));v=j['bufferViews'][im['bufferView']];o=base+v.get('byteOffset',0)
I=Image.open(io.BytesIO(b[o:o+v['byteLength']])).convert('RGB');N=I.size[0];a=np.asarray(I.resize((1024,1024),Image.LANCZOS)).astype(float)/255
y,x=np.mgrid[0:1024,0:1024];L=a@[.3,.6,.1];mx=a.max(2);mn=a.min(2);sat=(mx-mn)/(mx+1e-4);rng=np.random.default_rng(4)
noise=rng.normal(0,1,(1024,1024));twill=((x+y)%4<2)*.05
red=(a[...,0]>a[...,1]*1.7)&(sat>.45)&(y<930);side=(x<316)|(x>712);sleeve=side&(y>444)&(y<866);legs=side&(y<442);body=~side
def tone(c,k,l):return np.clip(np.array(c)*(l*k)[...,None],0,1)
r=a.copy()
# jeans: indigo, worn paler down the front of the thigh and at the knee
wear=np.exp(-((np.minimum(np.abs(x-75),np.abs(x-950)))/70.)**2)*np.exp(-((y-190)/150.)**2)
l=np.minimum(L,.3)*3.1+.18+twill+noise*.03+wear*.55;m=legs&(L>.03);r[m]=tone([.21,.29,.46],1.,l)[m]
seam=legs&(L>.42);r[seam]=[.62,.42,.2]
# jacket: deep red body, charcoal sleeves and shoulders, one mustard line
R=a[...,0]/.52;m=red&body;r[m]=tone([.56,.085,.07],1,R+noise*.02)[m]
yoke=body&(y>415)&(y<560)|body&(y>300)&(y<415)
m=(red|(L>.3))&(sleeve|yoke)&(y<866)&~(body&(np.abs(x-512)<34)&(y>510));r[m]=tone([.105,.115,.135],1,np.clip(R,.35,1.4)+.15+noise*.03)[m]
for lo,hi in((288,300),(560,572)):
    m=body&(y>=lo)&(y<hi)&(red|(L>.25));r[m]=tone([.86,.6,.16],1,np.clip(R,.6,1.2))[m]
m=sleeve&(L>.45)&(sat<.3);r[m]=[.8,.56,.15]
m=sleeve&(y>560)&(y<584)&(red|(L>.25));r[m]=tone([.86,.6,.16],1,np.clip(R,.6,1.2))[m]
# boots: worn brown leather
m=(y>866)&(sat<.35)&(L>.08)&(((x>214)&(x<430))|((x>594)&(x<812)));r[m]=tone([.36,.2,.105],1,.35+L*1.05+noise*.04)[m]
J=Image.fromarray((np.clip(r,0,1)*255).astype('uint8')).resize((N,N),Image.LANCZOS)
for q in range(88,20,-4):
    f=io.BytesIO();J.save(f,'WEBP',quality=q,method=6);d=f.getvalue()
    if len(d)<=v['byteLength']:break
b[o:o+len(d)]=d;v['byteLength']=len(d);h=json.dumps(j,separators=(',',':')).encode();assert len(h)<=n;h+=b' '*(n-len(h));b[20:20+n]=h
open(out,'wb').write(b);J.save(out+'.png') if len(sys.argv)>3 else None;print(out,N,'quality',q,len(d))
