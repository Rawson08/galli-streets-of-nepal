---
title: Nepal atlas step 1b project decisions
type: feature
created: 2026-10-11
status: in-review
baseline_commit: NO_VCS
context: []
---

<frozen-after-approval reason="explicit implementation request">

## Intent

**Problem:** Step 1 has incomplete visitor sites, a distorted country outline and an unvalidated vertical preview. The project requires an offline atlas ready for a later game migration.

**Approach:** Retain the real OSM routes and existing attraction footprints, add the chosen places, constrain Nepal's outline to a similarity, and build a road-relative elevation model with executable validation and honest evidence limits.

## Boundaries & Constraints

**Always:** Back up existing outputs first; use the atlas venv by absolute path with Python -I; keep downloads as data in source-specific folders; keep private-zone coordinates out of reports, plots and labels; retain attribution and source hashes. Treat the garbled acceptance text as ±25%, 9–12 km preferred and 8–14 km only if outline constraints force relaxation. Countryside target is 0.004. Butwal relocation is already authorized.

**Never:** Delete files, modify or run the game, write outside tools/atlas and the authorized v6 atlas outputs, invent measured bridge clearances, or claim DEM-derived estimates are surveyed road/deck elevations. The explicitly requested atlas1b_report.md is the project's exception to the output-subdirectory restriction.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|---|---|---|---|
| Placement | Supported geographic point | fwd, inv and elev agree with exported data | Outside coverage raises ValueError |
| Quantization | Float32 game coordinates | Every triangle remains positively oriented | Refuse export or acceptance on folds |
| Crossing | OSM bridge and river intersection | Clearance CSV records source, real estimate, game clearance, and confidence | Missing/invalid evidence stays unresolved |
| Tunnel | Tagged subsurface road | Separate portal-interpolated deck and surface terrain | Report unresolved cover or portal data |

</frozen-after-approval>

## Code Map

- warp.py: positive-determinant ARAP solver and affine mesh API.
- zones.json/build_zones.py: curated sites, city scales and private local configuration.
- boundaries_real.json/corridors_real.json/rivers_real.json: cached OSM geometry.
- fetch_dem.py: pixel-center bilinear Terrarium sampler.
- export_corridors.py: dense points, real widths, exact shared route prefix and migration anchors.
- validate.py: independent geometry, scale, binary, inverse and anchor assertions; plots.

## Tasks & Acceptance

**Execution:**
- [x] Back up scripts, data and report artifacts under out_step1 before overwrites.
- [x] zones.json/build_zones.py: add Sauraha/Rapti/entrance/breeding-centre, Narayani bridge, Lukla, Namche, Tengboche, Kala Patthar and compressed Lumbini monastic area; retain park geometry.
- [x] boundary.py/warp.py: enforce real-country similarity while solving interior metrics, export mesh JSON and binary.
- [x] elevation.py/fetch_dem.py: road-grade integration, local DEM residuals and continuous far-field blend; cache sufficient coverage; disclose competing-road conflicts.
- [x] export_corridors.py: use the vertical API, retain separate bridge/tunnel road decks, document approved anchor migration.
- [x] validate.py: independently assert outline tolerance, folds in both precisions, zone scales, corridor lengths, Kalanki, vertical grades and blended residuals, and export every bridge/river crossing to CSV.
- [ ] README.md and write_report_1b.py: document formula and limitations, generate report plus outline/profile/clearance plots; visually inspect and privacy-check outputs.

**Acceptance Criteria:**
- Given original country geometry, when warped, then Hausdorff deviation from the exported uniform similarity is below 2% of map width.
- Given the revised importance zones, when independently sampled, then effective area scales stay within ±25% and 1:1 cores satisfy both directional scales.
- Given the dense OSM corridors, when measured, then each is 9–12 km or explicitly justified within 8–14 km; shared points including elevation agree exactly.
- Given all source triangles, when evaluated in float64 and quantized float32, then no triangle folds; Kalanki remains within 1e-6 m of its existing anchor.
- Given covered site/city or nearby-road terrain pairs, when queried, then local vertical residuals are preserved at 1:1; far-field relief blends smoothly.
- Given each tagged road crossing, when evaluated, then game clearance equals the documented source-supported real estimate; unavailable true deck evidence is explicitly unresolved rather than asserted factual.

## Design Notes

Fix a narrow mesh strip intersecting Nepal's actual boundary to the same uniform scale as the outer padded rectangle, then solve the interior. Maintain the disk topology and determinant barrier. The outline tolerance is tested independently on dense source segments. Use a global road network height potential so shared Mugling points have one height; grade integration must account for game-space segment length rather than local area scale. Terrain within a local city/site radius or a 300 m road band uses an additive datum plus the unscaled DEM height residual, blending outside that support.

## Verification

Run all atlas scripts with python -I. Independent validate.py acceptance, source SHA256 audit, syntax checks, exported binary equivalence, outside-domain queries and report privacy scan must pass. Rendered plots are inspected visually. Physical deck/river and tunnel-cover correctness is reported only to the confidence supported by DEM and OSM data.

## Spec Change Log

The project's explicit autonomous implementation authorization supersedes the skill's intermediate approval checkpoint and default artifact path. All work remains in the project's requested atlas directories.

2026-10-11 review refinement: nearest-road datums caused terrain seams; source-space bench widths conflicted with exported game widths; boolean structure flags caused abutment steps. Revised the non-frozen design to blend competing road datums continuously, bench in game metres, taper structures and pin model river crossings. KEEP the approved outline, Kalanki, positive-Jacobian disk, site metrics, shared source-node height graph and explicit source-confidence fields. The project's physical 1:1/clearance requirements remain unverified wherever source evidence or overlapping compressed geometry cannot satisfy them.

Review patches: authoritative baked corridor sampling avoids inconsistent ceil counts; park rings split at all mesh edges; full outline splitting certifies the continuous Hausdorff bound; float32 road grades receive independent assertions; countryside receives a geographic, area-weighted soft-target gate. Sub-5mm ordinary same-way knots coalesce with original real stations/OSM metadata and protected landmarks/structures. Reports expose conditioning displacement/sign reversals and full-width overlap failures.

## Review findings and disposition

| Finding | Disposition | Evidence |
| --- | --- | --- |
| Nearest-road Voronoi terrain steps | Fixed continuous compact Shepard datum | Independent bisected seam tests |
| Boolean bridge/tunnel endpoint steps | Fixed continuous endpoint/lateral holes | Every routed structure transition |
| Source-metre bench under game-metre deck | Fixed game-space footprints; conflicting overlaps remain explicitly unresolved | Full-width CSV and independent edge probes |
| Ungated countryside statistics | Fixed geographic coverage and area-weighted gates | validation.json |
| Duplicate corridor sample counts | Fixed authoritative profile arrays and stale-bake assertion | API/export assertions |
| Sparse transformed park rings | Fixed exact mesh-edge splitting and valid-polygon assertion | parks_warped.json |
| Float32 road-grade instability | Coalesce bounded tiny ordinary knots; assert actual stored grades | Profile and shared-prefix validation |
| Unreported DEM conditioning changes | Fixed displacement/RMS/sign counts and proxy wording | Profile stats/plots |
| Surveyed road/deck/river/cutting evidence absent | Unresolved source acceptance; never invent real clearances | CSV source_verified=false |

## Suggested Review Order

- Start with the surface contract, confidence limits and overlap policy.
  [README.md](README.md#L77)
- Inspect continuous road datums and full game-width benches.
  [elevation.py](elevation.py#L209)
- Inspect the outline constraint and float32 fold correction.
  [warp.py](warp.py#L138)
- Inspect authoritative road export and approved anchor migration.
  [export_corridors.py](export_corridors.py#L16)
- Inspect independent geometry, source-confidence and footprint acceptance.
  [validate.py](validate.py#L41), [vertical_checks.py](vertical_checks.py#L24), [terrain_checks.py](terrain_checks.py#L11)
- Inspect published result derivation and privacy checks.
  [write_report_1b.py](write_report_1b.py#L12), [api_checks_1b.py](api_checks_1b.py#L13)
