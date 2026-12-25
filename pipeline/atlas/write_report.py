try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# atlas-1: report only measured acceptance results; never serialize private centers.
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bootstrap
import json,math
def write():
    root,out,report=bootstrap.ROOT,bootstrap.OUT,bootstrap.REPORT
    v=json.loads((report/'validation.json').read_text(encoding='utf8'));c=json.loads((out/'corridors.json').read_text(encoding='utf8'));m=json.loads((out/'warp_mesh.json').read_text(encoding='utf8'));cfg=json.loads((root/'zones.json').read_text(encoding='utf8'));a=json.loads((out/'anchor_alignment.json').read_text(encoding='utf8'));dem=json.loads((out/'dem_manifest.json').read_text(encoding='utf8'));manifest=json.loads((out/'source_manifest.json').read_text(encoding='utf8'))
    assert v['pass'],'Refusing to publish a success report for failed validation'
    api=json.loads((report/'api_checks.json').read_text(encoding='utf8')) if (report/'api_checks.json').exists() else None
    api_note=f"Warm API benchmark over 1,000 named-waypoint queries: forward {api['fwd_mean_us']:.1f} µs, inverse {api['inv_mean_us']:.1f} µs on this machine. Out-of-domain queries raise ValueError; script syntax and report privacy scans pass." if api else ''
    rows='\n'.join(f"| {r['id'].title()} | {r['real_m']/1000:.3f} | {r['game_m']/1000:.3f} | {r['game_m']/r['real_m']:.5f} |" for r in c['routes'])
    zones='\n'.join(f"| {z['zone']} | {z['target']:.3f} | {z['scale_min']:.4f}–{z['scale_max']:.4f} | {z['directional_min']:.4f}–{z['directional_max']:.4f} | PASS |" for z in v['zone_interiors'])
    alignment='\n'.join(f"| {name} | {value['translation_current_to_atlas_xz'][0]:.3f} | {value['translation_current_to_atlas_xz'][1]:.3f} | {value['offset_m']:.3f} |" for name,value in a['modules'].items())
    bg=v['background_country_scale'];bounds=json.loads((out/'boundaries_real.json').read_text(encoding='utf8'))['data']['features'];incomplete=sum(not b.get('geometry') for b in bounds)
    text=f'''<!-- atlas-1 -->
# Galli: Streets of Nepal — Nepal atlas step 1

Offline atlas artifacts and validation are complete. No game code or game data was modified, and Godot was not launched. the playtest-corrected red and purple routes replace the old single invented corridor in these exports only. Mugling and the entire approach from Kalanki are shared exactly.

## Results

| Route | Real OSM road km | Game road km | Average horizontal distance ratio |
| --- | ---: | ---: | ---: |
{rows}

Both routes meet the 9–12 km acceptance range. The approximate 250 km / 0.04 calibration applies to purple; the real route via Pokhara is longer and therefore needs a lower average scale to fit the same drive length. Distances use UTM grid metres and densely sampled warped geometry, rather than straight waypoint chords. Road waypoint positions are snapped to connected OSM nodes; OSM city/place points are exported separately when available.

- Mesh: {v['vertices']:,} vertices, {v['triangles']:,} triangles over a padded Nepal rectangle.
- Float64 flipped triangles: **{v['flipped_triangles']}**; minimum determinant **{v['jacobian_min']:.9g}**.
- Float32 game-position flipped triangles: **{v['float32_game_flipped_triangles']}**; minimum determinant **{v['float32_game_min_det']:.9g}**.
- Every importance-zone interior meets its effective target within ±25%. All 1:1 site cores also meet that tolerance in both singular-value directions.
- Inverse roundtrip: maximum **{v['inverse_roundtrip_max_m']:.9g} m** over 600 deterministic random interior samples.
- Binary/JSON equivalence: PASS. Kalanki anchor error: **{v['kalanki_anchor_error_m']:.9g} m**.
- Single simple convex boundary, manifold edges and Euler characteristic 1: PASS. With positive affine triangle determinants, the continuous mesh maps the disk injectively; no hidden overlapping sheet is accepted.
- Source SHA256 audit: {len(manifest['files'])} cached files, PASS.

Background country compression is a soft objective: target {bg['target']:.4f}, measured median {bg['scale_median']:.5f}, 10th–90th percentile {bg['scale_p10']:.5f}–{bg['scale_p90']:.5f}. The ±25% assertion covers the explicitly defined importance-zone interiors. It does not claim exact isotropic scale in transition rings, the default countryside or the fixed outer padding. Large attractions need space, so those cells absorb distortion; directional values remain available in the mesh. These are prototype extents, not surveyed UNESCO property boundaries.

Some city pockets are strongly anisotropic even when their area scale passes. The directional ranges below expose this directly; the atlas does not promise uniform 0.1 length scaling along every city street. Step 2 needs road curvature/spacing checks in those pockets, while preserving real object sizes and site modules. {api_note}

## Plots and distance table

- [Real versus warped Nepal, with coloured importance zones](atlas/nepal_real_vs_warped.png)
- [Local-scale heatmap](atlas/local_scale_heatmap.png)
- [Both corridors and labelled road waypoints](atlas/corridors_waypoints.png)
- [Per-waypoint real/game cumulative and leg distances](atlas/waypoint_distances.csv)
- [Machine-readable acceptance statistics](atlas/validation.json)

The private zone has no labelled marker, coordinate or center in this report, the distance table, or plot annotations. The heatmap suppresses the whole public Butwal city box at neutral city scale to avoid revealing the center through its scale bump or a home-shaped mask. Numeric validation still checks it fully. Its local center was reused from the existing home configuration; `zones.json` and the derived mesh must remain private local data.

## Sources and licences

OSM country/admin boundaries, major highways, corridor network, places and rivers come from the [Geofabrik Nepal PBF](https://download.geofabrik.de/asia/nepal.html), cached under `tools/atlas/dl/geofabrik_nepal_20261011/`. **© OpenStreetMap contributors, ODbL 1.0**; [licence and attribution](https://www.openstreetmap.org/copyright). Raw ref/name/lane/width/bridge/tunnel/layer tags are retained. The Nepal country boundary assembled successfully. {len(bounds):,} relation records were retained; {incomplete} lack complete polygon geometry, principally cross-border extract fragments, and carry member references and an explicit incomplete status. No invented boundary joins are substituted.

Elevation is [AWS Terrain Tiles / Mapzen Terrarium](https://registry.opendata.aws/terrain-tiles/): **{len(dem['tiles'])} tiles at zoom {dem['zoom']}**, covering a 5 km band around both routes. Cached under `tools/atlas/dl/dem_aws_terrarium_20261011/`. Attribution: Mapzen; SRTM/GMTED2010 data courtesy of USGS; NASA/NGA. The [upstream attribution and source-specific terms](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) are cached with the tiles, including the SRTM redistribution caveat. Elevation is not labelled ODbL or blanket CC0. At this latitude, zoom 11 pixels are about 68 m; resampling does not create surveyed surface detail.

The existing six game UNESCO module footprints, Swayambhu temple core, Lumbini sacred garden, Chitwan and Sagarmatha visitor cores, and the private zone core define 1:1 attraction zones. Lumbini and visitor-core circles are curated prototype extents. Full national-park 1:1 coverage is unresolved and is not silently represented as completed.

Every source has its own folder, URL/retrieval timestamp/byte count/SHA256 sidecar. Scripts are locally authored outside download folders; downloaded PBF, polygon, Markdown attribution and PNG files are parsed only as data. Packages are installed only in `tools/atlas/.venv`. The local GLM helper was attempted for routine provenance drafting but its configured providers were unavailable; no model-generated geography was used.

## Method and parameters

Projection: WGS84 / UTM 44N (EPSG:32644), source coordinates `(easting, -northing)`, game `(x,z)`, metres. UTM 44N is used across Nepal for one continuous frame; the eastern country has a small grid-distance distortion. A dyadic triangulated grid refines around corridors and zones, down to 64 m near small cores and 128 m near sites/towns/hills. Country cells are up to 8,192 m.

The scaled ARAP objective fits each triangle Jacobian to `target_scale * closest proper rotation`, plus a shifted log-determinant barrier. A cold build uses twenty homotopy stages from a uniform map; a resume uses five calibration stages, and a checkpoint finishing pass uses the final targets directly. Sparse Laplacian assembly and a projected positive-semidefinite exact local Hessian provide the Newton solve. Route-length gradients and their rank-two curvature term target 10.4 km on both routes; final distances are independently measured with denser 40 m samples. Backtracking rejects any trial whose determinant is at or below {m['determinant_floor']:.1g}. Background barrier weight is {m['barrier_mu']}, importance-core barrier weight {m.get('core_barrier_mu',60)}, core stiffness multiplier 100,000, and 1:1 site shape multiplier {m.get('site_arap_multiplier',1)}. The outer rectangle is fixed at scale {m['boundary_scale']}, yielding a convex boundary. This finishing run caps iterations at {m.get('max_iterations_per_stage',180)} per stage; passing geometric acceptance is the criterion, not a claim of a globally optimal ARAP solution.

The float32 precision guard moved {m.get('precision_guard',{}).get('moved_vertices',0)} vertices by at most {m.get('precision_guard',{}).get('max_displacement_m',0):.6f} m to open numerical slivers. Boundary and Kalanki interpolation vertices are frozen. Both the resulting float64 mesh and its float32 game-position representation are checked independently; failed precision correction refuses export.

Sites take priority over hills, towns and cities. Cities target 0.1; towns 0.15; hills 0.2. Corridor targets: red {cfg['corridor_scale']['red']}, purple {cfg['corridor_scale']['purple']}; 4.5 km core band, 3.5 km smooth fade. The shared road receives the larger corridor target. Zone transitions use cubic smoothstep. Overridden city/town cells are validated against the effective higher-priority target, rather than two contradictory scales.

Local scale returned by `fwd` is `sqrt(det J)`; it is constant within an affine triangle. At mesh edges the one-sided determinants are positive; a single derivative is not defined across that edge. Singular values are recorded separately so directional stretch is visible. Sites are checked in both directions.

| Zone | Target | Area-scale interior range | Directional scale range | Result |
| --- | ---: | --- | --- | --- |
{zones}

## Existing game anchors

Kalanki is placed exactly at the current `btl_highway.py`/road-data start anchor. The atlas is rigidly rotated by **{m['rotation_rad']:.9f} rad ({math.degrees(m['rotation_rad']):.5f}°)** to point the Butwal north vector along the old connection. A rigid transform cannot also preserve the old Kathmandu–Butwal separation while keeping the requested real corridors and local scales. The required module translations are explicit:

| Existing module anchor | Translation x (m) | Translation z (m) | Offset magnitude (m) |
| --- | ---: | ---: | ---: |
{alignment}

`out/anchor_alignment.json` includes exact old/new anchor positions. Red terminates at the north Siddhartha stub; purple at the east Mahendra trunk stub past Milan Chowk. Each is derived from the current game graph and inverse city projection. These are anchor relocations; the existing 0.3-scale city spacing must be rebaked to the atlas field, not merely translated.

## Game consumption — step 2

`warp.py` provides `fwd(lat,lon) -> (x,z,local_scale)` and `inv(x,z) -> (lat,lon)` using barycentric queries; source Delaunay and an inverse STRtree make queries independent of country-mesh size. No network is used after caching. `out/warp_mesh.json` is Godot-loadable; `warp_mesh.bin` has an `ATLAS1` header and documented little-endian float64 arrays and uint32 triangle indices. See `tools/atlas/README.md` for byte offsets and isolated-Python commands.

1. Bake Terrain3D regions per area on a game-space grid through `inv`, sample the cached DEM, and apply the vertical curve below. Keep `World.ground_y` integration, dynamic collisions and region streaming in step 2.
2. Feed Road Generator from `corridors.json` and per-segment road classes, real widths, lanes, bridge/tunnel flags and raw OSM tags. `points_xzy` means `[x,z,y]`; reorder to Godot `Vector3(x,y,z)`. Width defaults use 3.2 m lanes plus 0.8 m shoulders on each side. Road widths, buildings, people and props retain real sizes.
3. Place relocatable modules through `fwd` and rebuild surrounding city roads/spacing. Use the recorded anchors and retain the shared Mugling graph node. Apply content thinning in compressed cells, keeping named attractions and POIs.
4. Carve rivers and enforce downhill water levels, as in the Terrain3D preview. Grade road benches and handle bridge/tunnel elevation separately.

Elevation decode: `h = 256*R + G + B/256 - 32768`. Vertical scale: `v(s) = max(0.001, s*(0.8+0.2*sqrt(s)))`; heights: `y = y_datum + (h-h_datum)*v(s)`. This preserves 1:1 vertical scale at sites, gives about 0.0863 in cities and 0.1779 in hill zones. The floor keeps distant relief visible. In anisotropic cells and across changing scales, local multiplication alone does not guarantee road slopes: step 2 must smooth datums, cap the vertical factor against the minimum singular value where necessary, grade surfaces and verify driving clearances. Exported DEM road heights are an unbenched preview, not a playtested road profile.

## Open questions

- Confirm the curated city/hill/town extents and the proposed Lumbini sacred-garden footprint.
- Decide which visitor/attraction areas in Chitwan and Sagarmatha should be 1:1; full park footprints would add very large distances and change the atlas budget.
- Confirm the documented Butwal module relocation before step 2 migrates game systems and missions.
- Decide whether the private zone remains local-only in distributed atlas data.
- Verify the remaining road snap offsets and the Chitwan turnoff with local knowledge; POIs off the main carriageway are kept separate rather than introducing invented roads.
- Default-country scale is a soft objective, with measured values above. If near-0.001 compression is required across every background cell, further boundary/area design is needed rather than weakening fold or attraction validation.

## Files

All authored code and data are under `pipeline/atlas`: `bootstrap.py`, `fetch_osm.py`, `fetch_dem.py`, `build_corridors.py`, `build_zones.py`, `warp.py`, `export_corridors.py`, `validate.py`, `audit_sources.py`, `write_report.py`, `README.md`, `requirements-lock.txt`, `zones.json`, the source cache, venv and generated `out/` files. Plots, distance CSV and validation/API JSON are under `<workspace>/_bmad-output/v6/atlas`. This report is the explicitly requested `<workspace>/_bmad-output/v6/atlas1_report.md`. Authored scripts do not delete files; experimental generated output was overwritten in place.
'''
    destination=Path(gp("@ws/_bmad-output/v6/atlas1_report.md"));destination.write_text(text,encoding='utf8')
    (report/'atlas1_report.md').write_text(text.replace('(atlas/','('),encoding='utf8')
    print('atlas-1 report written; private coordinate withheld')
if __name__=='__main__':write()
