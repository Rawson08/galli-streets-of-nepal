# Butwal data — Galli: Streets of Nepal

> **In this repo:** this is the Butwal map package, built by [`pipeline/butwal`](../pipeline/butwal/) (`build_package.py`) from OpenStreetMap and free DEMs. The vector files, PNG grids, metadata and validation reports are tracked. The float grids (`terrain*/*.npy`), `roads_graph.json` (120 MB) and `terrain_fabdem/package/` are git-ignored and come from the data pack (`python scripts/setup_content.py datapack`). The game currently builds from the **FABDEM** variant: see [`terrain_fabdem/`](terrain_fabdem/) and `Data/terrain_source.json`. Credits and licences: [CREDITS.md](CREDITS.md). OSM data is ODbL; FABDEM is CC BY-NC-SA 4.0.

Built with Python only, at 1:1 horizontal and vertical scale. Target era: **2024**. This is a source-backed modelling package, **not a measured 1m survey or a certified complete historical snapshot**. Read validation/checks.json before generating collisions or traffic.

## Frame and formats

UTM 44N, EPSG:32644, metres. Corrected Traffic Chowk origin: 27.7019 N, 83.4662 E, UTM (743189.963, 3066615.064)m. Local x east, y north, z up. Heights are approximate ALOS EGM96 orthometric elevations, with zero vertical offset. All JSON and GeoJSON metadata includes this frame/origin.

GeoJSON follows RFC 7946 longitude/latitude geometry; roads include orthometric z. Engine metre coordinates are supplied in centreline_local_m, footprint_local_m, geometry_local_m, surface_geometry_local_xyz_m and position_local_m. Project angular geometry before using it as engine metres.

| File | Format / meaning |
|---|---|
| terrain/core_height_m.npy | Float32 [6520, 4668] vertices, 1m spacing |
| terrain/outer_height_m.npy | Float32 [2397, 2096] vertices, 4m spacing; includes core fallback |
| terrain/*_height16.png | Unsigned 16-bit grayscale; min/max in matching metadata |
| terrain/*_water_mask.png | 0 dry, 1 Tinau flow, 2 canal/perennial low flow |
| terrain/*_water_surface_m.npy | Float32 water elevation; NaN on dry ground |
| terrain/*_extent_mask.png | 255 inside exact geographic extent, 0 padding |
| terrain/*_core_mask.png | Core-resolution precedence |
| terrain/*_hillshade.png | Visual aid |
| roads.geojson | Every OSM highway class, 3D centreline and section attributes |
| roads_graph.json | Local xyz nodes, directed edges, lanes/access/traffic fields |
| buildings.geojson | All footprints and height/style/plinth/overlap attributes |
| landmarks.json | Confirmed physical observations and unverified candidates |
| water.geojson | Wet channel, bars, canals, khola, weir, intake and profiles |
| vegetation.geojson | Forest, park, field areas and mapped individual trees |
| sources.meta.json | Source checksums, precedence and reconstruction methods |
| validation/ | Plots, independent checks, conflicts, crossing depths, hashes |

Height samples are **vertices**. Row zero is north; columns run east. Metadata supplies grid shape/spacing, northwest local/UTM vertex, southeast vertex and pixel-edge affine transform. The core replaces the outer inside its extent mask; terrain outside geographic extent is padding, identified by masks.

Decode PNG: **z_m = min_m + pixel_uint16 * (max_m-min_m)/65535**. Avoid gamma, 8-bit conversion and independent tile normalisation. NPY is the authoritative float elevation.

Road widths mean carriageway, not ROW. Split OSM one-way carriageways remain separate; a shared median belongs between them and is not duplicated. Footpath left/right order is provisional relative to digitisation. Survey-specific sections override class rules: Traffic Chowk 2+2 with 2–2.5m median and 18–22m total section; Amarpath 6m and 1.2–1.5m footpaths; typical old gallis 2.5–4m. Unmeasured street dimensions remain estimates.

Normal road z samples carved terrain. Bridges/culverts retain separate deck profiles above their beds. Deck clearance measures roadway top to channel bed: allow the main bridge's 1m slab when computing underside clearance. Kerbs, footpaths, plinths, compound walls, retaining walls and canal walls are separate geometry specifications, not baked into the heightfield.

The graph honours oneway/access and left-hand traffic. Shared source coordinates and same-level crossings are noded; different layers remain separate. Disconnected source networks are retained and reported. Weak components do not establish directed traffic reachability.

Buildings retain every footprint, clipped only at the extent. Storeys/styles are deterministic area estimates unless OSM levels or survey values override them. Ground z, adjacent street z and plinth height are explicit; finished floor is the greater of ground and street plus plinth. Hillside lower floors need facade adaptation. Review centreline/corridor-conflict footprints before creating solid collisions.

Landmarks qualify as confirmed only from physical photo/SV descriptions. Confidence does not guarantee unchanged 2024 existence. Complex components sharing a parent anchor have **unresolved internal positions** and must not all be spawned at that coordinate. Unknown dimensions are null; nearest-road bearings are provisional orientation estimates. The BMC L shape is a specification, not a traced new footprint. Ramnagar has no reliable coordinate; pin-only mosques are omitted.

Water polygons include local geometry, bed/surface profiles and surface elevation ranges. Overlapping Danav layers are semantic overlays: union them for meshes. A 4m grid cannot resolve a 2–4m canal accurately; outer narrow channels use additional raster support while nominal vector width is retained. Generate fine bank geometry from vectors. Species are rules/photo descriptions, not botanical measurements.

## Godot / Terrain3D

Map local (x,y,z) to Godot **(x,z,-y)**: X east, Y elevation, Z south, metres. Keep core vertex spacing 1m. Tile into square power-of-two regions accepted by the installed Terrain3D version, preserving the northwest offsets; north-first rows run south in Godot Z.

Prefer floating-point height images prepared from NPY, such as 32-bit EXR. If the installed plugin accepts 16-bit PNG with scale/offset, apply metadata minimum/range and verify a public elevation sample. No Terrain3D resources are generated. Official Terrain3D importing documentation was unreachable; verify exact controls against the installed version.

One Terrain3D instance uses common vertex spacing. Keep the 4m outer ring in a separate distant/LOD representation or resample it onto the 1m lattice before combining. Independent rasterised road samples may leave boundary differences; use a 20–50m feather at the seam. Build decks, kerbs, footpaths, plinths, retaining walls and water separately. Heightfields cannot represent under-bridge voids.

## Unreal Engine 5 / Landscape

Map local metres to centimetres: **X=north*100, Y=east*100, Z=elevation*100**. A consistent north-first image mapping is columns -> UE Y/east, rows -> UE -X/south. Set Landscape rotation/offset accordingly and verify four public extent corners; use the same transform for vectors.

Landscape needs valid component layouts. Official recommended square vertex counts include **8129** (127 quads/section, 2x2 sections/component, 32x32 components) and **4033** (63 quads/section, 2x2 sections/component, 32x32 components). The native rectangular NPY dimensions are not direct Landscape layouts. [Epic Technical Guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-technical-guide-in-unreal-engine)

At 1m, 8129 samples cover 8128m and can pad the core without stretching; use outer data for padding on the same lattice. For 4033 samples preserving a chosen extent, use spacing_m = span_m/4032, roughly 1.6m for the core north–south span. Alternatively use valid rectangular layouts or tiles with duplicated boundary vertices. The outer north–south span exceeds 8128m, so tile or use larger spacing. Write a separate resampled import image; never stretch authoritative vectors.

For the supplied core PNG, exact UE **Z scale = 140.895758**, **actor elevation = 49654.254cm**. General formula: Zscale = (max-min)*100*128/65535; actor_z_cm = 100*(min + 32768*(max-min)/65535). This follows Unreal's unsigned code convention (pixel-32768)*Zscale/128 cm. Epic's common approximation is range_m*100/512. X/Y scale is spacing_m*100. Use 16-bit grayscale PNG or r16 without gamma/colour reinterpretation; verify two public height samples after import. [Epic heightmap import reference](https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-and-exporting-landscape-heightmaps-in-unreal-engine)

## Accuracy and known gaps

ALOS has roughly 30m source resolution and is a **surface model**. Open-ground road/field/park fitting reduces broad roof/tree bumps. Chure terrain is retained with a modest forest canopy adjustment. Fine braids, banks, road cross-fall, weir detail and shelf edges are explicit reconstructions. The bridge-area bed includes a surveyed-width reconstruction beyond the narrower OSM mapped water outline; its north–south extent is provisional. Grid spacing is not measurement accuracy. Full ground survey, bathymetry, individually measured widths and structure layouts were not supplied.

The OSM cache dates from **2026-10-11**. Documentary 2024 bridge/widening overrides apply, but excluding every post-2024 road/building is not proven. One 1981 ~235m Mahendra Highway Tinau bridge is retained with 7–9m dry-bar clearance and a weir 50m downstream. Gorge ground uses ALOS, never Copernicus's incorrect floor.

Danav's lined intake and observed Majuwa reach are reconstructed. Its **complete downstream continuation to Belbas is not reliably mapped** in the cache. Generic OSM canals are included but are not relabelled as a verified Danav continuation. Survey this missing reach before constructing a reliable continuous canal. Khola/minor canals use rule-based cuts tied to crossing deck elevations; crossing tests show any remaining outliers.

Some requested hospitals, schools and temples remain OSM/pin/text candidates. Pakhapani is the corrected ward-office-area candidate; Buddhanagar is the observed west-bank area. The supplied notes do not physically confirm Hanumangadhi or Siddhababa temple. Fulbari/Jitgadhi internal placements remain unresolved; 2025-only details carry era caveats. The Ferris wheel is a playtest-recollection candidate because photo/SV proof was not supplied.

Source footprint/centreline conflicts and disconnected networks are flagged rather than erased or joined by invented streets. The package therefore requires source review even when scale, bridge and privacy checks pass.

Privacy: no private-site marker, label, filename, report coordinate or plot annotation is generated. Its surrounding OSM features use ordinary rules. The supplied inputs omit a sensitive coordinate; no game data was queried to locate it. Scanning covers output labels/fields/filenames and public-only plot annotations.

## Rebuild

Use the full interpreter python with -I, then the absolute script paths under pipeline/butwal/:

1. build_package.py
2. write_package_docs.py
3. validate_package.py

Only the package and tools folder are written. Outputs overwrite in place; no deletion is used. Downloads are data, never executed. validation/manifest.json hashes all deliverables except itself. Retain sources.meta.json, README and CREDITS when redistributing. No game project was edited.
