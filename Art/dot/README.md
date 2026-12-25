# Art/dot/: project asset packages

Each package is self-contained: `README.md` and/or `ASSET_CATALOGUE.md`, `manifest.json`, `SHA256SUMS.txt`, `exports/` (GLB/FBX), `source/` (the Blender Python or Node scripts that generated it), `previews/` and `qa/` logs. The folder names keep their original version stamps so that the generators' references stay stable.

| Package | Contents | Consumed by |
|---|---|---|
| `Galli_Parts_v003/` | Reusable facade parts: rolling shutters (2.7 / 3.0 m), window grills, balcony rails, doors, tanks, ... with LODs | `Tools/make_parts.py` (`PARTS`) |
| `Galli_Parts_v005/` | Seven near/distance parts with LOD0 and LOD1: steel and wooden house doors, windows and more | `Tools/make_parts.py` |
| `Galli_Connections_v006_r2/` | Corrective batch: a connected utility pole, a sagging anchored cable bundle, and a ribbed water tank with a seated lid | `Tools/make_parts.py` |
| `Galli_CompactHatchback_01_v001_r008_local_.../` | Original **unbadged compact hatchback** (Alto K10-class) in five paints, LOD0-2 | `Tools/make_paint_variants.py` (`Hatchback_*` street cars) |
| `Roadster_SoftTop_2019_v005_Game_Exports_local_.../` | Original **unbadged soft-top roadster**, parked LOD2 plus a drivable LOD1 split into body and wheels | `Tools/make_vehicles.py` (`Roadster`) |
| `World_Assets_v001/Rooftop_Assets_v001/` | Rooftop templates: column stubs, rebar cages, tank stands, solar heaters, dishes, clothes-line frames, canopies (LOD0/LOD1) | `Tools/make_parts.py` via `Data/parts_extra` |
| `World_Assets_v002/Facade_Gapfill_v002/` | Facade gap-fill surfaces, timber windows and fixed-phrase generic shop signs (see its `LICENSE_NOTES.md`) | `Tools/render_signs.py`, `Data/pbr` |

The `source/` scripts are kept for transparency and reproducibility. They were written for the original workstation, so their paths may need adjusting before you re-run them.
