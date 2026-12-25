# Notes made by eye in Google Street View -> docs/streetview_butwal.json (facts only, no pictures).
# stop(lat,lon,h,fov,d, rows): h = compass heading looked at, d = metres from the camera to the shop fronts.
# row: (px0,px1, ne, en, kind, floors, wall, sign colours 'back/letters', state, sure, note)
import json,math,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'landmarks'))
from ll import toxz
A=[];S=[''];C=[765,392]   # middle of the picture (across) and half its height; size(686,447.5) for pictures of 1372 x 895
def size(a,b):C[:]=a,b
def road(n):S[0]=n
def stop(lat,lon,h,fov,d,date,rows,dx=0):
    px,pz=toxz(lat,lon);px+=dx;f=C[1]/math.tan(math.radians(fov/2));a=math.radians(h);fx,fz=math.sin(a),-math.cos(a);rx,rz=math.cos(a),math.sin(a)
    for r in rows:
        u0,u1,ne,en,kind,fl,wall,sign,state,sure=r[:10];p=[]
        for u in(u0,u1):s=d*(u-C[0])/f;p.append((px+fx*d+rx*s,pz+fz*d+rz*s))
        side={0:'north',90:'east',180:'south',270:'west'}[round(h/90)%4*90]
        A.append(dict(road=S[0],side=side,x=round((p[0][0]+p[1][0])/2,1),z=round((p[0][1]+p[1][1])/2,1),w=round(abs(u1-u0)*d/f,1),ne=ne,en=en,kind=kind,floors=fl,wall=wall,sign=sign,state=state,date=date,sure=bool(sure),**({'note':r[10]}if len(r)>10 else{})))
HO=json.load(open('build/houses.json',encoding='utf8'))
def hit(px,pz,a,far=90):
    ux,uz=math.sin(a),-math.cos(a);b=far,None
    for h in HO:
        if abs(h[1]-px)>far+15 or abs(h[2]-pz)>far+15:continue
        q=h[11]
        for (x0,z0),(x1,z1) in zip(q,q[1:]+q[:1]):
            ex,ez=x1-x0,z1-z0;D=ux*ez-uz*ex
            if abs(D)<1e-9:continue
            t=((x0-px)*ez-(z0-pz)*ex)/D;v=((x0-px)*uz-(z0-pz)*ux)/D
            if 0<=v<=1 and 4<t<b[0]:b=t,h
    return b
def look(lat,lon,h,fov,side,date,rows,near=0):
    'a slanting view: each front is placed where the line of sight meets the first house on our map'
    px,pz=toxz(lat,lon);f=C[1]/math.tan(math.radians(fov/2))
    for r in rows:
        a=[math.radians(h)+math.atan((u-C[0])/f) for u in r[:2]];m=sum(a)/2;t=near or hit(px,pz,m)[0]
        if t>=90:t=40
        ne,en,kind,fl,wall,sign,state,sure=r[2:10];x,z=px+math.sin(m)*t,pz-math.cos(m)*t
        A.append(dict(road=S[0],side=side,x=round(x,1),z=round(z,1),w=round(2*t*math.tan((a[1]-a[0])/2)/max(.35,abs(math.cos(m-math.radians(dict(north=0,east=90,south=180,west=270)[side])))),1),ne=ne,en=en,kind=kind,floors=fl,wall=wall,sign=sign,state=state,date=date,sure=bool(sure),**({'note':r[10]}if len(r)>10 else{})))
exec(open(os.path.join(os.path.dirname(__file__),'landmarks','streetview_notes.py'),encoding='utf8').read())
if __name__=='__main__':
    H=HO
    def dist(p,q):
        b=1e9
        for (x0,z0),(x1,z1) in zip(q,q[1:]+q[:1]):
            l=(x1-x0)**2+(z1-z0)**2 or 1;t=max(0,min(1,((p[0]-x0)*(x1-x0)+(p[1]-z0)*(z1-z0))/l));b=min(b,math.hypot(x0+t*(x1-x0)-p[0],z0+t*(z1-z0)-p[1]))
        return b
    for a in A:
        d,h=min(((dist((a['x'],a['z']),h[11]),h) for h in H if abs(h[1]-a['x'])<40 and abs(h[2]-a['z'])<40),key=lambda t:t[0],default=(99,None))
        a['house']={'osm':h[0],'x':h[1],'z':h[2],'away':round(d,1)} if d<12 else None
    A.sort(key=lambda a:(a['road'],a['side'],a['z']))
    json.dump({'about':'Shop fronts seen with our own eyes in Google Street View. Facts only. x,z = middle of the shop front in game metres (x east, z south). house = nearest map house (osm = map id; x,z = its middle; away = metres from the front to its wall). sign = background/letters. sure=false: read from afar, half hidden or guessed. Homes are left out.','places':PLACES,'shops':A},open('docs/streetview_butwal.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
    print(len(A),'shops',sum(a['sure'] for a in A),'sure')
