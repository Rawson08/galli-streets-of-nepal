# Galli v005: authored near/distance import parts

Seven new template variants, fourteen GLBs. The two LODs are optional authoring choices, not a required replacement for the approved earlier pack. All dimensions and designs are illustrative and unverified. These are original procedural models, not source-bound reconstructions.

![LOD0 overview](previews/Galli_Parts_v005_Overview.png)

## Exact references

| Part reference | Nominal metres | LOD0 triangles / provisional limit | LOD1 triangles / provisional limit | Roles |
|---|---|---:|---:|---|
| `steel_house_door/w1p00_h2p20` | 1.00 × 2.20 | 1724 / 2500 | 304 / 600 | Frame, Metal |
| `wood_house_door/w1p00_h2p20` | 1.00 × 2.20 | 1788 / 2500 | 364 / 600 | Wood, Metal |
| `shop_glass_front/w3p00_h2p70` | 3.00 × 2.70 | 1500 / 2200 | 216 / 400 | Glass, Frame, Metal |
| `signboard_frame/w1p00_h0p55` | 1.00 × 0.55 | 584 / 1300 | 72 / 300 | Metal, SignFace, Frame |
| `signboard_frame/w2p00_h0p55` | 2.00 × 0.55 | 628 / 1300 | 84 / 300 | Metal, SignFace, Frame |
| `signboard_frame/w3p00_h0p55` | 3.00 × 0.55 | 672 / 1300 | 96 / 300 | Metal, SignFace, Frame |
| `roof_stairhead/w2p40_h2p70_d2p80` | 2.40 × 2.70 × 2.80 | 968 / 2200 | 144 / 500 | Trim, Plaster, Concrete, Metal |

## Shape and LOD decisions

- Steel door: pressed-style raised panel borders, lever, lock plate, hinges and close-range rivet/kickplate detail. LOD1 keeps frame, leaf, broad panel borders, lever/lock and hinge thickness.
- Wood door: framed two-panel leaf with inset mouldings and hardware. LOD1 keeps broad stiles/rails and panel borders, removing the fine mouldings and collars.
- Aluminium-style shopfront: fixed glazing, transom and a right-hand door leaf with pull. LOD1 retains all glazing planes and structural frame/door thickness; fine glazing beads, hinge bodies and sill ridge are omitted.
- Sign frames: 1/2/3 m width, 0.55 m height. Closed frame, rear struts and closed face panel. LOD1 removes the fine lip and fasteners. The SignFace role belongs only to the street-facing front quad.
- Stairhead: generic hollow shell with a real front doorway, roof slab and a vent-cover motif. LOD1 retains wall/roof thickness, doorway surround, threshold and vent backing; individual louvers and minor trim are omitted. No interior stairs or floor infill are authored. Its rear wall is generic and does not establish a real building rear.

## Pair contract

Each pair has the same nominal dimensions, exact bounding envelope, bottom-left pivot, wall plane and role names. Blender axes: +X along the wall, -Y street-facing, +Z up. glTF uses standard Y-up coordinates; roundtrip conversion is checked, Unreal conversion is not. No LOD distances, engine LOD group, performance estimate or approved near-player budget is claimed.

## Sign UV contract

The only SignFace surface is the outward -Y front, mapped to the complete UV0 square: source U increases left-to-right, V upward. glTF flips V into its specified downward image convention. Both the source corners and exported GLB positions/normals/UVs are verified. Back and edges use Metal. Signs are blank, with no logos or text.

## Verification and limits

Every GLB has one node and one mesh resource; role materials remain multiple primitives. Transforms are identity, units are metres, and roundtrip bounds match source within 0.00001 m. Source component solids are manifold/outward with no zero-area faces. Independent GLB triangle checks verify winding, unit normals and no unpaired coordinate-welded edges. Touching/intersecting closed assembly shells and UV/material seam splits are intentional.

UV0s other than SignFace use repeated component islands and may overlap; they are not lightmap UVs. Glass is opaque role-placeholder shading. Production shaders, material variants, textures, collision, lightmap UVs, engine LOD selection and Unreal import/runtime testing are not included.

See [README.md](README.md), [manifest.json](manifest.json), [asset_registry.json](asset_registry.json) and [all same-camera comparisons](previews/Galli_Parts_v005_AllPairs.png).
