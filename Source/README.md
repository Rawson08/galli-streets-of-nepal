# Source/: C++ modules

| Module | Type | What it does |
|---|---|---|
| [`GalliPoC/`](GalliPoC/) | Runtime | The game: player controller (walk, drive, fly, teleports), drivable vehicles, HUD and minimap, road-centreline helper, pedestrian autopilot, opt-in QA tests |
| [`GalliEditor/`](GalliEditor/) | Editor | Helpers that `Tools/ue_build_world.py` calls from Python to build the level: landscape from raw, static meshes from `.gmesh`, instances from `.ginst`, landscape height patches |
| `GalliPoC.Target.cs` / `GalliPoCEditor.Target.cs` | build targets | Game and editor targets (UE 5.8, Win64) |

## Building
Open `GalliPoC.uproject` and accept the "rebuild modules" prompt, or run the build from the command line:
```powershell
& "$env:GALLI_UE_DIR\Engine\Build\BatchFiles\Build.bat" GalliPoCEditor Win64 Development -Project="$PWD\GalliPoC.uproject" -WaitMutex
```
You need Visual Studio 2022 or 2026 with *Game development with C++*. Binaries go to `Binaries/` and `Intermediate/`, which are git-ignored.

## Conventions
- Unreal naming (`A`, `U`, `F`, `E` prefixes). Public headers go in `Public/`, implementation in `Private/`.
- Runtime data comes from `Data/*.json` via `FPaths::ProjectDir()/Data`. The packaging settings stage those files.
- QA and test modes are **opt-in command-line switches**. They write only under `Saved/` and never change normal play.
