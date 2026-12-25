# Galli modular import parts v005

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
