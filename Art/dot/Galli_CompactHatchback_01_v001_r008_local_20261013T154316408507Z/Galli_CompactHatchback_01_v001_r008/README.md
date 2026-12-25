# Galli Compact Hatchback 01

Original unbadged, right-hand-drive compact hatchback prop for **Galli: Streets of Nepal**. Asset v001, reviewed mesh revision r008. Authored and checked 13 October 2026 in Blender 5.2.1 LTS.

**Open `Galli_CompactHatchback_01_v001_r008.blend`.** The near vehicle is visible at the origin. Distance LODs and collision are in separate hidden collections. The studio/cameras are presentation-only and absent from every game export. Start with `previews/contact_sheet.jpg` and `docs/IMPORT_GUIDE.md`.

## Included

- Editable Blender scene, with grouped coachwork/trim, glass, lamp and cabin meshes
- Three self-contained GLB LODs, retaining independent wheel objects and hub pivots
- Separate 24-triangle, two-part convex collision proposal
- Original PBR materials, UV0, five paint options and reusable linked wheel meshes
- Cut wheel openings, inner wheelhouse backing, stamped body contours, four-door shutlines, bonnet/hatch seams, window seals, mirrors, blank plates, lamp geometry, grille lattice, rims/bolts and shallow tread details
- Simplified visible RHD interior: front seats, rear bench, dashboard, steering wheel, screen, floor shifter and door cards
- Reproducible source/configuration, official-reference notes, QA results and SHA-256 manifests
- Original multi-angle, LOD, paint and interior-study QA renders; no manufacturer photos or textures. Cloud RAM constraints required modest resolution and left visible sampling grain.

## Scale, axes and pivots

Blender uses **metres**, **+X forward**, **+Y left**, **+Z up**. Root is at the vehicle's ground-plane reference, centered laterally. Wheels roll about their local Y axes; separate hub empties sit at each axle center and provide a candidate local Z steering pivot. These are transform pivots, not a driving rig.

Reference body dimensions: **3.530 m length × 1.490 m body width × 1.520 m roof height**; wheelbase **2.380 m**; tracks **1.315 m front / 1.320 m rear**. Reference tyres are 145/80 R13; nominal unloaded radius is calculated as 0.2811 m. Axle centers are artist-positioned within the body at X = +1.140 m and −1.240 m. Shape details and overhang distribution are artist estimates, not measured scans.

The actual complete visual envelope, including mirrors, antenna, protruding blank plate holders and exhaust, is approximately **3.591 × 1.792 × 1.713 m**. These external projections explain its difference from the nominal reference body dimensions. Shallow LOD0 tread geometry extends less than 0.9 mm below the ground reference. Exact imported bounds and hub coordinates are in `qa/roundtrip_report.json`.

## Measured mesh budgets

Counts include all four wheel instances, with no studio or collision:

| Level | Triangles | Mesh objects | Intended use |
|---|---:|---:|---|
| LOD0 | 77,958 | 8 | Near vehicle / hero prop |
| LOD1 | 35,642 | 8 | Middle distance; authored coachwork retained |
| LOD2 | 7,727 | 8 | Distant traffic / background |

Triangle budgets rose during final surface/round-over corrections. These are documented desktop-oriented starting budgets, not a measured mobile or traffic-crowd performance guarantee. Sixteen unique PBR materials are used near the car. Multiple material sections remain; draw-call consolidation/atlasing is a further engine optimization. Wheels share one mesh within each LOD. LOD files are independent assets and do not automatically configure engine switching.

## Materials, paint and UVs

Materials use original constant-factor metal/roughness PBR; no external images, baked manufacturer artwork or hidden texture dependencies. Clearcoat, transmission and IOR use glTF extensions. UV0 is automatically packed per mesh; wheel UVs are reused through linked instances. It is a usable starting layout, not an authored texture atlas, texel-density promise or non-overlapping whole-car lightmap channel. No UV1/lightmap bake is supplied.

Palette: lake blue (default), warm white, silver, brick red and graphite. All paint materials are retained in the Blender file. Swap only the `Paint_…` slot, or use `source/apply_paint.py`; `source/car_config.json` contains the reusable colors. Glass, tyres and trim remain separate. Rebuild/export after choosing a variant; glTF material-variant extension is not used.

## Rebuild and verify

No add-ons or third-party assets are required. With Blender 5.2.1 LTS, run from this package:

```
blender -b --factory-startup -t 4 --python source/build_car.py -- --output /NEW/OUTPUT/DIRECTORY --skip-render
blender -b --factory-startup -t 2 --python source/verify_asset.py
```

The validator reads this package's `exports/` and writes `qa/roundtrip_report.json`. For a rebuilt directory, copy the package's `source/` folder there before validation/rendering. Use a new output directory to preserve this release. `build_car.py` defaults to its parent package if no output is supplied.

To reproduce renders from the saved scene, prefer `BLENDER=/path/to/blender bash source/render_all.sh`, which starts a fresh process per large view. Individual scripts also support direct invocation:

```
blender -b Galli_CompactHatchback_01_v001_r008.blend -t 4 --python source/render_previews.py
blender -b Galli_CompactHatchback_01_v001_r008.blend -t 4 --python source/render_variants_and_lods.py
```

Body dimension and wheelbase/tyre controls are exposed in the JSON. Small adjustments are supported; major proportions still need artist review. In particular, collision, seating clearances, wheel arches and custom lamp forms should be checked after a large change. The script is a reusable model recipe, not an arbitrary-vehicle generator.

## Status and limits

Blender render inspection and GLB re-import are checked. See `docs/QA_AND_LIMITATIONS.md` for exact tests and remaining qualifications. Unreal import, collision response, navigation, physics, drivability, automatic LOD thresholds, Nanite and animation are **not tested**. Doors/hatch are static parts of the body; there is no skeletal mesh, damage system, engine bay, suspension mechanism or functional cockpit. Cabin shapes and optical lamp details are intentionally simplified. Distant LOD2 has visible faceting at close range.

## Provenance and rights

All meshes, material values, preview artwork and source code in this package were created from scratch. The consistent visual family is the 2022-generation Alto K10, documented in official 2022/2023 material and plausible for a 2024 setting. It is an **original unbadged interpretation**, not a licensed replica or an exact factory model. There are no manufacturer logos, model badges, tyre brand marks or real registration numbers. Manufacturer photographs were inspected only as references and are not included, traced as textures, or redistributed.

Removing logos does not by itself clear vehicle-design, trade-dress or other rights. Review suitability and any applicable permissions before commercial distribution. No manufacturer affiliation or endorsement is claimed. See `docs/reference_research.md` for source URLs, dates and the distinction between verified dimensions and artist estimates.
