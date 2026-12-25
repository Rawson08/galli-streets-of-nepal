# Tools/: the city generators

Python scripts that turn [`map_data/`](../map_data/) plus the rules in [`Data/`](../Data/) into everything the Unreal level is made of. They write the outputs into `Data/`. Then `ue_build_world.py` runs **inside Unreal** and assembles `/Game/Butwal/L_Butwal`. See [docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md) for the big picture.

## Running them
```powershell
# from the repo root, with the venv from requirements.txt active
python -I Tools\make_meshes.py               # any generator
sh Tools/run_full_rebuild.sh                  # everything + headless UE build (Git Bash)
python scripts\setup_content.py generate      # same generator order, cross-platform
```
- Every script resolves its paths through [`galli_paths.py`](../galli_paths.py), so it runs from any checkout location. `GALLI_ROOT` overrides the detection.
- Scripts for **Blender** run as `blender -b --factory-startup -P Tools/<script>.py -- <args>`.
- Scripts starting with `ue_` run **inside Unreal**: `UnrealEditor-Cmd.exe GalliPoC.uproject -run=pythonscript -script=<abs path>`. Launch them from PowerShell or cmd, not Git Bash.
- Shared shell settings for the `.sh` runners (engine path, Python, Blender) live in [`_env.sh`](_env.sh). Put local overrides in `Tools/_env.local.sh`, which is git-ignored.
- Outputs that would be replaced are **moved** to `.trash/`, never deleted.
- `python -I` (isolated mode) is used on purpose: the scripts never import anything from the current folder by accident.

## Typical order
`road_profile` → `make_terrain` → `make_meshes` → `make_street`, `make_vegetation`, `make_props` → `make_minimap` → `ingest_survey` → `make_facade_specs` → `render_signs` → `blender_facades` → `make_parts` → `render_shop_signs` → `make_clutter` (which calls `make_market`) → `make_markings`, `make_road_lines` → **UE:** `ue_import_assets`, `ue_import_vehicles`, `ue_build_world`.

## Script reference
### Pipeline orchestration
| Script | What it does |
|---|---|
| [`_env.sh`](_env.sh) | Shared settings for the Tools/*.sh build scripts (sourced, not run). |
| [`run_build.ps1`](run_build.ps1) | Rebuilds the Butwal level headlessly (UE world build only; run the Python generators first). |
| [`run_facade_rebuild.sh`](run_facade_rebuild.sh) | Facade/parts/clutter refresh + headless UE world build. |
| [`run_full_rebuild.sh`](run_full_rebuild.sh) | Full rebuild: road profile + terrain + meshes + street dressing + facades/parts + clutter, then a headless UE world build of /Game/Butwal/L_Butwal. |
| [`run_review_build.sh`](run_review_build.sh) | Bounded review build: facades/parts from the current Data + corrections. |
| [`run_vehicle_build.sh`](run_vehicle_build.sh) | Compile C++ + facade/clutter rebuild + UE world build + screenshot tour + automated drive and vehicle tests. |
| [`tour.ps1`](tour.ps1) | Screenshot/fps tour of the main stops (2-11) and the QA stops (33-37). |

### Terrain, roads and structures (`make_meshes` family)
| Script | What it does |
|---|---|
| [`footpaths.py`](footpaths.py) | Raised footpaths along town roads (playtest 2026-10-15: "you need to build the footpaths as well"). |
| [`footprint_clips.py`](footprint_clips.py) | Hand-maintained footprint clips (Data/footprint_clips.json): keep reserved passages clear of generated buildings. |
| [`frontage.py`](frontage.py) | Street-level frontages: remove the DSM 'bank' between roads and buildings on flat ground (make_terrain step), and re-base building ground/floor z to it (Data/frontage_z.json, read by make_meshes / make_facade_specs / make_props / make_street through building_z |
| [`ground_patches.py`](ground_patches.py) | Hand-maintained draped ground patches (Data/ground_patches.json) for make_meshes, plus their vegetation mask. |
| [`make_bridge.py`](make_bridge.py) | Tinau bridge (Mahendra Hwy, butwal_data part 27032646_0) detail kit + downstream weir, emitted into make_meshes tiles. |
| [`make_cut_walls.py`](make_cut_walls.py) | Slim concrete retaining walls along lower roads cut below the terrain (Data/level_overrides.json overpasses with "retaining_walls": true), plus a simple rectangular portal frame where the lower road passes under the deck. |
| [`make_jitgadhi.py`](make_jitgadhi.py) | Jitgadhi Fort complex (survey J1 + T1, 2024 photos / Jun 2024 SV). |
| [`make_junctions.py`](make_junctions.py) | Junction landmarks emitted into make_meshes tiles. |
| [`make_mainabagar_join.py`](make_mainabagar_join.py) | Create a bounded model-surface connector from existing pavement elevations. |
| [`make_markings.py`](make_markings.py) | Road markings layer -> Data/markings/ (GMSH tiles + index.json), placed by ue_build_world.place_markings. |
| [`make_medians.py`](make_medians.py) | Hand-maintained medians between two mapped one-way carriageways, for make_meshes. |
| [`make_meshes.py`](make_meshes.py) | Butwal roads / buildings / water -> tiled .gmesh files for UGalliEditorLibrary::CreateStaticMeshFromGMesh. |
| [`make_minimap.py`](make_minimap.py) | Minimap image for the in-game HUD, drawn from butwal_data on the landscape extent (north up, 2 m per pixel). |
| [`make_road_lines.py`](make_road_lines.py) | Road centrelines for runtime use -> Data/road_centrelines.json (read by Source/GalliPoC: AGalliPlayerController C-key car alignment and the -GalliDriveTest road-following driver). |
| [`make_stairs.py`](make_stairs.py) | Pedestrian concrete stairs up highway embankments (Data/level_overrides.json "stairs", laid out by road_profile.stairs): a bottom landing, one solid block per tread, a top landing at the highway edge, and a solid concrete side wall (parapet, wall_height_m abov |
| [`make_terrain.py`](make_terrain.py) | Butwal terrain -> UE Landscape import (raw uint16) on a 1 m lattice. |
| [`make_trafficchowk.py`](make_trafficchowk.py) | Traffic Chowk detail (survey T1 v5 + F2; playtest 2026-10-12: the post is the blue police room). |
| [`raised_highway.py`](raised_highway.py) | Highway raised on approach fill above natural ground (Data/level_overrides.json "raised_highways"). |
| [`road_profile.py`](road_profile.py) | Smoothed longitudinal road profiles, shared by make_terrain (carve) and make_meshes/roads_v2 (surfaces). |
| [`roads_v2.py`](roads_v2.py) | Disjoint terrain-draped road/footpath polygons for make_meshes. |
| [`terrain_source.py`](terrain_source.py) | Which terrain grids / Butwal vector package the Tools pipeline reads (default: the ALOS-based butwal_data). |

### Buildings and facades
| Script | What it does |
|---|---|
| [`balcony_observations.py`](balcony_observations.py) | Lossless balcony observations and explicit geometry adapter (stdlib only). |
| [`blender_facades.py`](blender_facades.py) | Blender (headless): build detailed Butwal buildings from Data/facades/*.json specs (Tools/make_facade_specs.py). |
| [`character_output_guard.py`](character_output_guard.py) | Non-writing standard-library guards; scoped output never releases pending IDs. |
| [`character_resolution.py`](character_resolution.py) | Fail-closed character consumer decisions. |
| [`character_zones.py`](character_zones.py) | Neighbourhood character zones (survey CHARACTER-* batches) -> per-building zone / type assignment + styling profiles. |
| [`ground_use_observations.py`](ground_use_observations.py) | Ground-floor-use observation transport only; never grants geometry eligibility. |
| [`ingest_survey.py`](ingest_survey.py) | survey survey (<workspace>/dot_work/survey/out/buildings.csv) -> Data/survey_overrides.json for make_meshes / make_street. |
| [`make_facade_specs.py`](make_facade_specs.py) | Per-building facade specs for Tools/blender_facades.py. |
| [`make_parts.py`](make_parts.py) | Place the kit's reusable parts (Galli_Parts_v003, approved split) on every facade-spec building. |
| [`make_survey_list.py`](make_survey_list.py) | Building survey work list for the survey (brief 6): frontage buildings along main/named roads, priority-ordered. |
| [`render_shop_signs.py`](render_shop_signs.py) | Generic Butwal-style shop signboards -> one 4096x4096 atlas for make_clutter.py (street clutter pass). |
| [`render_signs.py`](render_signs.py) | Render shop signboards to PNG in Data/facades/signs/. |

### Street dressing, vegetation and vehicles
| Script | What it does |
|---|---|
| [`blender_join_keep_origin.py`](blender_join_keep_origin.py) | Blender (headless): import a glb, apply node transforms, join all meshes into ONE object, keep the file's origin (no re-centring, no scaling), export glb (+Y up). |
| [`blender_normalize.py`](blender_normalize.py) | Blender (headless) normaliser for downloaded glb assets. |
| [`blender_preview.py`](blender_preview.py) | Blender (headless): workbench preview render of a glb, camera looking at it from the south-east at street height. |
| [`blender_vehicle_rig.py`](blender_vehicle_rig.py) | Blender (headless): split a normalised vehicle (Tools/blender_normalize.py output: metres, front +X, left +Y, up +Z, origin bottom-centre) into a drivable kit: body.glb (everything that does not turn) + one glb per road wheel, each wheel with its origin at its |
| [`fetch_polyhaven.py`](fetch_polyhaven.py) | Download Poly Haven CC0 texture sets (2k JPG: Diffuse, nor_gl, arm) + info.json into Data/pbr_src/<id>/. |
| [`fetch_sketchfab.py`](fetch_sketchfab.py) | Download Sketchfab models (glb) after checking their licence via the official API. |
| [`fix_glb_texcoord.py`](fix_glb_texcoord.py) | Patch glb files whose texture references carry "texCoord": -1 (invalid glTF; Blender's exporter writes it when a source image node's UV map is unresolved, e.g. |
| [`make_clutter.py`](make_clutter.py) | Street clutter pass: overhead wires, shop signboards, tin awnings, goods outside shops, parked two-wheelers. |
| [`make_market.py`](make_market.py) | Open-air markets (haat bazaar on open ground) -> stall meshes in the clutter prop tiles + parked two-/three-wheelers. |
| [`make_paint_variants.py`](make_paint_variants.py) | Paint variants of street vehicles -> Data/assets_norm/<name>.glb + new entries in Data/assets_norm/index.json. |
| [`make_pbr.py`](make_pbr.py) | Poly Haven CC0 PBR sets (from an earlier prototype, see CREDITS.md) -> UE-ready PNGs. |
| [`make_props.py`](make_props.py) | Rooftop water tanks from butwal_data (buildings.rooftop_tank) -> Data/props_tanks.ginst. |
| [`make_street.py`](make_street.py) | Street dressing from butwal_data -> Data/street.ginst (+ Data/street_meshes.json naming the mesh index order). |
| [`make_vegetation.py`](make_vegetation.py) | Butwal vegetation -> Data/vegetation.ginst for UGalliEditorLibrary::SpawnInstancesFromFile. |
| [`make_vehicles.py`](make_vehicles.py) | Vehicle pack -> parked street meshes (Data/assets_norm) + drivable kits (Data/vehicles/<Name>) + data files. |
| [`vehicle_mix.py`](vehicle_mix.py) | Parked-vehicle mix shared by make_street.py (cars, autos, trucks, buses) and make_clutter.py (two-wheelers). |

### Unreal (run inside `UnrealEditor-Cmd -run=pythonscript`)
| Script | What it does |
|---|---|
| [`ue_axis_test.py`](ue_axis_test.py) | Diagnostic: import Data/axis_test.glb into /Game/Butwal/Test and log its bounding box, to verify the glTF -> UE axis/scale convention (X = north, Y = east, cm). |
| [`ue_build_world.py`](ue_build_world.py) | Builds /Game/Butwal/L_Butwal from Data/ (make_terrain.py + make_meshes.py outputs). |
| [`ue_hp_nanite_off.py`](ue_hp_nanite_off.py) | One-off fix: turn Nanite OFF on the Fab "HighPoly Tree Model" mesh (SM_HP_Tree) and log its materials. |
| [`ue_import_assets.py`](ue_import_assets.py) | Import Data/sketchfab/<uid>/model.glb into /Game/Butwal/Assets/<slug>/ and log each mesh's size (cm). |
| [`ue_import_vehicles.py`](ue_import_vehicles.py) | UE (headless) import of the drivable vehicle kits (Tools/make_vehicles.py -> Data/vehicles/<Name>/{body,wheel_*}.glb) into /Game/Butwal/Vehicles/<Name>/<Body/Wheel_XX>/ and write the resulting static mesh object paths back into Data/vehicles_drivable.json (bod |
| [`ue_probe_facade.py`](ue_probe_facade.py) | Probe: for every generated facade mesh under /Game/Butwal/Facades log triangles, Nanite flag, material slot count and size - a quick sanity check after a world build. |
| [`ue_probe_materials.py`](ue_probe_materials.py) | Probe: print the parameters of the engine/template material instances the world build uses as parents (Building pack, VehicleTemplate landscape, LevelPrototyping grid). |
| [`ue_probe_paints.py`](ue_probe_paints.py) | Probe (run after a world build): per paint-variant street vehicle (Tools/make_paint_variants.py) print each mesh slot's material, its parent, BaseColorTexture (+ average colour of that texture, exported to Saved/ProbePaints as BMP), BaseColorFactor and Metalli |
| [`ue_probe_stdopaque.py`](ue_probe_stdopaque.py) | Probe: dump scalar / vector / texture parameters of the pastel wall material and its StdOpaque parent. |
| [`ue_probe_tree.py`](ue_probe_tree.py) | Probe: material instances of the imported Mango tree - parent, base-colour texture, alpha and size (used to debug leaf transparency). |
| [`ue_probe_trees.py`](ue_probe_trees.py) | Probe: check which engine-plugin tree meshes exist (PCGBiomeSample, ProceduralVegetationEditor samples) and log their size, Nanite flag and triangle count. |
| [`ue_probe_usage.py`](ue_probe_usage.py) | Probe: material parent chains of the instanced street / prop assets and their base material's usage flags (ISM instances need bUsedWithInstancedStaticMeshes or -game draws the default material). |
| [`ue_probe_vehicles.py`](ue_probe_vehicles.py) | Probe: what materials/textures the imported street vehicles ended up with (dark-grey bikes/buses in tour 20261013_075150). |
| [`ue_test_ism_safe.py`](ue_test_ism_safe.py) | Check ue_build_world.ism_safe() on a few imported street meshes without building the world: applies it (same as a build would: /Game/Butwal/Street/_Masters copies + reparented MIs, saved) and prints each slot's parent chain + flags. |

### Tests and self-checks
| Script | What it does |
|---|---|
| [`test_balcony_observations.py`](test_balcony_observations.py) | Isolated field conversion/adapter tests. |
| [`test_character_gate_integration.py`](test_character_gate_integration.py) | Negative probes never write outputs. |
| [`test_character_resolution.py`](test_character_resolution.py) | Isolated gate regressions. |
| [`test_character_zones.py`](test_character_zones.py) | Checks for Tools/character_zones.py (survey CHARACTER zones) and the zone-styled facade specs; reads only. |
| [`test_clutter.py`](test_clutter.py) | Self-check of the street clutter pass outputs (Tools/make_clutter.py -> Data/clutter/); run with the scoped Butwal python.exe -I after make_clutter. |
| [`test_ground_use_observations.py`](test_ground_use_observations.py) | Observation transport regressions; no importer main, city output or geometry. |
| [`test_market.py`](test_market.py) | Self-check of Tools/make_market.py on synthetic markets (no Data needed): determinism, stalls inside the polygon and off blocked ground, walking aisles (every stall front reachable from the market edge through >= 1.2 m wide free space), density response, vehic |
| [`test_road_profile.py`](test_road_profile.py) | Road profile smoothing checks; run with the scoped Butwal python.exe -I. |
| [`test_roads_v2.py`](test_roads_v2.py) | Full dataset checks; run with the scoped Butwal python.exe -I. |

## Inputs these scripts expect outside the repo
Some generators can read the original survey work, which is not published. When it's missing they fall back gracefully:
- `ingest_survey.py`, `character_zones.py` and `make_survey_list.py` read survey batches from `<workspace>/dot_work/survey/...` (`GALLI_WORKSPACE`). The already-derived results are in git: `Data/survey_overrides.json`, `Data/character_assign.json` and `Data/survey_derived/`.
- `make_clutter.py`, `make_facade_specs.py` and `make_meshes.py` honour an optional `Data/private/` folder. It isn't in the repo, and the scripts skip it when it's absent.
