try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# cx-sf: trusted data-only model adaptation. Never executes downloaded code.
# Run trusted Blender with --background --factory-startup --disable-autoexec --python this file.
import bpy, bmesh, json, math, shutil, sys
from pathlib import Path
from mathutils import Vector, Matrix

BASE=Path(gp("@ws")); MAIN=BASE/'galli-prototype'
OUT=BASE/'_bmad-output/v6/codex_jobs/sf'; OUT.mkdir(parents=True,exist_ok=True)
IDS={'heli_light':'76cf31c232bf4514ab1794d28a2b0ee1','heli_police':'76cf31c232bf4514ab1794d28a2b0ee1','heli_army':'ab981d28f7124a489cd1b1992b2e467b','atr':'0e34ef43107b4917b1dd0c25a6e56a5c','trainer':'e104f0a64da5499d9b8b9d60dc896cf8','gyro':'07db4b58036042caae1b2a5a8487d256'}
report_path=OUT/'aircraft_prepared.json'
report=json.loads(report_path.read_text(encoding='utf-8')) if report_path.exists() else {}

def backup(p):
    if not p.exists():return
    dest=BASE/'backups'/(str(p.relative_to(BASE)).replace('\\','__').replace('/','__')+'_2026-10-11_pre-sf')
    if not dest.exists():shutil.copy2(p,dest)

def meshes():return [o for o in bpy.context.scene.objects if o.type=='MESH']
def flatten():
    for o in meshes():
        mat=o.matrix_world.copy();o.parent=None;o.matrix_world=Matrix.Identity(4);o.data.transform(mat)
    # Hide imported hierarchy rather than deleting any file or imported data.
    for o in bpy.context.scene.objects:
        if o.type!='MESH':o.hide_render=True;o.hide_set(True)

def bounds(obs):
    pts=[o.matrix_world@v.co for o in obs for v in o.data.vertices]
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])

def plain(m,color,rough=.45):
    bs=m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
    if bs:
        for link in list(bs.inputs['Base Color'].links):m.node_tree.links.remove(link)
        bs.inputs['Base Color'].default_value=(*color,1)
        bs.inputs['Roughness'].default_value=rough
    m.diffuse_color=(*color,1)

def group(name,obs,pivot):
    if not obs:return None
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    bpy.ops.object.join();o=bpy.context.object;o.name=name
    p=Vector(pivot);o.data.transform(Matrix.Translation(-p));o.location=p
    return o

def split_faces(o,predicate,name):
    bm=bmesh.new();bm.from_mesh(o.data)
    faces=[f for f in bm.faces if predicate(f)]
    if not faces:bm.free();return None
    keep=bm.copy();remove=[f for f in keep.faces if not predicate(f)]
    bmesh.ops.delete(keep,geom=remove,context='FACES');loose=[v for v in keep.verts if not v.link_faces]
    if loose:bmesh.ops.delete(keep,geom=loose,context='VERTS')
    mesh=bpy.data.meshes.new(name);keep.to_mesh(mesh);keep.free()
    for m in o.data.materials:mesh.materials.append(m)
    new=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(new)
    bmesh.ops.delete(bm,geom=faces,context='FACES');bm.to_mesh(o.data);bm.free()
    return new

def prepare(typ):
    uid=IDS[typ];src=BASE/'assets_staging/sketchfab'/uid/'extracted/scene.gltf'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(src));flatten()
    parts={};gear_sets=[];scale=1.;offset=Vector((0,0,0));rot=Matrix.Identity(4)
    if typ in ['heli_light','heli_police']:
        rotor=[o for o in meshes() if 'rotor_pales' in o.name]
        tail=[o for o in meshes() if 'rotor_anticouple' in o.name]
        hub=Vector((.000823,.015787,.03105))
        radius=max(math.hypot(v.co.x-hub.x,v.co.y-hub.y) for o in rotor for v in o.data.vertices)
        scale=5.345/radius;rot=Matrix.Rotation(math.pi,4,'Z')
        offset=Vector((hub.x*scale,hub.y*scale-.35,0))
        parts['rotor']=(rotor,hub);parts['tail_rotor']=(tail,Vector((.0033,-.04536,.02028)))
        for o in rotor+tail:
            for m in o.data.materials:
                # Rotor uses its own material, so repainting cannot change cabin glass.
                n=m.copy();o.data.materials[o.data.materials.find(m.name)]=n;plain(n,(.045,.05,.055))
    elif typ=='heli_army':
        rotor=[o for o in meshes() if o.name.startswith('Rotor_Hub')]
        tail=[o for o in meshes() if o.name.startswith('rotor_q')]
        hub=Vector((3.875,14.18,514.905))
        radius=max(math.hypot(v.co.x-hub.x,v.co.y-hub.y) for o in rotor for v in o.data.vertices)
        scale=10.6/radius;offset=Vector((-hub.x*scale,-.6-hub.y*scale,0))
        parts['rotor']=(rotor,hub);parts['tail_rotor']=(tail,Vector((-37.77,1284.81,429.0)))
        for prefix,center,target,rad in [('landing gear_texture',(209.808,153.627,51.8077),(2.02,.48,-1.25),.48),('landing gear.001',(-204.387,153.627,51.8077),(-2.02,.48,-1.25),.48),('landing gear.002',(4.907,-348.754,31.4),(0,.32,4.45),.32)]:
            gear_sets.append(([o for o in meshes() if o.name.startswith(prefix)],center,target,rad,center[2]*scale))
        for m in bpy.data.materials:
            if m.name=='texture1':plain(m,(.22,.265,.12),.62)
    elif typ=='atr':
        rot=Matrix.Rotation(-math.pi/2,4,'Z')
        lo,hi=bounds(meshes());scale=27.05/(hi.y-lo.y)
        # Match original wing/collision centre; source gear determines ground height.
        offset=Vector((0,-.8+.2*scale,0))
        maps={'leftProp':'prop_l','leftCone':'prop_l','rightProp':'prop_r','rightCone':'prop_r','leftAileron':'aileron_l','rightAileron':'aileron_r','leftFlap':'flap_l','rightFlap':'flap_r','elevator':'elevator','rudder':'rudder'}
        for prefix,name in maps.items():
            obs=[o for o in meshes() if o.get('sf_parent','').startswith(prefix)]
            if obs:
                pivot=obs[0].get('sf_origin',None)
                if name.startswith('prop_'):
                    pivot=(2.665236,4.122731 if name=='prop_l' else -4.122731,1.067554)
                prior=parts.get(name,([],pivot));parts[name]=(prior[0]+obs,pivot)
        # Keep passenger windows and door outlines while removing every real operator mark.
        import numpy as np
        for image in bpy.data.images:
            if not image.name.startswith('livery_baseColor'):continue
            w,h=image.size;px=np.array(image.pixels[:]).reshape(h,w,4)
            # Image pixels start at the lower edge; coordinates below use the visible atlas top.
            for x0,y0,x1,y1 in [(.187,.037,.329,.063),(.64,.08,.708,.101),(.187,.195,.329,.218),(.64,.242,.708,.262)]:
                r0,r1=int((1-y1)*h),int((1-y0)*h)
                px[r0:r1,int(x0*w):int(x1*w),:3]=px[r0:r1,int(.89*w):int(.89*w)+1,:3]
            for x0,y0,x1,y1,color in [(.27,.302,.497,.583,(.88,.9,.9)),(.769,.302,1.,.583,(.88,.9,.9)),(0,.359,.255,.391,(.025,.16,.30)),(.50,.359,.756,.391,(.025,.16,.30)),(.649,.693,.786,.74,(.68,.68,.68)),(.65,.808,.785,.939,(.9,.9,.9))]:
                px[int((1-y1)*h):int((1-y0)*h),int(x0*w):int(x1*w),:3]=color
            image.pixels[:]=px.ravel().tolist();image.pack()
        for prefixes,center,target,rad,source_rad in [(['leftGear','leftWheel'],(-.804548,2.063811,-1.892502),(2.05,.45,-.45),.45,.380235*scale),(['rightGear','rightWheel'],(-.804548,-2.063811,-1.892502),(-2.05,.45,-.45),.45,.380235*scale),(['noseGear','noseWheel'],(10.293748,0,-1.784862),(0,.33,10.7),.33,.264535*scale)]:
            gear_sets.append(([o for o in meshes() if any(o.get('sf_parent','').startswith(p) for p in prefixes)],center,target,rad,source_rad))
    elif typ=='trainer':
        lo,hi=bounds([o for o in meshes() if 'wing.001' in o.name or 'aileron.' in o.name]);scale=11.0/(hi.x-lo.x)
        offset=Vector((0,-.25-.2096*scale,0))
        for name,prefix in [('prop','prop.'),('prop','spinner.'),('aileron_l','aileron.001'),('aileron_r','aileron.000'),('elevator','elvtoero.'),('rudder','rudder.')]:
            obs=[o for o in meshes() if o.name.startswith(prefix)]
            if obs:
                pivot=obs[0].get('sf_origin',(0,0,0))
                if name=='prop':pivot=(0,-3.3692,1.736)
                prior=parts.get(name,([],pivot));parts[name]=(prior[0]+obs,pivot)
        # Joined paired flaps are split on the centre line into independent hinges.
        for o in list(meshes()):
            if o.name.startswith('flaps.'):
                left=split_faces(o,lambda f:f.calc_center_median().x>0,'flap_l_geometry')
                if left:parts['flap_l']=([left],(1.6,.54,2.18))
                parts['flap_r']=([o],(-1.6,.54,2.18))
        for m in bpy.data.materials:
            if m.name in ['fuselarge','wings','tail','wheel_pants','wheel_pants_nose','controll_surface','spinner']:
                plain(m,(.87,.88,.84) if m.name!='spinner' else (.74,.24,.05))
        gear_sets.append(([o for o in meshes() if o.name.startswith(('nose wheel pant.','nose gear strut.','Torus.002'))],(0,-2.379264,.199415),(0,.2,2.75),.2,.229931*scale))
        for side,target in [(1,(1.28,.25,.05)),(-1,(-1.28,.25,.05))]:
            obs=[]
            for o in list(meshes()):
                if not o.name.startswith(('main gear pants.','Torus.003')):continue
                if side==1:
                    half=split_faces(o,lambda f:f.calc_center_median().x>0,'gear_right_geometry')
                    if half:obs.append(half)
                else:obs.append(o)
            gear_sets.append((obs,(side*1.1189,-.42236,.20086),target,.25,.229931*scale))
    elif typ=='gyro':
        rot=Matrix.Rotation(math.pi/2,4,'Z');scale=8.4/(3.156922+3.415001)
        offset=Vector((0,.41,0));rs=[];ps=[]
        for o in list(meshes()):
            if not o.name.startswith('Object_'):continue
            r=split_faces(o,lambda f:all(v.co.z>1.125 for v in f.verts),'rotor_geometry')
            if r:rs.append(r)
            p=split_faces(o,lambda f:all(.47<v.co.x<.54 and -.6<v.co.z<.75 for v in f.verts),'prop_geometry')
            if p:ps.append(p)
        parts['rotor']=(rs,(-.1294,0,1.172));parts['prop']=(ps,(.498,0,-.148))
        for side,target in [(1,(.92,.19,-.58)),(-1,(-.92,.19,-.58))]:
            wheels=[]
            for o in list(meshes()):
                if not o.name.startswith('Object_9'):continue
                wheel=split_faces(o,lambda f:all(-.28<v.co.x<0 and side*v.co.y>.8 and v.co.z<-.94 for v in f.verts),'gyro_main_wheel')
                if wheel:wheels.append(wheel)
            gear_sets.append((wheels,(-.13582,side*.880,-1.095766),target,.19,.127865*scale))
        wheels=[]
        for o in list(meshes()):
            if o.name.startswith('Object_9'):
                wheel=split_faces(o,lambda f:all(v.co.x<-1.34 and v.co.z<-1.0 for v in f.verts),'gyro_nose_wheel')
                if wheel:wheels.append(wheel)
        gear_sets.append((wheels,(-1.44366,0,-1.094878),(0,.14,1.42),.14,.0938*scale))
    # World-space source meshes baked above; remember parent name/origin before flattening.
    transform=Matrix.Scale(scale,4)@rot
    all_meshes=meshes()
    lo,hi=bounds(all_meshes);floor=min((transform@v.co).z for o in all_meshes for v in o.data.vertices)
    offset.z=-floor
    transform=Matrix.Translation(offset)@transform
    for o in all_meshes:o.data.transform(transform)
    for obs,center,target,radius,source_radius in gear_sets:
        if not obs:continue
        current=transform@Vector(center);desired=Vector((target[0],-target[2],target[1]))
        factor=radius/source_radius
        for o in obs:
            for v in o.data.vertices:v.co=desired+(v.co-current)*factor
    # The source skids are forward of the game's four fixed spring contacts.
    if typ in ['heli_light','heli_police']:
        skids=[o for o in meshes() if o.name.startswith('patins')]
        lo_s,hi_s=bounds(skids);middle=(lo_s.y+hi_s.y)/2
        for o in skids:
            for v in o.data.vertices:
                v.co.x*=2.16/(hi_s.x-lo_s.x)
                v.co.y+=-.125-middle
    # Keep the complete aft boom cohesive with the original tail strike envelope.
    if typ=='heli_army':
        old_tail=-(transform@Vector(parts['tail_rotor'][1])).y
        start=-3.;ratio=(-12.55-start)/(old_tail-start)
        for o in all_meshes:
            for v in o.data.vertices:
                z=-v.co.y
                if z<start:v.co.y=-(start+(z-start)*ratio)
    # cx-sf: keep the existing rotor-strike envelope and shorten the mast/deck above
    # cabin height, rather than moving physics forces or floating the landing gear.
    rotor_contract={'heli_light':((0,2.95,.35),(.24,2.38,-6.22),1.8),
                    'heli_police':((0,2.95,.35),(.24,2.38,-6.22),1.8),
                    'heli_army':((0,4.75,.6),(-.45,5.05,-12.55),3.1),
                    'gyro':((0,2.52,-.32),None,1.7)}
    height_factor=1.;deck=0.
    if typ in rotor_contract:
        target,tail_target,deck=rotor_contract[typ]
        old_hub=transform@Vector(parts['rotor'][1])
        height_factor=(target[1]-deck)/(old_hub.z-deck)
        for o in all_meshes:
            for v in o.data.vertices:
                if v.co.z>deck:v.co.z=deck+(v.co.z-deck)*height_factor
        if typ=='heli_army':
            mapped_tail=transform@Vector(parts['tail_rotor'][1])
            mapped_tail.z=deck+(mapped_tail.z-deck)*height_factor
            tail_lift=5.05-mapped_tail.z
            for o in all_meshes:
                for v in o.data.vertices:
                    aft=-v.co.y
                    if aft<-3.:v.co.z+=tail_lift*min(1.,(-aft-3.)/9.55)
    moving=set()
    for name,(obs,pivot) in parts.items():
        p=transform@Vector(pivot)
        if p.z>deck and typ in rotor_contract:p.z=deck+(p.z-deck)*height_factor
        if typ=='heli_army' and name=='tail_rotor':p.y=12.55;p.z=5.05
        g=group(name,obs,p)
        if g and typ in rotor_contract and name in ['rotor','tail_rotor']:
            contract=rotor_contract[typ][0 if name=='rotor' else 1]
            g.location=Vector((contract[0],-contract[2],contract[1]))
        if g:moving.add(g)
    body=group('body',[o for o in meshes() if o not in moving],(0,0,0))
    # Reduce source drawcalls and add a shared distant silhouette, excluding spinning blades.
    lod=body.copy();lod.data=body.data.copy();bpy.context.collection.objects.link(lod);lod.name='lod1'
    mod=lod.modifiers.new('cx_sf_distant','DECIMATE');mod.ratio=.18
    bpy.context.view_layer.objects.active=lod;lod.select_set(True);bpy.ops.object.modifier_apply(modifier=mod.name)
    # At least one outside silhouette exists; no external files or animation scripts are embedded.
    for image in bpy.data.images:
        if image.size[0]>1024 or image.size[1]>1024:
            factor=1024/max(image.size);image.scale(max(1,int(image.size[0]*factor)),max(1,int(image.size[1]*factor)))
    # Gyro author bee art and credit text on external trim are neutralised without touching instruments.
    if typ=='heli_police':
        import numpy as np
        for image in bpy.data.images:
            if 'baseColor' not in image.name:continue
            w,h=image.size;px=np.array(image.pixels[:]).reshape(h,w,4)
            red=(px[:,:,0]>.25)&(px[:,:,0]>px[:,:,1]*1.8)&(px[:,:,0]>px[:,:,2]*1.8)
            shade=px[:,:,0].copy()
            px[:,:,0][red]=shade[red]*.08;px[:,:,1][red]=shade[red]*.22;px[:,:,2][red]=shade[red]*.55
            image.pixels[:]=px.ravel().tolist();image.pack()
    if typ=='gyro':
        import numpy as np
        for image in bpy.data.images:
            if 'texture.png' not in image.name:continue
            w,h=image.size;px=np.array(image.pixels[:]).reshape(h,w,4)
            blue=(px[:,:,2]>.3)&(px[:,:,2]>px[:,:,0]*1.5)
            shade=np.maximum(.18,px[:,:,2]*.7)
            for c in range(3):px[:,:,c][blue]=shade[blue]
            for x0,y0,x1,y1 in [(.70,.45,.82,.6),(.85,.45,.95,.6),(.13,.30,.23,.4),(0,0,1,.035)]:
                px[int(y0*h):int(y1*h),int(x0*w):int(x1*w),:3]=.3
            image.pixels[:]=px.ravel().tolist();image.pack()
    dst=MAIN/'assets/aircraft/sf'/typ/'model.glb';dst.parent.mkdir(parents=True,exist_ok=True);backup(dst)
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes():o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(dst),export_format='GLB',use_selection=True,export_apply=True,export_animations=False,export_extras=False)
    lo,hi=bounds([o for o in meshes() if o!=lod])
    hubs={o.name:[o.location.x,o.location.z,-o.location.y] for o in moving}
    report[typ]={'uid':uid,'scale':scale,'upper_mast_height_factor':height_factor,'mast_deck':deck,'bounds_godot_min':[lo.x,lo.z,-hi.y],'bounds_godot_max':[hi.x,hi.z,-lo.y],'nodes':hubs,'body_tris':sum(len(p.vertices)-2 for p in body.data.polygons),'lod_tris':sum(len(p.vertices)-2 for p in lod.data.polygons),'file':str(dst)}
    # Preview uses Blender coordinates, which export to Godot +Y up / +Z forward.
    scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE';scene.render.resolution_x=1000;scene.render.resolution_y=750;scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new('sf_preview_world');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.3,.36,.43,1)
    lod.hide_render=True
    size=max(hi-lo);center=(lo+hi)*.5
    camera_data=bpy.data.cameras.new('camera');camera=bpy.data.objects.new('camera',camera_data);bpy.context.collection.objects.link(camera)
    camera.location=center+Vector((size*.85,-size*.95,size*.45));camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler();camera_data.type='ORTHO';camera_data.ortho_scale=size*1.2;scene.camera=camera
    light_data=bpy.data.lights.new('key','SUN');light=bpy.data.objects.new('key',light_data);bpy.context.collection.objects.link(light);light.rotation_euler=(.4,-.6,-.3);light_data.energy=3
    scene.render.filepath=str(OUT/(typ+'_prepared.png'));bpy.ops.render.render(write_still=True)

# Preserve source hierarchy information as plain values before flattening.
original_flatten=flatten
def flatten():
    for o in meshes():
        o['sf_parent']=o.parent.name if o.parent else ''
        o['sf_origin']=list(o.matrix_world.translation)
    original_flatten()

requested=next((a.split('=',1)[1].split(',') for a in sys.argv if a.startswith('--only=')),list(IDS))
for typ in requested:prepare(typ)
backup(report_path)
report_path.write_text(json.dumps(report,indent=2),encoding='utf-8')
print('cx-sf aircraft preparation complete:',', '.join(report))
