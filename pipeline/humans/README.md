# tools/humans: the realistic people pipeline (v6-humans)

> **In this repo:** step 2 (Blender + MPFB) is engine-independent. Steps 3-5 refer to the earlier Godot prototype (see `../legacy_godot/`). The MPFB extension and the MakeHuman asset packs are not included: download MPFB 2 and the CC0 / CC-BY MakeHuman packs from https://static.makehumancommunity.org/ .

This rebuilds `assets/humans/bodies/*` in the v6_humans copy. All of it runs headless.

1. **One-time setup.** It is already done in this folder.
   - The MPFB 2.0.17 extension is unzipped into `blender_user/extensions/user_default/mpfb`.
   - The CC0 / CC-BY MakeHuman asset packs are unzipped into `blender_user/extensions/.user/user_default/mpfb/data`. The download zips are in `dl/`.
   - Set `BLENDER_USER_RESOURCES` to this `blender_user` folder, so the shared portable Blender is not touched.
2. **Build the bodies in Blender.** Run `make_bodies.py` (the library is defined in `bodies.json`):
   ```
   set BLENDER_USER_RESOURCES=pipeline/humans/blender_user
   blender -b --python make_bodies.py -- [names]
   ```
   This writes `out/<name>.json` and `out/<name>.bin`: the A-pose mesh, game_engine rig weights, race shapes, ARKit face units and visemes.
3. **Convert for Godot.** Run `res://tests/v6_humans/convert_bodies.tscn` (through `godot_run.py`, `--headless`).
   - It writes `.scn` and `.json` files to `assets/humans/bodies` and copies textures to `assets/humans/tex`.
   - Run `--import` afterwards if there are new textures.
4. **Calibrate.** Run `res://tests/v6_humans/calib.tscn`. It writes `foot_lift` (soles on the floor) and `idle_k` (standing height) into each `.json`. **Always run this after step 3**, because step 3 rewrites the json files.
5. **Check.** Run `res://tests/v6_humans/humans_test.tscn`. For pictures, run `shots.tscn -- --mode=after|before` and `hair_sheet.tscn`.

Helpers:
- `check.sh` parse-checks scripts.
- `suite.sh` runs test scenes and prints one summary line each.
- `thumbsheet.py` makes a contact sheet of asset thumbnails.

Asset licences are listed in `agents_work/v6_humans/assets/humans/CREDITS.md`.
