# Tilted flat picture (poster, sign, screen) -> straight rectangle by its four corners, for a texture made from the video itself.
#   & duzle.ps1 -Kok D:\is -Kare 1848 -Kose '120.5,88 301,95 298,410 117,402' -Boyut 820,1160 -Out sahne\maps\poster_1.jpg
#   corners: top left, top right, bottom right, bottom left, in frame pixels (read them with cetvel.ps1). -Kare may be a picture path.
#   -Kazanc 1.2,1.1,0.9 (r,g,b)  -Gama 1  -Keskin 0.7 (0 = off)  -Ayna (seen from behind, e.g. lettering on glass). Take the sharpest frame first.
param([string]$Kok = '', [Parameter(Mandatory = $true)][string]$Kare, [Parameter(Mandatory = $true)][string[]]$Kose, [Parameter(Mandatory = $true)][string[]]$Boyut, [string[]]$Kazanc = '1,1,1', [double]$Gama = 1, [double]$Keskin = 0.7, [switch]$Ayna, [Parameter(Mandatory = $true)][string]$Out)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\ortak.ps1"
$Kok = Get-Kok $Kok; $Kare = @(Get-Nolar $Kare)[0]; $veri = $null; if ($Kare -notmatch '\.\w+$') { $veri = Read-Video $Kok }; $noktalar = ConvertTo-Sayilar $Kose; if ($noktalar.Count -ne 8) { throw '-Kose dort nokta ister: u,v u,v u,v u,v' }; $olcu = ConvertTo-Sayilar $Boyut; $renk = ConvertTo-Sayilar $Kazanc
$cikis = New-Cikis $Kok $Out; $ortalama = [Sahne3D.Cevir]::Dortgen((Get-Kare $Kok $veri $Kare), $noktalar, [int]$olcu[0], [int]$olcu[1], $renk, $Gama, $Keskin, [bool]$Ayna, $cikis)
"$cikis  ortalama rgb $([int]$ortalama[0]),$([int]$ortalama[1]),$([int]$ortalama[2])"