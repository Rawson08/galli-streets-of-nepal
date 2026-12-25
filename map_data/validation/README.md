# map_data/validation/: package self-checks

Independent checks written by `pipeline/butwal/validate_package.py` when the map package is built. Read `checks.json` before generating collisions or traffic.

| File | Contents |
|---|---|
| `checks.json` | Pass/fail of each package check |
| `build_stats.json`, `manifest.json` | Counts and file hashes |
| `building_road_conflicts.json` | Buildings whose footprints cross a road centreline or corridor. Review them before making solid collisions |
| `channel_crossings.json` | Road and water crossings, with deck clearance and depth |
| `*.png` | Plots: terrain with roads, road profiles, Tinau cross-sections, bridge deck vs bed |
