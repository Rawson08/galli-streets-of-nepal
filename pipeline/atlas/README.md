# Galli: Streets of Nepal — offline atlas step 1b

> **In this repo:** the atlas lives in `pipeline/atlas`, and its outputs go to `<workspace>/_bmad-output/v6/atlas` (`GALLI_WORKSPACE`). `zones.json` is the curated zone list; a private zone is only added when a local, git-ignored `home.json` exists. It is research toward the Nepal-wide map and is not used by the current Butwal build.

All authored code and generated files stay under tools/atlas and the requested v6 atlas outputs. The game is read only. Never delete retired files: move them to <workspace>/todelete. The step-1 scripts, configuration, output directory and report artifacts were copied to tools/atlas/out_step1 before revision. Do not overwrite that backup.

## Rebuild and validation

Use the atlas virtual environment by full path in isolated mode. Scripts explicitly add their locally authored directory; bootstrap.py loads only this venv and disables projection network access. Downloads are untrusted data, never executable code.

```powershell
& 'python' -I 'pipeline/atlas/catalog_sites.py'
& 'python' -I 'pipeline/atlas/build_zones.py'
# Network is needed only for missing cached DEM tiles:
& 'python' -I 'pipeline/atlas/fetch_dem.py' --zoom 11 --country
# Cold source-grid changes require a new solve. Current-grid calibration can resume its checkpoint:
& 'python' -I 'pipeline/atlas/warp.py' --maxiter 80
& 'python' -I 'pipeline/atlas/warp.py' --checkpoint --maxiter 600
& 'python' -I 'pipeline/atlas/elevation.py'
& 'python' -I 'pipeline/atlas/export_corridors.py'
& 'python' -I 'pipeline/atlas/validate.py'
& 'python' -I 'pipeline/atlas/audit_sources.py'
& 'python' -I 'pipeline/atlas/api_checks_1b.py'
& 'python' -I 'pipeline/atlas/write_report_1b.py'
```

Run these in dependency order; finish solving before rebuilding elevation and corridor exports. The solve commands are calibration examples: continue from a checkpoint until all gates pass. To reproduce the current horizontal artifact directly from its calibrated checkpoint, use `warp.py --checkpoint --maxiter 0`, then rebuild elevation/export/validation. Offline rebuilds reuse source caches and omit fetch_dem.py. fetch_osm.py --parse-only can reconstruct the original OSM datasets. build_zones.py resets curated defaults and then applies the approved step-1b choices. Calibration changes should be made afterwards. --diagnostic writes failed results without asserting acceptance; it is never a success check. The old write_report.py is archived step-1 reporting logic and is not the step-1b reporter.

## Horizontal mapping and outline

Projection: WGS84 / UTM 44N (EPSG:32644). Source coordinates are [easting, -northing], game coordinates [x,z], all metres. Distances are UTM grid distances; eastern Nepal has some grid distortion.

warp.py implements fwd(lat,lon) -> (x,z,sqrt(det J)), inv(x,z) -> (lat,lon), and the lazy terrain wrapper elev(lat,lon) -> game_y. Batch fwd_many accepts projected source [easting,-northing], not latitude/longitude. An affine triangle has constant local area scale; singular_values exposes anisotropy. Queries outside the padded source rectangle or its warped image raise ValueError. Elevation coverage is separate and includes Nepal plus the corridor band, rather than all outer padding.

```python
import sys
sys.path.insert(0, 'pipeline/atlas')
from warp import fwd, inv, elev
from elevation import road_elev, Elevation
x, z, scale = fwd(lat, lon)
y_ground = elev(lat, lon)
y_deck = road_elev('red', real_station_m)
```

Scaled ARAP, a positive determinant barrier and guarded Newton steps solve the interior. The real Nepal country boundary comes from its OSM admin_level=2 geometry, selected explicitly as Nepal. The vertices of every triangle touched by 64 m boundary samples are fixed to one similarity; the padded outer rectangle shares the same similarity. Validation splits every original outline segment at every crossed mesh edge. It measures bidirectional vertex-to-polyline Hausdorff deviation and bounds continuous Hausdorff deviation by the maximum difference of paired vertices. Both warped and reference curves are linear between those vertices, so this bound covers unsampled interiors. The tolerance is 2% of game map width. An outline overlay is exported.

Countryside target: 0.004 in the interior. A 3–15 km real-space border transition approaches the outline's uniform metric and absorbs its area budget. This transition and outside-country padding are separately described. Interior background stiffness is 700, core stiffness 150,000. The soft countryside gate requires an area-weighted median within 25% of 0.004 and at least 90% of eligible source area within 50%, with geographic coverage of at least 60% of Nepal; tighter 25% coverage is also reported. All importance-zone cores have the stricter effective higher-priority scale tolerance of ±25%; 1:1 sites also pass in both singular-value directions. Transition cells are not promised an isotropic metric. Narayanghat's town core is overridden by its 1:1 bridge/approach influence and is checked against those effective targets.

Default-background determinant control uses barrier weight 30, compared with 5 in general transition cells and 100 in zone cores. This balances countryside area compression against the anisotropy needed inside a fixed outline. Background directional scales are not independently forced to 0.004.

The mesh remains a triangulated disk with positive Jacobians, manifold edges, Euler characteristic 1 and a simple convex external boundary. These checks establish global injectivity. Float32 game positions are checked independently after bounded precision correction. Kalanki's interpolation face and boundary vertices remain frozen during precision correction.

## Formats

out/warp_mesh.json contains source_xz, game_xz, triangles, target_scale, local_scale, singular_values, outline_similarity and solver/precision metadata. Keep original triangle connectivity for inverse queries; retriangulating game vertices changes the map.

out/warp_mesh.bin is unchanged, little endian:

| Offset | Data |
| --- | --- |
| 0 | Eight bytes ATLAS1 followed by two zero bytes |
| 8 | uint32 vertex count N |
| 12 | uint32 triangle count T |
| 16 | N source float64 [easting,-northing] pairs, 16N bytes |
| 16+16N | N game float64 [x,z] pairs, 16N bytes |
| 16+32N | T uint32 index triples, 12T bytes |

Godot FileAccess.get_double()/get_32() can read it. Source projection and barycentric arithmetic need float64. Quantized game positions have separate no-fold validation. Binary and JSON coordinates are asserted identical.

out/corridors.json stores points_xzy as [x,z,y], with y the road deck/floor. Construct Godot Vector3(x,y,z). segments[].point_range uses inclusive endpoints. real_station_m and game_station_m are dense cumulative horizontal station arrays; real_heights_m is the conditioned inferred road profile, dem_surface_heights_m is raw terrain DEM. Exact shared Mugling points and segments are checked, including their Y values. Road widths, people, buildings and props keep real metre sizes. road_metadata.py shares OSM width/lanes parsing between deck exports and terrain benches. Defaults are 3.2 m lanes plus 0.8 m shoulders each side when OSM has no width.

Ordinary same-way knots closer than 5 game millimetres are coalesced before vertical conditioning/integration; original real cumulative stations, waypoints, structure boundaries and OSM edge metadata remain. A zero-game-length original edge has coalesced_game_edge=true and an aliased inclusive point range. Step 2 should skip deck triangles for that zero-length metadata edge. Shortcut deviation is bounded by 5 mm. This avoids unstable global float32 grades on sub-millimetre knots without changing the warp mesh. Counts appear in elevation_model.json; export consumes the exact baked profile arrays and rejects stale-mesh bakes.

out/parks_warped.json preserves available OSM park geometry and its warped counterpart, splitting exterior and hole rings at every source mesh edge and asserting valid warped polygons. The cached Sagarmatha relation is complete; the cached Chitwan relation identifies the Nawalparasi part. The entire country mesh and DEM remain present, including the rest of Chitwan; that partial relation is not misrepresented as a complete legal park perimeter. NTNC's full Chitwan metadata was located, but its current endpoint did not deliver valid boundary JSON. Its unspecified licence is not assumed to be ODbL.

## Elevation API and formula

Terrarium decoding is h = 256*R + G + B/256 - 32768. DEM.sample uses pixel-center bilinear interpolation with cached neighbouring tile pixels. Zoom 11 is roughly 67 m/pixel at these latitudes. All-Nepal coverage supports the added sites; finer resampling does not create measured surface detail.

There are two surfaces: elev(lat,lon) returns ground/river/terrain, while road_elev(route,real_station_m) returns bridge deck or tunnel floor as well as ordinary road level. A single scalar at one geographic point cannot represent both a bridge deck and the river below it.

For consecutive dense road samples, with real station r, game horizontal station g and the inferred road height H:

DeltaY = DeltaH * DeltaG / DeltaR.

Thus DeltaY/DeltaG = DeltaH/DeltaR. Climb/descent signs survive horizontal compression, without extra slopes from multiplying an absolute DEM height by a changing local area scale. Both routes use one conditioned source-node graph so the shared approach is identical.

H begins with terrain DEM, bridge abutment interpolation and tunnel portal interpolation. A 60 m graph smoothing objective and two-sided Lipschitz envelopes produce a provisional road proxy capped at 12% grade, with bridge lower bounds and exact tunnel proxy floors. That cap is an engineering proxy, NOT proof of the constructed road's grade. Actual road profiles still require measured deck/floor or survey data. Profiles plot raw terrain, inferred real road, and game road separately.

Within 300 real metres of a road, DEM residuals use a continuous blend of road datums:

Ynear(p) = DEM(p) + D(p).

D(p) = sum(w_i * (Y_i-H_i)) / sum(w_i), where i ranges over all road segments within 900 real metres. Each segment supplies its continuously projected, interpolated datum. With c(t)=3t²-2t³, clipped to [0,1], w_i=(1-c(d_i/900))/(d_i²+10^-12)². This compact Shepard kernel becomes interpolatory at the road. Its weights vanish continuously at the support edge. Picking one nearest road instead would cause height jumps at hairpin Voronoi boundaries. Overlapping compressed roads impose incompatible datums: blending introduces a measured bias relative to any single road, exposed in validation. The 300–900 m influence fades with cubic smoothstep into local patches/far-field relief.

Ordinary beds use their full exported width in GAME metres. Each ordinary segment contributes a projected deck height and footprint f_i=1-c((d_game-width_i/2)/2). The bench target B is weighted by f_i/(d_game²+10^-12)² and its strength is max(f_i). Terrain blends to B with a 2 game-metre outer fade. Bridge/tunnel holes taper over min(20 m,10% of source structure length) at ends and over 20 source metres laterally. Every declared bridge/river crossing has an additional continuous 10 source-metre hole, preserving its model river clearance. This removes boolean steps at abutments/portals. Tunnel interior cover is preserved; portal transitions are reported separately.

Road center beds meet decks. Full-width ordinary road footprints can overlap at different heights after compression, so the blended terrain cannot meet both decks everywhere. road_footprint_checks.csv measures both edges of 700 ordinary samples and records unresolved bends/overlaps for step-2 spacing and structural geometry. terrain_continuity.json checks road-reference switches and every structure endpoint. These limitations are part of acceptance, not silently excluded successes.

Inside city/site cores away from road influence:

Ylocal(p) = Yanchor + DEM(p) - DEM(anchor).

Overlapping patch supports share a constant datum so blending neighbouring city/temple patches cannot introduce a false core height gradient. Core extent follows the horizontal zone footprint; transition_m uses cubic smoothstep. Far field is Yfar = (DEM-H_Kalanki)*0.004. This is a terrain model for step-2 baking, not surveyed vertical reconstruction.

Road influence takes priority in overlapping city/site bands. Exact unscaled rises on horizontally compressed roads would multiply their grades by the inverse horizontal scale; the two requirements cannot hold simultaneously there. Local off-road height differences remain unscaled. Gorge/cliff ordering is checked, with nearest-road residual bias exposed where multiple datums blend. Longitudinal road rises are compressed to retain conditioned proxy grades. Float32 road storage gets its own grade check with a one percentage point quantization margin and a count of increments rounded to zero.

Bridge data contain no measured metric deck/clearance tags. DEM endpoint clearance estimates are explicitly source-unverified. Where the estimate is below 3 m, a provisional deck uplift and approach influence keep model rivers beneath bridges; conditioning can raise the deck further. This is recorded, never called a real measured clearance. validate.py asserts preservation of the declared model clearance and exports all crossings plus bridges without mapped rivers to bridge_river_clearances.csv. Source clearance acceptance remains false until actual metric evidence is supplied. Tunnel and cutting results go to tunnels_cuttings.csv; no OSM cutting tags means no invented tagged-cutting inventory.

## Butwal migration and privacy

Butwal relocation was approved on 2026-10-11. out/anchor_alignment.json records current and new anchors, their independent deltas, the global atlas rotation and the migration formula. Translate an anchor by new-old to line that anchor up. Rebuild the rest of the existing 0.3-scale city spacing through its original inverse projection/lens and fwd; separate north/east deltas do not define one rigid city transform. Kalanki stays exact. No migration was performed in the game.

zones.json, the mesh and the local step-1 backup contain derived private-zone data. Keep them local. Reports and plot labels never include its coordinate. The local-scale heatmap masks the whole public Butwal box at neutral city scale, avoiding a mask that reveals the private center. Distribution needs a separate privacy decision.

## Sources

OSM: © OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright . Country/roads/rivers/places come from the cached Geofabrik Nepal extract: https://download.geofabrik.de/asia/nepal.html . Incomplete relations remain explicitly marked.

DEM: AWS Terrain Tiles / Mapzen, https://registry.opendata.aws/terrain-tiles/ . SRTM/GMTED2010 courtesy USGS; NASA/NGA. Retain the cached upstream attribution.md and source-specific redistribution caveats. No blanket CC0 or ODbL claim is made for elevation. New tiles each have their own folder under dl/dem_terrarium_step1b_20261011, with URL, timestamp, byte count and SHA256 sidecar. audit_sources.py checks every cached source hash.
