"""Puts the pictures together (those of the shops: bake_shop_pack.py): goods.webp + cells.json, animals.webp. python -I tools/bake_life_pack.py <source folder> <out>"""
import sys,json,os,numpy as np
from PIL import Image,ImageFilter
S,O=sys.argv[1:3];W=S+'/work/';A=np.asarray
def bleed(im):   # colour under the cut-out edge, so no dark fringe appears when the picture is shrunk
    a=im.getchannel('A');rgb=im.convert('RGB');out=Image.new('RGB',im.size,(0,0,0));acc=None
    for r in(24,8,3,1):
        w=a.filter(ImageFilter.GaussianBlur(r));p=Image.composite(rgb,Image.new('RGB',im.size),a).filter(ImageFilter.GaussianBlur(r));wa=A(w).astype(float)[...,None]/255;q=np.where(wa>.004,A(p)/np.maximum(wa,.004),0 if acc is None else acc);acc=np.where(wa>.02,q,q if acc is None else acc)
    b=A(rgb).astype(float);m=(A(a)>250)[...,None];o=np.where(m,b,acc).clip(0,255).astype('u1');return Image.fromarray(np.dstack([o,A(a)]),'RGBA')
C=json.load(open(W+'cells.json'));g=Image.open(W+'print.png').convert('RGBA')
for k,(x,y,w,h) in C['cells'].items():
    f=k if k.startswith('h_') else 'h_'+k
    if os.path.exists(W+f+'.png') and k in('steamer','basketveg','fabric') or k.startswith('h_'):g.paste(Image.open(W+f+'.png').convert('RGBA').resize((w,h),Image.LANCZOS),(x,y))
bleed(g).save(O+'/goods.webp',quality=76,alpha_quality=70,method=6);json.dump(C,open(O+'/cells.json','w'),separators=(',',':'))
T=lambda n,s=512:A(Image.open(f'{S}/rb/{n}_color.tga').convert('RGB').resize((s,s),Image.LANCZOS)).astype(float)/255
L=lambda a:(a@[.3,.55,.15])[...,None];an=np.zeros((1024,2048,3));put=lambda i,a:an.__setitem__((slice(i//4*512,i//4*512+a.shape[0]),slice(i%4*512,i%4*512+a.shape[1])),a.clip(0,1))
cb=T('cow_brown');put(0,cb);put(1,T('cow_black'));l=L(cb);put(2,np.where(l<.12,cb*.9+.03,np.array([.74,.70,.63])*(.62+.75*np.clip(l,0,.62)+.35*(l-A(Image.fromarray((l[...,0]*255).astype('u1')).filter(ImageFilter.GaussianBlur(9))).astype(float)[...,None]/255))));put(3,T('goat_brown'));put(4,T('goat_white'))
d=T('shepherd_dog');l=L(d);tan=np.array([.80,.58,.36]);put(5,tan*(.42+1.0*np.clip(l*1.7,0,.75)))
yy,xx=np.mgrid[0:512,0:512]/512;rng=np.random.default_rng(3);n=sum(np.sin(xx*a+yy*b+c) for a,b,c in rng.uniform(-22,22,(7,3)));m=(1/(1+np.exp(-n*5)))[...,None];put(6,(m*np.array([.86,.83,.78])+(1-m)*np.array([.12,.10,.09]))*(.6+1.1*np.clip(l,0,.45)))
r=T('rooster_brown',256);q=T('rooster_brown',256);red=((q[...,0]>q[...,1]*2.3)&(q[...,0]>.45))[...,None];w=np.where(red,q,np.array([.93,.9,.84])*(.6+1.0*np.clip(L(q)*1.3,0,.45)));put(7,np.block([[[r],[w]],[[np.where(red,q,q*[.45,.4,.42])],[q[...,[0,1,2]]*[1.15,.95,.8]]]]))
Image.fromarray((an*255).astype('u1')).save(O+'/animals.webp',quality=78,method=6)
for f in sorted(os.listdir(O)):print(f,os.path.getsize(O+'/'+f)>>10,'KB')
