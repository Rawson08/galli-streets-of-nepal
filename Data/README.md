# Data/: rules, corrections and generated city data

The generators in [`Tools/`](../Tools/) read the **hand-written rules and corrections** here and write their **generated output** here too. `Tools/ue_build_world.py` then builds the Unreal level from it. A few files are also read by the game at runtime.

- **Tracked in git:** everything hand-written, plus small generated files that are handy to review in diffs.
- **Git-ignored:** bulk generated output and third-party binaries. Get them from the data pack (`python scripts/setup_content.py datapack`) or rebuild them with the generators. See [docs/GETTING_CONTENT.md](../docs/GETTING_CONTENT.md).

> **Editing rules?** Every non-obvious number carries a `basis` or `_source` string that says where it came from: a Street View date, a survey batch, or "ESTIMATE". Keep that up when you change values. Removing an entry from an override file reverts that override; the source map data in `map_data/` is never edited in place.

## Hand-written rules and corrections (edit these)
| File | Read by | What it controls |
|---|---|---|
| `building_rules.json` | `make_facade_specs.py`, `make_parts.py` | Building kinds and probabilities: water tanks, stair heads, open-top canopies, unfinished tops, parapets, colours and materials |
| `footpath_rules.json` | `footpaths.py` | Which road classes get raised footpaths, plus widths, setbacks and clearances |
| `markings_rules.json` | `make_markings.py` | Lane, edge and centre lines, dash lengths, junction clearances by road class |
| `median_rules.json`, `medians.json` | `make_medians.py` | Auto-detected and observed medians on divided roads |
| `level_overrides.json` | `road_profile.py` | Road levels: raised highways, overpasses and underpasses, carriageway pairs, local blends, stairs, embankments |
| `surface_overrides.json` | `roads_v2.py` | Re-assigns a road area to another surface material |
| `ground_patches.json` | `ground_patches.py` | Draped ground patches (yards, aprons, parks) and their tree masks |
| `footprint_clips.json` | `footprint_clips.py` | Polygons that keep passages clear of generated buildings ("roads over footprints") |
| `manual_corrections.json`, `manual_corrections_ext.json` | `make_facade_specs.py`, `make_meshes.py` | Per-building storeys, colours and shop types from reviewed Street View checks (by OSM id) |
| `part_overrides.json` | `make_parts.py` | Per-building facade-part placement fixes |
| `markets.json` | `make_market.py` | Open-air market (haat bazaar) areas and their stall density |
| `vehicles_config.json` | `make_street.py`, `make_clutter.py`, UE import | `include_personal` (default **false**): keeps NonCommercial vehicles out of the build |
| `terrain_source.json` | `terrain_source.py` | Chooses the terrain variant (FABDEM bare earth by default). Paths are relative to the repo. Delete the file to fall back to ALOS |
| `survey_overrides.json` | `make_meshes.py`, `make_street.py` | Per-building survey values (storeys, height, shop type and name, facade). Derived from the survey CSV by `ingest_survey.py` |
| `character_assign.json` | `make_facade_specs.py` | Neighbourhood character zone and type per building (from `character_zones.py`; estimated, low confidence) |
| [`survey_derived/`](survey_derived/) | `make_markings.py`, `footpaths.py`, `render_signs.py` | Street-View observations of signs, markings and footpaths, in text form only |

## Small generated files (tracked, regenerate with Tools)
| File | Written by | Used for |
|---|---|---|
| `teleports.json` | `make_meshes.py` | In-game places (1-9/0, T) and the QA stops |
| `road_centrelines.json` | `make_road_lines.py` | **Runtime**: car alignment and drive-test autopilot (`FGalliRoads`) |
| `minimap.png`, `minimap.json` | `make_minimap.py` | **Runtime**: HUD minimap |
| `street_poles.json`, `street.ginst`, `street_meshes.json` | `make_street.py` | Utility poles, parked vehicles and street props |
| `vegetation.ginst`, `median_plants.ginst`, `props_tanks.ginst` | `make_vegetation.py`, `make_medians.py`, `make_props.py` | Tree, median-plant and rooftop-tank instances |
| `frontage_z.json`, `skipped_buildings.json` | `frontage.py`, `make_meshes.py` | Graded street-front heights, and buildings skipped because they straddle a road (`footpaths_auto.json` is a git-ignored cache written by `footpaths.py`) |
| `axis_test.glb` | (hand-made) | Axis and scale test model for `ue_axis_test.py` |

## Git-ignored (data pack or generators)
| Path | Written by | Contents |
|---|---|---|
| `gmesh/`, `gmesh_index.json` | `make_meshes.py` | Terrain-draped road, footpath, building-box and water mesh tiles (`.gmesh`) |
| `facades/` | `make_facade_specs.py`, `blender_facades.py`, `render_signs.py` | ~46k per-building facade specs, the detailed building GLBs and the sign images |
| `parts/` | `make_parts.py` | Instance lists of the reusable facade parts (shutters, grills, rails, tanks, ...) |
| `clutter/` | `make_clutter.py`, `render_shop_signs.py` | Wires, signboards, awnings, goods and bike instances, plus the sign atlas (the rendered signs in `clutter/signs/` are tracked) |
| `markings/` | `make_markings.py` | Road-marking mesh tiles |
| `butwal_height.r16`, `butwal_height.meta.json`, `road_profile.json` | `make_terrain.py`, `road_profile.py` | Landscape heightmap and smoothed road profiles |
| `pbr/`, `pbr_src/` | `fetch_polyhaven.py`, `make_pbr.py` | Poly Haven CC0 textures. Only their `info.json` and `index` files are tracked |
| `sketchfab/` | `fetch_sketchfab.py` | CC BY models. Their `info.json` (author, licence, URL) is tracked |
| `sketchfab_personal/` | `fetch_sketchfab.py --personal` | NonCommercial models. Optional, never in the data pack |
| `assets_norm/`, `vehicles/`, `vehicles_catalog.json`, `vehicles_drivable.json` | `make_vehicles.py`, `make_paint_variants.py`, `ue_import_vehicles.py` | Normalised street props and parked vehicles, drivable vehicle kits (body + wheels), and their catalogues. **`vehicles_drivable.json` is read at runtime** |
| `parts_extra/`, `props/`, `junction_patches/`, `roads_v2_check/`, `road_profile_check/` | various | Extra part meshes, the rooftop tank, junction connector meshes, and self-check outputs |
| `audio/*.wav` | (processed field recordings) | Ambience beds and the horn. Credits are in `audio/CREDITS_real_audio.md` (tracked) |
| `private/` | n/a | Never published. Generators skip it when it's absent |

Generated index files store **absolute paths**. After unpacking the data pack or moving the repo, run `python scripts/relocate_paths.py`; `setup_content.py` does this for you.
