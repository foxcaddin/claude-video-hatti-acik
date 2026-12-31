# Sharpness number per frame, to take the sharpest one in each stretch instead of a motion-blurred neighbour.
#   & keskinlik.ps1 -Kok D:\is                        best frame of every 1 s window, all numbers in olcum\keskinlik.csv
#   & keskinlik.ps1 -Kok D:\is -Bas 84 -Son 87 -Hepsi every frame between second 84 and 87, sharpest first
# The number is only comparable between frames that show nearly the same thing (gradient of the brightness divided by the mean brightness).
param([string]$Kok = '', [double]$Pencere = 1.0, [double]$Bas = 0, [double]$Son = 1e9, [switch]$Hepsi)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\ortak.ps1"
$Kok = Get-Kok $Kok; $veri = Read-Video $Kok; $klasor = Get-Tam $Kok (Get-Alan $veri 'kareler' 'kareler')
$dosyalar = @(Get-ChildItem $klasor -Filter 'f_*.jpg' | Where-Object { $_.BaseName -match '^f_\d+$' } | ForEach-Object { [pscustomobject]@{ No = $_.BaseName.Substring(2); An = [int]$_.BaseName.Substring(2) / 10.0; Yol = $_.FullName; Keskinlik = 0.0 } } | Where-Object { $_.An -ge $Bas -and $_.An -le $Son } | Sort-Object An)
if (-not $dosyalar.Count) { throw "bu aralikta kare yok: $klasor" }
$sayilar = [Sahne3D.Olc]::Keskinler([string[]]@($dosyalar | ForEach-Object { $_.Yol })); for ($i = 0; $i -lt $dosyalar.Count; $i++) { $dosyalar[$i].Keskinlik = $sayilar[$i] }
$csv = New-Cikis $Kok 'olcum\keskinlik.csv'; [IO.File]::WriteAllLines($csv, [string[]](@('kare;saniye;keskinlik') + @($dosyalar | ForEach-Object { "$($_.No);$(Format-Say $_.An);$(Format-Say $_.Keskinlik '0.00')" })))
if ($Hepsi) { $dosyalar | Sort-Object Keskinlik -Descending | ForEach-Object { "$($_.No)  $(Format-Say $_.Keskinlik '0.00')" } }
else { $dosyalar | Group-Object { [Math]::Floor($_.An / $Pencere + 1e-6) } | ForEach-Object { $sirali = @($_.Group | Sort-Object Keskinlik -Descending); "$($sirali[0].No)  $(Format-Say $sirali[0].Keskinlik '0.00')   (en bulanik $($sirali[-1].No) $(Format-Say $sirali[-1].Keskinlik '0.00'), $($sirali.Count) kare)" } }
"$($dosyalar.Count) kare -> $csv"