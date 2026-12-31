# Enlarged crops with a pixel ruler in ORIGINAL frame pixels. Read pick coordinates from these, never from a scaled full frame.
#   & cetvel.ps1 -Kok D:\is -L '0855|0|330|240|240','0855|200|330|120|160|2.0' -Out olcum\c1.png      frame|u|v|w|h[|gain]
#   first field: frame number, or a picture path (a render of any size shows the same coordinates): 'render\r3\Video_0855.png|0|330|240|240'
#   gain 1.6-2.6 for dark places (gamma is applied too). -Adim: ruler step in pixels, default by crop size.
param([string]$Kok = '', [Parameter(Mandatory = $true)][string[]]$L, [string]$Out = 'olcum\cetvel.png', [int]$Sutun = 2, [int]$En = 900, [int]$EnBoy = 900, [int]$Adim = 0)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\ortak.ps1"
$Kok = Get-Kok $Kok; $veri = Read-Video $Kok; $L = @($L); if ($L.Count -lt $Sutun) { $Sutun = $L.Count }
$parca = @(foreach ($satir in $L) { $alan = $satir.Split('|'); if ($alan.Count -lt 5) { throw "kare|u|v|w|h[|kazanc] bekleniyordu: $satir" }; $uvwh = ConvertTo-Sayilar ($alan[1..4] -join ' '); $zoom = [Math]::Min($En / $uvwh[2], $EnBoy / $uvwh[3]); [pscustomobject]@{ Ad = $alan[0]; Yol = (Get-Kare $Kok $veri $alan[0]); U = $uvwh; Z = $zoom; W = [int]($uvwh[2] * $zoom); H = [int]($uvwh[3] * $zoom); G = $(if ($alan.Count -gt 5) { ConvertTo-Say $alan[5] } else { 1.0 }) } })
$satirSay = [int][Math]::Ceiling($parca.Count / $Sutun); $yBas = @(0); for ($r = 0; $r -lt $satirSay; $r++) { $enYuksek = ($parca[($r * $Sutun)..([Math]::Min($parca.Count, ($r + 1) * $Sutun) - 1)] | Measure-Object H -Maximum).Maximum; $yBas += $yBas[-1] + $enYuksek + 26 }
$tuval = New-Tuval ($Sutun * ($En + 10)) $yBas[-1]
$ince = New-Object Drawing.Pen ([Drawing.Color]::FromArgb(90, 0, 255, 255)), 1; $kalin = New-Object Drawing.Pen ([Drawing.Color]::FromArgb(170, 255, 80, 80)), 1
for ($i = 0; $i -lt $parca.Count; $i++) {
  $p = $parca[$i]; $x0 = ($i % $Sutun) * ($En + 10); $y0 = $yBas[[int][Math]::Floor($i / $Sutun)] + 18; $a = $Adim; if (-not $a) { foreach ($a in 1, 2, 5, 10, 20, 50, 100, 200) { if ($a * $p.Z -ge 34) { break } } }
  Add-Parca $tuval $p.Yol $p.U $veri.genislik $veri.yukseklik $x0 $y0 $p.W $p.H $p.G
  for ($q = [Math]::Ceiling($p.U[0] / $a) * $a; $q -le $p.U[0] + $p.U[2]; $q += $a) { $x = [single]($x0 + ($q - $p.U[0]) * $p.Z); $tuval.G.DrawLine($(if ($q % ($a * 5) -eq 0) { $kalin } else { $ince }), $x, [single]$y0, $x, [single]($y0 + $p.H)); Add-Yazi $tuval "$q" ($x + 1) ($y0 + 1) 'Cyan' }
  for ($q = [Math]::Ceiling($p.U[1] / $a) * $a; $q -le $p.U[1] + $p.U[3]; $q += $a) { $y = [single]($y0 + ($q - $p.U[1]) * $p.Z); $tuval.G.DrawLine($(if ($q % ($a * 5) -eq 0) { $kalin } else { $ince }), [single]$x0, $y, [single]($x0 + $p.W), $y); Add-Yazi $tuval "$q" ($x0 + 1) ($y + 1) 'Lime' }
  Add-Yazi $tuval $p.Ad ($x0 + 2) ($y0 - 18) 'White' 11
}
Save-Tuval $tuval (New-Cikis $Kok $Out)