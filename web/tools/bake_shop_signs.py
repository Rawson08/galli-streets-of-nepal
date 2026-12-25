"""Real shops (docs/streetview_butwal.json) -> which wall of which map house, which board, which goods.
usage: python -X utf8 tools/bake_shop_signs.py   -> src/realshops_data.json (walls) and build/boards.json (for bake_shop_signs.mjs)
Row of realshops_data: [x,z on the wall (dm), facing 0 north 1 east 2 south 3 west, width dm, board (-1 none), goods (-1 stays shut), front 0 shutter 1 glass, what the open shop shows (-1 stays shut), colour of the shutter if noted]. Board -2 = a made-up name of that trade"""
import json,re,math,collections
D=json.load(open('docs/streetview_butwal.json',encoding='utf8'))['shops'];HO={h[0]:h for h in json.load(open('build/houses.json',encoding='utf8'))}
hide=[p for v in json.load(open('src/landmarks_data.json'))['hide'].values() for p in v]
def inn(v,x,z):
    c=False
    for i in range(len(v)):
        a,b=v[i],v[i-1]
        if (a[1]>z)!=(b[1]>z) and x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0]:c=not c
    return c
hid={k for k,h in HO.items() if any(inn(h[11],*p) for p in hide)}
GOODS=dict(jewellery=12,clothes=1,sari=15,tailor=1,shoes=8,bags=8,cosmetics=9,mobile=2,computers=10,sweets=7,food=6,pharmacy=3,dhaka=15,cloth=15,utensils=14,grocery=0,gifts=9,electronics=10,electric=5,dairy=7,garage=5,bedding=15,watches=2,puja=0,sports=1,music=10,flowers=4,machinery=5,furniture=14,**{'snack shop':0,'counter shop':0})
# the picture the open shop shows (src/shopfronts.js), finer than the goods above
FINE=dict(GOODS,bags=17,gifts=20,electric=19,garage=22,watches=26,puja=24,flowers=24,sports=20,furniture=25,food=18,tailor=21,dhaka=1)
GLASS={'bank','office','clinic','hospital','hotel','travel','bus tickets','jewellery','mobile','computers'}
WORD=dict(jewellery='सुन चाँदी पसल',clothes='लुगा पसल',sari='साडी पसल',tailor='टेलर्स',shoes='जुत्ता पसल',bags='झोला पसल',cosmetics='कस्मेटिक पसल',mobile='मोबाइल पसल',computers='कम्प्युटर',sweets='मिठाई पसल',food='खाजा घर',hotel='होटल',pharmacy='मेडिकल हल',furniture='फर्निचर',dhaka='ढाका पसल',cloth='कपडा पसल',utensils='भाँडा पसल',grocery='किराना पसल',gifts='उपहार पसल',electronics='इलेक्ट्रोनिक्स',electric='बिजुली सामान',bedding='सिरक डसना',puja='पूजा सामाग्री',clinic='क्लिनिक',flowers='फूल पसल',machinery='मेसिनरी',**{'bus tickets':'बस टिकट'})
COL={'dark blue':'#15316b','navy':'#14264f','bright blue':'#1669c9','sky blue':'#5db4e4','pale blue':'#bcd9ec','grey-blue':'#5f7d95','blue':'#1c56a5','red':'#c21f26','dark red':'#8c1a1f','crimson':'#b0123a','maroon':'#6b1020','pink':'#e0588f','orange':'#e8711a','gold':'#d9a93a','gold-brown':'#a97b34','yellow':'#f7cf25','green':'#1f7a3d','dark green':'#14532d','teal':'#157a78','dark teal':'#0f5553','pale teal':'#a9d6d2','cyan':'#25b4cf','purple':'#5d2a86','olive':'#6f7030','brown':'#6b4426','dark brown':'#40281a','black':'#17171a','charcoal':'#2d3034','dark grey':'#3b3e42','grey':'#8d9297','silver':'#d2d6da','white':'#f4f2ec','cream':'#f2e8cc','dark':'#22242a','faded':'#8d8f94'}
KEY=sorted(COL,key=len,reverse=True)
def cols(t):
    o=[];t=t or ''
    while t:
        m=min(((t.find(k),-len(k),k) for k in KEY if k in t),default=None)
        if not m:break
        o.append(COL[m[2]]);t=t[m[0]+len(m[2]):]
    return o
def name(s):
    ne=(s['ne'] or '').replace('...','').strip();en=(s['en'] or '').strip();en=re.sub(r'\(.*?\)','',en).split(' / ')[0].strip()
    en=re.split(r',| and its | and a | \+ ',en)[0].strip()
    w=en.split();n=next((i for i,t in enumerate(w) if t[0].islower()),len(w));en=' '.join(w[:n]) if n<len(w) else en;en='' if n==1 and w[0] in('Music','Medical','Big','Two','Small') else en
    if not ne and not en:en=''
    if ne and not all(w[0].isupper() or not w[0].isalpha() for w in en.split()):en=''
    return ne,en
SHC=[('dark brown',[92,62,50]),('red-brown',[126,62,46]),('orange-brown',[160,96,62]),('brown',[118,78,58]),('dark red',[122,40,36]),('bright blue',[28,116,176]),('sky blue',[96,160,196]),('light blue',[84,162,190]),('blue-green',[70,136,138]),('blue-grey',[104,122,136]),('grey-green',[112,128,116]),('light green',[122,164,122]),('pale green',[150,180,150]),('green',[60,118,84]),('blue',[46,96,150]),('grey',[156,160,160]),('yellow',[206,166,50]),('magenta',[158,50,104]),('pink',[206,160,160])]
F=[(0,-1),(1,0),(0,1),(-1,0)];FACE=dict(north=2,east=3,south=0,west=1);out=[];boards=[];idx={};lost=[]
for s in D:
    if s['house'] is None or s['house']['osm'] in hid:continue
    f=FACE[s['side']];q=HO[s['house']['osm']][11];A=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1]));best=None
    for (x0,z0),(x1,z1) in zip(q,q[1:]+q[:1]):
        l=math.hypot(x1-x0,z1-z0)
        if l<2.4:continue
        nx,nz=(z1-z0)/l,-(x1-x0)/l
        if A<0:nx,nz=-nx,-nz
        d=nx*F[f][0]+nz*F[f][1]
        if d<.6:continue
        t=max(1/l,min(1-1/l,((s['x']-x0)*(x1-x0)+(s['z']-z0)*(z1-z0))/l/l));X,Z=x0+t*(x1-x0),z0+t*(z1-z0);c=math.hypot(X-s['x'],Z-s['z'])+(1-d)*6
        if best is None or c<best[0]:best=c,X,Z
    if not best or best[0]>13:lost.append(s['en']);continue
    k=s['kind'];shut=s['state']!='open' or k=='closed';ne,en=name(s);c=cols((s['sign'] or '').split('/')[0]);L=cols((s['sign'] or '/').split('/')[-1]);b=-1
    if not(ne or en) and s['sign'] not in('none',None) and c:b=-2   # a board is there, but no name could be read: a made-up shop of the same trade
    if (ne or en):
        bg=c[0] if c else '#e9e4d6';fg=L[0] if L and '/' in (s['sign'] or '') else '#1b2b55';lum=lambda h:sum(int(h[i:i+2],16)*w for i,w in((1,.3),(3,.59),(5,.11)))
        if abs(lum(bg)-lum(fg))<75:fg='#f6f3ea' if lum(bg)<130 else '#22242a'
        r=(ne,en,bg,fg,c[1] if len(c)>1 else '',L[1] if len(L)>1 else '')
        if r not in idx:idx[r]=len(boards);boards.append(r)
        b=idx[r]
    m=re.search(r'([a-z -]*?)\bshutters?\b',s.get('note') or '');sc=next((v for q,v in SHC if m and q in m[1]),None)   # colour of the shutters, if it was noted
    out.append([round(best[1]*10),round(best[2]*10),f,round(max(2,min(14,s['w']))*10),b,-1 if shut else GOODS.get(k,-1),int(k in GLASS and not shut),-1 if shut else FINE.get(k,-1)]+([sc] if sc else []))
import sys;sys.path.insert(0,'tools');from surveyed_boards import add;add(out,boards)   # boards read for single houses, always last
json.dump(out,open('src/realshops_data.json','w'),separators=(',',':'));json.dump(boards,open('build/boards.json','w',encoding='utf8'),ensure_ascii=False)
from bake_boards_made import made;made(boards,set(WORD.values()))
print(len(out),'shops',len(boards),'boards; no wall for',len(lost),lost[:8]);assert len(boards)<=420
