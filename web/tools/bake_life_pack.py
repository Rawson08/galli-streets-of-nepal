"""Puts the pictures together (those of the shops: bake_shop_pack.py): goods.webp + cells.json, animals.webp. python -I tools/bake_life_pack.py <source folder> <out>"""
import sys,json,os,numpy as np
from PIL import Image,ImageFilter
S,O=sys.argv[1:3];W=S+'/work/';A=np.asarray
def bleed(im):   # colour under the cut-out edge, so no dark fringe appears when the picture is shrunk
    a=im.getchannel('A');rgb=im.convert('RGB');out=Image.new('RGB',im.size,(0,0,0));acc=None
    for r in(24,8,3,1):
        w=a.filter(ImageFilter.GaussianBlur(r));p=Image.composite(rgb,Image.new('RGB',im.size),a).filter(ImageFilter.GaussianBlur(r));wa=A(w).astype(float)[...,None]/255;q=np.where(wa>.004,A(p)/np.maximum(wa,.004),0 if acc is None else acc);acc=np.where(wa>.02,q,q if acc is None else acc)
    b=A(rgb).astype(float);m=(A(a)>250)[...,None];o=np.where(m,b,acc).clip(0,255).astype('u1');return Image.fromarray(np.dstack([o,A(a)]),'RGBA')
ONLY=len(sys.argv)>3 and sys.argv[3]=='animals';C={'cells':{}} if ONLY else json.load(open(W+'cells.json'));g=Image.new('RGBA',(8,8)) if ONLY else Image.open(W+'print.png').convert('RGBA')
for k,(x,y,w,h) in C['cells'].items():
    f=k if k.startswith('h_') else 'h_'+k
    if os.path.exists(W+f+'.png') and k in('steamer','basketveg','fabric') or k.startswith('h_'):g.paste(Image.open(W+f+'.png').convert('RGBA').resize((w,h),Image.LANCZOS),(x,y))
if not ONLY:bleed(g).save(O+'/goods.webp',quality=76,alpha_quality=70,method=6);json.dump(C,open(O+'/cells.json','w'),separators=(',',':'))
T=lambda n,s=512:A(Image.open(f'{S}/rb/{n}_color.tga').convert('RGB').resize((s,s),Image.LANCZOS)).astype(float)/255
L=lambda a:(a@[.3,.55,.15])[...,None];an=np.zeros((1024,2048,3));put=lambda i,a:an.__setitem__((slice(i//4*512,i//4*512+a.shape[0]),slice(i%4*512,i%4*512+a.shape[1])),a.clip(0,1))
cb=T('cow_brown');put(0,cb);put(1,T('cow_black'));l=L(cb);put(2,np.where(l<.12,cb*.9+.03,np.array([.74,.70,.63])*(.62+.75*np.clip(l,0,.62)+.35*(l-A(Image.fromarray((l[...,0]*255).astype('u1')).filter(ImageFilter.GaussianBlur(9))).astype(float)[...,None]/255))));put(3,T('goat_brown'));put(4,T('goat_white'))
# eight coats of street dogs, 256 each, painted by where on the dog each point lies (dogmap.npz: x to the side, y to the tail, z up; bake_life_animals.py)
d=T('shepherd_dog');l=L(d);m=np.load(W+'dogmap.npz');Mp=m['map'];X,Y,Z,HD=[Mp[...,i] for i in range(4)];TL=m['tail'];sm=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
blur=lambda a,r:A(Image.fromarray((np.clip(a,0,1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(r))).astype(float)/255
fur=np.clip(1+.55*(l[...,0]-blur(l[...,0],7))/(blur(l[...,0],7)+.12),.72,1.25)
near=lambda x,y,z:np.sqrt((abs(X)-x)**2+(Y-y)**2+(Z-z)**2)
face=np.maximum(1-sm(near(.05,-.60,.715),.012,.022),1-sm(near(0,-.705,.655),.022,.036))   # eyes and nose stay as they are, dark
face=np.maximum(face,HD*(1-sm(l[...,0],.03,.07))*(Y<-.55)*.8)
belly=np.clip(sm(-Z,-.42,-.33)*(1-sm(Y,.3,.36))*(Z>.27),0,1);chest=(1-sm(Y,-.44,-.33))*(Z<.56)*(HD<.5)*(1-sm(abs(X),.05,.09));sock=1-sm(Z,.07,.12);muzzle=HD*(1-sm(Y,-.66,-.58));tip=TL*sm(Y,.58,.63);back=sm(Z,.50,.60)*(Y>-.35)*(1-HD);ear=HD*sm(Z,.79,.82)
rn=np.random.default_rng(11);wv=lambda k,s:sum(np.sin(X*a+Y*b+Z*c+p) for a,b,c,p in np.c_[rn.normal(0,s,(k,3)),rn.uniform(0,6.3,k)])/k**.5
def coat(base,*marks,grain=1):
    c=np.ones((512,512,3))*np.array(base)
    for w,col in marks:c=c+(np.array(col)-c)*np.clip(w,0,1)[...,None]
    c=c*(1+(fur-1)*grain)[...,None]*(1-.16*(1-sm(Z,.0,.10)))[...,None]*(1+.05*wv(6,14))[...,None];return np.where(face[...,None]>.02,c*(1-face[...,None])+np.array([.07,.055,.05])*face[...,None],c)
W_=[.80,.76,.69];patch=lambda t:sm(wv(5,11),t,t+.12);p1,p2=patch(.25),patch(.1);stripes=sm(wv(4,12)+.9*np.sin(Y*230+3*wv(3,16)),.1,1.0)
coats=[coat([.66,.47,.29],(belly,[.80,.68,.50]),(muzzle*.7,[.26,.19,.14]),(back*.35,[.50,.33,.19])),
 coat([.47,.28,.16],(belly*.8,[.66,.48,.32]),(chest,W_),(sock,W_),(tip,W_)),
 coat([.105,.095,.09],(chest,W_),(sock,W_),(tip,W_),(muzzle*.5,[.30,.24,.20])),
 coat([.82,.76,.66],(ear,[.70,.50,.32]),(back*.3,[.74,.62,.46])),
 coat(W_,(p1,[.60,.37,.20]),(ear,[.50,.30,.17])),
 coat([.78,.75,.70],(p2,[.12,.11,.10]),(ear,[.12,.11,.10])),
 coat([.45,.32,.20],(stripes*.42*(1-HD),[.17,.12,.09]),(belly*.6,[.62,.48,.34]),(muzzle*.8,[.16,.12,.10]),(chest*.8,W_)),
 coat([.58,.47,.35],(back*.85,[.15,.13,.12]),(TL*(1-tip)*.6,[.18,.15,.13]),(muzzle*.8,[.17,.14,.12]),(belly,[.72,.62,.48]))]
hole=(HD+abs(Y)+Z==0)
def quad(l):
    q=[A(Image.fromarray((np.where(hole[...,None],c.mean((0,1)),c).clip(0,1)*255).astype('u1')).resize((256,256),Image.LANCZOS)).astype(float)/255 for c in l];return np.block([[[q[0]],[q[1]]],[[q[2]],[q[3]]]])
put(5,quad(coats[:4]));put(6,quad(coats[4:]))
r=T('rooster_brown',256);q=T('rooster_brown',256);red=((q[...,0]>q[...,1]*2.3)&(q[...,0]>.45))[...,None];w=np.where(red,q,np.array([.93,.9,.84])*(.6+1.0*np.clip(L(q)*1.3,0,.45)));put(7,np.block([[[r],[w]],[[np.where(red,q,q*[.45,.4,.42])],[q[...,[0,1,2]]*[1.15,.95,.8]]]]))
Image.fromarray((an*255).astype('u1')).save(O+'/animals.webp',quality=78,method=6)
for f in sorted(os.listdir(O)):print(f,os.path.getsize(O+'/'+f)>>10,'KB')
