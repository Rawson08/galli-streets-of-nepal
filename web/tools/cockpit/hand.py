# The gripping hand: the MIT-licensed "generic-hand" of the WebXR input profiles, its fingers closed round a bar.
# Result in the grip's own frame: x = along the bar towards the thumb, y = from the bar out through the back of the hand, z = the way the fingers point.
import os,bpy,numpy as np,math
from geo import nrm,A
# from the npm package @webxr-input-profiles/assets, unpacked in GALLI_SRC/cockpit/hand
SRC=os.environ.get('GALLI_SRC','build/src')+'/cockpit/hand/package/dist/profiles/generic-hand/left.glb'
def rod(a,v):
    # smallest turn that takes direction a to direction v
    a=nrm(a);v=nrm(v);c=a@v;k=np.cross(a,v);K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+K+K@K/(1+c+1e-9)
def ax(u,a):
    K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def hand(r=.0165,levels=1,C=(.0125,0,-.0445),slant=-.27):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=SRC);arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];ob=bpy.data.objects['l_handMeshNode'];ob.modifiers.clear()
    H={b.name:np.array(arm.matrix_world@b.head_local) for b in arm.data.bones};V=np.array([ob.matrix_world@v.co for v in ob.data.vertices]);names=[g.name for g in ob.vertex_groups];W=np.zeros((len(V),len(names)))
    for i,v in enumerate(ob.data.vertices):
        for g in v.groups:W[i,g.group]=g.weight
    W/=np.maximum(W.sum(1,keepdims=True),1e-9);C=A(*C);D=nrm(A(0,1,slant));cur=-D;X={n:(np.eye(3),np.zeros(3)) for n in names}   # x -> R x + t
    def dist(p):q=p-C;return np.linalg.norm(q-D*(q@D))
    for f,fat,seg in(('index',.0088,3),('middle',.0090,3),('ring',.0084,3),('pinky',.0074,3)):
        J=[H[f'{f}-finger-{n}'] for n in('phalanx-proximal','phalanx-intermediate','phalanx-distal','tip')];R=np.eye(3);P=J[0];lim=[1.45,1.75,1.15]
        for i in range(3):
            L=J[i+1]-J[i];best=None
            for a in np.arange(0,lim[i],.02):
                R2=ax(cur,a)@R;q=P+R2@L;e=dist(q)-(r+fat*(1.02 if i<2 else .95))
                mid=dist(P+R2@L*.5)-(r+fat*.9);cost=abs(e)+max(0,-mid)*4+.0005*abs(a-(.95,1.35,.7)[i])
                if best is None or cost<best[0]:best=(cost,R2,q)
            R=best[1];n=f'{f}-finger-'+('phalanx-proximal','phalanx-intermediate','phalanx-distal')[i];X[n]=(R,P-R@J[i])
            if i==2:X[f'{f}-finger-tip']=X[n]
            P=best[2]
    J=[H['thumb-metacarpal'],H['thumb-phalanx-proximal'],H['thumb-phalanx-distal'],H['thumb-tip']];P=J[0];y0=.030;Q=[C+A(-.002,y0+.010,.036),C+A(.0215,y0-.001,.0085),C+A(.0265,y0-.020,-.012)]
    for i,n in enumerate(('thumb-metacarpal','thumb-phalanx-proximal','thumb-phalanx-distal')):
        d=Q[i]-P;R=rod(J[i+1]-J[i],d);
        if i==0:R=ax(nrm(d),-.25)@R
        X[n]=(R,P-R@J[i]);P=P+nrm(d)*np.linalg.norm(J[i+1]-J[i])
        if i==2:X['thumb-tip']=X[n]
    G=np.stack([X[n][0] for n in names]);t=np.stack([X[n][1] for n in names]);Y=np.einsum('vb,bij,vj->vi',W,G,V)+W@t
    tipness=sum(W[:,i] for i,n in enumerate(names) if n.endswith('distal') or n.endswith('tip'));bare=sum(W[:,i] for i,n in enumerate(names) if n.endswith('distal') or n.endswith('tip') or(n.endswith('intermediate')));knuck=np.zeros(len(V))
    for f in('index','middle','ring','pinky'):
        for n in('phalanx-proximal','phalanx-intermediate'):knuck=np.maximum(knuck,np.exp(-(np.linalg.norm(V-(H[f'{f}-finger-{n}']+A(-.008,0,0)),axis=1)/.010)**2))
    for v,p in zip(ob.data.vertices,Y):v.co=ob.matrix_world.inverted()@__import__('mathutils').Vector(p)
    for nm,a in(('tip',tipness),('bare',bare),('kn',knuck)):
        at=ob.data.attributes.new(nm,'FLOAT','POINT');at.data.foreach_set('value',a.astype(np.float32))
    bpy.context.view_layer.objects.active=ob;ob.select_set(True);w=ob.modifiers.new('w','WELD');w.merge_threshold=1e-5
    if levels:s=ob.modifiers.new('s','SUBSURF');s.levels=levels;d=ob.modifiers.new('d','DECIMATE');d.ratio=.36
    me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();me.calc_loop_triangles();P=np.array([ob.matrix_world@v.co for v in me.vertices]);N=nrm(np.array([v.normal for v in me.vertices]));F=np.array([t.vertices for t in me.loop_triangles]);g=lambda n:np.array([d.value for d in me.attributes[n].data])
    B=np.stack([D,A(-1,0,0)-D*(A(-1,0,0)@D),np.zeros(3)]);B[1]=nrm(B[1]);B[2]=np.cross(B[0],B[1]);
    if B[2][2]>0:B[2]=-B[2]
    f=np.linalg.det(B)<0;P=(P-C)@B.T;N=N@B.T;wr=(H['wrist']-C)@B.T
    return dict(V=P,N=N,F=F[:,::-1] if f else F,tip=g('tip'),bare=g('bare'),kn=g('kn'),wrist=wr,flip=f)
if __name__=='__main__':
    h=hand();print('wrist',h['wrist'],len(h['F']),h['flip']);import sys
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('h');me.from_pydata(h['V'].tolist(),[],h['F'].tolist());o=bpy.data.objects.new('h',me);S=bpy.context.scene;S.collection.objects.link(o);me.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(radius=.0165,depth=.2,rotation=(0,math.pi/2,0));l=bpy.data.lights.new('l','SUN');l.energy=2;q=bpy.data.objects.new('l',l);q.rotation_euler=(.6,.3,0);S.collection.objects.link(q);S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.15,.15,.18,1)
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=.26;k=bpy.data.objects.new('c',c);S.collection.objects.link(k);S.camera=k;S.render.engine='CYCLES';S.cycles.samples=12;S.render.resolution_x=S.render.resolution_y=420
    from mathutils import Vector
    for i,d in enumerate(((0,1,-.45),(0,-1,.1),(1,.2,-.1),(-1,.1,0),(0,.2,1),(.7,.8,-.7))):
        v=Vector(d).normalized();k.location=Vector((0,0,-.02))+v*.6;k.rotation_euler=v.to_track_quat('Z','Y').to_euler();S.render.filepath=f'{sys.argv[1]}/hand{i}.png';bpy.ops.render.render(write_still=True)
