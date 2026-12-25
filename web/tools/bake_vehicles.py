"""Low-poly vehicles (CC BY "Bus Simulator India - Traffic Cars") -> two detail levels, colours stored per vertex. Needs bpy.
usage: python bake_vehicles.py <repo> <out folder>"""
import sys,os,json,bpy,numpy as np
R,O=sys.argv[1:3];os.makedirs(O,exist_ok=True)
V=['Hatchback_01','Hatchback_02','Hatchback_03','Hatchback_04','SUV_01','SUV_02','SUV_03','Luxury_01','Bus_01','Bus_02','Truck_01','Truck_02','Rickshaw_01','Rickshaw_03','EV_01','Motorbike_01','Motorbike_02','Motorbike_03','Motorbike_04']
arr={};info=[]
for i,v in enumerate(V):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'{R}/Data/assets_norm/BSI_{v}.glb')
    ob=[o for o in bpy.context.scene.objects if o.type=='MESH']
    for o in bpy.context.scene.objects:o.select_set(o.type=='MESH')
    bpy.context.view_layer.objects.active=ob[0]
    if len(ob)>1:bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    mc=[]   # per material: base colour factor + its own image
    for m in o.data.materials:
        b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None);col=np.array((.5,.5,.5));img=None
        if b:
            col=np.array(b.inputs['Base Color'].default_value[:3]);q=[x.from_node for x in b.inputs['Base Color'].links];seen=0
            while q and seen<20:
                n=q.pop();seen+=1
                if n.type=='TEX_IMAGE' and img is None:img=n.image
                elif n.type in('MIX','MIX_RGB'):
                    for s in n.inputs:
                        if s.type=='RGBA' and not s.links:col=np.array(s.default_value[:3])
                q+=[l.from_node for s in n.inputs for l in s.links]
            if q or img:
                if not any(n.type in('MIX','MIX_RGB') for n in m.node_tree.nodes):col=np.ones(3)
        px=None
        if img:
            w,h=img.size;px=np.array(img.pixels[:],np.float32).reshape(h,w,4)[:,:,:3];px=np.where(px<=.04045,px/12.92,((px+.055)/1.055)**2.4) if img.colorspace_settings.name=='sRGB' else px
        mc.append((col,px));print('MAT',v,m.name,col.round(2),img and img.name)
    full=len(o.data.polygons);tl=[]
    if v[:3] in('Bus','Tru','Ric'):   # finer faces so windows and paint survive as face colours
        import bmesh
        for L_ in(1.2,.6,.45) if v[:3]=='Bus' else (.8,.4):
            bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=bm.faces);bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>L_],cuts=1);bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    for lod,t in(('n',4500 if v[:3]=='Bus' else 2200 if v[:3] in('Tru','Ric') else 900),('f',900 if v[:3]=='Bus' else 420 if v[:3] in('Bus','Tru','Ric') else 130 if v[:3]=='Mot' else 260)):
        o.data.calc_loop_triangles();nt=len(o.data.loop_triangles)
        if nt>t:
            m=o.modifiers.new('d','DECIMATE');m.ratio=t/nt;bpy.ops.object.modifier_apply(modifier='d');o.data.calc_loop_triangles()
        me=o.data;tr=me.loop_triangles;L=np.array([t.loops[:] for t in tr]).ravel();vi=np.array([l.vertex_index for l in me.loops])[L]
        P=np.array([x.co[:] for x in me.vertices])[vi];uv=np.array([x.uv[:] for x in me.uv_layers[0].data])[L]
        T=P.reshape(-1,3,3);fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-9);N=np.repeat(fn,3,0)
        y=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1)   # Blender z-up -> y-up
        mi=np.repeat([t.material_index for t in tr],3);cen=np.repeat(uv.reshape(-1,3,2).mean(1),3,0);su=cen*.9+uv*.1;C3=np.zeros((len(uv),3))
        for k,(cl,px) in enumerate(mc):
            q=mi==k;C3[q]=cl
            if px is not None and q.any():
                h,w=px.shape[:2];C3[q]=C3[q]*px[(su[q,1]%1*h).astype(int)%h,(su[q,0]%1*w).astype(int)%w]
        #uv=np.stack([uv[:,0]%1.0001,1-uv[:,1]%1.0001],1);uv=np.clip(uv,.004,.996);uv=(uv+[c,r])/[5,4]
        arr[f'{v}_{lod}']=np.concatenate([y(P),y(N),np.clip(C3,0,1)],1).astype('f4');tl.append(len(tr))
    a=arr[v+'_n'];info.append((v,tl,a[:,:3].min(0).round(2).tolist(),a[:,:3].max(0).round(2).tolist()))
np.savez_compressed(O+'/vehicles.npz',**arr)
[print('VEH',*x) for x in info]
