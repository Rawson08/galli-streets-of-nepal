"""Write the evaluated triangle corners directly, with one mesh per animation pivot."""
from car import *
def save_glb(objects,filename,level):
    doc={'asset':{'version':'2.0','generator':'Galli Tallboy / Blender'},'scene':0,'scenes':[{'nodes':[]}],
         'nodes':[],'meshes':[],'materials':[],'accessors':[],'bufferViews':[]}
    binary=bytearray()
    def append(name,obj):
        i=len(doc[name]);doc[name].append(obj);return i
    def accessor(data,indices=False):
        data=np.asarray(data,dtype='<u2' if indices else '<f4')
        assert np.isfinite(data).all()
        bufferView=append('bufferViews',dict(buffer=0,byteOffset=len(binary),byteLength=data.nbytes,target=34963 if indices else 34962))
        binary.extend(data.tobytes());binary.extend(bytes(-len(binary)%4))
        desc=dict(bufferView=bufferView,componentType=5123 if indices else 5126,type='SCALAR' if indices else 'VEC3',count=len(data))
        if not indices:desc.update(min=data.min(axis=0).tolist(),max=data.max(axis=0).tolist())
        return append('accessors',desc)
    def vec(v):return (v.x,v.z,-v.y)
    for name,(rgb,m,r) in palette.items():
        transparent=name in [L,G] and level<2
        mat=dict(name=name,pbrMetallicRoughness=dict(baseColorFactor=[*rgb,(.128 if name==L else .465) if transparent else 1],metallicFactor=m,roughnessFactor=r))
        if transparent:mat.update(alphaMode='BLEND',doubleSided=True)
        if name==D:mat['emissiveFactor']=[.0544,.00032,.00032]
        if name in (P,W,D,G):
            mat['extensions']={'KHR_materials_clearcoat':dict(clearcoatFactor=.48,clearcoatRoughnessFactor=.13)}
            doc['extensionsUsed']=['KHR_materials_clearcoat']
        append('materials',mat)
    for o in objects:
        mesh=o.data
        primitives=[]
        lookup=defaultdict(dict);indices=defaultdict(list)
        normals=[vec(n.vector) for n in mesh.corner_normals];points=[vec(v.co) for v in mesh.vertices]
        for tri in mesh.loop_triangles:
            if tri.area<1e-11:continue
            j=tri.material_index;table=lookup[j]
            for vi,li in zip(tri.vertices,tri.loops):
                normal=normals[li]
                if sum(k*k for k in normal)<.98 or mesh.corner_normals[li].vector.dot(tri.normal)<0:normal=vec(tri.normal)
                key=(points[vi],normal)
                indices[j].append(table.setdefault(key,len(table)))
        for j,table in lookup.items():
            assert len(table)<65536
            pts,norm=zip(*table)
            primitives.append(dict(material=j,attributes=dict(POSITION=accessor(pts),NORMAL=accessor(norm)),indices=accessor(indices[j],True)))
        meshid=append('meshes',dict(name=o.name,primitives=primitives))
        node=dict(name=o.name,mesh=meshid,translation=vec(o.location))
        if o.name.startswith('wheel'):node['extras']=dict(localSpinAxis=[0,0,1])
        if o.name=='steering_wheel':node['extras']=dict(localSpinAxis=vec(unit(-X+.39*Z)))
        doc['scenes'][0]['nodes'].append(append('nodes',node))
    doc['buffers']=[dict(byteLength=len(binary))]
    js=json.dumps(doc,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(filename,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(binary),len(js),b'JSON'))
        f.write(js);f.write(struct.pack('<I4s',len(binary),b'BIN\0'));f.write(binary)
def check(file):
    data=open(file,'rb').read()
    magic,version,size,n=struct.unpack_from('<4sIII',data);assert magic==b'glTF' and size==len(data) and version==2
    doc=json.loads(data[20:20+n]);base=n+28
    def read(j):
        a=doc['accessors'][j];v=doc['bufferViews'][a['bufferView']]
        return np.frombuffer(data,'<f4' if a['componentType']==5126 else '<u2',offset=base+v['byteOffset'],count=a['count']*(3 if a['type']=='VEC3' else 1)).reshape(-1,3)
    arrays=[];count=0
    for node in doc['nodes']:
        name=node['name'];trans=np.array(node['translation']);local=[]
        for prim in doc['meshes'][node['mesh']]['primitives']:
            p=read(prim['attributes']['POSITION']);normal=read(prim['attributes']['NORMAL']);tris=read(prim['indices'])
            assert np.max(abs(np.linalg.norm(normal,axis=1)-1))<.001
            assert tris.max()<len(p)
            count+=len(tris)
            local.append(p+trans)
        x=np.vstack(local);arrays.append(x)
        if name in ['wheel_fr','body','glass']:print(name,len(x),x.min(axis=0).round(5),x.max(axis=0).round(5))
        if name=='body':print('width excluding mirrors',np.ptp(x[x[:,1]<.91,2]))
    x=np.vstack(arrays)
    print(file,len(data),count,x.min(axis=0).round(6),x.max(axis=0).round(6),'span',np.ptp(x,axis=0).round(6),flush=True)
    return count
if __name__=='__main__':
    for n,name in enumerate(['high','mid','far']):
        obs=build(n)
        file='model_'+name+'.glb'
        save_glb(obs,file,n)
        count=check(file)
        if count>[40000,9000,1800][n]:print('OVER BUDGET',name,flush=True)




