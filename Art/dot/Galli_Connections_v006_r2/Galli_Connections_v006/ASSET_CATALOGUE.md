# Galli v006: connection and tank-lid corrections

![Before / after](previews/Galli_v006_Connections_BeforeAfter.jpg)

A small corrective batch. All dimensions and arrangements are illustrative and unverified as Butwal observations. Older versions are preserved. The fittings are generic mechanical stand-offs and saddle clamps, not an identification of particular electrical equipment.

| Asset ID | Variant ID | Triangles | Roles |
|---|---|---:|---|
| `utility_pole` | `connected4_h8p0` | 2,548 | Metal, Concrete, Trim |
| `cable_bundle_sag` | `anchorbound_4x24mm` | 2,992 | Plastic |
| `water_tank_ribbed` | `r0p58_h1p45_seated_lid` | 2,888 | Plastic, Metal |

## utility_pole / connected4_h8p0

Concrete shaft and metal crossarm with four generic stand-offs and mechanically seated saddle clamps. Component identity and engineering rating are intentionally unspecified.

- GLB: [exports/utility_pole__connected4_h8p0.glb](exports/utility_pole__connected4_h8p0.glb)
- Actual XYZ envelope: 1.6000, 0.2800, 8.0000 metres.
- Pivot: X0 crossarm left edge, Y0 nominal front wall plane, Z0 shaft base. Shaft centre is X0.8 Y0.13.
- Appearance: constant portable glTF PBR role factors; no weathering maps in this batch. Plastic metallic=0, roughness=0.52.
- Change dimensions by source parameters/rebuild, not nonuniform object scaling. Tank-body snapshot stays fixed in this variant to preserve accepted shape.
- Collision and lightmap UV: not authored. Additional LODs and runtime behaviour: pending.

## cable_bundle_sag / anchorbound_4x24mm

Four parallel 24mm-outer-diameter cables generated from the two poles' named anchors, straight clamped lead-ins and sagging centre spans. Regenerate when layout changes.

- GLB: [exports/cable_bundle_sag__anchorbound_4x24mm.glb](exports/cable_bundle_sag__anchorbound_4x24mm.glb)
- Actual XYZ envelope: 1.3040, 7.0800, 0.6740 metres.
- Pivot: Attachment-specific pivot: first cable start anchor at (0,0,0), spans +Y; sag extends below Z0. This is explicitly not a floor pivot.
- Appearance: constant portable glTF PBR role factors; no weathering maps in this batch. Plastic metallic=0, roughness=0.52.
- Change dimensions by source parameters/rebuild, not nonuniform object scaling. Tank-body snapshot stays fixed in this variant to preserve accepted shape.
- Collision and lightmap UV: not authored. Additional LODs and runtime behaviour: pending.

## water_tank_ribbed / r0p58_h1p45_seated_lid

Original v002 ribbed body with a seated collar/skirt/cap, twelve linked grip ribs, bridge handle and connected outlet. No volume or brand claim.

- GLB: [exports/water_tank_ribbed__r0p58_h1p45_seated_lid.glb](exports/water_tank_ribbed__r0p58_h1p45_seated_lid.glb)
- Actual XYZ envelope: 1.2060, 1.3430, 1.5810 metres.
- Pivot: Bottom-left nominal cylindrical body footprint on Y0 Z0; ribs and outlet overhang bounds.
- Appearance: constant portable glTF PBR role factors; no weathering maps in this batch. Plastic metallic=0, roughness=0.52.
- Change dimensions by source parameters/rebuild, not nonuniform object scaling. Tank-body snapshot stays fixed in this variant to preserve accepted shape.
- Collision and lightmap UV: not authored. Additional LODs and runtime behaviour: pending.

## Referencing and assembly

Use `asset_id` plus `variant_id` in Markdown or machine recipes. Example: “Use utility_pole / connected4_h8p0 at the source-bound pole location; generate cable_bundle_sag between named span_pos_y_01 and span_neg_y_01 anchors.”

See [assembly_recipe.json](assembly_recipe.json). Authoritative transform keys are `position_m`, `rotation_deg` (XYZ Euler) and `scale` (identity). The exported cable is one exact span variant, not a universal stretch-to-fit cable. Update `source/corrections_config.json` and regenerate anchor constraints after moving or rotating either pole. Anchor coordinates are local to each part and are also in GLB extras. Geometry cannot authorize placement against a surveyed source.

`osm_id`, `source_id`, `source_revision`, `survey_date` and `survey_date_precision` remain null. Later survey dates may be YYYY-MM with precision `month` or YYYY-MM-DD with precision `day`; never fabricate a capture day. Candidate visual match and verified source match remain separate.

## QA evidence and limits

- Three GLBs, each one mesh object / one mesh resource, identity object transforms, metres and standard glTF Y-up conversion. No pre-rotation or centimetre prescale.
- Closed outward source shells, finite UV0, no zero-area faces, no loose vertices. UV0 is material UV, not a unique lightmap atlas; disconnected shells can intersect at mechanical joins.
- Default assembly endpoint gap is zero to numerical precision. Straight lead-ins pass through both saddle straps before the sag curve. Alternative count/radius/yaw cases test anchor/curve equations, not a complete engineering system.
- Tank vertex/topology SHA256 matches v002 exactly; UVs/materials and accessory geometry can differ.
- Four identical source cables share a mesh. Two placed poles share one joined whole-part mesh. Engine instancing/batching remains an import verification task.
- No new triangle caps were supplied for poles/cables/tanks. Counts are disclosed, not certified against door/window budgets.
- Blender 5.2.1 roundtrip and render checks do not establish Unreal import, physics, LOD/Nanite performance, electrical safety or structural adequacy.

## Readability

See [close-up sheet](previews/Galli_v006_Closeup_QA.jpg). At 1000px render width, a 24mm diameter spans about 2.0px at 12m orthographic scale and 0.86px at 28m. The distant cable is visibly less stable; lighting, contrast, antialiasing and projection also matter. Do not treat those display scales as validated engine switch distances. A 12mm cable would halve those coverage values, but no thinner variant is automatically substituted here.

## Provenance and reuse

All geometry and previews were procedurally authored for this project. No third-party models, branded designs, downloaded reference imagery or scanned local geometry were used. The included prior_v002 GLBs are our own archived comparison inputs. There is no external attribution obligation identified for these originals; project use, modification and commercial game inclusion are intended. Blender/Python are creation tools rather than incorporated third-party art.

## Backlog

- Clamp-mounted service coil/drop-wire variants, parameterized junction arrangements, lower-detail pole/tank/cable exports.
- Survey-specific utility equipment identities and layouts only after dated visual evidence.
- New/used/weathered wall and shutter materials in the separate v007 batch; optional shutter hardware in v008.
