"""Hill town 800. Coordinates in metres, X forward, Z up, driver at negative Y."""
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
'paint':((.233,.476,.519),.37,.26),
'chrome':((.53,.57,.6),.79,.21),
'black_plastic':((.013,.017,.022),.14,.34),
'rubber':((.019,.022,.026),0,.67),
'glass':((.073,.137,.15),.32,.137),
'interior':((.116,.107,.096),0,.78),
'lamp_white':((.57,.665,.76),.48,.165),
'lamp_red':((.36,.002,.007),.18,.16),
'lamp_amber':((1,.245,.009),.13,.18),
'graphite':((.12,.139,.165),.64,.32),
'upholstery':((.225,.201,.167),0,.89),
'optics':((.53,.65,.73),.18,.16),
'recess':((.003,.004,.006),0,.62)}
P,C,B,R,G,I,W,D,A,M,U,L,K=palette.keys()
def detail(a,b,c):return [a,b,c][level]
def setup(n):
    global level, parts, pivots, mats, obj
    level=n
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts=defaultdict(list)
    pivots={'steering_wheel':q(.244,-.338,.846)}
    mats={}
    for name,(rgb,metallic,roughness) in palette.items():
        m=bpy.data.materials.new(name);m.use_nodes=True
        m.diffuse_color=(*rgb,1)
        p=m.node_tree.nodes.get('Principled BSDF')
        for k,v in [('Base Color',(*rgb,1)),('Metallic',metallic),('Roughness',roughness),('Coat Weight',.48 if name in [P,D,G,W] else .05),('Coat Roughness',.13)]:
            p.inputs[k].default_value=v
        if name==G:p.inputs['Alpha'].default_value=.385
        if name==L:p.inputs['Alpha'].default_value=.29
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
# Body control sections. Subdivision in parameter space, hard breaks at fold lines.
F,H=1.03,-1.15
front,rear=.689,-1.495
ends={1:1.485,-1:-1.522}
def h(x):return spline([(-1.53,.836),(-1.36,.847),(-.4,.831),(.55,.811),(.72,.806),(1.2,.758),(1.43,.72),(1.5,.697)],x)
def width(x):return spline([(-1.53,.653),(-1.44,.696),(-1.24,.71),(-.69,.706),(.12,.71),(.66,.706),(1.12,.71),(1.354,.702),(1.49,.647)],x)
def sy(x,z):
    u=h(x)-z
    return width(x)+spline([(.165,-.051),(.196,-.03),(.239,-.017),(.395,-.006),(.591,0),(.7,-.001)],z)+spline([(0,-.036),(.022,-.021),(.051,-.006),(.067,0),(.078,-.001),(.091,-.004),(.13,0),(.3,0)],u)
def edge(x):return sy(x,h(x))
def side(s,x,z,d=0):return q(x,s*(sy(x,z)+d),z)
def endx(a,t,z):
    return ends[a]+a*((.108 if a==1 else .081)-.012*((z-.535)/.36)**2)*(1-.255*t*t-.745*t**8)
def end(a,y,z,d=0):return q(endx(a,abs(y)/sy(ends[a],z),z)+a*d,y,z)
def crown(a,t):
    return (.034 if a==1 else .021)*(1-t*t)+(.009 if a==1 else .004)*exp(-((t-.77)/.13)**2)*(1-t**5)
def deck(a,x,s,t):
    b=front if a==1 else rear
    u=(x-b)/(ends[a]-b)
    z=h(x)+crown(a,t)
    off=mix(a*(.099 if a==1 else .054)*(1-t**3),endx(a,t,z)-ends[a],u)
    return q(x+off,s*t*edge(x),z)
def shell():
    global xs,cs,ts,us
    ts=[[0,.20,.4,.59,.711,.79,.812,.822,.828,.881,.925,.958,.978,1],[0,.39,.69,.82,.904,.952,1],[0,.77,1]][level]
    us=[[0,.038,.071,.128,.39,.69,.854,.916,.941,.973,1],[0,.069,.31,.695,.913,.952,1],[0,.1,.88,1]][level]
    # node below the A post, B post and C post
    cols=[]
    def straight(x):cols.append((x,.172,x,.222))
    straight(ends[-1]);straight(rear)
    for center in [H,F]:
        n=detail(18,10,6)
        cols.append((center-.311,.172,center-.336,.222))
        for j in range(n+1):
            t=pi-j*pi/n
            if center==H and j==n//2 and level==0:
                for dx in [-.006,-.003,.003,.006]:
                    cols.append((center+dx,.5799,center+dx,.618))
                continue
            cols.append((center+.294*cos(t),.286+.294*sin(t),center+.329*cos(t),.286+.332*sin(t)))
        cols.append((center+.311,.172,center+.336,.222))
        if center==H:
            for x in [[-.763,-.57,-.339,-.273,-.259,-.222,-.219,-.213,-.21,-.168,-.154,.058,.298,.499,.576,.61,.644,.647,.653,.656,front],[-.759,-.318,-.262,-.22,-.212,-.16,.28,.55,.615,.644,.656,front],[-.266,-.157,.57,front]][level]:straight(x)
    straight(ends[1])
    xs=[c[2] for c in cols]
    cs=[x for x in xs if rear<=x<=front]
    def profile(c):
        x0,z0,x,z=c
        arch=z0>.18 or x!=x0
        b=h(x)
        top=b-.102 if not level else b-.067
        zlist=[(x0,z0,.005 if arch else 0)]
        if level==0:
            zlist+=[(mix(x0,x,f),mix(z0,z,f),d if arch else 0) for f,d in [(.3,.01),(.76,.004),(.92,0)]]
        if level<2:
            for dh in ([-.0025,.0025,.006] if level==0 else [-.004,.004]):zlist.append((x,z+dh,0))
            for f in ([.36,.71] if not level else [.56]):zlist.append((x,mix(z,top,f),0))
        zlist.extend((x,b-u,0) for u in [[.094,.077,.067,.05,.007,0],[.067,.026,0],[.067,0]][level])
        return zlist
    for s in [-1,1]:
        rows=[]
        for c in cols:
            row=[]
            for j,(x,z,d) in enumerate(profile(c)):
                isgap=any(abs(x-m)<.0031 for m in (H,-.216,.65)) and j>=4
                if not level and z<h(x)-.000001 and (isgap or (4<=j<=5 and H<=x<=.65)):d-=.0032
                row.append(side(s,x,z,d))
            rows.append(row)
        def paint(i,j):
            x=(xs[i]+xs[i+1])*.5
            if level<2:
                lo=4 if not level else 1
                if j==lo and H<x<.65 or j>=lo and any(abs(x-m)<.0031 for m in (H,-.216,.65)):return K
            return P
        join(rows,paint,s*Y)
        for r,t in zip(rows,rows[1:]):
            p,r=r[0],t[0]
            a,b=[q(v.x,.492*s,v.z) for v in [p,r]]
            face([p,r,b,a],R if max(a.z,b.z)>.18 else B,-Z)
            aa,bb=[q(v.x,.492*s,.172) for v in [p,r]]
            face([a,b,bb,aa],K,s*Y)
            face([aa,bb,q(bb.x,0,.172),q(aa.x,0,.172)],B,-Z)
        for a in [-1,1]:
            ex=ends[a]
            xx=[x for x in xs if a*(x-(front if a>0 else rear))>=0]
            def bonnet(x,t):
                p=deck(a,x,s,t)
                if not level and .811<t<.823 and x not in (front,rear):p.z-=.002
                return p
            grid(xx,ts,bonnet,lambda i,j:K if not level and ts[j]==.812 else P,Z)
            erow=rows[0 if a<0 else -1]
            # The hatch shut line is part of the rear sheet, with a shallow return.
            cuts=list(range(len(erow)))
            if a<0 and not level:cuts[8:8]=[7.26,7.29]
            def fascia(j,t):
                if t==1 and j in (7.26,7.29):return erow[7]
                v=mix(erow[int(j)],erow[math.ceil(j)],j-int(j))
                if j==len(erow)-1:return bonnet(ex,t)
                dz=0
                if a<0 and not level:
                    wt=ease((t-.59)/.20)*ease((1-t)/.18)
                    scale=ease((.836-v.z)/.117)
                    if j in [7.26,7.29]:v.z=.48 if j==7.26 else .486
                    if (j in [7.26,7.29] and t<=.822) or (j>=7.26 and t in [.812,.822]):dz=.003
                    t-=.124*wt*scale*ease((v.z-.245)/.21)
                z=v.z+crown(a,t)*((v.z-.172)/(h(ex)-.172))**6
                return q(endx(a,t,z)+dz,v.y*t,z)
            def fm(i,j):
                if a<0 and not level and (cuts[i]==7.26 and ts[j]<=.812 or cuts[i]>=7.26 and ts[j]==.812):return K
                if a>0 and not level and i==len(erow)-2 and ts[j]<.822:return B
                return P
            grid(cuts,ts,fascia,fm,X*a)
            for i,(t,u) in enumerate(zip(ts,ts[1:])):
                p,r=fascia(0,t),fascia(0,u)
                c=q(ex,0,.172)
                if u==1:
                    d=q(ex,.492*s,.172)
                    face([p,r,d],B,-Z);face([d,c,p],B,-Z)
                else:face([c,p,r],B,-Z)
def post(x):
    # physical roof stations mapped to the belt-line cage
    u=(x-rear)/(front-rear)
    v=mix(-1.242,-.258,(x-rear)/(-.216-rear)) if x<-.216 else mix(-.258,.192,(x+.216)/(.689+.216))
    return q(v,.535+.03*sin(pi*u),1.336+.032*sin(pi*u)+.006*u)
def roof(x,t,s):
    p=post(x)
    return q(p.x+mix(-.056,.087,(x-rear)/(front-rear))*(1-t**3),s*t*p.y,p.z+.029*(1-t*t)+.002*sin(pi*t))
def screen(a,s,t,u):
    x=front if a==1 else rear
    p=mix(deck(a,x,s,t),roof(x,t,s),u)
    p.x+=a*.012*(1-t*t)*sin(pi*u)
    p.z+=.009*sin(pi*u);p.y+=s*.012*t*sin(pi*u)
    return p
def window(s,x,u):
    v=post(x)
    p=mix(q(x,edge(x),h(x)),v,u)
    p.z+=.009*sin(pi*u)
    p.y=s*(p.y+.012*sin(pi*u))
    return p
def greenhouse():
    for s in [-1,1]:
        for a in [-1,1]:
            for name in ['body','glass']:
                use(name)
                def mat(i,j):
                    u=(us[i]+us[i+1])/2;t=(ts[j]+ts[j+1])/2
                    m=P if t>.963 or u>.954 else B if t>.932 or u<.065 or u>.918 else G
                    if level==2:m=G if i==1 else B
                    if a<0 and not level and i==0 and .812<t<.978:m=K
                    return m if (m==G)==(name=='glass') else None
                grid(us,ts,lambda u,t:screen(a,s,t,u),mat,a*X+.42*Z)
        use('body')
        roof_panel(s)
        for name in ['body','glass']:
            use(name)
            def mat(i,j):
                x=(cs[i]+cs[i+1])/2;u=(us[j]+us[j+1])/2
                m=P
                if -1.18<x<.613 and .038<u<.944:
                    m=B
                    if -1.115<x<.578 and .069<u<.915 and not -.26<x<-.168:m=G
                    if -.246<x<-.192:m=P
                    if abs(x+.216)<.0032:m=K
                if not level and any(abs(x-y)<.0032 for y in (H,-.216,.65)):m=K
                if level==2:m=G if -1.12<x<.57 and j==1 and not -.266<x<-.157 else P
                return m if (m==G)==(name=='glass') else None
            grid(cs,us,lambda x,u:window(s,x,u),mat,s*Y)
        use('body')
        if level<2:
            tube([roof(x,.977,s)+.002*Z for x in cs[::detail(3,3,2)]+([cs[-1]] if (len(cs)-1)%3 else [])],.007,B,detail(5,3,3))
            tube([window(s,x,.041)+s*.002*Y for x in cs if -1.19<x<.63],.0065,B,detail(4,3,3))



def surround(fn,w,h,r,steps,k=2,n=1):
    contour=rect(w,h,r,k)
    pts=[]
    for i,p in enumerate(contour):
        b=contour[i-1]
        if abs(b[0]-p[0])>.045:
            for t in seq(n)[1:-1]:pts.append((mix(b[0],p[0],t),p[1]))
        pts.append(p)
    rows=[[fn(x*f,y*g,d) for x,y in pts] for f,g,d,m in steps]
    for i in range(len(rows)-1):join([rows[i+1],rows[i]],steps[i][3],None,True)
    f,g,d,m=steps[-1]
    if m:
        row=rows[-1]
        if n>=3:
            inner=[fn(.58*x*f,.58*y*g,d+.0005) for x,y in pts]
            join([inner,row],m,None,True)
            row=inner
        for i in range(len(row)):face([row[i-1],row[i],fn(0,0,d+.001)],m)
def socket(a,y,z):
    return lambda u,v,d:end(a,y+a*u,z+v,d)
def bumper(a):
    points=[(1.67,0),(1.668,.25),(1.661,.473),(1.652,.571),(1.638,.625),(1.608,.668),(1.566,.698),(1.517,.711),(1.464,.72),(1.375 if a==1 else 1.496,.72)]
    if a<0:points[-2]=(1.507,.72)
    else:points=[(x-.029*ease((x-1.51)/.16),y) for x,y in points]
    if level==1:points=[points[j] for j in [0,2,4,5,7,9]]
    if level==2:points=[points[j] for j in [0,3,6,9]]
    profile=[(.19,.072),(.231,.028),(.262,.017),(.294,.015),(.304,.006),(.322,.002),(.411,0),(.43,.002),(.444,.012),(.452,.024),(.454,.139)]
    if level:profile=[profile[j] for j in ([0,2,4,6,8,10] if level==1 else [0,6,10])]
    for s in [-1,1]:
        rows=[]
        for i,(x,y) in enumerate(points):
            t=ease((y-.56)/.161)
            if i==len(points)-1:t=1
            rows.append([q(a*(x-d*cos(t*pi/2)),s*(y-d*sin(t*pi/2)),z+t*.032*(1-ease((z-.21)/.15))) for z,d in profile])
        for j,row in enumerate(rows):
            x,y=points[j]
            row[-1]=q(a*(1.434+.034*(x-1.45)),s*y*.81,.454)
        join(rows[::a*s],B)
        for p,r in zip(rows,rows[1:]):
            face([p[0],r[0],r[-1]-Z*.23,p[-1]-Z*.23],B,-Z)
        face(rows[-1],B,-a*X,False)
        if not level:
            tube([row[3] for row in rows],.0045,K,4)
            tube([row[-2] for row in rows],.004,R,5)
def fascia():
    for a in [1,-1]:
        bumper(a)
        z=.357 if a==1 else .62
        fn=(lambda u,v,d:q(1.641+[0,.002,.006][level]-.032*u*u+d,u,.357+v)) if a>0 else socket(a,0,z)
        if level<2:
            if a<0:surround(fn,.297,.102,.032,[(1,1,-.006,P),(.952,.92,.022,P),(.89,.73,.014,K)],detail(3,1,1),4)
            surround(fn,.21,.061,.009,[(1,1,-.012 if a>0 else .003,B),(.996,.99,.024,M),(.969,.91,.026,D)],1,2)
            if not level:
                for y in [-.18,.18]:lathe(fn(y,0,.028),a*X,[(-.002,.005),(.002,.005)],6,C)
        else:surround(fn,.205,.059,.01,[(1,1,-.031,B),(.98,.97,.022,D)],1)
    if level<2:
        fn=socket(1,0,.588)
        surround(fn,.317,.096,.023,[(1,1,-.006,B),(.975,.936,.03,B),(.924,.79,.012,K)],2,4)
        for z in [.536,.57,.604,.638]:
            grid(seq(detail(6,3,1),-.296,.296),[0,1,2],lambda y,j:end(1,y,z+[.007,.002,-.006][j],[.015,.033,.03][j]),B,X)
        if not level:
            for y in seq(8,-.257,.257):
                grid([0,1],[0,1],lambda i,j:end(1,y+.007*i,.51+.149*j,.02),B,X)
            for s in [-1,1]:
                for z in [.233,.264]:
                    surround(lambda u,v,d:q(1.612+d+.34*(v+z-.231)-.041*(u+s*.235)**2,u+s*.235,z+v),.202,.013,.01,[(1,1,-.013,B),(.972,.79,.006,K)],2,3)
            surround(socket(-1,0,.745),.169,.025,.012,[(1,1,0,B),(.97,.93,.037,B),(.94,.81,.04,B)],2,2)
            lathe(end(-1,0,.795),-X,[(.001,.015),(.008,.014)],12,C)
        for s in [-1,1]:
            if not level:continue
            path=[(0,.485),(.22,.485),(.387,.485),(.422,.491),(.445,.511),(.448,.559),(.448,.675),(.451,.755),(.468,.803),(.502,.84)]
            for (y,z),(v,b) in zip(path,path[1:]):
                d=unit(q(0,b-z,y-v))*.0033
                face([end(-1,s*(u+k*d.y),w+k*d.z,.0035) for u,w,k in [(y,z,-1),(y,z,1),(v,b,1),(v,b,-1)]],K,-X)
    else:surround(socket(1,0,.588),.314,.09,.012,[(1,1,.026,B)],1)
def lamps():
    for s in [-1,1]:
        use('lamps_front')
        fn=socket(1,.439*s,.589)
        if level==0:
            surround(fn,.129,.093,.019,[(1,1,-.012,K),(.991,.981,.027,B),(.936,.899,.033,C),(.893,.85,.026,M),(.862,.79,.005,K)],3,4)
            p=fn(0,0,.013);a=unit(X+.17*s*Y)
            rings=[]
            for r,d in [(1,.017),(.855,.009),(.54,.002),(.23,-.001)]:
                rings.append([fn(r*.105*cos(t),r*.069*sin(t),d+.011+(.0015 if i%2 else 0)) for i,t in enumerate(seq(32,0,T)[:-1])])
            join(rings,lambda i,j:C if j%4!=1 else M,X,True,False)
            lathe(p,a,[(-.004,.025),(.006,.022),(.011,.015)],14,C)
            lathe(p,a,[(.011,.014),(.018,.009)],12,M)
            surround(fn,.114,.078,.011,[(1,1,.027,W),(.979,.958,.035,L)],3,6)
            for y in seq(14,-.10,.1):
                grid([-.001,.001],[-.07,.07],lambda u,v:fn(y+u,v,.037),W,X)
        elif level==1:surround(fn,.129,.093,.019,[(1,1,.006,B),(.96,.923,.036,C),(.89,.82,.038,W)],1,2)
        else:surround(fn,.129,.09,.014,[(1,1,.038,W)],1,2)
        fn=socket(1,s*.596,.589)
        surround(fn,.039,.091,.014,[(1,1,-.005,B),(.975,.965,.029,B),(.86,.90,.036,A)] if level<2 else [(1,1,.046,A)],detail(3,1,1),2)
        use('lamps_rear')
        fn=socket(-1,s*.536,.626)
        if level==2:surround(fn,.078,.155,.012,[(1,1,-.012,B),(.98,.98,.034,B)],1)
        if level<2:surround(fn,.076,.154,.023,[(1,1,-.007,B),(.974,.99,.031,K)],detail(3,1,1),3)
        for z,ht,m in [(.724,.045,A),(.634,.041,D),(.566,.023,W),(.519,.021,D)]:
            fn=socket(-1,s*.536,z)
            surround(fn,.068,ht,min(ht*.64,.012),[(1,1,.026,M),(.953,.911,.041,m)] if not level else [(1,1,.046,m)],detail(2,1,1),detail(3,2,1))
            if not level:
                for y in seq(7,-.056,.056):face([fn(y+u,v,.043) for u,v in [(-.001,-ht*.71),(.001,-ht*.71),(.001,ht*.71),(-.001,ht*.71)]],m,-X)
    use('body')

def wheels():
    for x in [F,H]:
        for s in [-1,1]:
            use('wheel_'+('f' if x==F else 'r')+('l' if s>0 else 'r'))
            p=q(x,.609*s,.26);pivots[obj]=p;axis=Y*s
            n=detail(32,16,12)
            tread=[(-.063,.154),(-.071,.185),(-.072,.219),(-.066,.244),(-.055,.256),(-.044,.26)]
            for d in [-.021,.021]:tread.extend([(d-.003,.26),(d,.254),(d+.003,.26)])
            tread.extend([(.044,.26),(.055,.256),(.066,.245),(.072,.22),(.073,.192),(.069,.168),(.063,.153)])
            if level==1:tread=[tread[i] for i in [0,3,5,12,14,16,18]]
            if not level:tread.extend([(-.063,.154)])
            if level==2:tread=[(-.059,.26),(.053,.26),(.072,.211),(.067,.157)]
            lathe(p,axis,tread,n,R,False)
            if not level:
                for t in seq(32,0,T)[:-1]:
                    for d in [-1,1]:
                        def treadcut(u,v):
                            ang=t+.029*u+.047*v*d
                            return p+axis*d*[.029,.054,.064][v]+(X*cos(ang)+Z*sin(ang))*[.26,.2567,.248][v]
                        grid([0,1],[0,1,2],treadcut,K,X*cos(t)+Z*sin(t))
                lathe(p,axis,[(.072,.178),(.074,.18),(.072,.182)],n,R,False)
            rim=[(-.065,.155),(.064,.158),(.073,.162),(.076,.158),(.075,.151),(.068,.148),(.041,.137)]
            if level==1:rim=[rim[i] for i in [0,2,4,6]]
            if level==2:rim=[(.065,.16),(.07,.14)]
            lathe(p,axis,rim,n,lambda i,j:M if i in [0,5] and level<2 else C,False)
            if level<2:
                lathe(p,axis,[(-.057,.143),(-.054,.143)],n,K)
                lathe(p,axis,[(.008,.109),(.018,.111)],detail(20,10,6),M)
                if not level:
                    wheel=obj
                    use('body')
                    pad(p+axis*.026-X*.093,(.024,.011,.042),B,.009,1)
                    use(wheel)
                for t in seq(8,0,T)[:-1]:
                    b=X*cos(t)+Z*sin(t);c=axis.cross(b)
                    def wheelpt(r,d,w):return p+axis*w+r*(b*cos(d)+c*sin(d))
                    if not level:
                        contour=[(.141,.393,.044),(.116,.393,.061),(.081,.393,.07),(.081,0,.07),(.081,-.393,.07),(.116,-.393,.061),(.141,-.393,.044),(.141,0,.044)]
                        row=[wheelpt(r,d*pi/8/.393,w) for r,d,w in contour]
                        rr=[row]
                        for r,w in [(1,.067),(.79,.055)]:
                            rr.append([p+axis*w+b*(.115+.017*r*cos(u))+c*.027*r*sin(u) for u in seq(8,pi/4,T+pi/4)[:-1]])
                        join(rr[::-1],C,None,True)
                    else:
                        grid([.066,.144],[-.244,.244],lambda r,d:wheelpt(r,d,.093-.31*r),C,axis)
            else:
                face([p+axis*.069+.144*(X*cos(t)+Z*sin(t)) for t in seq(n,0,T)[:-1]],C,axis)
            lathe(p,axis,[(.059,.085),(.072,.091),(.077,.086),(.082,.061),(.084,.049)] if not level else [(.062,.085),(.082,.076)],detail(24,12,6),B)
            if not level:
                lathe(p,axis,[(.083,.046),(.087,.042)],16,M)
                for t in seq(4,0,T)[:-1]:
                    o=p+.062*(X*cos(t)+Z*sin(t))
                    lathe(o,axis,[(.079,.009),(.088,.008)],6,C)
    use('body')
def trim():
    for s in [-1,1]:
        if level<2:
            for x in [-.1,-.965]:
                p=side(s,x,h(x)-.122,-.002)
                if level==1:
                    surround(lambda u,v,d:side(s,x-s*u,h(x)-.122+v,d),.079,.024,.018,[(1,1,-.012,K),(.96,.91,.009,B)],1)
                    continue
                oval(p,(.079,.009,.026),K,detail(12,8,6),detail(4,2,2),power=.56)
                oval(p+s*Y*.007+.008*Z,(.073,.006,.012),B,detail(12,6,6),detail(4,2,2),power=.53)
                if not level and x==-.1:lathe(p-.041*Z,Y*s,[(0,.01),(.006,.009)],8,C)
            for l,r in [(-.887,-.224),(-.21,.645),(.655,.748)]:
                def strip(x,j):return side(s,x,[.462,.466,.491,.501][j],[.001,.009,.01,.002][j])
                grid(seq(detail(6,3,1),l,r),range(4),strip,B,s*Y)
        p=window(s,.549,.13)
        tube([p,q(.525,s*.753,.909)],.021,B,detail(8,4,3))
        o=q(.514,s*.792,.932)
        oval(o,(.048,.088,.059),B,detail(14,8,6),detail(6,4,2),power=.49)
        if level<2:oval(o-.04*X,(.01,.079,.05),C,detail(12,6,6),detail(4,3,2),power=.56)
    if not level:
        for y in [.68,-.132]:
            def blade(t,u):return screen(1,1 if t>=0 else -1,abs(t),u)+.009*(Z+X)
            tube([blade(y,.03),blade(y-.18,.102),blade(y-.34,.123)],.008,B,5)
            tube([blade(y-.34+t,.125+.079*t) for t in seq(8,-.312,.312)],.009,B,5)
def coarse_inside():
    if level<2:
        pad(q(.555,0,.703),(.181,.656,.107),I,.061,1)
        for s in [-1,1]:
            tilt=.187;basis=(X*cos(tilt)+Z*sin(tilt),Y,Z*cos(tilt)-X*sin(tilt))
            pad(q(-.26,s*.331,.718),(.078,.217,.277),I,.065,2,basis)
            pad(q(-.332,s*.331,1.065),(.067,.128,.084),I,.056,1,basis)
        pad(q(-1.066,0,.69),(.092,.584,.225),I,.069,1)
    use('steering_wheel')
    p=pivots[obj];a=unit(-X+.39*Z);b=Y;c=a.cross(b)
    if level==2:tube([p+.169*(b*cos(t)+c*sin(t)) for t in seq(8,0,T)[:-1]],.021,B,3,True,a)
    if level<2:tube([p+.169*(b*cos(t)+c*sin(t)) for t in seq(detail(28,12,6),0,T)[:-1]],.016,B,detail(7,4,3),True,a)
    lathe(p,a,[(-.14,.033),(.019,.057)],detail(12,8,4),B)
    use('body')
def build(n):
    setup(n)
    for fn in [shell,greenhouse,trim,fascia,lamps,finishing,inside,wheels]:
        start=sum(len(v)-2 for f in parts.values() for v,_,_ in f)
        fn()
        print(fn.__name__,sum(len(v)-2 for f in parts.values() for v,_,_ in f)-start)
    obs=make_objects()
    counts={o.name:len(o.data.loop_triangles) for o in obs}
    print(n,counts,sum(counts.values()),flush=True)
    return obs



def dashboard():
    # Moulded dash with rolled upper crash pad, glove box and separate fascia.
    section=[(.783,.751),(.729,.806),(.624,.817),(.477,.811),(.425,.8),(.398,.778),(.393,.732),(.406,.715),(.411,.573),(.439,.535),(.602,.493),(.714,.5)]
    rows=[]
    for y in seq(10,-.658,.658):
        rows.append([q(x+.036*(y/.66)**4,y,z-.012*(y/.66)**4) for x,z in section])
    join(rows,lambda i,j:B if j in [5,6] else I)
    for row,s in zip([rows[0],rows[-1]],[-1,1]):face(row,I,s*Y)
    # Raised instrument binnacle
    def dash(y,z,x=.4,slope=0):
        return lambda u,v,d:q(x-d+v*slope,y-u,z+v)
    fn=dash(-.338,.841,.378,.16)
    surround(fn, .177,.094,.074,[(1,1,-.164,I),(1,.992,-.026,I),(.98,.957,.004,B),(.91,.847,.007,B),(.876,.803,-.027,K)],3)
    for y,r,theta in [(-.338,.066,2.45),(-.448,.034,.71),(-.229,.034,2.09)]:
        g=dash(y,.848,.398,.16)
        def dial(t,f,d):return g(r*f*cos(t),r*f*sin(t),d)
        rings=[[dial(t,f,d) for t in seq(24,0,T)[:-1]] for f,d in [(1.05,0),(1,.006),(.951,.005)]]
        join(rings[::-1],M,None,True)
        for i,p in enumerate(rings[-1]):face([rings[-1][i-1],p,g(0,0,.004)],B)
        big=r>.04
        for j,t in enumerate(seq(24 if big else 6,-.45,pi+.45)):
            thick=.025 if big else .049
            face([dial(t-thick,.908,.007),dial(t+thick,.908,.007),dial(t+thick,.748 if j%3==0 else .826,.007),dial(t-thick,.748 if j%3==0 else .826,.007)],D if j<3 and big else W,-X)
        face([dial(theta+.097,-.24,.009),dial(theta,.83,.009),dial(theta-.097,-.24,.009)],A,-X)
        lathe(g(0,0,.01),-X,[(0,.006),(.003,.005)],8,M)
        if big:
            for i in range(6):
                v=-.016+.0053*i
                face([g(v+u,b,.007) for u,b in [(0,-.032),(.004,-.032),(.004,-.023),(0,-.023)]],M)
    for y in [-.455,-.424,-.25,-.223]:
        surround(dash(y,.799,.39),.009,.004,.002,[(1,1,.001,A if y<-.3 else D)],1)
    # Independent vent blades and a radio/cassette deck
    for y in [-.568,-.055,.055,.566]:
        fn=dash(y,.753,.39+.018*(y/.57)**4)
        surround(fn,.051,.035,.009,[(1,1,-.016,B),(.976,.933,.009,B),(.88,.807,.004,K)],1)
        for z in seq(4,-.021,.021):
            grid([-.043,.043],[0,1],lambda u,j:fn(u,z+j*.004,.014-.004*j),I,-X)
        grid([-.014,.014],[0,.006],lambda u,v:fn(u,v,.014),M,-X)
    surround(dash(.324,.636,.408),.182,.068,.015,[(1,1,-.01,K),(.985,.944,.007,I)],2)
    surround(dash(.326,.676,.397),.046,.011,.005,[(1,1,-.008,B),(.97,.83,.007,B)],1)
    surround(dash(0,.615,.394),.129,.102,.023,[(1,1,-.052,I),(.968,.975,.016,B),(.91,.93,.013,K)],2)
    for y in [-.073,0,.073]:
        p=q(.379,y,.565)
        lathe(p,-X,[(-.008,.026),(.014,.026),(.017,.023)],12,I)
        tube([p-.018*X,p-.018*X+.016*Z+.005*Y],.002,W,4)
    for z,w,r,m in [(.672,.095,.022,B),(.673,.063,.006,K),(.625,.054,.013,G)]:
        surround(dash(0,z,.371),w,r,.004,[(1,1,-.009,m),(.983,.92,.002,m)],1)
    for y in [-.085,.085]:lathe(q(.376,y,.625),-X,[(0,.018),(.021,.015)],10,M)
    for y in seq(5,-.05,.05):
        face([q(.367,y+u,.623+z) for u,z in [(-.005,-.002),(.006,-.002),(.006,.003),(-.005,.003)]],W,-X)
    # Footwell and controls
    pad(q(.637,0,.411),(.074,.634,.21),B,.035,1)
    for y in [-.223,-.326,-.459]:
        tube([q(.53,y,.461),q(.496,y,.335)],.009,B,5)
        pad(q(.492,y,.327),(.016,.032,.037),R,.009,1)
    pad(q(.044,0,.316),(.423,.082,.078),I,.061,1)
    lathe(q(.105,0,.389),Z,[(0,.072),(.025,.061),(.035,.06),(.066,.026)],10,B)
    tube([q(.105,0,.44),q(.067,0,.629)],.01,M,6)
    oval(q(.067,0,.625),(.032,.03,.038),B,10,5)
    tube([q(-.301,0,.364),q(-.108,0,.427)],.018,B,7)
    pad(q(.284,0,1.268),(.019,.104,.041),B,.016,1)
    pad(q(.266,0,1.268),(.004,.095,.035),M,.003,1)
    tube([q(.284,0,1.268),q(.285,0,1.362)],.011,B,6)
    for s in [-1,1]:
        tube([q(.304,-.338,.81),q(.292,-.338+s*.146,.84)],.01,B,6)
        tube([q(.292,-.338+s*.109,.833),q(.292,-.338+s*.152,.84)],.014,B,7)
    use('steering_wheel')
    p=pivots[obj];a=unit(-X+.39*Z);b=Y;c=a.cross(b)
    tube([p+.169*(b*cos(t)+c*sin(t)) for t in seq(32,0,T)[:-1]],.015,B,7,True,a)
    lathe(p,a,[(-.204,.04),(-.061,.046),(-.029,.052),(.012,.045)],14,B)
    pad(p+.007*a,(.087,.042,.027),B,.023,2,(b,c,a))
    pad(p+.031*a,(.058,.028,.006),I,.005,1,(b,c,a))
    for s in [-1,1]:
        pad(p+s*.112*b+.006*c,(.063,.023,.013),B,.011,2,(b,c,a))
    use('body')
def inside():
    if level:return coarse_inside()
    dashboard()
    pad(q(-.103,0,.23),(.717,.64,.047),B,.03,1)
    pad(q(-1.296,0,.76),(.218,.641,.032),I,.023,1)
    pad(q(-1.28,0,.488),(.204,.48,.25),B,.034,1)
    pad(q(-.87,0,.406),(.219,.485,.103),I,.075,1)
    tilt=.196
    b=X*cos(tilt)+Z*sin(tilt);v=Z*cos(tilt)-X*sin(tilt)
    basis=(b,Y,v)
    pad(q(-1.072,0,.684),(.08,.484,.239),I,.07,2,basis)
    for s in [-1,1]:
        y=.324*s
        pad(q(-1.006,y*.87,.705),(.029,.186,.169),U,.026,1,basis)
        pad(q(-.032,y,.361),(.171,.182,.096),B,.035,1)
        pad(q(-.018,y,.448),(.226,.23,.077),I,.069,2)
        pad(q(-.008,y,.51),(.187,.164,.026),U,.025,1)
        p=q(-.256,y,.708)
        pad(p,(.074,.227,.262),I,.068,2,basis)
        pad(p+b*.058,(.035,.163,.223),U,.033,2,basis)
        for t in [-1,1]:
            pad(p+b*.049+Y*t*.187,(.06,.045,.226),I,.044,1,basis)
            lathe(p+Y*t*.062,v,[(.252,.008),(.351,.008)],6,M)
        pad(p+v*.369,(.07,.137,.082),I,.067,2,basis)
        for j in range(4):
            grid([-.141,.141],[0,.003],lambda u,z:p+.094*b+u*Y+v*(z-.13+j*.076),I,X)
        # Door cards, armrests, window cranks and release levers
        for x,w in [(.162,.37),(-.525,.307)]:
            pad(q(x,.639*s,.612), (w,.025,.199),I,.029,1)
            pad(q(x,.616*s,.64),(w*.89,.012,.11),U,.011,1)
            pad(q(x,.592*s,.557),(.165,.039,.028),I,.024,1)
            pad(q(x+.1,.599*s,.702),(.067,.011,.023),B,.01,1)
            pad(q(x+.1,.587*s,.707),(.05,.007,.009),M,.006,1)
            p=q(x+.212,.595*s,.608)
            tube([p+Y*.026*s,p,p-X*.047-Z*.034],.01,B,5)
            lathe(p-X*.047-Z*.034,-s*Y,[(-.008,.016),(.019,.016)],8,B)
        for lo,hi in [(rear,-1.139),(-.261,-.168),(.575,front)]:
            grid([lo,hi],us,lambda x,u:window(s,x,u)-.012*s*Y,I,-s*Y)
        grid(seq(10,rear,front),seq(4),lambda x,t:roof(x,t,s)-.015*Z,U,-Z)



def roof_panel(s):
    if level:
        grid(cs,ts,lambda x,t:roof(x,t,s),P,Z)
        return
    # Distribute more of the roof triangles along the perimeter than at the crown.
    fine=[roof(x,1,s) for x in cs]
    stations=sorted(set(cs[::4]+[cs[-1],-.219]))
    grid(stations,ts[:-1],lambda x,t:roof(x,t,s),P,Z)
    for x1,x2 in zip(stations,stations[1:]):
        a,b=[roof(x,.978,s) for x in [x1,x2]]
        row=fine[cs.index(x1):cs.index(x2)+1]
        mid=len(row)//2
        for j in range(1,len(row)):face([a if j<=mid else b,row[j-1],row[j]],P,Z)
        face([a,b,row[mid]],P,Z)
def finishing():
    for s in [-1,1]:
        if level<2:
            # edge of tailgate, quarter light divider, door shuts through the rails
            grid(us,[.97,.982],lambda u,t:screen(-1,s,t,u)-.003*X,K,-X)
            
            
            for x in ([H,.65] if level else []):
                grid([x-.003,x+.003],us,lambda x,u:window(s,x,u)+s*.0023*Y,K,Y*s)
            # a small fixed side pane with a vertical seal
            if level==0:grid([-.901,-.877],us[2:-2],lambda x,u:window(s,x,u)+s*.004*Y,B,s*Y)
            if not level:
                # C-pillar extractor with inset slots
                def vent(u,v,d):return window(s,-1.338-u*s+.27*v,.38+v)+s*d*Y
                surround(vent,.053,.136,.023,[(1,1,-.004,B),(.969,.96,.009,B),(.88,.9,.012,M)],2)
                for v in seq(4,-.09,.09):
                    grid([-.038,.038],[0,.022],lambda u,z:vent(u,v+z,.014),K,s*Y)
                for a in [-1,1]:
                    for u in [.053,.933]:
                        tube([screen(a,s,t,u)+.002*a*X for t in ts if t<=.93],.0065,R,5)
                    tube([screen(a,s,.94,u)+.003*a*X for u in us[1:-2]],.0065,R,5)
                # mud flaps and frame rails
                for x in [F,H]:
                    pad(q(x-.317,.602*s,.194),(.009,.079,.081),R,.008,1)
                pad(q(-.04,s*.449,.17),(.971,.042,.025),B,.018,1)
                # side repeater
                use('lamps_front')
                surround(lambda u,v,d:side(s,.807-u*s,.638+v,d-.0005),.035,.016,.014,[(1,1,-.004,B),(.962,.92,.006,B),(.849,.8,.011,A)],2)
                use('body')
            if level==1:
                for x in [F,H]:
                    pad(q(x-.317,.602*s,.194),(.009,.079,.081),R,.008,1)
                grid([-.91,-.885],us[1:-1],lambda x,u:window(s,x,u)+s*.009*Y,B,s*Y)
                grid([-1.395,-1.28],[.24,.50],lambda x,u:window(s,x+.23*(u-.38),u)+s*.009*Y,B,s*Y)
                tube([screen(1,s,t,.918)+.005*X for t in ts],.011,R,4)
                use('lamps_front')
                oval(side(s,.807,.638,.004),(.034,.006,.015),A,8,2)
                use('body')
                for y in [.68,-.132]:
                    tube([screen(1,1 if t>=0 else -1,abs(t),.125+.044*t)+.009*(Z+X) for t in seq(4,y-.65,y-.028)],.011,B,3)
        if level==2:
            for x,w in [(.21,.429),(-.544,.32)]:
                grid(seq(3,x-w,x+w),[.46,.5],lambda x,z:side(s,x,z,.007),B,Y*s)
            for x in [-.1,-.965]:
                face([side(s,x+d,h(x)-e,.008) for d,e in [(-.072,.143),(.072,.143),(.072,.1),(-.072,.1)]],K,Y*s)
    if level==1:
        lathe(q(-1.461,.33,.144),-X,[(-.06,.03),(.18,.03)],8,M)
        pad(q(-1.257,.33,.157),(.199,.096,.047),M,.04,1)
        for s in [-1,1]:
            for z in [.237,.268]:
                grid(seq(3,.035,.437),[-.012,.012],lambda y,v:q(1.624+.34*(v+z-.231)-.041*y*y,y*s,z+v),K,X)
        pad(q(.465,-.338,.811),(.084,.171,.087),B,.059,1)
        use('steering_wheel')
        tube([pivots[obj]-Y*.164,pivots[obj]+Y*.164],.022,B,5)
        use('body')
    if level==0:
        # underbody pan, exhaust run, silencer and tip
        pad(q(1.045,0,.172),(.337,.394,.041),B,.03,1)
        tube([q(.961,0,.154),q(.583,.038,.154),q(-.666,.038,.154),q(-1.1,.32,.154),q(-1.32,.325,.152)],.019,M,8)
        pad(q(-1.257,.33,.157),(.199,.096,.047),M,.04,1)
        p=q(-1.461,.33,.144)
        lathe(p,-X,[(-.042,.029),(.184,.03),(.186,.026),(.136,.025)],14,M,False)
        lathe(p,-X,[(.13,.025),(.14,.025)],12,K)
        # rear washer arm
        tube([screen(-1,1,t,.116)-.013*X for t in seq(7,.04,.72)],.009,B,5)
        tube([screen(-1,1,0,.024)-.011*X,screen(-1,1,.35,.115)-.017*X],.01,B,6)






