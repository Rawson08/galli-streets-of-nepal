"""Apply a palette variant to all vehicle LODs without touching studio materials.
CLI: blender -b INPUT.blend --python source/apply_paint.py -- --paint silver --save NEW.blend
Always save to a new filename. This script does not overwrite the input automatically.
"""
import bpy,json,sys,argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--paint',default='silver');p.add_argument('--save');a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
R=Path(__file__).resolve().parents[1];C=json.loads((R/'source/car_config.json').read_text());assert a.paint in C['paint_variants'],list(C['paint_variants'])
name='Paint_'+a.paint;mat=bpy.data.materials.get(name)
if mat is None:
 template=next(m for m in bpy.data.materials if m.name.startswith('Paint_'));mat=template.copy();mat.name=name;mat.use_fake_user=True
mat.diffuse_color=C['paint_variants'][a.paint];mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=C['paint_variants'][a.paint]
for ob in bpy.data.objects:
 if ob.type=='MESH' and ob.name.startswith('SM_'):
  for slot in ob.material_slots:
   if slot.material and slot.material.name.startswith('Paint_'):slot.material=mat
print('Applied paint',a.paint)
if a.save:
 assert Path(a.save).resolve()!=Path(bpy.data.filepath).resolve(),'Use a new filename'
 bpy.context.preferences.filepaths.file_preview_type='NONE';bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.save).resolve()))
