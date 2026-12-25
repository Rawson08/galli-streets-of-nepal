param([string]$Root=(Split-Path $PSScriptRoot -Parent))
$ErrorActionPreference='Stop';Add-Type -AssemblyName System.Drawing
$m=Get-Content -LiteralPath (Join-Path $Root 'manifest.json') -Raw|ConvertFrom-Json
foreach($lod in @(0,1)){
 $target=Join-Path $Root "previews/Overview_LOD$lod.png";if(Test-Path -LiteralPath $target){throw 'Refusing preview overwrite'}
 $bmp=[Drawing.Bitmap]::new(1600,1600);$g=[Drawing.Graphics]::FromImage($bmp);$g.Clear([Drawing.Color]::FromArgb(20,27,36));$font=[Drawing.Font]::new('Arial',12);$small=[Drawing.Font]::new('Arial',10);$title=[Drawing.Font]::new('Arial',24)
 $g.DrawString("GALLI / ROOFTOP TEMPLATES / LOD $lod",$title,[Drawing.Brushes]::White,20,12)
 $g.DrawString('Actual GLB CPU renders | metres | illustrative estimates, no survey placement | each cell fitted independently',$font,[Drawing.Brushes]::LightGray,22,52)
 for($i=0;$i -lt $m.assets.Count;$i++){
  $a=$m.assets[$i];$x=($i%4)*400;$y=80+[math]::Floor($i/4)*375
  $img=[Drawing.Image]::FromFile((Join-Path $Root ('previews/'+$a.id+"__LOD$lod.png")))
  $g.DrawImage($img,[Drawing.Rectangle]::new([int]$x+4,[int]$y,392,343));$img.Dispose()
  $label=$a.id.Replace('_',' ');if($label.Length -gt 48){$label=$label.Substring(0,48)}
  $g.DrawString($label,$small,[Drawing.Brushes]::White,$x+6,$y+344)
  $g.DrawString(('{0} triangles' -f $a.lods[$lod].triangles),$small,[Drawing.Brushes]::LightGray,$x+6,$y+360)
 }
 $g.DrawString('All origins and LOD bounds match. Tank colours use v006 seated lid.'+"`n"+'Collision, lightmap UVs and Unreal import/runtime tests are not included.'+"`n"+'See manifest and README for scale and pivot details.',$font,[Drawing.Brushes]::LightGray,420,1270)
 $bmp.Save($target,[Drawing.Imaging.ImageFormat]::Png);$g.Dispose();$bmp.Dispose();$font.Dispose();$small.Dispose();$title.Dispose()
}
