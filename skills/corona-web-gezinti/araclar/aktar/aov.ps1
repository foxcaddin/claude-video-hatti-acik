# Compares <Kok>\ham with Corona's own geometry elements (shading normal, face normal, uv): the only check that sees wrong smoothing or uv the way the renderer does.
#   powershell -ExecutionPolicy Bypass -File aov.ps1 -Kok D:\is [-Nesne Sandalye_01,Raf_02] [-K A] [-MaxAcikKalsin]
# Up to 3 cameras of the pattern "kameralar", plus one close view per -Nesne (use it for mirrored objects and imported models). Result: olcum\aktarim\aov.txt and aov_*_benim.png
# (left face normal, middle shading normal, right angle error x 8). Good: median under 0.1 degree, over 95 % of the pixels under 3 degrees; materials with bump, opacity or refraction are left out.
param([string]$Kok = '', [string[]]$Nesne = @(), [string]$K = 'A', [switch]$MaxAcikKalsin)
. "$PSScriptRoot\..\ortak.ps1"
$P = Get-Proje $Kok; $w = $P.Kok; $d = "$w\olcum\aktarim"; $o = Get-Ortam $P; if (-not $o.Oiiotool) { throw 'oiiotool.exe bulunamadi (3ds Max klasorunde olmali)' }
$deger = Get-SahneDeger $P; $deger['AO_NESNE'] = @($Nesne | ForEach-Object { $_ -split ',' } | Where-Object { $_ })
$null = Invoke-MaxIsi $P $K "$PSScriptRoot\aov.ms" "$w\veri\aov.log" $deger
[IO.File]::ReadAllLines("$w\veri\aov.log") | Where-Object { $_ -match '^nesne yok' } | ForEach-Object { Write-Warning $_ }
Add-Type -Path (Get-Derleme @("$PSScriptRoot\AovKars.cs") "$w\max\derleme" 'AovKars' -Kitaplik)
[AovKars]::Yukle("$w\ham"); $j = ConvertFrom-Json ([IO.File]::ReadAllText("$w\ham\sahne.json"))
$atla = [bool[]]@($j.malzemeler | ForEach-Object { ($_.kirilma -gt 0) -or [bool]$_.opaklikDoku -or ($_.opaklik -lt 1) -or [bool]$_.normalDoku -or [bool]$_.kabartmaDoku }); $ad = [string[]]@($j.malzemeler | ForEach-Object { $_.ad })
$ilk = [int[]]@($j.nesneler | ForEach-Object { $_.tIlk }); $nad = [string[]]@($j.nesneler | ForEach-Object { $_.ad }); $rapor = @()
foreach ($l in ([IO.File]::ReadAllLines("$w\veri\aov.log") | Where-Object { $_ -match '^aov ' })) {
  $b = $l.Substring(4) -split '\|'; $n = $b[0]; $v = @($b[1..6] | ForEach-Object { , [double[]]@($_ -split ' ' | ForEach-Object { [double]::Parse($_, $SG_IC) }) })
  foreach ($oge in 'nsh', 'ngeo', 'uvw') { & $o.Oiiotool "$d\${n}_$oge.exr" --ch 0,1,2 -d float --compression none --scanline -o "$d\${n}_$oge.tif" }
  [AovKars]::Ciz(640, 360, $v[3], $v[0], $v[1], $v[2], $v[4][0], $v[5][0]); $rapor += "== $n"; $rapor += [AovKars]::Kiyas("$d\$n", $atla, $ad, $ilk, $nad)
  & $o.Oiiotool "$d\${n}_benim.ppm" -o "$d\${n}_benim.png"
}
Get-ChildItem "$d\*" -Include 'aov_*.ppm', 'aov_*.tif', 'aov_*.exr' | ForEach-Object { [IO.File]::Delete($_.FullName) }
[IO.File]::WriteAllLines("$d\aov.txt", [string[]]$rapor, $SG_UTF); $rapor
if (-not $MaxAcikKalsin) { Stop-MaxIsci $P $K }