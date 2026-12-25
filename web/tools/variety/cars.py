"""Cars after "Generic passenger car pack" (Comrade1280) and "1980s hatchback" (MaG80), both CC BY 4.0, reworked for Nepal: resized, right-hand drive, own lamps and
grille pictures, own paint and age, own details. Astra's cars get the same details. The original files stay outside the project.
usage: python -I tools/variety/cars.py <Name,..|all>"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from veh import *
from glbread import Glb
from carspec import *
def inrect(uv,c):x,y,w,h=c;q=np.clip(uv,0,1);return np.stack([(x+q[...,0]*w)/SW,(y+q[...,1]*h)/SH],-1)
def frame(P,wh,rear):
    """turns a car so that its nose is +x: wh = wheel centres, rear = middle of the red lamps"""
    c=wh.mean(0);d=wh-c;d[:,1]=0;pairs=[(i,j) for i in range(4) for j in range(i)];ln=sorted(pairs,key=lambda q:np.linalg.norm(wh[q[0]]-wh[q[1]]));i,j=ln[2];ax=wh[i]-wh[j]   # the wheelbase is the middle distance: track, track, base, base, across
    ax[1]=0;ax=unit(ax);ax=ax if ax@(rear-c)<0 else -ax;return np.stack([ax,A([0,1,0.]),np.cross(ax,[0,1,0])]),A([c[0],0,c[2]])
def lampcolour(uv):
    m=np.clip(uv,0,1).mean(1)*1024;out=np.zeros(len(m),int)-1
    for i,(a,b,c,d,_,k) in enumerate(LAMPS):out[(m[:,0]>=a-8)&(m[:,0]<=c+8)&(m[:,1]>=b-8)&(m[:,1]<=d+8)&(out<0)]=i
    return out
def load(name):
    """-> dict(body, glass, lamps = {colour}, wheels) in our frame at our size"""
    nd,bi,wi,ci,L,W,H,wc=CARS[name];g=Glb(SRC);ids=g.under(nd);mt=[m['name'] for m in g.j['materials']];B=[];Gl=[];O=[]
    for i in ids:
        for m,P,N,U in g.tris(i):(Gl if mt[m].startswith('Glass') else O if mt[m].startswith('Optics') else B).append((P,N,U))
    allp=np.concatenate([q[0].reshape(-1,3) for q in B]);lo,hi=allp.min(0),allp.max(0);wn=[]
    for i,w in g.world.items():
        if w[0].startswith('Wheel') and w[3] is not None and '_Body' not in w[0]:
            t=g.tris(i)[0];c=(t[1].reshape(-1,3).min(0)+t[1].reshape(-1,3).max(0))/2
            if lo[0]<c[0]<hi[0] and lo[2]<c[2]<hi[2]:wn.append((t,c))
    # the box of a turned car also catches the wheels of its neighbour: the four nearest to the middle are its own
    mid=(lo+hi)/2;wn=sorted(wn,key=lambda q:np.linalg.norm((q[1]-mid)[[0,2]]))[:4];O_=[(P,N,U,lampcolour(U)) for P,N,U in O];red=np.concatenate([P[[LAMPS[k][5]=='red' if k>=0 else False for k in c]].reshape(-1,3) for P,N,U,c in O_]).mean(0)
    M,o=frame(allp,A([q[1] for q in wn]),red);tf=lambda P:(P-o)@M.T;q=tf(allp);zw=np.percentile(abs(q[(q[:,1]<.75)][:,2]),99.5)*2;S=A([L/(q[:,0].max()-q[:,0].min()),H/q[:,1].max(),W/zw]);x0=(q[:,0].max()+q[:,0].min())/2*S[0]
    print(name,'was',round(q[:,0].max()-q[:,0].min(),2),round(zw,2),round(q[:,1].max(),2),'scale',S.round(3));f=lambda P:tf(P)*S-A([x0,0,0]);nf=lambda N:unit((N@M.T)/S)
    D=dict(name=name,L=L,W=W,H=H,body=[(f(P),nf(N),inrect(U,cell(ci))) for P,N,U in B],glass=[(f(P),nf(N)) for P,N,U in Gl],lamps={},wheels={})
    for P,N,U,c in O_:
        for k in('red','amber','clear'):
            s=A([(LAMPS[t][5] if t>=0 else 'clear')==k for t in c])
            if s.any():D['lamps'].setdefault(k,[]).append((f(P[s]),nf(N[s]),inrect(U[s],OPT_)))
    for (m,P,N,U),c in wn:
        e=f(c);k=('wf' if e[0]>0 else 'wr')+('0' if e[2]<0 else '1' if 0 else '0' if e[2]<0 else '2');k={'wf0':'wf0','wf2':'wf1','wr0':'wr2','wr2':'wr3'}[k];r=(P[...,1].max()-P[...,1].min())/2*S[1];p=((P-c)@M.T)*S[1];D['wheels'][k]=(e*A([1,0,1])+A([0,r,0]),r,p,N@M.T,inrect(U,wcell(wc)))
    return D
def old80():
    """the small hatchback of the 1980s"""
    g=Glb(OLD);mt=[m['name'] for m in g.j['materials']];MAP={'CarPaint':'bodyA','Plastic':'black','LightW':'lamp','LightO':'amber','LightR':'red','LightGlass':'clear','Plastic.001':'dash','Rubber':'rubber','material':'steel','Rim':'steel'};D=dict(name='Hatch80',L=3.62,W=1.53,H=1.41,body=[],glass=[],lamps={},wheels={},plain=[]);allp=[];w={}
    for i,(nm,M,up,me) in g.world.items():
        if me is None or 'Shadow' in nm:continue
        for m,P,N,U in g.tris(i):
            if nm.startswith('Wheel'):w.setdefault(nm.split('_')[0],[]).append((MAP[mt[m]],P,N,U))
            else:allp.append((mt[m],nm,P,N,U))
    q=np.concatenate([a[2].reshape(-1,3) for a in allp]);y0=min(P[...,1].min() for v in w.values() for _,P,_,_ in v);rear=np.concatenate([a[2].reshape(-1,3) for a in allp if a[0]=='LightR']).mean(0);sg=-1 if rear[2]>q[:,2].mean() else 1
    M=A([[0,0,sg],[0,1,0],[-sg,0,0]],float);bp=np.concatenate([a[2].reshape(-1,3) for a in allp if a[0]=='CarPaint']);S=A([D['L']/np.ptp(q[:,2]),D['H']/(q[:,1].max()-y0),D['W']/np.ptp(bp[:,0])]);c=A([(q[:,0].max()+q[:,0].min())/2,y0,(q[:,2].max()+q[:,2].min())/2]);f=lambda P:((P-c)@M.T)*S;nf=lambda N:unit((N@M.T)/S);print('Hatch80 scale',S.round(3))
    for m,nm,P,N,U in allp:
        if m=='Glass':D['glass'].append((f(P),nf(N)))
        elif m=='Grill':D['body2']=[(f(P),nf(N),np.stack([(U[...,0]%1)*250/SW+2/SW,((U[...,1]%1)*250+2306)/SH],-1))]
        elif 'Steering' in nm:D['plain'].append(('dash',f(P)*A([1,1,1]),nf(N),'helm'))
        else:D['plain'].append((MAP[m],f(P),nf(N),'body'))
    for k,v in w.items():
        a=np.concatenate([P.reshape(-1,3) for _,P,_,_ in v]);e=f((a.min(0)+a.max(0))/2);r=np.ptp(a[:,1])/2*S[1];D['wheels'][{(1,0):'wf0',(1,1):'wf1',(0,0):'wr2',(0,1):'wr3'}[(int(e[0]>0),int(e[2]>0))]]=(A([e[0],r,e[2]]),r,[(m,((P-(a.min(0)+a.max(0))/2)@M.T)*S[1],N@M.T) for m,P,N,_ in v])
    return D
DOT='build/src/vehicles/dot_hatchback/r008/exports/Galli_CompactHatchback_01_LOD2.glb'
def dot():
    """our own unbadged compact of October (v001 r008), its small version; the seats and the dashboard come from dress.py"""
    g=Glb(DOT);mt=[m['name'] for m in g.j['materials']];MAP=dict(Rubber='rubber',Wheel_silver='steel',Cavity='gap',Paint_lake_blue='bodyA',Trim_satin='black',Glass_mirror='chrome',Lamp_red='red',Lamp_amber='amber',Chrome_reflector='chrome',Lamp_clear='lamp');D=dict(name='Hatch2',L=3.54,W=1.49,H=1.52,body=[],glass=[],lamps={},wheels={},plain=[]);w={}
    for i,(nm,M,up,me) in g.world.items():
        if me is None or 'interior' in nm:continue
        for m,P,N,U in g.tris(i):
            m=mt[m]
            if m=='Plate_blank':continue
            if nm.startswith('Wheel'):w.setdefault(nm[6:8],[]).append((MAP[m],P,N))
            elif m=='Glass_smoke':D['glass'].append((P,N))
            elif m in('Lamp_clear','Chrome_reflector'):
                c=P.mean(1);f=c[:,0]>1.2;up=(N.mean(1)[:,1]>.2)
                if m=='Chrome_reflector' and (f&up).any():
                    q=f&up;a=P[q];D['plain'].append(('S:lens',a,N[q],'body',np.stack([np.clip((np.abs(a[...,2])-.34+1.72-a[...,0])/.76,0,1),np.clip(.5+(1.72-a[...,0]-np.abs(a[...,2])+.36)/.42,0,1)],-1)))
                if (~f).any():D['plain'].append((MAP[m],P[~f],N[~f],'body'))
            else:D['plain'].append((MAP[m],P,N,'body'))
    for k,v in w.items():a=np.concatenate([P.reshape(-1,3) for _,P,_ in v]);c=(a.min(0)+a.max(0))/2;D['wheels'][dict(FL='wf0',FR='wf1',RL='wr2',RR='wr3')[k]]=(c,float(np.ptp(a[:,1])/2),[(m,P-c,N) for m,P,N in v])
    return D
def build(name,Q,D=None):
    D=D or (old80() if name=='Hatch80' else load(name));g=Geo(Q)
    for P,N,U in D['body']:g.add(P,N,'T:body',U)
    for P,N,U in D.get('body2',[]):g.add(P,N,'T:grille',U)
    for P,N in D['glass']:g.add(P,N,'glass')
    for k in D['lamps']:
        for P,N,U in D['lamps'][k]:g.add(P,N,'T:l'+k,U)
    for m,P,N,pt,*uv in D.get('plain',[]):
        if pt=='helm' and Q:continue
        g.part=pt;g.add(P,N,m,*uv);g.part='body'
    W={}
    for k,(c,r,*q) in D['wheels'].items():
        g.part=k;W[k]=[float(v) for v in c]
        if len(q)==1:
            for m,P,N in q[0]:g.add(P+c,N,m)
        else:g.add(q[0]+c,q[1],'T:wheel',q[2])
    g.part='body';return g,D,W
mat('T:body',(1,1,1),.30);mat('T:wheel',(1,1,1),.6);mat('T:grille',(1,1,1),.6)
for k,c in TINT.items():mat('T:l'+k,c,.10)
if __name__=='__main__':
    a=sys.argv[1] if len(sys.argv)>1 else 'all'
    from dress import dress
    for n in ([*CARS,'Hatch80'] if a=='all' else [] if a=='none' else a.split(',')):
        lv={};info={}
        D=old80() if n=='Hatch80' else dot() if n=='Hatch2' else load(n)
        for l,Q in(('near',0),('mid',1),('low',2)):g,_,W=build(n,Q,D);info=dress(g,D,W,info);lv[l]=g
        info.update(len=D['L'],wid=D['W'],hgt=info.get('hgt',D['H']),wheels=W,base=[W['wf0'][0],W['wr2'][0]],R=float(D['wheels']['wf0'][1]),simp=dict(mid=dict(body=3000,wheel=230),low=dict(body=620,wheel=44)),simpAll=n not in CARS);write2(n,lv,info);print(n,{k:v.tris() for k,v in lv.items()})
