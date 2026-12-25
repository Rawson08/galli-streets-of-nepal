"""Poses the Rocketbox animals (MIT; rigged, but they come without animation) and bakes every pose into a table of vertex positions.
Run with Blender as a module: python -I tools/bake_life_animals.py <rocketbox folder> <out folder> [preview.png]
Writes animals.bin (gzip: per species uv, index, then frames of int16 xyz (1/8192 m * k) + int8 normal) and animals.json."""
import bpy,sys,math,json,gzip,numpy as np
from mathutils import Matrix,Vector
SRC,OUT=sys.argv[1],sys.argv[2];PRE=sys.argv[3] if len(sys.argv)>3 else None
SP={'cow':('Cow_Brown_01',1150),'goat':('Goat_Brown_01',800),'dog':('Dog_GermanShepard_01',850),'hen':('Bird_Rooster_Brown_01',420)}
rad=math.radians;blob=b'';meta={}
for sp,(f,tris) in SP.items():
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=f'{SRC}/{f}.fbx')
    arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];me=[o for o in bpy.data.objects if o.type=='MESH'][0]
    bpy.context.view_layer.objects.active=me
    d=me.modifiers.new('d','DECIMATE');n=sum(len(p.vertices)-2 for p in me.data.polygons);d.ratio=min(1,tris/n);bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d')
    tr=me.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_move_to_index(modifier='t',index=0);bpy.ops.object.modifier_apply(modifier='t')
    PB={b.name.split(' ',1)[1] if ' ' in b.name else b.name:b for b in arm.pose.bones};B=lambda k:PB[k]
    up=lambda:bpy.context.view_layer.update();up();W=arm.matrix_world.copy();pos=lambda k:W@B(k).head
    fw=pos('Head')-pos('Pelvis');fw.z=0;fw.normalize();lat=Vector((0,0,1)).cross(fw).normalized()   # lat = the animal's left
    rest={b.name:b.matrix_basis.copy() for b in arm.pose.bones}
    def reset():
        for b in arm.pose.bones:b.matrix_basis=rest[b.name]
        up()
    def rot(k,deg,ax=None):   # turn a bone about a world axis through its own joint; + = the far end swings forward (for legs hanging down)
        if k not in PB:return
        b=B(k);h=W@b.head;M=Matrix.Translation(h)@Matrix.Rotation(rad(-deg),4,ax or lat)@Matrix.Translation(-h);b.matrix=W.inverted()@M@W@b.matrix;up()
    cuts=[]
    def shot(root=None,floor='all'):
        dg=bpy.context.evaluated_depsgraph_get();e=me.evaluated_get(dg);m=e.to_mesh();P=np.array([(e.matrix_world@v.co)[:] for v in m.vertices]);R=np.array(e.matrix_world.to_3x3().inverted().transposed());N=np.array([R@np.array(c.vector[:]) for c in m.corner_normals]);e.to_mesh_clear()
        F=np.array(fw);L=np.array(lat);P=np.stack([P@F,P[:,2],P@-L],1);N=np.stack([N@F,N[:,2],N@-L],1);N/=np.linalg.norm(N,axis=1,keepdims=True)
        if root is not None:P=P@root.T;N=N@root.T
        cuts.append([P,N,floor])
    leg=lambda s,front:(s+(' UpperArm' if front else ' Thigh'),s+(' Forearm' if front else ' Calf'),s+(' Hand' if front else ' Foot'))
    def stride(p,ph,A,flex):
        for s,fr,q in ph:
            t=2*math.pi*(p+q);a,b,c=leg(s,fr);sw=math.cos(t);lift=max(0,-math.sin(t))   # lift while the leg comes forward
            rot(a,A*sw+(flex*.35*lift if not fr else flex*.25*lift));rot(b,-flex*lift if fr else flex*-.75*lift);rot(c,-flex*.6*lift if fr else flex*.55*lift)
    clips={}
    def clip(name,n,fn):
        a=len(cuts)
        for i in range(n):reset();fn(i/n)
        clips[name]=[a,n]
    s=lambda t,k=1,o=0:math.sin(2*math.pi*(t*k+o))
    Z=Vector((0,0,1))
    def tail(t,A,dn=0):
        for j,k in enumerate(['Tail','Tail1','Tail2','Tail3']):rot(k,A*s(t,1,-.12*j),Z);dn and rot(k,dn)
    def head(d,side=0):
        for k in('Neck','Neck1','Neck2','Head'):rot(k,d/4);side and rot(k,side/4,Z)
    if sp=='hen':
        two=[('L',0,0),('R',0,.5)]
        clip('idle',4,lambda t:(head(6*s(t),14*s(t,1,.2)),shot()))
        clip('walk',8,lambda t:(stride(t,two,26,50),head(9*s(t,2)),shot()))
        clip('eat',4,lambda t:(rot('Pelvis',-28),rot('L Thigh',28),rot('R Thigh',28),head(-70-16*s(t)),shot()))
    else:
        dog=sp=='dog';dn={'dog':-30,'cow':0,'goat':0}[sp];lift=0
        clip('idle',6,lambda t:(tail(t,22 if dog else 14,dn),head(4*s(t)-(6 if dog else 10),16*s(t,1,.3)),shot()))
        w=[('L',0,0),('L',1,.75),('R',0,.5),('R',1,.25)] if not dog else [('L',0,0),('R',1,.05),('R',0,.5),('L',1,.55)]
        clip('walk',12,lambda t:(stride(t,w,{'cow':17,'goat':20,'dog':25}[sp],{'cow':42,'goat':46,'dog':55}[sp]),head((-14 if sp=='cow' else -6)+3*s(t,2)),tail(t,9,dn),shot()))
        if not dog:clip('eat',4,lambda t:([rot(k,d+s(t)) for k,d in zip(('Neck','Neck1','Neck2','Head'),(0,-58,-34,8) if sp=='cow' else (0,-52,-30,0))],tail(t,16,dn),shot()))
        def fold(t):
            for x in'LR':
                rot(x+' UpperArm',-38);rot(x+' Forearm',118);rot(x+' Hand',-150 if not dog else -4)
                rot(x+' Thigh',62);rot(x+' Calf',-92);rot(x+' Foot',88)
        clip('lie',4,lambda t:(fold(t),head(3*s(t)+(4 if dog else -6),(10 if dog else 26)+6*s(t,1,.3)),tail(t,10,-22 if dog else 0),shot(floor='belly')))
        if dog:
            c,q=math.cos(rad(86)),math.sin(rad(86));S=np.array([[1,0,0],[0,c,-q],[0,q,c]])
            clip('side',1,lambda t:([ (rot(x+' UpperArm',24+z),rot(x+' Forearm',-20),rot(x+' Thigh',20-z),rot(x+' Calf',-22)) for x,z in(('L',8),('R',-8))],head(-34),shot(S)))
            def sit(t):
                rot('Pelvis',33)
                for x in'LR':rot(x+' Thigh',50);rot(x+' Calf',-105);rot(x+' Foot',72);rot(x+' UpperArm',-35);rot(x+' Forearm',2)
                head(-34+3*s(t),14*s(t,1,.2));tail(t,16,-22);shot()
            clip('sit',4,sit)
    m=me.data;uvl=m.uv_layers.active.data;tri=np.array([p.vertices[:] for p in m.polygons]).reshape(-1);loops=np.array([list(p.loop_indices) for p in m.polygons]).reshape(-1);uv=np.array([u.uv[:] for u in uvl])[loops];N0=cuts[0][1][loops]
    key=np.round(np.c_[tri,uv*2048,N0*2.2]).astype(int);_,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.reshape(-1);vi=tri[first];li=loops[first];nv=len(vi)
    # belly = lowest body point that is not a leg
    gn={g.index:g.name for g in me.vertex_groups};body=[];notail=[]
    for v in m.vertices:
        g=max(v.groups,key=lambda g:g.weight,default=None);body.append(bool(g) and any(k in gn[g.group] for k in('Spine','Pelvis')));notail.append(not g or 'Tail' not in gn[g.group])
    body=np.array(body);notail=np.array(notail);cen=np.array([cuts[0][0][:,0].mean(),0,cuts[0][0][:,2].mean()]);R=2.0;fr=[]
    for P,N,fl in cuts:
        P=P-cen;P[:,1]-=(P[body,1].min()+(.06 if sp=='cow' else .03) if fl=='belly' else P[notail,1].min());P=np.clip(P/R,-1,1);fr.append(np.round(P[vi]*32767).astype('<i2').T.tobytes());fr.append(np.round(N[li]*127).astype('i1').T.tobytes())
    if inv.max()>65535:raise SystemExit('too big')
    o=len(blob);uvq=np.round(np.clip(uv[first]*[1,-1]+[0,1],0,1)*65535).astype('<u2');b=uvq.tobytes()+inv.astype('<u2').tobytes()+b''.join(fr);b+=b'\0'*(-len(b)%4);blob+=b
    P0=cuts[0][0];meta[sp]=dict(o=o,nv=nv,ni=len(inv),nf=len(cuts),R=R,clips=clips,size=[round(float(x),2) for x in np.ptp(P0,0)]);print(sp,meta[sp],flush=True)
open(OUT+'/animals.bin','wb').write(gzip.compress(blob,9));json.dump(meta,open(OUT+'/animals.json','w'),separators=(',',':'));print('KB',len(gzip.compress(blob,9))>>10)
