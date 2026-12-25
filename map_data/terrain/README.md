# map_data/terrain/: ALOS AW3D30 terrain grids

The original terrain built by `pipeline/butwal/build_package.py` from **ALOS World 3D 30 m (© JAXA)**, de-roofed and resampled.

| File | Contents |
|---|---|
| `core.meta.json`, `outer.meta.json` | Grid shape, spacing (core 1 m, outer 4 m), affine, bounds, height range, PNG decode formula |
| `*_height16.png` | 16-bit heights. Decode with **z = min + px × (max − min) / 65535**; never gamma-convert them |
| `*_water_mask.png` | 0 = dry, 1 = Tinau flow, 2 = canal or perennial low flow |
| `*_extent_mask.png`, `*_core_mask.png` | Valid-area and core-precedence masks |
| `*_hillshade.png` | Visual aid only |
| `*_height_m.npy`, `*_water_surface_m.npy` | Authoritative float32 grids. **Git-ignored; they come from the data pack** |

Row 0 is north and columns run east. The values are vertex samples. See [../README.md](../README.md) for the UE and Godot mappings. The game uses [`../terrain_fabdem`](../terrain_fabdem/) by default.
