"""Where the open shops of the landmarks stand, so that the game can put its living shop fronts (src/shopfronts.js) into them. Nothing is built, the shops are only written down.
python tools/landmark_shops.py [folder with site/*.json]  -> src/landmark_shops.json: x y z angle kind width height"""
import sys,os,json,importlib,math
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools/landmarks');S=sys.argv[1] if len(sys.argv)>1 else R+'/build/site'
from kit import Kit
import parts
W='build/src/landmarks/work/';C=json.load(open(W+'cells.json'));CM=json.load(open(W+'cells_m.json'));SECOND=('hat','golpark','campus','fulbari','telecom','bhupi');L=[];old=parts.Face.shop;oldb=parts.board;B=[]
# what the open shop under a board may show (kinds of src/shopfronts.js, the first one is taken when the landmark's own picture does not fit)
FIT={8:'butwalshoes popularshoe shoes',12:'minakshi gandaki2 nawa gulmeli parbat gandaki gautam',1:'hamza saino daura firojah aakriti sushma sale emp dnk',21:'glamour famous gwalior ina silai',9:'firojac tulasi',15:'sarees aawas kamana sapana mayur chandni',20:'sagar',10:'himani comph comp',17:'option lovely',2:'popular mob planet ezzy',
 0:'khusi bhawani',18:'lunch delbia',23:'black',3:'medical',24:'anil namo',27:'busw canada japan pauri hotelt abroad bank',26:'optic'}
# the second sheet (Hatbazar, Golpark, Campus ..)
for k,v in {1:'g0 bhatta binit mana inlook mirror btl coll',8:'g1',15:'g2',14:'g3',0:'g4 store',4:'g5 frustore',2:'g6',6:'g7',18:'khaja',21:'tailor',22:'lube tyre',13:'hair hair2'}.items():FIT[k]=FIT.get(k,'')+''.join(' m_'+n for n in v.split())
FIT={n:k for k,v in FIT.items() for n in v.split()};ALSO={'cloth':(15,1),'black':(23,6),'firojac':(9,17),'lovely':(17,1),'dnk':(1,8),'emp':(1,15),'m_g2':(15,1)}
def board(k,x,y,w,h,z,cell,*a,**o):
    n=cell if cell[:2]=='m_' else cell[2:]
    if 2.2<y<3.6 and (cell[:2]=='n_' or n in FIT):p,q=k.world(x,y,z),k.world(x+w,y,z);B.append((p,q,n))
    oldb(k,x,y,w,h,z,cell,*a,**o)
parts.board=board
def seg(p,a,b):
    dx,dz=b[0]-a[0],b[2]-a[2];l=dx*dx+dz*dz;v=((p[0]-a[0])*dx+(p[2]-a[2])*dz)/l;u=max(0,min(1,v));d=math.hypot(a[0]+u*dx-p[0],a[2]+u*dz-p[2]);return d if u!=v or d>2.3 else d*.3 # straight in front, under a balcony or a tin roof, is as good as on the wall
def shop(s,x,w,pic,h=2.6,dep=1.7,y=.18,**o):
    if pic is not None:
        a=s.k.world(x,y,s.z);b=s.k.world(x,y,s.z+1);L.append([round(v,2) for v in a]+[round(math.atan2(b[2]-a[2],b[0]-a[0]),4),pic,round(w,2),h])
    old(s,x,w,pic,h,dep,y,**o)
parts.Face.shop=shop
for i,n in {'school':'school','tc':'chowk','mandir':'mandir','amar':'amar','temple':'temple','hospital':'hospital','buspark':'buspark','masjid':'masjid','hat':'hat','golpark':'golpark','campus':'campus','fulbari':'fulbari','telecom':'telecom','bhupi':'bhupi'}.items():
    if not os.path.exists(f'{S}/{i}.json'):print('no site',i);continue
    m=importlib.import_module(n);c=len(L);k=Kit(f'{S}/{i}.json',CM if i in SECOND else C,getattr(m,'CENTRE',None));k.hide=[];k.clear=[];k.lean=i in('tc','amar','hospital','buspark')+SECOND;m.build(k);print(i,len(L)-c)
    if i=='school':   # its heights are real ones, so the boards are not found by height: food, books, sewing .. as the boards say, the workshop has motorbike parts
        for q,v in zip(L[c:],(0,8,1,21,0,10,18,0,22)):q[4]=v
n=0
for q in L:
    x,y,z,a,kind,w=q[:6];c=(x+math.sin(a)*w/2,y,z-math.cos(a)*w/2);b=min(((seg(c,p,r),t) for p,r,t in B if abs(p[1]-y)<4.2),default=(9,None))
    if b[0]<.8:
        f=ALSO.get(b[1]) or (FIT[b[1]],)
        if kind not in f:print('  ',b[1],kind,'->',f[0]);q[4]=f[0];n+=1
    elif kind in(15,21,11):pass
print('changed',n)
json.dump(L,open(R+'/src/landmark_shops.json','w'),separators=(',',':'));print(len(L))
