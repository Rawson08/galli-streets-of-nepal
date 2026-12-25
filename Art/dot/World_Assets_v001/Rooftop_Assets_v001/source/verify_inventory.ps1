param([string]$Root=(Split-Path $PSScriptRoot -Parent))
$ErrorActionPreference='Stop'
$inventory=Join-Path $Root 'SHA256SUMS.txt';$checked=0
foreach($line in [IO.File]::ReadAllLines($inventory)){
 if($line -notmatch '^([a-f0-9]{64})\s+(\d+)\s+(.+)$'){throw 'Invalid inventory line'}
 $expectedHash=$Matches[1];$expectedBytes=[long]$Matches[2];$relative=$Matches[3]
 if($relative -match '(^|[\\/])\.\.([\\/]|$)' -or [IO.Path]::IsPathRooted($relative)){throw 'Unexpected inventory path'}
 $file=Join-Path $Root $relative
 if((Get-Item -LiteralPath $file).Length -ne $expectedBytes){throw "Length mismatch: $relative"}
 if((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expectedHash){throw "Hash mismatch: $relative"}
 $checked++
}
$files=@(Get-ChildItem -LiteralPath $Root -File -Recurse)
if($files.Count -ne $checked+1){throw 'Uninventoried or missing file'}
$manifest=Get-Content -LiteralPath (Join-Path $Root 'manifest.json') -Raw|ConvertFrom-Json
$qa=Get-Content -LiteralPath (Join-Path $Root 'qa/geometry_and_glb_validation.json') -Raw|ConvertFrom-Json
if($qa.status -ne 'PASS' -or $manifest.assets.Count -ne 13 -or $qa.GLBs -ne 26 -or $qa.saved_blend_identity_meshes_verified -ne 26){throw 'Geometry validation incomplete'}
if(@($files|Where-Object Extension -eq '.glb').Count -ne 26){throw 'GLB count mismatch'}
[ordered]@{status='PASS';files=$files.Count;bytes=($files|Measure-Object Length -Sum).Sum;sha256_entries_checked=$checked;assets=13;GLBs=26;source_blend_meshes_verified=$qa.saved_blend_identity_meshes_verified;inventory_sha256=(Get-FileHash -LiteralPath $inventory -Algorithm SHA256).Hash.ToLowerInvariant()}|ConvertTo-Json
