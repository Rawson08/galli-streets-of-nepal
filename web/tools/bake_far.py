"""Medium (_m) and distant (_l) versions of the detailed vehicles: plain-coloured pieces merged into one, then thinned. Needs bpy.
usage: python bake_far.py <repo> <out> <name...>"""
import sys,os,bpy,numpy as np
R,O=sys.argv[1],os.path.abspath(sys.argv[2]);os.makedirs(O,exist_ok=True);TWO={'Pulsar135','TVS_Apache','FZ16','RX100','Vino','Bicycle'}
def small(im,s):   # a fresh plain copy: some source pictures cannot be saved again after resizing
    k=f'{im.name}_{s}'
    if k in bpy.data.images:return bpy.data.images[k]
    w,h=im.size;p=np.empty(w*h*4,'f4');im.pixels.foreach_get(p);p=p.reshape(h,w,4);f=max(1,w//s);g=max(1,h//s);p=p[:h//g*g,:w//f*f].reshape(h//g,g,w//f,f,4).mean((1,3));q=bpy.data.images.new(k,p.shape[1],p.shape[0],alpha=True);q.colorspace_settings.name=im.colorspace_settings.name;q.pixels.foreach_set(p.astype('f4').ravel());q.pack();return q
for n in sys.argv[3:]:
    for tag,tris,tex in(('',22000,1024),('_m',3000 if n in TWO else 4500,256),('_l',650 if n in TWO else 900,128)):
        if not tag and n!='Bicycle' or tag=='_l' and n not in TWO:continue   # few cars, so they stay medium at any distance
        if n=='IndianBus':tris=20000
        bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'{R}/Data/assets_norm/{n}.glb')
        ob=[o for o in bpy.context.scene.objects if o.type=='MESH'];bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in ob];bpy.context.view_layer.objects.active=ob[0]
        if len(ob)>1:bpy.ops.object.join()
        o=bpy.context.view_layer.objects.active;bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM');bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);me=o.data
        # plain materials -> colour per corner on one shared material; textured ones stay
        info=[];names=[m.name if m else '' for m in me.materials]
        for m in me.materials:
            b=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None) if m and m.node_tree else None;c=b.inputs['Base Color'] if b else None;tx=bool(c and c.is_linked);a=b.inputs['Alpha'].default_value if b else 1;tr=b.inputs['Transmission Weight'].default_value if b else 0
            col=list(c.default_value)[:3] if c else [.4]*3
            if tx:   # a picture that never loaded counts as a plain colour
                f=c.links[0].from_node;im=getattr(f,'image',None)
                if f.type=='TEX_IMAGE' and(im is None or im.size[0]==0):tx=False;col=[.3]*3
            if tr>.3 or a<.6:col=[.03,.035,.04];tx=False
            info.append((tx,col,b.inputs['Metallic'].default_value if b else 0))
        for a in list(me.color_attributes):me.color_attributes.remove(a)
        ca=me.color_attributes.new('Color','FLOAT_COLOR','CORNER');mi=np.zeros(len(me.polygons),'i4');me.polygons.foreach_get('material_index',mi);ls=np.zeros(len(me.polygons),'i4');me.polygons.foreach_get('loop_total',ls);lc=np.array([(1,1,1,1) if t else (*c,1) for t,c,_ in info],'f4')[np.repeat(mi,ls)];ca.data.foreach_set('color',lc.ravel())
        pm=bpy.data.materials.new('plain');pm.use_nodes=True;t=pm.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.38;b.inputs['Metallic'].default_value=.25;v=t.nodes.new('ShaderNodeVertexColor');v.layer_name='Color';t.links.new(v.outputs[0],b.inputs['Base Color'])
        for i,(tx,_,_) in enumerate(info):
            if not tx:me.materials[i]=pm
            else:
                for x in me.materials[i].node_tree.nodes:
                    if x.type=='TEX_IMAGE' and x.image and x.image.size[0]>0 and not x.image.name.endswith(f'_{tex}'):x.image=small(x.image,tex)
                if tag=='_l' or tag=='_m':   # colour only
                    q=next(x for x in me.materials[i].node_tree.nodes if x.type=='BSDF_PRINCIPLED')
                    for k in('Normal','Metallic','Roughness'):
                        for l in list(q.inputs[k].links):me.materials[i].node_tree.links.remove(l)
                    for l in list(q.inputs['Emission Color'].links)+list(q.inputs['Alpha'].links):me.materials[i].node_tree.links.remove(l)
                    q.inputs['Emission Strength'].default_value=0;q.inputs['Roughness'].default_value=.45;q.inputs['Metallic'].default_value=.1
        first=next((i for i,q in enumerate(info) if not q[0]),0);me.polygons.foreach_set('material_index',np.array([mi_ if info[mi_][0] else first for mi_ in mi],'i4'));chain={i for i,m in enumerate(names) if 'Chain' in m}
        # chain links and other crumbs: invisible from here, and they stop the thinning
        at=me.attributes.new('gone','INT','FACE');at.data.foreach_set('value',np.isin(mi,list(chain)).astype('i4'));bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.0005);bpy.ops.object.mode_set(mode='OBJECT')
        gone=np.zeros(len(me.polygons),'i4');me.attributes['gone'].data.foreach_get('value',gone);import bmesh;bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[f for f in bm.faces if tag and chain and gone[f.index]],context='FACES') if chain and tag else None;bm.faces.index_update();bm.faces.ensure_lookup_table();seen=set();kill=[];lim={'':0,'_m':0 if n=='IndianBus' else .045,'_l':.25 if n in('IndianBus','Tata2515') else .12}[tag]
        for f in bm.faces:
            if f.index in seen:continue
            st=[f];seen.add(f.index);g=[]
            while st:
                x=st.pop();g.append(x)
                for e in x.edges:
                    for y in e.link_faces:
                        if y.index not in seen:seen.add(y.index);st.append(y)
            P=np.array([v.co[:] for x in g for v in x.verts]);d=np.linalg.norm(P.max(0)-P.min(0))
            if d<lim or(n=='Bicycle' and d<.04 and len(g)>60):kill+=g
        bmesh.ops.delete(bm,geom=kill,context='FACES');bm.to_mesh(me);bm.free();me.calc_loop_triangles();k=len(me.loop_triangles)
        for _ in range(3):
            me.calc_loop_triangles();c=len(me.loop_triangles)
            if c<=tris*1.1:break
            m=o.modifiers.new('d','DECIMATE');m.ratio=tris/c;m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d');me=o.data
        me.calc_loop_triangles();bpy.ops.export_scene.gltf(filepath=f'{O}/{n}{tag}.glb',export_format='GLB',export_yup=True,export_image_format='WEBP',export_image_quality=78,export_vertex_color='ACTIVE');print('FAR',n+tag,k,'->',len(me.loop_triangles),'materials',len({i.material_index for i in me.polygons}),os.path.getsize(f'{O}/{n}{tag}.glb')>>10,'KB')
