# Screenshot/fps tour of the main stops (2-11) and the QA stops (33-37). Output: Saved\Tour\<stamp>\.
# Usage:  powershell -NoProfile -File Tools\tour.ps1      (set $env:GALLI_UE_DIR if UE is not in the default folder)
# NB: run it from PowerShell, not Git Bash - Git Bash rewrites /Game/... arguments into Windows paths.
$root = Split-Path -Parent $PSScriptRoot
$ue = if ($env:GALLI_UE_DIR) { $env:GALLI_UE_DIR } else { "C:\Program Files\Epic Games\UE_5.8" }
$editor = Join-Path $ue "Engine\Binaries\Win64\UnrealEditor.exe"
$uproject = Join-Path $root "GalliPoC.uproject"
foreach ($a in @('-GalliTour=10 -GalliTourStart=2', '-GalliTour=28 -GalliTourStart=33')) {
    $p = Start-Process $editor -ArgumentList ('"' + $uproject + '" /Game/Butwal/L_Butwal -game -windowed -ResX=1920 -ResY=1080 ' + $a) -PassThru
    $p.WaitForExit(1200000) | Out-Null
    $d = Get-ChildItem (Join-Path $root "Saved\Tour") | Sort-Object LastWriteTime | Select-Object -Last 1
    $d.FullName
    Get-Content (Join-Path $d.FullName fps.txt)
}
