# Bundle adjustment: camera poses of many frames and unknown room sizes in one solve.
#   & demet.ps1 -Kok D:\is -Girdi olcum\salon.txt                 solve and print (poses, sizes, uncertainties, worst residuals)
#   & demet.ps1 -Kok D:\is -Girdi olcum\salon.txt -SF 80          focal length free around -F (soft, sigma 80 px); -SF 0 = fixed. -F default: "f" of video.json
#   & demet.ps1 -Kok D:\is -Girdi olcum\salon.txt -Tara           first search every camera's yaw/pitch alone (start positions good to 1-2 m are enough)
#   & demet.ps1 -Kok D:\is -Girdi olcum\salon.txt -Yaz            also store poses, sizes and focal length in video.json (old file is kept in olcum\yedek)
# Input text, one item per line, any order, # = comment, decimal point:
#   cam 0105 250 80 160 -10 -5 0              start pose: x y z yaw pitch roll (yaw 0 = north, + = east; pitch + = up). Optional: f=720 fixed own focal length, f=720:40 soft
#   par xDogu 480 60                          unknown size: start value and sigma. sigma > 0: soft limit (one standard deviation).
#                                             sigma 0 or missing: completely FREE.  NEGATIVE sigma: FIXED.
#   p 0105 312 640 xDogu 0 zTavan             pixel u v belongs to the 3D point x y z; coordinates are numbers, names, name+number or name-number
#   p 0105 312 - xDogu 0 zTavan               only u is known (edge that leaves the picture); optional last number = weight
#   l 0105 177 34 0 yK 0 xDogu yK 0           pixel lies somewhere on the 3D line x1 y1 z1 x2 y2 z2 (use it when no corner is visible)
#   d 59.8 1.5 xA yA zA xB yB zB              distance between two points with sigma: real product sizes fix the scale
# "+-" is one standard deviation if the picks are good to 2 px. It knows nothing about a wrong assumption: read referans/02-kamera-ve-olcu.md.
param([string]$Kok = '', [Parameter(Mandatory = $true)][string]$Girdi, [double]$F = 0, [double]$SF = 0, [double]$Cx = 0, [double]$Cy = 0, [double]$Esik = 4, [switch]$Hepsi, [switch]$Tara, [switch]$Yaz)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\ortak.ps1"
$Kok = Get-Kok $Kok; $veri = $null; if ($Yaz -or -not $F -or -not $Cx -or -not $Cy) { $veri = Read-Video $Kok }
if (-not $F) { $F = $veri.f }; if (-not $Cx) { $Cx = $veri.cx }; if (-not $Cy) { $Cy = $veri.cy }
$cozucu = New-Object Sahne3D.Demet
try { $cozucu.Calis([IO.File]::ReadAllLines((Get-Tam $Kok $Girdi)), $F, $SF, $Cx, $Cy, $Esik, [bool]$Hepsi, [bool]$Tara) } catch { throw "demet: $($_.Exception.InnerException.Message)" }
if ($Yaz) {
  foreach ($no in $cozucu.KamAd) {
    $eski = Get-Alan $veri.kameralar $no; $hata = $cozucu.KamHata[$no]; $eskiHata = Get-Alan $eski 'hata'
    if ($null -ne $eskiHata -and $hata[0] -gt 1.5 * $eskiHata + 0.5) { "UYARI $no : yeni ortanca $(Format-Say $hata[0]) px, eskisi $(Format-Say $eskiHata) px idi; eski poz olcum\yedek icinde" }
    $kayit = if ($eski) { $eski } else { New-Object PSObject }
    Set-Alan $kayit 'poz' @($cozucu.KamPoz[$no] | ForEach-Object { [Math]::Round($_, 3) }); Set-Alan $kayit 'f' $(if ($cozucu.KamOdak.ContainsKey($no)) { [Math]::Round($cozucu.KamOdak[$no], 2) } else { $null })
    Set-Alan $kayit 'ev' ([double](Get-Alan $eski 'ev' 0.0)); Set-Alan $kayit 'hata' ([Math]::Round($hata[0], 2)); Set-Alan $kayit 'gozlem' ([int]$hata[1]); Set-Alan $veri.kameralar $no $kayit
  }
  foreach ($ad in $cozucu.ParAd) { $es = @($veri.olculer.PSObject.Properties | Where-Object { $_.Name -eq $ad -and $_.Name -cne $ad }); if ($es.Count) { throw "olcu adlari yalniz buyuk/kucuk harfle ayriliyor: $ad / $($es[0].Name)" }; $sonuc = $cozucu.ParSonuc[$ad]; Set-Alan $veri.olculer $ad ([pscustomobject]@{ deger = [Math]::Round($sonuc[0], 2); hata = [Math]::Round($sonuc[1], 2) }) }
  Set-Alan $veri 'f' ([Math]::Round($cozucu.Odak, 2)); Save-Video $Kok $veri; "video.json: $($cozucu.KamAd.Count) kamera, $($cozucu.ParAd.Count) olcu yazildi"
}