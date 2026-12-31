# Linear reference pictures of the scene cameras: what the baked light and the browser shader are measured against.
#   powershell -ExecutionPolicy Bypass -File referans.ps1 -Kok D:\is [-Gecis 24] [-Olcek 0.75] [-Kamera "Sunum_0*"] [-K A] [-MaxAcikKalsin]
# Writes <Kok>\ref\<part>_<camera>.exr, half float, exposure divided out: lin = everything, dif = diffuse, yan = reflection, kir = refraction, gec = translucency, isi = emission, alb = source colour.
# lin = dif + yan + kir + gec + isi. Tone map with ton.glsl and the camera's ev to get the finished picture.
param([string]$Kok = '', [int]$Gecis = 24, [double]$Olcek = 1.0, [string]$Kamera = '', [string]$K = 'A', [switch]$MaxAcikKalsin)
. (Join-Path (Split-Path $PSScriptRoot) 'ortak.ps1')
$P = Get-Proje $Kok; $w = $P.Kok; $null = New-Item -ItemType Directory -Force "$w\ref", "$w\veri\ref"; $o = Get-Ortam $P; if (-not $o.Oiiotool) { throw 'oiiotool.exe bulunamadi' }
if (-not $Kamera) { $Kamera = $P.Kameralar }
$deger = Get-SahneDeger $P; $deger['RF_GECIS'] = $Gecis; $deger['RF_OLCEK'] = $Olcek; $deger['RF_KAMERA'] = $Kamera
Write-Gunluk "referans cizimi: $Kamera, $Gecis gecis"
$null = Invoke-MaxIsi $P $K "$PSScriptRoot\referans.ms" "$w\veri\referans.log" $deger -EnCokDk 600
$say = 0
foreach ($l in ([IO.File]::ReadAllLines("$w\veri\referans.log") | Where-Object { $_ -match '^REF\|' })) {
  $b = $l -split '\|'; $ev = [double]::Parse($b[2], $SG_IC); $carp = ([Math]::Pow(2, -$ev)).ToString('R', $SG_IC)
  foreach ($k2 in 'lin', 'dif', 'yan', 'kir', 'gec', 'isi', 'alb') {
    $g = "$w\veri\ref\${k2}_$($b[1]).exr"; if (-not (Test-Path -LiteralPath $g)) { Write-Warning "eksik: $g"; continue }
    $m = if ($k2 -eq 'alb') { '1' } else { $carp }  # the source colour is not touched by exposure
    & $o.Oiiotool $g --ch 0,1,2 --mulc $m -d half --compression zip -o "$w\ref\${k2}_$($b[1]).exr"; if ($LASTEXITCODE -ne 0) { throw "oiiotool hatasi: $g" }; [IO.File]::Delete($g)
  }
  $say++; "$($b[1])  ev $ev  $([Math]::Round([double]::Parse($b[3],$SG_IC))) sn"
}
if ($say -eq 0) { throw "kamera bulunamadi: $Kamera" }
if (-not $MaxAcikKalsin) { Stop-MaxIsci $P $K }
Write-Gunluk "$say kameranin dogrusal referansi ref\ icinde"
