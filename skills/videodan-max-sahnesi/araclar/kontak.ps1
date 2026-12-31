# Contact sheets: many small pictures with their names, page by page (video frames, or thumbnails of library models).
#   & kontak.ps1 -Kok D:\is                                      every 4th frame (2 s) -> olcum\kontak_1.jpg, _2 ...
#   & kontak.ps1 -Kok D:\is -Bas 84 -Son 105 -Her 1 -Ad mutfak   all frames of one stretch -> olcum\mutfak_1.jpg
#   & kontak.ps1 -Kok D:\is -No 0215,0855,1040 -Ad salon         chosen frames (everything that shows one room)
#   & kontak.ps1 -Kok D:\is -Klasor D:\is\kucuk -Her 1 -Ad bitki any picture folder
param([string]$Kok = '', [string]$Klasor = '', [int]$Her = 4, [double]$Bas = 0, [double]$Son = 1e9, [string[]]$No = @(), [string]$Ad = 'kontak', [int]$Sutun = 8, [int]$Satir = 3, [int]$Hucre = 200)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\ortak.ps1"
$Kok = Get-Kok $Kok; $ozel = [bool]$Klasor; if (-not $ozel) { $Klasor = Get-Tam $Kok (Get-Alan (Read-Video $Kok) 'kareler' 'kareler') } else { $Klasor = Get-Tam $Kok $Klasor }
$hepsi = @(Get-ChildItem $Klasor -File | Where-Object { $_.Extension -match '^\.(jpg|jpeg|png)$' } | Sort-Object Name)
if (-not $ozel) { $hepsi = @($hepsi | Where-Object { $_.BaseName -match '^f_\d+$' -and [int]$_.BaseName.Substring(2) -ge $Bas * 10 -and [int]$_.BaseName.Substring(2) -le $Son * 10 } | Sort-Object { [int]$_.BaseName.Substring(2) }) }
if ($No.Count) { $No = @(Get-Nolar $No); $secilen = @(foreach ($n in $No) { $hepsi | Where-Object { $_.BaseName -eq "f_$n" -or $_.BaseName -eq $n } }) } else { $secilen = @(for ($i = 0; $i -lt $hepsi.Count; $i += $Her) { $hepsi[$i] }) }
if (-not $secilen.Count) { throw "resim yok: $Klasor" }
$ilk = [Drawing.Image]::FromFile($secilen[0].FullName); $oran = $ilk.Height / $ilk.Width; $ilk.Dispose(); $boy = [int]($Hucre * [Math]::Max(0.4, $oran)); $sayfada = $Sutun * $Satir
for ($bas2 = 0; $bas2 -lt $secilen.Count; $bas2 += $sayfada) {
  $grup = @($secilen[$bas2..([Math]::Min($secilen.Count, $bas2 + $sayfada) - 1)]); $satirSay = [int][Math]::Ceiling($grup.Count / $Sutun); $tuval = New-Tuval ($Sutun * ($Hucre + 4)) ($satirSay * ($boy + 18))
  for ($i = 0; $i -lt $grup.Count; $i++) { $x = ($i % $Sutun) * ($Hucre + 4); $y = [int][Math]::Floor($i / $Sutun) * ($boy + 18); $resim = [Drawing.Image]::FromFile($grup[$i].FullName); try { $k = [Math]::Min([double]$Hucre / $resim.Width, [double]$boy / $resim.Height); $tuval.G.DrawImage($resim, (New-Object Drawing.Rectangle -ArgumentList $x, ($y + 16), ([int]($resim.Width * $k)), ([int]($resim.Height * $k)))) } finally { $resim.Dispose() }; Add-Yazi $tuval ($grup[$i].BaseName -replace '^f_', '') $x $y 'Yellow' 10 }
  Save-Tuval $tuval (New-Cikis $Kok "olcum\$($Ad)_$([int]($bas2 / $sayfada) + 1).jpg")
}