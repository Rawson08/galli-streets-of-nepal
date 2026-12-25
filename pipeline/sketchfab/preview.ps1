# cx-sketchfab
param([Parameter(Mandatory=$true)][string]$SearchPath, [Parameter(Mandatory=$true)][string]$OutputDirectory)
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Net.Http
$evidence = Get-Content -LiteralPath $SearchPath -Raw -Encoding UTF8 | ConvertFrom-Json
$handler = [System.Net.Http.HttpClientHandler]::new()
$handler.AllowAutoRedirect = $false
$client = [System.Net.Http.HttpClient]::new($handler)
$client.Timeout = [TimeSpan]::FromSeconds(30)
$sets = @{
    heritage = @('39d450564b0f43998af8a28b845a2d34','250cfb3eceac475eb57c0fb728f70143','44bc6c3fc17b4d04914a7903f34c28b9','f9b6e7c807a04690beb3a071236ada3f','88b4d282a73342e4a3c0021b73a53786','3975835d31634f1ca1027aa82836aba7','5374b8d044b34bf6b9bdc2f3d70e8820','a885da93edd24fdd8c30bce9b6cf7ca3','1f5bf7002a1341d4aa7d417f54178b8d','69d45b35d4c146dfad42d9bda6a7b5b8','bf73366362cb42bba9d10fd96568741a','38aa9a9e585d4bcd956897b472165fd0','8f1a4fd96dac49ad83202250be80ff78','5fff040320f84718b8d514236a048653','dedca951739f4362b51b777d3ea826e1','375b68ac192d4ef68e473bb244ee93e3','558fac1fa00c43a49f131327ea7f0245','e46dc97ec14947d3ab337fac3e9fb807','fd4f937f1ad545519685fb9e59ddf5ea','92b4164ed84f43bf91c8500c9895229e')
    aircraft = @('76cf31c232bf4514ab1794d28a2b0ee1','fea07f35cee64a1cab596d65c5bf76c1','aaa58674609e40feafe816909de65ff9','1e1a7186f7444d288675262fcee44744','0e34ef43107b4917b1dd0c25a6e56a5c','62272b3249514ac79ea73a1748ef694f','e104f0a64da5499d9b8b9d60dc896cf8','07db4b58036042caae1b2a5a8487d256','9fae82db0f314effb7020fa0e43afb86')
    props = @('89ad68e33d884b4bbefec619eae3fb70','20c2b8aaf70a4fa5a3d209c6b6267430','4daaa992332f43419f85783a120cea44','5f69ce56924a4578a0ab86eb827749d9','6e723690d42748ad9887ce2d7dfa1acc','027c4f62a76e402c8540e3e7670b583e','3140bc0547e1475ea76295b0cb4fc3a8','940e4bfa9ab14c6cb3a6c5b0199564f1','9c94e65aa7eb494a953e5c506d1287b2','704a942b531846bfbbfa067c24d501a5','44776bcb34e04c1a8b9c18a70376304e','0740f593d56f477ea1f4efdee12d74ef','06fac75c72ed4780a19034447c81e72c','3969ae16e700478c8e1f87eaa93ee4dc','450785278df149f6be5127fb2f911688','d3c83ca58e86449b89b75d1986d57daf','e1a65acaccc2421c924197ff7eebdf8d','d0543f928aea4cf592e31d7cce9d1bd5','5db3564dd3054f098b8eefa5c5ae1aea','b4de261f3ad94b1c8d91070fbdca3d08','52c926f621ff4d61a2fb66a9160b3c91','e9ca331f6e394d498ccdf295c561f2ef')
}
$sets['aircraft'] += @('e01b1b7925444abf8504e178ddb3911d','e07f3affdf0a4909a9fcbf4f66dd6062','ab981d28f7124a489cd1b1992b2e467b')
$sets['heritage'] += @('8da83b65c713447586d7e6182d78dd06','9f263c7473c042cc97d5f6426affbd87')
[System.IO.Directory]::CreateDirectory($OutputDirectory) | Out-Null
foreach ($category in $sets.Keys) {
    $uids = $sets[$category]
    $bitmap = [System.Drawing.Bitmap]::new(1600, [int]([Math]::Ceiling($uids.Count / 4.0) * 280))
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    $graphics.Clear([System.Drawing.Color]::White)
    $font = [System.Drawing.Font]::new('Arial', 11)
    for ($i = 0; $i -lt $uids.Count; $i++) {
        $model = $evidence.models | Where-Object { $_.uid -eq $uids[$i] } | Select-Object -First 1
        $x = [int](($i % 4) * 400)
        $y = [int]([Math]::Floor($i / 4.0) * 280)
        if ($model.thumbnail -and ([uri]$model.thumbnail).Host -eq 'media.sketchfab.com' -and ([uri]$model.thumbnail).Scheme -eq 'https') {
            try {
                $bytes = [System.IO.File]::ReadAllBytes((Join-Path (Join-Path $OutputDirectory $uids[$i]) 'thumbnail.jpg'))
                if ($bytes.Length -gt 5000000) { throw 'Oversized thumbnail' }
                $stream = [System.IO.MemoryStream]::new($bytes, $false)
                $picture = [System.Drawing.Image]::FromStream($stream)
                $graphics.DrawImage($picture, $x, $y, 396, 220)
                $picture.Dispose()
                $stream.Dispose()
            } catch { Write-Output ('Preview unavailable: ' + $uids[$i] + ' ' + $_.Exception.Message) }
        }
        $text = "$i $($model.name)`n$($uids[$i])"
        $graphics.DrawString($text, $font, [System.Drawing.Brushes]::Black, [System.Drawing.RectangleF]::new($x, $y + 220, 396, 60))
    }
    $bitmap.Save((Join-Path $OutputDirectory ($category + '.jpg')), [System.Drawing.Imaging.ImageFormat]::Jpeg)
    $font.Dispose()
    $graphics.Dispose()
    $bitmap.Dispose()
    Write-Output ('Preview sheet saved: ' + $category)
}
$client.Dispose()
$handler.Dispose()
