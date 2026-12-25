param([string]$Root=(Split-Path $PSScriptRoot -Parent))
$ErrorActionPreference='Stop';Add-Type -AssemblyName System.Drawing
function Canvas($w,$h,$title){$script:bmp=[Drawing.Bitmap]::new($w,$h);$script:g=[Drawing.Graphics]::FromImage($bmp);$g.Clear([Drawing.Color]::FromArgb(20,28,37));$script:f=[Drawing.Font]::new('Arial',14);$script:big=[Drawing.Font]::new('Arial',24);$g.DrawString($title,$big,[Drawing.Brushes]::White,20,12)}
function Pic($file,$x,$y,$w,$h){$img=[Drawing.Image]::FromFile((Join-Path $Root $file));$g.DrawImage($img,[Drawing.Rectangle]::new($x,$y,$w,$h));$img.Dispose()}
function Save($name){$p=Join-Path $Root ('previews/'+$name);if(Test-Path -LiteralPath $p){throw 'Contact sheet exists'};$bmp.Save($p,[Drawing.Imaging.ImageFormat]::Png);$g.Dispose();$bmp.Dispose();$f.Dispose();$big.Dispose()}
Canvas 1200 1140 'GALLI / FOUR ILLUSTRATIVE RECIPES'
$names=@('rcc_tiled_band','glass_acp_commercial','old_brick_timber_windows','pastel_residential_grille_balcony')
for($i=0;$i -lt $names.Count;$i++){$x=($i%2)*600;$y=65+[math]::Floor($i/2)*535;Pic ('previews/recipe__'+$names[$i]+'.png') $x $y 600 500;$g.DrawString($names[$i].Replace('_',' '),$f,[Drawing.Brushes]::White,$x+10,$y+503)}
Save 'Contact_Recipes.png'
Canvas 1200 1080 'GALLI / FICTIONAL SIGNS + ORIGINAL SURFACES'
$ids=@('sample_grocer','sample_clothing','sample_eatery');for($i=0;$i -lt 3;$i++){Pic ('signs/'+$ids[$i]+'__Artwork.png') 20 (65+$i*205) 1160 190}
$surfaces=@('ceramic_tiled_band','painted_acp_panels','running_bond_brick');for($i=0;$i -lt 3;$i++){Pic ('previews/surface__'+$surfaces[$i]+'.png') ($i*400) 690 400 333;$g.DrawString($surfaces[$i].Replace('_',' '),$f,[Drawing.Brushes]::White,($i*400+8),1026)}
$g.DrawString('Generic sample wording; no real business or logo. Material dimensions are authoring estimates.',$f,[Drawing.Brushes]::LightGray,20,1054);Save 'Contact_Art.png'
Canvas 1200 580 'GALLI / NEW TIMBER WINDOW / SAME-CAMERA LOD PAIR'
Pic 'previews/timber_window__LOD0.png' 0 60 600 500;Pic 'previews/timber_window__LOD1.png' 600 60 600 500
$r=Get-Content -LiteralPath (Join-Path $Root 'timber_window_registry.json') -Raw|ConvertFrom-Json
$g.DrawString(('LOD0 / {0} triangles' -f $r.lods[0].triangles),$f,[Drawing.Brushes]::White,15,555);$g.DrawString(('LOD1 / {0} triangles' -f $r.lods[1].triangles),$f,[Drawing.Brushes]::White,615,555);Save 'Contact_Timber_LODs.png'
