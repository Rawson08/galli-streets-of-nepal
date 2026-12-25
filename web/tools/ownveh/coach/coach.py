"""Pass Coach. Coordinates in metres, X forward, Z up, driver at negative Y."""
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
'paint':((.86,.83,.71),.21,.245),
'paint2':((.006,.166,.21),.44,.22),
'paint3':((1,.32,.028),.26,.25),
'chrome':((.53,.57,.6),.79,.21),
'black_plastic':((.013,.017,.022),.14,.34),
'rubber':((.019,.022,.026),0,.67),
'glass':((.018,.054,.078),.31,.128),
'interior':((.083,.109,.14),0,.78),
'lamp_white':((.57,.665,.76),.48,.165),
'lamp_red':((.36,.002,.007),.18,.16),
'lamp_amber':((1,.245,.009),.13,.18),
'graphite':((.12,.139,.165),.64,.32),
'recess':((.003,.004,.006),0,.62)}
P,U,H,C,B,R,G,I,W,D,A,M,K=palette.keys()
def detail(a,b,c):return [a,b,c][level]
def setup(n):
    global level, parts, pivots, mats, obj
    level=n
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts=defaultdict(list)
    pivots={'steering_wheel':q(4.998,-.672,1.432)}
    mats={}
    for name,(rgb,metallic,roughness) in palette.items():
        m=bpy.data.materials.new(name);m.use_nodes=True
        m.diffuse_color=(*rgb,1)
        p=m.node_tree.nodes.get('Principled BSDF')
        for k,v in [('Base Color',(*rgb,1)),('Metallic',metallic),('Roughness',roughness),('Coat Weight',.48 if name in [P,U,H,D,G,W] else .05),('Coat Roughness',.13)]:
            p.inputs[k].default_value=v
        if name==G:p.inputs['Alpha'].default_value=.692 if level<2 else 1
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


# Side control stations. Split every strip at the same paint boundaries.
def box(p,d,m,basis=(X,Y,Z)):
    b,c,a=[v*t for v,t in zip(basis,d)]
    for i,j,k in [(b,c,a),(c,a,b),(a,b,c)]:
        for s in (-1,1):
            face([p+s*k+i+j,p+s*k-i+j,p+s*k-i-j,p+s*k+i-j],m,s*k,False)
def quad(p,b,c,m,no):
    face([p-b-c,p+b-c,p+b+c,p-b+c],m,no,False)
def cut(poly,fn):
    a=[];b=[]
    for u,v in zip(poly[-1:]+poly[:-1],poly):
        l=fn(*u);r=fn(*v)
        if l*r<0:
            pt=tuple(mix(i,j,l/(l-r)) for i,j in zip(u,v))
            a.append(pt);b.append(pt)
        if r>=0:b.append(v)
        if r<=0:a.append(v)
    return a,b
def low(x):
    return 1.93-.71*ease((x-3.34)/1.04)
def bands(x):
    y=1.726-1.235*ease((x+5.53)/6.05)+.414*ease((x-.28)/4.55)
    f=ease((x-2.76)/1.22)
    return [mix(y-.173-.081*cos(x),.754,f),mix(y-.173-.081*cos(x)+(.062+.006*cos(x))*ease((x+5.65)/1.17),.757,f),mix(y,.759,f),mix(y+.074+.145*ease((2-x)/5),.76,f)]
def w(z):
    if level==2 and z<=3.16:return mix(1.275,1.218,sat((z-.29)/2.87))
    if z<=1.22:
        return 1.255 if level==2 else mix(1.211,1.255,sat((z-.29)/.4*4))
    if z<=3.16:return mix(1.255,1.218,(z-1.22)/1.94)
    return spline([(.29,1.208),(.34,1.247),(.43,1.255),(1.3,1.255),(1.91,1.25),(3.16,1.218),(3.26,1.202),(3.35,1.14),(3.404,1.0),(3.426,0)],z)
def side(s,x,z,d=0):
    return q(x,s*(w(z)+d),z)
def brow(s,c,outline):
    rows=[]
    for x,z in outline:
        v=unit(q(x-c,0,max(0,z-.51)))
        rows.append([side(s,x+r*v.x,z+r*v.z,d) for r,d in ([(0,0),(.004,.013),(.017,.020),(.035,.019),(.071,.001),(.074,-.002)] if not level else [(0,0),(.02,.02),(.062,-.001)])])
    join(rows,lambda i,j:B if j==0 else U if j<3 else B,Y*s)
def edge(s):return 5.62 if s==1 else -5.67
def sides(s):
    use('body')
    xs=[-5.67,-5.36,-4.97,-4.31,-3.55,-2.05,-1.96,-.47,1.02,2.52,2.65,4.15,4.38,5.46,5.62]
    if level==2:xs=[-5.67,-5.36,-4.7,-3.55,-2.05,-.47,1.3,2.65,4.15,4.38,5.46,5.62]
    # Four service bays. Subdivide the outside skin at both sides of each
    # joint, offset the groove bottom inward and shade the return walls.
    joints=[-5.57,-3.61,-1.96,-.47,1.02,2.52]
    def groove(x,z):
        if level or not (-5.59<x<-3.59 or -1.98<x<2.54):return 0
        l,r=(-5.57,-3.61) if x<-3 else (-1.96,2.52)
        dx=min(abs(x-j) for j in joints)
        return sat(1-min(max(dx,.455-z,z-1.44),max(min(abs(z-.455),abs(z-1.44)),l-x,x-r))/.008)
    def fill(poly,m=None):
        if not level and groove(*[sum(t)/len(poly) for t in zip(*poly)])>.01:m=K
        def draw(p,col):
            if len(p)>=3:face([side(s,x,z,-.004*groove(x,z)) for x,z in p],col,Y*s)
        if m:draw(poly,m);return
        for i,col in enumerate([U,P,U,H]):
            if level==2 and i<2:continue
            p,poly=cut(poly,lambda x,z:z-bands(x)[i])
            draw(p,col)
            if not poly:return
        draw(poly,P)
    windows=[]
    for a,b in zip(xs,xs[1:]):
        arch=(a in [-3.55,2.65])
        door=a==4.38 and s==1
        xx=[a,b]
        if arch:
            c=round(a+.75,2)
            xx=[a,c-.61]+[c-.61*cos(t) for t in seq(detail(14,10,6),0,pi)[1:-1]]+[c+.61,b]
            if level==0:xx=sorted(xx+[c-.69,c+.69])
            def arc(x):return .51+sqrt(max(0,.61**2-(x-c)**2)) if abs(x-c)<.610001 else .29
            outline=[(c-.61,.29)]+[(x,arc(x)) for x in xx if abs(x-c)<.61001]+[(c+.61,.29)]
            if level<2:
                outline.insert(1,(c-.61,.39));outline.insert(-1,(c+.61,.39))
                brow(s,c,outline)
            rows=[[side(s,x,z),q(x,s*.55,z)] for x,z in outline]
            for j,(u,v) in enumerate(zip(rows,rows[1:])):
                face(u+v[::-1],R,q(c,0,.49)-u[0])
            face([r[1] for r in rows],K,s*Y,False)
            if level==0:box(q(c-.629,s*.973,.31),(.012,.244,.145),R)
        if not arch and not door and level<2:xx=seq(max(1,math.ceil((b-a)/(.27 if level==0 else .69))),a,b)
        if level==0:
            xx=sorted(set([round(x,9) for x in xx]+[round(j+d,9) for j in joints for d in [-.008,0,.008] if a<j+d<b]))
        for l,r in zip(xx,xx[1:]):
            def col(x,other):
                z=.29
                if arch and abs((x+other)*.5-c)<.61:z=arc(x)
                hi=low(x)
                if level==2 and not door:return [z,hi]
                if door:return [z,.39,.43,.72,1.16,hi]
                if not level and (-5.60<(x+other)/2<-3.56 or -2<(x+other)/2<2.63):return [z,.39,.447,.455,.463,1.22,1.432,1.44,1.448,hi]
                return [z,max(.39,z+.018),max(.43,z+.071),max(.455,z+.088),min(1.22,hi),hi]
            h,k=col(l,r),col(r,l)
            for j in range(len(h)-1):
                f=[(l,h[j]),(r,k[j]),(r,k[j+1]),(l,h[j+1])]
                if door and j>=2:
                    use('glass' if j==3 else 'body');fill(f,G if j==3 else B);use('body')
                else:fill(f)
            windows.extend([l,r])
    windows=sorted(set(windows))
    # Continuous bonded band above the waist. Frit on the top and bottom.
    # Reduce straight-run loops above wheel arches.
    wx=[x for x in windows if x>=3.315 or any(abs(x-z)<.00001 for z in xs)]
    for a,b in zip(wx,wx[1:]):
        def stack(x):
            z=low(x)
            if level==2:return [z,3.16,3.404]
            return [z,z+.074,3.063,3.16,3.26,3.35,3.404]
        col=[G,U] if level==2 else [B,G,B,U,U,U]
        if b<=-5.36:col=[U]*len(col)
        if s==1 and a==4.38 and level<2:col[:2]=[G,G]
        if a>=5.46:col=[B if m==G else m for m in col]
        for i,m in enumerate(col):
            use('glass' if m==G else 'body')
            face([side(s,x,stack(x)[j]) for x,j in [(a,i),(b,i),(b,i+1),(a,i+1)]],m,s*Y)
    use('body')
    # Lower longitudinal rails and floor, interrupted at wheel wells
    for l,r in [(-5.67,-3.41),(-2.19,2.79),(4.01,5.62)]:
        face([q(x,s*y,.29) for x,y in [(l,.55),(r,.55),(r,w(.29)),(l,w(.29))]],R,-Z)
    if level==2:return
    for a,b in [(-1.96,-.47),(-.47,1.02),(1.02,2.52),(-5.57,-3.61)]:
        # flush panel seals and inset paddle latches
        if level:seam(s,a,b,.455,1.44)
        x=(a+b)/2
        for z,d,h,m in [(1.328,.004,.044,B),(1.326,.007,.029,K),(1.341,.009,.014,M)]:
            quad(side(s,x,z,d),X*(.092 if m==B else .074),Z*h,m,Y*s)
    seam(s,4.38,5.46,.36 if s==1 else 1.25,3.135)
    if s==1:
        for x in [4.42,5.42]:
            grid([x-.037,x+.037],[.42,1.22,3.14],lambda a,z:side(s,a,z,.006),B,Y*s)
        box(side(s,4.51,1.285,.015),(.026,.016,.109),M)
    else:seam(s,4.29,5.51,.45,1.175)
    for x in [-5.43,-3.57,-1.91,.92,2.5,4.29,5.51]:
        for d,m in [(.006,B),(.009,A)]:
            quad(side(s,x,.549,d),X*(.076 if m==B else .061),Z*(.033 if m==B else .022),m,s*Y)
    if not level:
        for x in [-5.56,-3.52,-2.0,2.59,4.19,5.505]:
            quad(side(s,x,3.195,.007),X*.056,Z*.015,A,Y*s)
        for x in [-4.78,-4.19]:
            quad(side(s,x,.936,.005),X*.272,Z*.256,K,Y*s)
            for z in seq(8,.713,1.155):
                box(side(s,x,z,.011),(.261,.007,.009),M)
def seam(s,a,b,l,h):
    for x in [a,b]:
        grid([x-.007,x+.007],sorted(set([l,h]+[k for k in [.43,1.3,1.91,3.06] if l<k<h])),lambda x,z:side(s,x,z,.003),K,s*Y)
    for z in [l,h]:quad(side(s,(a+b)/2,z,.003),X*((b-a)/2-.007),Z*.007,K,s*Y)

def depth(e,z):
    if e==1:return spline([(.29,5.89),(.4,5.947),(.69,5.961),(.76,5.924),(1.11,5.955),(1.22,5.964),(1.7,5.95),(2.6,5.841),(3.16,5.765),(3.26,5.734),(3.35,5.67),(3.404,5.62)],z)
    return spline([(.29,5.91),(.39,5.947),(.61,5.961),(.73,5.947),(1.725,5.955),(2,5.98),(3.16,5.935),(3.35,5.851),(3.404,5.67)],z)
def end(e,t,z,d=0):
    v=abs(t);a=abs(edge(e));dx=depth(e,z)-a
    if v<=1:
        x=a+dx*(1-.31*v*v);y=v*.996
    else:
        th=(v-1)*pi/2
        x=a+dx*.69*cos(th);y=.996+(w(z)-.996)*sin(th)
    return q(e*(x+d),math.copysign(y,t),z)
def bandz(e,t):
    return (1.158+.062*min(1,t*t)) if e==1 else 1.93
def ends(e):
    ts=seq(detail(12,8,4),-1,1)
    for k in seq(detail(5,3,2),1,2)[1:]:ts=[-k]+ts+[k]
    def stack(t):
        b=bandz(e,t)
        if e==1:
            if level==2:return [.29,.69,b,3.16,3.404]
            return [.29,.39,.69,.76,1.11,b,b+.088,1.71,2.59,3.055,3.16,3.26,3.35,3.404]
        if level==2:return [.29,.61,b,3.16,3.404]
        return [.29,.39,.61,.73,1.725,b,b+.11,3.055,3.16,3.26,3.35,3.404]
    for a,b in zip(ts,ts[1:]):
        matsend=[U,U,G,U] if level==2 else ([U,U,U,P,P,B,G,G,G,B,U,U,U] if e==1 else [U,U,U,U,H,B,G,B,U,U,U])
        if max(abs(a),abs(b))>1.5:matsend=[B if m==G else m for m in matsend]
        for j,m in enumerate(matsend):
            use('glass' if m==G else 'body')
            face([end(e,t,stack(t)[i]) for t,i in [(a,j),(b,j),(b,j+1),(a,j+1)]],m,e*X)
        use('body')
        face([end(e,t,.29) for t in [a,b]]+[q(edge(e),end(e,t,.29).y,.29) for t in [b,a]],R,-Z)
def hull():
    for s in [-1,1]:sides(s);ends(s)
    quad(q(-.025,0,.29),X*5.645,Y*.55,K,-Z)
    grid([-5.67,-5.48,5.43,5.62],[-1,0,1],lambda x,y:q(x,y,3.404+(.022*(1-y*y) if -5.5<x<5.5 else 0)),U,Z)
    if level<2:
        for a in [-2.8,3.4]:lathe(q(a,0,.5),Y,[(-.827,.092),(.827,.092)],10,R)
        for s in [-1,1]:box(q(-.07,s*.49,.299),(5.5,.057,.072),B)
    # tapered air-conditioning unit
    sections=[(-3,.81,3.44),(-2.67,.974,3.567),(-2.36,.98,3.641),(.51,.98,3.641),(.91,.957,3.574),(1.31,.87,3.434)]
    if level==2:sections=[(x,y,3.65 if h>3.6 else h) for x,y,h in sections[::2]+sections[-1:]]
    rows=[[q(x,k*y,z) for k,z in [(-1,3.39),(-1,h-.043),(-.92,h),(.92,h),(1,h-.043),(1,3.39)]] for x,y,h in sections]
    join(rows,lambda i,j:B if j in [0,4] and i==2 else P)
    face(rows[0],P,-X);face(rows[-1],P,X)
    if level<2:
        for x in [-1.826,-.951,-.076]:
            lathe(q(x,0,3.641),Z,[(0,.371),(.009 if level else .003,.35)],detail(24,10,6),K)
            if not level:
                for r in [.157,.239,.318]:
                    lathe(q(x,0,3.647),Z,[(0,r+.006),(.001,r-.006)],24,M,False)
                for t in seq(12,0,T)[:-1]:
                    b=q(cos(t),sin(t),0)
                    quad(q(x,0,3.646)+b*.185,b*.168,b.cross(Z)*.012,M,Z)
                lathe(q(x,0,3.646),Z,[(0,.088),(.004,.08)],12,B)
        for x in [2.66,-4.4]:
            pad(q(x,0,3.445),(.39,.445,.052),P,.05,1)
            quad(q(x,0,3.499),X*.331,Y*.381,B,Z)


def wheels():
    for a in [-2.8,3.4]:
        for s in [-1,1]:
            use('wheel_'+('f' if a>0 else 'r')+('l' if s>0 else 'r'))
            p=q(a,s*1.06,.5);pivots[obj]=p;axis=s*Y
            n=detail(32,16,12)
            for off in ([0,-.332] if a<0 else [0]):
                pc=p+axis*off
                pr=[(-.148,.315),(-.155,.418),(-.145,.468),(-.11,.5)]
                if not level:
                    for h in [-.062,.012,.071]:pr.extend([(h-.006,.5),(h,.49),(h+.006,.5)])
                pr+=[(.11,.5),(.142,.477),(.155,.44),(.16,.38),(.156,.33),(.141,.31)]
                if off:pr=[(-.14,.32),(-.14,.47),(-.105,.5),(.105,.5),(.145,.459),(.14,.32)]
                if level==1:pr=[(-.136,.45),(-.111,.5),(.11,.5),(.15,.45),(.153,.312)]
                if level==2:pr=[(-.145,.5),(.143,.5),(.152,.311)]
                lathe(pc,axis,pr,n,R,False)
                face([pc+axis*pr[0][0]+pr[0][1]*(X*cos(t)+Z*sin(t)) for t in seq(n,0,T)[:-1]],B,-axis,False)
                if off:
                    face([pc+axis*.14+.32*(X*cos(t)+Z*sin(t)) for t in seq(n,0,T)[:-1]],B,axis,False)
                elif not level:
                    for t in seq(44,0,T)[:-1]:
                        for h in [-1,1]:
                            def tread(u,v):
                                ang=t+.027*u+.056*v*h
                                return pc+axis*h*(.079+.058*v)+(X*cos(ang)+Z*sin(ang))*[.5,.5,.483][round(v*2)]
                            grid([0,1],[0,.5,1],tread,K,X*cos(t)+Z*sin(t))
            d=.139 if a>0 else .038
            if level==2:
                face([p+axis*.152+.311*(X*cos(t)+Z*sin(t)) for t in seq(n,0,T)[:-1]],C,axis,False)
                continue
            pr=[(.141,.31),(.156,.327),(.167,.321),(.164,.302),(.15,.294),(.115,.286),(d,.259)]
            if level:pr=[pr[i] for i in [0,2,6]]
            lathe(p,axis,pr,n,C,False)
            lathe(p,axis,[(d-.067,.265),(d-.056,.261)],n,M)
            if not level:
                lathe(p,axis,[(d-.052,.228),(d-.039,.223)],24,M)
                box(p+X*.211+axis*(d-.029),(.037,.022,.075),B)
            lathe(p,axis,[(d,.169),(d+.007,.144),(d+.013,.122)],detail(24,12,5),C)
            for t in seq(10,0,T)[:-1]:
                b=X*cos(t)+Z*sin(t);c=-X*sin(t)+Z*cos(t)
                def pt(r,u,z):return p+b*r*cos(u)+c*r*sin(u)+axis*z
                if level:
                    face([pt(.139,-.266,d),pt(.263,-.2,d),pt(.263,.2,d),pt(.139,.266,d)],C,axis)
                else:
                    rows=[[pt(r,t1,h) for t1 in [-w,0,w]] for r,w,h in [(.153,.314159,d+.004),(.181,.299,d),(.221,.157,d-.005),(.244,.191,d-.005),(.26,.314159,d)]]
                    join(rows,C,axis)
                    lathe(p+axis*(d+.009)+b*.133,axis,[(-.012,.019),(.02,.018),(.025,.015)],6,M)
            lathe(p,axis,[(d+.007,.111),(.17,.102),(.192,.083)],detail(20,10,5),M)
            if not level:lathe(p,axis,[(.191,.078),(.2,.068)],20,C)
    use('body')
def seat(x,y,z,driver=False):
    # reclined, crowned backrest with a narrower separate head pad
    p=q(x,y,z);b=unit(X+.21*Z);a=b.cross(Y)
    if level==1 and not driver:
        box(p+Z*.76-X*.207,(.064,.212,.44),I,(b,Y,a))
        return
    def cushion(center,axes,rows,colors):
        u,v,k=axes
        row=[[center+k*h+u*(f*w)+v*(g*r) for f,g in [(1,.79),(1,-.79),(.68,-1),(-.78,-1),(-1,-.72),(-1,.72),(-.78,1),(.68,1)]] for h,w,r in rows]
        join(row,lambda i,j:colors[i],None,True)
        face(row[0],colors[0],-k,False);face(row[-1],colors[-1],k,False)
    cushion(p,(X,Y,Z),[(.329,.203,.192),(.395,.245,.219),(.453,.214,.195)],[B,I])
    r=p-X*.149+Z*.38
    cushion(r,(b,Y,a),[(0,.087,.186),(.52,.086,.222),(.68,.066,.177),(.745,.053,.148)],[I,I,U])
    cushion(r+a*.697,(b,Y,a),[(-.058,.09,.179),(.101,.091,.169),(.155,.065,.14)],[P,P])
    quad(r+a*.356-b*.088,Y*.143,a*.129,B,-b)
    quad(r+a*.433-b*.09,Y*.119,a*.006,M,-b)
    quad(r+a*.558+b*.085,Y*.148,a*.009,H,b)
    for s in [-1,1]:
        quad(r+a*.301+b*.089+Y*s*.147,Y*.005,a*.233,U,b)
    box(p+Z*.233,(.085,.088,.173),B)
    box(p+Y*(.22 if y<0 else -.22)+Z*.581,(.215,.025,.036),B)
def cabin():
    use('body')
    if level<2:
        box(q(-.889,0,1.324),(4.73,1.244,.058),I)
        box(q(4.722,-.418,.769),(.871,.805,.055),R)
        for i in range(4):
            box(q(4.86,.512+i*.21,.804-.148*i),(.474,.107,.047),M)
        if not level:
            for i in range(3):box(q(3.985+i*.208,-.09,1.254-.177*i),(.106,.424,.081),I)
        for i in range(10):
            x=3.434-.927*i
            for s in [-1,1]:
                for y in [.485,.963]:seat(x,s*y,1.382)
        seat(4.646,-.672,.824,True)
        for s in [-1,1]:
            box(q(-.855,s*.969,3.045),(4.748,.238,.089),I)
            if level==0:
                for i in range(11):
                    x=3.866-.91*i
                    for k in range(6):
                        h=seq(6,-1,1)
                        def curtain(j,v):
                            return q(x+h[j]*(.064+.068*(1-v)+.042*v*v),s*(1.183+.017*(-1)**j),1.934+v*1.135)
                        grid([k,k+1],[0,.36,1],curtain,U,Y*s)
                        grid([k,k+1],[0,.36,1],lambda j,v:curtain(j,v)-Y*s*.004,U,-Y*s)
                        grid([k,k+1],[.345,.38],lambda j,v:curtain(j,v)+Y*s*.003,H,Y*s)
            box(q(-.871,1.184*s,1.655),(4.766,.04,.263),I)
        pad(q(5.518,-.178,1.171),(.286,.992,.208),I,.094,2)
        pad(q(5.295,-.592,1.265),(.171,.523,.148),B,.081,1)
        if not level:
            cockpit()
            for s in [-1,1]:
                # upholstered window rails, reading lights and forward bulkhead
                box(q(-.879,s*1.149,1.943),(4.71,.066,.032),M)
                box(q(-.879,s*.71,3.071),(4.71,.033,.108),B)
                for j in range(10):
                    x=3.434-.927*j
                    quad(q(x,s*.878,2.955),X*.095,Y*.049,W,-Z)
            box(q(-.811,0,3.288),(4.86,1.166,.044),I)
            for s in [-1,1]:
                box(q(-.877,s*.217,1.386),(4.57,.012,.003),H)
                box(q(-.811,s*.555,3.241),(4.733,.024,.005),W)
            box(q(4.027,-.774,1.668),(.096,.421,.496),I)
            pad(q(4.088,-.742,2.194),(.082,.378,.065),B,.051,1)
            box(q(5.423,0,3.178),(.286,1.067,.072),B)
            pad(q(5.302,.621,1.404),(.177,.187,.04),B,.034,1)
            tube([q(5.45,.415,.923),q(5.45,.415,1.712),q(5.45,.485,1.815),q(5.45,1.14,1.815)],.022,C,8)
            for i in range(4):
                quad(q(4.86,.604+i*.21,.855-.148*i),X*.469,Y*.012,H,Z)
            box(q(5.125,-.97,1.389),(.058,.119,.08),I)
            for y in seq(4,-1.054,-.895):
                quad(q(5.064,y,1.389),Y*.011,Z*.043,B,-X)
            for a in [-1,1]:
                tube([q(5.062,-.672,1.348),q(5.04,-.672+a*.239,1.397)],.011,B,7)
                oval(q(5.04,-.672+a*.239,1.397),(.022,.043,.022),M,8,4)
    use('steering_wheel')
    p=pivots[obj];a=unit(-.65*X+Z);b=Y;c=a.cross(b)
    if level==2:
        tube([p+.218*(b*cos(t)+c*sin(t)) for t in seq(8,0,T)[:-1]],.02,B,3,True,a)
    else:
        tube([p+.218*(b*cos(t)+c*sin(t)) for t in seq(detail(28,12,6),0,T)[:-1]],.02,B,detail(7,4,3),True,a)
        lathe(p,a,[(-.36,.051),(-.06,.055),(.013,.097),(.037,.079)],detail(18,8,6),B)
        for t in [0,pi,pi/2]:
            u=b*cos(t)+c*sin(t)
            j=a.cross(u)
            if level:box(p+u*.14,(.072,.031,.012),M,(u,j,a))
            else:
                pad(p+u*.141,(.079,.036,.017),M,.014,1,(u,j,a))
                pad(p+u*.134+a*.015,(.053,.028,.008),B,.007,1,(u,j,a))
                for k in [-1,0,1]:
                    quad(p+u*(.134+k*.026)+a*.024,u*.006,j*.01,I,a)
        if not level:
            lathe(p,a,[(.03,.08),(.038,.081),(.044,.077)],24,M)
            lathe(p,a,[(.043,.074),(.055,.069),(.06,.048)],24,B)
    use('body')
def cockpit():
    b=Y;a=unit(-X+.674*Z);c=a.cross(b)
    center=q(5.327,-.672,1.604)
    pad(center-a*.094,(.331,.147,.086),B,.048,3,(b,c,a))
    pad(center-a*.023,(.297,.113,.022),M,.016,1,(b,c,a))
    pad(center-a*.013,(.287,.103,.015),K,.012,1,(b,c,a))
    pad(q(5.492,-.672,1.437),(.18,.338,.141),I,.064,2)
    tube([center+b*y-c*(.12-.063*abs(y/.32)**6)+a*.027 for y in seq(18,-.32,.32)],.014,B,6)
    for i,y in enumerate([-.892,-.761,-.583,-.452]):
        p=q(5.327,y,1.604)+a*.004
        r=.076 if i in [1,2] else .045
        lathe(p,a,[(-.022,r+.007),(.004,r+.005)],24,C)
        lathe(p,a,[(.002,r),(.007,r)],24,K)
        for j,t in enumerate(seq(20,-.74,3.882)):
            u=b*cos(t)-c*sin(t)
            quad(p+a*.009+u*(r-.009),u*(.007 if j%2==0 else .003),u.cross(a)*.0017,W if j>3 else D,a)
        u=b*cos(i+1)-c*sin(i+1)
        quad(p+a*.011+u*(r*.426),u*(r*.443),u.cross(a)*.0023,D,a)
        lathe(p,a,[(.009,.009),(.014,.008)],8,M)
    for s in [-1,1]:
        for j in range(3):
            quad(center+b*s*(.034+.023*j)+c*.089+a*.005,b*.007,c*.003,A if j==2 else W,a)
    pad(q(4.945,-1.138,1.181),(.514,.061,.308),I,.041,1)
    pad(q(4.805,-1.052,1.235),(.245,.038,.044),B,.024,1)
    tube([q(4.397,.43,.92),q(4.397,.43,1.77),q(4.39,.537,1.856),q(4.39,1.182,1.856)],.021,C,8)
    v=q(5.156,-.156,1.381)
    pad(v,(.158,.165,.079),I,.034,2,(b,c,a))
    quad(v+a*.08,b*.138,c*.081,K,a)
    quad(v+a*.081,b*.121,c*.067,B,a)
    for j in range(8):
        for k in range(4):
            quad(v+a*.082+b*(.099-.028*j)+c*(.04-.021*k),b*.009,c*.006,U if k+j>5 else M,a)
    for y in [-.965,-.39]:
        pad(q(5.378,y,1.457),(.114,.059,.089),B,.034,1)
    for y in [-.902,-.675,-.428]:
        for j in range(3):
            quad(q(5.63,y,1.38)+X*.015*j,X*.004,Y*.092,B,Z)
    for y in [-.094,-.037,.037,.094]:
        lathe(v+b*y+c*.117,a,[(.077,.021),(.096,.02),(.101,.016)],12,M)
    for i in range(6):
        pad(v+b*(-.114+i*.045)-c*.111+a*.084,(.017,.013,.008),D if i==0 else B,.006,1,(b,c,a))
    for y in seq(5,-.922,-.433):
        quad(q(5.124,y,1.317),Y*.031,Z*.012,M,-X)
    for y in [-.836,-.535]:
        box(q(5.114,y,.938),(.021,.047,.074),B)
    tube([q(4.835,-.326,.827),q(4.99,-.326,1.29)],.021,M)
    oval(q(4.99,-.326,1.29),(.045,.047,.058),B,8,4)


def fascia(e):
    def strip(l,r,h0,h1,mat,d=.01,n=8):
        grid(seq(n,l,r),[h0,h1],lambda t,z:end(e,t,z,d),mat,e*X)
    use('body')
    if e==1:
        strip(-.624,.624,2.755,3.077,B,.026)
        strip(-.59,.59,2.79,3.025,P,.033)
        if level<2:
            for t in [-.43,.585]:
                for off,rad,mat in [(0,.014,M),(-.033,.011,B)]:
                    tube([end(e,t+off,1.166,.047),end(e,t-.316+off,1.465,.044)],rad,mat,5)
                tube([end(e,k,z,.059) for k,z in zip(seq(6,t-.637,t+.022),seq(6,1.518,1.397))],.019,K,6)
        for s in [-1,1]:
            if level==2:
                box(q(6.052,1.508*s,2.548),(.113,.141,.324),U)
                tube([q(5.5,s*1.155,3.13),q(6.052,s*1.51,3.12),q(6.052,s*1.51,2.81)],.064,B,4)
                continue
            path=[q(5.504,s*1.161,3.135),q(5.583,s*1.356,3.164),q(5.851,s*1.49,3.179),q(6.016,s*1.512,3.141),q(6.066,s*1.512,3.059),q(6.066,s*1.512,2.731)]
            tube(path,.059,B,detail(10,6,4))
            p=q(6.052,s*1.508,2.548)
            pad(p,(.112,.141,.324),U,.09,detail(2,1,1))
            for z,h in [(.085,.19),(-.193,.067)]:
                quad(p-X*.114+Z*z,Y*.103,Z*h,M,-X)
            quad(p+X*.113+Z*.014,Y*.07,Z*.018,A,X)
            if not level:
                for z,h in [(.085,.19),(-.193,.067)]:
                    pad(p-X*.089+Z*z,(.022,.114,h+.012),B,.018,2)
                for h in [-.241,.243]:
                    quad(p+X*.1125+Z*h,Y*.063,Z*.006,M,X)
    else:
        strip(-.927,.927,.825,1.565,K,.018)
        if level==0:
            for k in [-1,1]:
                strip(k*.469,k*.805,.426,.501,B,.016,4)
                strip(k*.492,k*.783,.441,.487,D,.022,4)
                strip(k*.923,k*.942,.788,1.61,M,.019,1)
            for z in [.793,1.594]:
                strip(-.941,.941,z-.008,z+.008,M,.021,12)
        if level<2:
            for z in seq(9,.865,1.52):strip(-.9,.9,z-.012,z+.013,M,.028)
            strip(-.046,.046,.814,1.57,U,.032,2)
        strip(-.53,.53,3.064,3.12,D,.012)
    if e==1:
        strip(-.655,.655,.386,.686,K,.012)
        if not level:
            strip(-.714,.714,.343,.374,B,.011,14)
            for s in [-1,1]:
                for t in [.346,.602]:strip(s*t,s*(t+.019),.398,.667,B,.024,1)
        if level<2:
            for z in [.436,.512,.588,.655]:strip(-.629,.629,z-.009,z+.012,M,.026)
            strip(-.549,.549,.878,1.048,B,.016)
            for t in seq(19,-.509,.509):strip(t-.006,t+.006,.89,1.042,M,.018,1)
            for z in [.908,.971,1.031]:strip(-.55,.55,z-.008,z+.008,C,.024)
    z=.557 if e==1 else .518
    strip(-.312,.312,z-.117,z+.117,M,.032,6)
    strip(-.299,.299,z-.108,z+.108,K,.035,6)
    strip(-.246,.246,z-.084,z+.084,P,.039,4)
    use('lamps_front' if e>0 else 'lamps_rear')
    for s in [-1,1]:
        if e==1:
            ts=[.558,.569,.599,.659,.74,.839,.943,1.019,1.103,1.176,1.244,1.30,1.331,1.346]
            if level:ts=ts[::2]+ts[-1:]
            def lamp(t,v,d):
                l=.803-.039*sin((t-.55)*6)+.152*ease((t-.961)/.39)
                h=.915+.22*ease((t-.558)/.508)
                k=sqrt(max(.012,1-(1-sat(min((t-.558)/.06,(1.346-t)/.14)))**2))
                return end(1,s*t,mix(l,h,.5+(v-.5)*k),d)
            for l,h,m in [(0,.043,C),(.043,.095,B),(.095,.182,W),(.182,.945,K),(.945,1,M)]:
                if level and m in [C,B,M]:continue
                grid(ts,[l,h],lambda t,v:lamp(t,v,.008+.013*sin(pi*v)**.29),m,X)
            grid(ts[-5:],[.688,.851],lambda t,v:lamp(t,v,.025),A,X)
            for t,r in [(.735,.059),(.897,.085),(1.13,.049)]:
                p=lamp(t,.539,.02);a=unit(X+s*Y*(.20 if t<1 else .34))
                if level:
                    face([p+a*.009+(Z*cos(t)+Y*sin(t))*r for t in seq(8,0,T)[:-1]],W,a)
                else:
                    lathe(p,a,[(-.022,r),(.008,r),(.014,r*.917),(.012,r*.818),(.004,r*.754)],24,lambda i,j:B if i==0 else C,False)
                    lathe(p,a,[(.002,r*.78),(.011,r*.684),(.014,r*.609),(.02,r*.411),(.021,r*.287),(.024,0)],20,lambda i,j:M if i==0 else W if i!=3 else C,False)
                    for ang in seq(8,0,pi)[:-1]:
                        u=Y*s*cos(ang)+Z*sin(ang)
                        quad(p+u*(r*.874)+a*.015,u*.003,a.cross(u)*.007,W,a)
            fog=[.774,.796,.837,.99,1.107,1.186,1.222]
            for l,h,m in [(0,.115,C),(.115,.863,K),(.863,1,B)]:
                grid(fog,[l,h],lambda t,v:end(e,t*s,.407+.039*ease((t-.98)/.24)+.152*v+.052*ease((t-.77)/.25)*v,.014+.008*sin(v*pi)),m,X)
            grid(fog[2:6],[.31,.51],lambda t,v:end(e,t*s,.429+.034*ease((t-.98)/.24)+.183*v,.027),W,X)
        else:
            def tail(u,v,d):
                t=.953+.446*u-.069*sin(v*pi)
                z=.685+1.19*v+.096*(u-.5)
                return end(-1,s*t,z,d)
            vals=seq(7 if not level else 3)
            for l,h,m,d in [(0,.104,B,.016),(.104,.252,D,.019),(.252,.816,K,.021),(.816,.939,D,.019),(.939,1,B,.016)]:
                grid([l,h],vals,lambda u,v:tail(u,v,d),m,-X)
            for i,v in enumerate(seq(9,.092,.858)):
                grid([.306,.748],[v,v+.05],lambda u,v:tail(u,v,.029),A if i==8 else W if i==2 else D,-X)
    use('body')
def build(n=0):
    setup(n)
    for f in (hull,wheels,cabin,lambda:fascia(1),lambda:fascia(-1)):
        old=sum(len(v)-2 for arr in parts.values() for v,m,k in arr)
        f()
        print(f.__name__,sum(len(v)-2 for arr in parts.values() for v,m,k in arr)-old)
    return make_objects()

