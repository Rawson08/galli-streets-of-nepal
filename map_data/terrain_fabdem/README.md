# map_data/terrain_fabdem/: bare-earth terrain (current default)

The same grids as [`../terrain`](../terrain/), with identical names, shapes and bounds, rebuilt from **FABDEM V1-2** (forests and buildings removed). ALOS is kept in the Siddhababa gorge. `package/` holds the matching vector package, with every z rebased to this terrain.

- **Licence: CC BY-NC-SA 4.0. Everything built from this folder is non-commercial.** Full credits and the method are in [CREDITS.md](CREDITS.md).
- Selected by `Data/terrain_source.json` (`dir` and `data_dir`, relative to the repo). Delete that file to switch back to ALOS.
- The `*.npy` grids and `package/` (~0.4 GB) are git-ignored and come from the data pack.
