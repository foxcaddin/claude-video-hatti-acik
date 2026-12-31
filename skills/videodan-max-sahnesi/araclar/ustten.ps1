# A plane seen straight on, in cm: floor or ceiling (z), or a wall (x or y). Shows the real tile size and joint offset; without ruler it is texture material.
#   & ustten.ps1 -Kok D:\is -K 0855 -Duzlem 'z 0' -Alan '0 300 0 200' -Out olcum\zemin.png                    x 0..300, y 0..200 cm, line every 20 cm
#   & ustten.ps1 -Kok D:\is -K 0855,0910 -Duzlem 'z 0' -Alan '0 300 0 200' -Olcek 8 -Izgara 0 -Out sahne\maps\zemin.jpg    several frames blended, no ruler
#   -Alan: plane z: x1 x2 y1 y2 (up = north); plane x: y1 y2 z1 z2; plane y: x1 x2 z1 z2. Sizes from video.json may be used: 'x xDogu'.
#   -Maske '0855=0,592 108,590 133,470','0910=...'  use only this polygon (frame pixels) of a frame: keep furniture, feet and glare out.
#   -Olcek pixel per cm. Where the camera is far or grazing the result is blurred, whatever the scale.
param([string]$Kok = '', [Parameter(Mandatory = $true)][string[]]$K, [string]$Duzlem = 'z 0', [Parameter(Mandatory = $true)][string[]]$Alan, [double]$Olcek = 4, [double]$Izgara = 20, [double]$Kazanc = 1, [string[]]$Maske = @(), [string]$Out = 'olcum\ustten.png')
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\ortak.ps1"
$Kok = Get-Kok $Kok; $veri = Read-Video $Kok; $K = @(Get-Nolar $K); $parca = $Duzlem.Trim() -split '\s+'; $eksen = 'xyz'.IndexOf($parca[0].ToLower()); if ($eksen -lt 0 -or $parca.Count -ne 2) { throw "-Duzlem 'z 0' gibi olmali" }
$sinir = @(($Alan -join ' ').Split(' ,'.ToCharArray(), [StringSplitOptions]::RemoveEmptyEntries) | ForEach-Object { Get-Koor $veri $_ }); if ($sinir.Count -ne 4) { throw '-Alan dort sayi ister' }
$kamlar = [Sahne3D.Kam[]]@($K | ForEach-Object { Get-Kam $veri $_ }); $yollar = [string[]]@($K | ForEach-Object { Get-Kare $Kok $veri $_ }); $maskeler = New-Object 'double[][]' $K.Count
foreach ($m in $Maske) { $no, $koseler = $m -split '=', 2; $yer = [Array]::IndexOf($K, $no); if ($yer -lt 0) { throw "maske icin kare -K listesinde yok: $no" }; $maskeler[$yer] = ConvertTo-Sayilar $koseler }
$cikis = New-Cikis $Kok $Out; [Sahne3D.Cevir]::Ustten($kamlar, $yollar, $maskeler, $eksen, (Get-Koor $veri $parca[1]), $sinir[0], $sinir[1], $sinir[2], $sinir[3], $Olcek, $Kazanc, $Izgara, $cikis); $cikis