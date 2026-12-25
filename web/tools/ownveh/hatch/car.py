"""Hillside Five. Coordinates in metres, X forward, Z up, driver at negative Y."""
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
'paint':((.432,.01,.016),.48,.235),
'chrome':((.53,.57,.6),.79,.21),
'black_plastic':((.013,.017,.022),.14,.34),
'rubber':((.019,.022,.026),0,.67),
'glass':((.038,.084,.115),.32,.137),
'interior':((.055,.062,.075),0,.78),
'lamp_white':((.57,.665,.76),.48,.165),
'lamp_red':((.36,.002,.007),.18,.16),
'lamp_amber':((1,.245,.009),.13,.18),
'graphite':((.12,.139,.165),.64,.32),
'recess':((.003,.004,.006),0,.62)}
P,C,B,R,G,I,W,D,A,M,K=palette.keys()
def detail(a,b,c):return [a,b,c][level]
def setup(n):
    global level, parts, pivots, mats, obj
    level=n
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts=defaultdict(list)
    pivots={'steering_wheel':q(.374,-.38, .87)}
    mats={}
    for name,(rgb,metallic,roughness) in palette.items():
        m=bpy.data.materials.new(name);m.use_nodes=True
        m.diffuse_color=(*rgb,1)
        p=m.node_tree.nodes.get('Principled BSDF')
        for k,v in [('Base Color',(*rgb,1)),('Metallic',metallic),('Roughness',roughness),('Coat Weight',.48 if name in [P,D,G,W] else .05),('Coat Roughness',.13)]:
            p.inputs[k].default_value=v
        if name==G:p.inputs['Alpha'].default_value=.715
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
# Lower hull control sections. The wheel openings are part of the perimeter.
E=1.755
rear,front=-1.54,.94
def height(x):return spline([(-1.81,.928),(-1.70,.996),(-1.54,1.02),(-1.25,1.013),(-.25,.95),(.72,.883),(.94,.873),(1.26,.843),(1.55,.792),(1.70,.746),(1.8,.679)],x)
def wide(x):return spline([(-E,.727),(-1.52,.812),(-1.18,.841),(-.35,.836),(.46,.831),(1.16,.842),(1.52,.809),(E,.72)],x)
def endx(s,t,z):
    d=(.14065-.025*((z-.435)/.31)**2-.032*ease((z-.648)/.15) if s>0 else .14241-.02*((z-.49)/.51)**2-.041*ease((z-.865)/.219))
    return s*(E+d*(1-.31*t*t-.69*t**6))
def sill(x):
    dx=abs(abs(x)-1.21)
    if dx<.361999:
        if dx>.343001:return mix(.314,.172,(dx-.343)/.019)
        return .314+sqrt(max(0,.343**2-dx**2))
    return .172
def sideprof(x):
    z=sill(x);h=height(x);w=wide(x)
    # Keep the shoulder line independent of the arch. Sculpt flares by
    # radial distance from the lip so the swage runs through the doors.
    d=abs(abs(x)-1.21)
    belt=max(z+.065,h-.148)
    low=[mix(z,belt,t) for t in (0,.051,.15,.32,.56,1)]
    high=[mix(belt,h,t) for t in (.25,.38,.495,.624,.838,1)]
    def width(k):
        dz=k-.172
        radial=sqrt(d*d+max(0,k-.314)**2)
        lip=.009*exp(-((radial-.353)/.06)**2)
        base=-.012*(1-ease((k-.395)/.32))-.024*(1-ease(dz/.072))
        return w+lip+base
    return [(width(k),k) for k in low]+[(w+m,k) for k,m in zip(high,[.001,.003,-.001,-.007,-.026,-.052])]
def sy(x,z):
    p=sideprof(x)
    for (a,l),(b,h) in zip(p,p[1:]):
        if h>=z:return mix(a,b,sat((z-l)/(h-l)))
    return p[-1][0]
def side(s,x,z,d=.003):return q(x,s*(sy(x,z)+d),z)
def edge(x):return wide(x)-.052
def crown(x,t):
    return (.056+.019*ease((x-1)/.62))*(1-t*t)+.011*exp(-((t-.76)/.15)**2)*(1-t**3)
def deck(x,t,s=1):
    z=height(x)+crown(x,t)
    if x>=front:
        u=(x-front)/(E-front)
        xx=x+mix(.182*(1-t**3),endx(1,t,z)-E,u)
    else:
        u=(rear-x)/(E+rear)
        xx=x+mix(-.15*(1-t**3),endx(-1,t,z)+E,u)
    return q(xx,s*edge(x)*t,z)
def end(s,y,z,d=.002):
    # Invert the wrapped fascia from physical width to its cage parameter.
    t=abs(y)/sy(s*E,z)
    return q(endx(s,t,z)+s*d,y,z)
def shell():
    global xs,ts,cs,rs
    ts=[[0,.21,.4,.55,.66,.74,.82,.89,.94,.976,1],[0,.39,.64,.8,.93,1],[0,.72,1]][level]
    rs=[list(range(12)),[0,1,4,7,9,11],[0,6,11]][level]
    xs=[-E,-1.695,-1.625,rear,-1.485,-1.42,-1.31,-1.16,-1.04,-.96,-.82,-.62,-.39,-.19,-.135,-.045,.018,.23,.47,.66,.755,.833,front,1.09,1.23,1.375,1.49,1.58,1.64,1.704,E]
    if level:xs=[-E,-1.65,rear,-1.385,-1.19,-.94,-.57,-.135,-.045,.018,.43,.75,front,1.19,1.43,1.6,E]
    if level==2:xs=[-E,rear,-1.22,-.94,-.09,.45,front,1.34,1.56,E]
    for a in (-1.21,1.21):
        xs.extend([a+d for d in [-.362,-.343,.343,.362]])
        xs.extend([a+.343*cos(t) for t in seq(detail(16,10,6),0,pi)[1:-1]])
        if not level:xs.extend([a-.395,a+.395])
    xs=sorted(set(round(x,7) for x in xs))
    cs=[x for x in xs if rear<=x<=front]
    for s in [-1,1]:
        grid(xs,rs,lambda x,r:q(x,s*sideprof(x)[r][0],sideprof(x)[r][1]),P,s*Y)
        bot=lambda x:q(x,s*sideprof(x)[0][0],sill(x))
        for l,h in zip(xs,xs[1:]):
            al,ah=bot(l),bot(h);bl,bh=q(l,s*.535,al.z),q(h,s*.535,ah.z)
            wheel=max(al.z,ah.z)>.17201
            face([al,ah,bh,bl],R if wheel else B,-Z)
            if wheel:face([bl,bh,q(h,s*.535,.172),q(l,s*.535,.172)],K,s*Y)
            face([q(l,s*.535,.172),q(h,s*.535,.172),q(h,0,.172),q(l,0,.172)],B,-Z)
        for a in [-1,1]:
            grid([x for x in xs if a*(x-(front if a>0 else rear))>=0],ts,lambda x,t:deck(x,t,s),P,Z)
            def cap(r,t):
                y,z=sideprof(a*E)[r]
                z+=crown(a*E,t)*((z-.172)/(height(a*E)-.172))**3
                return q(endx(a,t,z),s*t*y,z)
            grid(rs,ts,cap,P,a*X)
            for l,h in zip(ts,ts[1:]):
                root=q(a*E,0,.172)
                if h==1:
                    mid=q(a*E,.535*s,.172)
                    face([root,cap(0,l),mid],B,-Z)
                    face([mid,cap(0,l),cap(0,h)],B,-Z)
                else:face([root,cap(0,l),cap(0,h)],B,-Z)

def roofedge(x):
    t=(x-rear)/(front-rear)
    return q(mix(-1.223,.313,t),.61+.055*sin(pi*t)**.74,1.413+.061*sin(pi*t)**.78+.015*(1-t))
def cabin(s,x,u):
    d=mix(q(x,edge(x),height(x)),roofedge(x),u)
    d.y=s*(d.y+.023*sin(pi*u))
    d.z+=.023*sin(pi*u)
    return d
def roof(x,t,s=1):
    p=roofedge(x);a=(x-rear)/(front-rear)
    return q(p.x+mix(-.115,.131,a)*(1-t**3),s*p.y*t,p.z+.0483*(1-t*t)+.003*sin(pi*t))
def screen(a,s,t,u):
    x=front if a>0 else rear
    p=mix(deck(x,t,s),roof(x,t,s),u)
    p.z+=.023*sin(pi*u)
    p.x+=a*.031*(1-t*t)*sin(pi*u)
    p.y+=s*.023*t*sin(pi*u)
    return p
def greenhouse():
    us=[[0,.032,.077,.174,.39,.625,.82,.91,.959,1],[0,.075,.31,.65,.915,1],[0,.13,.86,1]][level]
    for s in [-1,1]:
        for a in [-1,1]:
            for name in ['body','glass']:
                use(name)
                def wind(i,j):
                    u=(us[i]+us[i+1])/2;t=(ts[j]+ts[j+1])/2
                    mat=P if u>.963 or (a<0 and t>.958) else B if u<.071 or u>.921 or t>.926 else G
                    return mat if (mat==G)==(name=='glass') else None
                grid(us,ts,lambda u,t:screen(a,s,t,u),wind,a*X+Z*.5)
        use('body')
        grid(cs,ts,lambda x,t:roof(x,t,s),P,Z)
        def gx(x,u):
            # Dog-leg in the rear quarter window
            if x<-.56:
                x+=max(0,1-abs(x+1.22)/.32)*(.158*(1-u)**3+.08*u**5)*ease(u/.106)*ease((1-u)/.102)
            return x
        def window(x,u):
            p=cabin(s,gx(x,u),u)
            if x<-.7:p.z+=.054*max(0,1-abs(x+1.22)/.32)*(1-u)*sin(min(u/.14,1)*pi/2)
            return p
        for name in ['body','glass']:
            use(name)
            def auto(i,j):
                x=(cs[i]+cs[i+1])/2;u=(us[j]+us[j+1])/2
                mat=P if u>.953 or x<(-1.32 if not level else -1.28) or (u<.034 and x<.82) else B
                if .074<u<.908 and -1.20<x<.808 and not (-.134<x<.018):mat=G
                if level==2 and .15<u<.84 and -1.23<x<.76:mat=G
                return mat if (mat==G)==(name=='glass') else None
            grid(cs,us,window,auto,s*Y)
        use('body')
        if level<2:
            tube([roof(x,.926,s)+.001*Z for x in cs],.006,B,detail(5,3,3))
            tube([window(x,us[1])+s*.002*Y for x in cs if x>=-1.31],.006,B,detail(5,3,3))
            tube([window(-.065,u)+s*.002*Y for u in us],.004,K,4)
            if not level:
                for x in [-1.324,.85]:
                    tube([cabin(s,x,u)+s*.003*Y for u in us[1:]],.0033,K,4)
def seams():
    for s in [-1,1]:
        if level<2:
            for x in [.786,-.066,-1.302]:
                if x>0:path=[(.786,height(.786)),(.799,.8),(.818,.662),(.818,.5),(.806,.322),(.789,.26),(.753,.235)]
                elif x<-.5:path=[(-1.302,height(-1.302)),(-1.26,.93),(-1.18,.814),(-1.117,.741),(-1.045,.694),(-.956,.617),(-.878,.497),(-.835,.36),(-.815,.272),(-.781,.236)]
                else:path=[(-.066,height(x)),(-.064,.873),(-.063,.75),(-.069,.56),(-.085,.41),(-.111,.287),(-.115,.23)]
                pp=[]
                for (x1,h1),(x2,h2) in zip(path,path[1:]):
                    pp+=[side(s,mix(x1,x2,t),mix(h1,h2,t),.002) for t in seq(detail(3,1,1))[:-1]]
                pp.append(side(s,*path[-1],.002))
                tube(pp,.0036,K,detail(5,3,3))
            tube([side(s,x,.23+.007*x*x) for x in seq(8,-.781,.755)],.0035,K,4)
            if not level:
                tube([side(s,x,.202,.001) for x in seq(13,-.824,.823)],.009,P,7)
                for a in [-1.21,1.21]:
                    tube([q(x,s*(sideprof(x)[0][0]-.006),sill(x)-.003) for x in xs if abs(x-a)<.36201],.008,B,5)
            for x in [.089,-.82]:
                z=height(x)-.123
                p=side(s,x,z)
                oval(p,(.087,.011,.027),B,detail(12,6,6),detail(4,2,2))
                oval(p+s*.008*Y+.005*Z,(.095,.011,.016),P,detail(12,6,6),detail(5,3,2),power=.6)
                if not level:oval(p+s*.019*Y+.006*Z+.06*X,(.009,.002,.005),C,8,4)
            if not level and s==1:
                tube([side(s,-1.38+.069*cos(t),.804+.069*sin(t),.002) for t in seq(24,0,T)[:-1]],.0028,K,4,True)
        # mirror stalk and capsule
        p=cabin(s,.757,.145)
        if level<2:
            oval(p,(.074,.022,.045),B,10,4)
            tube([p,q(.681,s*.872,.966),q(.649,s*.917,1.002)],.027,B,detail(10,5,3))
        if level==2:
            tube([p,q(.657,s*.921,1.004)],.031,B,4)
        o=q(.647,s*.935,1.011)
        oval(o,(.077,.111,.067),P,detail(16,8,6),detail(7,4,3))
        if level<2:
            oval(o-.046*X,(.039,.105,.063),B,detail(14,8,6),detail(6,3,3))
            oval(o-.072*X,(.016,.09,.047),C,detail(16,8,6),detail(5,3,3))
            if not level:oval(o+.061*X+s*.036*Y-.008*Z,(.015,.066,.009),W,12,4)
    if level<2:
        for a in [-1,1]:
            for s in [-1,1]:
                if a>0:
                    path=[deck(x,.79-.11*(x-.94),s)+.002*Z for x in xs if x>=front]
                else:path=[deck(x,.86,s)+.002*Z for x in xs if x<=rear]
                tube(path,.0038,K,4)
        for s in [-1,1]:
            tube([deck(front,t,s)+Z*.003 for t in ts],.006,K,5)
        if not level:
            for y in [.56,-.21]:
                def blade(t,u):return screen(1,1 if t>=0 else -1,abs(t),u)+.011*(Z+X)
                tube([blade(y,.037),blade(y-.164,.108),blade(y-.346,.124)],.009,B,6)
                tube([blade(y-.346+t,.122+.06*t) for t in seq(10,-.326,.326)],.010,B,5)
            tube([screen(-1,1,t,.143)-.012*X for t in seq(8,.02,.697)],.013,B,6)
def inside():
    if level>=1:
        if level==1:
            pad(q(.738,0,.741),(.246,.721,.133),I,.088,1)
            for s in [-1,1]:
                oval(q(-.274,s*.356,.771),(.089,.251,.306),I,8,4,power=.5)
                oval(q(-.375,s*.356,1.14),(.09,.143,.103),I,8,4,power=.6)
            pad(q(-1.105,0,.751),(.117,.681,.267),I,.089,1)
        use('steering_wheel')
        a=unit(-X+.39*Z);p=pivots[obj]
        if level==1:
            tube([p+.164*(Y*cos(t)+a.cross(Y)*sin(t)) for t in seq(12,0,T)[:-1]],.019,B,4,True,a)
            tube([p-Y*.16,p+Y*.16],.022,M,4)
        lathe(p,a,[(-.02,.062),(.02,.065)],6,I)
        use('body');return
    n=1
    pad(q(.767,0,.75),(.286,.746,.136),I,.092,n)
    pad(q(.56,0,.718),(.103,.69,.094),B,.064,n)
    oval(q(.571,-.384,.856),(.163,.211,.106),B,detail(16,8,6),detail(6,3,2))
    for s in [-1,1]:
        pad(q(-.036,s*.37,.476),(.244,.252,.09),I,.084,n)
        tilt=radians(13);basis=(X*cos(tilt)+Z*sin(tilt),Y,Z*cos(tilt)-X*sin(tilt))
        pad(q(-.268,s*.37,.76),(.087,.245,.312),I,.08,n,basis)
        pad(q(-.376,s*.37,1.14),(.081,.148,.097),I,.067,n,basis)
        pad(q(-1.116,s*.41,1.077),(.08,.15,.092),I,.065,n)
        if not level:
            for a in [-1,1]:
                oval(q(-.217,s*.37+a*.194,.755),(.09,.064,.277),B,10,5,basis)
                lathe(q(-.35,s*.37+a*.066,1.057),Z,[(-.06,.009),(.066,.009)],8,M)
    pad(q(-.939,0,.464),(.26,.649,.109),I,.082,n)
    pad(q(-1.149,0,.772),(.106,.65,.259),I,.08,n)
    pad(q(-1.37,0,.921),(.197,.697,.037),B,.033,1)
    if not level:
        pad(q(.23,0,.467),(.36,.123,.111),B,.06,2)
        pad(q(.443,0,.725),(.023,.139,.096),M,.019,1)
        pad(q(.417,0,.739),(.01,.109,.064),K,.008,1)
        tube([q(.205,0,.556),q(.168,0,.69)],.015,M,8)
        oval(q(.168,0,.69),(.036,.03,.038),B)
        pad(q(.447,0,1.351),(.021,.121,.044),B,.018,2)
        tube([q(.447,0,1.35),q(.52,0,1.39)],.012,B)
    use('steering_wheel')
    p=pivots[obj];a=unit(-X+.39*Z);b=Y;c=a.cross(b)
    tube([p+.171*(b*cos(t)+c*sin(t)) for t in seq(detail(28,12,6),0,T)[:-1]],.017,B,detail(7,4,3),True,a)
    lathe(p,a,[(-.2,.038),(-.032,.058),(.012,.075),(.037,.068)],detail(18,8,6),B)
    for t in [0,pi,pi/2]:tube([p,p+.168*(b*cos(t)+c*sin(t))],.022,M,detail(6,3,3))
    use('body')

def wheels():
    for a in [-1,1]:
        for s in [-1,1]:
            use('wheel_'+('f' if a>0 else 'r')+('l' if s>0 else 'r'))
            p=q(1.21*a,.734*s,.30);pivots[obj]=p;axis=Y*s
            n=detail(32,16,12)
            profile=[(-.079,.19),(-.093,.214),(-.096,.254),(-.088,.281),(-.075,.295),(-.059,.299)]
            if not level:
                for h in [-.027,.027]:profile.extend([(h-.003,.30),(h,.293),(h+.003,.30)])
            profile.extend([(.059,.299),(.075,.295),(.088,.283),(.096,.259),(.097,.24),(.095,.216),(.088,.204),(.085,.191)])
            if level==1:profile=[profile[i] for i in [0,3,5,6,8,13]]
            if level==1:profile[2:4]=[(-.058,.3),(.058,.3)]
            if level==2:profile=[(-.075,.30),(.06,.3),(.093,.269),(.089,.191)]
            lathe(p,axis,profile,n,R)
            if not level:
                for t in seq(36,0,T)[:-1]:
                    for h in [-1,1]:
                        def tread(u,v):
                            ang=t+.045*u+.059*v*h
                            return p+axis*h*(.044+.038*v)+(X*cos(ang)+Z*sin(ang))*[.30,.299,.292][round(v*2)]
                        grid([0,1],[0,.5,1],tread,K,X*cos(t)+Z*sin(t))
                lathe(p,axis,[(.096,.225),(.098,.228),(.096,.231)],n,R,False)
            rim=[(.085,.19),(.093,.202),(.099,.199),(.1,.19),(.095,.185),(.055,.178)]
            if level==1:rim=[rim[i] for i in [0,1,3,5]]
            if level==2:rim=[(.09,.193),(.095,.166)]
            lathe(p,axis,rim,n,lambda i,j:C if i<4 else M,False)
            if level!=2:
                lathe(p,axis,[(.086,.189),(.087,.185)],n,K)
                lathe(p,axis,[(.0875,.144),(.089,.15)],detail(24,12,6),M)
                if not level:
                    pad(p+axis*.09-X*.122,(.032,.009,.063),B,.008,1)
                    lathe(p,axis,[(.089,.071),(.091,.065)],20,B)
            for t in seq(detail(7,6,5),.15,T+.15)[:-1]:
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
    use('body')
# Rounded fascia recesses and projecting trim, all mapped onto the bumper.
def inset(a,y,z,w,h,r,stack,taper=0,k=None):
    path=rect(w,h,r,detail(4,1,1) if k==None else k)
    if w>.19:
        # Long chords across the nose otherwise intersect the painted section.
        refined=[]
        for i,p in enumerate(path):
            prev=path[i-1]
            if abs(prev[0]-p[0])>.25:
                count=(6 if w>.33 else 4) if level==0 else (4 if w>.33 else 2) if level==1 else 2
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
        z=.467 if a==1 else .656
        if level<2:
            inset(a,0,z,.289,.079,.032,[(1,1,-.003,B),(.968,.92,.021,B),(.916,.825,.011,K)],-.03)
        inset(a,0,z,.225,.065,.009,[(1,1,.012,B),(.998,.99,.026,C),(.975,.91,.028,D if a<0 else K)] if level<2 else [(1,1,.028,D if a<0 else M)],0,1)
        if not level:
            for y in [-.198,.198]:
                lathe(end(a,y,z,.029),X*a,[(0,.005),(.004,.005)],6,C)
    inset(1,0,.326,.492,.121,.081,[(1,1,.001,B),(.972,.926,.021,B),(.915,.805,.012,K)] if level<2 else [(1,1,.021,K)],-.145)
    inset(1,0,.625,.435,.078,.046,[(1,1,.003,B),(.97,.87,.021,B),(.924,.71,.012,K)] if level<2 else [(1,1,.024,K)],.16)
    if level<2:
        for z,w in [(.258,.436),(.30,.436),(.342,.423),(.38,.389),(.608,.36),(.645,.39)]:
            tube([end(1,y,z,.019) for y in seq(detail(12,4,2),-w,w)],.007,B,detail(5,3,3))
        tube([end(1,y,.662+.009*(y/.41)**2,.021) for y in seq(detail(16,8,4),-.4,.4)],.008,C,detail(5,3,3))
        for a in [-1,1]:
            tube([end(a,y,.185+.026*(y/.68)**4,.016) for y in seq(detail(16,8,6),-.688,.688)],.016,B,detail(6,3,3))
    for s in [-1,1]:
        if level<2:
            inset(1,.607*s,.345,.103,.118,.069,[(1,1,.009,P),(.922,.898,.031,B),(.762,.759,.018,K)],.13)
            p=end(1,s*.603,.347,.025)
            ax=unit(X+s*Y*.53)
            lathe(p,ax,[(-.013,.058),(.007,.054),(.01,.047)],detail(16,8,6),C)
            lathe(p,ax,[(.01,.046),(.014,.04),(.016,.032)],detail(16,8,6),W)
            if not level:
                lathe(p,ax,[(.0165,.032),(.019,.028),(.017,.019)],16,M,False)
                lathe(p,ax,[(.017,.019),(.023,.012)],12,W)
            inset(-1,.587*s,.324,.09,.024,.022,[(1,1,.01,B),(.885,.78,.02,D)])
            tube([end(-1,s*y,z,.008) for y,z in [(0,.51),(.227,.51),(.405,.516),(.456,.532),(.499,.581),(.535,.71),(.551,.881),(.564,1.021)]],.0045,K,5)
        if not level:
            tube([deck(rear,t,s)+Z*.001 for t in ts],.005,K,5)
            tube([end(-1,s*y,.465+.043*(y/.71)**2,.009) for y in seq(13,0,.713)],.0038,B,5)
            tube([end(-1,s*y,.758+.014*(y/.276)**2,.017) for y in seq(8,0,.276)],.014,P,7)
    if not level:
        lathe(q(-1.772,-.493,.155),-X,[(-.1,.039),(.094,.041),(.1,.036)],14,M)
        lathe(q(-1.772,-.493,.155),-X,[(.098,.034),(.101,.034)],14,K)

def lamps():
    for s in [-1,1]:
        use('lamps_front')
        coords=[(1.24,.94,.945),(1.294,.869,.985),(1.411,.783,.995),(1.565,.703,.998),(1.685,.655,.996),(E,.637,.984),(1.804,.625,.951),(1.86,.641,.899),(1.891,.682,.818),(1.892,.731,.775)]
        def lamp(i,v):
            x,l,h=coords[i];t=mix(l,h,v)
            if x<=E:p=deck(x,t,s)
            else:
                z=height(E)+crown(E,t)-(x-E)*(.95-(.112 if level==1 else .27)*v)
                z0=z-crown(E,t)*((z-.172)/(height(E)+crown(E,t)-.172))**3
                p=q(endx(1,t,z),s*t*sy(E,z0),z)
            a=ease((x-1.6)/.239)
            return p+(X*(.35+a*.65)+Y*s*t**5*.69+Z*(1-a))*(detail(.004,.011,.018)+.012*sin(pi*v)*sin(i/9*pi))
        idx=[list(range(10)),[0,2,3,4,5,6,7,8],[1,3,4,5,6,8]][level]
        vs=[[0,.049,.128,.42,.71,.864,.947,1],[0,.105,.78,.921,1],[0,.52,1]][level]
        def lm(i,j):
            if level==2:return W
            if j in (0,len(vs)-2):return B
            if i==0:return B
            if level==1 and j==1 and i>=3:return W
            if j==len(vs)-3 and i in [1,2,3]:return A
            if not level and j in (1,4):return W
            return M if i in [3,4,5,6] else C
        grid(idx,vs,lamp,lm,X+Z+s*Y*.65)
        if not level:
            outline=[lamp(i,0) for i in idx]+[lamp(i,1) for i in idx[::-1]]
            join([outline,[p-.012*(X+s*Y+Z) for p in outline]][::s],B,None,True)
            for i,v,rad,axis in [(6,.436,.058,unit(.95*X+.36*s*Y+.349*Z)),(4,.55,.042,unit(.61*X+.32*s*Y+Z))]:
                p=lamp(i,v)
                lathe(p,axis,[(-.019,rad),(.008,rad),(.014,rad*.89),(.006,rad*.715)],18,C,False)
                lathe(p,axis,[(.004,rad*.73),(.012,rad*.52),(.017,rad*.38)],18,M if i==6 else W)
                if i==6:lathe(p,axis,[(.017,rad*.35),(.021,rad*.265)],18,W)
            tube([lamp(i,.115)+.003*(X+Z) for i in idx[1:-1]],.006,W,6)
            for i in [2,3,4]:
                tube([lamp(i,v)+.002*(X+Z) for v in [.715,.79,.854]],.003,C,5)
        use('lamps_rear')
        coords2=[(.578,.847,.866),(.609,.794,.962),(.681,.765,1.055),(.787,.752,1.127),(.901,.76,1.135),(.937,.78,1.095),(.957,.82,1.042),(.971,.898,.948)]
        def tail(i,t):
            z,l,h=coords2[i];u=mix(l,h,t)
            if u<=1:
                z0=z-crown(-E,u)*((z-.172)/(height(-E)+crown(-E,u)-.172))**3
                p=q(endx(-1,u,z),s*u*sy(-E,z0),z)
            else:p=side(s,-E+(u-1)*1.69,z,0)
            return p+(-X*(1-.83*ease((u-.844)/.171))+s*Y*ease((u-.77)/.218))*(detail(.009,.013,.019)+.011*sin(pi*t))
        idx=[list(range(8)),[0,2,3,4,6,7],[0,2,4,6]][level]
        vs=[[0,.047,.15,.57,.716,.83,.947,1],[0,.53,.755,1],[0,.6,1]][level]
        def rearcolor(i,j):
            if level==2:return W if i==1 and j==0 else D
            if not level and j in [0,6]:return B
            if i==(2 if not level else 1):
                if j== (2 if not level else 0):return W
                if j==(3 if not level else 1):return A
            return D
        grid(idx,vs,tail,rearcolor,-X+Y*s)
        if not level:
            outline=[tail(i,0) for i in idx]+[tail(i,1) for i in idx[::-1]]
            join([outline,[p-.018*(-X+s*Y) for p in outline]][::s],B,None,True)
            for i in [1,2,3,4]:
                tube([tail(i,v)+.004*(-X+s*Y) for v in vs[1:-1]],.0055,C if i in [2,3] else D,5)
            for d in [.31,.54,.77]:
                tube([mix(tail(3,t),tail(4,t),d)+.004*(-X+s*Y) for t in vs[1:-1]],.004,D,5)
    use('body')
    if level<2:
        def spoiler(t,u):
            p=screen(-1,1 if t>=0 else -1,abs(t),1)
            return p+X*mix(-.086,.024,u)+Z*(.004+.009*sin(pi*u))
        steps=seq(detail(20,8,4),-1,1)
        spans=[0,.32,.78,1]
        grid(steps,spans,spoiler,P,Z)
        grid(steps,spans,lambda t,u:spoiler(t,u)-Z*.026,P,-Z)
        grid(steps,[0,.026],lambda t,d:spoiler(t,0)-d*Z,P,-X)
        grid(steps,[0,.026],lambda t,d:spoiler(t,1)-d*Z,P,X)
        for s in [-1,1]:grid(spans,[0,.026],lambda u,d:spoiler(s,u)-d*Z,P,s*Y)
        use('lamps_rear')
        pad(q(-1.421,0,1.465),(.011,.178,.014),D,.007,1)
        use('body')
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
def build(n):
    setup(n);shell();greenhouse();seams();inside();wheels();fascia();lamps();chassis()
    obs=make_objects()
    counts={o.name:len(o.data.loop_triangles) for o in obs}
    print(n,counts,sum(counts.values()),flush=True)
    return obs

