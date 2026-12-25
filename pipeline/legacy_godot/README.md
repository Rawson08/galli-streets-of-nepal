# pipeline/legacy_godot/: earlier Godot prototype tooling (reference only)

The project started as a Godot 4 prototype before moving to Unreal Engine 5. These scripts integrated assets into that Godot project and ran its test scenes. They're kept for reference and for anyone porting ideas back to Godot. **They're not used by the Unreal build** and they expect a Godot project that isn't in this repo.

- `sf/`: vehicle, aircraft and prop preparation plus checks (trusted Blender, run with `--disable-autoexec`), credit appenders, review diffs.
- `humans_godot_tests/`: shell runners for the Godot humans test scenes. They need `GALLI_GODOT_RUN` and `GALLI_GODOT_PROJECT`.
