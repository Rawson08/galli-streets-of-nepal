"""Renders the insides of 28 kinds of shop (each also as a picture of depth: shopN_d.png, white = stands out most), 12 counters and the heaps of fruit, as pictures for the game. python -I (bpy) tools/bake_life_shops.py <work folder> [names,comma]"""
import bpy,sys,math,random,json
from mathutils import Matrix
O=sys.argv[1];ONLY=sys.argv[2].split(',') if len(sys.argv)>2 else None;R=random.Random(5);CELLS=json.load(open(O+'/cells.json'));AW,AH=CELLS['W'],CELLS['H']
mats={};imgs={}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);mats.clear();imgs.clear();s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=56;s.cycles.use_denoising=True
    try:
        p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
        for d in p.devices:d.use=d.type=='OPTIX'
        s.cycles.device='GPU'
    except Exception as e:print('cpu',e)
    s.view_settings.view_transform='Standard';w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,.97,.92,1);w.node_tree.nodes['Background'].inputs[1].default_value=.27;return s
def img(n):
    if n not in imgs:imgs[n]=bpy.data.images.load(f'{O}/{n}.png')
    return imgs[n]
def mat(col=(.8,.8,.8),rough=.6,metal=0,tex=None,alpha=False,emit=0,glass=False):
    k=(tuple(round(c,3) for c in col),rough,metal,tex,alpha,emit,glass)
    if k in mats:return mats[k]
    m=bpy.data.materials.new('m');m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if glass:b.inputs['Alpha'].default_value=.16;b.inputs['Roughness'].default_value=.05
    if emit:b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=emit
    if tex:
        i=t.nodes.new('ShaderNodeTexImage');i.image=img(tex);t.links.new(i.outputs[0],b.inputs['Base Color'])
        if alpha:t.links.new(i.outputs[1],b.inputs['Alpha'])
    mats[k]=m;return m
def mesh(V,F,m,uv=None,smooth=False,loc=(0,0,0),rz=0):
    d=bpy.data.meshes.new('x');d.from_pydata(V,[],F);d.materials.append(m)
    if uv:
        l=d.uv_layers.new();k=0
        for p in d.polygons:
            for i in p.loop_indices:l.data[i].uv=uv[k];k+=1
    if smooth:
        for p in d.polygons:p.use_smooth=True
    o=bpy.data.objects.new('x',d);o.location=loc;o.rotation_euler[2]=rz;bpy.context.scene.collection.objects.link(o);return o
# x right, z up, camera looks along +y; a box stands on z, its front at y
def box(x,y,z,w,d,h,m,lab=None,rz=0):
    V=[(a*w-w/2,b*d-d/2,c*h) for a in(0,1) for b in(0,1) for c in(0,1)];F=[(0,4,5,1),(6,2,3,7),(2,0,1,3),(4,6,7,5),(1,5,7,3),(2,6,4,0)]
    if lab is None:return mesh(V,F,m,loc=(x,y+d/2,z),rz=rz)
    u,v=(lab%8)/8,1-(lab//8+1)/8;e=.002;f=[(u+e,v+e),(u+.125-e,v+e),(u+.125-e,v+.125-e),(u+e,v+.125-e)];q=[(u+.01,v+.004)]*4
    return mesh(V,F,mat(tex='labels',rough=.45),[*f,*q,*f,*f,*q,*q],loc=(x,y+d/2,z),rz=rz)
def lathe(x,y,z,prof,m,n=20,lab=None,band=None):   # prof = [(radius, height)]
    V=[(r*math.sin(6.28318*i/n),-r*math.cos(6.28318*i/n),h) for r,h in prof for i in range(n)];F=[];uv=[]
    for j in range(len(prof)-1):
        for i in range(n):F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    F.append(tuple(range((len(prof)-1)*n,len(prof)*n)));me=mesh(V,F,m,smooth=True,loc=(x,y,z))
    if lab is not None:
        a,b=band;r=max(r for r,h in prof)*1.01;u,v=(lab%8)/8,1-(lab//8+1)/8;V=[];F=[];U=[];k=10
        for i in range(k+1):t=-1.5+3*i/k;V+=[(r*math.sin(t),-r*math.cos(t),a),(r*math.sin(t),-r*math.cos(t),b)]
        for i in range(k):F.append((2*i,2*i+2,2*i+3,2*i+1));U+=[(u+.125*i/k,v),(u+.125*(i+1)/k,v),(u+.125*(i+1)/k,v+.125),(u+.125*i/k,v+.125)]
        mesh(V,F,mat(tex='labels',rough=.5),U,smooth=True,loc=(x,y,z))
    return me
SPH={}
def ball(x,y,z,r,m,sq=1):
    if 's' not in bpy.data.meshes:
        import bmesh;b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=16,v_segments=10,radius=1);d=bpy.data.meshes.new('s');b.to_mesh(d);d.materials.append(None)
        for p in d.polygons:p.use_smooth=True
    o=bpy.data.objects.new('b',bpy.data.meshes['s']);o.material_slots[0].link='OBJECT';o.material_slots[0].material=m;o.location=(x,y,z);o.scale=(r,r,r*sq);o.rotation_euler=(R.random(),R.random(),R.random()*6);bpy.context.scene.collection.objects.link(o);return o
def card(name,x,y,z,w,h,tilt=0):   # a piece of the printed sheet, hung with its foot at z
    a,b,c,d=CELLS['cells'][name];u0,u1,v0,v1=a/AW,(a+c)/AW,1-(b+d)/AH,1-b/AH;mesh([(-w/2,0,0),(w/2,0,0),(w/2,tilt,h),(-w/2,tilt,h)],[(0,1,2,3)],mat(tex='print',alpha=True,rough=.7),[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],loc=(x,y,z))
c=lambda h,s=.75,v=.8:(lambda r:tuple(k**2.2 for k in r))(__import__('colorsys').hsv_to_rgb(h%1,s*.84,v*.95))
steel=lambda:mat((.75,.76,.78),.22,1)
def room(wall=(.55,.62,.55)):box(0,.5,-.1,3.4,.05,2.9,mat(wall,.9));box(0,-.8,-.05,3.4,1.4,.05,mat((.35,.33,.3),.7))
def shelves(zs,m=None,y=0,d=.42,x=0,w=3.0,back=None,posts=(-1.48,-.5,.5,1.48)):
    m=m or mat((.42,.26,.13),.6)
    for z in zs:box(x,y,z-.025,w,d,.025,m)
    for p in posts:box(p,y,0,.035,d,2.42,m)
    if back:box(x,y+d-.03,0,w,.02,2.42,mat(back,.8))
def bottle(x,y,z,h,col,lab=None,r=None):r=r or h*.17;lathe(x,y,z,[(r*.95,0),(r,.02),(r,h*.62),(r*.38,h*.82),(r*.36,h*.95)],mat(col,.12),lab=lab,band=(h*.18,h*.5));lathe(x,y,z+h*.94,[(r*.44,0),(r*.44,h*.07)],mat(c(R.random()),.4))
def jar(x,y,z,r,h,cols,cap):
    for _ in range(46):a=R.random()*6.28;q=r*.82*math.sqrt(R.random());ball(x+math.cos(a)*q,y+math.sin(a)*q,z+.02+R.random()*h*.78,r*.17,mat(R.choice(cols),.4))
    lathe(x,y,z,[(r,0),(r,h*.86),(r*.8,h*.92)],mat((.9,.95,.95),.05,glass=True));lathe(x,y,z+h*.9,[(r*.86,0),(r*.86,h*.12)],mat(cap,.4))
CAND=[[c(0,.8,.9),c(.13,.85,.95),c(.35,.8,.7),c(.9,.6,.95)],[c(.08,.7,.7),c(.07,.8,.5)],[c(.13,.35,.95),c(.12,.55,.9)],[c(.06,.9,.35),c(.05,.7,.25)],[c(.06,.9,.95),c(.02,.85,.85)]]
def goods(z,y=.04,x0=-1.44,x1=1.44,hmax=.36,kinds='btcjp',seed=None):   # fill one shelf
    x=x0
    while x<x1-.09:
        k=R.choice(kinds);L=R.randrange(64)
        if k=='b':
            w,h=R.uniform(.09,.2),R.uniform(.5,.95)*hmax;n=R.randint(1,4)
            for i in range(n):
                if x+w<x1:
                    box(x+w/2,y+R.uniform(0,.03),z,w*.97,.16,h,None,L)
                    if h<hmax*.62:box(x+w/2,y+.01,z+h,w*.97,.14,min(h,hmax-h-.02),None,L)
                    x+=w
        elif k=='t':
            r,h=R.uniform(.045,.075),R.uniform(.45,.75)*hmax
            for i in range(R.randint(2,4)):
                if x+2*r<x1:lathe(x+r,y+r,z,[(r,0),(r,h),(r*.9,h+.008)],mat((.7,.7,.72),.3,1),lab=L,band=(.02,h-.02));x+=2*r+.006
        elif k=='c':
            col=c(R.random(),.75,.55)
            for i in range(R.randint(3,5)):
                h=.9*hmax;r=h*.17
                if x+2*r<x1:bottle(x+r,y+r,z,h,col,L);x+=2*r+.008
        elif k=='j':
            r=.09
            if x+2*r<x1:jar(x+r,y+r,z,r,hmax*.85,R.choice(CAND),c(R.random()));x+=2*r+.01
        elif k=='p':   # soft packets
            for i in range(R.randint(2,3)):
                w=R.uniform(.13,.18)
                if x+w<x1:box(x+w/2,y,z,w*.95,.05,hmax*.8,None,L,rz=R.uniform(-.1,.1));x+=w
        x+=.01
def kirana():
    room((.35,.5,.45));shelves([.45,.85,1.25,1.65,2.05]);[goods(z,hmax=.34) for z in(.45,.85,1.25,1.65,2.05)]
    for i in range(6):lathe(-1.2+i*.48,.1,0,[(.2,0),(.23,.14),(.21,.36),(.2,.4)],mat((.78,.72,.58),.95));[ball(-1.2+i*.48+R.uniform(-.15,.15),.1+R.uniform(-.15,.15),.4+R.random()*.04,.03,mat([c(.12,.3,.95),c(.1,.7,.8),c(.03,.75,.7),c(.3,.4,.55),c(.1,.15,.95),c(.07,.6,.5)][i],.7)) for _ in range(90)]
    for i in range(14):card(f'strip{i%4}',-1.4+i*.215,-.32-(i%2)*.05,1.72,.2,.6)
def cloth():
    room((.72,.66,.58));box(0,.06,2.02,2.9,.02,.02,steel())
    for i in range(17):card(f'cloth{(i*5)%8}',-1.4+i*.176,.06+(i%3)*.05,1.02,.36,1.0)
    shelves([.1,.38,.66,.94],mat((.8,.78,.74),.5))
    for z in(.1,.38,.66):
        for i in range(13):
            for k in range(R.randint(3,6)):box(-1.36+i*.226+R.uniform(-.01,.01),.03,z+k*.04,.2,.3,.036,mat(c(R.random(),R.uniform(.3,.85),R.uniform(.35,.95)),.95))
def mobile():
    room((.85,.88,.93));box(0,.3,1.95,2.9,.05,.36,mat((.9,.15,.05),.4,emit=.35))
    for r in range(4):
        box(0,.36,.62+r*.33,2.9,.015,.02,steel())
        for i in range(17):
            x=-1.4+i*.175;L=R.randrange(64);box(x,.3,.36+r*.33,.13,.03,.25,None,L);box(x,.285,.40+r*.33,.062,.012,.13,mat(c(R.random(),R.random(),R.random()*.7+.1),.15))
    for i in range(12):box(-1.32+i*.24,.2,.02,.2,.2,.13,None,8+i%5);box(-1.32+i*.24,.22,.15,.2,.18,.12,None,30+i%5)
def pharmacy():
    room((.9,.95,.93));W=mat((.92,.94,.94),.4);shelves([.1+i*.29 for i in range(8)],W,posts=(-1.48,-.75,0,.75,1.48))
    for q in range(8):
        for s in range(4):
            x=-1.45+s*.74
            while x<-1.45+s*.74+.66:
                w=R.uniform(.05,.12);h=R.uniform(.1,.2);L=R.choice([3,10,17,24,31,38,45,52,59,7,22]);n=R.randint(1,3)
                for i in range(n):
                    if x+w>-1.45+s*.74+.7:x=9;break
                    if R.random()<.2:bottle(x+w/2,.08,.1+q*.29,.2,c(.07,.8,.35),L,.035)
                    else:
                        box(x+w/2,.03,.1+q*.29,w*.95,.12,h,None,L)
                        if h<.13:box(x+w/2,.03,.1+q*.29+h,w*.95,.12,h*.8,None,L)
                    x+=w
def heapm(k):
    return{'apple':(.045,[c(0,.85,.72),c(.98,.8,.6),c(.03,.75,.8)],.92),'orange':(.045,[c(.075,.95,.95),c(.085,.95,.92)],.95),'tomato':(.036,[c(.01,.92,.85),c(.02,.9,.75)],.82),'onion':(.038,[c(.95,.5,.55),c(.97,.45,.62),c(.93,.45,.45)],.85),'potato':(.036,[c(.1,.5,.65),c(.09,.55,.58)],.78),'guava':(.036,[c(.23,.6,.75)],1),'pom':(.048,[c(.98,.75,.6),c(.0,.7,.65)],.95)}[k]
def crate(x,y,z,w,d,h,k,tilt=0,n=70):
    wd=mat((.45,.28,.13),.8)
    for a,b,e,f in((0,0,w,.02),(0,d,w,.02)):box(x,y+b,z,e,f,h,wd)
    for a in(-w/2,w/2):box(x+a,y,z,.02,d,h,wd)
    box(x,y,z,w,d,h*.6,wd)
    if k=='green':
        for _ in range(60):a=R.uniform(-w/2,w/2)*.9;ball(x+a,y+R.uniform(.03,d-.03),z+h+R.uniform(-.02,.08),R.uniform(.03,.06),mat(c(R.uniform(.26,.34),.75,R.uniform(.25,.5)),.7),.5)
        return
    if k=='cauli':
        for i in range(8):X,Y=x+(i%4-1.5)*w*.24,y+d*(.3+.42*(i//4));ball(X,Y,z+h,.075,mat(c(.28,.6,.45),.8),.7);[ball(X+R.uniform(-.045,.045),Y+R.uniform(-.045,.045),z+h+.05+R.uniform(-.01,.02),.024,mat((.86,.82,.66),.9)) for _ in range(16)]
        return
    r,cs,sq=heapm(k)
    for _ in range(int(n*w*d/.2)):a,b=R.uniform(-1,1),R.uniform(-1,1);ball(x+a*(w/2-r),y+d/2+b*(d/2-r),z+h*.8+.09*(1-max(abs(a),abs(b)))+R.uniform(0,.03),r,mat(R.choice(cs),.35),sq)
def bananas(x,y,z,n=5):
    for i in range(n):
        for k in range(11):
            a=k*.571+i*.3;ball(x+math.sin(a)*.075,y-math.cos(a)*.075,z-i*.13+.02*math.cos(a*3),.021,mat(c(.13,.85,R.uniform(.8,.93)),.5),1).scale=(.02,.024,.075)
    box(x,y,z-.62,.02,.02,.9,mat((.35,.4,.15),.8))
def fruit():
    room((.3,.45,.38));ks=['apple','orange','pom','guava','tomato','apple','orange','potato','onion','cauli','green','tomato']
    for r in range(3):
        for i in range(4):crate(-1.12+i*.75,-.05+r*.12-.1,.12+r*.5,.7,.36,.16,ks[(r*4+i)%12])
        box(0,.0+r*.12,.0,2.95,.4,.1+r*.5,mat((.12,.35,.2),.7))
    for i in range(8):bananas(-1.3+i*.37,.05,2.12,4)
def hardware():
    room((.5,.5,.46));shelves([.75,1.15,1.55],mat((.4,.42,.45),.4,1));
    for z,k in((.75,0),(1.15,1),(1.55,2)):
        x=-1.4
        while x<1.35:
            if k==0:r=.1;lathe(x+r,.14,z,[(r,0),(r,.24),(r*.92,.25)],mat((.8,.8,.8),.35),lab=R.randrange(64),band=(.03,.21));x+=.215
            elif k==1:r=.075;lathe(x+r,.12,z,[(r,0),(r,.17)],mat((.8,.8,.8),.35),lab=R.randrange(64),band=(.02,.15));lathe(x+r,.12,z+.18,[(r,0),(r,.15)],mat((.8,.8,.8),.35),lab=R.randrange(64),band=(.02,.13));x+=.165
            else:w=R.uniform(.14,.24);box(x+w/2,.05,z,w*.95,.2,R.uniform(.15,.3),None,R.randrange(64));x+=w
    for i in range(16):lathe(-1.4+i*.045,-.12,0,[(.02,0),(.02,1.9+R.random()*.4)],mat([(.85,.85,.82),(.3,.32,.35),(.9,.45,.05)][i%3],.4))
    for i in range(9):
        X=-.55+i*.23
        for q in range(4):
            bpy.ops.mesh.primitive_torus_add(location=(X,-.02+q*.03,2.1),rotation=(math.pi/2,0,0),major_radius=.09,minor_radius=.013);bpy.context.object.data.materials.append(mat(c([0,.6,.13,.35,.08][i%5],.85,.7),.4))
    for i in range(9):bucket(-.5+i*.23,.0,0,c(i*.23,.8,.8))
    for i in range(7):box(-.45+i*.3,-.05,.38,.035,.03,.3,mat((.5,.3,.12),.6));box(-.45+i*.3,-.06,.64,.13,.05,.05,mat((.3,.3,.32),.3,1))
def bucket(x,y,z,col,s=1):lathe(x,y,z,[(.09*s,0),(.125*s,.24*s),(.135*s,.25*s)],mat(col,.35),24)
def food():
    room((.2,.5,.55));box(0,.44,0,3,.02,1.15,mat((.85,.83,.78),.3));shelves([1.35,1.75],posts=())
    for i in range(12):lathe(-1.35+i*.245,.14,1.35,[(.09,0),(.095,.03),(.09,.05)],steel());lathe(-1.35+i*.245,.14,1.4,[(.05,0),(.055,.11)],steel())
    goods(1.75,hmax=.3,kinds='cjb')
    box(-.9,.05,0,1.0,.4,.75,mat((.3,.3,.32),.5));box(.55,-.1,.72,1.5,.5,.04,mat((.55,.12,.08),.35))
    for x in(-.12,1.22):box(x,.0,0,.04,.3,.72,mat((.2,.2,.2),.5))
    for i in range(5):lathe(.1+i*.25,.05,.76,[(.03,0),(.035,.1)],mat((.75,.42,.16),.1))
    for i in range(4):bucketstool(-.05+i*.42)
    lathe(-1.15,.2,.76,[(.16,0),(.19,.06),(.19,.17),(.06,.23)],steel());lathe(-.68,.2,.76,[(.14,0),(.14,.12),(.13,.13),(.14,.13),(.14,.25),(.02,.3)],steel());ball(-1.15,.2,1.0,.03,mat((.1,.1,.1)))
    card('cart3',.0,.38,2.05,1.7,.36);card('posters',1.05,.4,1.0,.5,.36)
def bucketstool(x):lathe(x,-.35,0,[(.15,0),(.12,.4),(.14,.42)],mat(c(R.choice([0,.6,.35]),.8,.7),.4),12)
def sweets():
    room((.85,.6,.45));shelves([1.3,1.7,2.05],mat((.75,.7,.6),.3),back=(.8,.35,.3));[goods(z,hmax=.28,kinds='bj') for z in(1.3,1.7,2.05)]
    for q in range(3):
        box(0,-.05,.18+q*.34,2.9,.42,.02,mat((.9,.9,.88),.2))
        for i in range(8):
            X=-1.24+i*.355;lathe(X,.14,.2+q*.34,[(.15,0),(.16,.02)],steel());k=(i+q*3)%5
            for _ in range(46):
                a=R.random()*6.28;rr=R.random()**.6*.12;h=.03+.1*(1-rr/.12)*R.random()
                if k in(0,1,4):ball(X+math.cos(a)*rr,.14+math.sin(a)*rr,.22+q*.34+h,.026 if k<4 else .03,mat([c(.1,.95,.92),c(.06,.8,.45),0,0,(.93,.9,.82)][k],.35))
                else:box(X+math.cos(a)*rr,.12+math.sin(a)*rr,.22+q*.34+h*.7,.045,.045,.02,mat([0,0,c(.12,.3,.93),c(.28,.45,.75)][k],.5),rz=.78)
    box(0,-.1,0,2.95,.45,.17,mat((.65,.08,.1),.4))
def shoes():
    room((.86,.82,.76));zs=[.12+i*.27 for i in range(8)];shelves(zs,mat((.92,.9,.86),.4),posts=(-1.48,0,1.48))
    for z in zs:
        for i in range(12):
            if abs(i-5.5)<.1:continue
            col=c(R.random(),R.choice([.1,.7,.8]),R.choice([.12,.3,.85,.6]));X=-1.36+i*.247
            for s in(-.05,.05):
                b=ball(X+s,.14,z+.045,.05,mat(col,.4));b.rotation_euler=(0,0,0);b.scale=(.043,.12,.045);box(X+s,.03,z,.085,.24,.018,mat((.9,.9,.88),.6));b=ball(X+s,.21,z+.09,.05,mat(col,.4));b.rotation_euler=(0,0,0);b.scale=(.04,.05,.045)
def cosmetics():
    room((.9,.65,.75));zs=[.12,.44,.76,1.08,1.4,1.72,2.04];shelves(zs,mat((.95,.93,.95),.3),posts=(-1.48,-.5,.5,1.48))
    for q,z in enumerate(zs):
        if q%3==1:
            for i in range(23):
                for k in range(7):lathe(-1.38+i*.125,.12,z+.02+k*.03,[(.05,0),(.05,.022)],mat(c(i*.09+k*.01,.85,.85),.2,.3))
        else:goods(z,hmax=.27,kinds='bcct')
def electronics():
    room((.55,.6,.68));shelves([.5,1.2,1.9],mat((.3,.3,.33),.5),posts=())
    for r,z in enumerate((.5,1.2)):
        for i in range(3):box(-.98+i*.98,.12,z+.03,.86,.05,.52,mat((.02,.02,.025),.2));card(f'bill{(i+r*2)%4}',-.98+i*.98,.115,z+.06,.8,.46)
    for i in range(9):box(-1.28+i*.32,.05,1.93,.29,.3,.34,None,R.randrange(64))
    for i in range(5):
        X=-1.15+i*.57;bpy.ops.mesh.primitive_torus_add(location=(X,-.02,.27),rotation=(math.pi/2,0,0),major_radius=.17,minor_radius=.008);bpy.context.object.data.materials.append(steel());[box(X,.0,.27,.05,.01,.15,mat(c(.58,.5,.8),.3)).__setattr__('rotation_euler',(0,k*1.57+.4,0)) for k in range(4)];box(X,-.02,.0,.16,.14,.08,mat((.9,.9,.9),.4))
def books():
    room((.6,.55,.42));zs=[.1,.5,.9,1.3,1.7,2.08];shelves(zs)
    for z in zs:
        x=-1.44
        while x<1.4:w=R.uniform(.02,.055);h=R.uniform(.2,.32);box(x+w/2,.03+R.random()*.02,z,w*.96,.2,h,mat(c(R.random(),R.uniform(.2,.85),R.uniform(.3,.95)),.7));x+=w+(0.12 if R.random()<.03 else 0)
    for i in range(8):   # school books with their fronts to the street
        X=-1.2+i*.34;col=c(R.choice([0,.58,.33,.1,.75,.5]),.7,.75);box(X,-.06,.92,.2,.015,.27,mat(col,.6));box(X,-.063,1.09,.16,.004,.05,mat((.95,.93,.86),.8));ball(X,-.055,1.01,.042,mat(c(R.random(),.5,.9),.7)).scale=(.042,.008,.042);box(X,-.063,.94,.1,.004,.012,mat((.95,.93,.86),.8))
def jewel():
    room((.35,.02,.04));gold=mat((1,.62,.15),.18,1)
    for r in range(3):
        for i in range(5):
            X,Z=-1.18+i*.59,.35+r*.68;box(X,.3,Z,.5,.05,.58,mat((.5,.02,.05) if (r+i)%2 else (.05,.05,.12),.95))
            for k in range(3):
                for a in range(26):t=math.pi*(.08+.84*a/25);ball(X+math.cos(t)*(.09+k*.055),.27,Z+.5-math.sin(t)*(.16+k*.1),.011+.004*(a==12)*3,gold)
    box(0,.25,2.36,3,.06,.05,mat((1,.8,.45),.3,emit=2.5))
def salon():
    room((.55,.8,.78));shelves([.8],mat((.9,.9,.9),.3),posts=());goods(.8,hmax=.2,kinds='cbt')
    for i in range(3):box(-1+i,.36,1.08,.8,.03,.95,mat((.95,.95,.93),.3));box(-1+i,.345,1.13,.7,.02,.85,mat((.62,.72,.76),.12,.6));box(-1+i,.2,2.12,.7,.05,.05,mat((1,.97,.9),.4,emit=1.6))
    for i in range(3):X=-1+i;box(X,-.35,.42,.52,.45,.12,mat((.55,.05,.06),.35));box(X,-.02,.5,.5,.1,.55,mat((.6,.05,.07),.35));lathe(X,-.12,0,[(.2,0),(.05,.05),(.05,.42)],steel());box(X-.29,-.35,.6,.06,.4,.05,mat((.1,.1,.1),.4));box(X+.29,-.35,.6,.06,.4,.05,mat((.1,.1,.1),.4))
def utensils():
    room((.4,.42,.55));zs=[.06,.55,1.0,1.42,1.8,2.12];shelves(zs,mat((.35,.37,.42),.5),posts=(-1.48,1.48));S=steel();Br=mat((.85,.5,.15),.25,1);Cu=mat((.8,.32,.16),.25,1)
    for q,z in enumerate(zs):
        x=-1.42
        while x<1.25:
            r=R.uniform(.07,.17)*(1.1-.07*q);h=min(r*R.uniform(1.2,2),.36);m=R.choice([S,S,S,S,Br,Cu]);t=R.random()
            if t<.45:lathe(x+r,.2,z,[(r*.7,0),(r,h*.35),(r,h*.75),(r*.62,h*.9),(r*.78,h)],m,28)
            elif t<.7:
                for k in range(R.randint(3,7)):lathe(x+r,.2,z+k*.035,[(r*.8,0),(r,.03)],m,28)
            else:lathe(x+r,.2,z,[(r,0),(r,h*.8),(r*1.06,h*.82),(r*.2,h*.98)],m,28)
            x+=2*r+.015
def fold(x,z,w,h,m,edge=None,y=.02,d=.34):   # a folded cloth lying down: the fold in front is round, that is what one sees of a pile
    n=8;P=[(d,0)]+[(h*.5*(1-math.sin(math.pi*i/n))*.9,h*.5-h*.5*math.cos(math.pi*i/n)) for i in range(n+1)]+[(d,h)];k=len(P)
    V=[(sx*w/2,a,b) for sx in(-1,1) for a,b in P];mesh(V,[(i,i+1,k+i+1,k+i) for i in range(k-1)]+[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))],m,smooth=False,loc=(x,y,z))
    if edge:
        for q in(.27,):V=[(q*w+sx*w*.085,a-.002,b) for sx in(-1,1) for a,b in P[1:-1]];j=k-2;mesh(V,[(i,i+1,j+i+1,j+i) for i in range(j-1)],edge,loc=(x,y,z))
SILK=[(.98,.85,.55),(.93,.75,.7),(.0,.85,.7),(.08,.85,.85),(.13,.8,.9),(.35,.7,.4),(.47,.7,.45),(.6,.75,.55),(.72,.55,.5),(.82,.6,.5),(.03,.55,.9),(.55,.4,.75),(.12,.25,.9)]
def saree():
    room((.8,.68,.5));zs=[.08,.5,.92,1.34,1.76,2.14];gold=mat((1,.66,.2),.35,.7);shelves(zs,mat((.6,.4,.2),.5))
    for z in zs:
        for s in range(3):
            for i in range(3):
                h=R.uniform(.040,.05);n=R.randint(5,7) if z<2 else 4;hu=R.choice(SILK)
                for k in range(n):q=R.choice(SILK) if R.random()<.6 else hu;fold(-1.27+s*.985+i*.305+R.uniform(-.006,.006),z+k*h,.285,h*.97,mat(c(q[0]+R.uniform(-.02,.02),q[1],q[2]*R.uniform(.8,1.1)),.6),gold if R.random()<.8 else None,.03+R.uniform(0,.012))
    # opened sarees fall in long folds over a rail
    box(0,-.13,2.3,2.9,.02,.02,steel())
    for i in range(4):
        X=[-1.2,-.42,.42,1.2][i];q=R.choice(SILK);m=mat(c(q[0],q[1],q[2]),.55);W=.40;H=[1.25,1.0,1.1,1.3][i];N=40;V=[];Fc=[]
        for a in range(N+1):
            u=a/N
            for b in range(2):zz=2.31-b*H;V.append((X+(u-.5)*W*(1-.12*(1-b)),-.17-.035*math.sin(u*math.pi*9)*(1 if b else .55),zz))
        Fc=[(a*2,a*2+1,a*2+3,a*2+2) for a in range(N)];mesh(V,Fc,m,smooth=True)
        for t,hh in((.0,.11),(.15,.025)):V2=[(x,y-.004,2.31-H+t+(hh if q%2==0 else 0)) for q,(x,y,_) in enumerate((V[(a//2)*2+1] for a in range(2*N+2)))];mesh(V2,Fc,gold,smooth=True)
# ---- eight more kinds, so that two neighbours never show the same shelf
def sack(x,y,z,m,w=.5,d=.36,h=.17,rz=0,lab=None):   # a full sack lying down
    import bmesh;b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=20,v_segments=12,radius=1);me=bpy.data.meshes.new('k')
    for v in b.verts:
        for i,p in enumerate((.42,.5,.62)):v.co[i]=math.copysign(abs(v.co[i])**p,v.co[i])
        v.co.z*=1-.12*abs(v.co.x)
    b.to_mesh(me);me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    o=bpy.data.objects.new('k',me);o.location=(x,y+d/2,z+h/2);o.scale=(w/2,d/2,h/2);o.rotation_euler[2]=rz;bpy.context.scene.collection.objects.link(o)
    if lab is not None:box(x,y-.004,z+h*.22,w*.44,.01,h*.56,None,lab,rz=rz)
def tube(x,y,z,rx,rz,r,m):   # a handle: half a ring standing on z
    cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';cu.bevel_depth=r;sp=cu.splines.new('POLY');sp.points.add(18)
    for k in range(19):t=math.pi*k/18;sp.points[k].co=(math.cos(t)*rx,0,math.sin(t)*rz,1)
    cu.materials.append(m);o=bpy.data.objects.new('t',cu);o.location=(x,y,z);bpy.context.scene.collection.objects.link(o)
def grain():
    room((.62,.52,.38));C=[mat((.80,.76,.62),.95),mat((.70,.60,.42),.95),mat((.86,.84,.78),.95),mat((.55,.62,.48),.95)]
    for r in range(8):
        for i in range(5):sack(-1.2+i*.6+(r%2)*.07-.03,.06+R.uniform(0,.05),.02+r*.165,C[(i+r//3)%4],.58,.38,.175,R.uniform(-.05,.05),(i*7+r*3)%64)
    for i in range(6):
        X=-1.2+i*.48;lathe(X,-.32,0,[(.19,0),(.22,.12),(.21,.34),(.225,.4),(.2,.41)],mat((.72,.64,.46),.97));k=[c(.12,.12,.95),c(.1,.7,.8),c(.04,.7,.7),c(.27,.4,.5),c(.08,.55,.42),c(.13,.4,.85)][i]
        for _ in range(230):a,q=R.random()*6.28,R.random()**.5*.19;ball(X+q*math.cos(a),-.32+q*math.sin(a),.4+.09*(1-q/.19)+R.random()*.015,.015,mat(k,.75))
    shelves([1.5,1.95],y=.12,d=.3);[goods(z,y=.16,hmax=.36,kinds='tb') for z in(1.5,1.95)]
    lathe(.0,-.1,1.42,[(.0,0),(.15,.01),(.16,.03)],steel());box(0,.0,1.38,.36,.24,.04,mat((.15,.3,.2),.4))
def bags():
    room((.80,.74,.66));shelves([.08,.62,1.98],mat((.85,.83,.78),.4))
    for r,(z,h) in enumerate(((.10,.46),(.64,.42),(2.0,.3))):
        x=-1.4
        while x<1.25:
            w=R.uniform(.24,.38);col=mat(c(R.choice([0,.02,.07,.55,.6,.62,.33,.9]),R.uniform(.2,.8),R.uniform(.15,.6)),.5);dk=mat((.05,.05,.05),.5);H=h*R.uniform(.8,1)
            if R.random()<.5:   # suitcase with ribs and wheels
                box(x+w/2,.02,z,w*.95,.2,H,col);[box(x+w*(.2+.2*k),.005,z+.03,.012,.02,H-.06,dk) for k in range(4)];box(x+w/2,.06,z+H,w*.4,.02,.05,dk)
            else:   # backpack
                sack(x+w/2,.02,z,col,w*.96,.2,H);p2=mat(tuple(v*.6 for v in col.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]),.6);sack(x+w/2,-.05,z+.01,p2,w*.76,.13,H*.5);sack(x+w/2,-.02,z+H*.56,p2,w*.7,.12,H*.26);zi=mat((.75,.75,.72),.3,1);box(x+w/2,-.054,z+H*.4,w*.6,.006,.007,zi);box(x+w/2-.05,-.058,z+H*.33,.006,.006,.05,zi);tube(x+w/2,.1,z+H*.93,w*.14,.05,.011,dk)
            x+=w+.02
    box(0,-.02,1.86,2.9,.02,.02,steel())
    for i in range(11):   # handbags on hooks
        X=-1.33+i*.266;w=R.uniform(.22,.26);h=R.uniform(.19,.28);z=1.56-h;col=mat(c(R.choice([0,.03,.08,.95,.6,.1]),R.uniform(.3,.8),R.uniform(.25,.75)),.4);box(X,-.05,z,w,.1,h,col);box(X,-.058,z+h*.55,w*1.01,.02,h*.46,col);box(X,-.066,z+h*.5,.03,.015,.03,mat((.9,.65,.25),.25,1))
        tube(X,0,z+h,w*.36,1.85-z-h,.010,col)
def eatery():
    room((.86,.80,.62));T=mat((.82,.86,.84),.25);box(0,.44,0,3.2,.03,1.25,T);[box(-1.6+i*.2,.435,0,.006,.01,1.25,mat((.5,.52,.5),.8)) for i in range(17)];[box(0,.435,z*.2,3.2,.01,.006,mat((.5,.52,.5),.8)) for z in range(7)]
    wd=mat((.34,.19,.09),.45);lam=mat((.55,.28,.14),.25)
    for X in(-.8,.8):
        box(X,-.35,.70,1.25,.55,.035,lam);[box(X+a,-.3+b,0,.045,.045,.7,wd) for a in(-.56,.56) for b in(0,.42)];box(X,-.72,.42,1.25,.24,.035,wd);box(X,.22,.42,1.25,.2,.035,wd);[box(X+a,-.7,0,.04,.18,.42,wd) for a in(-.55,.55)]
        lathe(X-.35,-.1,.735,[(.045,0),(.045,.13),(.02,.17),(.02,.2)],mat((.5,.06,.03),.2));lathe(X-.22,-.1,.735,[(.04,0),(.045,.13),(.03,.18)],mat((.1,.3,.1),.2));lathe(X+.1,-.18,.735,[(.055,0),(.05,.02),(.045,.17),(.05,.18)],steel());[lathe(X+.25+k*.09,-.2,.735,[(.028,0),(.034,.1)],steel()) for k in range(3)];box(X-.05,-.08,.735,.1,.08,.09,mat((.9,.9,.88),.8))
    box(-.75,.40,1.42,1.1,.03,.78,mat((.04,.09,.06),.8));W=mat((.85,.85,.8),.9)
    for r in range(6):box(-1.05+R.uniform(-.02,.02),.395,2.06-r*.11,R.uniform(.28,.42),.01,.03,W);box(-.36,.395,2.06-r*.11,.12,.01,.03,mat((.9,.75,.3),.9))
    card('cart1',.72,.40,1.95,1.25,.3);card('bill0',.72,.40,1.42,.95,.45);lathe(1.36,.28,1.45,[(.03,0),(.16,.05),(.17,.25),(.1,.3)],mat((.85,.85,.82),.4))
def electric():
    room((.72,.74,.70));shelves([1.62,2.0],mat((.55,.57,.6),.4,.6));goods(1.62,hmax=.3,kinds='bbt');goods(2.0,hmax=.3,kinds='b')
    box(0,.38,.9,2.9,.03,.66,mat((.55,.36,.2),.6))
    for r in range(4):
        for i in range(15):X=-1.32+i*.189;box(X,.355,.94+r*.155,.115,.03,.115,mat((.88,.87,.83),.3));[box(X-.026+k*.052,.34,.975+r*.155,.03,.02,.045,mat((.75,.75,.72),.2)) for k in range(2 if (i+r)%3 else 1)]
    for i in range(10):   # coils of wire
        X=-1.27+i*.283;col=mat(c([0,.6,.13,.33,0,.6,.08][i%7],.85,[.65,.6,.8,.45,.12][i%5]),.35)
        for k in range(4):bpy.ops.mesh.primitive_torus_add(location=(X,-.02+k*.05,.72),rotation=(math.pi/2,0,0),major_radius=.105-.004*k,minor_radius=.027);bpy.context.object.data.materials.append(col)
    for i in range(6):   # table fans in a row on the floor
        X=-1.24+i*.496;m=mat(c([.58,.0,.45,.6,.1,.3][i],.5,.6),.35);S=mat((.75,.76,.78),.3,1)
        for q in(.19,.13,.06):bpy.ops.mesh.primitive_torus_add(location=(X,-.18,.3),rotation=(math.pi/2,0,0),major_radius=q,minor_radius=.006);bpy.context.object.data.materials.append(S)
        for k in range(16):a=k*.3927;o=box(X,-.18,.3,.005,.005,.19,S);o.location=(X,-.18,.3);o.rotation_euler=(0,a,0)
        for k in range(3):b=ball(X+math.cos(k*2.09+.4)*.09,-.13,.3+math.sin(k*2.09+.4)*.09,.05,m);b.rotation_euler=(0,-(k*2.09+.4),0);b.scale=(.085,.008,.05)
        ball(X,-.18,.3,.035,m);lathe(X,-.1,0,[(.12,0),(.11,.03),(.025,.05),(.025,.12)],m)
    for i in range(7):X=-1.2+i*.4;box(X,-.12,2.3,.004,.004,.2,mat((.1,.1,.1)));ball(X,-.12,2.24,.05,mat((1,.85,.6),.2,emit=1.6 if i%2 else .2))
def toys():
    room((.55,.68,.80));zs=[.08,.5,.92,1.34,1.76,2.1];shelves(zs,mat((.92,.9,.85),.4))
    for q,z in enumerate(zs):
        x=-1.42
        while x<1.28:
            t=R.random();col=mat(c(R.choice([0,.02,.58,.6,.13,.09,.35,.92]),.72,R.uniform(.55,.8)),.35)
            if t<.3:r=R.uniform(.09,.13);ball(x+r,.1,z+r,r,col);[ball(x+r+math.cos(a)*r*.55,.1-r*.78,z+r+math.sin(a)*r*.55,r*.22,mat((.92,.92,.9),.4)) for a in(0,1.57,3.14,4.71)];x+=2*r+.03
            elif t<.55:   # teddy bear
                f=mat(c(R.choice([.07,.08,.95,.1]),R.uniform(.3,.6),R.uniform(.4,.85)),1);w=.1;[ball(x+.12+a,.1+b,z+h,r,f) for a,b,h,r in((0,0,.09,.085),(0,-.01,.225,.068),(-.055,0,.285,.026),(.055,0,.285,.026),(-.085,-.04,.12,.034),(.085,-.04,.12,.034),(-.06,-.08,.035,.04),(.06,-.08,.035,.04))];ball(x+.12,.03,z+.21,.026,mat((.85,.75,.6),.9));[ball(x+.12+a,.035,z+.245,.008,mat((.01,.01,.01),.1)) for a in(-.024,.024)];x+=.26
            elif t<.8:   # little lorry
                box(x+.1,.0,z+.04,.2,.12,.1,col);box(x+.24,.0,z+.04,.09,.12,.14,mat(c(R.random(),.8,.8),.3));[lathe(x+a,-.0,z+.0,[(.03,.0),(.03,.02)],mat((.03,.03,.03),.7)).__class__ if 0 else ball(x+a,-.005,z+.035,.033,mat((.03,.03,.03),.8)) for a in(.06,.23)];x+=.32
            else:w=R.uniform(.18,.28);box(x+w/2,.02,z,w*.96,.2,R.uniform(.2,.33),None,R.randrange(64));x+=w
    for i in range(7):   # net bags of balls hang in front
        X=-1.2+i*.4
        for k in range(4):ball(X+R.uniform(-.03,.03),-.22,1.62+k*.14,.075,mat(c(R.choice([0,.58,.13,.35,.07]),.75,.75),.3))
def tailor():
    room((.66,.74,.66));shelves([1.35,1.7,2.05],mat((.4,.24,.12),.55))
    for z in(1.35,1.7,2.05):   # suiting lies in flat folds
        for s in range(3):
            for i in range(3):
                h=R.uniform(.040,.052)
                for k in range(R.randint(4,6)):fold(-1.27+s*.985+i*.305,z+k*h,.29,h*.97,mat(c(R.choice([.6,.62,.08,.09,.58,.0]),R.uniform(.05,.45),R.uniform(.12,.6)),.95),None,.03+R.uniform(0,.012))
    box(0,-.02,1.28,2.9,.02,.02,steel())
    for i in range(9):card(f'cloth{[3,6,0,1,3,6,4,7,1][i]}',-1.25+i*.315,-.02+(i%2)*.05,.52,.36,.76)
    for X in(-.75,.75):   # sewing machine on its iron table
        ir=mat((.03,.03,.03),.35,.6);box(X,-.62,.7,.95,.42,.035,mat((.42,.24,.11),.4));[box(X+a,-.55,0,.035,.3,.7,ir) for a in(-.4,.4)];box(X,-.42,.1,.8,.03,.03,ir);box(X,-.45,.14,.34,.2,.02,ir)
        bpy.ops.mesh.primitive_torus_add(location=(X+.3,-.6,.36),rotation=(0,math.pi/2,0),major_radius=.17,minor_radius=.014);bpy.context.object.data.materials.append(ir)
        box(X+.02,-.5,.735,.42,.14,.05,ir);box(X+.17,-.48,.785,.09,.1,.2,ir);b=ball(X+.02,-.43,.98,.05,ir);b.rotation_euler=(0,0,0);b.scale=(.23,.05,.045);box(X-.15,-.46,.83,.05,.06,.14,ir);ball(X+.26,-.43,.92,.055,mat((.7,.7,.72),.2,1));box(X+.05,-.505,.955,.18,.004,.02,mat((.9,.65,.2),.3,1));box(X-.28,-.62,.737,.3,.3,.02,mat(c(R.random(),.6,.6),.95))
def moto():
    room((.50,.50,.52));shelves([1.0,1.38,1.76],mat((.32,.34,.37),.45,.8));Bk=mat((.02,.02,.022),.85)
    for q,z in enumerate((1.0,1.38)):
        x=-1.42
        while x<1.3:
            if q==0:   # oil bottles
                col=mat(c(R.choice([0,.13,.33,.6]),.8,.6),.3);L=R.randrange(64);n=R.randint(3,6)
                for k in range(n):
                    if x<1.36:box(x+.05,.05,z,.095,.07,.21,col);box(x+.05,.045,z+.04,.08,.01,.11,None,L);lathe(x+.03,.08,z+.2,[(.02,0),(.02,.05)],Bk);x+=.102
            else:w=R.uniform(.12,.22);box(x+w/2,.03,z,w*.96,.2,R.uniform(.12,.3),None,R.randrange(64));x+=w
    for i in range(9):   # helmets
        X=-1.24+i*.31;col=mat(c(R.choice([0,.6,.1,.0,.58]),*R.choice([(.85,.65),(.8,.5),(.05,.9),(.1,.08),(.85,.7)])),.12);b=ball(X,.1,1.93,.12,col);b.rotation_euler=(0,0,0);b.scale=(.125,.14,.13);b=ball(X,.02,1.92,.1,mat((.02,.03,.05),.05));b.rotation_euler=(0,0,0);b.scale=(.095,.075,.05)
    for i in range(6):   # tyres against the wall, in two rows
        X=-1.2+i*.48
        for k in range(2):
            bpy.ops.mesh.primitive_torus_add(location=(X+k*.05,.05-k*.13,.44-k*.12),rotation=(math.pi/2-.15,0,0),major_radius=.27-k*.0,minor_radius=.048,major_segments=60);bpy.context.object.data.materials.append(Bk)
            for a in range(30):t=a*.2094;b=ball(X+k*.05+math.cos(t)*.315,.05-k*.13,.44-k*.12+math.sin(t)*.315,.012,Bk)
    for i in range(12):   # chains and tubes on nails
        X=-1.3+i*.236;m=[mat((.55,.55,.58),.3,1),Bk,mat((.6,.35,.1),.4,1)][i%3]
        for k in range(20):t=math.pi*2*k/20;ball(X+math.cos(t)*.055,.43,2.2+math.sin(t)*.13,.011,m)   # flat on the wall: thin things that stand out turn to rags when seen from the side
def bakery():
    room((.93,.80,.62));zs=[.1,.46,.82,1.18,1.54,1.9];shelves(zs,mat((.6,.38,.2),.45));cr=lambda:mat(c(R.uniform(.06,.09),R.uniform(.65,.8),R.uniform(.5,.78)),.6)
    for q,z in enumerate(zs):
        x=-1.42
        while x<1.25:
            t=R.random()
            if t<.35:   # loaves
                m=cr();w=R.uniform(.26,.32);sack(x+w/2,.02,z,m,w,.15,.12);sack(x+w/2,.03,z+.05,mat(c(.07,.75,.42),.55),w*.93,.13,.095);[box(x+w*(.2+.2*k),.045,z+.143,.012,.09,.006,mat(c(.1,.45,.9),.8),rz=.5) for k in range(4)];box(x+w/2,.012,z+.03,w*.34,.01,.055,None,R.randrange(64));x+=w+.02
            elif t<.6:   # tray of buns
                box(x+.2,.0,z,.4,.3,.015,steel());m=cr();[ball(x+.055+i*.098,.05+j*.1,z+.045,.05,m,.75) for i in range(4) for j in range(3)];x+=.42
            elif t<.82 and x<1.1:   # cake with icing
                col=mat(R.choice([c(.95,.25,.95),c(.1,.12,.97),c(.05,.7,.3),c(.13,.4,.95)]),.4);lathe(x+.15,.14,z,[(.15,0),(.15,.01),(.12,.012),(.12,.14),(.115,.15)],col,32);[ball(x+.15+math.cos(a*.63)*.1,.14+math.sin(a*.63)*.1,z+.16,.02,mat((.95,.9,.85),.4)) for a in range(10)];ball(x+.15,.14,z+.17,.026,mat(c(0,.9,.8),.2));x+=.32
            else:
                L=R.randrange(64)
                for k in range(3):box(x+.08,.03,z,.15,.12,R.uniform(.2,.25),None,L);x+=.155
# ---- counters: cut out, standing in front
def sofa(x,y,w,col):
    m=mat(col,.85);sack(x,y,.18,m,w,.6,.28);sack(x,y+.42,.38,m,w,.22,.5);[sack(x+a*(w/2+.02),y,.12,m,.18,.66,.5) for a in(-1,1)]
def chair(x,y,z,col,n=1):
    m=mat(col,.4)
    for k in range(n):q=z+k*.09;box(x,y,q+.42,.44,.42,.03,m);box(x,y+.40,q+.45,.42,.03,.42,m);[box(x+a,y+.38,q+.5,.03,.05,.36,mat(tuple(v*.6 for v in col),.5)) for a in(-.1,.1)];[box(x+a,y+b,q,.045,.045,.42,m) for a in(-.19,.19) for b in(.0,.36)]
def flowers():   # flowers, garlands, things for the prayer
    room((.62,.40,.26));shelves([.62,.98,1.34],mat((.5,.32,.16),.6));or_=[c(.08,.95,.95),c(.11,.95,.98),c(.13,.9,1)]
    for i in range(21):   # garlands
        X=-1.4+i*.14;H=[.95,.8,1.05][i%3];col=[or_[0],or_[2],(.75,.02,.03),(.92,.9,.82)][[0,1,0,2,1,0,3][i%7]];m=mat(col,.8)
        for k in range(int(H/.036)):b=ball(X+R.uniform(-.004,.004),-.12-.06*(i%2),2.32-k*.036,.027,m)
    for z in(.62,.98,1.34):
        x=-1.42
        while x<1.25:
            t=R.random()
            if t<.35:w=R.uniform(.05,.08);[box(x+w*(k+.5),.05,z,w*.92,.1,.27,None,8*R.randrange(8)+7) for k in range(3)];x+=3*w+.02   # incense
            elif t<.65:r=R.uniform(.05,.075);lathe(x+r,.12,z,[(r*.8,0),(r*.3,.03),(r*.3,.09),(r,.13),(r*1.05,.15)],mat((.85,.5,.15),.25,1),28);x+=2*r+.03
            elif t<.82:r=.07;lathe(x+r,.12,z,[(r,0),(r*.9,.05),(r*.55,.11),(.01,.14)],mat((.85,.55,.18),.22,1),28);x+=2*r+.03   # bell
            else:w=.2;box(x+w/2,.05,z,w,.2,.05,mat((.75,.03,.05),.8));box(x+w/2,.055,z+.05,w*.95,.2,.05,mat((.95,.65,.1),.8));x+=w+.03
    for i in range(6):   # baskets of petals on the floor
        X=-1.2+i*.48;lathe(X,-.1,0,[(.16,0),(.21,.3),(.22,.32)],mat((.5,.34,.17),.95),24);col=[or_[0],(.75,.02,.05),or_[2],(.93,.9,.85),or_[1],(.85,.2,.4)][i];[ball(X+(q:=R.random()**.5*.19)*math.cos(a:=R.random()*6.28),-.1+q*math.sin(a),.33+.06*(1-q/.19)+R.random()*.02,.026,mat(tuple(v*R.uniform(.7,1) for v in col),.8)) for _ in range(150)]
def furniture():
    room((.80,.76,.68));wd=mat((.33,.17,.07),.4);wd2=mat((.48,.27,.12),.4)
    for X,m in((-1.02,wd),(1.05,wd2)):   # cupboards
        box(X,.02,.06,.86,.44,1.95,m);[box(X+a*.21,.0,.12,.38,.02,1.82,m) for a in(-1,1)];[box(X+a*.21,-.01,.2+k*.88,.28,.012,.76,mat((.42,.24,.1),.35)) for a in(-1,1) for k in(0,1)];[box(X+a*.03,-.03,1.0,.012,.03,.14,mat((.9,.7,.3),.25,1)) for a in(-1,1)]
    for k in range(5):box(.0,.2-k*.012,.0+0*k,.0,.0,.0,wd)
    for k in range(4):sack(0,.12,1.3+k*.15,mat(c([.6,.98,.08,.45][k],.45,.75),.9),.95,.36,.15)   # rolled mattresses on a board
    box(0,.1,1.26,1.05,.4,.03,wd2);sofa(0,-.15,.95,c(.02,.65,.45));chair(-1.15,-.42,0,c(.98,.75,.6),6);chair(1.15,-.42,0,c(.6,.7,.5),5);box(0,-.58,.36,.6,.3,.03,mat((.6,.75,.75),.08));[box(a,-.55,0,.035,.035,.36,wd) for a in(-.26,.26)]
def watches():   # clocks, wrist watches, glasses
    room((.80,.84,.88));Bk=mat((.03,.03,.035),.35)
    for i in range(9):   # clocks on the wall
        X=-1.28+i*.32;Z=2.12-(i%2)*.06;r=.125;b=mat([c(.08,.7,.35),(.03,.03,.03),(.8,.6,.25),c(.6,.6,.4)][i%4],.3);
        o=lathe(0,0,0,[(r,0),(r,.03)],b,32,);o.location=(X,.3,Z);o.rotation_euler=(math.pi/2,0,0);o=lathe(0,0,0,[(r*.86,0),(r*.86,.034),(0.001,.035)],mat((.95,.95,.92),.5),32);o.location=(X,.3,Z);o.rotation_euler=(math.pi/2,0,0)
        for L,w,t in((.06,.011,5.2),(.09,.008,.9)):o=box(0,0,0,w,.003,L,Bk);o.location=(X,.262,Z);o.rotation_euler=(0,t,0)
        for a in range(12):t=a*math.pi/6;box(X+math.sin(t)*.092,.262,Z+math.cos(t)*.092-.006,.008,.003,.012,Bk)
    box(0,.3,.95,2.9,.05,.86,mat((.93,.93,.95),.4));box(0,.27,1.83,2.9,.03,.03,mat((1,.97,.9),.4,emit=1.4))
    for r in range(4):   # glasses on small pegs
        for i in range(15):
            X=-1.32+i*.188;Z=1.05+r*.2;m=mat(c(R.choice([0,.08,.6,.9]),R.uniform(.1,.7),R.uniform(.04,.4)),.2);G=mat((.10,.11,.13) if R.random()<.5 else (.62,.72,.78),.05)
            for a in(-.036,.036):bpy.ops.mesh.primitive_torus_add(location=(X+a,.24,Z),rotation=(math.pi/2,0,0),major_radius=.029,minor_radius=.0045);bpy.context.object.data.materials.append(m);b=ball(X+a,.245,Z,.028,G);b.rotation_euler=(0,0,0);b.scale=(.028,.004,.026)
            box(X,.235,Z+.005,.02,.006,.006,m);[box(X+a,.24,Z,.005,.06,.005,m) for a in(-.066,.066)]
    shelves([.1,.5,.9],mat((.75,.78,.8),.3),posts=(-1.48,1.48))
    for z in(.1,.5):
        for i in range(16):   # watches on cushions
            X=-1.36+i*.18;box(X,.05,z,.14,.1,.03,mat((.06,.06,.12) if i%3 else (.5,.03,.06),.7));lathe(X,.08,z+.03,[(.03,0),(.033,.05),(.04,.13),(.035,.2)],mat((.06,.06,.12),.8),20);s_=mat([(.3,.14,.06),(.05,.05,.05),(.8,.8,.82),(.95,.7,.3)][R.randrange(4)],.3,.5);box(X,.035,z+.09,.026,.02,.15,s_);o=lathe(0,0,0,[(.027,0),(.027,.012),(.022,.014),(0.001,.014)],mat((.85,.85,.87),.2,1),24);o.location=(X,.035,z+.165);o.rotation_euler=(math.pi/2,0,0);o=lathe(0,0,0,[(.021,0),(.021,.016),(.001,.016)],mat((.93,.93,.9) if i%2 else (.02,.03,.08),.3),24);o.location=(X,.035,z+.165);o.rotation_euler=(math.pi/2,0,0)
def office():   # copies, photos, computers, forms
    room((.88,.88,.84));W=mat((.92,.92,.9),.6);G=mat((.55,.57,.6),.5);Bk=mat((.03,.03,.035),.3)
    for i in range(8):   # framed pictures: hills and faces
        X=-1.28+i*.366;Z=1.92-(i%2)*.03;w,h=(.3,.38) if i%2 else (.32,.26);box(X,.42,Z,w,.03,h,mat([(.35,.2,.08),(.05,.05,.05),(.8,.6,.25)][i%3],.4));box(X,.41,Z+.02,w-.04,.01,h-.04,mat(c(.56,.35,.9),.6))
        if i%2:b=ball(X,.405,Z+h*.56,.05,mat((.55,.33,.2),.8));b.scale=(.045,.006,.058);b.rotation_euler=(0,0,0);box(X,.402,Z+.02,.18,.006,h*.3,mat(c(R.random(),.6,.5),.8))
        else:mesh([(-.14,0,0),(-.05,0,.15),(.01,0,.08),(.07,0,.17),(.14,0,0)],[(0,1,2),(0,2,4),(2,3,4)],mat((.93,.95,.98),.8),loc=(X,.404,Z+.02));box(X,.403,Z+.02,w-.04,.004,.05,mat(c(.3,.6,.4),.8))
    shelves([1.3,1.6],mat((.8,.78,.74),.5),posts=(-1.48,1.48))
    for z in(1.3,1.6):
        x=-1.42
        while x<1.3:
            if R.random()<.5:
                col=mat(c(R.choice([.6,0,.35,.12]),.6,.5),.6)
                for k in range(R.randint(3,6)):   # files
                    if x<1.38:box(x+.035,.05,z,.065,.24,.25,col);box(x+.035,.045,z+.13,.045,.006,.07,W);x+=.07
            else:   # reams of paper
                n=R.randint(2,4)
                for k in range(n):box(x+.12,.05,z+k*.055,.22,.28,.052,W);box(x+.12,.047,z+k*.055+.015,.22,.004,.02,mat(c(.58,.7,.6),.6))
                x+=.26
            x+=.02
    X=-.95;box(X,-.25,0,.72,.6,.62,mat((.82,.83,.82),.5));[box(X,-.262,.06+k*.18,.62,.02,.15,mat((.72,.73,.73),.5)) for k in range(3)];box(X,-.28,.64,.78,.64,.2,mat((.88,.88,.86),.5));box(X,-.24,.85,.7,.52,.06,mat((.3,.31,.33),.4));box(X+.2,-.32,.8,.3,.05,.05,Bk);box(X-.2,-.3,.7,.3,.02,.08,W)   # copier
    box(.45,-.3,.70,1.7,.6,.04,mat((.5,.32,.17),.4));[box(.45+a,-.28,0,.05,.55,.7,G) for a in(-.8,0,.8)]
    for X in(.05,.85):box(X,.0,.80,.52,.04,.32,Bk);box(X,-.012,.825,.48,.012,.27,mat(c(.58,.6,.55),.2,emit=.35));box(X-.05,-.02,.9,.3,.004,.14,mat((.95,.95,.95),.5,emit=.4));box(X,.02,.74,.06,.04,.08,Bk);box(X,-.22,.74,.4,.13,.015,Bk);box(X+.32,-.1,.74,.0,.0,.0,Bk)
    for X in(.05,.85):chair(X,-.75,-.02,(.04,.05,.08))
def ctr_wood():box(0,0,0,2.1,.5,.92,mat((.36,.2,.1),.5));[box(-.78+i*.52,-.012,.1,.44,.02,.7,mat((.45,.27,.13),.5)) for i in range(4)];box(0,-.05,.92,2.2,.6,.04,mat((.55,.36,.2),.35));[jar(-.9+i*.26,.15,.96,.1,.27,CAND[i%5],c(i*.21)) for i in range(6)];box(.75,.1,.96,.3,.25,.16,mat((.8,.8,.82),.3))
def ctr_glass():
    box(0,0,0,2.2,.5,.3,mat((.1,.1,.12),.4));box(0,0,.92,2.24,.52,.03,mat((.85,.9,.9),.1))
    for z in(.32,.62):
        box(0,.02,z-.015,2.16,.42,.012,mat((.9,.95,.95),.2))
        for i in range(20):h=R.uniform(.12,.2);box(-1.02+i*.107,.08,z,.09,.05,h,None,R.randrange(64)) if i%2 else box(-1.02+i*.107,.05,z,.06,.012,.14,mat(c(R.random(),.5,.3),.15))
    for x in(-1.1,1.1):box(x,0,.3,.03,.5,.63,steel())
    box(0,.44,.3,2.2,.02,.6,mat((.75,.85,.9),.4,emit=.25));box(-.6,.1,.95,.5,.3,.13,None,12);box(.5,.12,.95,.24,.18,.2,None,20)
def ctr_sweet():
    box(0,0,0,2.3,.55,.2,mat((.7,.7,.72),.25,1));box(0,.5,.2,2.3,.02,.9,mat((.95,.9,.8),.4,emit=.3))
    for q in range(3):
        box(0,.02,.2+q*.3,2.26,.46,.015,mat((.92,.92,.9),.15))
        for i in range(7):
            X=-.96+i*.32;lathe(X,.24,.22+q*.3,[(.14,0),(.15,.015)],steel());k=(i*2+q)%4
            for _ in range(48):a=R.random()*6.28;rr=R.random()**.6*.115;h=.02+.1*(1-rr/.12)*R.random();ball(X+math.cos(a)*rr,.24+math.sin(a)*rr,.24+q*.3+h,.027,mat([c(.1,.95,.95),c(.05,.8,.42),(.93,.9,.82),c(.28,.45,.75)][k],.35))
    box(0,0,1.1,2.32,.57,.03,steel());[box(x,0,.2,.03,.55,.9,steel()) for x in(-1.15,0,1.15)]
def ctr_crates():
    for i,k in enumerate(['apple','orange','pom','tomato']):crate(-.99+i*.66,-.05,.42,.62,.42,.14,k)
    for i,k in enumerate(['potato','onion','green','cauli']):crate(-.99+i*.66,-.4,.05,.62,.36,.14,k)
    box(0,.0,0,2.6,.4,.4,mat((.4,.25,.12),.8))
def ctr_food():
    box(0,0,0,1.9,.6,.72,mat((.75,.76,.78),.3,1));box(-.98,.1,0,.0,.0,.0,steel());lathe(-.62,.3,.74,[(.2,0),(.24,.1),(.24,.26),(.22,.28)],steel(),32)
    for q in range(3):lathe(-.05,.3,.74+q*.13,[(.22,0),(.225,.115),(.22,.125)],steel(),32)
    lathe(-.05,.3,1.13,[(.22,0),(.12,.06),(.02,.08)],steel(),32);lathe(.5,.3,.74,[(.13,0),(.17,.05),(.16,.15),(.06,.23),(.05,.25)],steel(),32);box(.72,.3,.86,.16,.03,.03,steel())
    for i in range(6):lathe(.42+i*.085,.08,.74,[(.028,0),(.034,.1)],mat((.75,.42,.16),.1))
    lathe(1.22,.2,0,[(.17,0),(.18,.05),(.18,.5),(.1,.6),(.1,.68)],mat((.75,.05,.04),.4));card('cart1',0,-.02,.1,1.6,.4)
def ctr_sacks():
    for i in range(6):
        X=-1.1+i*.44;lathe(X,.1+.12*(i%2),0,[(.17,0),(.2,.1),(.2,.36),(.21,.5),(.22,.5),(.17,.46)],mat([(.8,.74,.6),(.85,.85,.8),(.7,.6,.42)][i%3],.95));[ball(X+(q:=R.random()**.5*.17)*math.cos(a:=R.random()*6.28),.1+.12*(i%2)+q*math.sin(a),.49+.07*(1-q/.17)+R.random()*.02,.017,mat([c(.12,.12,.95),c(.1,.75,.85),c(.03,.75,.65),c(.27,.45,.5),c(.08,.6,.4),c(.13,.45,.9)][i],.7)) for _ in range(260)]
def ctr_rack():
    box(0,.2,1.24,2.3,.03,.03,steel());[box(x,.2,0,.03,.03,1.25,steel()) for x in(-1.14,1.14)];[box(x,.02,0,.05,.4,.03,steel()) for x in(-1.14,1.14)]
    for i in range(12):card(f'cloth{(i*3)%8}',-1.04+i*.19,.1+(i%3)*.06,.22,.36,1.02)
def ctr_steel():
    S=steel()
    for i in range(5):lathe(-1+i*.5,.15,0,[(.17,0),(.23,.12),(.23,.3),(.14,.4),(.18,.46)],S if i%2 else mat((.85,.5,.15),.25,1),32);bucket(-1+i*.5,.15,.47,c([.6,0,.35,.13,.8][i],.8,.8),1.3)
def frame(m=None):   # an empty glass counter
    box(0,0,0,2.2,.5,.3,m or mat((.1,.1,.12),.4));box(0,0,.92,2.24,.52,.03,mat((.85,.9,.9),.1));[box(x,0,.3,.03,.5,.63,steel()) for x in(-1.1,1.1)]
def ctr_gold():
    frame(mat((.32,.05,.06),.4));gold=mat((1,.62,.15),.18,1);red=mat((.5,.02,.06),.95);box(0,.44,.3,2.2,.02,.6,mat((.95,.85,.7),.4,emit=.3))
    for q,z in enumerate((.32,.62)):
        box(0,.02,z-.015,2.16,.42,.012,mat((.9,.95,.95),.2))
        for i in range(9):
            X=-.96+i*.24;V=[(-.1,0,0),(.1,0,0),(.1,.12,.2),(-.1,.12,.2)];mesh(V,[(0,1,2,3)],red,loc=(X,.08,z))
            if (i+q)%2:
                for a in range(22):t=math.pi*(.02+.96*a/21);ball(X+math.cos(t)*.065,.13-.06*math.sin(t),z+.17-.12*math.sin(t),.009 if a!=10 else .02,gold)
            else:
                for a in range(3):
                    for d in range(3):bpy.ops.mesh.primitive_torus_add(location=(X-.06+a*.06,.10+d*.03,z+.05+d*.05),rotation=(math.pi/2-.5,0,0),major_radius=.017,minor_radius=.005);bpy.context.object.data.materials.append(gold)
def ctr_desk():
    w=mat((.50,.31,.16),.45);box(0,0,0,2.1,.55,.76,w);[box(-.7+i*.7,-.012,.08,.62,.02,.6,mat((.58,.37,.2),.45)) for i in range(3)];box(0,-.04,.76,2.2,.62,.04,mat((.62,.42,.24),.35))
    P=mat((.93,.93,.9),.7);[box(-.75,.1,.80+k*.012,.21,.28,.01,P,rz=R.uniform(-.06,.06)) for k in range(9)];[box(-.42,.1,.80+k*.02,.2,.26,.018,mat(c(R.random(),.5,.6),.7),rz=R.uniform(-.1,.1)) for k in range(5)];lathe(.05,.2,.8,[(.035,0),(.035,.1)],mat((.1,.2,.4),.4));[box(.03+k*.013,.2,.82,.007,.007,.15,mat(c(k*.3,.8,.6),.5)) for k in range(4)];box(.6,.1,.8,.3,.22,.03,mat((.1,.1,.11),.4));box(.6,.12,.83,.26,.16,.004,mat((.8,.8,.78),.6))
def ctr_cloth():
    box(0,0,0,2.2,.55,.86,mat((.42,.24,.11),.45));[box(-.73+i*.73,-.012,.08,.66,.02,.7,mat((.5,.3,.15),.45)) for i in range(3)];box(0,-.05,.86,2.3,.65,.04,mat((.62,.42,.24),.3));gold=mat((1,.66,.2),.35,.7)
    for i in range(3):
        for k in range([4,2,5][i]):q=R.choice(SILK);fold(-.8+i*.75,.9+k*.045,.42,.044,mat(c(*q),.6),gold,.06,.34)
    q=R.choice(SILK);N=30;V=[(.38+(a/N-.5)*.5,-.055-.02*math.sin(a/N*math.pi*7)*b,.905-b*.55) for a in range(N+1) for b in(0,1)];Fc=[(a*2,a*2+1,a*2+3,a*2+2) for a in range(N)];mesh(V,Fc,mat(c(*q),.55),smooth=True);mesh([(x,y-.004,z if i%2 else .45) for i,(x,y,z) in enumerate(V[(a//2)*2+1] for a in range(2*N+2))],Fc,gold,smooth=True)
def ctr_watch():
    frame(mat((.12,.14,.2),.4));box(0,.44,.3,2.2,.02,.6,mat((.8,.88,.95),.4,emit=.3))
    for z in(.32,.62):
        box(0,.02,z-.015,2.16,.42,.012,mat((.9,.95,.95),.2))
        for i in range(14):
            X=-.98+i*.15;box(X,.08,z,.11,.12,.05,mat((.07,.07,.14) if i%2 else (.45,.03,.06),.8));s_=mat([(.3,.14,.06),(.05,.05,.05),(.8,.8,.82),(.95,.7,.3)][R.randrange(4)],.3,.5);box(X,.07,z+.05,.026,.02,.15,s_);o=lathe(0,0,0,[(.03,0),(.03,.012),(.001,.014)],mat((.85,.85,.87),.2,1),24);o.location=(X,.07,z+.125);o.rotation_euler=(math.pi/2,0,0);o=lathe(0,0,0,[(.023,0),(.023,.016),(.001,.016)],mat((.93,.93,.9) if i%3 else (.02,.03,.08),.3),24);o.location=(X,.07,z+.125);o.rotation_euler=(math.pi/2,0,0)
SHOP=[kirana,cloth,mobile,pharmacy,fruit,hardware,food,sweets,shoes,cosmetics,electronics,books,jewel,salon,utensils,saree,grain,bags,eatery,electric,toys,tailor,moto,bakery,flowers,furniture,watches,office];CTR=[ctr_wood,ctr_glass,ctr_sweet,ctr_crates,ctr_food,ctr_sacks,ctr_rack,ctr_steel,ctr_gold,ctr_desk,ctr_cloth,ctr_watch]
def light(loc,size,e,rot,col=(1,.95,.86)):
    l=bpy.data.lights.new('a','AREA');l.size=size[0];l.shape='RECTANGLE';l.size_y=size[1];l.energy=e*.42;l.color=col;o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=rot;bpy.context.scene.collection.objects.link(o)
def shoot(name,w,h,sx,cz,top=False):
    s=bpy.context.scene;cd=bpy.data.cameras.new('c');cd.type='ORTHO';cd.ortho_scale=sx;co=bpy.data.objects.new('c',cd);s.collection.objects.link(co);s.camera=co
    if top:co.location=(0,0,5)
    else:co.location=(0,-6,cz);co.rotation_euler=(math.pi/2,0,0)
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=f'{O}/{name}.png';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';bpy.ops.render.render(write_still=True);print('done',name,flush=True)
def depth(name,w,h,y0=.5,y1=-.5):   # the same view again, every thing in the grey of how far it stands out from the back wall
    s=bpy.context.scene
    for m in bpy.data.materials:
        if not m.use_nodes:continue
        t=m.node_tree;out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');b=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None);N=lambda k:t.nodes.new(k);g=N('ShaderNodeNewGeometry');x=N('ShaderNodeSeparateXYZ');r=N('ShaderNodeMapRange');e=N('ShaderNodeEmission');L=t.links.new
        L(g.outputs['Position'],x.inputs[0]);L(x.outputs['Y'],r.inputs['Value']);r.inputs['From Min'].default_value=y0;r.inputs['From Max'].default_value=y1;L(r.outputs[0],e.inputs[0]);a=b.inputs['Alpha'] if b else None
        if a is not None and (a.is_linked or a.default_value<.99):
            q=N('ShaderNodeMixShader');p=N('ShaderNodeBsdfTransparent');L(p.outputs[0],q.inputs[1]);L(e.outputs[0],q.inputs[2]);L(a.links[0].from_socket,q.inputs[0]) if a.is_linked else setattr(q.inputs[0],'default_value',0);L(q.outputs[0],out.inputs[0])
        else:L(e.outputs[0],out.inputs[0])
    for o in list(bpy.data.objects):
        if o.type=='LIGHT':bpy.data.objects.remove(o)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=0;s.view_settings.view_transform='Raw';s.cycles.use_denoising=False;s.cycles.samples=24;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=f'{O}/{name}_d.png';bpy.ops.render.render(write_still=True)
for i,f in enumerate(SHOP):
    if ONLY and f'shop{i}' not in ONLY and 'shops' not in ONLY:continue
    s=reset();R.seed(100+i);f();light((0,-1.5,2.6),(3,.5),95,(.75,0,0));light((0,-3,1.2),(3,2),45,(1.4,0,0));shoot(f'shop{i}',1280,1000,3.0,2.344/2);depth(f'shop{i}',640,500)
for i,f in enumerate(CTR):
    if ONLY and f'ctr{i}' not in ONLY and 'ctrs' not in ONLY:continue
    s=reset();s.render.film_transparent=True;R.seed(200+i);f();light((0,-1.5,2.6),(3,.5),80,(.75,0,0));light((0,-3,1.2),(3,2),45,(1.4,0,0));shoot(f'ctr{i}',1280,560,3.0,1.3125/2)
def heap(k):
    if k!='steamer':box(0,-1,-.09,3,2,.03,mat((.10,.07,.04),.9))
    if k=='banana':
        for i in range(12):
            X,Y=(i%4-1.5)*.2,(i//4-1)*.26
            for q in range(7):b=ball(X+(q-3)*.028,Y+.02*abs(q-3),.05+R.random()*.04,.02,mat(c(.13,.87,R.uniform(.78,.93)),.5));b.scale=(.019,.1,.022);b.rotation_euler=(0,0,(q-3)*.1)
        box(0,-.6,-.05,2,1.2,.02,mat((.2,.3,.1)))
    elif k=='marigold':
        for _ in range(420):
            x,y=R.uniform(-.42,.42),R.uniform(-.42,.42);col=c(R.choice([.08,.11,.13,.13]),.95,.95);ball(x,y,R.uniform(0,.06),.032,mat(tuple(v*.6 for v in col),.9),.7)
            for a in range(7):ball(x+math.cos(a*.9)*.021,y+math.sin(a*.9)*.021,.03+R.uniform(0,.06),.013,mat(col,.8))
    elif k=='cauli':
        for i in range(20):
            X,Y=(i%4-1.5)*.21+R.uniform(-.02,.02),(i//4-2)*.2
            for a in range(7):b=ball(X+math.cos(a*.9)*.085,Y+math.sin(a*.9)*.085,.02,.05,mat(c(.29,.65,R.uniform(.35,.55)),.7));b.scale=(.06,.04,.03)
            for _ in range(60):q=R.random()**.5*.075;a=R.random()*6.28;ball(X+math.cos(a)*q,Y+math.sin(a)*q,.07+.03*(1-q/.075),.014,mat((.88,.84,.68),.9))
    elif k=='steamer':
        lathe(0,0,0,[(.36,0),(.36,.1),(.4,.1),(.4,.12)],steel(),48)
        for i,(a,q) in enumerate([(0,0)]+[(t*1.047,.13) for t in range(6)]+[(t*.524,.265) for t in range(12)]):
            X,Y=math.cos(a)*q,math.sin(a)*q;ball(X,Y,.16,.062,mat((.9,.83,.68),.45),.7)
            for p in range(9):ball(X+math.cos(p*.7)*.022,Y+math.sin(p*.7)*.022,.2,.011,mat((.93,.87,.74),.5))
    elif k=='basketveg':
        for i in range(9):
            X,Y=(i%3-1)*.27,(i//3-1)*.27;g=c(R.uniform(.25,.36),R.uniform(.6,.85),R.uniform(.3,.6))
            for _ in range(60):b=ball(X+R.uniform(-.13,.13),Y+R.uniform(-.13,.13),R.uniform(0,.08),.03,mat(tuple(v*R.choice([.7,1,1.25]) for v in g),.6));b.scale=(.018,.05,.012);b.rotation_euler=(R.uniform(-.4,.4),R.uniform(-.4,.4),R.random()*6)
    elif k=='fabric':
        for i in range(4):
            for q in range(9):box((i-1.5)*.21,-.42+q*.095,0,.195,.088,.05+R.random()*.03,mat(c(R.random(),R.uniform(.4,.9),R.uniform(.4,.95)),.85))
    else:
        r,cs,sq=heapm(k);n=int(.9/r/2)+2
        for l in range(2):
            for i in range(-n,n):
                for j in range(-n,n):ball((i+.5*(j%2)+l*.5)*r*1.95+R.uniform(-.2,.2)*r,j*r*1.72+l*r+R.uniform(-.2,.2)*r,l*r*1.3+R.random()*.3*r,r*R.uniform(.88,1.06),mat(R.choice(cs),.35),sq)
for k in('apple','orange','banana','tomato','onion','potato','cauli','marigold','steamer','basketveg','fabric'):
    if ONLY and k not in ONLY:continue
    s=reset();R.seed(300);s.render.film_transparent=k=='steamer';heap(k);light((-1.2,1.2,2.2),(1,1),55,(-.5,-.45,0));shoot('h_'+k,256,256,.74 if k!='steamer' else .84,0,True)
