# Writes the solved cameras and sizes of video.json as a scene script, so that no pose is ever typed by hand and every camera survives a rebuild.
#   & kamera_ms.ps1 -Kok D:\is                       -> D:\is\sahne\scripts\80_kameralar.ms   (-Out for another place)
# Contains: globals OL_<size> (room scripts can use OL_xDogu instead of 500.2), CO_KARE = [w,h], and fn coVideoKameralar (needs coCam from sahne_lib.ms).
param([string]$Kok = '', [string]$Out = 'sahne\scripts\80_kameralar.ms')
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\ortak.ps1"
$Kok = Get-Kok $Kok; $veri = Read-Video $Kok; $satir = @('-- Written by kamera_ms.ps1 from video.json. Do not edit: change video.json and run it again.', "global CO_KARE = [$($veri.genislik), $($veri.yukseklik)]")
foreach ($olcu in $veri.olculer.PSObject.Properties) { $satir += "global OL_$($olcu.Name) = $(Format-Say $olcu.Value.deger '0.0##')   -- +-$(Format-Say $olcu.Value.hata)" }
$satir += 'fn coVideoKameralar = ('; $satir += "`tcoLayer `"91_Kamera_Video`""
foreach ($no in (Get-KameraNolari $veri)) { $kayit = Get-KamKayit $veri $no; $p = @($kayit.poz | ForEach-Object { Format-Say $_ '0.0##' }); $satir += "`tcoCam `"Video_$no`" [$($p[0]), $($p[1]), $($p[2])] ($($p[3])) ($($p[4])) ($($p[5])) $(Format-Say (Get-Alan $kayit 'f' $veri.f) '0.0##') wpx:$($veri.genislik) ev:$(Format-Say (Get-Alan $kayit 'ev' 0.0) '0.0##')" }
$satir += ')'; $cikis = New-Cikis $Kok $Out; [IO.File]::WriteAllText($cikis, ($satir -join "`r`n") + "`r`n", (New-Object Text.UTF8Encoding $true)); "$cikis ($((Get-KameraNolari $veri).Count) kamera)"