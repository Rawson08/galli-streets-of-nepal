"""Assemble original render comparisons, registry, catalogue and portable ZIP.
Uses only standard Python + the preinstalled Pillow dependency; no network calls.
"""
from pathlib import Path
import json,hashlib,zipfile
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[1];m=json.loads((R/'manifest.json').read_text());q=json.loads((R/'qa'/'glb_roundtrip_qa.json').read_text());config=json.loads((R/'source'/'parts_config.json').read_text())
assert q['pass'] and all((R/p['preview']).exists() for p in m['parts'])
m['producer'].update({'preview_renderer':'Cycles CPU','preview_samples':40,'denoising':True});(R/'manifest.json').write_text(json.dumps(m,indent=2))
def f(n,b=False):
 # Portable compositor: use an available system font, then Pillow's fallback.
 candidates=['DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf','/usr/share/fonts/truetype/dejavu/'+('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf'),'C:/Windows/Fonts/'+('arialbd.ttf' if b else 'arial.ttf'),'/System/Library/Fonts/Supplemental/'+('Arial Bold.ttf' if b else 'Arial.ttf')]
 for name in candidates:
  try:return ImageFont.truetype(name,n)
  except OSError:pass
 try:return ImageFont.load_default(size=n)
 except TypeError:return ImageFont.load_default()

def title(p):return {'steel_house_door':'STEEL HOUSE DOOR','wood_house_door':'WOOD HOUSE DOOR','shop_glass_front':'SHOP GLASS FRONT','signboard_frame':str(int(p['width']))+' M BLANK SIGN FRAME','roof_stairhead':'ROOFTOP STAIRHEAD'}[p['asset_id']]
BG=(234,234,222);INK=(25,45,47);MUTED=(88,104,96);DARK=(20,40,43);LIGHT=(245,245,228);ACC=(145,186,164)
assets=[];pairs=[]
for p in config['parts']:
 pair=[x for x in m['parts'] if x['pair_id']==p['part_id']];pair.sort(key=lambda x:x['lod']);p0,p1=pair
 W=1720;H=1030;im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im);d.rectangle((0,0,W,130),fill=DARK);d.text((32,25),title(p),font=f(35,True),fill=LIGHT);d.text((34,80),'SAME CAMERA  /  SAME PIVOT, DIMENSIONS + MATERIAL ROLES',font=f(21),fill=ACC)
 for j,rec in enumerate(pair):
  pic=Image.open(R/rec['preview']).convert('RGB');im.paste(pic,(20+j*860,142));d.text((28+j*860,949),f"{rec['lod']}  /  {rec['qa']['triangles']:,} triangles",font=f(24,True),fill=INK)
 d.text((28,992),'Original illustrative templates. Provisional budgets. No automatic LOD switching or Unreal validation.',font=f(19),fill=MUTED)
 path='previews/'+p['part_id']+'__Comparison.png';im.save(R/path,optimize=True);pairs.append((p,p0,p1,path))
 asset=next((a for a in assets if a['asset_id']==p['asset_id']),None)
 if asset is None:asset={'asset_id':p['asset_id'],'status':{'illustrative_unverified':True,'source_binding':None,'unreal_tested':False},'variants':[]};assets.append(asset)
 asset['variants'].append({'variant_id':p['variant_id'],'pair_id':p['part_id'],'dimensions_m':{k:p[k] for k in ('width','height','depth') if k in p},'source_match':'illustrative_unverified','source_id':None,'rear_evidence':'unknown; generic shell rear is template geometry only' if p['asset_id']=='roof_stairhead' else 'not_established','comparison':path,'lods':{rec['lod']:{'glb':rec['glb'],'source_master':rec['source_master'],'export_object':rec['export_object'],'preview':rec['preview'],'qa':rec['qa']} for rec in pair},'lod_switch_distances':None,'budget_status':'provisional'})
registry={'version':m['version'],'registry_kind':'partial_family_variant_registry_with_authored_lod_pairs','producer':m['producer'],'producerVersion':m['producerVersion'],'merge_policy':'Add explicit named variants only; preserve v001-v004, existing defaults, and all differently sized variants. Do not bind these templates to observed targets without evidence.','units':'metres','coordinate_system':m['axes'],'pivot':m['pivot'],'assets':assets,'provenance':'Original procedural geometry; no imagery, downloaded geometry, tracing, private identities, logos or sign text.'};(R/'asset_registry.json').write_text(json.dumps(registry,indent=2))
# Compact overview. Individual cards use auto-framed cameras, not a shared scale.
W=2000;cw=500;rowh=600;head=154;H=head+2*rowh+72;im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im);d.rectangle((0,0,W,head),fill=DARK);d.text((32,25),'GALLI / DOORS, SHOPFRONT + ROOFTOP PARTS',font=f(39,True),fill=LIGHT);d.text((34,89),'v005  •  7 new templates  •  14 single-mesh GLBs  •  Authored near / distance pairs',font=f(26),fill=ACC)
order=[pairs[0],pairs[1],pairs[2],pairs[6],pairs[3],pairs[4],pairs[5]]
for i,(p,p0,p1,path) in enumerate(order):
 x=i%4*cw;y=head+i//4*rowh;pic=Image.open(R/p0['preview']).convert('RGB').resize((476,453),Image.Resampling.LANCZOS);im.paste(pic,(x+12,y+12));d.text((x+20,y+481),title(p),font=f(20,True),fill=INK);d.text((x+20,y+517),f"NEAR {p0['qa']['triangles']:,}   /   DISTANCE {p1['qa']['triangles']:,} tris",font=f(19),fill=MUTED);d.text((x+20,y+550),p['variant_id'].replace('_','  '),font=f(18),fill=MUTED)
x=1517;y=head+rowh+38;d.text((x,y),'IMPORT CONTRACT',font=f(24,True),fill=INK)
for j,line in enumerate(['One object / one mesh','Identity transforms','Metres + matched pivots','Exact role material names','Full-square sign front UV0','Editable linked masters','Blender + GLB QA passed']):d.text((x,y+61+j*47),line,font=f(21),fill=MUTED)
d.text((26,H-49),'ILLUSTRATIVE / UNVERIFIED  •  Provisional budgets  •  Not rendered at common scale  •  Unreal, collision and lightmaps pending',font=f(23),fill=(126,77,41));im.save(R/'previews'/'Galli_Parts_v005_Overview.png',optimize=True)
# Review sheet includes all 14 original actual-export renders.
W=1760;rowh=560;H=120+7*rowh+65;sheet=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(sheet);d.rectangle((0,0,W,120),fill=DARK);d.text((28,22),'GALLI v005 / ALL LOD PAIRS',font=f(38,True),fill=LIGHT);d.text((30,78),'Near LOD0 on left. Distance LOD1 on right. Same camera for each pair.',font=f(24),fill=ACC)
for i,(p,p0,p1,path) in enumerate(pairs):
 y=120+i*rowh
 for j,rec in enumerate((p0,p1)):
  x=20+j*880;pic=Image.open(R/rec['preview']).convert('RGB').resize((525,500),Image.Resampling.LANCZOS);sheet.paste(pic,(x,y+8));d.text((x+535,y+95),rec['lod'],font=f(28,True),fill=INK);d.text((x+535,y+145),f"{rec['qa']['triangles']:,} tris",font=f(24),fill=MUTED)
  for k,word in enumerate(title(p).split()):d.text((x+535,y+215+k*30),word,font=f(22,True),fill=INK)
 d.line((20,y+rowh-7,W-20,y+rowh-7),fill=(195,204,190),width=2)
d.text((28,H-46),'All geometry is illustrative. Near budget approval and Unreal validation remain open.',font=f(23),fill=MUTED);sheet.save(R/'previews'/'Galli_Parts_v005_AllPairs.png',optimize=True)
lines=['# Galli v005: authored near/distance import parts','','Seven new template variants, fourteen GLBs. The two LODs are optional authoring choices, not a required replacement for the approved earlier pack. All dimensions and designs are illustrative and unverified. These are original procedural models, not source-bound reconstructions.','','![LOD0 overview](previews/Galli_Parts_v005_Overview.png)','','## Exact references','','| Part reference | Nominal metres | LOD0 triangles / provisional limit | LOD1 triangles / provisional limit | Roles |','|---|---|---:|---:|---|']
for p,p0,p1,path in pairs:
 dims=' × '.join(f'{p[k]:.2f}' for k in ('width','height','depth') if k in p);lines.append(f"| `{p['asset_id']}/{p['variant_id']}` | {dims} | {p0['qa']['triangles']} / {p0['triangle_budget']} | {p1['qa']['triangles']} / {p1['triangle_budget']} | {', '.join(p0['qa']['material_roles'])} |")
lines+=['','## Shape and LOD decisions','','- Steel door: pressed-style raised panel borders, lever, lock plate, hinges and close-range rivet/kickplate detail. LOD1 keeps frame, leaf, broad panel borders, lever/lock and hinge thickness.','- Wood door: framed two-panel leaf with inset mouldings and hardware. LOD1 keeps broad stiles/rails and panel borders, removing the fine mouldings and collars.','- Aluminium-style shopfront: fixed glazing, transom and a right-hand door leaf with pull. LOD1 retains all glazing planes and structural frame/door thickness; fine glazing beads, hinge bodies and sill ridge are omitted.','- Sign frames: 1/2/3 m width, 0.55 m height. Closed frame, rear struts and closed face panel. LOD1 removes the fine lip and fasteners. The SignFace role belongs only to the street-facing front quad.','- Stairhead: generic hollow shell with a real front doorway, roof slab and a vent-cover motif. LOD1 retains wall/roof thickness, doorway surround, threshold and vent backing; individual louvers and minor trim are omitted. No interior stairs or floor infill are authored. Its rear wall is generic and does not establish a real building rear.','','## Pair contract','','Each pair has the same nominal dimensions, exact bounding envelope, bottom-left pivot, wall plane and role names. Blender axes: +X along the wall, -Y street-facing, +Z up. glTF uses standard Y-up coordinates; roundtrip conversion is checked, Unreal conversion is not. No LOD distances, engine LOD group, performance estimate or approved near-player budget is claimed.','','## Sign UV contract','','The only SignFace surface is the outward -Y front, mapped to the complete UV0 square: source U increases left-to-right, V upward. glTF flips V into its specified downward image convention. Both the source corners and exported GLB positions/normals/UVs are verified. Back and edges use Metal. Signs are blank, with no logos or text.','','## Verification and limits','','Every GLB has one node and one mesh resource; role materials remain multiple primitives. Transforms are identity, units are metres, and roundtrip bounds match source within 0.00001 m. Source component solids are manifold/outward with no zero-area faces. Independent GLB triangle checks verify winding, unit normals and no unpaired coordinate-welded edges. Touching/intersecting closed assembly shells and UV/material seam splits are intentional.','','UV0s other than SignFace use repeated component islands and may overlap; they are not lightmap UVs. Glass is opaque role-placeholder shading. Production shaders, material variants, textures, collision, lightmap UVs, engine LOD selection and Unreal import/runtime testing are not included.','','See [README.md](README.md), [manifest.json](manifest.json), [asset_registry.json](asset_registry.json) and [all same-camera comparisons](previews/Galli_Parts_v005_AllPairs.png).','']
(R/'ASSET_CATALOGUE.md').write_text('\n'.join(lines))
readme='''# Galli modular import parts v005

Original editable cloud-authored templates offering optional near/distance choices, produced and regressed with Blender **5.2.1 LTS**. No 4.3 fallback was needed. This is a new partial family pack and does not alter or replace v001-v004.

## Contents

- `Galli_Parts_v005.blend`: shared repeated-component editable masters and identity-transform joined exports.
- `exports/`: seven variants, each separate `__LOD0.glb` and `__LOD1.glb`.
- `manifest.json`, `asset_registry.json`, `ASSET_CATALOGUE.md`: exact named references, measured envelopes/triangles/material roles and limitations.
- `source/parts_config.json` and `source/generate_parts.py`: editable dimensions, role palette and authoring program.
- `source/verify_parts.py`: independent binary GLB parser, topology/winding/UV checks and Blender reimport regression.
- `source/build_delivery.py`: catalogue, pair comparisons and portable package construction.
- `previews/`: fourteen original actual-export renders, seven same-camera pair comparisons, overview and all-pairs review sheet.
- `qa/`: source geometry checks, GLB/roundtrip checks, visual review and final regression logs.

## Blender workflow

The `01_EDITABLE_LINKED_MASTERS` collection contains two source roots per part, laid out by variant with LOD0 left and LOD1 right. Repeated identical component meshes are linked. Editing a shared component intentionally changes its linked uses; make it single-user before a local-only shape change. Root placement is an inspection layout, not export placement. The saved viewport opens focused on the selected first editable steel-door source; the sources and export origins remain unchanged.

The hidden `02_SINGLE_MESH_EXPORTS` collection contains each joined part at identity transform and world origin, with no parent. Unhide only the intended export when inspecting it. `90_RENDER_STUDIO` is for previews only and is never included in GLBs. Exported files contain no cameras, lights or support planes. The studio ground visible through the stairhead doorway is not an exported floor.

Edit the config/program and rebuild rather than mutating both joined LOD exports separately. Source geometry uses closed component solids, so adjacent shells may touch or overlap; this is not a watertight CSG-union or animation-ready hinged door rig. No intentionally one-sided surfaces are included.

## Portable rebuild

Use a locally available official Blender 5.2.1 installation. No install or download is performed by these scripts. Run from this folder, replacing `blender` with its executable:

```
blender --background --threads 4 --python source/generate_parts.py
blender --background --threads 3 --python source/verify_parts.py
python source/build_delivery.py
```

`--skip-render` after `--` generates and tests geometry without images. The delivery script requires the per-part render files and passing roundtrip QA. The delivery compositor requires Pillow; modelling/export/verification use Blender's bundled Python. Relative file links and all needed generation sources are included; no absolute tool path is required by the delivered programs. A copy of relevant v003 helper sources is included only as reference/provenance, never executed by the v005 build.

## Import contract

- Metres; identity location/rotation/scale; one mesh object, one mesh resource, one glTF mesh node per GLB. Multiple material-role primitives are intentional and are not a single-draw-call claim.
- Blender +X along the wall, -Y street-facing, +Z up. Pivot is bottom-left nominal opening/part at wall plane Y=0. Projection/roof overhangs are intentional; use exact manifest bounds and do not recenter.
- Standard glTF Y-up export. The exporter bakes the Blender-to-glTF axis basis into positions, retaining an identity node transform. The Blender reimport matches source dimensions/offsets. Unreal import, axis settings and runtime have not been tested.
- Matched LOD0/LOD1 dimensions, envelopes, pivot and material role sets. Separate files are supplied; no automatic engine LOD group or switch distances are authored.
- Near geometry was designed deliberately with small bevels, mouldings and hardware. Distance geometry omits details and reduces cylinder facets; no blind mesh decimation was used.
- All triangle limits are **provisional authoring targets**. The user has not approved a near-player budget. Door LOD1s fit 600 triangles and shopfront LOD1 fits 400; sign 300/stairhead 500 limits are provisional choices, not established engine limits.

## Material and UV status

Only exact approved role names are used: Frame, Glass, Plaster, Trim, Concrete, Metal, Wood and SignFace as needed. Identical roles resolve to shared source materials. No Plastic/tank part was created.

Materials are simple flat-colour role placeholders. Wood has no grain texture. Glass is intentionally opaque dark glazing; it is not production transparent glass. A glass shader assignment needs review in the target renderer. No production shader, PBR texture set or baked normal map is included.

All parts carry UV0. Ordinary component islands can overlap/repeat and are unsuitable as lightmap UVs. SignFace is special: only the front outward -Y quad uses that role, with its entire face mapped to UV0 0..1 left-to-right/upward in Blender. Exported glTF V follows the downward image convention. GLB coordinates, normal direction, full corner coverage and orientation are checked independently.

Collision meshes, lightmap UVs and Unreal tests are **not authored/performed**. Thin geometry remains a closed solid where applicable, but collision/player clearance must still be chosen and verified in-engine.

## Provenance and evidence boundary

Every mesh is original procedural geometry generated in the authorized cloud workspace. No downloads, photos, Google imagery, traced or external meshes, private identities, logos, brands or sign text were used. The program derives its shared-component/export/QA pattern from the user's existing v003 source and is verified on the installed Blender 5.2.1 LTS binary.

All shapes, dimensions, colours, hardware choices and vent positions are **illustrative/unverified**. No observed-target, OSM or survey IDs are assigned. The rooftop stairhead's rear wall is a generic template closure only; real building rear geometry remains unknown. These parts need dated source evidence before use as a claimed reconstruction. Blank signs require user-provided/approved content later.

## QA meaning

Source checks assert budgets, role names, identity transforms, finite UVs, outward manifold closed component shells, nonzero faces and no loose vertices. Independent GLB checks assert one node/mesh, identity transforms, triangle counts, finite positions/UVs/normals, unit normals, face winding, sign mapping and paired coordinate-welded edges. Export seam splits are expected. Contact edges shared by multiple closed components are counted explicitly. Blender roundtrip validates one object, identity transforms and bounds; the editable blend is reopened and linked mesh reuse verified. A visual review covers all fourteen original renders and same-camera comparisons.

The portable ZIP is a byte-preserving local archive. SHA256SUMS.txt covers all packaged files except itself. The archive excludes temporary probes, cache data and previous Blender save backups. No file has been uploaded or published as part of this modelling task.
'''
(R/'README.md').write_text(readme)
# Archive clean portable deliverables only. Leave in-progress/local diagnostics intact.
include=[]
for path in sorted(R.rglob('*')):
 if not path.is_file() or 'delivery' in path.relative_to(R).parts or path.suffix=='.blend1' or path.name=='SHA256SUMS.txt':continue
 rel=path.relative_to(R)
 if rel.parts[0]=='exports' and rel.as_posix() not in {x['glb'] for x in m['parts']}:continue
 if rel.parts[0]=='previews' and path.name.startswith('rooftop_stairhead'):continue
 if rel.parts[0]=='qa' and path.name not in {'source_geometry_qa.json','glb_roundtrip_qa.json','visual_review.json','generate_final.log','generate_all_previews.log','verify_final.log','regression_summary.json'}:continue
 include.append(path)
(R/'SHA256SUMS.txt').write_text(''.join(f'{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(R).as_posix()}\n' for path in include));include.append(R/'SHA256SUMS.txt')
archive=R/'delivery'/'Galli_Parts_v005.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 for path in include:z.write(path,'Galli_Parts_v005/'+path.relative_to(R).as_posix())
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
print(json.dumps({'archive':str(archive),'bytes':archive.stat().st_size,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'files':len(include)}))
