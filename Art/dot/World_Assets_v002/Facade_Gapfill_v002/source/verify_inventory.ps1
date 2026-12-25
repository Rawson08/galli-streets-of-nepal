param([string]$Root=(Split-Path $PSScriptRoot -Parent))
$ErrorActionPreference='Stop';$inventory=Join-Path $Root 'SHA256SUMS.txt';$checked=0
foreach($line in [IO.File]::ReadAllLines($inventory)){
 if($line -notmatch '^([a-f0-9]{64})\s+(\d+)\s+(.+)$'){throw 'Invalid inventory line'};$expected=$Matches[1];$bytes=[long]$Matches[2];$relative=$Matches[3]
 if([IO.Path]::IsPathRooted($relative)-or $relative -match '(^|[\\/])\.\.([\\/]|$)'){throw 'Unexpected inventory path'};$p=Join-Path $Root $relative
 if((Get-Item -LiteralPath $p).Length -ne $bytes -or (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expected){throw "Inventory mismatch: $relative"};$checked++
}
$files=@(Get-ChildItem -LiteralPath $Root -File -Recurse);if($files.Count -ne $checked+1){throw 'Uninventoried file'}
if(@($files|Where-Object Extension -eq '.glb').Count -ne 2){throw 'Unexpected geometry export count'}
if(@($files|Where-Object Extension -match '^\.(ttf|ttc|otf|woff|woff2)$').Count){throw 'Bundled font found'}
foreach($qa in @('art_and_recipe_validation.json','window_validation.json','sign_path_validation.json','existing_pack_audit.json')){if((Get-Content -LiteralPath (Join-Path $Root ('qa/'+$qa)) -Raw|ConvertFrom-Json).status -ne 'PASS'){throw "Incomplete QA: $qa"}}
$m=Get-Content -LiteralPath (Join-Path $Root 'manifest.json') -Raw|ConvertFrom-Json
if($m.signs.Count -ne 3 -or $m.surfaces.Count -ne 3 -or $m.recipes.Count -ne 4 -or $m.new_geometry_family_count -ne 1){throw 'Incomplete package'}
[ordered]@{status='PASS';files=$files.Count;bytes=($files|Measure-Object Length -Sum).Sum;hash_entries_checked=$checked;sign_designs=3;surface_sets=3;recipes=4;new_mesh_LODs=2;inventory_sha256=(Get-FileHash -LiteralPath $inventory -Algorithm SHA256).Hash.ToLowerInvariant()}|ConvertTo-Json
