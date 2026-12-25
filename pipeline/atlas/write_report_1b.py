"""Generate the project's step-1b report from final validated artifacts."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bootstrap
import json,math

def read(path):return json.loads(path.read_text(encoding='utf8'))
def report():
    v=read(bootstrap.REPORT/'validation.json');api=read(bootstrap.REPORT/'api_checks_1b.json')
    audit=read(bootstrap.OUT/'source_manifest.json');align=read(bootstrap.OUT/'anchor_alignment.json')
    cfg=read(bootstrap.ROOT/'zones.json');vert=v['vertical'];outline=v['outline_constraint'];bg=v['background_country_scale']
    assert api['api_pass'] and api['publication_privacy_pass'] and audit['source_hashes_pass']
    # Detailed positive claims below are emitted only with corresponding gates.
    # Background failures remain reportable; physical source confidence is false.
    assert vert['model_pass'] and v['geometry_model_pass'],'Finish model/geometry checks before publishing positive claims'
    assert v['scale_targets_all_pass'] and outline['pass'] and all(r['pass'] for r in v['corridors'].values())
    features=read(bootstrap.REPORT/'vertical_feature_checks.json')
    assert all(r.get('above_road',True) for r in features),'Do not report hillside ordering that failed'
    lines=['# Galli: Streets of Nepal — Nepal atlas step 1b','',
           'Project decisions dated 2026-10-11. Offline atlas revision; the game was neither edited nor run. Step-1 scripts, configuration, output data and report artifacts were backed up to `tools/atlas/out_step1/` before overwrites. No files were deleted.','',
           f"**Result:** {'Geometry and provisional-model checks pass.' if v['pass'] else 'Acceptance is incomplete; see the failed gates below.'} Real elevation acceptance remains **unverified**. Geometry, source confidence and physical road-footprint limitations are separate results.",'',
           '| Check | Final result |','| --- | --- |',
           f"| Red corridor | {v['corridors']['red']['game_km']:.6f} game km / {v['corridors']['red']['real_km']:.3f} real km |",
           f"| Purple corridor | {v['corridors']['purple']['game_km']:.6f} game km / {v['corridors']['purple']['real_km']:.3f} real km |",
           '| Corridor range | Both 9–12 km; no 8–14 km relaxation |',
           f"| Folds | {v['flipped_triangles']} float64; {v['float32_game_flipped_triangles']} float32 |",
           f"| Zone cores | All {len(v['zone_interiors'])} within ±25% of effective targets; 1:1 site singular values also within ±25% |",
           f"| Kalanki error | {v['kalanki_anchor_error_m']:.3g} m |",
           f"| Inverse error | {v['inverse_roundtrip_max_m']:.3g} m maximum, 600 independent samples |",
           f"| Shared approach | Exact shared Mugling geometry, metadata and road elevations: {v['shared_mugling_and_prefix']} |",
           f"| Source audit | SHA256 and byte counts pass for {len(audit['files'])} cached source files |",
           f"| API/privacy/syntax | Pass; {api['zone_centres_tested']} zone centres tested without publishing the private centre |",'',
           '## Sites and parks','',
           'The whole parks are no longer 1:1. Added public 1:1 cores cover Sauraha village, its Rapti visitor riverbank, the Sauraha entrance, the elephant-breeding-centre footprint, the actual Narayani bridge, Lukla runway/town, Namche Bazaar, Tengboche monastery and the Everest view from Kala Patthar. Lumbini’s sacred garden remains 1:1; the surrounding monastic zone targets 0.06. The private local core remains validated with its location withheld.','',
           '| Public added/updated core | Nominal target | Effective target range | Footprint | Achieved core area-scale range |','| --- | --- | --- | --- | --- |']
    stats={s['zone']:s for s in v['zone_interiors']}
    for z in cfg['zones']:
        if z.get('private') or not (z.get('owner_step1b') or z['id'].startswith('Lumbini')):continue
        s=stats[z['id']];foot=f"{z['radius_m']:.0f} m radius" if z['shape']=='circle' else 'OSM footprint plus documented buffer'
        lines.append(f"| {z['id']} | {z['scale']:g} | {s['effective_target_min']:.4f}–{s['effective_target_max']:.4f} | {foot} | {s['scale_min']:.4f}–{s['scale_max']:.4f} |")
    lines+=['','Higher-priority 1:1 sacred-garden influence overrides part of the Lumbini monastic footprint; its effective target therefore exceeds the nominal 0.06 there.']
    lines+=['',
           'The rest of both parks remains in the country mesh and Nepal-wide DEM with compressed background/transition scales. Sagarmatha’s cached OSM perimeter is present. The cached Chitwan relation identifies only the Nawalparasi part; its export is explicitly labelled partial. This does not remove the rest of Chitwan terrain. A complete legal park perimeter still needs a usable, licensed source. [NTNC full-park metadata](https://geoportal.ntnc.org.np/layers/ntnc%3AChitwan_National_Park/metadata_detail) was located, but its endpoint did not return valid boundary JSON and its licence is unspecified.','',
           '## Nepal outline and countryside','',
           f"The outline uses one similarity: scale **{outline['similarity']['uniform_scale']:g}**, rotation **{outline['similarity']['rotation_rad']:.9f} rad**, translation **[{outline['similarity']['translation_xz'][0]:.6f}, {outline['similarity']['translation_xz'][1]:.6f}] game metres**. Internal points receive their zone metrics. The padded external rectangle retains the same similarity.",'',
           f"Bidirectional outline-vertex/polyline Hausdorff deviation is **{outline['hausdorff_m']:.6f} m**. The certified continuous Hausdorff upper bound is **{outline['continuous_hausdorff_upper_bound_m']:.6f} m**, or **{100*outline['continuous_hausdorff_upper_bound_m']/outline['map_width_m']:.5f}%** of the **{outline['map_width_m']:.3f} m** map width, below the 2% limit. Validation splits every original outline edge at every mesh crossing, so it covers bends missed by the solver’s 64 m boundary samples.",'',
           '![Warped outline over uniformly scaled real Nepal](atlas/outline_overlay.png)','',
           f"Countryside targets **0.004**. A 3–15 km real-space border transition absorbs the area needed for the recognisable outline. Eligible interior background covers **{100*bg['coverage_country_fraction']:.2f}%** of Nepal (**{bg['source_area_km2']:.0f} km²**). Its area-weighted p10/median/p90 are **{bg['area_weighted_p10_median_p90'][0]:.6f} / {bg['area_weighted_p10_median_p90'][1]:.6f} / {bg['area_weighted_p10_median_p90'][2]:.6f}**. **{100*bg['area_fraction_within_25_percent']:.2f}%** of that area is within ±25% and **{100*bg['area_fraction_within_50_percent']:.2f}%** within ±50%. The explicit soft-background gate ({bg['gate']}) **{'passes' if bg['pass'] else 'FAILS'}**. Zone cores retain their stricter ±25% gate.",'',
           'All triangles have positive determinants, including float32 game coordinates. The mesh is a manifold disk with Euler characteristic 1 and one simple convex external boundary, establishing global injectivity. JSON and binary coordinates/connectivity are identical. The precision guard repairs quantized folds locally while freezing Kalanki and the outline strip.','',
           '## Approved Butwal migration','',
           'The approved relocation. `out/anchor_alignment.json` is the machine-readable step-2 contract. Values below are game x/z metres.','',
           '| Anchor | Existing x, z | New x, z | Translation delta x, z |','| --- | --- | --- | --- |']
    for name,a in align['modules'].items():
        if not name.startswith('Butwal'):continue
        pair=lambda p:f'{p[0]:.6f}, {p[1]:.6f}'
        lines.append(f"| {name} | {pair(a['current_game_xz'])} | {pair(a['atlas_xz'])} | {pair(a['translation_current_to_atlas_xz'])} |")
    lines+=['',
           f"Atlas rotation is **{align['atlas_global_rotation_rad']:.9f} rad**. For an anchor, `new = old + delta = fwd(lat,lon)`. These are independent anchor deltas, not one rigid city transform. Rebuild all existing 0.3-scale city vertices through their original inverse projection/lens and the new `fwd`; then use `elev` for ground or `road_elev` for road decks. Kalanki stays fixed. No game migration was performed.",'',
           '## Elevation model and evidence','',
           '`warp.elev(lat,lon)` and `elevation.elev(lat,lon)` return ground/river/terrain Y. `road_elev(route,real_station_m)` returns the distinct road deck or tunnel floor. A bridge and its river need two surfaces. The Nepal-wide Terrarium DEM is zoom 11, approximately 67 m/pixel here; it is terrain elevation, not a road/deck survey. [Terrain Tiles source](https://registry.opendata.aws/terrain-tiles/).','',
           'For dense road samples, `ΔY = ΔH_proxy × Δgame_station / Δreal_station`, hence `game_grade = conditioned_proxy_grade`. The source-node network is shared before conditioning and integration. A 60 m graph regularizer and Lipschitz envelopes cap the provisional proxy at 12%, with bridge lower bounds and tunnel portal interpolation. This cap is an engineering assumption; it does not prove the playtest’s “real grade plus margin” requirement.','',
           '| Route | Double grade error | Float32 grade error | Float32 max grade | Conditioning max/RMS change | Raw proxy sign reversals |','| --- | --- | --- | --- | --- | --- |']
    for r in vert['profiles']:
        lines.append(f"| {r['route']} | {r['grade_error_max']:.3g} | {100*r['float32_grade_error_max']:.4f} percentage points | {100*r['float32_max_abs_grade']:.4f}% | {r['conditioning_max_height_change_m']:.2f} / {r['conditioning_rms_height_change_m']:.2f} m | {r['conditioning_raw_sign_reversals']} |")
    lines+=['',
           'The profile plots show raw terrain, conditioned engineering proxy and game deck separately. Conditioning can change raw DEM sign; preserved climbs/descents are those of the conditioned proxy. Float32 grades use a one percentage point quantization margin; tiny increments rounded to zero are counted in `validation.json`.','',
           'Ordinary same-way centreline knots closer than 5 game millimetres are coalesced to avoid sub-millimetre float32 grade artefacts. Landmark and structure boundaries stay protected. Original real stations and OSM edge metadata remain; a coalesced zero-game-length source edge aliases a retained point range. The shortcut deviates at most 5 mm in game space. Counts are in `elevation_model.json`.','',
           '![Real DEM/proxy and game road profiles](atlas/road_elevation_profiles.png)','',
           'Within 300 real metres, ground is `DEM + D`, where `D` is a compact continuous Shepard blend of all nearby road datums `Yroad − Hproxy`. The kernel is `(1 − smoothstep(d/900))/(d² + 10^-12)²`. The influence fades from 300 to 900 m. Off-road city/site cores use `Yanchor + DEM − DEM(anchor)`; overlapping local patches share a constant datum. Far-field relief is `(DEM − H_Kalanki) × 0.004`. Full formulas and precedence are in `tools/atlas/README.md` and `out/elevation_model.json`.','',
           'Ordinary-road benches use full GAME-metre widths with a 2 m outer fade. Continuous abutment/portal tapers and river-crossing holes preserve structural terrain. Nearby roads with incompatible compressed datums blend rather than form discontinuous height seams. Exact unscaled city rises and preserved road grades cannot both hold on the same horizontally compressed road; road bands take priority. Exact 1:1 heights against every overlapping road reference are similarly incompatible.','',
           f"The continuous blended residual check has maximum error **{vert['nearby_blended_residual_error_max_m']:.3g} m**; nearest-road datum bias can reach **{vert['nearest_road_datum_bias_max_m']:.3f} m**. This bias is disclosed, not called exact local-road reconstruction. Named Siddhababa, Mugling, Benighat and Daunne river probes remain below their inferred road, and checked hillsides remain above; signed residuals and biases are in `vertical_feature_checks.json`.",'']
    terrain=vert['terrain_checks'];foot=terrain['road_footprints'];seam=terrain['continuity']
    lines+=[f"Continuity checks bisect **{seam['voronoi_boundaries']}** road-reference switches and probe **{seam['structure_endpoints']}** structure endpoints: maximum height difference **{seam['max_height_difference_m']:.3g} m** across at most **{seam['max_probe_separation_m']:.3g} source metres**. Of **{foot['edge_probes']}** ordinary full-width edge probes, **{foot['consistent_within_1m']}** meet the deck within 1 m; **{foot['unresolved_overlap_or_bend_probes']}** remain unresolved, maximum error **{foot['max_ground_deck_difference_m']:.3f} m**. The CSV identifies every sample for step-2 spacing, abutments and structure geometry.",'',
           '## Bridges, tunnels and cuttings','',
           f"Inventory: **{vert['bridge_ways']} bridge ways**, **{vert['river_crossings']} mapped bridge/river crossings**, **{vert['bridges_missing_river']} bridges without mapped river intersections**. No cached bridge contains a measured metric deck/clearance elevation. OSM `layer` gives relative ordering, not metres. [OSM layer documentation](https://wiki.openstreetmap.org/wiki/Key:layer). All crossings plus missing-waterway bridges appear in [bridge_river_clearances.csv](atlas/bridge_river_clearances.csv).",'',
           f"For each crossing, the CSV retains the raw DEM endpoint clearance estimate, explicit provisional uplift, conditioned model clearance, game deck/river Y, model-preservation error and source confidence. **{vert['bridge_provisional_uplifts']} bridge ways** need provisional uplift where the raw estimate is below 3 m. The 3 m floor is a modelling placeholder, not a real surveyed clearance. All active model crossings remain above their rivers, maximum preservation error **{vert['bridge_model_clearance_error_max_m']:.3g} m**; **actual real-clearance acceptance remains false**.",'',
           '![Every mapped bridge/river clearance](atlas/bridge_clearances.png)','',
           'Nagdhunga’s tunnel floor is an unverified linear interpolation between DEM portal estimates. Interior ground remains above the floor with its model cover preserved; portal blending changes are reported separately. `tunnels_cuttings.csv` contains both corridor copies. No OSM cutting tags exist on these routed segments, so there is no invented tagged-cutting inventory. Broad gorge/cliff probes do not certify engineered cut faces, which are below this DEM’s resolution.','',
           '## Artifacts and review','',
           '- `tools/atlas/out/warp_mesh.json` and `.bin`: final affine warp and inverse connectivity; keep derived private data local.',
           '- `tools/atlas/out/corridors.json`: dense `[x,z,y]` road deck points, real widths, structure flags and profile station arrays.',
           '- `tools/atlas/out/elevation_profiles.npz` and `elevation_model.json`: elevation API bake and explicit confidence/assumptions.',
           '- `tools/atlas/out/anchor_alignment.json`: approved step-2 anchor transforms.',
           '- `tools/atlas/out/parks_warped.json`: exact mesh-edge polygon transforms and source-scope labels.',
           '- `atlas/validation.json`, `api_checks_1b.json`, `terrain_continuity.json`, clearance/footprint/tunnel CSVs and plots: executable-check evidence.',
           '- `tools/atlas/spec-atlas1b.md`: implementation scope and review order.',
           '',
           'Independent review found and corrected nearest-road datum seams, boolean structure steps, source/game bench-width mismatch, duplicate sampling logic, sparse park-perimeter transforms and missing float32-road/countryside gates. Conditioning displacement and sign changes are now reported. All Python execution used the atlas venv by full path with `-I`. New DEM tiles each occupy their own download folder with provenance/hash sidecars. Reports and plot labels omit the private coordinate; the public Butwal heatmap box is masked.','',
           '## Remaining open questions','',
           '1. Which measured road/deck/river elevations and as-built tunnel/cutting data should replace the provisional DEM proxy? Until then, real grades, true bridge clearances and cut faces cannot be certified.',
           '2. For the identified overlapping full-width road footprints, should step 2 separate bends locally or use retaining walls/bridge geometry? The CSV makes the affected stations reviewable.',
           '3. In overlapping city/site and compressed-road bands, is the documented road-grade priority and continuously blended datum acceptable? Strict simultaneous 1:1 road rises and real grades require changing horizontal compression there.',
           '4. Can a complete, licensed Chitwan perimeter be supplied or approved from a working source? Terrain coverage is already present; the cached legal perimeter is partial.','']
    target=bootstrap.REPORT.parent/'atlas1b_report.md';target.write_text('\n'.join(lines),encoding='utf8')
    print('atlas-1b report written; real elevation/source acceptance explicitly unresolved')
if __name__=='__main__':report()
