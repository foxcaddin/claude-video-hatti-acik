# Finds what this computer offers: 3ds Max versions (with or without Corona), Max's own Python, oiiotool, csc, Edge, Chrome.
#   $o = & ortam.ps1                      object with paths: Max, Yil, Batch, Python, Oiiotool, Csc, Edge, Chrome, Corona, MaxListe (fast)
#   & ortam.ps1 -Rapor [-Kok D:\is]       FIRST command on a new computer: also disks, memory, graphics card, running 3ds Max, sudden shutdowns
#   -Max "D:\Autodesk\3ds Max 2024"       choose by hand; else proje.json "max" in -Kok, else the newest installed Max with 3dsmaxbatch.exe
# Writes nothing, starts nothing.
param([string]$Max = '', [string]$Kok = '', [switch]$Rapor)
$ErrorActionPreference = 'Stop'

function Get-Surum([string]$klasor) {
  $klasor = $klasor.TrimEnd('\', '/')
  $exe = Join-Path $klasor '3dsmax.exe'; if (-not (Test-Path -LiteralPath $exe)) { return $null }
  $yil = 1998 + (Get-Item -LiteralPath $exe).VersionInfo.FileMajorPart
  $eklenti = $null; $pl = Join-Path $klasor 'plugins'
  if (Test-Path -LiteralPath $pl) { $eklenti = Get-ChildItem -LiteralPath $pl -Filter 'CoronaMax*.dlr' -ErrorAction SilentlyContinue | Select-Object -First 1 }
  $py = ''; foreach ($alt in 'Python\python.exe', 'Python39\python.exe', 'Python37\python.exe') { if (Test-Path -LiteralPath (Join-Path $klasor $alt)) { $py = Join-Path $klasor $alt; break } }
  $dosya = @{}; foreach ($ad in '3dsmaxbatch.exe', 'oiiotool.exe') { $yol = Join-Path $klasor $ad; $dosya[$ad] = $(if (Test-Path -LiteralPath $yol) { $yol } else { '' }) }
  [pscustomobject]@{ Yil = $yil; Klasor = $klasor; Batch = $dosya['3dsmaxbatch.exe']; Python = $py; Oiiotool = $dosya['oiiotool.exe']; Corona = $(if ($eklenti) { [string]$eklenti.VersionInfo.FileVersion } else { '' }) }
}

$aday = @()
foreach ($anahtar in (Get-ChildItem 'HKLM:\SOFTWARE\Autodesk\3dsMax' -ErrorAction SilentlyContinue)) { $deger = (Get-ItemProperty $anahtar.PSPath -ErrorAction SilentlyContinue).Installdir; if ($deger) { $aday += $deger } }
$aday += @(Get-ChildItem (Join-Path $env:ProgramFiles 'Autodesk') -Directory -Filter '3ds Max *' -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName })
$liste = @($aday | ForEach-Object { $_.TrimEnd('\', '/') } | Sort-Object -Unique | ForEach-Object { Get-Surum $_ } | Where-Object { $_ } | Sort-Object Yil -Descending)

if (-not $Max -and $Kok) { $pj = Join-Path $Kok 'proje.json'; if (Test-Path -LiteralPath $pj) { try { $Max = [string](ConvertFrom-Json ([IO.File]::ReadAllText($pj))).max } catch { Write-Warning "proje.json okunamadi: $($_.Exception.Message)" } } }
$secilen = $null
if ($Max) { $secilen = Get-Surum $Max; if (-not $secilen) { throw "Bu klasorde 3dsmax.exe yok: $Max" } }
else { $secilen = $liste | Where-Object { $_.Batch } | Select-Object -First 1 }

function Find-Tarayici([string]$ad, [string[]]$yerler) {
  foreach ($kokAnahtar in 'HKLM:', 'HKCU:') { $kayit = Get-ItemProperty "$kokAnahtar\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\$ad" -ErrorAction SilentlyContinue; if ($kayit) { $yol = ([string]$kayit.'(default)').Trim('"'); if ($yol -and (Test-Path -LiteralPath $yol)) { return $yol } } }
  foreach ($yol in $yerler) { if ($yol -and (Test-Path -LiteralPath $yol)) { return $yol } }
  ''
}
$pf = $env:ProgramFiles; $pf86 = ${env:ProgramFiles(x86)}
$csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'; if (-not (Test-Path $csc)) { $csc = '' }
$oiio = ''; $py = ''
if ($secilen) { $oiio = $secilen.Oiiotool; $py = $secilen.Python }
if (-not $oiio) { $oiio = [string]($liste | Where-Object { $_.Oiiotool } | Select-Object -First 1 -ExpandProperty Oiiotool) }
if (-not $py) { $py = [string]($liste | Where-Object { $_.Python } | Select-Object -First 1 -ExpandProperty Python) }
$sonuc = [pscustomobject]@{
  Max = $(if ($secilen) { $secilen.Klasor } else { '' }); Yil = $(if ($secilen) { $secilen.Yil } else { 0 }); Batch = $(if ($secilen) { $secilen.Batch } else { '' }); Corona = $(if ($secilen) { $secilen.Corona } else { '' })
  Python = $py; Oiiotool = $oiio; Csc = $csc
  Edge = (Find-Tarayici 'msedge.exe' @("$pf86\Microsoft\Edge\Application\msedge.exe", "$pf\Microsoft\Edge\Application\msedge.exe"))
  Chrome = (Find-Tarayici 'chrome.exe' @("$pf\Google\Chrome\Application\chrome.exe", "$pf86\Google\Chrome\Application\chrome.exe", "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe"))
  MaxListe = $liste
}
if (-not $Rapor) { return $sonuc }

$inv = [Globalization.CultureInfo]::InvariantCulture
'3ds Max surumleri:'
if ($liste.Count) { foreach ($s in $liste) { "  $($s.Yil)  $($s.Klasor)  batch:$([bool]$s.Batch)  Corona:$(if($s.Corona){$s.Corona}else{'YOK'})  oiiotool:$([bool]$s.Oiiotool)$(if($secilen -and $s.Klasor -eq $secilen.Klasor){'   <- secilen'})" } } else { '  YOK' }
foreach ($ad in 'Python', 'Oiiotool', 'Csc', 'Edge', 'Chrome') { "{0,-9} {1}" -f $ad, $(if ($sonuc.$ad) { $sonuc.$ad } else { 'YOK' }) }
"diger     " + (('git', 'node', 'ffmpeg', 'python', 'blender' | ForEach-Object { $komut = Get-Command $_ -ErrorAction SilentlyContinue | Select-Object -First 1; "$_`:$(if(-not $komut){'yok'}elseif($komut.Source -like '*WindowsApps*'){'yok (Store kisayolu)'}else{'var'})" }) -join '  ')
$isletim = Get-CimInstance Win32_OperatingSystem; $islemci = @(Get-CimInstance Win32_Processor)
"Windows   $($isletim.Caption) $($isletim.Version)  PowerShell $($PSVersionTable.PSVersion)  dil $((Get-Culture).Name) (ondalik '$((Get-Culture).NumberFormat.NumberDecimalSeparator)')"
"islemci   $($islemci[0].Name.Trim())  is parcacigi: $(($islemci | Measure-Object NumberOfLogicalProcessors -Sum).Sum)"
"bellek    $([Math]::Round($isletim.TotalVisibleMemorySize/1MB)) GB, bos $([Math]::Round($isletim.FreePhysicalMemory/1MB)) GB"
"ekran k.  $((@(Get-CimInstance Win32_VideoController) | ForEach-Object { $_.Name }) -join ', ')"
foreach ($d in (Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3')) { "disk $($d.DeviceID)   bos $(([double]$d.FreeSpace/1GB).ToString('0.0',$inv)) / $(([double]$d.Size/1GB).ToString('0',$inv)) GB" }
$acik = @(Get-CimInstance Win32_Process -Filter "Name='3dsmax.exe' or Name='3dsmaxbatch.exe'")
"acik 3ds Max surecleri: $($acik.Count) (sizin baslatmadiklariniz kullanicinindir, dokunmayin)"; foreach ($a in $acik) { $komutSatiri = [string]$a.CommandLine; "  $($a.ProcessId) (ana $($a.ParentProcessId)) $($a.CreationDate)  $($komutSatiri.Substring(0,[Math]::Min(140,$komutSatiri.Length)))" }
"son acilis $($isletim.LastBootUpTime)"
$ani = @(try { Get-WinEvent -FilterHashtable @{ LogName = 'System'; Id = 41, 6008; StartTime = (Get-Date).AddDays(-14) } -ErrorAction Stop } catch { })
"ani kapanma kaydi (14 gun): $($ani.Count)"; foreach ($a in ($ani | Select-Object -First 6)) { "  $($a.TimeCreated)  olay $($a.Id)" }
