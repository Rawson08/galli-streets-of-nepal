"""Galli Tallboy. Coordinates in metres, X forward, Z up, driver at negative Y."""
import bpy, math, os, sys, json, struct
import numpy as np
from math import sin,cos,pi,sqrt,exp,radians
from mathutils import Vector as V
from collections import defaultdict
T=2*pi
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def mix(a,b,t): return a+(b-a)*t
def sat(t):return min(1,max(0,t))
def seq(n,a=0,b=1):return [mix(a,b,i/n) for i in range(n+1)]
def spline(p,x):
    # Piecewise cubic cage with horizontal tangents at extrema.
    def d(i):
        if i<0 or i>=len(p)-1:return 0
        return (p[i+1][1]-p[i][1])/(p[i+1][0]-p[i][0])
    def g(i):
        l,r=d(i-1),d(i)
        return 2*l*r/(l+r) if l*r>0 else 0
    for i,((a,u),(b,v)) in enumerate(zip(p,p[1:])):
        if x<=b:
            t=sat((x-a)/(b-a))
            return mix(u,v,t*t*(3-2*t))+(b-a)*t*(1-t)*(g(i)*(1-t)-g(i+1)*t)
    return p[-1][1]
def ease(t):t=sat(t);return t*t*(3-2*t)
def unit(v): return V(v).normalized()
def q(a,b,c):return V((a,b,c))
palette={
'paint':((.018,.188,.395),.48,.235),
'chrome':((.53,.57,.6),.79,.21),
'black_plastic':((.012,.016,.021),.14,.34),
'rubber':((.019,.022,.026),0,.67),
'glass':((.048,.109,.149),.32,.137),
'interior':((.095,.099,.11),0,.78),
'lamp_white':((.57,.665,.76),.48,.165),
'lamp_red':((.36,.002,.007),.18,.16),
'lamp_amber':((1,.245,.009),.13,.18),
'graphite':((.12,.139,.165),.64,.32),
'recess':((.003,.004,.006),0,.62),'trim':((.325,.305,.262),.05,.61),'lens':((.67,.81,.96),.16,.125)}
P,C,B,R,G,I,W,D,A,M,K,H,L=palette.keys()
def detail(a,b,c):return [a,b,c][level]
def setup(n):
    global level, parts, pivots, mats, obj
    level=n
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts=defaultdict(list)
    pivots={'steering_wheel':q(.264,-.338, .897)}
    mats={}
    for name,(rgb,metallic,roughness) in palette.items():
        m=bpy.data.materials.new(name);m.use_nodes=True
        m.diffuse_color=(*rgb,1)
        p=m.node_tree.nodes.get('Principled BSDF')
        for k,v in [('Base Color',(*rgb,1)),('Metallic',metallic),('Roughness',roughness),('Coat Weight',.48 if name in [P,D,G,W] else .05),('Coat Roughness',.13)]:
            p.inputs[k].default_value=v
        if name==G:p.inputs['Alpha'].default_value=.465
        if name==L:p.inputs['Alpha'].default_value=.128
        if name==D:p.inputs['Emission Color'].default_value=(.17,.001,.001,1);p.inputs['Emission Strength'].default_value=.32
        mats[name]=m
    obj='body'
def use(s):
    global obj
    obj=s
def face(v,m,normal=None,smooth=True):
    vs=[]
    for a in v:
        a=V(a)
        if not vs or (vs[-1]-a).length>1e-6:vs.append(a)
    if (vs[0]-vs[-1]).length<1e-6:vs.pop()
    if len(vs)<3:return
    if normal is not None and (vs[1]-vs[0]).cross(vs[-1]-vs[0]).dot(normal)<0:vs.reverse()
    parts[obj].append((vs,m,smooth))
def join(rows,m,no=None,wrap=False,smooth=True):
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        for j in range(0 if wrap else 1,len(a)):
            f=[a[j-1],b[j-1],b[j],a[j]]
            mat=m(i,j-1) if callable(m) else m
            if mat:face(f,mat,no,smooth)
def grid(us,vs,fn,m,no):
    rows=[[fn(u,v) for v in vs] for u in us]
    join(rows,m,no)
    return rows
def tube(path,r,m,n=6,closed=False,ref=None):
    a=list(map(V,path));n=max(n,3);rows=[]
    for j,p in enumerate(a):
        d=unit(a[(j+1)%len(a) if closed else min(j+1,len(a)-1)]-a[j-1 if j or closed else 0])
        if ref is None:ref=Z if abs(d.z)<.85 else Y
        b=unit(d.cross(ref));ref=b.cross(d)
        rows.append([p+(cos(t)*ref+sin(t)*b)*r for t in seq(n,0,T)[:-1]])
    if closed:rows.append(rows[0])
    join([row[::-1] for row in rows],m,None,True)
    if not closed:
        face(rows[0][::-1],m,None,False);face(rows[-1],m,None,False)
def base(axis):
    a=unit(axis);b=unit(a.cross(Z if abs(a.z)<.9 else Y));return b,a.cross(b),a
def lathe(p,axis,profile,n,m,cap=True):
    # Profile runs from the back to the front looking along axis
    b,c,a=base(axis)
    rows=[[p+a*h+r*(cos(t)*b-sin(t)*c) for t in seq(n,0,T)[:-1]] for h,r in profile]
    join(rows,m,None,True)
    if cap:
        for row,no in [(rows[0],-a),(rows[-1],a)]:face(row,m if type(m)==str else m(0,0),no,False)
def oval(p,dim,m,n=12,k=6,basis=(X,Y,Z),power=.82):
    def f(t):return math.copysign(abs(t)**power,t)
    b,c,a=[v*d for v,d in zip(basis,dim)]
    rows=[[p+f(cos(u))*(f(cos(t))*b-f(sin(t))*c)+f(sin(u))*a for t in seq(n,0,T)[:-1]] for u in seq(k,-pi/2,pi/2)]
    join(rows,m,None,True)
def rect(w,h,r,k=3):
    return [(a*(w-r)+r*cos(t),b*(h-r)+r*sin(t)) for i,(a,b) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for t in seq(k,i*pi/2,(i+1)*pi/2)]
def pad(p,d,m,r=.015,k=2,basis=(X,Y,Z)):
    b,c,a=basis;u,v,h=d;r=min(r,u*.94,v*.94,h*.95)
    rows=[[p+a*z+b*x+c*y for x,y in reversed(rect(u-e,v-e,r-e,k))] for e,z in [(r*.8,-h),(0,-h+r),(0,h-r),(r*.8,h)]]
    join(rows,m,None,True)
    face(rows[0],m,-a,False);face(rows[-1],m,a,False)
def make_objects():
    obs=[]
    for name,faces in parts.items():
        pos=pivots.get(name,V());verts=[];indices={};polys=[];attrs=[];seen=set()
        for vs,m,smooth in faces:
            f=[]
            for p in vs:
                key=tuple(round(x,6) for x in p)
                if key not in indices:indices[key]=len(verts);verts.append(p-pos)
                f.append(indices[key])
            key=tuple(sorted(f))
            if key in seen or len(set(f))!=len(f):continue
            seen.add(key);polys.append(f);attrs.append((m,smooth))
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],polys)
        for mat in mats.values():mesh.materials.append(mat)
        for f,(m,smooth) in zip(mesh.polygons,attrs):f.material_index=list(mats).index(m);f.use_smooth=smooth
        mesh.update();mesh.set_sharp_from_angle(angle=radians(42 if level<2 else 63))
        o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.location=pos
        obs.append(o)
    bpy.context.view_layer.update()
    return obs


# Subdivide longitudinal sections using monotone cubic curves. Hard stations
# either side of the sill and belt crease keep those highlights narrow.
E=1.632
F=.91
J=-1.165
U=-.151
V0=.806
def width(x):
    return spline([(-E,.65),(-1.54,.697),(-1.31,.726),(-.92,.729),(-.17,.724),(.66,.728),(1.24,.725),(1.495,.697),(E,.632)],x)
def height(x):
    return spline([(-E,.984),(-1.38,1.011),(-1.05,1.005),(-.15,.963),(.72,.926),(F,.921),(1.216,.876),(1.467,.8),(1.56,.754),(E,.687)],x)
def arch(x):
    d=abs(abs(x)-1.19)
    if d>.344001:return .162
    if d>.325001:return mix(.29,.162,(d-.325)/.019)
    return .29+sqrt(max(0,.325**2-d*d))
def profile(x):
    z=arch(x);w=width(x);h=height(x)
    e=h-.158
    lo=[mix(z,e,t) for t in (0,.053,.099,.112,.13,.224,.43,.718,1)]
    hi=[mix(e,h,t) for t in (.286,.422,.482,.61,.834,1)]
    def f(k):
        radius=math.hypot(abs(x)-1.19,max(0,k-.29))
        lip=.0149*exp(-((radius-.334)/.047)**2)
        return w+lip-.012*(1-ease((k-.33)/.43))-.034*(1-ease((k-.162)/.091))-.006*exp(-((k-.32)/.068)**2)
    return [(f(k),k) for k in lo]+[(w+d,k) for k,d in zip(hi,[.002,.002,-.0005,-.007,-.023,-.049])]
def sy(x,z):
    p=profile(x)
    for (a,b),(c,d) in zip(p,p[1:]):
        if z<=d:return mix(a,c,sat((z-b)/(d-b)))
    return p[-1][0]
def side(s,x,z,d=.002):return q(x,s*(sy(x,z)+d),z)
def crown(x,t):
    return (.042+.040*ease((x-.95)/.67))*(1-t**2)+.009*exp(-((t-.71)/.124)**2)*(1-t*t)
def endx(a,t,z):
    # Nose roll, waist and bumper returns.
    h=((.13884 if not level else .13914)-.018*((z-.43)/.28)**2-.041*ease((z-.604)/.179) if a>0 else (.14412 if not level else .14442)-.017*((z-.413)/.31)**2+.027*ease((z-.54)/.429))
    return a*(E+h*(1-.32*t*t-.68*t**6))
def cap(a,s,r,t):
    w,h=profile(a*E)[r]
    z=h+crown(a*E,t)*((h-.162)/(height(a*E)-.162))**4
    return q(endx(a,t,z),s*t*w,z)
def end(a,y,z,d=.002):
    t=min(1,abs(y)/sy(a*E,z))
    for k in range(2):
        z0=z-crown(a*E,t)*sat((z-.162)/(height(a*E)+crown(a*E,t)-.162))**4
        t=min(1,abs(y)/sy(a*E,z0))
    return q(endx(a,t,z)+a*d,y,z)
def deck(x,t,s):
    z=height(x)+crown(x,t)
    u=(x-F)/(E-F)
    return q(x+mix(.165*(1-t**3),endx(1,t,z)-E,u),s*(width(x)-.049)*t,z)
def cut(poly,dist):
    a=[];b=[]
    for j,p in enumerate(poly):
        v=poly[j-1];l=dist(v);h=dist(p)
        if (l<0)!=(h<0):
            m=mix(v,p,l/(l-h));a.append(m);b.append(m)
        (a if h<0 else b).append(p)
    return a,b
def doorx(i,z):
    if i==0:return spline([(.162,-.752),(.24,-.797),(.358,-.836),(.516,-.891),(.614,-.997),(.728,-1.131),(.81,J),(.989,J)],z)
    if i==1:return U-.032*(1-ease((z-.23)/.46))
    return V0-.047*(1-ease((z-.217)/.11))+.007*sin((z-.28)*5)
def skin(s,p):
    if level or max(v.x for v in p)<-1.18 or min(v.x for v in p)>.824 or max(v.z for v in p)<.2191:
        face(p,P,s*Y);return
    def draw(ps,i):
        if len(ps)<3:return
        if i==3:
            mid=sum(ps,V())/len(ps)
            ma=K if mid.z<.225 and doorx(0,mid.z)<mid.x<doorx(2,mid.z) else P
            face(ps,ma,s*Y);return
        def dist(v):return v.x-doorx(i,v.z)
        if min(map(dist,ps))>.003 or max(map(dist,ps))<-.003:
            draw(ps,i+1);return
        l,r=cut(ps,lambda v:dist(v)+.003)
        strip,r=cut(r,lambda v:dist(v)-.003)
        # Interpolate the second crossing on the original edges as well.
        _,r=cut(ps,lambda v:dist(v)-.003)
        if len(strip)>=3:
            for j,k in enumerate(strip):
                if any((k-t).length<1e-7 for t in l+ps):continue
                if r:strip[j]=min(r,key=lambda t:(k-t).length)
            face(strip,K,s*Y)
        draw(l,i+1);draw(r,i+1)
    draw(p,0)
def recess_channels(s,start):
    # Extrude the boundary of the union of all channel faces.
    border={}
    def key(p):return tuple(round(x,6) for x in p)
    for vs,m,sm in parts[obj][start:]:
        if m!=K:continue
        for i,b in enumerate(vs):
            a=vs[i-1];e=tuple(sorted((key(a),key(b))))
            if e in border:del border[e]
            else:border[e]=(a.copy(),b.copy())
        for p in vs:p.y-=s*.003
    for a,b in border.values():
        face([a,b,b-.003*s*Y,a-.003*s*Y],B,None,False)
def shell():
    global xs,cs,rs,ts,hood
    ts=[[0,.239,.411,.548,.656,.772,.85,.916,.96,.986,1],[0,.34,.548,.691,.85,.947,1],[0,.548,.84,1]][level]
    rs=[[0,1,3,5,6,7,8,9,10,11,12,13,14],[0,2,6,8,10,12,14],[0,8,14]][level]
    cs=[-E,-1.534,-1.432,-1.247,-1.208,J,-1.117,-.941,-.724,-.482,-.233,U,-.071,.126,.352,.573,.725,V0,F]
    if level:cs=[-E,-1.438,-1.217,J,-1.109,-.74,-.233,U,-.068,.32,.72,V0,F]
    if level==2:cs=[-E,-1.4,J,-1.059,-.235,-.066,.715,F]
    xs=cs+[1.06,1.206,1.303,1.4,1.488,1.559,1.605,E]
    if level:xs=cs+[1.303,1.498,E]
    for a in (-1.19,1.19):
        xs.extend([a+d for d in [-.344,-.325,.325,.344]])
        xs.extend([a+.325*cos(t) for t in seq(detail(16,9,6),0,pi)[1:-1]])
        if not level:xs.extend([a-.393,a+.393])
    xs=sorted(set(round(x,7) for x in xs))
    hood=[x for x in xs if x>=F and (x in [F,E,1.303] or abs(abs(x-1.19)-.325)>.045)]
    if level==2:hood=[F,1.303,E]
    for s in [-1,1]:
        rows=[[q(x,s*w,h) for w,h in (profile(x)[i] for i in rs)] for x in xs]
        start=len(parts[obj])
        controls=cs+hood[1:]
        for row,x in zip(rows,xs):
            if x not in controls:
                i=next(j for j,v in enumerate(controls) if v>x)
                a,b=controls[i-1:i+1]
                def top(t):return q(t,s*(width(t)-.049),height(t))
                row[-1]=mix(top(a),top(b),(x-a)/(b-a))
            if not level and abs(x)<.854:
                for j,z in [(2,.219),(3,.225)]:row[j]=side(s,x,z,0)
        for l,h in zip(rows,rows[1:]):
            for j in range(1,len(rs)):skin(s,[l[j-1],l[j],h[j],h[j-1]])
        if not level:recess_channels(s,start)
        for l,h in zip(rows,rows[1:]):
            a,b=l[0],h[0];x,y=a.x,b.x
            c,d=q(x,s*.521,a.z),q(y,s*.521,b.z)
            e,f=q(x,s*.521,.162),q(y,s*.521,.162)
            well=max(a.z,b.z)>.16201
            if well and not level:
                def rim(v):return v-(.014*s*Y+.003*Z)*ease((v.z-.162)/.078)
                face([a,b,rim(b),rim(a)],P,-Z)
                a,b=rim(a),rim(b)
            face([a,b,d,c],R if well else B,-Z)
            if well:face([c,d,f,e],K,s*Y)
            face([e,f,q(y,0,.162),q(x,0,.162)],B,-Z)
        def hoodmat(i,j):
            if hood[i]>=1.303 and ts[j]>=.548:return None
            return P
        grid(hood,ts,lambda x,t:deck(x,t,s),hoodmat,Z)
        for a in [-1,1]:
            def fm(i,j):
                if a==1 and rs[i]>=8 and ts[j]>=.548:return None
                return P
            grid(rs,ts,lambda r,t:cap(a,s,r,t),fm,a*X)
            root=q(a*E,0,.162)
            for t,u in zip(ts,ts[1:]):face([root,cap(a,s,0,t),cap(a,s,0,u)],B,-Z)


def railpoint(x):
    u=sat((x+E)/(F+E))
    xx=x+.108*(1-u)**3-.578*u**3
    return q(xx,.553+.043*sin(pi*u)**.8,1.558+.044*sin(pi*u)**.72-.025*u**7)
def roof(x,t,s):
    p=railpoint(x);u=sat((x+E)/(F+E))
    return q(p.x+mix(-.118,.146,u)*(1-t**3),s*p.y*t,p.z+.038*(1-t*t)**.64)
def cabin(s,x,u):
    p=mix(q(x,width(x)-.049,height(x)),railpoint(x),u)
    p.y=s*(p.y+.039*sin(pi*u)**.8)
    p.z+=.023*sin(pi*u)
    return p
def screen(a,s,t,u):
    x=F if a>0 else -E
    p=mix(deck(x,t,s) if a>0 else cap(-1,s,14,t),roof(x,t,s),u)
    p.z+=.023*sin(pi*u)
    p.x+=a*.029*(1-t**2)*sin(pi*u)
    p.y+=s*.039*t*sin(pi*u)**.8
    return p
def glazing(rows,material,no,offset):
    for name in ['body','glass']:
        use(name)
        def sel(i,j):
            mat=material(i,j)
            return mat if (mat==G)==(name=='glass') else None
        join(rows,sel,no)
    use('body')
    if not level:
        def simplify(ids,axis):
            def key(i):
                return tuple(material(i,j) if axis==0 else material(j,i) for j in range(len(rows[0] if axis==0 else rows)-1))
            return [i for i in range(ids) if not i or i==ids-1 or key(i)!=key(i-1) or i%4==0]
        a,b=simplify(len(rows),0),simplify(len(rows[0]),1)
        join([[rows[i][j]+offset for j in b] for i in a],lambda i,j:None if material(a[i],b[j])==G else H if material(a[i],b[j])==P else B,-no)
def greenhouse():
    global us
    us=[[0,.034,.061,.131,.418,.699,.853,.89,.925,.966,1],[0,.067,.34,.73,.89,.943,1],[0,.084,.876,1]][level]
    for s in [-1,1]:
        for a in [-1,1]:
            def wind(i,j):
                u=(us[i]+us[i+1])/2;t=(ts[j]+ts[j+1])/2
                if a<0:
                    return P if u<.045 or t>.822 or u>.939 else B if u<.12 or u>.854 or t>.767 else G
                return P if u>.961 or t>.978 else B if u<.061 or u>.903 or t>.933 else G
            glazing([[screen(a,s,t,u) for t in ts] for u in us],wind,a*X+.39*Z,-a*.009*X-.004*Z)
        grid(cs,ts,lambda x,t:roof(x,t,s),P,Z)
        if not level:grid(cs[::2] if len(cs)%2 else cs,ts[::2],lambda x,t:roof(x,t,s)-Z*.013,H,-Z)
        def win(x,u):
            p=cabin(s,x,u)
            if 0<u<1:
                # Trim back the daylight opening near the corners.
                f=ease((.175-u)/.132)+ease((u-.77)/.127)
                if x in [-1.432,-1.438,-1.117,-1.109,-.071,-.068]:p.x+=.018*f
                if x in [-1.247,-.233,.725,.72]:p.x-=.014*f
                if x< J:p.z+=.05*ease((J-x)/.18)*ease((x+E)/.147)*(1-u)**3*ease(u/.072)
            return p
        def mat(i,j):
            x=(cs[i]+cs[i+1])/2;u=(us[j]+us[j+1])/2
            glass=(-1.439<x< -1.245 or -1.118<x<-.232 or -.072<x<.726)
            if level==2:glass=-1.43<x<.725 and not (-.235<x<-.066 or -1.166<x< -1.056)
            if u>.922 or x< -1.505 or x>.807 or (u<.034 and x<.79):return P
            if glass and .06<u<.892:return G
            return B
        glazing([[win(x,u) for u in us] for x in cs],mat,s*Y,-s*.013*Y)
        if level<2:
            tube([win(x,us[1]) for x in cs if x>=-1.53],.007,B,detail(5,3,3))
            if not level:
                for x in [U,J,V0]:
                    tube([win(x,u)-s*.001*Y for u in us[:-1]],.003,K,4)
                tube([roof(x,.96,s) for x in cs],.006,B,4)
        # Longitudinal roof carriers
        path=[roof(x,.806,s) for x in cs if -1.54<=x<=.725]
        path=[p+Z*(.015+.043*ease(min(i,len(path)-i-1)/2)) for i,p in enumerate(path)]
        tube(path,.021,B,detail(8,5,3),False,Y)
        if level<2:
            for p in [path[1],path[-2]]:
                oval(p-Z*.019,(.088,.033,.037),B,detail(10,6,5),detail(4,2,2),power=.61)
            if not level:tube([p+Z*.006+s*.013*Y for p in path[2:-2]],.008,M,5)
def trim():
    for s in [-1,1]:
        if level<2:
            if level:
                for i in range(3):
                    tube([side(s,doorx(i,z),z,.001) for z in [.227,.372,.52,.623,.746,height([J,U,V0][i])]],.004,K,3)
            else:
                tube([side(s,x,.277,-.003) for x in seq(9,-.803,.795)],.008,P,5)
                if s==1:tube([side(s,-1.356+.064*cos(t),.816+.064*sin(t),.0005) for t in seq(24,0,T)[:-1]],.0026,K,4,True)
            for x in [-.005,-.96]:
                p=side(s,x,height(x)-.137,.001)
                oval(p,(.077,.009,.031),B,detail(12,6,6),detail(4,2,2))
                oval(p+s*.012*Y+.005*Z,(.092,.014,.015),P,detail(14,8,6),detail(5,3,2),power=.57)
                if not level:oval(p+s*.026*Y+.005*Z+.064*X,(.008,.002,.007),C,8,3)
            tube([deck(x,.804-.039*sat((x-F)/.393),s)-.0008*Z for x in hood if x<=1.303]+[deck(1.438,.748,s)],.0037,K,4)
            tube([deck(F,t,s) for t in ts],.005,B,4)
        p=cabin(s,.745,.127)
        o=q(.596,s*.806,1.047)
        tube([p,o-s*.045*Y-Z*.03],.026,B,detail(9,5,3))
        oval(o,(.073,.097,.065),P,detail(16,8,5),detail(7,4,3),power=.729)
        if level<2:
            oval(o-.043*X,(.035,.095,.06),B,detail(16,8,6),detail(5,3,2),power=.76)
            oval(o-.066*X,(.015,.083,.05),C,detail(16,8,6),detail(4,2,2),power=.796)
            if not level:
                oval(p,(.066,.019,.05),B,10,4)
                oval(o+.057*X+s*.036*Y-.013*Z,(.015,.056,.009),W,12,4)
    if not level:
        for y in [.56,-.208]:
            def blade(t,u):return screen(1,1 if t>=0 else -1,abs(t),u)+.011*(Z+X)
            tube([blade(y,.037),blade(y-.164,.084),blade(y-.346,.104)],.009,B,6)
            tube([blade(y-.346+t,.104+.059*t) for t in seq(10,-.333,.333)],.009,B,5)
        tube([screen(-1,1,t,.154)-.011*X for t in seq(9,.02,.697)],.011,B,5)
        tube([screen(-1,1,0,.1)-.02*X,screen(-1,1,.37,.157)-.024*X],.012,B,6)


def head(s):
    # Replace the front corner of the skin by a shaped, sunk lamp bucket.
    no=X+Z+.38*s*Y
    tt=[t for t in ts if t>=.548]
    edge=[(profile(E)[i][1]-.529)*2.5 for i in rs if i>=8]+[.395+.605*(E-x)/(E-1.303) for x in reversed(hood) if 1.303<=x<E]
    def at(t,v):
        if v>=.395:return deck(E-.329*(v-.395)/.605,t,s)
        z=.529+v*.4
        z+=crown(E,t)*((z-.162)/(.687-.162))**4
        return q(endx(1,t,z),s*t*sy(E,.529+v*.4),z)
    left=[(.054,.677),(.093,.612),(.178,.598),(.355,.608),(.499,.642),(.72,.734),(.86,.809),(.926,.878)]
    right=[(.054,.801),(.098,.869),(.214,.925),(.395,.96),(.63,.977),(.849,.957),(.926,.914)]
    def lens(u,v,depth=0):
        t=mix(spline(left,v),spline(right,v),u)
        f=ease((v-.206)/.372)
        return at(t,v)+unit(X*(1-.74*f)+Z*(.17+.83*f)+s*Y*t**5*.77)*depth
    vv=[[.054,.062,.092,.162,.245,.326,.395,.482,.582,.688,.812,.857,.891,.926],[.054,.096,.207,.395,.584,.811,.926],[.054,.395,.926]][level]
    uu=seq(detail(6,4,2))
    # Constrained triangulation around the lamp opening in developed coordinates.
    from mathutils.geometry import delaunay_2d_cdt
    perimeter=[(u,vv[0]) for u in uu[:-1]]+[(1,v) for v in vv[:-1]]+[(u,vv[-1]) for u in uu[:0:-1]]+[(0,v) for v in vv[:0:-1]]
    outer=[(t,0) for t in tt[:-1]]+[(1,v) for v in edge[:-1]]+[(t,1) for t in tt[::-1]]+[(tt[0],v) for v in edge[-2:0:-1]]
    uv=outer+[(mix(spline(left,v),spline(right,v),u),v) for u,v in perimeter]
    if not level:
        uv.extend([(.585,.394),(.979,.396),(.719,.85),(.699,.94),(.853,.971),(.947,.073)])
    vi,ei,fi,origin,_,owners=delaunay_2d_cdt([V((t,.686*v)) for t,v in uv],[],[list(range(len(outer))),list(range(len(outer),len(outer)+len(perimeter)))],1,1e-7)
    for f,which in zip(fi,owners):
        if 1 not in which:face([at(*uv[origin[i][0]]) for i in f],P,no)
    use('lamps_front')
    def unitpoint(u,v,d):
        return lens(u,v,.003+.014*sin(pi*u)*sin(pi*(v-.054)/.872)+d)
    if level:
        if level==1:
            ax=unit(X+.33*s*Y+.29*Z)
            p=unitpoint(.493,.29,.002)
            lathe(p,ax,[(-.019,.071),(.003,.07),(.007,.061),(.004,.047)],12,lambda i,j:[M,C,W][i])
            lathe(p,ax,[(.005,.031),(.011,.021)],10,C)
        grid(uu,vv,lambda u,v:unitpoint(u,v,-.003),lambda i,j:W if level==2 else A if i==3 and j in [3,4] else C if i==0 or j in [0,5] else W,no)
    else:

        def inner(u,v,f,d):
            # Preserve the local tangent of the rolled corners when insetting.
            w=mix(v,.4,f*.39)
            return unitpoint(mix(u,.5,f),w,d)
        def ring(f,d):
            return [inner(u,v,f,d) for u,v in perimeter]
        rows=[ring(0,-.003),ring(.049,.001),ring(.098,.002),ring(.117,-.009),ring(.159,-.071)]
        join([r[::-s] for r in rows],lambda i,j:[K,C,W,M][i],None,True)
        grid(uu,vv,lambda u,v:inner(u,v,.098,.002),L,no)
        if level==1:
            ax=unit(X+.33*s*Y+.29*Z)
            p=unitpoint(.493,.29,.002)
            lathe(p,ax,[(-.019,.071),(.003,.07),(.007,.061),(.004,.047)],12,lambda i,j:[M,C,W][i])
            lathe(p,ax,[(.005,.031),(.011,.021)],10,C)
        grid(uu,vv,lambda u,v:inner(u,v,.159,-.071),M,no)
        for u,v,r,ax,ma in [(.512,.297,.076,unit(X+.341*s*Y+.294*Z),W),(.548,.556,.05,unit(.58*X+.31*s*Y+Z),W),(.581,.729,.029,unit(.44*X+.57*s*Y+Z),A)]:
            p=unitpoint(u,v,-.029)
            n=20 if r>.055 else 12
            lathe(p,ax,[(-.027,r),(.002,r),(.005,r*.944),(.004,r*.848),(-.011,r*.67),(-.023,r*.367)],n,lambda i,j:[B,C,W,C if j%3 else M,C if j%3!=1 else W][i],False)
            lathe(p,ax,[(-.026,r*.405),(-.004,r*.27),(.004,r*.188)],12,ma)
        for v in [.635,.67,.705,.74,.775,.81]:
            tube([unitpoint(u,v,-.004) for u in [.389,.566,.743,.866]],.0055,A,5)
    use('body')
def tail(s):
    use('lamps_rear')
    def point(t,z):
        if t<=1:
            b=cap(-1,s,14,t)
            if z<=b.z:return end(-1,s*t*sy(-E,z-crown(-E,t)),z,0)
            func=lambda v:screen(-1,s,t,v)
        else:
            x=-E+(t-1)*.94
            if z<=height(x):return side(s,x,z,0)
            func=lambda v:cabin(s,x,v)
        v=sat((z-func(0).z)/(func(1).z-func(0).z))
        for _ in range(3):v=sat(v+(z-func(v).z)*1.69)
        return func(v)
    zs=[[.72,.727,.756,.801,.879,.908,.984,1.067,1.088,1.185,1.29,1.401,1.461,1.49,1.502],[.72,.794,.9,.985,1.068,1.308,1.46,1.502],[.72,.9,1.068,1.49]][level]
    vs=[[0,.046,.133,.386,.596,.745,.878,.956,1],[0,.354,.627,.803,1],[0,.652,1]][level]
    def lamp(z,v):
        t=mix(spline([(.72,.893),(.771,.833),(.906,.815),(1.409,.831),(1.502,.889)],z),spline([(.72,.982),(.805,1.061),(1.06,1.092),(1.4,1.064),(1.502,1.012)],z),v)
        return point(t,z)+unit(-X*(1-.92*ease((t-.923)/.132))+Y*s*ease((t-.803)/.218))*(detail(.006,.01,.015)+.012*sin(pi*v))
    def color(i,j):
        h=(zs[i]+zs[i+1])*.5
        if not level and (j in (0,len(vs)-2) or i in (0,len(zs)-2)):return B
        if .899<h<1.07:return W if h<.985 or level==2 else A
        return D
    grid(zs,vs,lamp,color,-X+s*Y)
    if not level:
        outline=[lamp(z,0) for z in zs]+[lamp(zs[-1],v) for v in vs[1:-1]]+[lamp(z,1) for z in zs[::-1]]+[lamp(zs[0],v) for v in vs[-2:0:-1]]
        join([outline,[p-.028*(-X+s*Y) for p in outline]][::s],B,None,True)
        for z in [.908,.985,1.067,1.29]:
            tube([lamp(z,v)+.002*(-X+s*Y) for v in vs[1:-1]],.004,W if .9<z<1.1 else D,4)
    use('body')

def wheels():
    for a in [-1,1]:
        for s in [-1,1]:
            use('wheel_'+('f' if a>0 else 'r')+('l' if s>0 else 'r'))
            p=q(1.19*a,.639*s,.275);pivots[obj]=p;axis=Y*s
            n=detail(28,16,12);start=len(parts[obj])
            profile=[(-.079,.19),(-.094,.255),(-.075,.295),(-.059,.299)]
            if not level:
                for h in [-.027,.027]:profile.extend([(h-.003,.30),(h,.293),(h+.003,.30)])
            profile.extend([(.059,.299),(.075,.295),(.088,.283),(.096,.248),(.09,.215),(.085,.191)])
            if level==1:profile=[profile[i] for i in [0,1,3,4,6,9]]
            if level==1:profile[2:4]=[(-.058,.3),(.058,.3)]
            if level==2:profile=[(-.075,.30),(.06,.3),(.093,.269),(.089,.191)]
            lathe(p,axis,profile,n,R)
            if not level:
                for t in seq(30,0,T)[:-1]:
                    for h in [-1,1]:
                        def tread(u,v):
                            ang=t+.045*u+.059*v*h
                            return p+axis*h*(.044+.038*v)+(X*cos(ang)+Z*sin(ang))*[.30,.299,.292][round(v*2)]
                        grid([0,1],[0,.5,1],tread,K,X*cos(t)+Z*sin(t))
                lathe(p,axis,[(.096,.225),(.098,.228),(.096,.231)],n,R,False)
            rim=[(.085,.19),(.093,.202),(.099,.199),(.1,.19),(.083,.177)]
            if level==1:rim=[rim[i] for i in [0,1,3,4]]
            if level==2:rim=[(.09,.193),(.095,.166)]
            lathe(p,axis,rim,n,lambda i,j:C if i<4 else M,False)
            if level!=2:
                face([p+axis*.087+.186*(X*cos(t)+Z*sin(t)) for t in seq(n,0,T)[:-1]],K,axis,False)
                lathe(p,axis,[(.0875,.144),(.089,.15)],detail(24,12,6),M)
                if not level:
                    pad(p+axis*.09-X*.122,(.032,.009,.063),B,.008,1)
                    lathe(p,axis,[(.089,.071),(.091,.065)],20,B)
            for t in seq(detail(7,7,7),.15,T+.15)[:-1]:
                b=X*cos(t)+Z*sin(t);c=b.cross(axis)
                def spoke(u,v,w):return p+b*u+c*v+axis*w
                if level==2:
                    face([spoke(.024,-.024,.101),spoke(.18,-.036,.101),spoke(.18,.025,.101),spoke(.024,.024,.101)],C,axis)
                elif level==1:
                    face([spoke(.027,-.021,.103),spoke(.19,-.031,.103),spoke(.19,.011,.103),spoke(.027,.021,.103)],C,axis)
                else:
                    rows=[]
                    for u,off,wd,w in [(.039,0,.022,.098),(.079,.002,.016,.105),(.162,-.009,.02,.106),(.193,-.016,.031,.098)]:
                        rows.append([spoke(u,off+wd*v,w-z) for v,z in [(-1,.013),(-.8,.002),(.38,0),(.84,.003),(1,.014)]])
                    join(rows,lambda i,j:M if j in [0,3] else C,axis)
            lathe(p,axis,[(.093,.053),(.106,.049),(.11,.031)] if not level else [(.091,.052),(.108,.048)],detail(20,8,5),C)
            if not level:
                lathe(p,axis,[(.11,.024),(.112,.022)],16,M)
                for t in seq(5,0,T)[:-1]:
                    o=p+.037*(X*cos(t)+Z*sin(t))
                    lathe(o,axis,[(.108,.01),(.116,.008)],6,B)
            for verts,m,sm in parts[obj][start:]:
                for v in verts:
                    v[:]=(p+((v-p)*(.275/.30))-.067*axis*axis.dot(v-p))[:]
    use('body')

# Rounded fascia recesses and projecting trim, all mapped onto the bumper.
def inset(a,y,z,w,h,r,stack,taper=0,k=None):
    path=rect(w,h,r,detail(2,1,1) if k==None else k)
    if w>.19:
        # Long chords across the nose otherwise intersect the painted section.
        refined=[]
        for i,p in enumerate(path):
            prev=path[i-1]
            if abs(prev[0]-p[0])>.25:
                count=(5 if w>.33 else 3) if level==0 else (4 if w>.33 else 2) if level==1 else 2
                for f in seq(count)[1:-1]:refined.append((mix(prev[0],p[0],f),p[1]))
            refined.append(p)
        path=refined
    def fn(u,v,d):return end(a,y+u*(1+taper*v/h),z+v,d)
    rows=[[fn(u*f,v*g,d) for u,v in path] for f,g,d,m in stack]
    for i in range(len(rows)-1):join(rows[i:i+2],stack[i][3],X*a,True)
    if level==2:
        for i in range(len(path)):
            face([fn(0,0,stack[-1][2]+.001),rows[-1][i-1],rows[-1][i]],stack[-1][3],a*X)
        return
    if stack[-1][3]:
        f,g,d,m=stack[-1]
        # Fan from a curved centre, with an extra ring on wide apertures.
        row=[fn(u*f*.51,v*g*.51,d+.001) for u,v in path]
        join([rows[-1],row],m,X*a,True)
        for i in range(len(row)):face([fn(0,0,d+.001),row[i-1],row[i]],m,X*a)
def fascia():
    for a in [-1,1]:
        z=.455 if a==1 else .668
        if level<2:
            inset(a,0,z,.264,.086,.032,[(1,1,-.003,B),(.968,.92,.021,B),(.916,.825,.011,K)],-.03)
        inset(a,0,z,.201,.057,.009,[(1,1,.012,B),(.998,.99,.026,C),(.975,.91,.028,W)] if level<2 else [(1,1,.028,W)],0,1)
        if not level:
            for y in [-.178,.178]:
                lathe(end(a,y,z,.029),X*a,[(0,.005),(.004,.005)],6,C)
    inset(1,0,.304,.403,.099,.052,[(1,1,.001,B),(.972,.926,.021,B),(.915,.805,.012,K)] if level<2 else [(1,1,.021,K)],-.145)
    inset(1,0,.597,.35,.083,.035,[(1,1,.003,B),(.97,.87,.021,B),(.924,.71,.012,K)] if level<2 else [(1,1,.024,K)],.16)
    if level<2:
        for z,w in [(.25,.36),(.29,.36),(.33,.341),(.366,.326),(.578,.29),(.618,.31)]:
            tube([end(1,y,z,.019) for y in seq(detail(12,4,2),-w,w)],.007,B,detail(5,3,3))
        for s in [-1,1]:
            tube([end(1,y,.536-.04*ease((abs(y)-.384)/.234),.0015) for y in seq(detail(10,5,2),.341*s,.631*s)],.00255,K,4)
            if not level:
                tube([side(s,x,.496,.0008) for x in [1.632,1.605,1.583,1.559,1.534,1.515,1.49,1.463]],.00255,K,4)
                tube([side(s,x,.504,.001) for x in [-1.632,-1.583,-1.534,-1.515,-1.49,-1.458]],.00255,K,4)
        tube([end(1,y,.642+.008*(y/.31)**2,.021) for y in seq(detail(16,8,4),-.316,.316)],.008,C,detail(5,3,3))
        for a in [-1,1]:
            tube([end(a,y,.185+.026*(y/.68)**4,.016) for y in seq(detail(16,8,6),-.596,.596)],.016,B,detail(6,3,3))
    for s in [-1,1]:
        if level<2:
            inset(1,.508*s,.321,.091,.105,.056,[(1,1,.009,P),(.922,.898,.031,B),(.762,.759,.018,K)],.13)
            p=end(1,s*.508,.32,.025)
            ax=unit(X+s*Y*.53)
            lathe(p,ax,[(-.013,.058),(.007,.054),(.01,.047)],detail(16,8,6),C)
            lathe(p,ax,[(.01,.046),(.014,.04),(.016,.032)],detail(16,8,6),W)
            if not level:
                lathe(p,ax,[(.0165,.032),(.019,.028),(.017,.019)],16,M,False)
                lathe(p,ax,[(.017,.019),(.023,.012)],12,W)
            inset(-1,.495*s,.324,.09,.024,.022,[(1,1,.01,B),(.885,.78,.02,D)])
            tube([end(-1,s*y,z,.008) for y,z in [(0,.51),(.227,.51),(.378,.516),(.424,.532),(.461,.581),(.485,.71),(.488,.881),(.49,1.001)]],.0045,K,5)
        if not level:
            
            tube([end(-1,s*y,.465+.039*(y/.632)**2,.003) for y in seq(13,0,.632)],.0038,B,5)
            tube([end(-1,s*y,.758+.014*(y/.276)**2,.017) for y in seq(8,0,.276)],.014,P,7)
    if not level:
        use('lamps_rear')
        pad(q(-1.665,0,1.539),(.012,.153,.014),D,.007,1)
        use('body')
        inset(-1,0,.808,.24,.035,.018,[(1,1,.003,B),(.976,.911,.021,B),(.952,.725,.024,C)],.037,1)
        lathe(q(-1.689,-.493,.155),-X,[(-.1,.039),(.094,.041),(.1,.036)],14,M)
        lathe(q(-1.689,-.493,.155),-X,[(.098,.034),(.101,.034)],14,K)


def chassis():
    # Floor stampings, front subframe guard, exhaust and rear silencer
    if level:return
    use('body')
    for s in [-1,1]:
        pad(q(0,s*.469,.169),(.968,.046,.018),B,.013,1)
    pad(q(1.221,0,.164),(.384,.459,.026),B,.024,1)
    pad(q(-1.426,-.39,.163),(.224,.125,.05),M,.046,1)
    tube([q(1.041,0,.161),q(.536,.044,.156),q(-.744,.044,.156),q(-1.059,-.274,.157),q(-1.31,-.391,.151)],.022,M,8)
    for x in [.908,1.013,1.118]:
        pad(q(x,0,.137),(.021,.279,.006),K,.005,1)


def inside():
    if level<2:
        if level:pad(q(.669,0,.796),(.252,.663,.128),I,.091,1)
        if level:pad(q(.48,0,.773),(.101,.651,.112),B,.064,1)
        if not level:cockpit()
        if level:oval(q(.48,-.338,.9),(.148,.203,.107),B,detail(18,8,6),detail(6,3,2))
        for s in [-1,1]:
            tilt=radians(13);basis=(X*cos(tilt)+Z*sin(tilt),Y,Z*cos(tilt)-X*sin(tilt))
            if not level:pad(q(-.123,s*.342,.488),(.233,.233,.092),I,.078,1)
            pad(q(-.346,s*.342,.806),(.084,.232,.31),I,.079,1,basis)
            pad(q(-.429,s*.342,1.216),(.08,.137,.105),I,.065,1,basis)
            pad(q(-1.215,s*.356,1.142),(.08,.14,.096),I,.065,1)
        pad(q(-1.134,0,.777),(.103,.59,.282),I,.075,1)
    use('steering_wheel')
    p=pivots[obj];a=unit(-X+.39*Z);b=Y;c=a.cross(b)
    if level<2:
        tube([p+.171*(b*cos(t)+c*sin(t)) for t in seq(detail(32,12,6),0,T)[:-1]],.018,B,detail(8,4,3),True,a)
        for t in ([0,pi,pi/2] if level else []):tube([p,p+.164*(b*cos(t)+c*sin(t))],.024,M,detail(6,3,3))
    lathe(p,a,[(-.2,.038),(-.032,.058),(.012,.075),(.037,.068)],detail(18,8,4),B)
    use('body')
def build(n):
    setup(n)
    counts={}
    for fn in [shell,greenhouse,lambda:[(head(s),tail(s)) for s in [-1,1]],stitch,trim,wheels,fascia,chassis,inside,finishing]:
        fn()
        counts[fn.__name__]=sum(len(v)-2 for p in parts.values() for v,m,b in p)-sum(counts.values())
    print(counts,flush=True)
    obs=make_objects()
    counts={o.name:len(o.data.loop_triangles) for o in obs}
    print(n,counts,sum(counts.values()),flush=True)
    return obs



# A moulded two-tone dash, three-spoke wheel, instrument inset and cloth seats.
def cockpit():
    p=pivots['steering_wheel'];ax=unit(-X+.39*Z);up=unit(.39*X+Z)
    def panel(x,y,z,w,h,r,m,depth=.013,k=1):
        ring=rect(w,h,min(h*.89,r),k)
        rows=[[q(x+d,y+u*f,z+v*f) for u,v in ring] for f,d in [(1,depth),(.944,0)]]
        join(rows,m,None,True);face(rows[-1],m,-X,False)
    # Swept lower dash and crash pad
    profile=[(.82,.423),(.512,.532),(.472,.573),(.396,.788),(.39,.802),(.396,.863),(.412,.89),(.47,.922),(.578,.937),(.872,.955),(1.038,.968)]
    grid(seq(12,-1,1),list(range(len(profile))),lambda s,i:q(profile[i][0]+(.066 if i<9 else -.094)*s*s,s*.663,profile[i][1]-(.035 if i<9 else .05)*s*s),lambda i,j:H if j<4 else B if j<6 else I,-X+Z*.58)
    panel(.399,.319,.675,.157,.088,.025,B,.098)
    panel(.394,.319,.675,.151,.082,.025,H)
    panel(.388,.319,.727,.048,.012,.006,I)
    # Instrument hood open towards driver.
    center=q(.393,-.338,.907)
    rows=[]
    for dx,f in [(-.037,1),(-.015,1.028),(.062,1.01),(.232,.831)]:
        rows.append([center+X*dx+f*(Y*.206*cos(t)+Z*.146*sin(t)) for t in seq(16,-.09,pi+.09)])
    join(rows[::-1],B,None)
    lower=[[v-Z*.006 for v in row] for row in rows[:2]]
    join(lower,B,None)
    join([rows[0],lower[0]],B,-X)
    face(rows[1],B,-X)
    for y,r,z in [(-.338,.074,.97),(-.467,.044,.97),(-.21,.044,.97)]:
        o=q(.36,y,z)
        n=24 if r>.05 else 16
        lathe(o,ax,[(-.015,r*1.05),(.019,r),(.021,r*.933),(.012,r*.879)],n,lambda i,j:[B,C,M][i],False)
        face([o+.013*ax+r*.919*(Y*cos(t)+up*sin(t)) for t in seq(n,0,T)[:-1]],K,ax,False)
        def mark(t,l,d,w,ma):
            b=up*cos(t)+Y*sin(t);c=up*sin(t)-Y*cos(t)
            face([o+.014*ax+b*r*k+c*w*j for k,j in [(l,-1),(l,1),(d,1),(d,-1)]],ma,ax,False)
        for j,t in enumerate(seq(n,-2.38,2.38)):mark(t,.616 if j%2==0 else .725,.834,.002 if j%2 else .0033,W if j<n-2 else D)
        mark(1.912,-.18,.733,.0037,A)
        lathe(o,ax,[(.014,.009),(.018,.008)],8,M)
    panel(.347,-.338,.923,.029,.008,.004,M,.004)
    for s in [-1,1]:
        y=.563*s
        panel(.413,y,.822,.058,.055,.031,M,.073,2)
        panel(.408,y,.822,.051,.048,.023,K)
        for h in [-.02,0,.02]:panel(.403,y,.822+h,.046,.003,.001,I,.008)
        tube([p-.103*ax,p-.11*ax+Y*s*.154,p-.078*ax+Y*s*.217],.012,B,7)
    panel(.364,0,.749,.138,.177,.034,M,.16,3)
    panel(.356,0,.771,.121,.139,.025,B,.019,2)
    for s in [-1,1]:
        panel(.349,.065*s,.861,.048,.034,.009,K)
        for z in [.846,.861,.876]:
            panel(.343,.065*s,z,.045,.0025,.001,I)
    panel(.342,0,.767,.106,.051,.011,I,.016)
    panel(.339,0,.783,.076,.018,.0035,G,.006)
    for j in range(7):panel(.336,.022*(j-3),.743,.009,.006,.002,B)
    for y in [-.079,0,.079]:
        o=q(.358,y,.676)
        lathe(o,-X,[(0,.031),(.021,.029),(.023,.026),(.026,.025)],14,lambda i,j:B if i!=1 else C)
        panel(.331,y,.69,.002,.007,.001,W,.003)
    panel(.35,0,.6,.067,.011,.006,K,.021)
    # Cards follow the rear wheelhouse; uninterrupted footwell lining.
    for s in [-1,1]:
        for j,(x,l) in enumerate([(.294,.455),(-.641,.478)]):
            def card(u,r):
                z,d=[(.256,.662),(.474,.652),(.712,.658),(.818,.656),(.923,.644),(.938,.672)][r]
                a=x+u*l
                if j==1:a+=max(0,-u)*.351*(1-ease((z-.28)/.45))
                return q(a,s*d,z-.041*a)
            grid([-1,-.64,0,.65,1],range(6),card,lambda i,j:I if j>=3 else H,-Y*s+Z*.32)
            x=x-.075 if not j else x+.049
            pad(q(x,s*.643,.718),(.233,.017,.077),I,.014,1)
            pad(q(x,s*.606,.629),(.212,.05,.033),B,.026,1)
            pad(q(x+.131,s*.618,.77),(.062,.012,.022),B,.01,1)
            tube([q(x+.085,.604*s,.771),q(x+.156,.598*s,.777)],.007,C,5)
            if j==0:
                for i in [-1,1]:pad(q(x+.102+.027*i,s*.586,.664),(.016,.011,.005),M,.004,1)
        tube([q(-.25,s*.611,1.373),q(-.194,s*.626,1.15),q(-.208,s*.634,.647)],.016,B,5)
        for j in [-1,1]:
            basis=(unit(X+.241*Z),Y,unit(Z-.241*X))
            oval(q(-.303,s*.342+j*.175,.804),(.095,.056,.288),B,10,5,basis)
            lathe(q(-.411,s*.342+j*.074,1.111),Z,[(-.062,.008),(.061,.008)],6,M)
        pad(q(-.286,s*.342,.817),(.052,.138,.231),H,.049,2,basis)
        pad(q(-.081,s*.342,.549),(.184,.144,.042),H,.037,1)
        pad(q(-.139,s*.342,.386),(.167,.208,.053),B,.033,1)
        face([q(.72,s*.661,.418),q(.72,s*.661,.847),q(.72,0,.847),q(.72,0,.418)],B,-X)
    pad(q(-.879,0,.49),(.219,.599,.094),I,.081,1)
    pad(q(-1.407,0,.89),(.233,.619,.045),B,.041,1)
    pad(q(0,0,.271),(1.516,.656,.033),B,.031,1)
    pad(q(.211,0,.452),(.351,.097,.095),I,.071,1)
    lathe(q(.167,0,.523),ax*.379+Z,[(0,.064),(.066,.048),(.093,.019)],10,B)
    tube([q(.126,0,.592),q(.09,0,.693)],.013,M,7)
    oval(q(.09,0,.693),(.032,.034,.039),B,10,5)
    for y in [-.431,-.318,-.216]:
        pad(q(.576,y,.39),(.018,.033,.046),R,.013,1)
    pad(q(.473,0,1.419),(.02,.122,.045),B,.018,2)
    panel(.451,0,1.419,.115,.039,.013,M)
    tube([q(.483,0,1.424),q(.545,0,1.479)],.011,B,6)
    use('steering_wheel')
    for t in [0,pi,pi/2]:
        b=Y*cos(t)-up*sin(t);c=Y*sin(t)+up*cos(t)
        rows=[]
        for r,w,d in [(.036,.052,.016),(.127,.027,.002),(.164,.032,.006)]:
            rows.append([p+b*r+c*h*w+ax*(d+k) for h,k in [(-1,-.018),(-1,0),(-.78,.007),(.78,.007),(1,0),(1,-.018)]])
        join(rows[::-1],lambda i,j:M if j in (1,2,3) else B,None,True)
    oval(p+.032*ax,(.076,.061,.024),I,16,6,(Y,-up,ax),.598)
    use('body')









def finishing():
    # Low, two-piece door protector including a narrow moulded highlight.
    if level==2:
        for s in (-1,1):
            grid([-.824,-.46,-.16,.32,.79],[-.022,.022],lambda x,v:side(s,x,.41-.026*x+v,.013),B,s*Y)
        inset(-1,0,.667,.268,.085,.035,[(1,1,.016,B)],0,1)
        return
    for s in (-1,1):
        for a,b in [(-.818,-.181),(-.157,.783)]:
            rows=[]
            for x in [a,a+.021,*seq(detail(6,3,1),a+.039,b-.039),b-.021,b]:
                f=.6 if x in (a,b) else 1
                z=.41-.026*x
                rows.append([side(s,x,z+f*v,f*d) for v,d in [(-.023,-.002),(-.018,.011),(.011,.014),(.02,.007),(.021,-.002)]])
            join(rows,lambda i,j:M if j==2 else B,Y*s)
            face(rows[0],B,-X,False);face(rows[-1],B,X,False)
        if level==1:
            for i in [0,1,2]:
                z=1.37-i*.123
                tube([screen(-1,s,t,(z-1.02)/.57)-.002*X for t in [0,.34,.68]],.0015,B,3)
        if not level:
            for u in [.228,.318,.408,.498,.588,.678,.768]:
                grid([0,.239,.411,.548,.656,.772],[u,u+.0028],lambda t,v:screen(-1,s,t,v)-.0018*X,M,-X)
            # Sill end trim and repeaters
            p=side(s,1.005,.76,.001)
            oval(p,(.038,.009,.014),B,10,4)
            oval(p+s*.006*Y,(.035,.01,.011),A,10,4)
            for i in [-1,1]:
                q0=q(1.19*i-.322,s*.633,.215)
                pad(q0,(.009,.081,.084),R,.008,1)
            tube([cabin(s,V0,u)+s*Y*.003 for u in us[:-2]],.004,B,4)
    if not level:
        # Rear bumper scuff protector and hatch latch.
        inset(-1,0,.405,.508,.031,.021,[(1,1,.001,B),(.982,.855,.013,B),(.95,.67,.014,B)],0,2)
        lathe(end(-1,0,.848,.003),-X,[(0,.014),(.008,.013),(.01,.01)],12,lambda i,j:M if i else B)
        tube([end(-1,y,.848,.014) for y in [-.006,.006]],.002,K,4)
    elif level==1:
        inset(-1,0,.405,.508,.031,.021,[(1,1,.014,B)],0,1)
        inset(-1,0,.808,.238,.031,.016,[(1,1,.019,C)],0,1)
        for s in [-1,1]:
            tube([screen(1,s,t,.108)+.011*(X+Z) for t in [0,.34,.59,.79]],.009,B,4)
            tube([end(-1,s*y,.46+.041*(y/.626)**2,.007) for y in [0,.29,.41,.56,.627]],.004,B,3)
        use('lamps_rear')
        pad(q(-1.665,0,1.539),(.013,.145,.016),D,.008,1)
        use('body')
def stitch():
    # Join collinear subdivisions at the belt, bonnet edge and sill.
    data=parts['body']
    verts={}
    for vs,m,_ in data:
        if m not in (P,B,K):continue
        for p in vs:
            if abs(p.y)>.57 and (p.z>.68 or abs(p.z-.219)<.0001):
                verts[tuple(round(k,6) for k in p)]=p
    points=list(verts.values())
    coords=np.asarray(points,dtype=np.float64)
    for i in range(len(data)-1,-1,-1):
        vs,m,sm=data[i]
        if m!=P or min(abs(v.y) for v in vs)<.55:continue
        new=[]
        for j,b in enumerate(vs):
            a=vs[j-1];v=b-a
            if abs(v.x)>.006 and (min(a.z,b.z)>.68 or abs(a.z-.219)+abs(b.z-.219)<1e-5):
                t=(coords[:,0]-a.x)/v.x
                ids=np.where((t>.00001)&(t<.99999)&(abs(coords[:,1]-a.y-v.y*t)<4e-7)&(abs(coords[:,2]-a.z-v.z*t)<4e-7))[0]
                new.extend(points[h] for h in sorted(ids,key=lambda h:t[h]))
            new.append(b)
        if len(new)>len(vs):
            data.pop(i)
            center=sum(vs,V())/len(vs)
            for j,b in enumerate(new):face([new[j-1],b,center],m)








