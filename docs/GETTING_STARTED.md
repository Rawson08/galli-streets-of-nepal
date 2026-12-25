# Getting started (contributors)

> **The data pack is not published yet**, so the PC version cannot be built from this repository alone for now. The browser game in [`web/`](../web/README.md) needs nothing extra.

> Only want to play? Download the zip from [Releases](../../../releases); you don't need anything on this page.

## 1. What you need

| Tool | Version | Needed for | Notes |
|---|---|---|---|
| Windows | 10/11 64-bit | everything | The project is Windows-first. The Python tools also run on Linux and macOS |
| Git | any recent | cloning | |
| Python | **3.13** | `Tools/`, `pipeline/`, `scripts/` | `py -3.13 -m venv .venv`, then `pip install -r requirements.txt` |
| Unreal Engine | **5.8.3** | opening, building and packaging the game | Install from the Epic Games Launcher. Turn on "Templates and Feature Packs" |
| Visual Studio | 2022 or 2026, with *Game development with C++* | compiling `Source/` | UE prompts you to build the modules on first open |
| Blender | 5.x | `generate` (facades, vehicle prep) | Only needed if you regenerate Data/ yourself. Set `GALLI_BLENDER` if it's not on PATH |
| Disk | ~120 GB free | engine (~35 GB), DDC/shader cache (~40 GB), project (~30 GB) | Put the DDC on a big drive: see [tips](#tips) |
| GPU | DX12, 6 GB+ VRAM | editor | Hardware ray tracing must stay **off** (`r.RayTracing=False`), because it crashes this project |

## 2. Clone and install the Python bits
```powershell
git clone https://github.com/Rawson08/galli-streets-of-nepal.git
cd galli-streets-of-nepal
py -3.13 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

Tell the scripts where Unreal lives if it isn't in the default `C:\Program Files\Epic Games\UE_5.8`:
```powershell
setx GALLI_UE_DIR "D:\UnrealEngine\UE_5.8"     # open a new terminal afterwards
```
Other optional settings are listed in [`secrets/.env.example`](../secrets/.env.example).

## 3. Get the content
```powershell
.venv\Scripts\python scripts\setup_content.py check     # read-only report
.venv\Scripts\python scripts\setup_content.py all       # datapack -> templates -> fab -> compile -> build -> check
```
The `fab` step prints a short checklist of free Fab assets. You add these yourself through the Epic Games Launcher; see [GETTING_CONTENT.md](GETTING_CONTENT.md#fab-assets). Re-run `build` after adding them.

## 4. Open and play
- **Editor:** double-click `GalliPoC.uproject`. Accept "rebuild modules" the first time; this needs Visual Studio. Open `/Game/Butwal/L_Butwal` and press Play.
- **Quick play without the editor UI:** run `Play_Butwal.bat`.
- **Screenshot tour (QA):** run `powershell -File Tools\tour.ps1`. Results go to `Saved\Tour\<stamp>\`.

## 5. Packaging a playable build
In the editor: **Platforms > Windows > Package Project**, choosing *Shipping* or *Development*. Alternatively, use the command line:
```powershell
& "$env:GALLI_UE_DIR\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun -project="$PWD\GalliPoC.uproject" `
  -platform=Win64 -clientconfig=Shipping -build -cook -stage -pak -archive -archivedirectory="$PWD\..\galli_build"
```
Maintainers publish builds as described in [RELEASING.md](RELEASING.md).

## Tips
- **The first editor open is slow** (30-90 minutes) while shaders and the DDC build. Later opens are fast.
- **C: drive is small?** Move the shared DDC and Zen caches to a big drive. Set `UE-SharedDataCachePath=D:\UnrealCache\DDC`, or create directory junctions for `%LOCALAPPDATA%\UnrealEngine\Common\DerivedDataCache` and `...\Zen`.
- **Git Bash rewrites `/Game/...` arguments** into Windows paths. Launch UE command lines from PowerShell or cmd, which is why `Tools\tour.ps1` is a PowerShell script.
- **Never commit** `Content/`, `Saved/`, `Binaries/`, `Intermediate/` or `DerivedDataCache/`. They're git-ignored for a reason.
