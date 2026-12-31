# Uygulamayi ve butun verisini tek komutla hazirlar:  <Kok>\proje.json + ham + isik + engel haritasi  ->  <Kok>\uygulama (cift tiklanip acilan klasor)
#   veri_hazirla.ps1 -Kok D:\is                       hepsi: geometri, gorunurluk, isik, dokular, odalar, sayfa dosyalari
#   veri_hazirla.ps1 -Kok D:\is -Yalniz isik          yalniz isik yeniden pisirildi (yerlesim ayni): gorunurluk ve dokular yeniden hesaplanmaz
#   veri_hazirla.ps1 -Kok D:\is -Yalniz yerler        yalniz baslik, oda adi, baslangic noktasi, kamera degisti (saniyeler)
#   veri_hazirla.ps1 -Kok D:\is -Yalniz uygulama      yalniz sayfa ve kod dosyalari kopyalanir
#   -Isik isik_son     baska isik klasoru (Kok altinda ad ya da tam yol)      -Harita <engel_haritasi.bin>  varsayilan <Kok>\veri\engel_haritasi.bin
#   -Isin 300000       hucre basina gorunurluk isini: denemede az; son pakette 1200000 (azsa uzaktaki kucuk parca bir an kaybolabilir)
# Gorunurluk dakikalar surebilir: yalniz geometri, duzlemler, odalar, isiklar ya da harita degisince yeniden hesaplanir (imza.txt).
param([string]$Kok = $env:SAHNE3D_KOK, [string]$Isik = 'isik', [ValidateSet('hepsi','isik','geometri','doku','yerler','uygulama')][string]$Yalniz = 'hepsi', [int]$Isin = 1200000, [string]$Harita = '')
$ErrorActionPreference = 'Stop'
if (-not $Kok) { throw '-Kok <is klasoru> verin (ya da SAHNE3D_KOK)' }; $Kok = (Resolve-Path -LiteralPath $Kok).ProviderPath
$beceri = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$o = & (Join-Path (Split-Path $beceri -Parent) 'max-otomasyon\araclar\ortam.ps1') -Kok $Kok
$veri = Join-Path $Kok 'uygulama\veri'; $ara = Join-Path $Kok 'veri\goruntu'; $null = New-Item -ItemType Directory -Force $veri, "$ara\doku"
if (-not $Harita) { $Harita = Join-Path $Kok 'veri\engel_haritasi.bin' }
if (-not (Test-Path -LiteralPath $Harita)) { throw "engel haritasi yok: $Harita  (araclar\aktar\aktar.ps1 -Kok ... -YalnizHarita uretir; onsuz uygulama acilmaz)" }
$pk = Join-Path $PSScriptRoot 'paketle.ps1'
function Invoke-Paket([string]$girdi, [string]$ad, [int]$suz = 0) { & $pk -Girdi $girdi -Ad $ad -Suz $suz -Hedef $veri | Select-Object -First 1 }

if ($Yalniz -in 'hepsi', 'uygulama') { Copy-Item -Path "$beceri\uygulama\*" -Destination (Join-Path $Kok 'uygulama') -Recurse -Force; 'sayfa ve kod kopyalandi' }
if ($Yalniz -in 'hepsi', 'geometri', 'yerler') {
  if (-not $o.Python) { throw '3ds Max ile gelen Python bulunamadi' }
  & $o.Python -I (Join-Path $PSScriptRoot 'yerler_uret.py') $Kok $Harita "$ara\yerler.json" "$veri\ayar.js"; if ($LASTEXITCODE) { throw 'yerler_uret.py durdu' }
  Invoke-Paket "$ara\yerler.json" 'yerler'
  Invoke-Paket $Harita 'carpisma'
}
if ($Yalniz -in 'hepsi', 'isik', 'geometri', 'doku') {
  $isikYol = $(if ([IO.Path]::IsPathRooted($Isik)) { $Isik } else { Join-Path $Kok $Isik })
  foreach ($f in 'konum.f32', 'normal.f32', 'uv.f32', 'uv2.u16', 'sayfa.u8', 'ucgen.u32', 'ucgen_malzeme.u16', 'tepe_isik.rgb9e5', 'isik.json', 'isik.bc6h', 'yon.rgb8') { if (-not (Test-Path -LiteralPath "$isikYol\$f")) { throw "Eksik dosya: $isikYol\$f" } }
  if (-not $o.Csc) { throw '.NET Framework 4 csc.exe bulunamadi' }
  $cs = Join-Path $PSScriptRoot 'hazirla.cs'; $exe = "$ara\hazirla.exe"
  if (-not (Test-Path -LiteralPath $exe) -or (Get-Item -LiteralPath $exe).LastWriteTime -lt (Get-Item -LiteralPath $cs).LastWriteTime) { & $o.Csc /nologo /optimize+ /unsafe /platform:x64 "/out:$exe" /r:System.Web.Extensions.dll /r:System.Core.dll /r:System.Drawing.dll $cs; if ($LASTEXITCODE) { throw 'hazirla.cs derlenmedi' } }
  # gorunurlugun imzasi: geometri, ham sahne, harita, arac ve proje.json'un gorunurlugu etkileyen kismi
  $pj = $null; if (Test-Path -LiteralPath "$Kok\proje.json") { $pj = ConvertFrom-Json ([IO.File]::ReadAllText("$Kok\proje.json")) }
  $etki = @{ odalar = @($pj.odalar | Select-Object no, dikdortgenler); duzlemler = @($pj.duzlemler | Select-Object no, normal, d, tol, malzeme, kutu); film = $pj.gezinti.film; kesik = $pj.gezinti.kesik; isikGrup = $pj.gezinti.isikGrup }
  $etkiYazi = ($etki.Keys | Sort-Object | ForEach-Object { "$_=" + (ConvertTo-Json -InputObject $etki[$_] -Depth 8 -Compress) }) -join ';'
  $dosyalar = @("$isikYol\konum.f32", "$isikYol\ucgen.u32", "$isikYol\ucgen_malzeme.u16", "$isikYol\uv2.u16", "$Kok\ham\sahne.json", $cs) + @($Harita | Where-Object { Test-Path -LiteralPath $_ })
  $imza = (($dosyalar | ForEach-Object { (Get-FileHash -LiteralPath $_ -Algorithm MD5).Hash }) -join '') + $Isin + $etkiYazi
  $eski = ''; if (Test-Path -LiteralPath "$ara\imza.txt") { $eski = [IO.File]::ReadAllText("$ara\imza.txt") }
  $gor = [int]($imza -ne $eski -or -not (Test-Path -LiteralPath "$ara\gorunur.bin")); if (-not $gor) { 'geometri ayni: gorunurluk yeniden hesaplanmiyor' }
  & $exe $Kok $isikYol $ara $Harita $gor $Isin; if ($LASTEXITCODE) { throw 'hazirla.exe durdu' }; if ($gor) { [IO.File]::WriteAllText("$ara\imza.txt", $imza) }
  if ($Yalniz -ne 'doku') {
    foreach ($g in @('g_tepe.u32', 4), @('yon.rgb8', 0), @('gorisik.r8', 0), @('gordik.d8', 0), @('g_konum.f32', 4), @('g_normal.i16', 2), @('g_uv.f32', 4), @('g_isikuv.u16', 2), @('g_ek.u8', 4), @('g_gordik.u8', 4), @('g_ucgen.d32', 4), @('gorunur.bin', 0)) { Invoke-Paket "$ara\$($g[0])" ($g[0] -replace '\..*$', '') $g[1] }
    Invoke-Paket "$isikYol\isik.bc6h" 'isik'; Invoke-Paket (Join-Path $PSScriptRoot 'ltc.f16') 'ltc'
  }
  Invoke-Paket "$ara\sahne.json" 'sahne'
  if ($Yalniz -ne 'isik') {
    # doku_boy.txt: kaynak | paket adi | ENxBOY | kucult | gama (1 renk, 0 sayisal: normal, puruz)
    $gerek = @{}
    foreach ($satir in [IO.File]::ReadAllLines("$ara\doku_boy.txt")) {
      $p = $satir.Split('|'); $kaynak = Get-Item -LiteralPath "$Kok\ham\doku\$($p[0])"; $hedef = "$ara\doku\$($p[1])"; $imYol = "$hedef.imza"; $gerek[$p[1]] = 1; $im = "$($p[2])|$($p[3])|$($kaynak.Length)|$($kaynak.LastWriteTimeUtc.Ticks)"
      if ((Test-Path -LiteralPath $hedef) -and (Test-Path -LiteralPath $imYol) -and [IO.File]::ReadAllText($imYol) -eq $im) { continue }
      if ($p[3] -eq '1') {
        if (-not $o.Oiiotool) { throw "oiiotool.exe yok (3ds Max klasorunde olur); $($p[0]) dosyasini $($p[2]) boyuna elle kucultun" }
        $renkli = [string](& $o.Oiiotool --info $kaynak.FullName) -match ' [34] channel'; $komut = @($kaynak.FullName); if ($renkli) { $komut += '--ch', 'R,G,B' }
        if ($p[4] -eq '1') { $komut += '--powc', '2.2' }; $komut += '--resize', $p[2]; if ($p[4] -eq '1') { $komut += '--powc', '0.4545455' }; $komut += '-d', 'uint8'; if ($hedef -match '\.jpe?g$') { $komut += '--compression', 'jpeg:90' }
        & $o.Oiiotool $komut -o $hedef; if ($LASTEXITCODE) { throw "doku kucultulemedi: $($p[0])" }; "kucultuldu: $($p[0]) -> $($p[2])"
      } else { Copy-Item -LiteralPath $kaynak.FullName -Destination $hedef -Force }
      [IO.File]::WriteAllText($imYol, $im)
    }
    foreach ($f in Get-ChildItem -LiteralPath "$ara\doku" -File) { if (-not $gerek.ContainsKey(($f.Name -replace '\.imza$', ''))) { Remove-Item -LiteralPath $f.FullName -Force } }
    & $pk -Sil 'doku_*' -Hedef $veri | Out-Null
    $resim = @(Get-ChildItem -LiteralPath "$ara\doku" -File | Where-Object { $_.Extension -ne '.imza' } | ForEach-Object { $_.FullName }); if ($resim.Count) { & $pk -Girdi $resim -Onek doku_ -Hedef $veri | Select-Object -Last 1 }
  }
}
& $pk -Liste -Hedef $veri | Select-Object -Last 1
$eksik = @('sahne', 'yerler', 'carpisma', 'ltc', 'isik', 'yon', 'gorisik', 'gordik', 'gorunur', 'g_konum', 'g_ucgen') | Where-Object { -not (Test-Path -LiteralPath "$veri\$_.js") -and -not (Test-Path -LiteralPath "$veri\$_.000.js") }
if ($eksik) { "HENUZ EKSIK: $($eksik -join ', ')" } else { "hazir: $Kok\uygulama\Gezinti.html" }
