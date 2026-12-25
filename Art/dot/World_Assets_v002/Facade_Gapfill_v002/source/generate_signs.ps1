param([string]$Root=(Split-Path $PSScriptRoot -Parent))
$ErrorActionPreference='Stop';Add-Type -AssemblyName PresentationCore;Add-Type -AssemblyName WindowsBase
[Windows.Media.RenderOptions]::ProcessRenderMode=[Windows.Interop.RenderMode]::SoftwareOnly
$utf8=[Text.UTF8Encoding]::new($false);$ci=[Globalization.CultureInfo]::InvariantCulture
function Write-New([string]$Name,[string]$Text){$p=Join-Path $Root $Name;if(Test-Path -LiteralPath $p){throw "Refusing overwrite $p"};[IO.File]::WriteAllText($p,$Text,$utf8)}
function Brush([string]$Color){[Windows.Media.SolidColorBrush]::new([Windows.Media.ColorConverter]::ConvertFromString($Color))}
function Save-Png($Name,$Visual,$WhiteRGB){$p=Join-Path $Root $Name;if(Test-Path -LiteralPath $p){throw 'PNG exists'};$rt=[Windows.Media.Imaging.RenderTargetBitmap]::new(2048,336,96,96,[Windows.Media.PixelFormats]::Pbgra32);$rt.Render($Visual);$raw=[byte[]]::new(2048*336*4);$rt.CopyPixels($raw,2048*4,0);if($WhiteRGB){for($i=0;$i -lt $raw.Length;$i+=4){$raw[$i]=255;$raw[$i+1]=255;$raw[$i+2]=255}};$img=[Windows.Media.Imaging.BitmapSource]::Create(2048,336,96,96,[Windows.Media.PixelFormats]::Bgra32,$null,$raw,2048*4);$enc=[Windows.Media.Imaging.PngBitmapEncoder]::new();$enc.Frames.Add([Windows.Media.Imaging.BitmapFrame]::Create($img));$stream=[IO.File]::Open($p,[IO.FileMode]::CreateNew);try{$enc.Save($stream)}finally{$stream.Dispose()}}
$definitions=@(
 @{id='sample_grocer';text='नमुना किराना';meaning='Sample grocery; fictional generic text';bg='#124B43';fg='#F8EFD8';accent='#E7AA52'},
 @{id='sample_clothing';text='नमुना कपडा पसल';meaning='Sample clothing shop; fictional generic text';bg='#23324D';fg='#FAF1DC';accent='#B9CABC'},
 @{id='sample_eatery';text='नमुना भोजनालय';meaning='Sample eatery; fictional generic text';bg='#F3E5C9';fg='#613C2D';accent='#A85E3F'}
)
$type=[Windows.Media.Typeface]::new([Windows.Media.FontFamily]::new('Mangal'),[Windows.FontStyles]::Normal,[Windows.FontWeights]::Bold,[Windows.FontStretches]::Normal);$gt=$null;if(!$type.TryGetGlyphTypeface([ref]$gt)-or $gt.FontUri.LocalPath -notmatch 'MANGALB\.TTF$'){throw 'Mangal Bold missing'}
$records=@()
foreach($s in $definitions){
 $ft=[Windows.Media.FormattedText]::new($s.text,[Globalization.CultureInfo]::GetCultureInfo('ne-NP'),[Windows.FlowDirection]::LeftToRight,$type,256.0,[Windows.Media.Brushes]::White,1.0)
 $geom=$ft.BuildGeometry([Windows.Point]::new(0,0));$b=$geom.Bounds;$scale=[math]::Min(1848/$b.Width,208/$b.Height);$offsetX=(2048-$b.Width*$scale)/2-$b.X*$scale;$offsetY=(336-$b.Height*$scale)/2-$b.Y*$scale
 $geom.Transform=[Windows.Media.MatrixTransform]::new([Windows.Media.Matrix]::new($scale,0,0,$scale,$offsetX,$offsetY));$baked=[Windows.Media.Geometry]::Combine($geom,[Windows.Media.Geometry]::Empty,[Windows.Media.GeometryCombineMode]::Union,$null)
 $d=$baked.ToString($ci);$rule='evenodd';if($d.StartsWith('F1')){$rule='nonzero';$d=$d.Substring(2)}elseif($d.StartsWith('F0')){$d=$d.Substring(2)}
 $svg="<svg xmlns=`"http://www.w3.org/2000/svg`" width=`"2048`" height=`"336`" viewBox=`"0 0 2048 336`"><title>$($s.text) — fictional sample sign</title><desc>Original layout; Mangal Bold whole-phrase graphic; no font embedded; visible face 2.93 x 0.48 m is an illustrative model size.</desc><rect width=`"2048`" height=`"336`" fill=`"$($s.bg)`"/><rect x=`"24`" y=`"24`" width=`"2000`" height=`"288`" fill=`"none`" stroke=`"$($s.accent)`" stroke-width=`"5`"/><path fill=`"$($s.fg)`" fill-rule=`"$rule`" d=`"$d`"/></svg>"
 Write-New "signs/$($s.id)__Outlined.svg" $svg
 $visual=[Windows.Media.DrawingVisual]::new();$dc=$visual.RenderOpen();$dc.DrawRectangle((Brush $s.bg),$null,[Windows.Rect]::new(0,0,2048,336));$dc.DrawRectangle($null,[Windows.Media.Pen]::new((Brush $s.accent),5),[Windows.Rect]::new(24,24,2000,288));$dc.DrawGeometry((Brush $s.fg),$null,$baked);$dc.Close();Save-Png "signs/$($s.id)__Artwork.png" $visual $false
 $mask=[Windows.Media.DrawingVisual]::new();$dc=$mask.RenderOpen();$dc.DrawGeometry([Windows.Media.Brushes]::White,$null,$baked);$dc.Close();Save-Png "signs/$($s.id)__TextMask.png" $mask $true
 $v=[Windows.Media.DrawingVisual]::new();$dc=$v.RenderOpen();$dc.DrawText($ft,[Windows.Point]::new(0,0));$dc.Close();$runs=[Collections.Generic.List[object]]::new()
 function Collect($draw){if($draw -is [Windows.Media.GlyphRunDrawing]){$r=$draw.GlyphRun;if($r.GlyphIndices.Contains([uint16]0)){throw 'Missing glyph'};$runs.Add(@{font_uri=$r.GlyphTypeface.FontUri.AbsoluteUri;glyph_indices=@($r.GlyphIndices);cluster_map=@($r.ClusterMap);characters=(-join $r.Characters)})}elseif($draw -is [Windows.Media.DrawingGroup]){foreach($child in $draw.Children){Collect $child}}};Collect $v.Drawing
 $records+=@{id=$s.id;text=$s.text;meaning=$s.meaning;codepoints=@($s.text.ToCharArray()|ForEach-Object {'U+{0:X4}'-f[int]$_});font_family='Mangal Bold';font_version=$gt.Version;font_sha256=(Get-FileHash -LiteralPath $gt.FontUri.LocalPath -Algorithm SHA256).Hash.ToLowerInvariant();font_not_bundled=$true;glyph_runs=$runs.ToArray();canvas_px=@(2048,336);model_face_m=@(2.93,.48);text_bounds_px=@($baked.Bounds.X,$baked.Bounds.Y,$baked.Bounds.Width,$baked.Bounds.Height);background=$s.bg;foreground=$s.fg;accent=$s.accent;files=@{artwork="signs/$($s.id)__Artwork.png";mask="signs/$($s.id)__TextMask.png";outlined_svg="signs/$($s.id)__Outlined.svg"};source_binding=$null;fictional=$true;layout='Single whole phrase, left-to-right, proper system Indic shaping; no per-character placement, phone/address, real logo or asserted shop identity'}
}
Write-New 'signs/sign_definitions.json' ($records|ConvertTo-Json -Depth 9)
Write-New 'qa/sign_shaping.json' (@{status='TECHNICAL_PASS';engine='WPF FormattedText ne-NP; software raster; visual review pending';font_not_bundled=$true;signs=$records}|ConvertTo-Json -Depth 10)
Write-Output 'SIGNS_GENERATED 3 fictional designs, 9 ready graphics + editable UTF-8 definitions'
