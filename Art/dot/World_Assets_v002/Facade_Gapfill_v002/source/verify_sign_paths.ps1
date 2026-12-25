param([string]$Root=(Split-Path $PSScriptRoot -Parent))
$ErrorActionPreference='Stop';Add-Type -AssemblyName PresentationCore;Add-Type -AssemblyName WindowsBase
[Windows.Media.RenderOptions]::ProcessRenderMode=[Windows.Interop.RenderMode]::SoftwareOnly
$signs=Get-Content -LiteralPath (Join-Path $Root 'signs/sign_definitions.json') -Raw|ConvertFrom-Json;$reports=@()
foreach($s in $signs){
 [xml]$svg=Get-Content -LiteralPath (Join-Path $Root $s.files.outlined_svg) -Raw
 $prefix=if($svg.svg.path.'fill-rule' -eq 'nonzero'){'F1'}else{'F0'};$geometry=[Windows.Media.Geometry]::Parse(($prefix+$svg.svg.path.d));$visual=[Windows.Media.DrawingVisual]::new();$dc=$visual.RenderOpen();$dc.DrawGeometry([Windows.Media.Brushes]::White,$null,$geometry);$dc.Close()
 $rt=[Windows.Media.Imaging.RenderTargetBitmap]::new(2048,336,96,96,[Windows.Media.PixelFormats]::Pbgra32);$rt.Render($visual);$v=[byte[]]::new(2048*336*4);$rt.CopyPixels($v,2048*4,0)
 $stream=[IO.File]::OpenRead((Join-Path $Root $s.files.mask));try{$dec=[Windows.Media.Imaging.PngBitmapDecoder]::new($stream,[Windows.Media.Imaging.BitmapCreateOptions]::PreservePixelFormat,[Windows.Media.Imaging.BitmapCacheOption]::OnLoad)}finally{$stream.Dispose()}
 $bmp=[Windows.Media.Imaging.FormatConvertedBitmap]::new($dec.Frames[0],[Windows.Media.PixelFormats]::Bgra32,$null,0);$p=[byte[]]::new(2048*336*4);$bmp.CopyPixels($p,2048*4,0);$differences=0
 for($i=3;$i -lt $p.Length;$i+=4){if($p[$i] -ne $v[$i]){$differences++}}
 if($differences){throw "Outlined SVG/text-mask alpha mismatch: $($s.id), $differences pixels"}
 $reports+=@{id=$s.id;svg_xml='PASS';outlined_path_vs_png_alpha_different_pixels=0;no_font_required=$true}
}
@{status='PASS';signs=$reports}|ConvertTo-Json -Depth 5|Set-Content -LiteralPath (Join-Path $Root 'qa/sign_path_validation.json') -Encoding utf8
Write-Output 'THREE_SIGN_PATH_ALPHA_COMPARISONS_PASS'
