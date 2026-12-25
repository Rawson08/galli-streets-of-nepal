# Galli v006 connected cables and seated tank lid

Three corrected whole-part assets with editable source and an anchor-based example assembly. The original v002 assets remain unchanged. All dimensions and designs are generic illustrations, without a surveyed building or equipment identity.

## Delivered parts

| Filename in exports | Triangles | Material roles |
|---|---:|---|
| `utility_pole__connected4_h8p0.glb` | 2,548 | Metal, Concrete, Trim |
| `cable_bundle_sag__anchorbound_4x24mm.glb` | 2,992 | Plastic |
| `water_tank_ribbed__r0p58_h1p45_seated_lid.glb` | 2,888 | Plastic, Metal |

Counts come from `../manifest.json`. No category triangle budgets have been agreed for these assets, so these are disclosed counts, not budget passes. Only one authored geometry level is delivered; there are no LOD variants or switch distances.

- Pole: an 8 m shaft and 1.6 m crossarm with four generic stand-off and saddle-clamp assemblies.
- Cable bundle: four 24 mm diameter cables. Straight clamped sections pass beneath both straps before entering a cubic Hermite span with a zero-endpoint-derivative quartic sag term. This is a visual curve, not an engineering catenary model.
- Tank: the exact v002 body vertex coordinates and polygon topology are retained, with a newly seated collar, lid, handle and outlet. The nominal body radius is 0.58 m and height is 1.45 m; ribs, lid and outlet extend the overall bounds. Body geometry preservation does not mean preserving the prior material appearance or UV layout.

## Import and placement

Each GLB has one mesh object/resource with identity transforms. Material primitives may be multiple; joined surfaces are not necessarily welded together. Preserve the origin and material assignments when importing.

Authoring units are metres. Blender axes are +X along the crossarm/wall, +Y inward and along the demonstrated span, +Z up; -Y is street-facing. glTF export converts to Y-up. Let the importer perform its axis and unit conversion once, then check dimensions and orientation.

Use `../assembly_recipe.json` for the two poles and their cable bundle. Each instance uses singular `position_m`, `rotation_deg` and unit `scale`. The span origin is its first start anchor, not its bounding-box centre. Pole and tank origins remain the authored local origins; manifest bounds include projecting details. Do not re-centre any part.

Named pole attachment anchors are the source of cable endpoints. `span_pos_y_01` through `04` and `span_neg_y_01` through `04` identify the appropriate clamped end positions. Transform these local anchors with their pole instances, then place the cable using the recipe. The recipe is for the pole-and-span assembly; tank placement is independent.

## Regeneration and reuse

Editable master: `../Galli_Connections_v006.blend`. Generator/config: `../source/generate_corrections.py` and `../source/corrections_config.json`. The tank-body snapshot and original before-view GLBs are packaged beside the generator.

If supports move, rotate, change height, or change cable count/radius, regenerate the cable shape from the named anchors. Do not stretch the exported span to force a fit. Keep the source inputs together and generate to a new output folder with Blender 5.2.1 LTS:

```sh
blender --background --factory-startup --python source/generate_corrections.py -- --output /path/to/new-output --config source/corrections_config.json
```

The generator rebuilds from configuration, not manual edits in a `.blend`. It clears its working scene and writes generated outputs. Its variant IDs are currently fixed for the delivered four-cable, 24 mm, 8 m-pole configuration; assign distinct IDs and update the recipe before publishing a different variant. The preserved tank body is fixed to radius 0.58 m and height 1.45 m; its snapshot is not procedurally resized by the tank ribs/segments settings.

The final source inventory records 85 component objects using 23 shared component meshes. The four identical default cable paths share one source mesh, and both demonstration pole instances share the joined pole mesh. Each exported whole part remains a separate GLB. Individually changed cable paths may need distinct meshes.

## Materials and verification

Plastic is approved, with metallic 0 and roughness 0.52. Concrete, Metal and Trim are the other used roles. Materials use constant glTF PBR factors; no external or baked texture maps are supplied. UV0 is present, but shared component islands may overlap. No unique atlas or lightmap UV channel is claimed.

The source report passes basic topology, positive shell orientation and finite UV checks for the delivered geometry. Read-only GLB inspection confirms one mesh and node, identity transforms, normal/UV0 attributes, and counts matching the manifest. Plastic factors and recipe anchor positions were independently cross-checked. Independent Blender 5.2.1 LTS re-import passes for all three parts: one object/mesh, identity transforms, finite positions/normals/UV0, near-unit normals, preserved anchor extras and zero recorded bounds error. The saved master reopens, and its shared pole/cable meshes and preserved tank-body snapshot are verified. Revised clamp, full-assembly and lid-detail views were inspected. Evidence: `../qa/glb_roundtrip_qa.json` and `../qa/reviewer_contract.json`.

Three varied count/radius/yaw/position cases test curve and anchor equations. They do not establish that every possible variant mesh has been built or validated. Separate or intersecting closed shells do not establish a boolean-unioned solid or collision-ready object.

Collision, lightmap preparation, Unreal import/runtime testing and engine integration are not performed. No electrical, structural, pressure-vessel or other engineering certification is implied. Source identifiers, revision and survey dates remain null; do not bind these examples to an actual building without separate evidence.

## Resolved during review

The revised pack corrects grip-rib rotation offsets and seats the ribs on the outer lid skirt below the tapered cap, carries cables through both saddle straps, shares the four identical source cable meshes, and places both displayed pole bases at ground level. These corrections were rechecked in source and the relevant revised views. No blocking issue remains in the inspected correction scope.
