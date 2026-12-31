# Stage 1: scene -> <Kok>\ham (geometry, materials, cameras, lights, textures), checked, plus veri\engel_haritasi.bin (collision map).
#   powershell -ExecutionPolicy Bypass -File aktar.ps1 -Kok D:\is [-K A] [-MaxAcikKalsin]      needs <Kok>\proje.json (referans\proje-json.md)
#   ... aktar.ps1 -Kok D:\is -YalnizHarita                                                     only rebuild the collision map from ham (after changing odalar / gecilir / baslangic)
# Never saves the .max file. Read every UYARI / BILINMEYEN / TASINMAYAN line at the end: it names what the walkthrough will not show as Corona does.
param([string]$Kok = '', [string]$K = 'A', [switch]$MaxAcikKalsin, [switch]$YalnizHarita)
. "$PSScriptRoot\..\ortak.ps1"
$P = Get-Proje $Kok; $w = $P.Kok; $null = New-Item -ItemType Directory -Force "$w\ham\doku", "$w\veri", "$w\olcum\aktarim", "$w\max\derleme"
if (-not $YalnizHarita) {
  if (-not (Test-Path -LiteralPath $P.Sahne)) { throw "sahne dosyasi yok: $($P.Sahne)" }
  $o = Get-Ortam $P; if (-not $o.Corona) { throw 'Bu 3ds Max surumunde Corona yok. proje.json "max" alanina Corona kurulu surumun klasorunu yazin.' }
  $dllVar = @(Get-ChildItem "$w\max\derleme" -Filter 'SahneAktar_*.dll' -ErrorAction SilentlyContinue).Count
  $dll = Get-Derleme @("$PSScriptRoot\SahneAktar.cs") "$w\max\derleme" 'SahneAktar' @((Join-Path $o.Max 'Autodesk.Max.dll')) -Kitaplik
  if ($dllVar -and @(Get-ChildItem "$w\max\derleme" -Filter 'SahneAktar_*.dll').Count -gt $dllVar) { Stop-MaxIsci $P $K } # one session cannot hold two versions of a class
  $satir = foreach ($oda in $P.Odalar) { "$($oda.no)|$($oda.ad)|$(([double]$oda.zAlt).ToString('R',$SG_IC))|$(([double]$oda.zUst).ToString('R',$SG_IC))|" + (@($oda.dikdortgenler | ForEach-Object { (@($_) | ForEach-Object { ([double]$_).ToString('R', $SG_IC) }) -join ',' }) -join ';') }
  [IO.File]::WriteAllLines("$w\veri\odalar.txt", [string[]]@($satir), (New-Object Text.UTF8Encoding $false))
  $deger = Get-SahneDeger $P; $deger['AK_DLL'] = $dll
  Write-Gunluk "sahne aktariliyor: $($P.Sahne)"
  $null = Invoke-MaxIsi $P $K "$PSScriptRoot\aktar.ms" "$w\veri\aktar.log" $deger
  $log = @([IO.File]::ReadAllLines("$w\veri\aktar.log")); if (-not ($log -match '^BITTI')) { throw "aktarim bitmedi: $w\veri\aktar.log" }
  Write-Gunluk 'Max ile bagimsiz sayim'
  $null = Invoke-MaxIsi $P $K "$PSScriptRoot\max_sayim.ms" "$w\veri\max_sayim.log" (Get-SahneDeger $P)
  $j = ConvertFrom-Json ([IO.File]::ReadAllText("$w\ham\sahne.json")); $var = @()
  Add-Type -Path (Get-Derleme @("$PSScriptRoot\DokuCevir.cs") "$w\max\derleme" 'DokuCevir' -Kitaplik); $gdi = '.png', '.jpg', '.jpeg', '.bmp', '.tif', '.tiff', '.gif'
  foreach ($d in $j.dokular) { if (Test-Path -LiteralPath $d.kaynak) {
    if ($d.dosya -eq [IO.Path]::GetFileName($d.kaynak)) { Copy-Item -LiteralPath $d.kaynak -Destination "$w\ham\doku\$($d.dosya)" -Force }
    elseif ($gdi -contains [IO.Path]::GetExtension($d.kaynak)) { [DokuCevir]::Cevir($d.kaynak, "$w\ham\doku\$($d.dosya)", $d.kaynakGama, $d.gama) }
    else { $us = ([double]$d.kaynakGama / [double]$d.gama).ToString('R', $SG_IC); $kan = if ("$(& $o.Oiiotool --info $d.kaynak)" -match ', 1 channel') { '0,0,0' } else { '0,1,2' }; & $o.Oiiotool $d.kaynak --ch $kan --powc "$us,$us,$us" -d uint8 -o "$w\ham\doku\$($d.dosya)"; if ($LASTEXITCODE -ne 0) { Write-Warning "doku cevrilemedi: $($d.kaynak)" } } } else { Write-Warning "doku dosyasi yok: $($d.kaynak)" }; $var += $d.dosya }
  Get-ChildItem "$w\ham\doku" -File | Where-Object { $var -notcontains $_.Name } | ForEach-Object { [IO.File]::Delete($_.FullName) }
  "doku: $($var.Count) dosya, $([Math]::Round((Get-ChildItem "$w\ham\doku" -File | Measure-Object Length -Sum).Sum/1MB,1)) MB"
  $log | Where-Object { $_ -match 'nesneler islendi|^grubu|^malzeme |^ayri grup' }
  & "$PSScriptRoot\denetle.ps1" -Kok $w
}
$j = ConvertFrom-Json ([IO.File]::ReadAllText("$w\ham\sahne.json"))
Add-Type -Path (Get-Derleme @("$PSScriptRoot\EngelHaritasi.cs") "$w\max\derleme" 'EngelHaritasi' -Kitaplik)
$kati = @($j.nesneler | Where-Object { -not $_.disari -and -not (Test-Desen $_.ad $P.Gecilir) })
$oda = [double[][][]]@($P.Odalar | ForEach-Object { , [double[][]]@($_.dikdortgenler | ForEach-Object { , [double[]]$_ }) }); $bas = [double[][]]@($P.Odalar | ForEach-Object { $b = Get-Alan $_ 'baslangic' $null; if ($b) { , [double[]]@($b[0], $b[1]) } else { , [double[]]@([double]::NaN, [double]::NaN) } })
[EngelHaritasi]::Kur("$w\ham", "$w\veri\engel_haritasi.bin", "$w\olcum\aktarim\engel_haritasi.png", [int[]]@($kati | ForEach-Object { $_.tIlk }), [int[]]@($kati | ForEach-Object { $_.tIlk + $_.tSay }), $oda, $bas, [double](@($P.Odalar | ForEach-Object { [double]$_.zAlt } | Measure-Object -Minimum).Minimum), 12, 185, 4, 40)
if (-not $YalnizHarita) {
  $uyari = @($log | Where-Object { $_ -match '^(UYARI|BILINMEYEN|TASINMAYAN|HATA|ATLANDI|MALZEMESIZ|DOKU OZEL|NORMAL OZEL|HARITA MIKTARI)' }); if ($uyari.Count) { "OKUYUN ($($uyari.Count) satir, tumu veri\aktar.log):"; $uyari | Select-Object -Unique | ForEach-Object { "  $_" } } else { 'aktarilamayan ozellik yok' }
  if (-not $MaxAcikKalsin) { Stop-MaxIsci $P $K }
}
Write-Gunluk 'aktarim bitti: ham\, veri\engel_haritasi.bin, olcum\aktarim\ (denetim.txt, engel_haritasi.png)'