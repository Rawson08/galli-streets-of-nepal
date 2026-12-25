"""Shop pictures for the game: shops.webp (all kinds, small, for shops further off) and s/<kind>.webp (one sharp sheet per kind, fetched near a shop). python -I tools/bake_shop_pack.py <work folder> <public/data/l>
Sheet 1024 x 1152: shelf 1024x608, counter 1024x288 below it, then 512x256 how far things stand out (left) and the shape of the counter (right)."""
import sys,os,numpy as np
from PIL import Image,ImageFilter
W,O=sys.argv[1:3];Q=int(sys.argv[3]) if len(sys.argv)>3 else 58;os.makedirs(O+'/s',exist_ok=True);A=np.asarray;L=Image.LANCZOS;N=28
CTR=[0,6,1,1,3,7,4,2,-1,1,-1,9,8,-1,7,10,0,-1,-1,1,9,-1,9,2,-1,-1,11,9]   # the same list stands in src/shopfronts.js
def bleed(im):
    a=im.getchannel('A');rgb=im.convert('RGB');acc=None
    for r in(24,8,3,1):
        w=a.filter(ImageFilter.GaussianBlur(r));p=Image.composite(rgb,Image.new('RGB',im.size),a).filter(ImageFilter.GaussianBlur(r));wa=A(w).astype(float)[...,None]/255;q=np.where(wa>.004,A(p)/np.maximum(wa,.004),0 if acc is None else acc);acc=np.where(wa>.02,q,q if acc is None else acc)
    b=A(rgb).astype(float);m=(A(a)>250)[...,None];o=np.where(m,b,acc).clip(0,255).astype('u1');return Image.fromarray(np.dstack([o,A(a)]),'RGBA')
sharp=lambda im:im.filter(ImageFilter.UnsharpMask(1.2,60,2))
srgb=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.power(np.maximum(v,1e-6),1/2.4)-.055)   # the chip turns pictures into linear light: numbers have to go in the other way round
shop=[Image.open(f'{W}/shop{i}.png').convert('RGB') for i in range(N)];ctr=[Image.open(f'{W}/ctr{i}.png').convert('RGBA') for i in range(12)]
far=Image.new('RGBA',(1024,1736),(0,0,0,0))
for i,s in enumerate(shop):far.paste(s.resize((256,200),L),(i%4*256,i//4*200))
for i,s in enumerate(ctr):far.paste(bleed(s.resize((256,112),L)),(i%4*256,1400+i//4*112))
far.save(O+'/shops.webp',quality=72,alpha_quality=60,method=6);tot=0
for i,s in enumerate(shop):
    p=Image.new('RGB',(1024,1152),(0,0,0));p.paste(sharp(s.resize((1024,608),L)),(0,0));d=A(Image.open(f'{W}/shop{i}_d.png').convert('L').resize((512,256),Image.BOX)).astype(float)/255
    p.paste(Image.fromarray((srgb(d)*255).round().astype('u1')).convert('RGB'),(0,896))
    if CTR[i]>=0:c=bleed(ctr[CTR[i]].resize((1024,288),L));p.paste(sharp(c.convert('RGB')),(0,608));p.paste(c.getchannel('A').resize((512,256),L).convert('RGB'),(512,896))
    f=f'{O}/s/{i}.webp';p.save(f,quality=Q,method=6);tot+=os.path.getsize(f)
print('far',os.path.getsize(O+'/shops.webp')>>10,'KB; near',tot>>10,'KB in all,',tot//N>>10,'KB each')
# the people behind the counters: photographed on black and on white, the difference is what can be seen through
if os.path.exists(W+'/keep00.png'):
    a,b=[np.concatenate([A(Image.open(f'{W}/keep{r}{i}.png').convert('RGB')).astype(float) for r in range(4)]) for i in(0,1)];al=(255-(b-a).max(2)).clip(0,255);m=(al>128)[...,None];k=Image.fromarray(np.dstack([np.where(m,a,0),al*m[...,0]]).astype('u1'),'RGBA').resize((1536,1600),L);k=bleed(k);k.save(O+'/keepers.webp',quality=74,alpha_quality=60,method=6);print('keepers',os.path.getsize(O+'/keepers.webp')>>10,'KB')
