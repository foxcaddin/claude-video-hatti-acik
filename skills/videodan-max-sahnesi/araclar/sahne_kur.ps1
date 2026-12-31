# Creates the scene folder <Kok>\sahne that will be delivered: build.ms, scripts\00_sahne_lib.ms, maps, modeller.
#   & sahne_kur.ps1 -Kok D:\is             empty start (one file 99_adimlar.ms with the step list)
#   & sahne_kur.ps1 -Kok D:\is -Ornek      with the small two-room example (materials, rooms, light, plan) that belongs to sinama.ps1: read it, run it, then replace it
# Existing files are never overwritten, except build.ms and the library with -Yenile.
param([string]$Kok = '', [switch]$Ornek, [switch]$Yenile)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\ortak.ps1"
$Kok = Get-Kok $Kok; $sahne = Join-Path $Kok 'sahne'; $null = New-Item -ItemType Directory -Force "$sahne\scripts", "$sahne\maps", "$sahne\modeller"
function Copy-Yeni([string]$Kaynak, [string]$Hedef, [bool]$Ustune) { if ([IO.File]::Exists($Hedef) -and -not $Ustune) { "var, dokunulmadi: $Hedef" } else { [IO.File]::Copy($Kaynak, $Hedef, $true); $Hedef } }
Copy-Yeni "$PSScriptRoot\build.ms" "$sahne\build.ms" $Yenile; Copy-Yeni "$PSScriptRoot\sahne_lib.ms" "$sahne\scripts\00_sahne_lib.ms" $Yenile
if ($Ornek) { foreach ($dosya in Get-ChildItem "$PSScriptRoot\ornek" -Filter *.ms) { Copy-Yeni $dosya.FullName "$sahne\scripts\$($dosya.Name)" $false } }
elseif (-not [IO.File]::Exists("$sahne\scripts\99_adimlar.ms")) { [IO.File]::WriteAllText("$sahne\scripts\99_adimlar.ms", "-- order of the build; every step is a function of the files before this one`r`nfn coAdimlar = (`r`n`tcoRun `"Kamera`" coVideoKameralar   -- from 80_kameralar.ms (kamera_ms.ps1)`r`n`tcoRun `"Render ayari`" coRender`r`n)`r`n"); "$sahne\scripts\99_adimlar.ms" }