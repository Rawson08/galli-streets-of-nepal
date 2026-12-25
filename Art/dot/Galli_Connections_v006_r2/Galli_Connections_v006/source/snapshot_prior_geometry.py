import bpy,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(R.parent/'v002/Galli_AssetLibrary_v002.blend'))
obs=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('ribbed_tank_body')]
o=obs[0]; me=o.data
snapshot={'provenance':'Exact original v002 ribbed_tank_body mesh, authored procedurally for this project; no third-party geometry','vertices':[list(v.co) for v in me.vertices],'faces':[list(p.vertices) for p in me.polygons],'smooth':[p.use_smooth for p in me.polygons]}
serialized=json.dumps({'vertices':snapshot['vertices'],'faces':snapshot['faces']},separators=(',',':')).encode(); snapshot['geometry_sha256']=hashlib.sha256(serialized).hexdigest()
(R/'source/original_tank_body.json').write_text(json.dumps(snapshot,indent=2)); print('SNAPSHOT',snapshot['geometry_sha256'],len(me.vertices),len(me.polygons))
# Preserve original before geometry as portable GLBs for reproducible preview only.
for aid in ('utility_pole','cable_bundle_sag','water_tank_ribbed'):
 import shutil
 shutil.copy2(R.parent/'v002/exports'/f'{aid}__default.glb',R/'source'/f'prior_v002_{aid}.glb')
