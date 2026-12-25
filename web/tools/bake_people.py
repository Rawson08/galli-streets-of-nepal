"""Realistic people (Microsoft Rocketbox, MIT) -> small animated GLBs. Needs bpy. usage: python bake_people.py <rocketbox folder> <out> <name...>"""
import sys,os,glob,bpy,numpy as np
from mathutils import Vector
R,O=sys.argv[1:3];os.makedirs(O,exist_ok=True)
AN=R+'/Assets/Animations/all_animations_max_motextr_'
for name in sys.argv[3:]:
    rider=name=='Male_Adult_10';g='f' if name.startswith('F') else 'm';bpy.ops.wm.read_factory_settings(use_empty=True);D=f'{R}/Assets/Avatars/Adults/{name}'
    bpy.ops.import_scene.fbx(filepath=f'{D}/Export/{name}.fbx');arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');arm.animation_data_clear()
    for a in list(bpy.data.actions):bpy.data.actions.remove(a)
    ms=[o for o in bpy.data.objects if o.type=='MESH'];print('PEOPLE',name,'tris',sum(len(p.vertices)-2 for o in ms for p in o.data.polygons),'mats',[m.name for o in ms for m in o.data.materials],'bones',len(arm.data.bones),'scale',arm.scale[:],'rot',arm.rotation_euler[:],'dim',[tuple(round(v,2) for v in o.dimensions) for o in ms])
    keep=set()
    for o in ms:
        for i,m in enumerate(o.data.materials):
            k='head' if 'head' in m.name.lower() else 'opacity' if 'opac' in m.name.lower() else 'body';n=bpy.data.materials.new(k);n.use_nodes=True;t=n.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.62 if k!='body' else .85
            def tex(kind,cs):
                f=glob.glob(f'{D}/Textures/*_{k}_{kind}.tga')
                if not f or os.path.getsize(f[0])<20000:return None
                im=bpy.data.images.load(f[0]);im.colorspace_settings.name=cs;s=1024 if rider else 512;im.scale(s,s);im.pack();x=t.nodes.new('ShaderNodeTexImage');x.image=im;return x
            c=tex('color','sRGB')
            if c:t.links.new(c.outputs['Color'],b.inputs['Base Color'])
            if k=='opacity' and c:
                gt=t.nodes.new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=.45;t.links.new(c.outputs['Alpha'],gt.inputs[0]);t.links.new(gt.outputs[0],b.inputs['Alpha'])
            q=tex('normal','Non-Color') if k!='opacity' else None
            if q:nm=t.nodes.new('ShaderNodeNormalMap');t.links.new(q.outputs['Color'],nm.inputs['Color']);t.links.new(nm.outputs['Normal'],b.inputs['Normal'])
            o.data.materials[i]=n
    clips=[('walk',AN+f'xy/{g}_walk_neutral.max.fbx'),('idle',AN+f'static/{g}_idle_neutral_01.max.fbx')]+([('run',AN+'xy/m_run_neutral.max.fbx')] if rider else [])
    arm.animation_data_create()
    for cn,f in clips:
        ex=set(bpy.data.objects);ea=set(bpy.data.actions);bpy.ops.import_scene.fbx(filepath=f);new=[o for o in bpy.data.objects if o not in ex];src=next((o for o in new if o.type=='ARMATURE'),None);act=src.animation_data.action if src and src.animation_data else None
        print('  CLIP',cn,act and [round(x) for x in act.frame_range],'src bones',src and len(src.data.bones),'fps',bpy.context.scene.render.fps)
        if act:
            # the animation skeleton rests in another pose, so copy where each bone points, frame by frame, not the raw curves
            sc=bpy.context.scene;f0,f1=int(act.frame_range[0]),int(act.frame_range[1]);f1=min(f1,f0+150) if cn=='idle' else f1;common=[b.name for b in arm.data.bones if b.name in src.data.bones];arm.animation_data.action=None
            for t in arm.animation_data.nla_tracks:t.mute=True
            for b in common:
                c=arm.pose.bones[b].constraints.new('COPY_ROTATION');c.target=src;c.subtarget=b;c.owner_space=c.target_space='POSE'
            c=arm.pose.bones['Bip01 Pelvis'].constraints.new('COPY_LOCATION');c.target=src;c.subtarget='Bip01 Pelvis';c.owner_space=c.target_space='POSE'
            bpy.ops.object.select_all(action='DESELECT');arm.select_set(True);bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='POSE');bpy.ops.pose.select_all(action='SELECT');bpy.ops.nla.bake(frame_start=f0,frame_end=f1,only_selected=False,visual_keying=True,clear_constraints=True,use_current_action=False,bake_types={'POSE'});bpy.ops.object.mode_set(mode='OBJECT')
            act=arm.animation_data.action;arm.animation_data.action=None
            for t in arm.animation_data.nla_tracks:t.mute=False
            act.name=cn;act.use_fake_user=True;tr=arm.animation_data.nla_tracks.new();tr.name=cn;st=tr.strips.new(cn,int(act.frame_range[0]),act)
            if cn=='idle':st.action_frame_end=min(st.action_frame_end,st.action_frame_start+150)
        for o in new:bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.export_scene.gltf(filepath=f'{O}/{name}.glb',export_format='GLB',export_animation_mode='NLA_TRACKS',export_image_format='WEBP',export_image_quality=80,export_yup=True,export_optimize_animation_size=True,export_anim_slide_to_zero=True,export_morph=False)
    print('  SIZE',os.path.getsize(f'{O}/{name}.glb')>>10,'KB')
