# Galli joined modular parts v003

Nine whole-part assets for assembling illustrative Butwal-inspired facades: two shutters, two windows, a gate, a balcony rail, a parapet, a pillar and a floor beam. The manifest records 2,320 triangles across the nine LOD0 parts, all within their assigned budgets. Independent GLB inspection and Blender re-import confirm that each GLB contains one joined mesh object and one mesh resource; multiple material primitives are allowed. Joining does not mean all surfaces are welded into one connected shell.

The editable master preserves reusable component geometry. Exported parts are joined and optimized for placement as whole parts. Earlier v001 and v002 packs are multi-object study kits and exceed this pack's budgets; they are separate deliverables, not evidence that v003 meets the requirements.

## Coordinates and placement

- Authoring units are metres. Nominal dimensions describe the asset, not a measured site.
- Blender axes: +X runs along the wall, -Y points toward the street, and +Z points up.
- Part origin: bottom-left of the opening or part on the wall plane at Y=0. Do not centre the geometry or move its origin to its bounding-box centre.
- Object translation and rotation must be zero; object scale must be one. Shape and placement offsets belong in vertex coordinates.
- Importers may convert glTF axes or metre units to their native conventions. Apply this conversion once. Check a known nominal width and the wall-plane pivot before assembling a facade.
- Protruding frames, rails, hoods and slabs may extend outside the opening or beyond Y=0. Bounding-box dimensions therefore need not equal the nominal opening width.

## Approved material roles

Frame, Glass, Bars, ShutterSlat, ShutterHood, Plaster, Trim, Concrete, Metal, Wood, SignFace.

Use these semantic roles for material replacement. Keep the assignments after joining. Multiple material primitives do not imply multiple mesh objects. Wood and SignFace are reserved palette roles and are unused in these nine exports. Glass is a dark opaque placeholder; author the desired transparent glass material during integration.

UV0 is present on the source exports and delivered GLBs. Its islands are reused across component instances and may overlap across the joined part. It is suitable as a starting surface-material UV set, not a verified unique texture atlas or lightmap unwrap.

## Delivered parts

Exact filenames and triangle counts below are copied from `manifest.json`. Dimensions are nominal width × height, then depth where specified, in metres. Counts cover the full joined part, summed across material primitives.

| GLB filename in exports | Nominal metres | Triangles | Budget |
|---|---|---:|---:|
| `rolling_shutter_w2p70_h2p70.glb` | 2.70 × 2.70 | 540 | 800 |
| `rolling_shutter_w3p00_h2p70.glb` | 3.00 × 2.70 | 540 | 800 |
| `window_grill_w1p20_h1p40.glb` | 1.20 × 1.40 | 180 | 400 |
| `window_grill_w1p60_h1p40.glb` | 1.60 × 1.40 | 204 | 400 |
| `metal_gate_w2p65_h2p70.glb` | 2.65 × 2.70 | 360 | 600 |
| `balcony_rail_w2p50_h1p00_d0p90.glb` | 2.50 × 1.00 × 0.90 | 384 | 500 |
| `parapet_w2p40_h0p80_d0p20.glb` | 2.40 × 0.80 × 0.20 | 24 | 100 |
| `wall_pillar_w0p30_h3p00_d0p25.glb` | 0.30 × 3.00 × 0.25 | 44 | 100 |
| `floor_beam_w3p00_h0p25_d0p25.glb` | 3.00 × 0.25 × 0.25 | 44 | 100 |

The 100-triangle parapet budget is a pack-assigned limit; the supplied contract did not set a parapet family limit. All other family limits follow the supplied specification.

Only LOD0 is delivered. LOD1 is deferred; the optional future goal is approximately 25% of LOD0 triangles where silhouette and structure permit. Collision and dedicated lightmap UVs are not authored.

### Nominal sizes and overhangs

- Window sills extend 0.04 m left and right and 0.04 m below the opening. Total envelope widths are 1.28 m and 1.68 m; envelope height is 1.44 m.
- The gate fills a nominal 2.65 m opening with 0.006 m edge clearance at each side, yielding a 2.638 m mesh envelope width. Its pivot stays at the nominal opening origin.
- The parapet wall is nominally 2.40 × 0.80 × 0.20 m. Its cap extends 0.02 m left and right, 0.035 m front and rear, and 0.055 m above the wall. Overall envelope is 2.44 × 0.855 × 0.27 m.
- Shutter guides and hood project toward the street. The shutter envelope depth is 0.21 m. The balcony rail extends 0.90 m toward -Y and contains no floor slab.

See manifest bounds for every part. Keep these offsets rather than re-centering by the envelope.

## Import checklist

1. Use the final manifest to select the required whole-part GLB. Do not combine it with a similarly named earlier study asset by accident.
2. Import while preserving the asset origin and material assignments. Avoid automatic geometry re-centering.
3. Inspect the resulting hierarchy and resource counts. Expect one joined mesh object and one mesh resource per GLB; material slots or primitives may be multiple.
4. Check the nominal width in metres, converted to the destination's units, and verify orientation and bottom-left wall-plane pivot. Place two neighboring parts to check a consistent seam.
5. Inspect normals, glass, frame depth, thin rails and material assignments from both sides. Confirm UV0 is available for the intended surface materials.
6. Set up collision, lightmap UVs and engine-specific materials as needed. Then test an assembled facade in the target engine before production use.

Unreal import, gameplay, collision, lighting, performance and engine validation have not been run as part of this documentation task. No engine-ready certification is implied.

## Source and rebuild

- Editable Blender master: `Galli_Parts_v003.blend`
- Generator and dimensions: `source/generate_parts.py`, `source/parts_config.json`
- Inventory and source QA: `manifest.json`, `qa/source_geometry_qa.json`
- Actual joined-export previews: `previews/`

This delivery was generated with Blender 4.3.2. The editable master has 156 component objects backed by 33 shared component mesh resources. `01_EDITABLE_LINKED_MASTERS` contains the arranged authoring components; `02_SINGLE_MESH_EXPORTS` contains the joined whole parts, hidden in the saved viewport. Only the joined exports are required to have identity transforms. The preview studio is not part of the exported assets.

For a config-driven rebuild, work in a copy of the pack, then run from that copy's root with Blender 4.3.2 on the command path:

```sh
blender --background --factory-startup --python source/generate_parts.py -- --output . --config source/parts_config.json
```

The generator clears its Blender scene, constructs shared primitives from the config, creates UV0, bakes local component transforms into one mesh per part, checks source geometry, exports GLBs, renders previews and saves the master. The command overwrites that copy's generated files. `--skip-render` omits new preview renders.

A generator rerun does not read manual changes from the saved `.blend`. Keep manual authoring edits in a separate copy and rejoin/re-export them using the documented contract, or implement the intended changes in the generator/config before rebuilding. Edits to a shared component mesh can affect several linked instances. Do not flatten the only editable copy. Re-run all checks after a change.

## Verification status

Reviewed 2026-10-13 UTC. Source geometry QA and independent GLB structure plus Blender 4.3.2 re-import checks pass for all nine parts. Evidence is in `qa/source_geometry_qa.json`, `qa/glb_roundtrip_qa.json` and their logs. These checks are not target-engine validation.

| Check | Evidence and status |
|---|---|
| Exact inventory and triangle budgets | Final manifest: nine LOD0 parts, 2,320 triangles; every part within its assigned budget |
| One object and mesh per export | All nine GLBs have exactly one mesh and one node; Blender re-import produces one mesh object each |
| Identity exported transforms | Asserted before export; GLB transform checks and Blender re-import pass |
| Metres and placement convention | Scene unit scale 1 m; nominal dimensions and offsets reviewed against source/config |
| UV0, normals and material roles | GLB attributes present; role names match source; source UVs finite in 0–1; cross-component UV overlap is intentional |
| Source topology | No non-manifold edges, zero-area faces or loose vertices reported; separate closed shells have positive signed volumes |
| Shared editable components | 156 component objects and 33 shared mesh resources recorded in manifest |
| Roundtrip dimensions | All nine return to the source bounds; recorded maximum error 0 m at a 0.00001 m tolerance |
| Saved editable master | Reopened successfully; nine joined export objects found with zero locations and unit scale |
| LOD1, collision, dedicated lightmap UVs | Not authored in this delivery |
| Unreal import and runtime testing | Not run |

The topology checks do not establish a boolean-unioned solid or collision suitability. Components may be separate, touching or intersecting closed shells. No target-engine material, lighting or performance check is implied.

## Provenance and limitations

The reviewed generator creates original procedural geometry from numeric primitive definitions. The manifest lists no third-party assets, and the source contains no external asset imports or image textures. No copied imagery, logos, personal identity material, site-survey data or third-party uploads are included. Dimensions and design matches are illustrative and unverified against an actual site. No assertion of architectural, structural or survey accuracy is made.

Asset creation and downstream integration are separate steps. The delivery does not itself publish, upload or integrate assets into another service or project. Read `docs/QA_REVIEW.md` for the source/report review and verification limits.

## Opening the master

Open `Galli_Parts_v003.blend`. Editable source parts are in `01_EDITABLE_LINKED_MASTERS`, arranged in a grid at positive Y. Select a master root and use Frame Selected to inspect it. Joined export objects are at the origin in the hidden `02_SINGLE_MESH_EXPORTS` collection; show one at a time to avoid overlapping previews. Do not move export origins.
