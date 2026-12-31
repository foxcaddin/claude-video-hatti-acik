# Stage 2: light map layout, final geometry and the bake scene.   Needs stage 1 (aktar.ps1).
#   powershell -ExecutionPolicy Bypass -File pisir_hazirla.ps1 -Kok D:\is [-Yeniden] [-K P] [-MaxAcikKalsin]
# Writes veri\atlas\ (layout, node files), isik\ (geometry with light UV) and max\pisirme.max. The original .max file is only read.
# The layout is FROZEN as soon as baked pictures exist: a new layout makes all of them useless. -Yeniden moves them to veri\pisme_eski and starts again.
param([string]$Kok = '', [switch]$Yeniden, [string]$K = '', [switch]$MaxAcikKalsin)
. "$PSScriptRoot\..\ortak.ps1"
$P = Get-Proje $Kok; $w = $P.Kok; if (-not $K) { $K = $P.Pisirme.isciler[0] }
foreach ($g in 'ham\sahne.json', 'veri\engel_haritasi.bin') { if (-not (Test-Path -LiteralPath "$w\$g")) { throw "eksik: $w\$g  -> once aktar.ps1 -Kok `"$w`"" } }
$null = New-Item -ItemType Directory -Force "$w\veri\atlas", "$w\veri\pisme", "$w\isik", "$w\olcum\pisirme", "$w\max\derleme"
$var = @(Get-ChildItem "$w\veri\pisme" -Filter *.exr)
if ($var.Count -and -not $Yeniden) { throw "Yerlesim DONDURULMUS: veri\pisme icinde $($var.Count) pisirilmis resim var, yeni yerlesim hepsini gecersiz kilar. Pisirmeye devam: pisir.ps1. Gercekten bastan baslamak icin: -Yeniden" }
foreach ($h in @($P.Pisirme.isciler + $K | Select-Object -Unique)) { Stop-MaxIsci $P $h }
if ($var.Count) { if (Test-Path "$w\veri\pisme_eski") { [IO.Directory]::Delete("$w\veri\pisme_eski", $true) }; [IO.Directory]::Move("$w\veri\pisme", "$w\veri\pisme_eski"); $null = New-Item -ItemType Directory "$w\veri\pisme"; Write-Gunluk "eski $($var.Count) resim veri\pisme_eski icine tasindi" }
$exe = Get-Pisir $P; Write-Gunluk 'isik haritasi yerlesimi hazirlaniyor'
$null = Invoke-Pisir $exe $P @('atlas')
$j = ConvertFrom-Json ([IO.File]::ReadAllText("$w\ham\sahne.json")); [IO.File]::WriteAllLines("$w\veri\atlas\malzeme_adlari.txt", [string[]]@($j.malzemeler | ForEach-Object { $_.ad }), (New-Object Text.UTF8Encoding $false))
$o = Get-Ortam $P; $dll = Get-Derleme @("$PSScriptRoot\MaxAg.cs") "$w\max\derleme" 'MaxAg' @((Join-Path $o.Max 'Autodesk.Max.dll')) -Kitaplik
$deger = Get-SahneDeger $P; $deger['PK_DLL'] = $dll; $deger['PK_ARA'] = "$w\veri\atlas\"; $deger['PK_CIKTI'] = "$w\max\pisirme.max"
Write-Gunluk 'pisirme sahnesi kuruluyor'
$null = Invoke-MaxIsi $P $K "$PSScriptRoot\kur.ms" "$w\veri\kur.log" $deger; $log = @([IO.File]::ReadAllLines("$w\veri\kur.log")); if (-not ($log -match '^BITTI')) { throw "pisirme sahnesi kurulamadi: $w\veri\kur.log" }
$log | Where-Object { $_ -match '^(UYARI|ISIK|isik|BITTI)' }
if (-not $MaxAcikKalsin) { Stop-MaxIsci $P $K }
$kume = @([IO.File]::ReadAllLines("$w\veri\atlas\dugumler.txt") | Where-Object { $_ } | ForEach-Object { , ($_ -split '\|') } | Where-Object { [int]$_[1] -gt 0 }); $mp = ($kume | ForEach-Object { [int]$_[1] * $P.Pisirme.sayfa } | Measure-Object -Sum).Sum / 1e6
Write-Gunluk ("hazir: {0} kume, {1:0.0} milyon piksel. Siradaki: pisir.ps1 -Kok `"{2}`" -Deneme" -f $kume.Count, $mp, $w)
