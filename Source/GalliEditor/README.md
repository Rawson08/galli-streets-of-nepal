# GalliEditor: editor-only module

These are Blueprint function libraries called from Python by `Tools/ue_build_world.py`, running inside `UnrealEditor-Cmd -run=pythonscript`. They are never part of a packaged game.

| Class | Functions | Purpose |
|---|---|---|
| `UGalliEditorLibrary` | `CreateLandscapeFromRaw`, `CreateStaticMeshFromGMesh`, `SpawnInstancesFromFile`, `UsesFullPrecisionTextureCoordinates`, ... | Builds the city: Landscape from `Data/butwal_height.r16`, static meshes from `.gmesh` tiles, and instanced static meshes from `.ginst` lists. Also read-only checks of build settings. Formats: [docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md#file-formats-little-endian) |
| `UDotKatheLandscapeLibrary` | `ReadKatheHeights`, `PatchKatheHeights` | Reads and patches a small landscape height window, with an expected-values check (compare-and-swap) so a patch never applies to stale data. Used for reviewed local terrain fixes |

All functions validate their inputs and fail closed: they return `false`, empty or `nullptr`, and log under the `LogGalliBuild` category.
