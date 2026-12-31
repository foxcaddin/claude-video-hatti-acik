# Pixel <-> world with the solved cameras of video.json. Coordinates may be numbers or solved sizes (xDogu, xDogu-60).
#   & izdus.ps1 -Kok D:\is -Duzlem '0105 312 640 z 0'                 pixel -> point on the plane z = 0 (also x or y); prints cm per pixel: big number = grazing view, do not trust
#   & izdus.ps1 -Kok D:\is -Nokta '0105 xDogu 0 zTavan'               point -> pixel
#   & izdus.ps1 -Kok D:\is -Ucgen '0105 312 640 0130 101 622'         the same object in two frames -> 3D point. Gap must be a few cm, angle above about 5 degrees
# Every option takes several items: -Duzlem '...','...'
param([string]$Kok = '', [string[]]$Duzlem = @(), [string[]]$Nokta = @(), [string[]]$Ucgen = @())
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\ortak.ps1"
$Kok = Get-Kok $Kok; $veri = Read-Video $Kok; $inv = [Globalization.CultureInfo]::InvariantCulture
function Split-Alan([string]$Yazi, [int]$Sayi) { $alan = @($Yazi.Split(' ', [StringSplitOptions]::RemoveEmptyEntries)); if ($alan.Count -ne $Sayi) { throw "$Sayi alan bekleniyordu: $Yazi" }; , $alan }
foreach ($is in $Duzlem) { $alan = Split-Alan $is 5; $eksen = 'x', 'y', 'z' | ForEach-Object -Begin { $n = 0 } { if ($_ -eq $alan[3]) { $n }; $n++ }; if ($null -eq $eksen) { throw "eksen x, y ya da z: $is" }
  $sonuc = (Get-Kam $veri $alan[0]).Duzlem((ConvertTo-Say $alan[1]), (ConvertTo-Say $alan[2]), $eksen, (Get-Koor $veri $alan[4]))
  [string]::Format($inv, '{0}: [{1:0.0}, {2:0.0}, {3:0.0}]  uzaklik {4:0} cm, 1 piksel = {5:0.0} cm{6}', $is, $sonuc[0], $sonuc[1], $sonuc[2], $sonuc[3], $sonuc[4], $(if ($sonuc[3] -le 0) { '  UYARI: duzlem kameranin arkasinda' } elseif ($sonuc[4] -gt 3) { '  UYARI: cok yatik bakis' } else { '' })) }
foreach ($is in $Nokta) { $alan = Split-Alan $is 4; $sonuc = (Get-Kam $veri $alan[0]).Piksel((Get-Koor $veri $alan[1]), (Get-Koor $veri $alan[2]), (Get-Koor $veri $alan[3]))
  [string]::Format($inv, '{0}: u {1:0.0} v {2:0.0}  uzaklik {3:0} cm{4}', $is, $sonuc[0], $sonuc[1], $sonuc[2], $(if ($sonuc[2] -le 0) { '  kameranin ARKASINDA' } elseif ($sonuc[0] -lt 0 -or $sonuc[1] -lt 0 -or $sonuc[0] -gt $veri.genislik -or $sonuc[1] -gt $veri.yukseklik) { '  resim disinda' } else { '' })) }
foreach ($is in $Ucgen) { $alan = Split-Alan $is 6; $sonuc = [Sahne3D.Kam]::Ucgen((Get-Kam $veri $alan[0]), (ConvertTo-Say $alan[1]), (ConvertTo-Say $alan[2]), (Get-Kam $veri $alan[3]), (ConvertTo-Say $alan[4]), (ConvertTo-Say $alan[5]))
  [string]::Format($inv, '{0}: [{1:0.0}, {2:0.0}, {3:0.0}]  aralik {4:0.0} cm, isinlar arasi aci {5:0.0} derece{6}', $is, $sonuc[0], $sonuc[1], $sonuc[2], $sonuc[3], $sonuc[4], $(if ($sonuc[3] -gt 8) { '  UYARI: isinlar kesismiyor (ayni nokta degil ya da poz yanlis)' } elseif ($sonuc[4] -lt 5) { '  UYARI: derinlik zayif' } else { '' })) }