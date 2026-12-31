# Shared PowerShell part of the measuring tools. Dot-source it at the top of a tool: . "$PSScriptRoot\ortak.ps1"
# Contains only functions (a dot-sourced file with loop variables would overwrite the caller's: PowerShell ignores upper/lower case).
# Work folder -Kok (default: env SAHNE3D_KOK, else the current folder). <Kok>\video.json is the one place for image size, focal length and cameras:
# { "video": "D:/is/oda.mp4", "kareler": "kareler", "genislik": 478, "yukseklik": 850, "fps": 30.0, "sure": 209.1,
#   "cx": 239, "cy": 425, "f": 799.4,
#   "kameralar": { "0855": { "poz": [x, y, z, yaw, pitch, roll], "f": null, "ev": 0.0, "hata": 1.6, "gozlem": 14, "kare": null } },
#   "olculer":   { "xDogu": { "deger": 500.2, "hata": 0.8 } } }
# A camera id is the number of its frame file (tenths of a second): 0855 -> kareler\f_0855.jpg -> 3ds Max camera Video_0855 -> render Video_0855.png.
# "kare" only when the frame file has another name; "f" only when this camera has its own focal length.
Add-Type -AssemblyName System.Drawing
if (-not ('Sahne3D.Kam' -as [type])) { Add-Type -Path (Join-Path $PSScriptRoot 'ortak.cs'), (Join-Path $PSScriptRoot 'sinama.cs') -ReferencedAssemblies System.Drawing, System.Core }

function Get-Kok([string]$Yol) {
  if (-not $Yol) { $Yol = $env:SAHNE3D_KOK }; if (-not $Yol) { $Yol = (Get-Location -PSProvider FileSystem).ProviderPath }
  $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Yol).TrimEnd('\')
}
# absolute path; relative ones count from the work folder, not from the process folder that .NET would use
function Get-Tam([string]$Kok, [string]$Yol) { if ([IO.Path]::IsPathRooted($Yol)) { [IO.Path]::GetFullPath($Yol) } else { [IO.Path]::GetFullPath((Join-Path $Kok $Yol)) } }
function New-Cikis([string]$Kok, [string]$Yol) { $tamYol = Get-Tam $Kok $Yol; $null = New-Item -ItemType Directory -Force ([IO.Path]::GetDirectoryName($tamYol)); $tamYol }
function ConvertTo-Say([string]$Yazi) { [double]::Parse($Yazi, [Globalization.CultureInfo]::InvariantCulture) }
function ConvertTo-Sayilar([string[]]$Yazi) { , [double[]]@(($Yazi -join ' ').Split(' ,;'.ToCharArray(), [StringSplitOptions]::RemoveEmptyEntries) | ForEach-Object { ConvertTo-Say $_ }) }
function Format-Say([double]$Sayi, [string]$Bicim = '0.0') { $Sayi.ToString($Bicim, [Globalization.CultureInfo]::InvariantCulture) }

function Read-Video([string]$Kok) {
  $dosya = Join-Path $Kok 'video.json'; if (-not [IO.File]::Exists($dosya)) { throw "video.json yok: $dosya (kare_cikar.ps1 yazar; fotograflar icin elle yazin)" }
  $veri = ConvertFrom-Json ([IO.File]::ReadAllText($dosya))
  foreach ($alan in 'kameralar', 'olculer') { if (-not $veri.PSObject.Properties[$alan] -or $null -eq $veri.$alan) { $veri | Add-Member -Force NoteProperty $alan (New-Object PSObject) } }
  if (-not $veri.PSObject.Properties['cx'] -or -not $veri.cx) { $veri | Add-Member -Force NoteProperty cx ($veri.genislik / 2.0) }
  if (-not $veri.PSObject.Properties['cy'] -or -not $veri.cy) { $veri | Add-Member -Force NoteProperty cy ($veri.yukseklik / 2.0) }
  $veri
}
# keeps the previous file as olcum\yedek\video_<n>.json
function Save-Video([string]$Kok, $Veri) {
  $dosya = Join-Path $Kok 'video.json'
  if ([IO.File]::Exists($dosya)) { $yedek = Join-Path $Kok 'olcum\yedek'; $null = New-Item -ItemType Directory -Force $yedek; $sira = 1; while ([IO.File]::Exists("$yedek\video_$sira.json")) { $sira++ }; [IO.File]::Copy($dosya, "$yedek\video_$sira.json") }
  [IO.File]::WriteAllText($dosya, (ConvertTo-Json $Veri -Depth 8), (New-Object Text.UTF8Encoding $false))
}
function Get-Alan($Nesne, [string]$Ad, $Yoksa = $null) { if ($null -ne $Nesne -and $Nesne.PSObject.Properties[$Ad] -and $null -ne $Nesne.$Ad) { $Nesne.$Ad } else { $Yoksa } }
function Set-Alan($Nesne, [string]$Ad, $Deger) { $Nesne | Add-Member -Force NoteProperty $Ad $Deger }
function Get-KamKayit($Veri, [string]$No) { $kayit = Get-Alan $Veri.kameralar $No; if ($null -eq $kayit) { throw "video.json icinde '$No' kamerasi yok. Olanlar: $(@($Veri.kameralar.PSObject.Properties | ForEach-Object { $_.Name }) -join ' ')" }; $kayit }
function Get-Kam($Veri, [string]$No) { $kayit = Get-KamKayit $Veri $No; New-Object Sahne3D.Kam -ArgumentList $No, ([double[]]@($kayit.poz)), ([double](Get-Alan $kayit 'f' $Veri.f)), ([double]$Veri.cx), ([double]$Veri.cy) }
# PowerShell turns an unquoted list 0105,0855 into the numbers 105,855: ids are padded back to 4 digits
function Get-Nolar([string[]]$K) { @($K | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ } | ForEach-Object { if ($_ -match '^\d{1,3}$') { $_.PadLeft(4, '0') } else { $_ } }) }
function Get-KameraNolari($Veri) { @($Veri.kameralar.PSObject.Properties | ForEach-Object { $_.Name } | Sort-Object) }
function Get-Kare([string]$Kok, $Veri, [string]$No) {   # id or path of a picture
  if ($No -match '\.(jpg|jpeg|png|bmp|tif)$') { $yol = Get-Tam $Kok $No } else { $ozel = Get-Alan (Get-Alan $Veri.kameralar $No) 'kare'; $klasor = Get-Tam $Kok (Get-Alan $Veri 'kareler' 'kareler'); $yol = if ($ozel) { Get-Tam $klasor $ozel } else { Join-Path $klasor "f_$No.jpg" } }
  if (-not [IO.File]::Exists($yol)) { throw "resim yok: $yol" }; $yol
}
function Get-Cizim([string]$Kok, [string]$Klasor, [string]$No) { foreach ($uz in 'png', 'jpg') { $yol = Join-Path (Get-Tam $Kok $Klasor) "Video_$No.$uz"; if ([IO.File]::Exists($yol)) { return $yol } }; '' }
# number, name of a solved size (video.json "olculer"), name+number or name-number
function Get-Koor($Veri, [string]$Yazi) {
  $sayi = 0.0; if ([double]::TryParse($Yazi, [Globalization.NumberStyles]::Float, [Globalization.CultureInfo]::InvariantCulture, [ref]$sayi)) { return $sayi }
  $kesim = $Yazi.IndexOfAny('+-'.ToCharArray(), 1); $ad = $Yazi; $ek = 0.0; if ($kesim -gt 0) { $ad = $Yazi.Substring(0, $kesim); $ek = ConvertTo-Say $Yazi.Substring($kesim) }
  $kayit = $Veri.olculer.PSObject.Properties | Where-Object { $_.Name -ceq $ad } | Select-Object -First 1; if (-not $kayit) { throw "bilinmeyen olcu: $ad" }
  [double]$kayit.Value.deger + $ek
}
function New-Tuval([int]$En, [int]$Boy) {   # {B, G}: bitmap and drawing surface where pixel i covers [i, i+1)
  $resim = New-Object Drawing.Bitmap -ArgumentList ([Math]::Max(1, $En)), ([Math]::Max(1, $Boy)); $cizer = [Drawing.Graphics]::FromImage($resim)
  $cizer.Clear([Drawing.Color]::FromArgb(24, 24, 24)); $cizer.InterpolationMode = 'HighQualityBicubic'; $cizer.PixelOffsetMode = 'Half'; $cizer.SmoothingMode = 'AntiAlias'; @{ B = $resim; G = $cizer }
}
function Save-Tuval($Tuval, [string]$Yol) { $Tuval.G.Dispose(); [Sahne3D.Resim]::Kaydet($Tuval.B, $Yol, 92); "$Yol ($($Tuval.B.Width)x$($Tuval.B.Height))"; $Tuval.B.Dispose() }
# draws the part u,v,w,h (in frame pixels) of a picture of any size into x,y,en,boy; gain brightens, dark parts also get gamma
function Add-Parca($Tuval, [string]$Yol, [double[]]$Uvwh, [double]$KareEn, [double]$KareBoy, [int]$X, [int]$Y, [int]$En, [int]$Boy, [double]$Kazanc = 1.0, [double]$Opak = 1.0) {
  $kaynak = [Drawing.Image]::FromFile($Yol); $ozellik = New-Object Drawing.Imaging.ImageAttributes
  try { $olcekU = $kaynak.Width / $KareEn; $olcekV = $kaynak.Height / $KareBoy; $matris = New-Object Drawing.Imaging.ColorMatrix; $matris.Matrix00 = $Kazanc; $matris.Matrix11 = $Kazanc; $matris.Matrix22 = $Kazanc; $matris.Matrix33 = $Opak; $ozellik.SetColorMatrix($matris); if ($Kazanc -gt 1) { $ozellik.SetGamma(0.75) }
    $hedef = New-Object Drawing.Rectangle -ArgumentList $X, $Y, $En, $Boy; $Tuval.G.SetClip($hedef); $Tuval.G.DrawImage($kaynak, $hedef, [single]($Uvwh[0] * $olcekU), [single]($Uvwh[1] * $olcekV), [single]($Uvwh[2] * $olcekU), [single]($Uvwh[3] * $olcekV), [Drawing.GraphicsUnit]::Pixel, $ozellik); $Tuval.G.ResetClip()
  } finally { $kaynak.Dispose(); $ozellik.Dispose() }
}
function Add-Yazi($Tuval, [string]$Yazi, [double]$X, [double]$Y, [string]$Renk = 'Yellow', [double]$Boy = 9) { $harf = New-Object Drawing.Font 'Arial', ([single]$Boy); $firca = New-Object Drawing.SolidBrush ([Drawing.Color]::FromName($Renk)); $Tuval.G.DrawString($Yazi, $harf, [Drawing.Brushes]::Black, [single]($X + 1), [single]($Y + 1)); $Tuval.G.DrawString($Yazi, $harf, $firca, [single]$X, [single]$Y); $harf.Dispose(); $firca.Dispose() }