# Architecture: from map data to a playable city

```
 OpenStreetMap (Overpass)   DEMs (ALOS AW3D30, FABDEM, Copernicus, NASADEM)   Street View / photo surveys
          │                            │                                          │ (described in text; no imagery kept)
          ▼                            ▼                                          ▼
 pipeline/butwal  ── fetch_osm, fetch_dem, build_package ──►  map_data/   (roads, buildings, water, vegetation,
                                                              landmarks, terrain grids; local metres, UTM 44N)
                                                                   │
                       Data/*_rules.json, *_overrides.json,        │   (hand-written rules and corrections, with
                       survey_derived/  ───────────────────────────┤    evidence in "basis" fields)
                                                                   ▼
 Tools/  (Python, runs outside Unreal)
   road_profile ─► make_terrain ─► make_meshes (roads_v2, bridges, junctions, medians, stairs, walls)
   make_street / make_vegetation / make_props          (instances: parked vehicles, poles, trees, tanks)
   make_facade_specs ─► render_signs ─► blender_facades (Blender) ─► make_parts   (detailed buildings)
   render_shop_signs ─► make_clutter / make_market / make_markings / make_road_lines / make_minimap
                                                                   │
                                                                   ▼
 Data/ (generated)   *.gmesh mesh tiles · *.ginst instance lists · facades/*.json + glb/ · butwal_height.r16
                                                                   │
                                                                   ▼
 Tools/ue_build_world.py  (Python inside UnrealEditor-Cmd, -run=pythonscript)
   └─ calls UGalliEditorLibrary (Source/GalliEditor, C++): CreateLandscapeFromRaw, CreateStaticMeshFromGMesh,
      SpawnInstancesFromFile, ... ─►  /Game/Butwal/L_Butwal.umap  (+ imported assets under /Game/Butwal/...)
                                                                   │
                                                                   ▼
 Runtime (Source/GalliPoC, C++): AGalliGameMode · AGalliPlayerController (walk / drive / fly, teleports, car call,
   tours and QA) · AGalliVehicle (Chaos wheeled cars and bikes from Data/vehicles_drivable.json) · AGalliHUD (minimap) ·
   FGalliRoads (road centrelines for alignment and autopilot) · AGalliPilotPedestrian (Detour crowd walkers)
```

## Coordinates
- **Map frame:** UTM 44N (EPSG:32644), in metres. The local origin is Traffic Chowk, Butwal (27.7019 N, 83.4662 E). x = east, y = north, z = up (orthometric, approximately EGM96).
- **Unreal:** X = north × 100, Y = east × 100, Z = elevation × 100, in centimetres. Geometry is built right-handed, then axis-swapped, which mirrors the winding to Unreal's clockwise front faces.
- **Heightmap:** Landscape import is a uint16 raw on a 1 m lattice (`Data/butwal_height.r16`). Min, max and the layout are in `butwal_height.meta.json`.

## File formats (little-endian)
| Format | Written by | Read by | Layout |
|---|---|---|---|
| `.gmesh` v1 | `make_meshes.py`, `make_clutter.py`, `make_markings.py` ... | `UGalliEditorLibrary::CreateStaticMeshFromGMesh` | `"GMSH"`, u32 version, u32 nVerts, u32 nTris, u32 nMats, f64 pivot[3] (cm); nMats × (u16 len + utf8 name); nVerts × (f32 pos[3] cm relative to the pivot, f32 normal[3], f32 uv[2], u8 rgba[4]); nTris × u32 idx[3]; nTris × u16 matId |
| `.ginst` v1 | `make_street.py`, `make_vegetation.py`, `make_parts.py` ... | `UGalliEditorLibrary::SpawnInstancesFromFile` | `"GINS"`, u32 version, u32 count; count × f32 (x_cm, y_cm, z_cm, yaw_deg, scale, mesh_index) |
| `.r16` | `make_terrain.py` | `CreateLandscapeFromRaw` | raw uint16 heights; metadata JSON alongside |
| facade spec `.json` | `make_facade_specs.py` | `blender_facades.py`, `make_parts.py`, `make_clutter.py` | footprint (local m, CCW), street-facing edges, storeys, colours, shutters, signs |

## Determinism and variety
Every generator is seeded per road part or building. The same inputs give the same city. Variety comes from probabilities in `Data/*_rules.json` and from character zones (`Tools/character_zones.py`), not from hand-copied assets.

## Safety rails built into the tools
- Old outputs are **moved** to `.trash/`, never deleted.
- `Tools/footprint_clips.py` and the "roads over footprints" rule trim any generated building that intrudes on a road.
- `Tools/character_output_guard.py` and `character_resolution.py` fail closed: unknown data never silently creates geometry.
- The QA command-line switches (`-GalliTour`, `-GalliDriveTest`, `-GalliVehicleTest`, `-GalliCycleQALog`, `-GalliDanavQALog`) are opt-in and write only under `Saved/`.

## Where to start reading
- **Gameplay:** `Source/GalliPoC/Private/GalliPlayerController.cpp`.
- **City building:** `Tools/make_meshes.py`, then `Tools/ue_build_world.py`.
- **Rules you can tweak without coding:** `Data/building_rules.json`, `Data/level_overrides.json`, `Data/markings_rules.json`.
