"""Detailed assets: 3D facade parts, trees, bicycle with moving parts, sky light. Needs bpy.
usage: python bake_hq.py <repo> <out> <hdr> parts|trees|bicycle|sky"""
import sys,os,json,bpy,bmesh,math,random,numpy as np
from mathutils import Vector
R,O,HDR,WHAT=sys.argv[1:5];O=os.path.abspath(O);os.makedirs(O,exist_ok=True);reset=lambda:bpy.ops.wm.read_factory_settings(use_empty=True);ld=lambda f:bpy.ops.import_scene.gltf(filepath=f)
def out(f,**k):bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',export_yup=True,export_image_format='WEBP',export_image_quality=80,**k)
def join():
    ob=[o for o in bpy.context.scene.objects if o.type=='MESH'];bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in ob];bpy.context.view_layer.objects.active=ob[0]
    if len(ob)>1:bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active;bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM');bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);return o
if WHAT=='parts':
    P=json.load(open(R+'/Data/parts/index.json'));C={'Glass':((.022,.032,.04),.06,0),'Frame':((.62,.61,.57),.45,0),'Bars':(( .035,.07,.06),.4,.2),'Trim':((.55,.53,.48),.8,0),'ShutterSlat':((.36,.38,.39),.38,.6),'ShutterHood':((.2,.21,.22),.45,.4),'Metal':((.25,.26,.27),.35,.8),'Wood':((.16,.075,.032),.55,0),'Plaster':((.5,.48,.43),.9,0),'Concrete':((.36,.35,.33),.95,0),'Plastic':((.018,.018,.02),.4,0),'Plastic_Blue':((.02,.12,.36),.35,0),'Plastic_White':((.7,.7,.68),.4,0),'Rebar':((.17,.075,.04),.8,.4),'Cord':((.5,.5,.5),.8,0)}
    arr={}
    for n in ['window16','window_timber','door_steel','door_wood','shutter30','shutter27','shopglass','rail','gate','stairhead','solar','dish','clothes_line','tank','tank_blue','tank_white','tank_stand','roof_canopy']:
        reset();f=(P[n]['lod1'] if n=='window_timber' and P[n]['lod1'] else P[n]['glb']).replace('\\','/');ld(f);o=join();me=o.data;me.calc_loop_triangles()
        if len(me.loop_triangles)>1500:m=o.modifiers.new('d','DECIMATE');m.ratio=1300/len(me.loop_triangles);bpy.ops.object.modifier_apply(modifier='d');me=o.data;me.calc_loop_triangles()
        nr=np.array([c.vector[:] for c in me.corner_normals]);V=np.array([v.co[:] for v in me.vertices]);rows=[]
        for t in me.loop_triangles:
            c,r,m=C.get(me.materials[t.material_index].name.split('.')[0],((.4,.4,.4),.8,0))
            if n in('solar','roof_canopy','dish','clothes_line') and me.materials[t.material_index].name.startswith('Frame'):c=(.1,.1,.11)
            for l,v in zip(t.loops,t.vertices):p=V[v];q=nr[l];rows.append([p[0],p[2],-p[1],q[0],q[2],-q[1],*c,r,m])
        arr[n]=np.array(rows,'f4');print('PART',n,len(rows)//3)
    np.savez_compressed(O+'/parts_hq.npz',**arr)
if WHAT=='trees':
    for n in('MangoTree','BodhiTree'):
        for tag,keep,scale in(('',.30,1.65),('_m',.045,3.6)):
            if n=='BodhiTree' and not tag:keep,scale=.55,2.3
            reset();ld(f'{R}/Data/assets_norm/{n}.glb');o=join();me=o.data;bm=bmesh.new();bm.from_mesh(me);seen=set();isl=[];bm.faces.ensure_lookup_table()
            for f in bm.faces:
                if f.index in seen:continue
                st=[f];seen.add(f.index);g=[]
                while st:
                    x=st.pop();g.append(x)
                    for e in x.edges:
                        for y in e.link_faces:
                            if y.index not in seen:seen.add(y.index);st.append(y)
                isl.append(g)
            leaf=[g for g in isl if len(g)<40];random.seed(4);print('TREE',n,'islands',len(isl),'leaf',len(leaf),'big',[len(g) for g in isl if len(g)>=40][:6],[m.name for m in me.materials])
            kill=[]
            for g in leaf:
                if random.random()>keep:kill+=g
                else:
                    vs={v for f in g for v in f.verts};c=sum((v.co for v in vs),Vector())/len(vs)
                    for v in vs:v.co=c+(v.co-c)*scale
            bmesh.ops.delete(bm,geom=kill,context='FACES');bm.to_mesh(me);bm.free()
            big=sum(len(g) for g in isl if len(g)>=40)
            me.calc_loop_triangles();print('  tris',len(me.loop_triangles))
            for m in me.materials:
                if m.node_tree:
                    for x in m.node_tree.nodes:
                        if x.type=='TEX_IMAGE' and x.image and x.image.size[0]>512:x.image.scale(512,512)
            out(f'{O}/{n}{tag}.glb')
if WHAT=='bicycle':
    reset();ld(R+'/Data/assets_norm/Bicycle.glb');o=join();bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.0002);bpy.ops.mesh.separate(type='LOOSE');bpy.ops.object.mode_set(mode='OBJECT')
    AX={'wheel_r':(-.551,.324),'wheel_f':(.551,.331)};BB=(-.0855,.289);G={k:[] for k in('frame','steer','wheel_f','wheel_r','crank','pedal_L','pedal_R')}
    for x in list(bpy.context.scene.objects):
        if x.type!='MESH':continue
        v=np.array([p.co[:] for p in x.data.vertices]);mt=x.data.materials[x.data.polygons[0].material_index].name;lo,hi=v.min(0),v.max(0);r=lambda c:np.hypot(v[:,0]-c[0],v[:,2]-c[1]).max();k='frame';ay=np.abs(v[:,1])
        if 'Chain' in mt:k='frame'
        elif r(AX['wheel_r'])<.332 and ay.max()<.05 and 'Body' not in mt:k='wheel_r'
        elif r(AX['wheel_f'])<.332 and ay.max()<.05 and 'Body' not in mt:k='wheel_f'
        elif 'Body' not in mt and r(BB)<.30 and ay.min()>.07 and hi[2]<.5:k='pedal_R' if v[:,1].mean()<0 else 'pedal_L'
        elif r(BB)<.24 and 'Body' not in mt and hi[2]<.52 and lo[0]>-.32:k='crank'
        elif lo[0]>.30 or (lo[0]>.1 and lo[2]>.80):k='steer'
        G[k].append(x)
    H=Vector((.36,0,.80));piv={'frame':(0,0,0),'steer':H,'wheel_r':(AX['wheel_r'][0],0,AX['wheel_r'][1]),'wheel_f':(AX['wheel_f'][0],0,AX['wheel_f'][1]),'crank':(BB[0],0,BB[1])}
    for k,ob in G.items():
        if not ob:print('EMPTY',k);continue
        bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in ob];bpy.context.view_layer.objects.active=ob[0]
        if len(ob)>1:bpy.ops.object.join()
        o=bpy.context.view_layer.objects.active;o.name=k;v=np.array([p.co[:] for p in o.data.vertices]);print('BIKE',k,len(ob),len(o.data.polygons),v.min(0).round(2).tolist(),v.max(0).round(2).tolist())
        p=Vector(piv.get(k,((v[:,0].min()+v[:,0].max())/2,(v[:,1].min()+v[:,1].max())/2,(v[:,2].min()+v[:,2].max())/2)));o.data.transform(__import__('mathutils').Matrix.Translation(-p));o.location=p
        if k=='frame':
            m=o.modifiers.new('d','DECIMATE');m.ratio=.35;bpy.ops.object.modifier_apply(modifier='d')
        for f in o.data.polygons:f.use_smooth=True
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.shade_auto_smooth(angle=.7) if hasattr(bpy.ops.object,'shade_auto_smooth') else None
    out(O+'/bicycle_hq.glb',export_apply=True)
if WHAT=='sky':
    im=bpy.data.images.load(HDR);w,h=im.size;px=np.array(im.pixels[:],np.float32).reshape(h,w,4)[...,:3];lum=px.sum(2);j,i=np.unravel_index(lum.argmax(),lum.shape);el=(j/h-.5)*math.pi;az=(i/w)*2*math.pi;print('SUN elevation',math.degrees(el),'u',i/w,'max',lum.max())
    json.dump({'u':i/w,'el':el},open(O+'/sun.json','w'));K=w//512;q=np.minimum(px,30)[:h//K*K,:512*K].reshape(h//K,K,512,K,3).mean((1,3))[::-1];q=np.minimum(q,14);g=q@np.array([.3,.55,.15]);q=q*.62+g[...,None]*.38*np.array([1.04,1,.95]);q[len(q)//2+2:]=np.array([.42,.375,.31])   # light bounced up from sunlit ground
    m=q.max(2);e=np.ceil(np.log2(np.maximum(m,1e-9)));rg=np.concatenate([np.clip(q/2.0**e[...,None]*256,0,255),(e+128)[...,None]],2).astype('u1');open(O+'/sky.hdr','wb').write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X 512\n'%len(q)+rg.tobytes())
if WHAT=='impostor':
    for n in('MangoTree','BodhiTree'):
        reset();ld(f'{O}/{n}.glb' if n=='BodhiTree' else f'{R}/Data/assets_norm/{n}.glb');s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=1.1
        P=[o.matrix_world@Vector(c) for o in s.objects if o.type=='MESH' for c in o.bound_box];lo=Vector(map(min,zip(*P)));hi=Vector(map(max,zip(*P)));H=hi.z-lo.z;Wd=max(hi.x-lo.x,hi.y-lo.y);Z=max(H,Wd)
        sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));sun.data.energy=2;sun.rotation_euler=(.7,.2,.4);s.collection.objects.link(sun)
        c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));c.data.type='ORTHO';c.data.ortho_scale=Z;s.collection.objects.link(c);s.camera=c;s.render.resolution_x=s.render.resolution_y=512;s.render.engine='CYCLES';s.cycles.samples=24;s.render.film_transparent=True;s.view_settings.view_transform='Standard'
        for i,(d,r) in enumerate((((0,-60),0),((60,0),math.pi/2))):c.location=((lo.x+hi.x)/2+d[0],(lo.y+hi.y)/2+d[1],lo.z+Z/2);c.rotation_euler=(math.pi/2,0,r);s.render.filepath=f'{O}/imp_{n}_{i}.png';bpy.ops.render.render(write_still=True)
        print('IMP',n,round(Z,2),round(H,2))
