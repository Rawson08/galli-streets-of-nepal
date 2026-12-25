# Rebuilds the Butwal level headlessly (UE world build only; run the Python generators first).
# Moves the previous level to .trash\ first (never deletes).
# Usage:  powershell -NoProfile -File Tools\run_build.ps1      (set $env:GALLI_UE_DIR if UE is not in the default folder)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$ue = if ($env:GALLI_UE_DIR) { $env:GALLI_UE_DIR } else { "C:\Program Files\Epic Games\UE_5.8" }
$env:GALLI_ROOT = $root
$level = Join-Path $root "Content\Butwal\L_Butwal.umap"
if (Test-Path $level) {
    $dest = Join-Path $root (".trash\level_" + (Get-Date -Format yyyyMMdd_HHmmss))
    New-Item -ItemType Directory $dest -Force | Out-Null
    Move-Item $level $dest
}
New-Item -ItemType Directory (Join-Path $root "Saved\Logs") -Force | Out-Null
& (Join-Path $ue "Engine\Binaries\Win64\UnrealEditor-Cmd.exe") (Join-Path $root "GalliPoC.uproject") -run=pythonscript `
    "-script=$((Join-Path $root 'Tools\ue_build_world.py') -replace '\\','/')" -unattended -nop4 -nosplash `
    "-abslog=$((Join-Path $root 'Saved\Logs\build_world.log') -replace '\\','/')" | Out-Null
"EXIT $LASTEXITCODE"
