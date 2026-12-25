# Getting the content (~66 GB on the original machine)

> **The data pack is not published yet**, so the PC version cannot be built from this repository alone for now. The browser game in [`web/`](../web/README.md) needs nothing extra.

The game needs far more than fits in git. This page lists every piece, where it comes from, and the command that fetches or rebuilds it. **`scripts/setup_content.py` automates all of it except the Fab step.**

```powershell
python scripts\setup_content.py check          # what you have / what is missing
python scripts\setup_content.py all            # datapack, templates, fab checklist, compile, build, check
python scripts\setup_content.py <step> ...     # any single step, see the table
python scripts\setup_content.py all --dry-run  # show what would happen
```
Nothing is ever deleted: a file that would be overwritten is first moved to `.trash/<timestamp>/`.

## The pieces

| # | Piece | Lands in | Size | Source and licence | Step |
|---|---|---|---|---|---|
| 1 | Generated city data: mesh tiles, facade specs and GLBs, clutter, road markings, part instances, heightmap, index files | `Data/` | ~1.2 GB | Built by `Tools/` from `map_data` (OSM ODbL + JAXA/FABDEM) | `datapack` (or `generate`) |
| 2 | Terrain grids (`*.npy`), road graph, FABDEM vector package | `map_data/` | ~0.6 GB | `pipeline/butwal` from OSM + DEMs. FABDEM is CC BY-NC-SA | `datapack` |
| 3 | PBR textures | `Data/pbr_src`, `Data/pbr` | ~0.4 GB | Poly Haven, CC0 | `datapack` (or `polyhaven`) |
| 4 | Street props and vehicles (CC BY) | `Data/sketchfab`, `Data/assets_norm`, `Data/vehicles` | ~0.6 GB | Sketchfab authors, CC BY 4.0 (credited in CREDITS.md) | `datapack` (or `sketchfab` with your token) |
| 5 | Ambience audio | `Data/audio` | ~0.1 GB | freesound.org, CC0 plus one CC BY 4.0 | `datapack` |
| 6 | Unreal template content: third-person character, input, vehicle template, level prototyping, building materials | `Content/Characters`, `ThirdPerson`, `Input`, `LevelPrototyping`, `VehicleTemplate`, `Vehicles`, `Building` | ~2 GB | Your UE 5.8 install (Unreal Engine EULA; Epic does not allow re-hosting) | `templates` |
| 7 | Fab assets | `Content/HighPoly_Tree_Model` (+ optional `Content/Megaplant_Library`) | ~1 GB | Fab; needs your own Epic account | `fab` (manual, see below) |
| 8 | The city level and imported assets | `Content/Butwal/...` | ~20-40 GB with DDC | Built headlessly by `Tools/ue_build_world.py` from 1-7 | `compile` then `build` |
| 9 | NonCommercial vehicles (optional) | `Data/sketchfab_personal` | ~0.1 GB | Sketchfab, CC BY-NC / NC-SA. Off by default | `sketchfab --personal` |

### The data pack
The data pack release has `Galli_DataPack_part1.zip`, `..._part2.zip` and `Galli_DataPack_manifest.json` attached. `setup_content.py datapack` downloads them into `.downloads/`, checks every path inside them, unpacks them into the repo, and then runs `scripts/relocate_paths.py`. That last step rewrites the absolute paths inside generated index files so they point at your checkout.

The pack never contains the original author's private data, the NonCommercial vehicles, Fab content, or Unreal template content. Maintainers build it with `scripts/make_data_pack.py`; see [RELEASING.md](RELEASING.md).

### Fab assets
Fab content can't be downloaded by a script. For each item:
1. Open the listing, sign in with your Epic account and click **Add to My Library**. Both items are free.
2. Choose **Epic Games Launcher > Library > Fab Library > Add to project > GalliPoC**, or use **Window > Fab** inside the editor.
3. Check that it ended up in the folder shown. `setup_content.py fab` reports what is still missing.

| Asset | Folder | Used for | Required? |
|---|---|---|---|
| "HighPoly Tree Model" by Next Spring (CC BY 4.0) | `Content/HighPoly_Tree_Model` | park trees | yes |
| Megaplant library (Fab/Quixel) | `Content/Megaplant_Library` | a few hero plants | optional (falls back to engine PCG trees) |

### Rebuilding instead of downloading (`generate`)
If you change the rules in `Data/` or the map package, you can regenerate pieces 1-2 yourself. **A full citywide run currently stops at the character gate (next section)**, so start from the data pack and re-run only the steps you need:
```powershell
python scripts\setup_content.py generate     # ~1-3 h; needs Blender 5.x for facades
python scripts\setup_content.py build        # headless UE world build (~1 h)
```
`sh Tools/run_full_rebuild.sh` (Git Bash) does the same in one go. To rebuild `map_data/` from scratch from OSM and DEMs, see [pipeline/butwal/README.md](../pipeline/butwal/README.md).

### The character gate
Butwal is divided into surveyed character zones (old bazaar, residential, institutional ...). `make_facade_specs`, `make_parts`, `make_meshes`, `blender_facades` and `make_clutter` check every building against that survey before they write anything. They stop with `PendingResolutionError` if any building is unresolved.

- The zone evidence is in `Data/survey_batches/character/`.
- **1,424 of 45,778 buildings are still "pending"** (they fall in exception areas that nobody has reviewed), so citywide runs are held. The data pack was generated before the gate existed.
- Small runs work: `make_parts.main(specs, output_dir, assignment)` accepts a scoped list of resolved buildings and a fresh output folder outside the repo.
- Reviewing the pending buildings would unlock full rebuilds. It's one of the most useful things a contributor could do. Please don't bypass the gate.

### Using it commercially
FABDEM terrain is non-commercial. Delete `Data/terrain_source.json` to fall back to the ALOS AW3D30 terrain, then regenerate everything that depends on height. Don't use the published data pack, because it is built on FABDEM. Check the terms of every asset in [CREDITS.md](../CREDITS.md) too. This isn't legal advice.

## Known gaps
- **Nobody has yet built the Unreal level from a fresh clone of this repo.** If you try, please open an issue with your log, whether or not it works.
- Our own PC builds were made from **hand-reviewed practice maps** (`/Game/DotPractice/...`) that were edited in the editor and not generated. Those maps aren't reproducible from this repo. `build` produces the generated city level `L_Butwal`, which is the base those maps started from. Expect differences in a few hand-polished spots.
- Unreal's template folder layout changes between engine versions. If `templates` can't find a folder, create a throwaway project from the *Third Person* and *Vehicle* templates in the launcher, and copy the folders it names.
