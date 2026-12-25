"""Ridge. Coordinates in metres, X forward, Z up, driver at negative Y."""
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
def ease(t):t=sat(t);return t*t*(3-2*t)
def unit(v): return V(v).normalized()
def q(a,b,c):return V((a,b,c))
palette={
'paint':((.74,.72,.66),.48,.235),
'chrome':((.53,.57,.6),.79,.21),
'black_plastic':((.018,.023,.03),.11,.435),
'rubber':((.019,.022,.026),0,.67),
'glass':((.038,.084,.115),.32,.137),
'interior':((.185,.139,.102),0,.78),
'lamp_white':((.57,.665,.76),.48,.165),
'lamp_red':((.36,.002,.007),.18,.16),
'lamp_amber':((1,.245,.009),.13,.18),
'graphite':((.098,.113,.128),.64,.32),
'recess':((.003,.004,.006),0,.62)}
P,C,B,R,G,I,W,D,A,M,K=palette.keys()
def detail(a,b,c):return [a,b,c][level]
def setup(n):
    global level, parts, pivots, mats, obj
    level=n
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts=defaultdict(list)
    pivots={'steering_wheel':q(.341,-.415,1.191)}
    mats={}
    for name,(rgb,metallic,roughness) in palette.items():
        m=bpy.data.materials.new(name);m.use_nodes=True
        m.diffuse_color=(*rgb,1)
        p=m.node_tree.nodes.get('Principled BSDF')
        for k,v in [('Base Color',(*rgb,1)),('Metallic',metallic),('Roughness',roughness),('Coat Weight',.48 if name in [P,D,G,W] else .05),('Coat Roughness',.13)]:
            p.inputs[k].default_value=v
        if name==G:p.inputs['Alpha'].default_value=.395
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
                p=p.copy()
                if abs(p.x)>2.04:
                    limit=detail(2.25179,2.25131,2.257) if p.x>0 else detail(2.24265,2.24514,2.21257)
                    p.x=math.copysign(2.04+.19*(abs(p.x)-2.04)/(limit-2.04),p.x)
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


# The shell is lofted on a subdivided section cage. Vertical feature pairs
# constrain the swages and the recesses are part of the same grid.
E=2.042
F=.89
L=1.355
S=.324
H=1.17
def wide(x):return .86-.057*ease((abs(x)-1.767)/.333)+.006*exp(-((abs(x)-L)/.43)**2)
def belt(x):return H+.029*ease((-x-.17)/1.81)-.064*ease((x-1.245)/.93)
def cut(x):
    a=abs(abs(x)-L)
    if a>=.43999:return S
    if a>.42799:return mix(.407,S,(a-.428)/.012)
    return .407+.415*sqrt(max(0,1-(a/.428)**2))
def section(x):
    l=cut(x);h=belt(x);w=wide(x)
    c=max(l+.045,.622)
    return [(w+dw,z) for z,dw in [
        (l,-.035 if l==S else -.005),(mix(l,c,.16),-.006),(mix(l,c,.59),.002),
        (c-.014,.003),(c,-.01),(c+.029,-.012),(.946,-.005),
        (h-.127,.001),(h-.093,.001),(h-.081,-.003),(h-.049,-.007),(h-.015,-.021),(h,-.037)]]
def sy(x,z):
    p=section(x)
    for (a,l),(b,h) in zip(p,p[1:]):
        if h>=z:return mix(a,b,sat((z-l)/(h-l)))
    return p[-1][0]
def side(s,x,z,d=0):return q(x,s*(sy(x,z)+d),z)
def endx(a,t,z):
    f=1-.22*t*t-.78*t**8
    return a*(E+f*(.188-.028*(1-ease((z-S)/.068))-(.053 if a>0 else .058)*ease((z-.59)/.088)-(.023 if a>0 else .0)*ease((z-.991)/.174)))
def crown(x,t):
    return (.048+.017*ease((x-F)/1.1))*(1-t*t)+.022*exp(-((t-.756)/.127)**2)*(1-t**6)
def hood(x,t,s):
    u=(x-F)/(E-F)
    z=belt(x)+crown(x,t)
    d=mix(.142*(1-t**3),endx(1,t,z)-E,u)
    return q(x+d,s*t*(wide(x)-.037),z)
def end(a,y,z,d=0):
    return q(endx(a,abs(y)/sy(a*E,z),z)+a*d,y,z)
def cab(x,u,s):
    f=ease((x-.045)/.845)
    return q(x+u*(.076*ease((-x-1.18)/.862)-.449*f-.025*(1-f)),
             s*(wide(x)-.037-.096*u+.018*sin(pi*u)+.021*ease((-x-1.56)/.48)*u),
             mix(belt(x),1.837+.027*sin(pi*(x+E)/(E+F)),u))
def roof(x,t,s):
    p=cab(x,1,s)
    return p+q(mix(-.102,.13,(x+E)/(E+F))*(1-t**3),p.y*(t-1),.046*(1-t*t))
def screen(a,t,u,s):
    x=F if a==1 else -E
    low=hood(F,t,s) if a==1 else end(-1,s*t*(wide(-E)-.037),belt(-E))
    return mix(low,roof(x,t,s),u)+q(a*.025*(1-t*t)*sin(pi*u),s*.018*t*sin(pi*u),0)
def shell():
    global xs,ts,rs,doors
    doors=[-1.144,-.113,.819]
    ts=[[0,.175,.338,.424,.556,.695,.798,.808,.818,.925,.977,1],[0,.41,.687,.816,.951,1],[0,.58,.86,1]][level]
    rs=[[0,1,2,3,4,5,6,8,9,11,12],[0,2,4,5,6,11,12],[0,4,12]][level]
    xs=[-E,-1.974,-1.879,-.764,-.53,-.35,.151,.404,.657,F,1.887,1.967,E]
    if level:xs=[-E,-1.921,-.64,.352,F,1.921,E]
    if level==2:xs=[-E,F,E]
    for x in doors:
        xs.extend([x+v for v in detail([-.009,-.003,.003,.009],[-.005,.005],[0])])
    for a in [-L,L]:
        xs.extend([a+d for d in [-.44,-.428,.428,.44]])
        xs.extend([a+.428*cos(t) for t in seq(detail(18,10,6),0,pi)[1:-1]])
    xs=sorted(set(round(x,7) for x in xs))
    def gap(x):return min(abs(x-v) for v in doors)<.0031 and not level
    for s in [-1,1]:
        def lower(x,r):
            w,z=section(x)[r]
            return q(x,s*(w-(.007 if gap(x) and r else 0)),z)
        def color(i,j):
            x=(xs[i]+xs[i+1])/2;r=rs[j]
            if level<2 and any(abs(x-d)<.0031 for d in doors):return K
            if r<4:return M if r>0 or level else B
            if r==4 and level<2:return B
            return P
        grid(xs,rs,lower,color,s*Y)
        for x,y in zip(xs,xs[1:]):
            l,h=lower(x,0),lower(y,0);a=q(x,s*.552,l.z);b=q(y,s*.552,h.z)
            face([l,h,b,a],K if max(l.z,h.z)>S+.001 else B,-Z)
            if max(l.z,h.z)>S+.001:face([a,b,q(y,s*.552,S),q(x,s*.552,S)],K,Y*s)
            face([q(x,s*.552,S),q(y,s*.552,S),q(y,0,S),q(x,0,S)],B,-Z)
        for a in [-1,1]:
            def cap(r,t):
                w,z=section(a*E)[r]
                if a>0:z+=crown(E,t)*sat((z-.948)/(belt(E)-.948))**2
                p=q(endx(a,t,z),s*w*t,z)
                if a<0 and not level:
                    if t<.424 and .65<z<.97:p.x+=.022
                    if .80<t<.81 and z>.645:p.x+=.007*sat((1.199-z)/.03)
                return p
            def ends(i,j):
                if a<0 and not level and .797<ts[j]<.818 and rs[i]>=5:return K
                if rs[i]<4:return B if rs[i]==0 and not level else M
                if rs[i]==4 and level<2:return K
                return P
            if not level and a==1:
                # Fold back the bonnet lip between the two lengthwise shuts.
                # The inserted row collapses into the corner outside each shut.
                grid(rs[:-1],ts,cap,ends,a*X)
                def hem(k,t):
                    p,h=cap(11,t),cap(12,t)
                    if k==0:return p
                    if k==2:return h
                    if t>.81:return p
                    return mix(p,h,.37)-.003*X
                grid([0,1,2],ts,hem,lambda i,j:K if i==0 else P,X)
            else:grid(rs,ts,cap,ends,a*X)
            for i,(l,h) in enumerate(zip(ts,ts[1:])):
                face([q(a*E,0,S),cap(0,l),cap(0,h)]+([q(a*E,.552*s,S)] if h==1 else []),B,-Z)
        hx=[x for x in xs if x>=F]
        def top(x,t):
            p=hood(x,t,s)
            if not level and abs(t-.808)<.001:p.z-=.006*min(1,(E-x)*40,(x-F)*40)
            return p
        grid(hx,ts,top,lambda i,j:K if not level and .797<ts[j]<.817 else P,Z)
        cx=[x for x in xs if x<=F]
        def window(x,u):
            p=cab(x,u,s)
            if gap(x):p.y-=s*.007*(1-ease(u/.958))
            return p
        us=detail([0,.087,.209,.43,.725,.923,1],[0,.084,.48,.89,1],[0,.096,.891,1])
        # Glazed apertures use a rounded inset ring with control points on
        # the subdivided perimeter, so their edges meet the metal exactly.
        edges=[-E]+doors+[F]
        for i,(l,h) in enumerate(zip(edges,edges[1:])):
            e=detail(.009,.005,0)
            lo=l+(e if i else 0);hi=h-(e if i<3 else 0)
            axis=[x for x in cx if lo-1e-6<=x<=hi+1e-6]
            if i<3:
                aperture(axis,us,window,s*Y,
                    [(.199,.073,.142,.12),(.079,.072,.083,.115),(.063,.088,.083,.115)][i])
            else:grid(axis,us,window,P,s*Y)
            if e and i<3:
                axis=[x for x in cx if abs(x-h)<=e+.0001]
                grid(axis,us,window,lambda i,j:K if (i==1 or level) else P,s*Y)
        grid(cx,ts,lambda x,t:roof(x,t,s),P,Z)
    for a in [-1,1]:
        def windshield(t,u):
            p=screen(a,abs(t),u,1 if t>=0 else -1)
            
            return p
        aperture([-t for t in ts[1:][::-1]]+ts,us,windshield,a*X+Z*(.62 if a>0 else .12),
                 (.064,.064,.077,.086) if a>0 else (.201,.201,.071,.133),True)
def aperture(xv,uv,fn,no,margin,wind=False):
    l,r=xv[0],xv[-1];a,b,c,d=margin
    if level==2:
        # Sparse centre panel
        def pane(x,u):
            return fn(mix(l+a,r-b,x),mix(c,1-d,u))-.008*no
        k=2 if wind else 1
        for v in [0,1]:
            xx=seq(k)
            for j in range(k):
                wall=[fn(x,v) for x in xv if l+(r-l)*j/k-1e-6<=x<=l+(r-l)*(j+1)/k+1e-6]
                for i,(p,o) in enumerate(zip(wall,wall[1:])):face([p,o,pane(xx[j+int(i>=len(wall)//2)],v)],B,no)
                face([wall[len(wall)//2],pane(xx[j+1],v),pane(xx[j],v)],B,no)
            sidewall=[fn([l,r][v],u) for u in uv]
            for p,o in zip(sidewall,sidewall[1:]):face([p,o,pane(v,0)],B,no)
            face([sidewall[-1],pane(v,1),pane(v,0)],B,no)
        use('glass');grid(seq(k),[0,1],pane,G,no);use('body');return
    # Four rounded corners, each subtended by one outer vertex.
    radx,rady=(.072,.088) if wind else (.049,.081)
    if r-l<.8:radx=.046
    ring=[];outline=[];middle=[]
    def pt(x,u,v,w):
        ring.append((x,u));outline.append(fn(v,w));middle.append(fn(mix(v,x,.41),mix(w,u,.41)))
    for i,(xx,uu) in enumerate([(r,1),(l,1),(l,0),(r,0)]):
        x0=l+a+radx if xx==l else r-b-radx
        u0=c+rady if not uu else 1-d-rady
        for t in seq(detail(4,1,1),i*pi/2,(i+1)*pi/2):pt(x0+radx*cos(t),u0+rady*sin(t),xx,uu)
        if i%2==0:
            for x in (xv[::-1] if i==0 else xv)[1:-1]:
                pt(mix(l+a+radx,r-b-radx,(x-l)/(r-l)),1-d if uu else c,x,uu)
        else:
            for u in (uv[::-1] if i==1 else uv)[1:-1]:pt(l+a if xx==l else r-b,mix(c+rady,1-d-rady,u),xx,u)
    rows=[outline,middle] if not level and wind and a>.18 else [outline]
    for e,dep in detail([(0,0),(.008,.009),(.023,.012)],[(0,.004),(.026,.014)],[]):
        rows.append([fn(mix(x,(l+a+r-b)*.5,e*2/(r-l-a-b)),mix(u,(1+c-d)*.5,e*2)) - dep*no for x,u in ring])
    join(rows,lambda i,j:P if i<len(rows)-3 else B,no,True)
    use('glass')
    # Interpolate across the curved pane with interior rings.
    q0=(l+a+r-b)/2;u0=(1+c-d)/2
    rr=[rows[-1]]
    for f in (detail([.55],[.5],[]) if wind else detail([],[],[])):
        rr.append([fn(mix(q0,x,f),mix(u0,u,f))-.012*no for x,u in ring])
    join(rr,G,no,True)
    center=fn(q0,u0)-.012*no
    for j,p in enumerate(rr[-1]):face([rr[-1][j-1],p,center],G,no)
    use('body')


def block(p,d,m,basis=(X,Y,Z)):
    b,c,a=[i*j for i,j in zip(basis,d)]
    for _ in range(3):
        for s in [-1,1]:face([p+s*a+x*b+y*c for x,y in [(1,1),(1,-1),(-1,-1),(-1,1)]],m,s*a,False)
        b,c,a=a,b,c
def trim():
    for s in [-1,1]:
        for v in [-L,L]:
            n=detail(18,10,6)
            profile=detail([(-.003,.803),(-.004,.887),(.007,.904),(.034,.91),(.073,.897),(.087,.868),(.09,.837)],
                           [(-.004,.818),(.012,.91),(.085,.887),(.09,.834)],[(-.004,.851),(.042,.91),(.092,.843)])
            def arch(i,j):
                t=pi*sat(i/n);r,y=profile[j]
                x=v+(.428+r+(.012 if i<0 or i>n else 0))*cos(t)
                z=.407+(.415+r)*sin(t) if 0<=i<=n else S+.001
                return q(x,s*(y-.029*ease((abs(x)-1.716)/.19)),z)
            rows=[[arch(i,j) for j in range(len(profile))] for i in range(-1,n+2)]
            join(rows[::s],lambda i,j:B if not j and level<2 else M,None)
            for row in (rows[0],rows[-1]):face(row,B,-Z)
            if not level:
                pad(q(v-.471,.778*s,.298),(.014,.112,.092),B,.011,1)
        if level!=2:
            pad(q(0,.833*s,.305),(.887,.075,.034),B,.032,1)
            tube([q(x,s*w,.307) for x,w in [(-.88,.83),(-.823,.883),(-.752,.891),(.752,.891),(.823,.883),(.88,.83)]],.017,C,detail(8,4,3))
            if not level:
                for x in [-.51,.441]:
                    pad(q(x,.87*s,.341),(.28,.035,.006),M,.005,1)
                    for j in range(7):block(q(x+.07*(j-3),.869*s,.348),(.014,.03,.002),B)
                for l,h in [(-.826,-.127),(-.1,.81)]:
                    grid(seq(6,l,h),[0,1,2],lambda x,i:side(s,x,.511+[0,.013,.024][i],[.009,.012,.007][i]),lambda i,j:B if not i else C,s*Y)
            for x in [-.971,.043]:
                p=side(s,x,1.072,.002)
                oval(p,(.1,.013,.04),B,detail(12,6,4),detail(4,2,2),power=.76)
                tube([p+q(u,s*y,.006) for u,y in [(-.104,-.006),(-.083,.021),(-.046,.03),(.063,.03),(.091,.017),(.099,-.004)]],.016,C,detail(8,4,3))
            if not level:
                oval(side(s,1.078,1.0,.004),(.056,.012,.017),A,12,4)
        p=q(.684,s*.951,1.324)
        tube([q(.731,.838*s,1.248),p-.046*Z],.039,B,detail(9,5,3))
        oval(p,(.089,.123,.09),B,detail(14,8,5),detail(6,4,3),power=.6)
        if level<2:
            oval(p+.025*X+.013*Z,(.084,.127,.084),P,detail(16,8,5),detail(6,3,2),power=.62)
            oval(p-.085*X,(.013,.109,.078),C,detail(14,8,5),detail(4,2,2),power=.56)
        path=[(-1.854,1.84),(-1.732,1.935),(-1.61,1.952),(-.69,1.956),(.146,1.945),(.294,1.842)]
        if level==2:path=[path[i] for i in [0,1,3,4,5]]
        tube([q(x,s*.63,z) for x,z in path],.024,C,detail(10,6,3),ref=Y)
        if level!=2:
            for x in [-1.76,-.735,.211]:
                oval(q(x,s*.63,1.893),(.136,.046,.073),B,detail(10,6,4),detail(4,3,2),power=.63)
    if level==0:
        # Quarter-panel fuel filler and plain locking flap
        def fuel(r,t,h):
            return side(1,-1.584+.091*r*cos(t),1.028+.084*r*sin(t),h)
        grid(seq(20,0,T),[0,1,2],lambda t,k:fuel([1,.963,.906][k],t,[.001,.003,.002][k]),K,Y)
        for s in [-1,1]:
            for x in [-.76,.757]:
                block(q(x,.777*s,.286),(.035,.098,.024),B)
    if level!=2:
        for y in [-.39,-.195,0,.195,.39]:
            grid(seq(detail(11,5,1),-1.85,.09),[-1,0,1],lambda x,t:roof(x,abs(y+.024*t),1 if y+.024*t>0 else -1)+Z*(.012*(1-t*t)-.002),P,Z)
        for y in [.76,-.055]:
            def blade(t,u):return screen(1,abs(t),u,1 if t>0 else -1)+.009*(X+Z)
            tube([blade(y,.047),blade(y-.16,.123),blade(y-.32,.136)],.011,B,5)
            tube([blade(y-.32+t,.141-.043*t) for t in seq(detail(8,4,2),-.326,.326)],.011,B,5)
        tube([screen(-1,t,.172+.061*t,1)-.012*X for t in seq(6,0,.661)],.014,B,5)
        tube([screen(-1,.06,.044,1)-.015*X,screen(-1,.37,.195,1)-.019*X],.015,B,5)
    # Bonnet ram air inlet
    def scoop(u,v):
        return hood(mix(1.086,1.735,u),v*.398,1)+Z*((.087*u**.86+.003)*(1-v**6)+.0003)
    vs=seq(detail(14,8,4),-1,1)
    grid(seq(detail(6,3,1)),vs,scoop,P,Z)
    grid(vs,[0,.77,1],lambda v,k:mix(hood(1.735,v*.398,1),scoop(1,v),k),lambda i,j:K if j==0 else P,X)
    if level==0:
        tube([scoop(1,v)+Z*.001 for v in vs],.006,P,5,ref=Z)
    if level<2:
        for k in [.32,.61]:tube([mix(hood(1.735,v*.398,1),scoop(1,v),k)+.004*X for v in vs[1:-1]],.005,M,4)
def wheels():
    for a in [-1,1]:
        for s in [-1,1]:
            use('wheel_'+('f' if a>0 else 'r')+('l' if s>0 else 'r'))
            p=q(L*a,.762*s,.37);pivots[obj]=p;ax=s*Y
            n=detail(32,16,12)
            profile=detail([(-.096,.203),(-.117,.255),(-.12,.31),(-.107,.35),(-.09,.366),(-.059,.37),(-.005,.37),(0,.36),(.005,.37),(.059,.37),(.09,.366),(.107,.35),(.12,.31),(.117,.251),(.109,.214),(.087,.2)],
                           [(-.098,.218),(-.115,.322),(-.075,.37),(.075,.37),(.118,.328),(.113,.21)],
                           [(-.088,.37),(.081,.37),(.117,.294),(.108,.204)])
            lathe(p,ax,profile,n,R)
            if not level:
                for t in seq(32,.023,T+.023)[:-1]:
                    for h in [-1,1]:
                        def tread(u,v):
                            ang=t+.061*u+.074*v*h
                            return p+ax*h*(.028+.084*v)+(X*cos(ang)+Z*sin(ang))*[.37,.37,.337][round(v*2)]
                        grid([0,1],[0,.5,1],tread,K,X*cos(t)+Z*sin(t))
                lathe(p,ax,[(.119,.269),(.122,.275),(.12,.28)],24,R,False)
            if level<2:
                lathe(p,ax,detail([(.092,.198),(.11,.218),(.119,.214),(.119,.197),(.11,.188),(.064,.183)],[(.101,.215),(.118,.188),(.078,.176)],[]),n,lambda i,j:C if i<3 else M,False)
                lathe(p,ax,[(.088,.196),(.089,.19)],n,K)
                lathe(p,ax,[(.09,.146),(.094,.154)],detail(24,12,6),M)
                if not level:
                    pad(p+ax*.099-X*.13,(.034,.013,.066),B,.011,1)
                    lathe(p,ax,[(.094,.085),(.098,.077)],16,B)
            for t in seq(6,0,T)[:-1]:
                b=X*cos(t)+Z*sin(t);c=b.cross(ax)
                def spoke(u,v,w):return p+b*u+c*v+ax*w
                if level:
                    face([spoke(.046,-.023,.121),spoke(.202,-.035,.121),spoke(.202,.035,.121),spoke(.046,.023,.121)],C,ax)
                else:
                    rows=[]
                    for u,wd,w in [(.041,.034,.119),(.082,.033,.13),(.163,.027,.132),(.199,.047,.117)]:
                        rows.append([spoke(u,wd*v,w-z) for v,z in [(-1,.022),(-.72,.003),(.23,0),(.76,.003),(1,.022)]])
                    join(rows,lambda i,j:M if j in [0,3] else C,ax)
            if level==2:
                face([p+ax*.124+.058*(X*cos(t)+Z*sin(t)) for t in seq(8,0,T)[:-1]],C,ax)
                continue
            lathe(p,ax,detail([(.101,.077),(.128,.071),(.134,.043)],[(.107,.073),(.132,.059)],[(.107,.05),(.125,.053)]),detail(18,8,5),C)
            if not level:
                lathe(p,ax,[(.134,.031),(.138,.026)],12,M)
                for t in seq(6,0,T)[:-1]:
                    o=p+.054*(X*cos(t)+Z*sin(t))
                    lathe(o,ax,[(.129,.012),(.14,.009)],6,B)
    use('body')


def inset(a,y,z,w,h,r,stack,taper=0,k=None,fn=None):
    path=rect(w,h,r,detail(3,1,1) if k is None else k)
    if fn is None:fn=lambda u,v,d:end(a,y+u*(1+taper*v/h),z+v,d)
    refined=[]
    for i,p in enumerate(path):
        prev=path[i-1]
        n=max(1,math.ceil(abs(prev[0]-p[0])/detail(.107,.216,.52)))
        for t in seq(n)[1:]:refined.append((mix(prev[0],p[0],t),mix(prev[1],p[1],t)))
    rows=[[fn(u*f,v*g,d) for u,v in refined] for f,g,d,m in stack]
    for i in range(len(rows)-1):join(rows[i:i+2],stack[i][3],X*a,True)
    f,g,d,m=stack[-1]
    if m:
        if w>.28 and level<2:
            row=[fn(u*f*.55,v*g*.55,d) for u,v in refined]
            join([rows[-1],row],m,X*a,True);rows.append(row)
        for i,p in enumerate(rows[-1]):face([fn(0,0,d),rows[-1][i-1],p],m,a*X)
def fascia():
    for a,z in [(1,.648),(-1,.843)]:
        if level<2:
            inset(a,0,z,.276,.093,.024,[(1,1,-.006,M),(.95,.922,.013,B),(.89,.832,.009,K)],fn=lambda u,v,d:q(a*((2.23 if a>0 else 2.176)+d-.095*u*u),u,v+z))
        inset(a,0,z,.226,.065,.009,[(1,1,.017,C),(.982,.92,.021,D if a<0 else K)] if level<2 else [(1,1,.027,K)],k=1,fn=lambda u,v,d:q(a*((2.23 if a>0 else 2.176)+d),u,v+z))
    inset(1,0,.92,.459,.157,.044,detail([(1,1,.0,B),(.981,.954,.028,C),(.941,.874,.031,M),(.927,.829,.008,K)],[(1,1,.023,C),(.938,.84,.012,K)],[(1,1,.019,K)]),.072)
    inset(1,0,.463,.511,.093,.058,detail([(1,1,.002,B),(.965,.878,.018,M),(.926,.8,.008,K)],[(1,1,.017,B)],[(1,1,.01,B)]),-.113)
    if level<2:
        # level slats, no upright slots: those are one maker's mark
        for z in [.838,.892,.946,1.0]:
            inset(1,0,z,.415,.0165,.012,[(1,1,.012,M),(.99,.86,.034,C),(.975,.6,.037,B)] if not level else [(1,1,.03,C)],.0,k=2 if not level else 1)
        for z in [.411,.45,.49]:
            tube([end(1,y,z,.014) for y in seq(detail(12,5,2),-.439,.439)],.009,M,detail(6,3,3))
        for a in [-1,1]:
            tube([end(a,y,.355+.023*(y/.733)**6,.009) for y in seq(detail(18,10,4),-.736,.736)],.022,B,detail(6,4,3))
        for s in [-1,1]:
            inset(1,s*.647,.494,.102,.105,.05,[(1,1,-.002,M),(.889,.912,.023,B),(.784,.816,.014,K)])
            p=end(1,s*.644,.494,.024);ax=unit(X+s*.43*Y)
            lathe(p,ax,[(-.026,.069),(.008,.066),(.013,.057)],detail(18,10,5),C)
            lathe(p,ax,[(.014,.054),(.015,.044),(.019,.027)],detail(18,10,5),W)
            if not level:
                lathe(p,ax,[(.018,.04),(.022,.037),(.02,.031)],16,M,False)
                lathe(p,ax,[(.02,.02),(.026,.016)],12,C)
            inset(-1,s*.623,.467,.112,.036,.022,[(1,1,.01,B),(.887,.78,.02,D)])
            if not level:
                for z in [.735,1.116]:
                    if s==1:pad(end(-1,s*.576,z,.023),(.024,.065,.023),M,.014,1)
                    if s==1:lathe(end(-1,.612,z,.051),Z,[(-.032,.018),(.032,.018)],10,B)
        inset(-1,-.502,1.002,.055,.103,.029,[(1,1,.002,B),(.7,.81,.014,K)])
        tube([end(-1,-.5,z,d) for z,d in [(.923,.015),(.948,.045),(1.058,.045),(1.08,.015)]],.016,C,6)
        inset(-1,0,.986,.279,.037,.023,[(1,1,0,B),(.961,.826,.031,C)])
    for s in [1,-1]:
        use('lamps_front')
        def head(u,v,d):
            y=.622+u
            return end(1,y*s,.924+v+.105*u,d+.012*(1-(u/.177)**2))
        inset(1,0,0,.171,.118,.046,detail([(1,1,-.008,B),(.977,.955,.024,B),(.927,.897,.029,C),(.882,.822,.009,M)],[(1,1,.009,B),(.91,.834,.026,M)],[(1,1,.036,W)]),fn=head)
        if level==1:
            for u in [-.081,.04]:
                o=head(u,.009,.036)
                d=unit(X+s*Y*(.145 if u<0 else .48))
                lathe(o,d,[(-.007,.057),(.018,.046)],10,W)
        if not level:
            for u,r in [(-.081,.065),(.039,.057)]:
                p=head(u,.007,.022);ax=unit(X+s*Y*(.126 if u<0 else .506))
                lathe(p,ax,[(-.028,r),(.016,r),(.021,r*.9),(.018,r*.805),(.008,r*.61),(.004,r*.31)],20,lambda i,j:B if i in [0,2] else C if i!=4 or j%2 else W,False)
                lathe(p,ax,[(.005,r*.46),(.017,r*.42),(.026,r*.263)],16,W)
                lathe(p,ax,[(.017,r*.65),(.02,r*.63),(.019,r*.57)],16,M,False)
            tube([head(u,-.077,.032) for u in seq(8,-.119,.122)],.01,W,6)
        if level<2:
            inset(1,0,0,.021,.076,.019,[(1,1,.014,B),(.82,.91,.022 if level==0 else .044,A)],fn=lambda u,v,d:head(.128+u,v,d),k=3 if not level else 1)
            if not level:
                for v in [-.041,-.011,.019,.049]:tube([head(u,v,.026) for u in [.111,.125,.142]],.0036,W,4)
        use('lamps_rear')
        def tail(u,v,d):
            z=1.223+v
            y=.713+u-.097*max(0,z-1.174)
            return q(-2.169+.091*max(0,z-1.17)+.071*((u+.096)/.192)**2-d,s*y,z)
        inset(-1,0,0,.091,.466,.064,detail([(1,1,-.046,B),(.957,.983,.017,B),(.9,.967,.025,D)],[(1,1,-.033,B),(.901,.962,.029,D)],[(1,1,.031,D)]),fn=tail)
        if level<2:
            for v,h,m in [(-.34,.075,D),(-.192,.056,W),(-.069,.053,A),(.1,.092,D),(.303,.082,D)]:
                if level and m==D:continue
                inset(-1,0,0,.072,h,.033,[(1,1,.031,B),(.922,.892,.039,m)],fn=lambda x,z,d:tail(x,v+z,d),k=2 if not level else 1)
                if not level:
                    for k in [-.38,.38]:tube([tail(x,v+k*h,.043) for x in seq(3,-.052,.052)],.004,m,3)
        use('body')
    if level<2:
        use('lamps_rear');pad(q(-2.086,0,1.78),(.022,.182,.019),D,.014,1);use('body')
def distant_inside():
    use('steering_wheel');p=pivots[obj];a=unit(-X+.39*Z)
    lathe(p,a,[(-.031,.074),(.022,.067)],detail(8,8,4),I)
    if level<2:tube([p+.186*(Y*cos(t)+a.cross(Y)*sin(t)) for t in seq(detail(28,12,5),0,T)[:-1]],.019,B,detail(7,4,3),True,a)
    use('body')
    if level==2:return
    pad(q(.751,0,1.021),(.248,.779,.16),B,.076,1)
    for x in [-.19,-.985,-1.79]:
        for s in [-1,1]:
            basis=(unit(X+.19*Z),Y,unit(Z-.19*X))
            oval(q(x,s*.41,1.01),(.113,.269,.32),I,6,3,basis,.46)
            oval(q(x-.089,s*.41,1.416),(.086,.153,.116),I,6,3,basis,.58)
def build(n):
    setup(n)
    for f in [shell,trim,wheels,fascia,inside]:
        f();print(f.__name__,sum(len(v)-2 for part in parts.values() for v,m,_ in part),flush=True)
    obs=make_objects()
    counts={o.name:len(o.data.loop_triangles) for o in obs}
    print(n,counts,sum(counts.values()),flush=True)
    return obs


def inside():
    if level:
        distant_inside()
        return
    # Frame rails, cross-members, rear axle and spare under the third row
    for s in [-1,1]:
        block(q(0,s*.435,.289),(1.93,.046,.044),B)
    for x in [-1.64,-.56,.54,1.49]:
        block(q(x,0,.291),(.052,.456,.041),B)
    for x in [-L,L]:
        lathe(q(x,0,.366),Y,[(-.72,.054),(.72,.054)],10,B)
        oval(q(x,0,.351),(.157,.168,.132),M,10,4)
    lathe(q(-1.659,0,.281),-Z,[(-.062,.316),(.062,.338),(.082,.287),(.082,.184)],16,R)
    lathe(q(-1.659,0,.281),-Z,[(.074,.178),(.081,.176)],12,M)
    tube([q(x,y,.26) for x,y in [(1.52,.21),(.22,.31),(-1,.324),(-1.58,.52),(-2.112,.521)]],.033,M,10)
    lathe(q(-2.105,.521,.26),-X,[(-.115,.047),(.038,.043),(.042,.037)],12,M,False)
    lathe(q(-2.105,.521,.26),-X,[(.031,.04),(.037,.04)],12,K)
    block(q(.01,0,.46),(1.951,.54,.047),B)
    # Padded rolled dashboard, continuous from one door to the other.
    rows=[]
    for y in seq(12,-.797,.797):
        rows.append([q(x+.061*(y/.8)**2,y,z-.036*(y/.8)**4) for x,z in [(.951,.728),(.585,.762),(.519,.925),(.497,1.089),(.499,1.123),(.518,1.165),(.569,1.187),(.742,1.212),(.985,1.183),(.978,.721)]])
    join(rows[::-1],lambda i,j:I if j in [0,1,2] else M if j==3 else B,None,True)
    for s in [-1,1]:
        face(rows[0 if s<0 else -1],B,s*Y)
        # Armrests and door trims
        for x in [-.614,.364]:
            pad(q(x,.792*s,.971),(.449,.035,.181),B,.032,1)
            pad(q(x,.761*s,.966),(.362,.024,.104),I,.022,1)
            pad(q(x,.721*s,.885),(.296,.054,.038),B,.034,1)
            pad(q(x+.171,.732*s,1.025),(.109,.015,.037),K,.013,1)
            tube([q(x+dx,.708*s,z) for dx,z in [(.087,1.049),(.127,1.016),(.243,1.016)]],.012,C,5)
        block(q(-1.55,.77*s,1.012),(.388,.031,.157),I)
        # Row-specific seat heights and bolsters
        for j,x in enumerate([-.19,-.985,-1.765]):
            basis=(unit(X+.19*Z),Y,unit(Z-.19*X))
            y=s*[.415,.391,.346][j]
            w=[.251,.346,.292][j]
            z=1.006+.021*j
            pad(q(x,y,z+.034*j),(.096,w,.31-.043*j),I,.083,1,basis)
            pad(q(x-.09,y,z+.413),(.086,.153,.112),I,.066,1,basis)
            pad(q(x+.21,y,z-.311),(.247,w if j==0 else .185,.09),I,.077,1)
            for a in [-1,1]:
                lathe(q(x-.075,y+a*.063,z+.31),Z,[(-.054,.009),(.052,.009)],6,M)
                if j==0:oval(q(x+.052,y+a*.203,z),(.106,.061,.268),B,8,4,basis,.66)
            if j==0:
                pad(q(x+.088,y,z+.02),(.021,.159,.234),I,.02,1,basis)
                for k in range(4):
                    p=q(x+.131-.011*k,y,z-.109+.057*k)
                    block(p,(.002,.146,.0018),B,basis)
    # Binnacle and instruments. Instrument plane tipped toward the driver's eye.
    a=unit(-X+.225*Z);b=-Y;c=a.cross(b)
    p=q(.602,-.415,1.212)
    oval(p+.026*X,(.161,.214,.116),B,16,6,power=.65)
    oval(p+a*.105,(.199,.092,.032),K,16,4,(b,c,a),.48)
    def plate(o,w,h,d,m):
        face([o+u*w*b+v*h*c+d*a for u,v in [(1,1),(1,-1),(-1,-1),(-1,1)]],m,a,False)
    for y in [-.088,.088]:
        o=p+b*y+a*.136
        lathe(o,a,[(-.007,.078),(.014,.075),(.014,.069),(.009,.067)],24,C,False)
        lathe(o,a,[(.003,.068),(.011,.068)],24,K)
        for i,t in enumerate(seq(24,-.237*pi,1.237*pi)):
            d=cos(t)*b+sin(t)*c;e=a.cross(d)
            face([o+d*u+e*v+.012*a for u,v in [(.05 if i%3==0 else .056,-.0016),(.063,-.0014),(.063,.0014),(.05 if i%3==0 else .056,.0016)]],D if i<4 and y<0 else W,a)
        d=unit(-.9*b+(.15 if y<0 else -.21)*c)
        face([o+d*.056+a*.017,o-.004*c+a*.017,o-d*.014+.005*c+a*.017],D,a)
        lathe(o,a,[(.013,.01),(.019,.008)],10,M)
        plate(o-.032*c,.023,.009,.012,M)
        for k in range(5):plate(o-.032*c+.007*(k-2)*b,.002,.003,.0126,W)
    # Radio, vents, shifter, glovebox and heating controls
    p=q(.443,0,1.026)
    pad(p,(.159,.176,.052),M,.04,2,(b,c,a))
    pad(p+.053*a,(.134,.081,.012),B,.011,1,(b,c,a))
    plate(p,.109,.061,.066,K)
    plate(p+.016*c,.092,.023,.067,M)
    for k in range(7):plate(p+.013*c+(k-3)*b*.021,.006,.002,.068,W)
    for i in range(5):plate(p-.047*c+(i-2)*b*.038,.013,.002,.067,M)
    for u in [-.092,0,.092]:
        o=p-.124*c+u*b
        lathe(o,a,[(.046,.033),(.066,.033),(.069,.028)],12,C,False)
        lathe(o,a,[(.065,.028),(.074,.027)],12,B)
        plate(o+.017*c,.002,.006,.075,W)
    for y in [-.676,-.084,.084,.676]:
        o=q(.485+.041*(y/.7)**2,y,1.147 if abs(y)<.4 else 1.093)
        if abs(y)<.4:o.x-=.091
        pad(o,(.067,.044,.028),M,.021,1,(b,c,a))
        plate(o,.058,.036,.029,K)
        for i in range(-2,3):plate(o+i*.012*c,.056,.002,.03,B)
        plate(o,.017,.004,.031,C)
    pad(q(.524,.399,.954),(.015,.217,.091),B,.012,1)
    block(q(.506,.393,.987),(.009,.071,.011),M)
    pad(q(.18,0,.635),(.391,.129,.127),B,.061,1)
    pad(q(-.066,0,.78),(.138,.112,.064),I,.04,1)
    lathe(q(.228,0,.759),Z,[(0,.087),(.043,.068),(.094,.024)],12,K)
    tube([q(.23,0,.824),q(.178,0,.982)],.016,M)
    oval(q(.178,0,.985),(.038,.039,.046),B,10,5)
    pad(q(.505,0,1.732),(.024,.134,.046),B,.02,1)
    pad(q(.481,0,1.732),(.005,.122,.037),M,.004,1)
    tube([q(.518,0,1.74),q(.544,0,1.827)],.013,B,6)
    use('steering_wheel')
    p=pivots[obj];a=unit(-X+.39*Z);b=-Y;c=a.cross(b)
    tube([p+.184*(b*cos(t)+c*sin(t)) for t in seq(32,0,T)[:-1]],.018,B,7,True,a)
    lathe(p,a,[(-.234,.034),(-.056,.046),(-.021,.063)],12,B)
    for v in [0,pi,1.37*pi,1.63*pi]:
        d=b*cos(v)+c*sin(v);e=a.cross(d)
        pad(p+d*.114,(.067,.032,.017),B,.014,1,(d,e,a))
        pad(p+d*.124+a*.017,(.037,.023,.006),M,.005,1,(d,e,a))
        if v<=pi:
            for k in range(-1,2):block(p+d*.127+e*.012*k+a*.023,(.012,.004,.002),K,(d,e,a))
    pad(p,(.091,.069,.038),B,.033,3,(b,c,a))
    pad(p+.039*a,(.056,.036,.004),B,.003,1,(b,c,a))
    use('body')

