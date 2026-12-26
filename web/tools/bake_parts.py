"""Small things for the workshop: rims, dashboard things, pendant, garlands. All dimensions are mm.
Run with a python that has bpy: python -I tools/bake_parts.py <folder>  ; then node tools/bake_parts.mjs <folder>/out public/data/d/Parts.glb packs them."""
import bpy
import json,sys
import struct
from math import cos, sin, pi, tau
from pathlib import Path
from mathutils import Vector

ROOT = Path(sys.argv[-1]).resolve()
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0

# From +X, screen right is +Y. The exporter maps (X,Y,Z) to (X,Z,-Y).
X, Y, Z = map(Vector, ((1,0,0), (0,1,0), (0,0,1)))
ink, dark, teal, mint = '172832', '304751', '16777a', '66c4b4'
steel, silver, white = '758997', 'c5d5dc', 'fff9e8'
bronze, gold, light = '975220', 'd99a39', 'ffda77'
red, wine, blue, green = 'db173b', '8e1932', '143f91', '238157'
orange, yellow = 'ff720a', 'ffbf13'
metal = {steel, silver, bronze, gold, light}

def linear(hexcode):
    def channel(i):
        v = int(hexcode[i:i+2], 16) / 255
        return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4
    return tuple(channel(i) for i in (0,2,4)) + (1.,)

def circle(center, a, b, radius, n, phase=0):
    return [Vector(center) + radius*(a*cos(t)+b*sin(t))
            for t in (phase+tau*i/n for i in range(n))]

class Mesh:
    def __init__(self, name, pivot=None):
        self.name, self.pivot = name, pivot
        self.points, self.faces, self.colors = [], [], []

    def row(self, coords):
        start = len(self.points)
        self.points.extend(Vector(p) for p in coords)
        return list(range(start,len(self.points)))

    def face(self, indices, color):
        self.faces.append(list(indices))
        self.colors.append(color)

    def join(self, a, b, color):
        assert len(a) == len(b)
        for i in range(len(a)):
            self.face([a[i-1], a[i], b[i], b[i-1]], color)

    def loft(self, rows, colors, loop=False):
        rows = [self.row(r) for r in rows]
        if isinstance(colors,str):
            colors = [colors]*len(rows)
        for i in range(len(rows)-1):
            self.join(rows[i],rows[i+1],colors[i])
        if loop:
            self.join(rows[-1],rows[0],colors[-1])
        else:
            self.face(rows[0],colors[0])
            self.face(rows[-1],colors[-1])

    def turn(self, center, axis, profile, n, colors, loop=False, phase=0):
        axis = Vector(axis).normalized()
        a = Y if abs(axis.y)<.001 else axis.cross(Z if abs(axis.z)<.9 else X).normalized()
        b = axis.cross(a)
        self.loft([circle(Vector(center)+axis*d,a,b,r,n,phase)
                   for d,r in profile],colors,loop)

    def rod(self, p, q, r, color, n=4, end=None):
        v = Vector(q)-Vector(p)
        self.turn(p,v,[(0,r),(v.length,end if end is not None else r)],n,color,phase=pi/n)

    def plate(self, poly, back, front, color, bevel=0, edge=None):
        # Bevel the front perimeter by an inset proportional to the outline.
        def layer(x,k):
            u = sum(p[0] for p in poly)/len(poly)
            v = sum(p[1] for p in poly)/len(poly)
            return [(x,u+(y-u)*k,v+(z-v)*k) for y,z in poly]
        rows = [layer(back,1),layer(front-bevel,1)]
        if bevel:
            rows.append(layer(front,.93))
        self.loft(rows,[edge or color,color,color])

    def flower(self, center, r, petals, color, phase=0, flat=.42):
        """a marigold: flat, with three rows of ruffled petals, X = where it looks"""
        c = Vector(center)
        n = petals*2
        deep,edge = ('d94e04','ff9a2b') if color==orange else ('e08a06','ffe052')
        def ring(rad,x,wave,turn):
            pts = []
            for i in range(n):
                t = phase+turn+i*pi/petals
                out = i%2==0
                k = rad*(1 if out else .80)
                pts.append(c+Y*(k*cos(t))+Z*(k*sin(t))+X*(x+(wave if out else -wave)))
            return self.row(pts)
        o = ring(r,0,-r*.10,0)
        m = ring(r*.70,r*flat*.62,-r*.09,pi/petals)
        q = self.row(circle(c+X*r*flat,Y,Z,r*.34,petals,phase))
        back,mid = self.row([c-X*r*.24,c+X*r*flat*.86])
        for i in range(n):
            self.face([back,o[i-1],o[i]],color)
            self.face([o[i-1],o[i],m[i-1]],edge if i%2 else color)
            self.face([o[i],m[i-1],m[i]],deep)
        for i in range(petals):
            self.face([m[2*i-1],m[2*i],q[i]],color)
            self.face([m[2*i],m[(2*i+1)%n],q[i]],edge)
            self.face([m[(2*i+1)%n],q[i],q[(i+1)%petals]],deep)
            self.face([mid,q[i],q[(i+1)%petals]],color if i%2 else deep)

    def orient(self):
        # Each disconnected shell has its own winding and signed volume.
        edges = {}
        for i,f in enumerate(self.faces):
            for a,b in zip(f,f[1:]+f[:1]):
                edges.setdefault(tuple(sorted((a,b))),[]).append((i,a<b))
        adj = [[] for f in self.faces]
        for pair in edges.values():
            if len(pair)!=2:
                raise ValueError((self.name,'open or nonmanifold edge',pair))
            (i,a),(j,b) = pair
            adj[i].append((j,a==b))
            adj[j].append((i,a==b))
        flip = {}
        for i in range(len(adj)):
            if i in flip:
                continue
            group = [i]
            flip[i] = False
            for j in group:
                for k,same in adj[j]:
                    rev = flip[j]^same
                    if k in flip:
                        assert flip[k]==rev
                    else:
                        flip[k]=rev
                        group.append(k)
            volume = 0
            origin = self.points[self.faces[i][0]]
            for j in group:
                if flip[j]:
                    self.faces[j].reverse()
                pts = [self.points[k]-origin for k in self.faces[j]]
                volume += sum(pts[0].dot(a.cross(b)) for a,b in zip(pts[1:],pts[2:]))
            assert abs(volume)>1e-6, self.name
            if volume<0:
                for j in group:
                    self.faces[j].reverse()

    def build(self, offset):
        self.orient()
        pivot = Vector(self.pivot)+offset if self.pivot is not None else Vector((0,0,0))
        data = bpy.data.meshes.new(self.name)
        data.from_pydata([(p+offset-pivot)*.001 for p in self.points],[],self.faces)
        data.update()
        if data.validate(verbose=True):
            raise ValueError(self.name+' invalid mesh')
        uv = data.uv_layers.new(name='UVMap') if self.name=='photo' else None
        data.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='CORNER')
        data.color_attributes.active_color_index = 0
        col = data.color_attributes['Col']
        if uv is not None:
            uv = data.uv_layers['UVMap']
        normals = {}
        for f,c in zip(data.polygons,self.colors):
            f.use_smooth = True
            for key in f.edge_keys:
                normals.setdefault(key,[]).append(f.normal.copy())
            for l in f.loop_indices:
                col.data[l].color = linear(c)
                if uv:
                    x,y,z = self.points[data.loops[l].vertex_index]
                    uv.data[l].uv = ((y+59)/118,(z-11)/78)
        for e in data.edges:
            a,b = normals[e.key]
            e.use_edge_sharp = a.dot(b)<cos(pi*.295)
        data.update()
        data.calc_loop_triangles()
        if any(t.area<1e-13 for t in data.loop_triangles):
            raise ValueError(self.name+' degenerate triangle')
        ob = bpy.data.objects.new(self.name,data)
        scene.collection.objects.link(ob)
        ob.location = pivot*.001
        return ob

models, sizes = {}, {}
def finish(name, limit, parts, expected):
    points = [p for part in parts for p in part.points]
    low, high = [Vector([fn(p[i] for p in points) for i in range(3)]) for fn in (min,max)]
    offset = -(low+high)*.5
    offset.z = -low.z
    dims = [(high-low)[i] for i in (0,2,1)]
    for actual,wanted in zip(dims,expected):
        if wanted and abs(actual-wanted)>2:
            raise ValueError((name,dims,expected))
    objects = [part.build(offset) for part in parts]
    models[name] = objects
    count = sum(len(o.data.loop_triangles) for o in objects)
    if count>limit:
        raise ValueError((name,count,limit))
    sizes[name] = dict(size_m=[round(d*.001,7) for d in dims], triangles=count)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.context.view_layer.update()
    options = dict(export_vertex_color='ACTIVE', export_all_vertex_colors=False,
                   export_active_vertex_color_when_no_material=True, export_colors=True)
    props = bpy.ops.export_scene.gltf.get_rna_type().properties
    result = bpy.ops.export_scene.gltf(filepath=str(OUT/(name+'.glb')),export_format='GLB',
        use_selection=True, export_yup=True, export_materials='NONE', export_normals=True,
        export_texcoords=True, export_animations=False, export_cameras=False, export_lights=False,
        **{k:v for k,v in options.items() if k in props})
    if 'FINISHED' not in result:
        raise RuntimeError(name)
    with (OUT/(name+'.glb')).open('rb') as stream:
        stream.seek(12)
        length, kind = struct.unpack('<I4s',stream.read(8))
        assert kind==b'JSON'
        doc = json.loads(stream.read(length))
    exported = 0
    for obj in objects:
        node = next(n for n in doc['nodes'] if n.get('name')==obj.name)
        for primitive in doc['meshes'][node['mesh']]['primitives']:
            attrs = primitive['attributes']
            assert 'COLOR_0' in attrs and 'NORMAL' in attrs
            if obj.name=='photo':
                assert 'TEXCOORD_0' in attrs
            exported += doc['accessors'][primitive['indices']]['count']//3
        if obj.name=='spikes':
            obj.name = name+'_spikes'
    assert exported==count and not doc.get('textures')
    print(name,sizes[name])

def fan():
    m = Mesh('fan')
    c = Vector((0,0,101))
    m.turn((0,0,0),Z,[(0,34),(6,34),(10,29)],10,[ink,teal,mint])
    m.rod((-10,0,8),(-10,0,100),9,teal,6,7)
    m.turn(c,X,[(-31,13),(-27,18),(-6,18)],8,[mint,teal,teal])
    m.turn(c,X,[(-8,56),(-8,59),(13,59),(14,56)],16,[steel,teal,mint,dark],True)
    m.turn(c,X,[(16,32),(18,34),(16,35)],12,silver,True)
    for i in range(10):
        v = Y*cos(tau*i/10)+Z*sin(tau*i/10)
        m.rod(c+X*19+v*9,c+X*13+v*58,1.1,silver)
    m.turn(c,X,[(17,11),(21,11),(23,8)],8,[teal,mint,teal])
    m.rod(c-X*7,c+X*18,3,steel)
    b = Mesh('blades',c)
    b.turn(c,X,[(-6,10),(7,10)],8,gold)
    for i in range(5):
        v = Y*cos(tau*i/5)+Z*sin(tau*i/5)
        w = X.cross(v)
        shape = [(7,-4),(30,-11),(47,-6),(52,6),(44,17),(8,4)]
        b.plate([((v*r+w*t).y,101+(v*r+w*t).z) for r,t in shape],-2,3,mint,1,teal)
    finish('fan',700,[m,b],(None,160,None))

def frame():
    m = Mesh('frame')
    rows = []
    for x,w,h in [(-5,68,48),(-3,70,50),(4,70,50),(7,67,47),(7,61,41),(4,58,38)]:
        rows.append([(x,w*a,50+h*b) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    m.loft(rows,['60311e','874326','bd7440','9c522d',gold,'47261a'],True)
    m.loft([[(x,y,z) for x,z in [(-4,62),(-40,0),(-34,0),(-4,52)]] for y in (-12,12)],'623521')
    p = Mesh('photo')
    p.plate([(-59,11),(59,11),(59,89),(-59,89)],-2,3.8,'f5e5c4')
    finish('frame',80,[m,p],(None,100,140))

def vase():
    m = Mesh('vase')
    m.turn((0,0,0),Z,[(0,24),(5,26),(10,19),(34,33),(51,30),(65,15),
                      (77,14),(81,20),(85,19),(85,12),(79,11)],12,
           [bronze,light,gold,gold,light,bronze,gold,light,gold,bronze,'51321a'])
    for i,(x,y,z,r) in enumerate([(-6,0,132,18),(-2,-33,118,17),(-2,33,117,17),
                                   (14,-15,103,16),(13,16,101,16)]):
        m.rod((0,y*.16,79),(x,y,z),2,green,3)
        m.flower((x,y,z),r,9,orange if i%2 else yellow,pi/2,.7)
    for i in (-1,1):
        for y,z in [(47,91),(30,74),(21,131)]:
            a,b,c,d,e,f = m.row([(0,i*6,86),(0,i*y,z),(0,i*(y/2+6),z/2+51),
                                  (0,i*(y/2+6),z/2+38),(5,i*(y/2+6),z/2+45),(-4,i*(y/2+6),z/2+45)])
            for side in (e,f):
                for j,k in [(a,c),(c,b),(b,d),(d,a)]:
                    m.face([side,j,k],green if j in (a,c) else '55a33c')
    finish('vase',1100,[m],(None,150,None))

def flag():
    m = Mesh('flag')
    m.turn((0,0,0),Z,[(0,23),(5,23),(11,10)],4,[bronze,gold,light])
    m.rod((0,0,9),(0,0,160),2.7,gold,4)
    m.plate([(0,158),(78,105),(36,105),(80,54),(0,54)],-1,1,blue)
    m.plate([(4,150),(65,109),(27,109),(71,58),(4,58)],.9,1.5,red)
    # moon: crescent with its rays between the horns; sun: twelve rays
    m.plate([(9,129),(12,122),(17,118),(22,117),(27,118),(32,122),(35,129),(30,124),(22,122),(14,124)],1.4,2,white)
    m.plate([(22+r*cos(i*pi/8),122+r*sin(i*pi/8)) for i in range(9) for r in [8.5 if i%2==0 else 5]],1.45,2.1,white)
    m.plate([(24+r*cos(i*pi/12),80+r*sin(i*pi/12))
             for i in range(24) for r in [14 if i%2==0 else 8.5]],1.4,2,white)
    finish('flag',260,[m],(None,160,None))

def cord(m, points, radius, color):
    m.loft([circle(p,X,Z,radius,3) for p in points],color)

def garland():
    m = Mesh('garland')
    # The 180 mm hanging depth includes the blooms at both extremes.
    r = 30
    half = 950-r
    sag = 180-r*(1+sin(4*pi/9))
    def pos(t):
        return (0,half*t,r+sag*t*t)
    cord(m,[pos(i/17) for i in range(-17,18)],3,bronze)
    for i in range(-17,18):
        m.flower(pos(i/17),r,8,orange if (i+17)%4<2 else yellow,
                 pi/2 if i==0 else (pi if i>0 else 0))
    finish('garland',3400,[m],(None,180,1900))

def prayer():
    m = Mesh('prayer')
    def h(y):
        return 117+91*(y/950)**2
    cord(m,[(0,y,h(y)) for y in [950*i/4 for i in range(-4,5)]],3,'ecd49b')
    for i in range(20):
        y = (i-9.5)*95
        a,b = y-42,y+42
        poly = [(a,h(a)),(b,h(b)),(b-3,h(b)-115),(a+3,h(a)-115)]
        m.loft([[(x+(j>1)*(5+8*sin(i*2)),u,v) for j,(u,v) in enumerate(poly)]
                for x in (-1,1)], [blue,white,red,green,yellow][i%5])
    finish('prayer',300,[m],(None,None,1900))

def pendant():
    m = Mesh('pendant')
    for s in (-1,1):
        m.rod((0,0,119),(0,s*22,47),1.45,red,5)
        d = Vector((0,s*.8,-.6))
        n = Vector((0,s*.6,.8))
        c = Vector((s*2.4,14*s,51))
        def at(a,b):
            return c+d*a+n*b
        outline = [(0,3),(-24,4),(-42,12),(-52,14),(-65,9),(-52,3),
                   (-37,-2),(-22,-6),(0,-3)]
        m.plate([(at(a,b).y,at(a,b).z) for a,b in outline],c.x-2,c.x+2,silver,1,steel)
        m.turn(c,d,[(0,4),(6,5),(18,4),(22,7),(24,6)],6,[bronze,'592e23','713523',gold,light])
        m.rod(at(-1,0),at(2,0),7,gold,6)
    m.rod((0,0,116),(0,0,120),2.5,red,5)
    m.rod((0,0,52),(0,0,23),2,red,5)
    m.turn((0,0,0),Z,[(0,9),(3,9),(18,3),(20,5),(24,4)],8,[wine,red,light,gold,gold])
    finish('pendant',400,[m],(None,120,None))

def cloth():
    m = Mesh('cloth')
    sections = []
    for i in range(16):
        y = -850+i*1700/15
        h = 12+6*cos(i*2.3)+3*sin(i*.7)
        sections.append(m.row([(-175,y,h-4),(132,y,h-4),(132,y,h),(-175,y,h)]))
    for a,b in zip(sections,sections[1:]):
        for j in range(4):
            m.face([a[j-1],a[j],b[j],b[j-1]],['5a121c',wine,gold,'94182a'][j])
    for row in (sections[0],sections[-1]):
        m.face(row,wine)
    # the fringe: many thin threads that hang down over the edge, each a little different
    for i in range(110):
        y = -842+i*1684/109
        k = min(14,int((y+850)/1700*15)); f = (y+850)/1700*15-k
        z = m.points[sections[k][2]].z*(1-f)+m.points[sections[k+1][2]].z*f
        drop = 46+6*sin(i*2.7); lean = 2.5*sin(i*1.9)
        a,b,c,d = m.row([(131,y-3.4,z),(131,y+3.4,z),(139+2*sin(i),y+lean,z-drop),(137,y,z-drop*.45)])
        m.face([a,b,d],gold); m.face([a,d,c],gold if i%3 else light); m.face([d,b,c],light if i%2 else gold); m.face([a,c,b],gold)
    finish('cloth',620,[m],(None,None,1700))

def perforated(m):
    # Share sector boundaries. Each octagon is a tunnel through the plate.
    rims = []
    for x in (-60,13):
        inner,outer = [m.row(circle(X*x,Y,Z,r,20)) for r in (156,280 if x<0 else 276)]
        middle = m.row(circle(X*x,Y,Z,218,10))
        holes = []
        for j in range(10):
            t = (2*j+1)*pi/10
            k = 2*j+1
            boundary = [outer[k],outer[(k+1)%20],middle[(j+1)%10],inner[(k+1)%20],
                        inner[k],inner[k-1],middle[j],outer[k-1]]
            hole = m.row(circle(X*x+207*(Y*cos(t)+Z*sin(t)),Y,Z,36,8,t))
            m.join(boundary,hole,silver)
            holes.append(hole)
        rims.append((inner,outer,holes))
    (a,b,h),(c,d,g) = rims
    for p,q in zip(h,g):
        m.join(p,q,dark)
    band = m.row(circle(X*7,Y,Z,280,20))
    m.join(b,band,steel)
    m.join(band,d,silver)
    m.face(a,steel)
    prev = m.row(circle(X*16,Y,Z,143,10))
    for i in range(10):
        j = (i+1)%10
        m.face([c[2*i],c[2*i+1],prev[i]],silver)
        m.face([prev[i],c[2*i+1],prev[j]],silver)
        m.face([c[2*i+1],c[2*j],prev[j]],silver)
    for x,r in [(23,80),(44,59)]:
        ring = m.row(circle(X*x,Y,Z,r,10))
        m.join(prev,ring,silver)
        prev = ring
    m.face(prev,silver)

def wheel(letter):
    name = 'rim_'+letter
    m,b = Mesh(name),Mesh('spikes')
    origin = (0,0,0)
    if letter=='a':
        perforated(m)
    if letter=='b':
        m.turn(origin,X,[(-60,248),(-60,280),(12,280),(19,271),(19,244)],
               20,[steel,dark,silver,silver,steel],True)
        for i in range(8):
            t = i*pi/4
            v = Y*cos(t)+Z*sin(t)
            w = X.cross(v)
            poly = [v*r+w*h for r,h in [(112,-21),(243,-33),(257,-26),(257,26),(243,33),(112,21)]]
            m.plate([(p.y,p.z) for p in poly],-40,12,silver,6,steel)
        m.turn(origin,X,[(-48,145),(13,145),(20,135),(20,65),(34,53)],
               16,[steel,silver,dark,steel,silver])
    if letter=='c':
        m.turn(origin,X,[(-60,270),(-51,280),(32,280),(41,270),(41,247),
                         (-29,209),(-32,159),(4,143),(4,68),(16,53)],24,
               [steel,steel,silver,silver,steel,dark,steel,silver,steel,silver])
        m.turn(origin,X,[(33,251),(45,253),(45,263),(33,265)],16,
               [bronze,light,gold,bronze],True)
    if letter=='d':
        m.turn(origin,X,[(-60,269),(-50,280),(10,280),(18,271),(18,252),(12,243)],
               24,[steel,dark,silver,silver,steel,dark])
        m.plate([(r*cos(t),r*sin(t)) for i in range(10)
                 for t,r in [(pi/2+i*pi/5,228 if i%2==0 else 78)]],11,19,silver,4,steel)
        m.turn(origin,X,[(18,56),(26,54),(30,48)],16,[steel,gold,light])
    base = dict(a=18,b=19,c=3,d=12)[letter]
    for i in range(10):
        t = tau*i/10
        p = (Y*cos(t)+Z*sin(t))*(180 if letter=='d' else 114)
        m.turn(p,X,[(base-2,17),(base+12,16)],5 if letter=='a' else 6,
               gold if letter=='c' else steel,phase=t)
        ring = b.row(circle(p+X*(base+11),Y,Z,15,5,t))
        tip = b.row([p+X*60])[0]
        b.face(ring,steel)
        for j in range(5):
            b.face([ring[j-1],ring[j],tip],light if letter=='c' else silver)
    finish(name,900,[m,b],(120,560,560))

fan()
frame()
vase()
flag()
garland()
prayer()
pendant()
cloth()
for letter in 'abcd':
    wheel(letter)

with (ROOT/'sizes.json').open('w',encoding='utf8') as f:
    json.dump(sizes,f,indent=2)
    f.write('\n')

# The sheet uses the exported geometry. Preview shaders, posing and relative
# enlargement happen only now, so none of them can enter the game assets.
def preview_material(name,metallic,roughness):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get('Principled BSDF')
    attr = nodes.new('ShaderNodeVertexColor')
    attr.layer_name = 'Col'
    mat.node_tree.links.new(attr.outputs['Color'],bsdf.inputs['Base Color'])
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    return mat

satin = preview_material('Satin',0,.55)
polished = preview_material('Polished',.74,.25)
swatches = {tuple(round(v,4) for v in linear(c)) for c in metal}

def place(name,u,v,width,height,yaw=14,pitch=10):
    from math import radians
    a,b = radians(yaw),radians(pitch)
    direction = Vector((cos(a)*cos(b),-sin(a)*cos(b),sin(b)))
    rotation = direction.to_track_quat('Z','Y').inverted()
    points = [rotation @ (vert.co+ob.location)
              for ob in models[name] for vert in ob.data.vertices]
    lo,hi = [Vector([fn(p[i] for p in points) for i in range(3)]) for fn in (min,max)]
    size = min(width/(hi.x-lo.x),height/(hi.y-lo.y))
    offset = Vector((u,v,0))-(lo+hi)*(.5*size)
    for ob in models[name]:
        ob.location = offset+(rotation @ ob.location)*size
        ob.rotation_mode = 'QUATERNION'
        ob.rotation_quaternion = rotation
        ob.scale = (size,)*3
        data = ob.data
        data.materials.append(satin)
        data.materials.append(polished)
        colors = data.color_attributes['Col'].data
        for face in data.polygons:
            rgba = colors[face.loop_start].color
            face.material_index = int(tuple(round(x,4) for x in rgba) in swatches)

for j,key in enumerate(('fan','frame','vase','flag')):
    place(key,-4.5+3*j,3.61,2.56,2.42,20 if j<2 else 8,12 if j<3 else 5)
place('pendant',-4.5,.97,2.3,2.04,7,4)
place('cloth',1.48,.97,8.42,2.04,5,54)
place('garland',-3,-.96,5.54,1.36,0,4)
place('prayer',3,-.96,5.54,1.36,0,4)
for j,letter in enumerate('abcd'):
    place('rim_'+letter,-4.5+3*j,-3.36,2.6,2.6,18,7)

camera = bpy.data.cameras.new('Overview')
scene.camera = bpy.data.objects.new('Overview',camera)
scene.collection.objects.link(scene.camera)
scene.camera.location = (0,0,24)
camera.type = 'ORTHO'
camera.ortho_scale = 12
scene.world = bpy.data.worlds.new('Grey')
scene.world.use_nodes = True
background = scene.world.node_tree.nodes.get('Background')
background.inputs['Color'].default_value = (.24,.24,.24,1)
scene.view_settings.view_transform = 'AgX'
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
for i,(position,power,w,h) in enumerate([
        ((-5,7,9),1450,9,5),((8,1,6),950,3,9),((-3,-6,4),440,8,1.5)]):
    lamp = bpy.data.lights.new('Softbox'+str(i),'AREA')
    lamp.energy = power
    lamp.shape = 'RECTANGLE'
    lamp.size,lamp.size_y = w,h
    obj = bpy.data.objects.new(lamp.name,lamp)
    scene.collection.objects.link(obj)
    obj.location = position
    obj.rotation_euler = (-Vector(position)).to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x = 2400
scene.render.resolution_y = 2000
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = str(ROOT/'sheet.png')
bpy.ops.render.render(write_still=True)
