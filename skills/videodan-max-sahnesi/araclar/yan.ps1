# Frame / render sheet: top row video, second row render, third row both blended (a double edge = shifted geometry; side by side hides errors of several cm).
#   & yan.ps1 -Kok D:\is -Cizim render\r3 -K 0105,0855 -Out olcum\y3.png          default -K: every Video_*.png of the folder. 5-6 cameras per sheet
#   & yan.ps1 -Kok D:\is -Cizim render\r3 -K 0855 -Kes 0,330,240,240 -En 700     one crop enlarged. -Kazanc brightens the render, -Karissiz drops the third row
param([string]$Kok = '', [Parameter(Mandatory = $true)][string]$Cizim, [string[]]$K = @(), [string[]]$Kes = @(), [int]$En = 320, [double]$Kazanc = 1, [switch]$Karissiz, [string]$Out = 'olcum\yan.png')
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\ortak.ps1"
$Kok = Get-Kok $Kok; $veri = Read-Video $Kok; $K = @(Get-Nolar $K); if (-not $K.Count) { $K = @(Get-ChildItem (Get-Tam $Kok $Cizim) -Filter 'Video_*.png' | ForEach-Object { $_.BaseName.Substring(6) } | Sort-Object) }; if (-not $K.Count) { throw "cizim yok: $Cizim" }
$bolge = if ($Kes) { ConvertTo-Sayilar $Kes } else { [double[]]@(0, 0, $veri.genislik, $veri.yukseklik) }; $boy = [int]($En * $bolge[3] / $bolge[2]); $sira = if ($Karissiz) { 2 } else { 3 }; $tuval = New-Tuval ($K.Count * ($En + 4)) ($sira * ($boy + 4)); $x = 0
foreach ($no in $K) {
  $kareYol = Get-Kare $Kok $veri $no; $cizimYol = Get-Cizim $Kok $Cizim $no; Add-Parca $tuval $kareYol $bolge $veri.genislik $veri.yukseklik $x 0 $En $boy
  if ($cizimYol) { Add-Parca $tuval $cizimYol $bolge $veri.genislik $veri.yukseklik $x ($boy + 4) $En $boy $Kazanc; if (-not $Karissiz) { Add-Parca $tuval $kareYol $bolge $veri.genislik $veri.yukseklik $x (2 * $boy + 8) $En $boy; Add-Parca $tuval $cizimYol $bolge $veri.genislik $veri.yukseklik $x (2 * $boy + 8) $En $boy $Kazanc 0.5 } } else { "cizim yok: $no" }
  Add-Yazi $tuval $no ($x + 4) 3 'Red' 13; $x += $En + 4 }
Save-Tuval $tuval (New-Cikis $Kok $Out)