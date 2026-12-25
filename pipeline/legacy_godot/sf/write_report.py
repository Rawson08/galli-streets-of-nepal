try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
# cx-sf: assemble the final evidence report from preserved serial-run results.
import pathlib, json, shutil, re
ROOT=pathlib.Path(gp("@ws")); LOG=ROOT/'_bmad-output/v6/codex_jobs/sf'
report=ROOT/'_bmad-output/v6/sketchfab_integration_report.md'
if report.exists():
    backup=ROOT/'backups/sketchfab_integration_report.md_2026-10-11_pre-sf'
    if not backup.exists():shutil.copy2(report,backup)
text='''# Sketchfab integration — Galli: Streets of Nepal

# cx-sf

MAIN: `<workspace>/galli-prototype`, Godot 4.7.2. Twelve staged sources produce thirteen prepared GLBs: six aircraft variants, two bus variants, two bike visuals and three props. Existing simulation systems remain in control; procedural resources remain available through missing-resource fallback and `--no-sf`.

## Integrated assets

| Game selection | Prepared asset directory | Dimension / animation |
|---|---|---|
| Rescue / police helicopter | `assets/aircraft/sf/heli_light`, `heli_police` | AS350: 10.69 m rotor; separate main/tail rotors |
| Army transport helicopter | `assets/aircraft/sf/heli_army` | Mi-8-family source: 21.2 m rotor; separate main/tail rotors |
| ATR airliner | `assets/aircraft/sf/atr` | Detailed ATR72-600: 27.05 m span; separate twin props and control surfaces |
| Trainer | `assets/aircraft/sf/trainer` | C172: 11 m span; separate prop/control surfaces |
| Bhunbhune gyrocopter | `assets/aircraft/sf/gyro` | Midwest Hornet: 8.4 m rotor; separate rotor/pusher prop |
| Bus variants `sf_viking`, `sf_tata_bus` | `assets/vehicles/sf/viking`, `tata_bus` | 11.3 / 8.5 m length; four independent wheels, two LODs |
| Existing bike variants `commuter150`, `sport` | `assets/vehicles/sf/pulsar150`, `cb125r` | Pulsar / CB125R: 1.33 / 1.36 m wheelbase; separate wheel/fork, two LODs |
| Existing rooftop tank placements | `assets/vehicles/sf/tank`, `tank_500` | 1.3 m tall; black / neutral blue; original solid colliders |
| Existing shop-front LPG placements | `assets/vehicles/sf/lpg` | 0.6 m tall, 0.324 m wide; matched 0.34 × 0.6 m collider |

Only adapted GLBs with required embedded textures were shipped. Trusted Blender tools imported model data with automatic script execution disabled; no staging executable or script ran. Original airline names, registrations, operator graphics and prominent manufacturer markings were replaced with neutral finishes. ATR passenger windows and C172 instrument textures were preserved. Exact credit paragraphs from staged `CREDITS.md` were appended to aircraft and vehicle credits; original credits were scoped to their fallback assets.

Aircraft meshes use +Y up / +Z forward. Main and tail hubs match existing `air_types.gd` values. Gear geometry matches existing simulated contacts. Upper mast/deck geometry and the army aft boom were adapted locally to those hubs. Masses, inertia, forces, flight handling, type data and collision definitions were not changed. Original simplified hull boxes still do not trace every wingtip/fin/strut. Aircraft burn appearance now also covers imported PBR materials.

Buses use the existing VehicleModels / VehicleKit selection, palette, damage ownership and LOD path; model footprints follow the existing size-adoption mechanism. Source doors remain fixed because safe individual panel geometry and the complete authored interior contract are absent. RHD occupant anchors are supplied. Bikes retain the existing lean, rider rig, steer/spin and physics, with preserved lamp surfaces, repaint cleanup and distant wreck appearance. Their existing variants select these new visuals; they are not additional handling types.

Rooftop tanks are batched in 150 m chunks, with visibility culling. No extra world RNG draws were added. LPG stays a dynamic explosive prop with its existing mass and behavior. The world cache key distinguishes `--no-sf`.

## Skipped models

| Source | Reason / retained behavior |
|---|---|
| Twin Otter `62272b3249514ac79ea73a1748ef694f` | Thick rectangular wings, coarse joined geometry and poor proportions. At 19.8 m span, source length becomes about 13.17 m versus about 15.77 m for the aircraft class. Existing procedural STOL remains. |
| Cheaper ATR `1e1a7186f7444d288675262fcee44744` | Detailed `0e34…` alternative has better airframe detail and already separated moving parts at a practical triangle count. |
| Cargo tempos `940e4bfa9ab14c6cb3a6c5b0199564f1`, `9c94e65aa7eb494a953e5c506d1287b2` | Open cargo bed / enclosed cargo box do not match the passenger Safa type. Existing passenger tempo remains. |
| Cycle rickshaw `704a942b531846bfbbfa067c24d501a5` | Indonesian becak: front passenger pod and rear driver. Nepal's Terai layout is materially different. No misleading substitution. |
| Scorpio `027c4f62a76e402c8540e3e7670b583e` | Unresolved provenance: empty author description and game/mod-style internal material/panel names; original rights chain was not supplied and source lookup returned 403. This is an inference, not proof of copying. Existing generic jeep/SUV remains. |
| Thar Prisma `6e723690d42748ad9887ce2d7dfa1acc` | Boxy low-detail geometry, opaque windows and awkward spare-wheel presentation reduce realism. Existing generic jeep remains. |

## Tests

All Godot runs used the specified absolute Python interpreter with `-I`, shared runner and 900 s limit, strictly one engine at a time. Logs and JSON evidence are in `codex_jobs/sf`.

| Harness | Completed | FAIL | SCRIPT / parse errors | Engine exit | Log |
|---|---|---:|---:|---|---|
'''
jobs=['import','assets','assets_fallback','vehicles','vehicles_fallback','air_boot_gyro_heli','air_atr_glider','autotest','cars','vphys','vmodels','cheats','shots','perf_after']
for job in jobs:
    p=LOG/(job+'_result.json')
    if not p.exists():text+=f'| {job} | pending | — | — | — | — |\n';continue
    r=json.loads(p.read_text(encoding='utf-8'))
    exit_state='teardown stopped after completion' if r['shutdown_stopped'] else str(r['rc'])
    text+=f"| {job} | {'yes' if r['completed'] else 'NO'} | {r['fail_lines']} | {r['script_errors']} | {exit_state} | [{pathlib.Path(r['log']).name}](codex_jobs/sf/{pathlib.Path(r['log']).name}) |\n"
text+='''
Large-world harnesses on this machine can print their final assertion marker and then stall during engine teardown. Such rows explicitly record interrupted shutdown and a nonzero wrapper exit; they are not clean engine exits. Only verified children of this task's runner were stopped, after waiting 60 seconds beyond completion. The baseline performance and rooftop audit exhibited the same behavior. Required assertion counts and script errors are reported separately.

The additional roof audit checked 40,007 collider registrations: zero non-solid player/Jolt props, 6,105 tank registrations and zero tank walk-throughs. It also reported pre-existing parapet walk-through cases; this integration does not claim those unrelated cases were repaired. Focused contracts check model selection/fallback, dimensions, pivot/hub alignment, grounded wheels, actual prop spin, damage-array isolation and repaint/burn lifecycle.

## Screenshots

Windowed harness: `tests/sf_shots/sf_shots.tscn`, adapted from the existing air and vehicle shot scenes. Each aircraft has front/rear apron views and an actual flying view; the retained Twin Otter is included for comparison. Road views show each accepted bus and bike on a real Butwal road with surrounding traffic, plus retained Safa and generic jeep. Detail views cover the three props.

'''
shots=sorted((LOG/'shots').glob('*.png'))
text+=f'{len(shots)} individual shots:\n\n'
for p in shots:text+=f'- [{p.stem}](codex_jobs/sf/shots/{p.name})\n'
text+='''
Visual inspection results are recorded in [shot_review.md](codex_jobs/sf/shot_review.md).

## Performance, review and files

'''
for label,pattern in [('baseline (--no-sf)','perf_baseline.log'),('after','perf_after*.log')]:
    candidates=sorted(LOG.glob(pattern),key=lambda p:p.stat().st_mtime)
    if candidates:
        for line in candidates[-1].read_text(encoding='utf-8',errors='replace').splitlines():
            if '[B]' in line and ('fps' in line or 'done' in line):text+=f'- {label}: `{line}`\n'
text+='''
The brief performance sample is a diagnostic, not a controlled benchmark of every imported model. Dense-city traffic/model selection and background streaming vary between runs.

Three independent reviewers identified bike missing-LOD fallback, stale repaint LODs, bike lamp behavior and bike/aircraft burn materials. These were patched and focused checks added. See [review_triage.md](codex_jobs/sf/review_triage.md).

Existing files changed: `scripts/aircraft/aircraft.gd`, `scripts/vehicle_models.gd`, `scripts/bike_kit.gd`, `scripts/vehicle.gd`, `scripts/world.gd`, `scripts/sim.gd`, `scripts/world_cache.gd`, both matching `CREDITS.md`. New runtime loaders: `scripts/aircraft/sf_models.gd`, `scripts/sf_bikes.gd`, `scripts/sf_props.gd`. New contracts and windowed harnesses: `tests/sf_shots`. Trusted preparation/review/serial-run tooling: `pipeline/sf`.

Each existing file's first pre-edit snapshot is retained under `<workspace>/backups/*_2026-10-11_pre-sf`; duplicate basenames use relative-path prefixes. Nothing was deleted. Preparation metrics and per-source details: [aircraft_integration_notes.md](codex_jobs/sf/aircraft_integration_notes.md), [vehicle_integration_notes.md](codex_jobs/sf/vehicle_integration_notes.md), `aircraft_prepared.json`, `vehicle_prepared.json`, `props_preparation.json`.
'''
report.write_text(text,encoding='utf-8')
print(report)
