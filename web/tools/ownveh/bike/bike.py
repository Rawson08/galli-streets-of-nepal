"""Himal 160. All modelling dimensions in metres. X nose, Y left, Z up."""
import os,sys,math,struct,json
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','BLENDER_THREADS']:
    os.environ[key]='4'
import bpy,bmesh,numpy as np
from math import sin,cos,pi,radians
from mathutils import Vector as V
from collections import defaultdict
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.threads_mode='FIXED'
scene.render.threads=4
X=V((1,0,0)); Y=V((0,1,0)); Z=V((0,0,1))
F=.7225; R=-.6475; fr=.3025; rr=.314
def steer(z):return F-.048-.445*(z-fr)
pivot={'body':(0,0,0),'fork_handlebar':(steer(.91),0,.91),'wheel_f':(F,0,fr),'wheel_r':(R,0,rr),'glass':(0,0,0),'lamps_front':(0,0,0),'lamps_rear':(0,0,0)}
parent={'wheel_f':'fork_handlebar','glass':'fork_handlebar','lamps_front':'fork_handlebar'}
for key in ['glass','lamps_front']:pivot[key]=pivot['fork_handlebar']
paint='paint'; al='chrome'; blk='black_plastic'; ru='rubber'; gl='glass'; st='interior'; wh='lamp_white'; red='lamp_red'; amb='lamp_amber'; iron='gunmetal'; gold='bronze'
palette={paint:('cf1823',.41,.24),al:('c3c9ce',.79,.24),blk:('242731',.15,.39),ru:('181a20',.01,.63),gl:('253647',.53,.14),st:('383841',.04,.58),wh:('d6f4ff',.32,.14),red:('ff091b',.33,.2),amb:('ff860d',.28,.22),iron:('50525a',.65,.35),gold:('be8c47',.66,.31)}
emit={wh:.52,red:.55,amb:.35}
mats={}
for name,(hx,m,r) in palette.items():
    col=tuple((b/255.)**2.2 for b in bytes.fromhex(hx))+(1.,)
    mat=mats[name]=bpy.data.materials.new(name)
    mat.diffuse_color=col;mat.metallic=m;mat.roughness=r;mat.use_nodes=True
    shader=mat.node_tree.nodes.get('Principled BSDF')
    for prop,value in [('Base Color',col),('Roughness',r),('Metallic',m),('Emission Color',col),('Emission Strength',emit.get(name,0))]:
        shader.inputs[prop].default_value=value
def L(h,m,f):return (h,m,f)[level]
def unit(v):return V(v).normalized()
def mesh(mat,vs,fs,angle=43,sub=0,creases=None):
    global num
    me=bpy.data.meshes.new(group)
    me.from_pydata(vs,[],fs)
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(group,me);scene.collection.objects.link(ob);me.materials.append(mats[mat])
    if sub:
        if creases:
            cr=me.attributes.new('crease_edge','FLOAT','EDGE')
            for e in me.edges:
                cr.data[e.index].value=creases(*e.vertices)
        mod=ob.modifiers.new('cage','SUBSURF');mod.levels=mod.render_levels=sub
        bpy.context.view_layer.objects.active=ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
    me.update()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.set_sharp_from_angle(angle=radians(angle))
    num+=sum(len(p.vertices)-2 for p in me.polygons)
    parts[node].append(ob)
    return ob
def loft(mat,rings,loop=False,**kw):
    k=len(rings[0]);n=len(rings)
    fs=[(i*k+j,i*k+(j+1)%k,((i+1)%n)*k+(j+1)%k,((i+1)%n)*k+j) for i in range(n if loop else n-1) for j in range(k)]
    if not loop:fs.extend([list(reversed(range(k))),list(range((n-1)*k,n*k))])
    return mesh(mat,[p for ring in rings for p in ring],fs,**kw)
def basis(d):
    a=unit(d)
    u=unit(a.cross(Z if abs(a.z)<.88 else Y))
    return u,a.cross(u)
def lat(mat,center,axis,profile,n,loop=False,angle=43):
    a=unit(axis);u,v=basis(a)
    ray=[u*cos(i*2*pi/n)+v*sin(i*2*pi/n) for i in range(n)]
    loft(mat,[[V(center)+a*h+d*r for d in ray] for h,r in profile],loop,angle=angle)
def rod(mat,a,b,r,t=None,n=None,edge=0):
    d=V(b)-V(a);l=d.length;t=r if t is None else t
    prof=[(0,r),(l,t)]
    if edge and hi:prof=[(0,r-edge),(edge,r),(l-edge,t),(l,t-edge)]
    lat(mat,a,d,prof,n or L(10,6,4),angle=51 if (n or 10)>6 else 38)
def axle(mat,c,r,width,n=None,axis=Y,edge=0):
    dv=unit(axis)*width*.5
    rod(mat,V(c)-dv,V(c)+dv,r,n=n or L(20,9,6),edge=edge)
def ring(mat,c,axis,r,inner,w,n=None):
    lat(mat,c,axis,[(-w/2,r),(w/2,r),(w/2,inner),(-w/2,inner)],n or L(40,20,10),True)
def pipe(mat,points,r,n=None):
    p=list(map(V,points));n=n or L(9,5,4);rings=[]
    for i,c in enumerate(p):
        a=unit(p[min(len(p)-1,i+1)]-p[max(0,i-1)])
        if i==0:u,v=basis(a)
        v=unit(a.cross(u));u=v.cross(a)
        radius=r[i] if isinstance(r,list) else r
        rings.append([c+radius*(u*cos(j*2*pi/n)+v*sin(j*2*pi/n)) for j in range(n)])
    loft(mat,rings,angle=56)
def panel(mat,pts,y,w=.014,bevel=0,axis=1):
    # outline in xz, xy or yz with a local offset at each corner
    def pt(a,b,c=0):
        return V([(y+c,a,b),(a,y+c,b),(a,b,y+c)][axis])
    xy=[pt(*p) for p in pts];avg=sum(xy,V())/len(xy)
    d=(X,Y,Z)[axis]*w
    use=bevel and hi
    rings=[[v+d*(.8 if use else 1) for v in xy],[v for v in xy]]
    if use:rings.insert(0,[v.lerp(avg,bevel)+d for v in xy])
    loft(mat,rings,angle=35)
def bolt(c,s,r=.008,mat=al,axis=Y):
    if hi:rod(mat,V(c)-s*axis*(.014 if axis==Y else .002),V(c)+s*axis*.005,r,n=6)
def section(mat,rows,shape=None,sharp=(),sub=None):
    # cross sections (station, half-breadth, bottom, top, lateral centre)
    if shape is None:shape=[(0,1),(.68,.97),(1,.72),(.92,.27),(.57,.04),(0,0)]
    full=shape+[(-y,z) for y,z in shape[-2:0:-1]];k=len(full)
    rings=[[(x,y*w+(cy[0] if cy else 0),b+(t-b)*z) for y,z in full] for x,w,b,t,*cy in rows]
    def crease(i,j):
        if i//k==j//k:return .52 if i//k in (0,len(rows)-1) else 0
        return .67 if min(i%k,k-i%k) in sharp else .08
    loft(mat,rings,sub=L(1,0,0) if sub is None else sub,creases=crease,angle=54)
def begin(name,part='body'):
    global group,node,last
    if group:counts[group]+=num-last
    last=num;group=name;node=part
def wheels(front):
    x,z,w,rad=(F,fr,.051,fr) if front else (R,rr,.068,rr)
    begin('wheels','wheel_f' if front else 'wheel_r')
    c=V((x,0,z)); n=L(56,28,12)
    profile=[(0,rad),(.37,rad-.003),(.71,rad-.011),(.91,rad-.024),(1,rad-.045),(.96,.239),(.82,.219),(.69,.211)]
    if mid:profile=[profile[i] for i in (0,2,4,7)]
    if far:profile=[(0,rad),(1,rad-.02),(.76,.196)]
    lat(ru,c,Y,[(q*w,r) for q,r in profile+[(-q,r) for q,r in profile[:0:-1]]],n,True,56)
    if hi:
        for s in [-1,1]:
            for q,r in [(.92,.235),(1,rad-.048)]:
                ring(ru,c+Y*w*s*q,Y,r,r-.002,.0018,44)
            # alternating swept tread ribs on rounded shoulder
            for i in range(30):
                a=2*pi*(i+(s==1)*.46)/30
                rings=[]
                for q,b,r in [(.12,0,rad-.00175),(.67,.11,rad-.0081),(.95,.074,rad-.025)]:
                    u=X*cos(a+b)+Z*sin(a+b);v=Y.cross(u)
                    p=c+Y*s*w*q+u*r
                    rings.append([p+u*h+v*j for h,j in [(-.006,-.006),(.0016,-.005),(.0016,.005),(-.006,.006)]])
                loft(blk,rings,angle=35)
    rim=[(-.84,.224),(-.84,.21),(-.57,.203),(.57,.203),(.84,.21),(.84,.224)]
    if far:rim=[(-.76,.216),(0,.192),(.76,.216)]
    if not far:lat(blk,c,Y,[(q*w,r) for q,r in rim],L(48,24,12),True)
    if not far:
        for s in [-1,1]:ring(paint,c+s*Y*w*.846,Y,.217,.213,.0016,48 if hi else 19)
    axle(iron,c,.018,.257 if front else .282,12 if not far else 5)
    axle(iron,c,.046,.13,L(24,10,6),edge=.004)
    for i in range(6):
        a=pi*i/3;u=X*cos(a)+Z*sin(a);v=Y.cross(u)
        def spoke(pts,width):
            loft(blk,[[c+u*r+v*d+Y*j*width for r,d in pts] for j in [-1,1]],angle=30)
        if far:spoke([(.032,-.017),(.21,.009),(.21,.039),(.032,.017)],.016)
        else:
            spoke([(.027,-.026),(.10,-.004),(.211,.041),(.206,.064),(.09,.026),(.031,.023)],.016)
            spoke([(.093,.009),(.206,-.037),(.204,-.056),(.074,-.008)],.012)
    if far:
        if front:axle(iron,c+.052*Y,.123,.006,7)
        return
    side=1 if front else -1;d=c+Y*side*(.064 if front else .073)
    r=.135 if front else .109
    ring(al,d,Y,r,r-.031,.006,L(40,18,8))
    axle(iron,d,.058,.01,L(24,10,6))
    for i in range(6):
        a=i*pi/3;u=X*cos(a)+Z*sin(a);v=Y.cross(u)
        p=d+u*.045
        rod(iron,p,d+u*(r-.021)+v*.02,.012,.009,6 if hi else 4)
        bolt(p+side*.005*Y,side)
    if hi:
        for i in range(36):
            a=i*pi/18;u=X*cos(a)+Z*sin(a)
            axle(blk,d+u*(r-.012-.006*(i%2))+Y*side*.003,.003,.0008,6)
    if not front:
        d=c+Y*.089
        ring(iron,d,Y,.109,.077,.011,L(36,16,8))
        for i in range(6):
            a=i*pi/3;u=X*cos(a)+Z*sin(a)
            rod(iron,d+u*.019,d+u*.092,.013,n=L(6,4,4))
            bolt(d+u*.058+Y*.011,1)
        axle(iron,d-.018*Y,.045,.045,12)
        if hi:
            for i in range(32):
                a=i*pi/16;u=X*cos(a)+Z*sin(a)
                rod(iron,d+.106*u,d+.114*u,.006,n=4)

def skin():
    begin('tank')
    tank=[(-.218,.078,.704,.771),(-.148,.108,.679,.842),(-.025,.158,.659,.959),(.083,.198,.649,1.001),(.195,.209,.66,.991),(.29,.166,.732,.938),(.344,.095,.78,.876)]
    section(paint,tank if not far else tank[::2],None if not far else [(0,1),(1,.66),(.75,0),(0,0)],(2,3),L(2,1,0))
    if not far:
        axle(iron,(.119,0,.987),.062,.012,24,Z)
        axle(al,(.119,0,.994),.051,.005,24,Z)
        axle(blk,(.119,0,.997),.036,.003,18,Z)
        if hi:
            panel(al,[(.099,-.015),(.14,-.015),(.14,.015),(.099,.015)],.998,.003,axis=2)
            for i in range(6):bolt((.119+.044*cos(i*pi/3),.044*sin(i*pi/3),.995),1,.003,iron,Z)
    begin('seat')
    simple=[(0,1),(1,.8),(.9,.05),(0,0)]
    seat=[(0,1),(.75,.99),(1,.75),(.94,.13),(0,0)]
    section(blk,[(-.864,.06,.856,.904),(-.738,.142,.775,.905),(-.511,.161,.676,.856),(-.269,.123,.617,.798),(-.12,.086,.65,.782)],simple,(1,2))
    section(ru,[(-.517,.128,.8,.889),(-.453,.149,.758,.875),(-.371,.156,.731,.809),(-.255,.135,.705,.806),(-.163,.107,.737,.827),(-.098,.086,.756,.86)],seat if not far else simple,(2,))
    section(st,[(-.799,.087,.861,.926),(-.711,.137,.816,.94),(-.536,.153,.79,.919),(-.462,.14,.8,.89)],seat if not far else simple,(2,))
    for s in (-1,1):
        def side(mat,pts,w=.014,b=.09):panel(mat,[(x,z,s*y) for x,z,y in pts],0,-s*w,b)
        # knife edge tail cowl, tank extensions, knee panel
        side(paint,[(-.865,.887,.066),(-.716,.878,.144),(-.526,.813,.165),(-.343,.718,.14),(-.506,.708,.15),(-.751,.812,.132)],.038)
        side(iron,[(-.50,.702,.145),(-.317,.756,.137),(-.111,.738,.115),(-.042,.66,.127),(-.248,.524,.134)],.027)
        if not far:side(blk,[(-.164,.737,.122),(.014,.838,.167),(.25,.827,.199),(.184,.628,.17),(.05,.584,.146)],.023)
        if far:side(paint,[(-.095,.789,.159),(.111,.9,.209),(.34,.821,.178),(.25,.616,.197)],.026)
        else:
            # Swept tank wing with an undercut along the lower ridge
            rows=[(-.095,.794,.79,.785,.158),(-.015,.849,.822,.787,.193),(.118,.884,.846,.779,.222),(.205,.884,.839,.756,.23),(.252,.87,.826,.627,.226),(.315,.851,.818,.746,.203),(.353,.827,.822,.812,.18)]
            loft(paint,[[(x,s*(w-.035),a-.019),(x,s*(w-.014),a),(x,s*w,b),(x,s*(w-.021),c),(x,s*(w-.049),c+.008)] for x,a,b,c,w in rows],sub=1 if hi else 0,creases=lambda a,b:.81 if a%5==b%5 else .34)
        if far:continue
        side(blk,[(.249,.773,.202),(.36,.81,.168),(.305,.616,.154),(.244,.58,.17)],.03)
        side(blk,[(-.127,.746,.14),(.008,.786,.194),(.18,.742,.215),(.077,.605,.157),(-.089,.675,.144)],.023)
        side(al,[(-.064,.76,.178),(.016,.774,.201),(.166,.74,.217),(.035,.734,.202)],.008)
        if hi:
            side(iron,[(-.063,.741,.177),(.038,.723,.197),(.131,.729,.212),(.053,.646,.182)],.012)
            for j in range(4):
                x=.005+j*.023;z=.71-j*.006;y=.192+.003*j
                side(blk,[(x-.014,z+.006,y),(x+.009,z+.006,y+.004),(x+.038,z-.029,y),(x+.024,z-.029,y-.002)],.01)
            for x,z,y in [(-.295,.713,.153),(-.225,.633,.152),(.219,.794,.229),(.255,.674,.214),(-.11,.714,.144)]:
                bolt((x,s*y,z),s,.006)
            side(blk,[(-.187,.574,.12),(-.309,.586,.139),(-.416,.541,.114),(-.428,.432,.096),(-.153,.411,.11)],.034)
            side(iron,[(-.324,.543,.142),(-.352,.545,.142),(-.36,.457,.126),(-.331,.449,.132)],.02)
        side(blk,[(-.425,.695,.15),(-.254,.711,.144),(-.129,.69,.134),(-.264,.603,.145)],.014)
        side(al,[(-.723,.855,.147),(-.538,.802,.169),(-.434,.746,.154),(-.602,.802,.167)],.02)
        pipe(iron,[(-.789,.116*s,.932),(-.762,.111*s,.895),(-.721,.084*s,.852)],.017,7)
        rod(iron,(-.509,.162*s,.882),(-.492,.124*s,.792),.019,n=7)
        side(iron,[(-.451,.817,.14),(-.553,.931,.185),(-.762,.967,.151),(-.826,.924,.088),(-.718,.932,.153),(-.552,.89,.18)],.025)
        if hi:
            for j in range(3):
                x=-.34+.042*j
                side(iron,[(x,.68,.153),(x+.018,.684,.153),(x+.058,.642,.147),(x+.044,.638,.149)],.008)
            for j in range(3):
                z=.656+j*.034
                side(iron,[(.264,z,.194),(.313,z+.018,.174),(.317,z+.029,.177),(.262,z+.012,.195)],.007)
            side(blk,[(.006,.813,.203),(.114,.845,.226),(.262,.822,.23),(.147,.81,.23)],.006)
            side(al,[(.103,.834,.23),(.25,.821,.234),(.144,.824,.234)],.013)
            pipe(st,[(-.445,s*.141,.854),(-.37,s*.147,.8),(-.25,s*.128,.794),(-.169,s*.105,.813)],.0025,5)
    begin('tail')
    if not far:section(blk,[(-.911,.078,.806,.843),(-.791,.12,.779,.89),(-.707,.116,.775,.873)],simple,(1,))
    begin('brake_light','lamps_rear')
    section(red,[(-.919,.069,.832,.864),(-.866,.104,.818,.88),(-.735,.131,.799,.84)],simple,(1,))
    begin('carrier')
    panel(blk,[(-.755,.81),(-.884,.785),(-1.025,.581),(-.992,.557),(-.834,.728)],-.053,.106)
    if far:panel(paint,[(-.106,.633),(.106,.633),(.106,.729),(-.106,.729)],-1.018,.069,axis=0)
    if not far:
        panel(blk,[(-.922,.723),(-1.005,.705),(-1.005,.641),(-.954,.646)],-.059,.118)
        if hi:
            for s in [-1,1]:
                bolt((-1.018,.088*s,.711),-1,.006,al,X)
                rod(blk,(-.839,s*.064,.797),(-.893,s*.064,.764),.014)
        for mat,w,x,h in [(blk,.115,-1.012,.057),(paint,.106,-1.018,.048)]:
            panel(mat,[(-w,-h+.681),(w,-h+.681),(w,h+.681),(-w,h+.681)],x,.012,axis=0)
        panel(red,[(-.053,.586),(.053,.586),(.053,.611),(-.053,.611)],-1.019,.016,axis=0)
def fender(front):
    if far and not front:return
    begin('fenders','fork_handlebar' if front else 'body')
    x,z,r,w=(F,fr,.327,.063) if front else (R,rr,.342,.082)
    a,b=(43,154) if front else (65,139)
    rings=[];n=L(15,8,4)
    for j in range(n+1):
        t=radians(a+(b-a)*j/n)
        u=X*cos(t)+Z*sin(t)
        width=w*(.72+.28*sin(pi*j/n))
        profile=[(-1,-.036),(-.76,-.006),(0,.008),(.76,-.006),(1,-.036),(.83,-.04),(.59,-.012),(0,-.003),(-.59,-.012),(-.83,-.04)]
        if not hi:profile=[(-1,-.025),(0,.012),(1,-.025),(0,-.002)]
        rings.append([V((x,0,z))+u*(r+h)+Y*q*width for q,h in profile])
    loft(paint if front else blk,rings)
    if not front:
        for s in [-1,1]:
            panel(blk,[(-.555,.624),(-.492,.608),(-.422,.394),(-.458,.367),(-.51,.544)],s*.073,s*.031,.12)
            bolt((-.458,s*.129,.375),s,.011)
    if front and not far:
        for s in [-1,1]:
            panel(blk,[(.515,.513),(.645,.589),(.662,.572),(.614,.406),(.585,.398)],s*.071,-s*.012,.12)
            bolt((.601,s*.074,.439),s)
def chassis():
    begin('frame')
    for s in [-1,1]:
        y=s*.104
        pipe(blk,[(.33,y*.4,.815),(.318,y,.603),(.229,y,.247),(-.099,y,.233),(-.203,y,.4),(-.164,y,.703),(.33,y*.4,.815)],.023)
        if not far:pipe(iron,[(-.17,y,.38),(-.354,y,.606),(-.668,y,.823)],.019)
        if not far:
            rod(blk,(-.18,y,.587),(-.528,y,.745),.016)
            rod(blk,(-.162,y,.372),(.336,y,.801),.023)
        panel(iron,[(-.674,.288),(-.668,.349),(-.16,.435),(-.126,.347)],s*.102,s*.029,.08)
        if not far:axle(iron,(-.166,s*.132,.38),.047,.026,L(14,8,5),edge=.005)
        if not far:
            for x,z in [(R,rr),(-.166,.38)]:
                axle(al,(x,s*.139,z),.025,.015,12)
                bolt((x,s*.148,z),s,.016,iron)
        begin('suspension')
        a=V((-.599,s*.137,.349));b=V((-.442,s*.145,.714));d=b-a
        rod(iron,a,b,.027,.034)
        if not far:
            rod(al,a+d*.1,a+d*.45,.021)
            rod(gold,a+d*.23,a+d*.32,.038)
            rod(gold,a+d*.85,a+d*.92,.036)
            u,v=basis(d)
            if hi:
                pts=[a+d*(.32+.54*j/87)+.034*(u*cos(j*.59)+v*sin(j*.59)) for j in range(88)]
                pipe(paint,pts,.007,6)
            else:
                for j in range(6):rod(paint,a+d*(.33+j*.09),a+d*(.371+j*.09),.04,n=6)
            for p in [a,b]:axle(iron,p,.031,.047,10); bolt(p+Y*s*.024,s,.014)
        begin('controls')
        rod(ru,(-.14,s*.15,.42),(-.14,s*.25,.42),.019)
        if not far:
            panel(al,[(-.273,.526),(-.158,.482),(-.114,.384),(-.153,.351)],s*.155,-s*.032,.15)
            pipe(iron,[(-.237,s*.116,.553),(-.45,s*.166,.485),(-.358,s*.125,.649)],.014)
            rod(ru,(-.45,s*.159,.485),(-.45,s*.236,.503),.016)
            pipe(al,[(-.144,s*.169,.403),(-.088,s*.172,.38),(.012,s*.17,.394),(.012,s*.212,.394)],.009)
            if hi:
                for j in range(6):axle(blk,(-.14,s*(.171+j*.013),.42),.021,.005,10)
                bolt((-.17,s*.158,.44),s)
        begin('frame')
    if not far:
        if hi:
            panel(iron,[(-.623,.435),(-.558,.426),(-.531,.378),(-.566,.349),(-.642,.394)],-.051,-.047,.12)
            axle(gold,(-.594,-.101,.404),.025,.013,14,edge=.002)
            bolt((-.594,-.107,.404),-1,.009)
            pipe(ru,[(-.582,-.09,.418),(-.527,-.097,.42),(-.237,-.099,.437),(-.144,-.113,.471)],.006,6)
        begin('chain')
        for s in [-1,1]:
            rod(blk,(R,.089,rr+.115*s),(-.118,.089,.38+.051*s),.012,n=6)
            if hi:
                for j in range(26):
                    t=j/26
                    axle(iron,(R+.53*t,.102,(1-t)*(rr+.115*s)+t*(.38+.051*s)),.006,.009,6)
        panel(blk,[(-.721,.421),(-.62,.466),(-.173,.473),(-.161,.439),(-.594,.439)],.07,.045)
        # retracted stand
        pipe(iron,[(-.14,.123,.264),(-.217,.165,.225),(-.444,.174,.205)],.013)
        axle(blk,(-.444,.174,.205),.029,.013,10,Z)
def engine():
    begin('engine')
    axle(iron,(.012,0,.37),.143,.268,L(28,12,7),edge=.012)
    if not far:axle(blk,(-.105,0,.396),.105,.277,L(20,9,6),edge=.01)
    a=V((.049,0,.424));d=unit((.238,0,1))
    rod(blk,a,a+.224*d,.103,.108,L(10,8,5))
    rod(iron,a+.19*d,a+.253*d,.115,.113,L(10,8,5),.009)
    for s in [-1,1]:
        y=.14*s
        axle(blk,(.047,y,.368),.104,.045,L(24,12,6),edge=.006)
        if far:continue
        axle(iron,(.047,.163*s,.368),.086,.017,L(24,12,6),edge=.006)
        axle(blk,(.047,.171*s,.368),.061,.009,L(24,12,6))
        axle(iron,(-.081,y,.404),.058,.028,L(16,8,6),edge=.005)
        if hi:
            axle(iron,(.047,.178*s,.368),.039,.009,24,edge=.003)
            axle(blk,(.047,.183*s,.368),.029,.004,18)
            for j in range(5):
                u=V((cos(j*2*pi/5),0,sin(j*2*pi/5)))
                p=V((.047,.177*s,.368))
                rod(iron,p+.028*u,p+.054*u,.005,.002,5)
            bolt((.047,.185*s,.368),s,.014,iron)
            for j in range(6):
                t=j*pi/3
                bolt((-.081+.047*cos(t),s*.154,.404+.047*sin(t)),s,.0045)
            for j in range(3):
                z=.572+j*.014
                rod(iron,(.018,s*.121,z),(.168,s*.121,z),.006,n=6)
            axle(iron,(.021,s*.12,.53),.021,.032,12,edge=.003)
            bolt((.021,s*.136,.53),s,.012)
            ring(iron,(.047,.176*s,.368),Y,.059,.053,.003,28)
            for j in range(9):
                t=j*2*pi/9
                bolt((.047+.094*cos(t),s*.162,.368+.094*sin(t)),s,.006)
            axle(blk,(.11,s*.113,.615),.042,.013,18)
            for j in [-1,1]:bolt((.11+.024*j,s*.12,.615),s)
            pipe(ru,[(-.116,.115*s,.438),(-.058,s*.135,.513),(-.044,s*.145,.595),(-.012,s*.112,.667)],.01)
            pipe(iron,[(.131,s*.12,.362),(.205,s*.13,.403),(.228,s*.124,.48),(.175,s*.121,.595)],.008)
    if not far:
        for j in range(L(10,6,0)):
            p=a+(.043+j*L(.016,.027,0))*d
            rod(iron if j%3 else al,p,p+d*.006,.119,n=L(12,8,5))
        panel(blk,[(.246,.629),(.33,.625),(.277,.465),(.224,.482)],-.132,.264,.09)
        if hi:
            for j in range(7):
                z=.478+j*.02
                rod(iron,(.291+j*.006,-.123,z),(.291+j*.006,.123,z),.005,n=6)
    section(blk,[(-.153,.088,.187,.25),(.08,.154,.171,.268),(.226,.144,.204,.304),(.27,.113,.263,.32)],[(0,1),(1,.94),(.83,.12),(0,0)],(1,2))
    if not far:
        for s in [-1,1]:panel(paint,[(-.036,.183),(.242,.303),(.197,.223),(.088,.186)],s*.144,-s*.019,.12)
    begin('exhaust')
    path=[(.201,-.056,.578),(.299,-.062,.516),(.329,-.06,.405),(.298,-.061,.29),(.233,-.074,.218),(.113,-.106,.201),(-.135,-.149,.204),(-.345,-.195,.256)]
    pipe(gold,path,.026)
    a=V((-.285,-.187,.239));b=V((-.811,-.212,.421));d=unit(b-a)
    rod(blk,a,b,.057,.083,L(16,9,5),.007)
    if far:return
    rod(iron,b-d*.036,b+d*.012,.084,.071,12)
    rod(al,b+d*.01,b+d*.022,.052,.048,14)
    rod(ru,b+d*.02,b+d*.024,.037,n=16)
    panel(iron,[(-.777,.475),(-.418,.326),(-.302,.221),(-.551,.267),(-.74,.348)],-.268,.064,.14)
    if hi:
        pipe(iron,[(-.461,-.162,.497),(-.501,-.193,.437),(-.576,-.211,.383)],.017)
        panel(blk,[(-.726,.416),(-.468,.314),(-.405,.269),(-.648,.335)],-.273,.018,.13)
        panel(al,[(-.748,.454),(-.462,.336),(-.395,.289),(-.688,.405)],-.272,.009,.12)
        for x,z in [(-.714,.369),(-.439,.281)]:bolt((x,-.268,z),-1)
        for j in range(4):rod(iron,a+d*(.014+j*.015),a+d*(.022+j*.015),.06,n=12)

def front_end():
    def point(z,s):return (steer(z),.103*s,z)
    begin('fork','fork_handlebar')
    for s in [-1,1]:
        axle(iron,(F,s*.101,fr),.038,.048,L(16,8,5),edge=.007)
        rod(iron,(F,s*.102,fr),point(.388,s),.036,.032)
        rod(blk,point(.317 if not far else .29,s),point(.645,s),.036,.031)
        rod(al,point(.638,s),point(.97,s),.022)
        if not far:
            rod(ru,point(.613,s),point(.648,s),.035)
            rod(gold,point(.935,s),point(.984,s),.027)
            bolt((F,.126*s,fr),s,.018)
            if s==1:
                axle(iron,(.613,.075,.357),.048,.06,10)
                pipe(ru,[(.618,.089,.367),(.524,.109,.526),(.49,.126,.671),(.394,.119,.875),(.354,.184,1.02)],.006,6)
    for z in ([.928] if far else [.716,.928]):rod(blk,point(z,-1),point(z,1),.034)
    if mid:axle(gold,(.598,.114,.369),.036,.029,6)
    if hi:
        for s in [-1,1]:
            rod(iron,(.637,s*.105,.377),(.607,s*.106,.453),.034,.032,12)
            bolt((.632,s*.14,.401),s,.009)
            rod(blk,(F,s*.126,fr),(F,s*.134,fr),.019,n=12)
            bolt((F,s*.134,fr),s,.012)
        panel(iron,[(.653,.422),(.58,.406),(.562,.322),(.606,.303),(.646,.338)],.064,.049,.18)
        panel(gold,[(.611,.409),(.576,.396),(.569,.34),(.606,.317),(.631,.346)],.112,.014,.16)
        for z in [.35,.386]:
            axle(iron,(.598,.126,z),.016,.011,12,edge=.002)
            bolt((.598,.132,z),1,.008)
        pipe(ru,[(.583,.08,.402),(.513,.081,.458),(.544,.099,.567)],.0055,7)
    begin('bars','fork_handlebar')
    for s in [-1,1]:
        pipe(iron,[point(.941,s),(.354,s*.144,1.029),(.301,s*.226,1.07),(.244,s*.352,1.07)],.016)
        rod(ru,(.294,.245*s,1.07),(.246,.355*s,1.07),.021)
        if far:axle(blk,(.305,s*.224,1.07),.03,.047,4)
        if not far:
            rod(iron,(.246,.355*s,1.07),(.24,.3668*s,1.07),.018)
            rod(blk,(.316,.197*s,1.068),(.294,.247*s,1.068),.032,n=12)
            pipe(al,[(.325,s*.223,1.07),(.35,s*.261,1.066),(.302,s*.366,1.056)],.007)
            if hi:
                axle(red,(.288,.224*s,1.08),.01,.023,8)
                pipe(ru,[(.31,s*.199,1.07),(.271,s*.155,.997),(.289,s*.09,.964),(.351,s*.058,.923)],.006,7)
        # low, outboard mirrors
        pipe(blk,[(.328,.211*s,1.069),(.387,.237*s,1.015),(.421,.286*s,1.017)],.009)
        outline=[(.254,.999),(.275,1.061),(.366,1.076),(.375,1.01),(.34,.982)]
        panel(blk,[(y*s,z,-.25*y) for y,z in outline],.491,.042,.18,0)
        if not far:panel(gl,[(s*(.316+(y-.316)*.86),1.03+(z-1.03)*.8,-.25*y) for y,z in outline],.488,.016,.07,0)
    if hi:
        for s in [-1,1]:
            axle(blk,(.339,s*.185,1.042),.024,.037,12,Z)
            axle(iron,(.339,s*.185,1.06),.025,.006,12,Z)
            bolt((.339,s*.185,1.063),1,.009,al,Z)
            for j in range(8):
                t=j/9
                p=V((.294-.048*t,s*(.245+.11*t),1.07))
                axle(blk,p,.022,.003,9,(-.048,s*.11,0))
    if not far:
        panel(blk,[(-.094,.953),(-.076,1.036),(.076,1.036),(.094,.953)],.389,.058,.12,0)
        panel(gl,[(-.081,.966),(-.064,1.027),(.064,1.027),(.081,.966)],.386,.008,axis=0)
        if hi:
            for i in range(9):panel(wh,[(-.066+i*.011,1.012),(-.058+i*.011,1.012),(-.058+i*.011,1.017),(-.066+i*.011,1.017)],.385,.003,axis=0)
    begin('mask','fork_handlebar')
    section(blk,[(.424,.095,.775,.974),(.488,.147,.699,.95),(.565,.121,.663,.888),(.634,.065,.701,.843)],[(0,1),(.85,.91),(1,.58),(.47,.08),(0,0)],(2,))
    if far:rod(blk,(.464,0,.904),(.557,0,.948),.069,n=5)
    if not far:
        panel(blk,[(-.093,.916),(-.077,1.014,-.066),(.077,1.014,-.066),(.093,.916),(0,.865,.103)],.515,-.083,.05,0)
    begin('visor','glass')
    panel(gl,[(-.128,.916,.062),(-.102,1.044,-.02),(0,1.069,.012),(.102,1.044,-.02),(.128,.916,.062),(0,.85,.138)],.49,.018,.11,0)
    begin('optic','lamps_front')
    axle(iron,(.621,0,.764),.071,.047,L(20,10,6),X,edge=.006)
    if not far:axle(gl,(.644,0,.764),.061,.012,L(20,10,6),X)
    axle(wh,(.652,0,.764),.04,.01,L(20,10,6),X,edge=.004)
    if hi:
        ring(al,(.651,0,.764),X,.056,.05,.004,32)
        ring(blk,(.656,0,.764),X,.043,.037,.005,32)
        for k in [-1,1]:
            rod(iron,(.624,.057*k,.715),(.584,.087*k,.751),.012)
    for s in [-1,1]:
        begin('mask','fork_handlebar')
        panel(paint,[(.442,.924,-s*.044),(.521,.942),(.582,.854,-s*.023),(.583,.758,-s*.042),(.525,.678,-s*.077),(.496,.824,-s*.012)],s*.151,-s*.035,.12)
        if not far:panel(iron,[(.49,.91),(.527,.925),(.57,.857,-s*.018),(.519,.882)],s*.153,-s*.011,.08)
        begin('optic','lamps_front')
        panel(wh,[(s*y,z,x) for y,z,x in [(.008,.844,.637),(.132,.911,.58),(.102,.847,.62),(.036,.817,.649)]],0,-.022,.135,0)
        if not far:
            panel(wh,[(s*y,z,x) for y,z,x in [(.106,.848,.604),(.078,.75,.621),(.082,.81,.625)]],0,-.015,axis=0)
            for fore in [True,False]:
                begin('signals','lamps_front' if fore else 'lamps_rear')
                x,z=(.493,.868) if fore else (-.873,.758)
                k=1 if fore else -1
                rod(blk,(x,s*.043,z),(x,s*.186,z+.01),.012,.009)
                rod(blk,(x,s*.165,z+.01),(x,s*.235,z+.021),.024,.014,8)
                rod(amb,(x+k*.016,s*.17,z+.01),(x+k*.016,s*.233,z+.021),.015,.01,8)
def build(i):
    global level,hi,mid,far,parts,group,last,num,counts
    level=i;hi,mid,far=(i==j for j in range(3))
    parts=defaultdict(list);group='';last=num=0;counts=defaultdict(int)
    for f in [True,False]:wheels(f);fender(f)
    skin();chassis();engine();front_end();begin('')
    print('LOD',level,num,dict(counts),flush=True)
def studio():
    world=scene.world=bpy.data.worlds.new('studio');world.use_nodes=True
    bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.55,.62,.74,1);bg.inputs[1].default_value=.46
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.002))
    ground=bpy.context.object;mat=bpy.data.materials.new('floor');mat.diffuse_color=(.155,.175,.206,1);ground.data.materials.append(mat)
    for xyz,w,size,col in [((1,-3,4),340,3,(1,.93,.865)),((-2,2,3),470,2.2,(.85,.91,1)),((3,2,1.5),170,2.5,(1,1,1)),((-3,-2,1.7),130,2,(1,.98,.96))]:
        data=bpy.data.lights.new('softbox','AREA');data.energy=w;data.shape='DISK';data.size=size;data.color=col
        ob=bpy.data.objects.new('softbox',data);scene.collection.objects.link(ob);ob.location=xyz;ob.rotation_euler=(-V(xyz)).to_track_quat('-Z','Y').to_euler()
    cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));scene.collection.objects.link(cam);scene.camera=cam
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.max_bounces=3;scene.view_settings.exposure=-.64
    scene.cycles.use_denoising=True;scene.cycles.samples=int(sys.argv[3])
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
    return cam
def render(run):
    cam=studio();w=int(sys.argv[2]);h=w*2//3
    sheet=np.ones((h*3+16,2*w+8,4),np.float32)*.018
    sheet[:,:,3]=1
    for idx,(direction,focus,scale) in enumerate([((3.5,-4,1.55),(0,0,.529),2.34),((0,-1,0),(0,0,.552),2.29),((-3.6,4,1.42),(-.025,0,.528),2.38),((0,0,1),(0,0,.5),2.28),((.8,-4,1.4),(.055,-.09,.565),1.32),((2.8,3.5,.97),(.585,0,.385),1.14)]):
        cam.data.type='ORTHO' if idx in [1,3] else 'PERSP'
        cam.data.ortho_scale=scale;cam.data.lens=72
        cam.location=V(focus)+unit(direction)*scale*2
        cam.rotation_euler=(-V(direction)).to_track_quat('-Z','Y').to_euler()
        if idx==3:cam.rotation_euler=(0,0,0)
        scene.render.resolution_x=w;scene.render.resolution_y=h
        scene.render.filepath=os.path.abspath(run+'/view%d.png'%idx)
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(scene.render.filepath)
        im.colorspace_settings.name='Non-Color'
        px=np.empty(w*h*4,np.float32);im.pixels.foreach_get(px)
        x=(idx%2)*(w+8);y=(2-idx//2)*(h+8)
        sheet[y:y+h,x:x+w]=px.reshape(h,w,4)
        bpy.data.images.remove(im)
    im=bpy.data.images.new('sheet',2*w+8,3*h+16,float_buffer=True);im.pixels.foreach_set(sheet.ravel())
    scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=95
    scene.view_settings.exposure=0;scene.view_settings.view_transform='Raw';scene.view_settings.look='None'
    im.save_render(os.path.abspath(run+'/sheet.jpg'),scene=scene)
if __name__=='__main__':
    if sys.argv[1]=='export':
        from pack import export
        for i,key in enumerate(['high','mid','far']):
            build(i);export(parts,pivot,parent,mats,emit,key)
            bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
    else:
        build(int(sys.argv[4]) if len(sys.argv)>4 else 0)
        render(sys.argv[1])
