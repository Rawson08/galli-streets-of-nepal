# Four illustrative assembly recipes

These are local part-layout examples only. Metres, +X along front, +Y inward, +Z up, front -Y, identity scale. No building, road, source or surveyed placement is implied. Existing files are referenced, not copied or rebuilt.

## rcc tiled band

Existing 3 m shutter between 0.30 m RCC posts, with a ceramic-faced beam band.

- post_left: `galli_v003 / wall_pillar / w0p30_h3p00_d0p25 / BASE / null`; position_m `[0, 0, 0]`; rotation_deg `[0, 0, 0]`; scale `[1, 1, 1]`.
- post_right: `galli_v003 / wall_pillar / w0p30_h3p00_d0p25 / BASE / null`; position_m `[3.3, 0, 0]`; rotation_deg `[0, 0, 0]`; scale `[1, 1, 1]`.
- tiled_band: `galli_v003 / floor_beam / w3p00_h0p25_d0p25 / BASE / null`; position_m `[0.3, 0, 2.75]`; rotation_deg `[0, 0, 0]`; scale `[1, 1, 1]`.
- shutter: `galli_v004 / rolling_shutter / w3p00_h2p70 / LOD0 / null`; position_m `[0.3, 0, 0]`; rotation_deg `[0, 0, 0]`; scale `[1, 1, 1]`.

An illustrative front-bay kit recipe, not a completed facade/building or structural design. Small gaps/overlaps are declared model assembly choices, not surveyed joints.

## glass acp commercial

Reuse the framed v005 glass front with transom and door; add an ACP-look beam band and fictional sign.

- glass_front: `galli_v005 / shop_glass_front / w3p00_h2p70 / LOD0 / null`; position_m `[0, 0, 0]`; rotation_deg `[0, 0, 0]`; scale `[1, 1, 1]`.
- acp_band: `galli_v003 / floor_beam / w3p00_h0p25_d0p25 / BASE / null`; position_m `[0, 0, 2.7]`; rotation_deg `[0, 0, 0]`; scale `[1, 1, 1]`.
- fictional_sign: `galli_v005 / signboard_frame / w3p00_h0p55 / LOD0 / null`; position_m `[0, -0.04, 2.97]`; rotation_deg `[0, 0, 0]`; scale `[1, 1, 1]`.

ACP is a surface treatment on the existing beam, not separately modelled cladding thickness/fixings. Glass is opaque. The sign mount is a visual placement; no engineer-approved attachment or interior is inferred.

## old brick timber windows

Reuse the v007 opening wall and insert the sole new timber-window pair at its matching opening pivot.

- brick_wall: `galli_v007 / wall_window_opening / w1p60_h1p40 / BASE / new`; position_m `[1, 0, 0.9]`; rotation_deg `[0, 0, 0]`; scale `[1, 1, 1]`.
- timber_window: `galli_world_v002 / timber_window / w1p60_h1p40 / LOD0 / null`; position_m `[1, 0, 0.9]`; rotation_deg `[0, 0, 0]`; scale `[1, 1, 1]`.

Old is a styling theme only, not an age diagnosis. Wall geometry is the existing plaster-role carrier with a new brick-look material. Opening clear size is 1.6 x 1.4 m; whole wall envelope 3.6 x 3.2 m. No local traditional identity, surveyed rear or interior is invented.

## pastel residential grille balcony

Reuse v007 opening wall, matched v004 grille-window pair and the existing v003 balcony rail.

- pastel_wall: `galli_v007 / wall_window_opening / w1p60_h1p40 / BASE / new`; position_m `[1, 0, 0.9]`; rotation_deg `[0, 0, 0]`; scale `[1, 1, 1]`.
- grille_window: `galli_v004 / window_grill / w1p60_h1p40 / LOD0 / null`; position_m `[1, 0, 0.9]`; rotation_deg `[0, 0, 0]`; scale `[1, 1, 1]`.
- balcony_rail: `galli_v003 / balcony_rail / w2p50_h1p00_d0p90 / BASE / null`; position_m `[0.55, 0, 0]`; rotation_deg `[0, 0, 0]`; scale `[1, 1, 1]`.

The projecting rail is an illustrative reusable part. Balcony slab/platform, access, drainage and structural support are not supplied by this recipe and must not be inferred. Rear/interior remain unknown.

Material assignments are separate explicit overrides in material_assignments.json, not invented frozen-index presets. For an authored LOD pair use the exact same package/variant and the LOD0/LOD1 listed in its recipe. BASE resources have no invented LOD1. No switch distances are authored. The new timber identity is resolved by the supplied local registry fragment, not by the unchanged r4 index.
