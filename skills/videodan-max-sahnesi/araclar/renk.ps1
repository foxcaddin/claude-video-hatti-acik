# Colour of the same patch in frame and render (same camera, so the same pixels are the same surface). Measure before changing a material: the eye judges the surroundings.
#   & renk.ps1 -Kok D:\is -Cizim render\r3 -L '0855|120|600|60|40|parke','1040|200|300|40|40|dolap'          frame|u|v|w|h|name
# "oran" = linear video / render per channel, i.e. the factor for a linear colour or a texture gain. p10/p90: if only the dark end differs, look for a grey reflection veil (roughness, IOR), not for a colour.
# Do this in 2-3 frames with different surroundings: phone white balance drifts. One frame that disagrees is not a reason to change the material.
param([string]$Kok = '', [Parameter(Mandatory = $true)][string]$Cizim, [Parameter(Mandatory = $true)][string[]]$L)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\ortak.ps1"
$Kok = Get-Kok $Kok; $veri = Read-Video $Kok; $inv = [Globalization.CultureInfo]::InvariantCulture
function Get-Srgb([double[]]$Dogrusal) { ($Dogrusal[0..2] | ForEach-Object { [int](255 * [Math]::Pow([Math]::Max(0.0, $_), 1 / 2.2)) }) -join ',' }
foreach ($satir in $L) { $alan = $satir.Split('|'); $uvwh = ConvertTo-Sayilar ($alan[1..4] -join ' '); $yol = Get-Cizim $Kok $Cizim $alan[0]; if (-not $yol) { "cizim yok: $($alan[0])"; continue }
  $x = $uvwh[0] / $veri.genislik; $y = $uvwh[1] / $veri.yukseklik; $g = $uvwh[2] / $veri.genislik; $b = $uvwh[3] / $veri.yukseklik; $v = [Sahne3D.Olc]::Yama((Get-Kare $Kok $veri $alan[0]), $x, $y, $g, $b); $c = [Sahne3D.Olc]::Yama($yol, $x, $y, $g, $b)
  [string]::Format($inv, '{0,-6} {1,-14} video {2,-12} cizim {3,-12} | oran r {4:0.00} g {5:0.00} b {6:0.00} | dogrusal p10/p90 video {7:0.000}/{8:0.000} cizim {9:0.000}/{10:0.000}', $alan[0], $(if ($alan.Count -gt 5) { $alan[5] } else { '' }), (Get-Srgb $v), (Get-Srgb $c), ($v[0] / [Math]::Max(1e-4, $c[0])), ($v[1] / [Math]::Max(1e-4, $c[1])), ($v[2] / [Math]::Max(1e-4, $c[2])), $v[3], $v[4], $c[3], $c[4]) }