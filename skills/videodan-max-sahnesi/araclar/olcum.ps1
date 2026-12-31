# Per camera: exposure difference to the frame (EV), colour ratios, speckles. Judge light and denoiser by these numbers, not by eye.
#   & olcum.ps1 -Kok D:\is -Cizim render\r3                 one line per Video_*.png
#   & olcum.ps1 -Kok D:\is -Cizim render\r3 -Yaz            also add the measured EV to "ev" of every camera in video.json; then run kamera_ms.ps1 and render again
#   & olcum.ps1 -Kok D:\is -Resim a.png,b.png               only speckles and grain of any pictures (denoiser tests)
# EV > 0: render too dark. p20 and p80 far apart: a light or a surface is wrong, not the exposure. Stop at about +-0.25 EV. Cells that are black or blown out are ignored.
# -EnAz 0.25: with -Yaz, cameras where fewer cells were usable are left alone.
param([string]$Kok = '', [string]$Cizim = '', [string[]]$K = @(), [string[]]$Resim = @(), [switch]$Yaz, [double]$EnAz = 0.25)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\ortak.ps1"
$Kok = Get-Kok $Kok; $inv = [Globalization.CultureInfo]::InvariantCulture
foreach ($yol in @($Resim | ForEach-Object { $_ -split ',' })) { $kum = [Sahne3D.Olc]::Kum((Get-Tam $Kok $yol)); [string]::Format($inv, '{0,-24} parlak nokta {1,5:0} ({2:0.00} binde)  ince gren {3:0.00}', [IO.Path]::GetFileName($yol), $kum[0], $kum[1], $kum[2]) }
if (-not $Cizim) { return }
$veri = Read-Video $Kok; $K = @(Get-Nolar $K); if (-not $K.Count) { $K = @(Get-ChildItem (Get-Tam $Kok $Cizim) -Filter 'Video_*.png' | ForEach-Object { $_.BaseName.Substring(6) } | Sort-Object) }; $degisen = 0
foreach ($no in $K) {
  $cizimYol = Get-Cizim $Kok $Cizim $no; if (-not $cizimYol) { "cizim yok: $no"; continue }; $s = [Sahne3D.Olc]::Ev($cizimYol, (Get-Kare $Kok $veri $no), 24); $kum = [Sahne3D.Olc]::Kum($cizimYol)
  [string]::Format($inv, '{0,-6} EV {1,5:0.00} (p20 {2,5:0.00} p80 {3,5:0.00}, hucre %{4:0}) | video/cizim kirmizi:yesil x{5:0.00} mavi:yesil x{6:0.00} | cizim p10/50/90 {7:0.000}/{8:0.000}/{9:0.000} video {10:0.000}/{11:0.000}/{12:0.000} | nokta {13:0.00} binde, gren {14:0.00}', $no, $s[0], $s[1], $s[2], (100 * $s[5]), $s[3], $s[4], $s[6], $s[7], $s[8], $s[9], $s[10], $s[11], $kum[1], $kum[2])
  if ($Yaz) { if ($s[5] -lt $EnAz -or [double]::IsNaN($s[0])) { "  $no : az hucre, ev degismedi" } else { $kayit = Get-KamKayit $veri $no; Set-Alan $kayit 'ev' ([Math]::Round([double](Get-Alan $kayit 'ev' 0.0) + $s[0], 2)); $degisen++ } } }
if ($Yaz -and $degisen) { Save-Video $Kok $veri; "video.json: $degisen kameranin ev degeri guncellendi; simdi kamera_ms.ps1" }