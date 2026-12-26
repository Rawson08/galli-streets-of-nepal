# Smaller pictures inside the close models of parked vehicles (public/data/v/*.glb): 1024 dots a side only where there is that much to see.
# Relief and roughness: half the size (on the graphics chip that is what the 1024 one shows anyway, unless one stands closer than about a metre); pictures of nearly one colour: 64 dots;
# pictures no material uses: out; the same picture twice in one file: once. The same picture in several files gets a mark (extras.same), so that src/pics.js sends it to the chip only once.
# Colours keep their size, except where nothing is lost anywhere. usage: python tools/slim_parked.py [folder=public/data]     run again: changes nothing more
import os,struct,json,io,hashlib,sys
import numpy as np
from PIL import Image
D=sys.argv[1] if len(sys.argv)>1 else 'public/data'
SMALL={'v/'+n+'.glb' for n in('FZ16','Pulsar135','RX100','Vino','AutoRickshaw','TukTuk')}
def read(f):
    b=open(D+'/'+f,'rb').read();L=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+L]),b[28+L:28+L+struct.unpack_from('<I',b,20+L)[0]]
def view(j,B,i):
    v=j['bufferViews'][i];o=v.get('byteOffset',0);return B[o:o+v['byteLength']]
# every channel by itself: with see-through parts PIL would mix them otherwise
def size(A,w,h,how):
    I=Image.fromarray(A);return I.resize((w,h),how) if I.mode!='RGBA' else Image.merge('RGBA',[c.resize((w,h),how) for c in I.split()])
def loss(A,s):
    H,W=A.shape[:2];B=np.asarray(size(np.asarray(size(A,s,s*H//W,Image.BOX)),W,H,Image.BILINEAR)).astype(int);d=np.abs(A.astype(int)-B).max(2);return d.mean(),np.percentile(d,99),np.percentile(d,99.99)
src=lambda t:t.get('source',t.get('extensions',{}).get('EXT_texture_webp',{}).get('source'))
files=[p+n for p in('v/','d/') for n in sorted(os.listdir(D+'/'+p[:-1])) if n.endswith('.glb')];M={f:read(f) for f in files};count={}
for f,(j,B) in M.items():
    for h in {hashlib.md5(view(j,B,q['bufferView'])).hexdigest()[:12] for q in j.get('images',[]) if 'bufferView' in q}:count[h]=count.get(h,0)+1
total=0
for f,(j,B) in M.items():
    im=j.get('images',[]);marks=[q for q in im if 'bufferView' in q and count[hashlib.md5(view(j,B,q['bufferView'])).hexdigest()[:12]]>1 and q.get('extras',{}).get('same')!=hashlib.md5(view(j,B,q['bufferView'])).hexdigest()[:12]]
    if f not in SMALL and not marks:continue
    new={}
    if f in SMALL:
        use={}
        for m in j.get('materials',[]):
            def walk(o,k=''):
                if isinstance(o,dict):
                    if k.endswith('Texture') and 'index' in o:use.setdefault(src(j['textures'][o['index']]),set()).add('colour' if k in('baseColorTexture','emissiveTexture') else 'normal' if 'ormal' in k else 'rough' if k in('metallicRoughnessTexture','occlusionTexture') else k)
                    for q,v in o.items():walk(v,q)
            walk(m)
        first={}
        for t in j['textures']:
            i=src(t);h=hashlib.md5(view(j,B,im[i]['bufferView'])).hexdigest();k=first.setdefault(h,i)
            if k!=i:
                if 'source' in t:t['source']=k
                else:t['extensions']['EXT_texture_webp']['source']=k
                use.setdefault(k,set()).update(use.pop(i,()));print(f,i,'is the same as',k)
        for i,q in enumerate(im):
            r=view(j,B,q['bufferView'])
            if i not in use:new[q['bufferView']]=b'';print(f,i,'not used,',len(r)>>10,'KB out');continue
            A=np.asarray(Image.open(io.BytesIO(r)));W=A.shape[1]
            if W!=1024 or count[hashlib.md5(r).hexdigest()[:12]]>1:continue
            a,b,b9=loss(A,64);c,d,d9=loss(A,512)
            s=64 if b9<=4 else 512 if 'colour' not in use[i] or d9<=12 else W   # colours: by the largest loss, or a small badge on a plain picture is blurred
            if s==W:continue
            o=io.BytesIO();size(A,s,s*A.shape[0]//W,Image.BOX).save(o,'WEBP',quality=94,method=6,exact=True);new[q['bufferView']]=o.getvalue();q['mimeType']='image/webp';total+=(W*W-s*s)*4*4/3/1048576
            print(f,i,sorted(use[i]),f'{W} -> {s}, lost on average {(a if s==64 else c):.1f} of 255, {len(r)>>10} -> {len(o.getvalue())>>10} KB')
        # unused pictures leave the list, the numbers behind them move up
        keep=[i for i in range(len(im)) if i in use];at={i:k for k,i in enumerate(keep)};ts=[t for t in j['textures']]
        for t in ts:
            if 'source' in t:t['source']=at[t['source']]
            else:t['extensions']['EXT_texture_webp']['source']=at[t['extensions']['EXT_texture_webp']['source']]
        j['images']=im=[im[i] for i in keep]
    for q in im:
        h=hashlib.md5(new.get(q['bufferView']) or view(j,B,q['bufferView'])).hexdigest()[:12]
        if count.get(h,0)>1:q.setdefault('extras',{})['same']=h
    # the numbers again, every part in its old order at a new place
    P=[]
    for i,v in enumerate(j['bufferViews']):
        e=v.get('extensions',{}).get('EXT_meshopt_compression');w=e or v
        if w.get('buffer',0)==0:P.append((w.get('byteOffset',0),i,w))
    O=bytearray()
    for o,i,w in sorted(P,key=lambda p:p[:2]):
        r=new[i] if i in new else B[o:o+w['byteLength']]
        while len(O)%8:O.append(0)
        w['byteOffset']=len(O);w['byteLength']=max(1,len(r));O+=r or b'\0'
    while len(O)%4:O.append(0)
    j['buffers'][0]['byteLength']=len(O);J=json.dumps(j,separators=(',',':')).encode();J+=b' '*(-len(J)%4)
    was=os.path.getsize(D+'/'+f);open(D+'/'+f,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(J)+len(O))+struct.pack('<I4s',len(J),b'JSON')+J+struct.pack('<I4s',len(O),b'BIN\0')+O);print(f,was>>10,'->',os.path.getsize(D+'/'+f)>>10,'KB')
print('graphics memory less by about %.0f MB (without the shared ones)'%total)
