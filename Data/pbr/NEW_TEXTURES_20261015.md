# New CC0 road / footpath PBR sets (2026-10-15)

All from Poly Haven. Licence: **CC0 1.0** (public domain) - https://polyhaven.com/license
Raw 2K downloads (alb.jpg, nrm.jpg = OpenGL normal, arm.jpg = AO/Rough/Metal, info.json with authors + dimensions)
were fetched with `Tools/fetch_polyhaven.py` into `Data/pbr_src/<name>/`.
Prepared maps in `Data/pbr/<name>/` use exactly the `Tools/make_pbr.py` conversion: `alb.png` (sRGB RGB),
`nrm.png` (green flipped GL -> DirectX), `rough.png` (L, = ARM G channel). 2048x2048, same as the other pbr_src-based sets
(road_damaged_2 etc.). `index.json` was NOT edited; because each set has a pbr_src/info.json, running
`make_pbr.py <names>` would regenerate identical files and add the index entries below.

| name | source | authors | size_m | albedo mean RGB | rough mean |
|---|---|---|---|---|---|
| asphalt_04 | https://polyhaven.com/a/asphalt_04 | Jenelle van Heerden, Sergej Majboroda | 4.04 | 134,130,126 (medium grey) | 0.93 |
| asphalt_pit_lane | https://polyhaven.com/a/asphalt_pit_lane | Dimitrios Savva | 2.0 | 66,59,53 (dark warm grey) | 0.83 |
| concrete_pavers | https://polyhaven.com/a/concrete_pavers | Amal Kumar | 1.92 | 103,94,83 (grey) | 0.89 |
| concrete_pavement | https://polyhaven.com/a/concrete_pavement | Charlotte Baglioni | 1.8 | 127,116,102 | 0.86 |
| brushed_concrete_2 | https://polyhaven.com/a/brushed_concrete_2 | Dario Barresi, Dimitrios Savva | 2.5 | 117,105,90 | 0.83 |

index.json entries to add (size_m = Poly Haven real-world dimensions):
```
"asphalt_04":         {"dir": "Data\\pbr\\asphalt_04",         "size_m": 4.04},
"asphalt_pit_lane":   {"dir": "Data\\pbr\\asphalt_pit_lane",   "size_m": 2.0},
"concrete_pavers":    {"dir": "Data\\pbr\\concrete_pavers",    "size_m": 1.92},
"concrete_pavement":  {"dir": "Data\\pbr\\concrete_pavement",  "size_m": 1.8},
"brushed_concrete_2": {"dir": "Data\\pbr\\brushed_concrete_2", "size_m": 2.5}
```

## Recommendation per slot

- **Road (main highways, Traffic Chowk): `asphalt_04`.** Medium-grey, fine aggregate, uncracked, with soft lighter
  dusty blotches - the closest match to the sun-bleached Mahendra/Siddhartha Highway surface. Better than asphalt_02 (visible
  cracks). The blotches repeat visibly at 4 m tiling, so break it up with a macro-variation/world-noise lerp; if it reads
  too light next to the survey photos, multiply albedo ~0.85. Dusty tan margins and dark patch repairs are not in the
  texture - add them as edge/decal blends (tan from dry_ground_01 or sandy_gravel, patches from asphalt_pit_lane).
- **RoadMinor (town lanes): `asphalt_pit_lane`.** Darker, coarser, older-looking surface with light scuffs but no
  heavy cracking - reads as worn/patched lane asphalt. Alternative for the worst lanes: road_damaged_2 (already in project).
- **Footpath: `concrete_pavers`.** Grey I-shaped/"dog-bone" interlocking (zig-zag edge) concrete pavers with dirt in
  the joints - the exact paver type used on Butwal footpaths; neutral grey unlike the brown interlocking_concrete_pavers.
  Alt for plain slab sections: `concrete_pavement` (grey rectangular concrete slabs, clean joints).
- **Kerb: `brushed_concrete_2`.** Plain cast-concrete with pitting and stains; scale UVs to kerb size and desaturate
  slightly (source is a bit warm). Yellow/black painted kerbs: lerp albedo to paint colour with a vertex/UV-band mask
  (no CC0 painted-kerb scan exists).
- **Road-marking wear mask:** no CC0 standalone marking-grime mask found on Poly Haven or ambientCG (ambientCG Road006/
  Road007/Road011A have markings baked into whole road materials, not usable as masks). Suggest: drive marking wear
  with the asphalt rough/alb luminance or a tiled noise.

## Other candidates reviewed (not downloaded)
Asphalt: asphalt_01/03/07, road_damaged_clean (too brown), clean_asphalt (too dark/blue, too clean), tarred_gravel
(dark with large white chips), asphalt_06 (beige), ambientCG Road012A / Road015A (CC0, neutral grey, decent backup for Road).
Pavers: patterned_concrete_pavers (wave pattern, too light/busy), pavement_06 (brown brick-like), concrete_pavement_02.
