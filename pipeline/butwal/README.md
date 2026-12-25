# pipeline/butwal/: build the Butwal map package

Turns open data into [`map_data/`](../../map_data/): roads, buildings, water, vegetation, landmarks and terrain grids, at 1:1 in local metres around Traffic Chowk.

| Script | Step |
|---|---|
| `fetch_osm.py` | Download all OSM data over greater Butwal from Overpass (ODbL) into `dl/overpass/` |
| `fetch_dem.py` | Clip free DEMs into `dl/<source>/`: Copernicus GLO-30 (AWS), ALOS AW3D30 and NASADEM (Microsoft Planetary Computer; anonymous SAS token, no key), Terrarium tiles |
| `analyse_osm.py` | Summarise the Overpass dump into `out/osm_summary.json` and `out/poi_raw.json` |
| `list_pois.py`, `geocode.py`, `admin.py`, `building_stats.py` | Points of interest, Nominatim lookups (1 request/s), ward boundaries, building coverage stats |
| `dem_analysis.py` | Compare the DEMs, hillshades, cross-sections and road/stream profiles (dossier figures) |
| `build_package.py` | **Builds `map_data/`**: de-roofed terrain on 1 m (core) and 4 m (outer) grids, carved river and canals, 3D road centrelines with sections, building footprints with storeys and plinths, water, vegetation, landmarks |
| `validate_package.py` | Independent checks into `map_data/validation/` |
| `landmark_prompt.txt` | The prompt used to turn photo and Street View descriptions into landmark specs |

```powershell
python -I pipeline/butwal/fetch_osm.py
python -I pipeline/butwal/fetch_dem.py
python -I pipeline/butwal/analyse_osm.py
python -I pipeline/butwal/build_package.py
python -I pipeline/butwal/validate_package.py
```

Some reports are written to `<workspace>/_bmad-output/v6/butwal_dossier` (`GALLI_WORKSPACE`). The FABDEM variant in `map_data/terrain_fabdem` was produced by a patched copy of `build_package.py`, which ships in the data pack as `map_data/terrain_fabdem/package/_patched_build_package.py`.
