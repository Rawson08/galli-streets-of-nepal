# Packs what tools/bake_trees.mjs drew. usage: python -I tools/trees_pack.py sheet|trees <work folder> <public/data/w>
import sys,json,os,gzip,struct
import numpy as np
from PIL import Image
from scipy import ndimage as nd
what,W,O=sys.argv[1:4];os.makedirs(O,exist_ok=True)
KINDS=['mango','peepal','sal','neem','ashoka','royal','sissoo','banana','boug','clump'];SMALL=['hedge','shrub','kans','ball','thuja','creeper','weed'];G=5
def rawim(n,s):return np.frombuffer(open(f'{W}/{n}.raw','rb').read(),np.uint8).reshape(s,s,4)
def shrink(a,f):   # colour weighted by coverage, in linear light
    a=a.astype(np.float32)/255;al=a[...,3:];c=a[...,:3]**2.2*al;h,w=a.shape[0]//f,a.shape[1]//f
    r=lambda x:x.reshape(h,f,w,f,-1).mean((1,3));A=r(al);C=r(c)/np.maximum(A,1e-4);return C**(1/2.2),A[...,0]
def spread(c,al,cells=None):   # colour under the clear parts, so that small copies have no dark rim
    ok=al>.35;i=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True) if ok.any() else None
    return c[tuple(i)] if ok.any() else c
u8=lambda x:(np.clip(x,0,1)*255+.5).astype(np.uint8)
if what=='sheet':
    a=rawim('sheet',4096)[::-1];c,al=shrink(a,2);q=512
    for y in range(4):
        for x in range(4):
            s=np.s_[y*q:y*q+q,x*q:x*q+q];c[s]=spread(c[s],al[s])
    im=Image.fromarray(np.dstack([u8(c),u8(al)]),'RGBA');im.save(f'{W}/sheet.png');im.save(f'{O}/leaves.webp',quality=82,alpha_quality=70,exact=True,method=6)
    f=np.dstack([u8(c),u8(al)])
    s2=np.dstack([f.astype(np.float32)[...,:3]/255,f[...,3:].astype(np.float32)/255]);c2,a2=shrink(u8(s2),2)
    for y in range(4):
        for x in range(4):
            q=256;s=np.s_[y*q:y*q+q,x*q:x*q+q];c2[s]=spread(c2[s],a2[s])
    Image.fromarray(np.dstack([u8(c2),u8(a2)]),'RGBA').save(f'{O}/leaves_s.webp',quality=78,alpha_quality=50,exact=True,method=6)
else:
    meta=json.load(open(W+'/meta.json'))
    for tile,suf,q,aq in((192,'',74,40),(128,'_s',68,25)):
        S=tile*16;C=np.zeros((S,S,3),np.float32);A=np.zeros((S,S),np.float32);h=tile//2;N=np.full((S//2,S//2,3),.5,np.float32)
        for k,n in enumerate(KINDS):
            c0=rawim(f'imp_{n}0',1920);n0=rawim(f'imp_{n}1',1920)
            for j in range(G):
                for i in range(G):
                    s=np.s_[j*384:j*384+384,i*384:i*384+384];t=k*25+j*G+i;X,Y=t%16*tile,t//16*tile   # rows count upwards inside a tile (v up)
                    c,al=shrink(c0[s],384//tile);C[Y:Y+tile,X:X+tile]=spread(c,al);A[Y:Y+tile,X:X+tile]=al
                    m=n0[s].astype(np.float32)/255;w=m[...,3:]>.5;f=384//h;mm=(m[...,:3]*w).reshape(h,f,h,f,3).sum((1,3));ww=w.reshape(h,f,h,f,1).sum((1,3));v=mm/np.maximum(ww,1);v=spread(v,(ww[...,0]/f/f));N[Y//2:Y//2+h,X//2:X//2+h]=v
        Image.fromarray(np.dstack([u8(C),u8(A)]),'RGBA').save(f'{O}/far{suf}.webp',quality=q,alpha_quality=aq,exact=True,method=6);Image.fromarray(u8(N),'RGB').save(f'{O}/farn{suf}.webp',quality=80,method=6)
        if not suf:Image.fromarray(np.dstack([u8(C),u8(A)]),'RGBA').save(f'{W}/far.png');Image.fromarray(u8(N)).save(f'{W}/farn.png')
    # models: position 2 mm steps, normal + sway, uv, tint + shade
    for lod in(0,1):
        head={};body=b''
        for n in[k for k in KINDS+SMALL if k!='clump']:
            m=json.load(open(f'{W}/m_{n}{lod}.json'));P=np.array(m['P'],np.float32).reshape(-1,3);nv=len(P);I=np.array(m['I'],np.uint16);a=lambda k,d,s,t:np.clip(np.round(np.array(m[k],np.float32).reshape(-1,d)*s),-32768,65535).astype(t)
            col=np.array(m['C'],np.float32).reshape(-1,4);col[:,:3]*=.5   # tint is stored at half
            parts=[a('P',3,500,np.int16),a('N',3,127,np.int8),a('W',1,255,np.uint8),a('U',2,65535,np.uint16),np.clip(col*255+.5,0,255).astype(np.uint8),I]
            head[n]=[len(body),nv,len(I)];body+=b''.join(p.T.tobytes() if p.ndim>1 else p.tobytes() for p in parts);body+=b'\0'*(-len(body)%4)
        h=json.dumps({'m':head,'far':{k:[round(meta[k][q],3) for q in('mid','ex','ey','top')] for k in KINDS}}).encode();h+=b' '*(-len(h)%4);open(f'{O}/near{"_s" if lod else ""}.bin','wb').write(gzip.compress(struct.pack('<I',len(h))+h+body,9,mtime=0))
for f in sorted(os.listdir(O)):print(f,os.path.getsize(O+'/'+f)>>10,'KB')
