"""Poses Rocketbox figures (MIT) in Blender for the statues and the washing women: python (bpy) landmarks_statues.py <rocketbox Adults folder> <out folder> [preview]"""
import bpy,sys,math,numpy as np,os
from mathutils import Matrix,Vector,Quaternion
SRC,OUT=sys.argv[1:3]
# bone: list of (axis in world, degrees) turned about the bone's head; figure faces -Y, X is its left
F=(1,0,0);T=(0,0,1);S=(0,1,0)   # F: pitch  T: turn  S: roll sideways
def aim(o,b,d):o.setdefault('_aim',[]).append((b,d));return o
# directions in figure space: (left, forward, up)
POSES={
 'hips':('Male_Adult_08',1700,[('L UpperArm',(.75,-.25,-.75)),('L Forearm',(-.72,.45,-.12)),('R UpperArm',(-.75,-.25,-.75)),('R Forearm',(.72,.45,-.12)),('L Thigh',(.16,.02,-1)),('R Thigh',(-.16,.02,-1))]),
 'musket':('Male_Adult_08',1500,[('L UpperArm',(.25,.85,-.12)),('L Forearm',(-.28,.95,.15)),('R UpperArm',(-.75,.35,-.25)),('R Forearm',(.55,.7,.32)),('L Thigh',(.12,.42,-1)),('L Calf',(.05,-.08,-1)),('R Thigh',(-.14,-.35,-1)),('R Calf',(-.05,-.5,-1))]),
 'spear':('Male_Adult_10',1500,[('L UpperArm',(.3,.05,-1)),('L Forearm',(.12,.25,-1)),('R UpperArm',(-.6,.35,-.55)),('R Forearm',(-.25,.75,.65)),('L Thigh',(.12,.05,-1)),('R Thigh',(-.12,0,-1))]),
 'bow':('Male_Adult_07',1500,[('L UpperArm',(.35,1,.12)),('L Forearm',(.1,1,.1)),('R UpperArm',(-.9,.15,.1)),('R Forearm',(.62,.72,.12)),('L Thigh',(.1,.45,-1)),('L Calf',(0,0,-1)),('R Thigh',(-.16,-.42,-1)),('R Calf',(-.05,-.4,-1))]),
 'khukuri':('Male_Adult_17',1500,[('L UpperArm',(.4,.75,-.4)),('L Forearm',(-.45,.85,.2)),('R UpperArm',(-.75,-.1,.55)),('R Forearm',(-.1,.25,1)),('L Thigh',(.14,.62,-.9)),('L Calf',(.05,-.15,-1)),('R Thigh',(-.16,-.42,-1)),('R Calf',(-.08,-.55,-1))]),
 'kneel':('Male_Adult_10',1500,[('L UpperArm',(.3,.85,-.35)),('L Forearm',(-.2,1,.05)),('R UpperArm',(-.35,.75,-.5)),('R Forearm',(.15,1,.1)),('L Thigh',(.15,1,-.1)),('L Calf',(.03,-.08,-1)),('R Thigh',(-.16,.15,-1)),('R Calf',(-.05,-1,-.12))],14),
 'wash':('Female_Adult_05',1900,[('L UpperArm',(.15,.75,-.75)),('L Forearm',(-.2,.55,-.85)),('R UpperArm',(-.15,.8,-.65)),('R Forearm',(.2,.6,-.8)),('L Thigh',(.28,1,.32)),('L Calf',(.02,-.42,-1)),('R Thigh',(-.28,1,.32)),('R Calf',(-.02,-.42,-1))],38),
 'wring':('Female_Adult_09',1900,[('L UpperArm',(.35,.5,-.85)),('L Forearm',(-.35,.95,.15)),('R UpperArm',(-.35,.5,-.85)),('R Forearm',(.35,.95,.1)),('L Thigh',(.1,.06,-1)),('R Thigh',(-.1,-.05,-1))],12)}
ONLY=sys.argv[3:]
for name,(who,tris,aims,*bend) in POSES.items():
    if ONLY and name not in ONLY:continue
    bpy.ops.wm.read_factory_settings(use_empty=True);d=f'{SRC}/{who}';fbx=[f for f in os.listdir(d+'/Export') if f.endswith('.fbx')][0];bpy.ops.import_scene.fbx(filepath=f'{d}/Export/{fbx}',use_anim=False)
    arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];ms=[o for o in bpy.data.objects if o.type=='MESH' and 'hipoly' in o.name.lower()] or [max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))]
    bpy.context.view_layer.update();pb=arm.pose.bones;W=arm.matrix_world;pre=[b.name for b in pb if b.name.endswith(' Pelvis')][0][:-7]
    def head(b):return W@pb[pre+' '+b].head
    def rot(b,q):
        p=pb[pre+' '+b];M=W@p.matrix;h=M.translation.copy();p.matrix=W.inverted()@(Matrix.Translation(h)@q.to_matrix().to_4x4()@Matrix.Translation(-h)@M);bpy.context.view_layer.update()
    # which way does it face? left = L thigh - R thigh, up = z
    L=(head('L Thigh')-head('R Thigh')).normalized();U=Vector((0,0,1));Fw=L.cross(U).normalized();
    toe=(head('L Toe0')-head('L Foot'));Fw=Fw if Fw.dot(toe)>0 else -Fw
    vec=lambda t:(L*t[0]+Fw*t[1]+U*t[2]).normalized()
    if bend:
        for b in('Spine','Spine1'):rot(b,Quaternion(U.cross(Fw).normalized(),math.radians(bend[0]/2)))
    for b,t in aims:
        side=b[0];ch={'UpperArm':'Forearm','Forearm':'Hand','Thigh':'Calf','Calf':'Foot'}[b[2:]];cur=(head(f'{side} {ch}')-head(b)).normalized();rot(b,cur.rotation_difference(vec(t)))
    # flat feet again
    for s_ in'LR':
        cur=(head(s_+' Toe0')-head(s_+' Foot'));tgt=Fw*math.hypot(cur.dot(Fw),0.0001)+0*U;tgt=(Fw*.92+U*-.38);
        if name not in('kneel',) or s_=='L':rot(s_+' Foot',cur.normalized().rotation_difference(tgt.normalized()))
    dg=bpy.context.evaluated_depsgraph_get();P,C=[],[]
    for m in ms:
        ev=m.evaluated_get(dg);me=bpy.data.meshes.new_from_object(ev,depsgraph=dg);o=bpy.data.objects.new('x',me);bpy.context.collection.objects.link(o);o.matrix_world=m.matrix_world.copy();n=len(me.polygons)*2 if len(me.polygons[0].vertices)==4 else len(me.polygons)
        # weld the seams so that the thinning does not tear them
        import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=bm.faces);n=len(bm.faces);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4/max(m.matrix_world.to_scale()));bm.to_mesh(me);bm.free()
        mats=[s.material for s in m.material_slots]
        mod=o.modifiers.new('d','DECIMATE');mod.ratio=min(1,tris/n);bpy.context.view_layer.update();dg2=bpy.context.evaluated_depsgraph_get();me2=bpy.data.meshes.new_from_object(o.evaluated_get(dg2),depsgraph=dg2);me2.calc_loop_triangles();me2.transform(m.matrix_world)
        # colours from the picture of the body and the head
        img={}
        for i,mt in enumerate(mats):
            k='head' if 'head' in mt.name.lower() else 'opacity' if 'opac' in mt.name.lower() else 'body';f=[q for q in os.listdir(d+'/Textures') if q.endswith(k+'_color.tga')]
            if f:im=bpy.data.images.load(f'{d}/Textures/{f[0]}',check_existing=True);w,h=im.size;img[i]=(np.full((2,2,4),.1,'f4') if not w else np.array(im.pixels[:],'f4').reshape(h,w,-1),k)
        uvl=me2.uv_layers.active.data;co=[v.co for v in me2.vertices];nr=me2.corner_normals
        for t in me2.loop_triangles:
            if img.get(t.material_index,(0,''))[1]=='opacity' and name not in('wash','wring'):continue
            for l in t.loops:
                v=co[me2.loops[l].vertex_index];nn=nr[l].vector;c=(.5,.5,.5)
                if t.material_index in img:
                    a=img[t.material_index][0];u=uvl[l].uv;c=a[int(u.y%1*(a.shape[0]-1)),int(u.x%1*(a.shape[1]-1)),:3]
                # game frame of a figure: +x its left..., y up, +z the way it faces
                P.append([v.dot(L),v.z,v.dot(Fw),nn.dot(L),nn.z,nn.dot(Fw),*[float(q) for q in c]]);C.append(t.material_index)
    P=np.array(P,'f4');o0=np.array([P[:,0].mean(),P[:,1].min(),P[:,2].mean()]);P[:,:3]-=o0;
    hd={b:[(head(b)).dot(L),head(b).z,head(b).dot(Fw)] for b in('L Hand','R Hand','Head','Pelvis')};
    np.savez(f'{OUT}/{name}.npz',P=P,bones=np.array(list(hd.values()),'f4')-o0,mat=np.array(C));print(name,len(P)//3,'tris height',P[:,1].max().round(2),np.round(P[:,:3].min(0),2),np.round(P[:,:3].max(0),2),flush=True)
