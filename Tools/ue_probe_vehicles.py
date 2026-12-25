"""Probe: what materials/textures the imported street vehicles ended up with (dark-grey bikes/buses in tour 20261013_075150)."""
import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
for name in ["Pulsar135", "TVS_Apache", "IndianBus", "Bolero"]:
    root = f"/Game/Butwal/Street/{name}"
    for a in eal.list_assets(root, recursive=True):
        o = unreal.load_asset(a)
        if isinstance(o, unreal.StaticMesh):
            for i, sm in enumerate(o.get_editor_property("static_materials")[:6]):
                mi = sm.material_interface
                unreal.log(f"PROBE {name} slot{i} {sm.material_slot_name} -> {mi.get_path_name() if mi else None}")
        elif isinstance(o, unreal.MaterialInstanceConstant):
            parent = o.get_editor_property("parent")
            tex = {str(t): (mel.get_material_instance_texture_parameter_value(o, t).get_name()
                            if mel.get_material_instance_texture_parameter_value(o, t) else None)
                   for t in mel.get_texture_parameter_names(o)}
            vec = {str(v): str(mel.get_material_instance_vector_parameter_value(o, v)) for v in mel.get_vector_parameter_names(o)}
            unreal.log(f"PROBE {name} MI {o.get_name()} parent={parent.get_path_name() if parent else None} tex={tex} vec={list(vec.items())[:3]}")
        elif isinstance(o, unreal.Texture2D):
            unreal.log(f"PROBE {name} TEX {o.get_name()} {o.blueprint_get_size_x()}x{o.blueprint_get_size_y()}")
