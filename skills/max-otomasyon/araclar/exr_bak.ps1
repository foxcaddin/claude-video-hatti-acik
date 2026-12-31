# Looks into an EXR of 3ds Max / Corona: per channel smallest, mean, largest value, NaN, infinite, share above 1; and values at pixels.
#   & exr_bak.ps1 -Dosya D:\is\r1\Sunum_01.exr [-Nokta '320,180','10,20']      print
#   $g = & exr_bak.ps1 -Dosya x.exr -Nesne                                       object: $g.W, $g.H, $g.Kanal('R')[$y*$g.W+$x]  (float, linear, top row first)
# "largest" ending exactly at 1.0 means the file is not HDR (missing outputHDRbitmap:true, or an element that was clamped).
# Needs oiiotool.exe (comes with 3ds Max 2024 and 2025, not with 2023) and exr_yardim.cs beside this file.
param([Parameter(Mandatory = $true)][string]$Dosya, [string[]]$Nokta = @(), [switch]$Nesne, [string]$Max = '')
$ErrorActionPreference = 'Stop'; $inv = [Globalization.CultureInfo]::InvariantCulture
$Dosya = (Resolve-Path -LiteralPath $Dosya).ProviderPath
if (-not ('ExrYardim' -as [type])) { Add-Type -IgnoreWarnings -TypeDefinition ([IO.File]::ReadAllText("$PSScriptRoot\exr_yardim.cs")) }
$ortam = & "$PSScriptRoot\ortam.ps1" -Max $Max; if (-not $ortam.Oiiotool) { throw 'oiiotool.exe yok (3ds Max 2024 ya da 2025 ile gelir)' }
$ara = Join-Path $env:TEMP "exr_bak_$PID.exr"
try { & $ortam.Oiiotool $Dosya --scanline --compression none -d float -o $ara; if ($LASTEXITCODE -ne 0 -or -not [IO.File]::Exists($ara)) { throw "oiiotool ceviremedi: $Dosya" }; $goruntu = [ExrYardim]::Oku($ara) } finally { if ([IO.File]::Exists($ara)) { [IO.File]::Delete($ara) } }
if ($Nesne) { return $goruntu }
"$([IO.Path]::GetFileName($Dosya)) $($goruntu.W)x$($goruntu.H)"
if (-not ('ExrOzet' -as [type])) { Add-Type -TypeDefinition 'public static class ExrOzet { public static double[] Al(float[] d) { double mn = 1e300, mx = -1e300, t = 0; long n = 0, nan = 0, son = 0, bir = 0; foreach (float v in d) { if (float.IsNaN(v)) { nan++; continue; } if (float.IsInfinity(v)) { son++; continue; } n++; t += v; if (v < mn) mn = v; if (v > mx) mx = v; if (v > 1) bir++; } return new double[] { mn, n > 0 ? t / n : 0, mx, nan, son, 100.0 * bir / d.Length }; } }' }
foreach ($kanal in $goruntu.K.Keys) { $o = [ExrOzet]::Al($goruntu.K[$kanal]); [string]::Format($inv, '  {0,-24} en az {1:G5}  ort {2:G5}  en cok {3:G6}  NaN {4}  sonsuz {5}  1 ustu %{6:F2}', $kanal, $o[0], $o[1], $o[2], $o[3], $o[4], $o[5]) }
foreach ($yer in $Nokta) { $xy = $yer -split '[,; ]+'; $sira = [int]$xy[1] * $goruntu.W + [int]$xy[0]; "  ($($xy[0]),$($xy[1])): " + (($goruntu.K.Keys | ForEach-Object { "$_=" + $goruntu.K[$_][$sira].ToString('G5', $inv) }) -join '  ') }
