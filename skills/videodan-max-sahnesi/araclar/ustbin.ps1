# Draws 3D points and lines over frames (or renders) with the solved cameras. Seconds instead of a build and a render: check every new measure like this first.
#   & ustbin.ps1 -Kok D:\is -K 0105,0130 -C 'masa 60 250 75 200 250 75 200 320 75','kose xDogu yKuzey 0' -Out olcum\u1.png
#   & ustbin.ps1 -Kok D:\is -K 0105 -Dosya olcum\cizgi.txt -Cizim render\r3        the same lines on the render Video_0105.png
# One item: name + 3 numbers = point; 6, 9, 12 ... numbers = polyline; 'kutu name x1 x2 y1 y2 z1 z2' = the 12 edges of a box. Numbers may be solved sizes: xDogu, xDogu-60.
#   -Kes u,v,w,h  only this part of the frame, enlarged (an error of 6 cm is invisible in a small full frame)
param([string]$Kok = '', [Parameter(Mandatory = $true)][string[]]$K, [string[]]$C = @(), [string]$Dosya = '', [string]$Cizim = '', [string[]]$Kes = @(), [int]$En = 640, [string]$Out = 'olcum\ustbin.png', [switch]$Adsiz)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\ortak.ps1"
$Kok = Get-Kok $Kok; $veri = Read-Video $Kok; $K = @(Get-Nolar $K); $satirlar = @($C); if ($Dosya) { $satirlar += [IO.File]::ReadAllLines((Get-Tam $Kok $Dosya)) }
$cizgi = @(foreach ($satir in $satirlar) { $satir = ($satir -replace '#.*$', '').Trim(); if (-not $satir) { continue }; $alan = @($satir.Split(' ', [StringSplitOptions]::RemoveEmptyEntries))
  if ($alan[0] -eq 'kutu') { $b = @($alan[2..7] | ForEach-Object { Get-Koor $veri $_ }); $kose = @(foreach ($z in 4, 5) { foreach ($q in @(0, 2), @(1, 2), @(1, 3), @(0, 3)) { , [double[]]@($b[$q[0]], $b[$q[1]], $b[$z]) } }); $cift = @(0, 1, 1, 2, 2, 3, 3, 0, 4, 5, 5, 6, 6, 7, 7, 4, 0, 4, 1, 5, 2, 6, 3, 7); for ($i = 0; $i -lt 24; $i += 2) { @{ Ad = $(if ($i -eq 0) { $alan[1] } else { '' }); P = @($kose[$cift[$i]], $kose[$cift[$i + 1]]) } } }
  else { if (($alan.Count - 1) % 3 -or $alan.Count -lt 4) { throw "ad + 3, 6, 9 ... sayi bekleniyordu: $satir" }; $nokta = @(for ($i = 1; $i -lt $alan.Count; $i += 3) { , [double[]]@((Get-Koor $veri $alan[$i]), (Get-Koor $veri $alan[$i + 1]), (Get-Koor $veri $alan[$i + 2])) }); @{ Ad = $alan[0]; P = $nokta } } })
$bolge = if ($Kes) { ConvertTo-Sayilar $Kes } else { [double[]]@(0, 0, $veri.genislik, $veri.yukseklik) }; $olcek = $En / $bolge[2]; $boy = [int]($bolge[3] * $olcek)
$tuval = New-Tuval ($K.Count * ($En + 6)) $boy; $kalem = New-Object Drawing.Pen ([Drawing.Color]::Cyan), 1.2; $daire = New-Object Drawing.Pen ([Drawing.Color]::Red), 1.6; $x0 = 0
foreach ($no in $K) {
  $kam = Get-Kam $veri $no; $yol = if ($Cizim) { Get-Cizim $Kok $Cizim $no } else { Get-Kare $Kok $veri $no }; if (-not $yol) { "cizim yok: $no"; continue }
  Add-Parca $tuval $yol $bolge $veri.genislik $veri.yukseklik $x0 0 $En $boy; $tuval.G.SetClip((New-Object Drawing.Rectangle -ArgumentList $x0, 0, $En, $boy))
  foreach ($c1 in $cizgi) { $yazi = $null
    if ($c1.P.Count -eq 1) { $q = $kam.Piksel($c1.P[0][0], $c1.P[0][1], $c1.P[0][2]); if ($q[2] -gt 5) { $px = $x0 + ($q[0] - $bolge[0]) * $olcek; $py = ($q[1] - $bolge[1]) * $olcek; if ([Math]::Abs($px) -lt 1e5 -and [Math]::Abs($py) -lt 1e5) { $tuval.G.DrawEllipse($daire, [single]($px - 4), [single]($py - 4), 8, 8); $yazi = @($px, $py) } } }
    for ($i = 0; $i -lt $c1.P.Count - 1; $i++) { $q = $kam.Cizgi($c1.P[$i], $c1.P[$i + 1], 5); if ($null -eq $q) { continue }; $n = @(($x0 + ($q[0] - $bolge[0]) * $olcek), (($q[1] - $bolge[1]) * $olcek), ($x0 + ($q[2] - $bolge[0]) * $olcek), (($q[3] - $bolge[1]) * $olcek)); if (@($n | Where-Object { [Math]::Abs($_) -gt 1e5 }).Count) { continue }; $tuval.G.DrawLine($kalem, [single]$n[0], [single]$n[1], [single]$n[2], [single]$n[3]); if (-not $yazi) { $yazi = @((($n[0] + $n[2]) / 2), (($n[1] + $n[3]) / 2)) } }
    if ($yazi -and $c1.Ad -and -not $Adsiz) { Add-Yazi $tuval $c1.Ad ($yazi[0] + 4) ($yazi[1] - 14) } }
  $tuval.G.ResetClip(); Add-Yazi $tuval $no ($x0 + 4) 2 'Red' 13; $x0 += $En + 6 }
Save-Tuval $tuval (New-Cikis $Kok $Out)