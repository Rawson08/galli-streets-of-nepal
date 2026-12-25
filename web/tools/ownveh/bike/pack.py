"""Self-contained binary glTF 2.0 packing from Blender split loop normals."""
import numpy as np,struct,json
from collections import defaultdict
from mathutils import Vector as V
def cv(p):return (p[0],p[2],-p[1])
def export(parts,pivot,parent,mats,emit,key):
    names=list(pivot)
    materials=[]
    for name,mat in mats.items():
        rgb=list(mat.diffuse_color)
        m={'name':name,'pbrMetallicRoughness':{'baseColorFactor':rgb,'metallicFactor':mat.metallic,'roughnessFactor':mat.roughness}}
        if name in emit:m['emissiveFactor']=[a*emit[name] for a in rgb[:3]]
        materials.append(m)
    nodes=[];meshes=[];views=[];acs=[];data=bytearray()
    doc={'asset':{'version':'2.0','generator':'Himal procedural motorcycle'},'scene':0,'scenes':[{'nodes':[names.index(k) for k in names if k not in parent]}],'nodes':nodes,'meshes':meshes,'materials':materials,'accessors':acs,'bufferViews':views}
    def add(arr,index=False,pos=False):
        raw=np.asarray(arr,dtype='<u2' if index else '<f4')
        if index:assert max(arr)<65535
        view={'buffer':0,'byteOffset':len(data),'byteLength':raw.nbytes,'target':34963 if index else 34962}
        acc={'bufferView':len(views),'componentType':5123 if index else 5126,'count':len(arr),'type':'SCALAR' if index else 'VEC3'}
        if pos:acc.update(min=raw.min(0).tolist(),max=raw.max(0).tolist())
        views.append(view);acs.append(acc);data.extend(raw.tobytes());data.extend(bytes(-len(data)%4))
        return len(acs)-1
    for i,name in enumerate(names):
        offset=V(pivot[name]);rel=offset-V(pivot[parent[name]]) if name in parent else offset
        entry={'name':name,'mesh':i,'translation':cv(rel)}
        children=[names.index(k) for k in parent if parent[k]==name]
        if children:entry['children']=children
        nodes.append(entry);prims=[]
        meshes.append({'name':name,'primitives':prims})
        sets=defaultdict(list)
        for ob in parts[name]:sets[ob.data.materials[0].name].append(ob)
        for material,objects in sets.items():
            points=[];normals=[];indices=[]
            for ob in objects:
                me=ob.data;me.calc_loop_triangles();cn=me.corner_normals
                used={}
                if min(v.co.z for v in me.vertices)<-.001:print('LOW',ob.name,min(v.co.z for v in me.vertices))
                for tri in me.loop_triangles:
                    for l,v in zip(tri.loops,tri.vertices):
                        normal=cn[l].vector
                        if normal.dot(tri.normal)<.05:normal=tri.normal
                        tag=(v,*normal)
                        if tag not in used:
                            used[tag]=len(points)
                            points.append(cv(me.vertices[v].co-offset));normals.append(cv(normal))
                        indices.append(used[tag])
            prims.append({'attributes':{'POSITION':add(points,pos=True),'NORMAL':add(normals)},'indices':add(indices,True),'material':list(mats).index(material)})
    doc['buffers']=[{'byteLength':len(data)}]
    raw=json.dumps(doc,separators=(',',':')).encode()
    raw+=b' '*(-len(raw)%4)
    with open('model_'+key+'.glb','wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(raw)+len(data),len(raw),b'JSON')+raw+struct.pack('<I4s',len(data),b'BIN\0')+data)

