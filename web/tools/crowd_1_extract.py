"""Crowd, step 1 (needs bpy): Rocketbox people and movement clips -> plain arrays. usage: python crowd_1_extract.py <rocketbox folder> <out folder> [names...]"""
import sys,os,glob,bpy,json,numpy as np
from mathutils import Matrix
R,O=sys.argv[1:3];os.makedirs(O,exist_ok=True);only=sys.argv[3:]
B=['Pelvis','Spine','Spine1','Spine2','Neck','Head']+[f'{s} {b}' for s in 'LR' for b in ['Clavicle','UpperArm','Forearm','Hand','Finger2','Thigh','Calf','Foot','Toe0']]
FULL=['Bip01 '+b for b in B];C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))   # z up, facing -y -> y up, facing +z
def keep(bone):
    b=bone
    while b:
        n=b.name
        if n in FULL:return FULL.index(n)
        for s in 'LR':
            if n.startswith(f'Bip01 {s} Finger') and not n.startswith(f'Bip01 {s} Finger0'):return FULL.index(f'Bip01 {s} Finger2')
        b=b.parent
    return 0
def fresh(f):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=f);return next(o for o in bpy.data.objects if o.type=='ARMATURE')
for d in sorted(glob.glob(R+'/Assets/Avatars/*/*')):
    name=os.path.basename(d)
    if only and name not in only:continue   # the word clips = only the movements
    f=f'{d}/Export/{name}.fbx'
    if not os.path.exists(f):continue
    arm=fresh(f);arm.animation_data_clear();mw=C@arm.matrix_world;rest=[]
    pre=next(b.name for b in arm.data.bones if b.name.endswith('Pelvis')).replace('Pelvis','')
    if pre!='Bip01 ':
        for n in [b.name for b in arm.data.bones]:arm.data.bones[n].name=n.replace(pre,'Bip01 ')
        for o in bpy.data.objects:
            if o.type=='MESH':
                for g in o.vertex_groups:g.name=g.name.replace(pre,'Bip01 ')
    for n in FULL:
        b=arm.data.bones.get(n)
        if not b:print('  no bone',n);b=arm.data.bones['Bip01 Pelvis']
        m=mw@b.matrix_local;rest.append([list(r) for r in (Matrix.Translation(m.to_translation())@m.to_quaternion().to_matrix().to_4x4())])
    km={b.name:keep(b) for b in arm.data.bones};out={'rest':np.array(rest)}
    P=[];N=[];U=[];W=[];M=[];T=[]
    for o in [o for o in bpy.data.objects if o.type=='MESH']:
        me=o.data;me.calc_loop_triangles();w=C@o.matrix_world;nm=w.to_3x3().inverted().transposed();gn=[km.get(g.name,-1) for g in o.vertex_groups]
        vw=np.zeros((len(me.vertices),len(FULL)),np.float32)
        for v in me.vertices:
            for g in v.groups:
                if gn[g.group]>=0:vw[v.index,gn[g.group]]+=g.weight
        vw/=np.maximum(vw.sum(1,keepdims=True),1e-6);co=np.array([list(w@v.co) for v in me.vertices]);uv=me.uv_layers.active.data;cn=me.corner_normals;key={}
        mats=['head' if 'head' in m.name.lower() else 'opacity' if 'opac' in m.name.lower() else 'body' for m in me.materials]
        for t in me.loop_triangles:
            tri=[]
            for li,vi in zip(t.loops,t.vertices):
                n=(nm@cn[li].vector).normalized();u=uv[li].uv;k=(vi,round(u[0],5),round(u[1],5),round(n[0],2),round(n[1],2),round(n[2],2),t.material_index)
                if k not in key:key[k]=len(P);P.append(co[vi]);N.append(list(n));U.append(list(u));W.append(vw[vi]);M.append(['body','head','opacity'].index(mats[t.material_index]))
                tri.append(key[k])
            T.append(tri)
    out.update(P=np.array(P,np.float32),N=np.array(N,np.float32),U=np.array(U,np.float32),W=np.array(W,np.float32),M=np.array(M),T=np.array(T));np.savez_compressed(f'{O}/{name}.npz',**out);p=out['P'];print('PERSON',name,'tris',len(T),'verts',len(P),'by part',np.bincount(out['M']),'low',p.min(0).round(2),'high',p.max(0).round(2),'head at',np.round(out['rest'][5][:3,3],2),flush=True)
if not only or 'clips' in only:
    clips={};meta={}
    for f in sorted(glob.glob(R+'/Assets/Animations/*/*.fbx')):
        n=os.path.basename(f).replace('.max.fbx','');arm=fresh(f);a=arm.animation_data.action;f0,f1=[int(round(x)) for x in a.frame_range];sc=bpy.context.scene;mw=C@arm.matrix_world;Q=[];L=[]
        for t in range(f0,f1+1):
            sc.frame_set(t);q=[]
            for b in FULL:
                pb=arm.pose.bones.get(b);q.append(list((mw@pb.matrix).to_quaternion()) if pb else [1,0,0,0])
            Q.append(q);L.append(list((mw@arm.pose.bones['Bip01 Pelvis'].matrix).to_translation()))
        clips[n+'_q']=np.array(Q,np.float32);clips[n+'_p']=np.array(L,np.float32);th=arm.data.bones['Bip01 L Thigh'];mb=[(mw@arm.data.bones[x].matrix_local).to_translation() for x in ('Bip01 L Thigh','Bip01 L Calf','Bip01 L Foot')];meta[n]={'fps':sc.render.fps,'frames':len(Q),'leg':(mb[0]-mb[1]).length+(mb[1]-mb[2]).length};print('CLIP',n,meta[n],'pelvis',np.round(L[0],2),flush=True)
    np.savez_compressed(O+'/clips.npz',**clips);json.dump(meta,open(O+'/clips.json','w'))
