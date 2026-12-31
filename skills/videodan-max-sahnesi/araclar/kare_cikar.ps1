# Still frames from a video with the Windows media API (no ffmpeg). Frames that exist are skipped, so a broken run is simply started again.
#   & kare_cikar.ps1 -Kok D:\is -Video D:\is\oda.mp4                      every 0.5 s -> D:\is\kareler\f_0855.jpg (= second 85.5), writes D:\is\video.json
#   & kare_cikar.ps1 -Kok D:\is -Bas 84.5 -Son 86.5 -Adim 0.1             finer around one moment (video path is taken from video.json)
#   -Is 4 parallel processes; -UzunKenar 1920 shrinks bigger videos; default: the size of the video, upright also for turned phone videos.
# The focal length in a new video.json is only a START value (0.94 x long side fitted one stabilised phone video); demet.ps1 finds the real one.
param([string]$Kok = '', [string]$Video = '', [double]$Adim = 0.5, [double]$Bas = 0, [double]$Son = -1, [int]$Is = 4, [int]$UzunKenar = 0, [int]$Isci = -1)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\ortak.ps1"
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[void][Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
[void][Windows.Storage.FileProperties.VideoProperties, Windows.Storage, ContentType = WindowsRuntime]
[void][Windows.Media.Editing.MediaClip, Windows.Media.Editing, ContentType = WindowsRuntime]
[void][Windows.Media.Editing.MediaComposition, Windows.Media.Editing, ContentType = WindowsRuntime]
[void][Windows.Media.Editing.VideoFramePrecision, Windows.Media.Editing, ContentType = WindowsRuntime]
[void][Windows.Graphics.Imaging.ImageStream, Windows.Graphics.Imaging, ContentType = WindowsRuntime]
$gorevYap = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
$akisYap = ([System.IO.WindowsRuntimeStreamExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsStreamForRead' -and $_.GetParameters().Count -eq 1 })[0]
function Wait-Islem($Islem, [Type]$Tur) { $gorev = $gorevYap.MakeGenericMethod($Tur).Invoke($null, @($Islem)); try { $gorev.Wait() } catch { $ic = $_.Exception; while ($ic.InnerException) { $ic = $ic.InnerException }; throw "Windows medya: $($ic.Message.Trim()) (0x$($ic.HResult.ToString('X8')))$(if ($ic.HResult -eq 0xC00D5212 -or $ic.Message -match 'C00D5212') { ' = codec yok, cogu kez HEVC/H.265: H.264 kopya isteyin ya da Windows HEVC eklentisini kullaniciya kurdurun' })" }; $gorev.Result }

$Kok = Get-Kok $Kok; $jsonYolu = Join-Path $Kok 'video.json'; $veri = $null; if ([IO.File]::Exists($jsonYolu)) { $veri = Read-Video $Kok }
if (-not $Video) { if (-not $veri -or -not (Get-Alan $veri 'video')) { throw '-Video gerekli (video.json henuz yok)' }; $Video = $veri.video }
$Video = (Get-Tam $Kok $Video); if (-not [IO.File]::Exists($Video)) { throw "video yok: $Video" }
$klasor = Join-Path $Kok 'kareler'; $null = New-Item -ItemType Directory -Force $klasor

$dosya = Wait-Islem ([Windows.Storage.StorageFile]::GetFileFromPathAsync($Video)) ([Windows.Storage.StorageFile])
$klip = Wait-Islem ([Windows.Media.Editing.MediaClip]::CreateFromFileAsync($dosya)) ([Windows.Media.Editing.MediaClip])
$montaj = New-Object Windows.Media.Editing.MediaComposition
# PowerShell 5.1 sees the clip list as a bare COM object, so Add is called through the interface
[System.Collections.Generic.ICollection[Windows.Media.Editing.MediaClip]].GetMethod('Add').Invoke($montaj.Clips, @($klip))
$sure = $klip.OriginalDuration.TotalSeconds; if ($Son -lt 0 -or $Son -gt $sure) { $Son = $sure }

function Save-Kare([double]$An, [int]$En, [int]$Boy, [string]$Yol) {
  $kucuk = Wait-Islem ($montaj.GetThumbnailAsync([TimeSpan]::FromSeconds($An), $En, $Boy, [Windows.Media.Editing.VideoFramePrecision]::NearestFrame)) ([Windows.Graphics.Imaging.ImageStream])
  $akis = $akisYap.Invoke($null, @($kucuk)); $resim = New-Object Drawing.Bitmap $akis
  try { [Sahne3D.Resim]::Kaydet($resim, "$Yol.tmp.jpg", 95); [IO.File]::Move("$Yol.tmp.jpg", $Yol) } finally { $resim.Dispose(); $akis.Dispose(); $kucuk.Dispose() }
}
if ($Isci -ge 0) {   # child process: every Is-th frame
  $sayac = 0; $yazilan = 0; for ($sira = 0; ; $sira++) { $an = $Bas + $sira * $Adim; if ($an -ge $Son) { break }; if ($sira % $Is -ne $Isci) { continue }; $yol = Join-Path $klasor ('f_{0:0000}.jpg' -f [int][Math]::Round($an * 10)); $sayac++; if ([IO.File]::Exists($yol)) { continue }; Save-Kare $an $veri.genislik $veri.yukseklik $yol; $yazilan++ }
  "isci $Isci : $yazilan yeni, $sayac toplam"; return
}

if ($Adim -lt 0.1) { throw 'dosya adlari saniyenin onda biri: -Adim en az 0.1' }
$bilgi = Wait-Islem ($dosya.Properties.GetVideoPropertiesAsync()) ([Windows.Storage.FileProperties.VideoProperties]); $kodlama = $klip.GetVideoEncodingProperties(); $fps = 0; if ($kodlama.FrameRate.Denominator) { $fps = [Math]::Round($kodlama.FrameRate.Numerator / $kodlama.FrameRate.Denominator, 3) }
if (-not $veri) {
  $en = [int]$kodlama.Width; $boy = [int]$kodlama.Height; $yon = [string]$bilgi.Orientation   # the encoding properties already are the upright size (checked with a Rotate90 file on Windows 10 19045)
  if ($UzunKenar -gt 0 -and [Math]::Max($en, $boy) -gt $UzunKenar) { $oran = $UzunKenar / [Math]::Max($en, $boy); $en = [int][Math]::Round($en * $oran); $boy = [int][Math]::Round($boy * $oran) }
  $veri = [pscustomobject][ordered]@{ video = $Video.Replace('\', '/'); kareler = 'kareler'; genislik = $en; yukseklik = $boy; fps = $fps; sure = [Math]::Round($sure, 2); yon = $yon; cx = $en / 2.0; cy = $boy / 2.0; f = [Math]::Round(0.94 * [Math]::Max($en, $boy), 1); kameralar = (New-Object PSObject); olculer = (New-Object PSObject) }
  Save-Video $Kok $veri; "video.json yazildi: $en x $boy, $fps fps, $(Format-Say $sure '0.0') sn, yon $yon, f $($veri.f) (tahmin)"
}
$gunluk = Join-Path $Kok 'olcum'; $null = New-Item -ItemType Directory -Force $gunluk; $inv = [Globalization.CultureInfo]::InvariantCulture; $saat = [Diagnostics.Stopwatch]::StartNew()
$surecler = @(); for ($no = 0; $no -lt $Is; $no++) {
  $komut = "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Kok `"$Kok`" -Video `"$Video`" -Adim $($Adim.ToString($inv)) -Bas $($Bas.ToString($inv)) -Son $($Son.ToString($inv)) -Is $Is -Isci $no"
  $surecler += Start-Process powershell.exe -ArgumentList $komut -PassThru -WindowStyle Hidden -RedirectStandardOutput "$gunluk\kare_$no.txt" -RedirectStandardError "$gunluk\kare_$no.hata.txt" }
foreach ($surec in $surecler) { $surec.WaitForExit() }
for ($no = 0; $no -lt $Is; $no++) { [IO.File]::ReadAllText("$gunluk\kare_$no.txt").Trim(); $hata = [IO.File]::ReadAllText("$gunluk\kare_$no.hata.txt").Trim(); if ($hata) { "HATA isci $no : $($hata.Substring(0, [Math]::Min(400, $hata.Length)))" }; [IO.File]::Delete("$gunluk\kare_$no.txt"); [IO.File]::Delete("$gunluk\kare_$no.hata.txt") }
$beklenen = [int][Math]::Ceiling(($Son - $Bas) / $Adim - 1e-6); $var = 0; for ($sira = 0; $sira -lt $beklenen; $sira++) { if ([IO.File]::Exists((Join-Path $klasor ('f_{0:0000}.jpg' -f [int][Math]::Round(($Bas + $sira * $Adim) * 10))))) { $var++ } }
"kareler: $var / $beklenen, $(Format-Say $saat.Elapsed.TotalSeconds) sn -> $klasor"