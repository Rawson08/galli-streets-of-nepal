# scripts/: setup and maintenance

| Script | For | What it does |
|---|---|---|
| [`setup_content.py`](setup_content.py) | everyone | **Gets everything that isn't in git.** It downloads the data pack, copies the UE template content, prints the Fab checklist, re-downloads Poly Haven and Sketchfab assets on request, regenerates Data, compiles C++ and builds the level headlessly. `check` gives a read-only status report. Run `python scripts/setup_content.py --help` |
| [`relocate_paths.py`](relocate_paths.py) | everyone | Rewrites the absolute paths stored in generated `Data/` index files so they point at your checkout. It runs automatically after `datapack` and before `build` |
| [`make_data_pack.py`](make_data_pack.py) | maintainers | Builds `Galli_DataPack_part*.zip` and the manifest for a GitHub Release. It never includes private, NonCommercial, Fab or Unreal template content |
| [`_portabilize.py`](_portabilize.py) | history | One-off migration that replaced the original workstation's hard-coded `D:\` paths with `galli_paths.gp(...)`. Kept for transparency; it's safe to re-run |
| [`_sanitize_provenance_json.py`](_sanitize_provenance_json.py) | history | One-off migration that made the provenance strings in tracked JSON files repo-relative |

All scripts use [`galli_paths.py`](../galli_paths.py) to resolve paths, and they **never delete**: replaced files are moved to `.trash/<timestamp>/`.
