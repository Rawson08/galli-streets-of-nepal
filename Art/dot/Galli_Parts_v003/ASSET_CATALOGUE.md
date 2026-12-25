# Galli v003 — joined import-spec parts

![Actual joined-export previews](previews/Galli_Parts_v003_Overview.png)

Nine optimized whole-part exports. These replace the delivery format for the first priority families; v001/v002 remain editable studies, not compliant substitutes. All dimensions and styles remain illustrative/unverified until bound to survey evidence.

## Exact part references

Reference `asset_id/variant_id` in Markdown. Resolve the file using [manifest.json](manifest.json) or the [partial variant registry](asset_registry.json); do not guess names or replace a differently sized default.

| Part reference | Nominal W × H × D, m | Triangles / limit | Material role slots |
|---|---|---:|---|
| `rolling_shutter/w2p70_h2p70` | 2.70 × 2.70 | 540 / 800 | Frame, ShutterHood, Metal, ShutterSlat |
| `rolling_shutter/w3p00_h2p70` | 3.00 × 2.70 | 540 / 800 | Frame, ShutterHood, Metal, ShutterSlat |
| `window_grill/w1p20_h1p40` | 1.20 × 1.40 | 180 / 400 | Glass, Frame, Bars, Trim |
| `window_grill/w1p60_h1p40` | 1.60 × 1.40 | 204 / 400 | Glass, Frame, Bars, Trim |
| `metal_gate/w2p65_h2p70` | 2.65 × 2.70 | 360 / 600 | Bars, Frame, Metal |
| `balcony_rail/w2p50_h1p00_d0p90` | 2.50 × 1.00 × 0.90 | 384 / 500 | Bars, Frame |
| `parapet/w2p40_h0p80_d0p20` | 2.40 × 0.80 × 0.20 | 24 / 100 | Concrete, Plaster |
| `wall_pillar/w0p30_h3p00_d0p25` | 0.30 × 3.00 × 0.25 | 44 / 100 | Concrete |
| `floor_beam/w3p00_h0p25_d0p25` | 3.00 × 0.25 × 0.25 | 44 / 100 | Concrete |

## Example Markdown assembly instruction

“Use candidate `rolling_shutter/w2p70_h2p70` for the ground opening and candidate `window_grill/w1p60_h1p40` for the upper opening. Position from the dated source with `position_m` and `rotation_deg`; keep `scale: [1,1,1]`. Dimensions unverified, source binding pending, rear unknown.”

Nominal opening pivot: bottom-left at wall plane Y=0. +X runs along the wall, -Y faces the street, +Z is up. Sill/cap/hood overhangs are intentional; exact envelopes and negative offsets are in the manifest. Do not recenter origins. The current window Glass role is opaque dark glazing, ready for engine material assignment.

This file/registry is a size-variant fragment, not a full replacement for the 23-family catalogue. Existing recipe position/date conventions remain unchanged: `position_m`, `rotation_deg`, identity scale, separate evidence binding; month-only dates stay month-only with matching date precision.

## Verified delivery

- Exactly one glTF mesh and one mesh node per GLB; multiple material primitives preserve role slots.
- Each file reimports to exactly one Blender mesh object with identity transforms.
- Every stated triangle budget passes; GLB bounds preserve source offsets within 0.00001 m.
- Source solids are closed/manifold with outward normals, finite vertices, no zero-area faces or loose vertices.
- UV0s are present and finite. They reuse component-level islands; overlapping/repeating UVs are intentional and are not a lightmap unwrap.
- Editable masters retain linked repeated component meshes. Export instances should reuse the entire joined part.
- Collision, lightmap UVs and LOD1 are not included in this first priority export pack. Unreal import, collision and runtime draw calls are not tested.

See [README.md](README.md) for workflow and provenance, and [qa/glb_roundtrip_qa.json](qa/glb_roundtrip_qa.json) for measured results. No external models, photos, Google imagery, logos or private identity data were used.
