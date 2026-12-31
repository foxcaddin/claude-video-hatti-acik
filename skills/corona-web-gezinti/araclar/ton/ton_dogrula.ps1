# Does ton.glsl still describe this Corona version and this scene's cameras? Run it once per scene (about a minute) before trusting any brightness comparison.
#   powershell -ExecutionPolicy Bypass -File ton_dogrula.ps1 -Kok D:\is [-K A] [-MaxAcikKalsin]
# Renders 192 self-lit patches (2^-9 .. 2^7, random colours) in front of up to 3 cameras, once linear and once tone mapped (float), and compares the formula with the second.
# GECTI = largest difference <= 0.25 of an 8 bit step. The saved PNG is not used: 3ds Max converts to 8 bit with an error of up to 1.5 steps (dark values cut, bright ones raised). KALDI: an operator other than exposure + ACES OT is active (see the pipeline line) or the curve changed.
param([string]$Kok = '', [string]$K = 'A', [switch]$MaxAcikKalsin)
. "$PSScriptRoot\..\ortak.ps1"
$P = Get-Proje $Kok; $w = $P.Kok; $null = New-Item -ItemType Directory -Force "$w\olcum\ton", "$w\veri"
$null = Invoke-MaxIsi $P $K "$PSScriptRoot\ton_dogrula.ms" "$w\veri\ton_dogrula.log" (Get-SahneDeger $P)
function Get-Ton([double[]]$c, [double]$ev) {
  $k = [Math]::Pow(2, $ev); $r = $c[0] * $k; $g = $c[1] * $k; $b = $c[2] * $k
  $v = @((0.59719 * $r + 0.35458 * $g + 0.04823 * $b), (0.07600 * $r + 0.90834 * $g + 0.01566 * $b), (0.02840 * $r + 0.13383 * $g + 0.83777 * $b)) | ForEach-Object { ($_ * ($_ + 0.0245786) - 0.000090537) / ($_ * (0.983729 * $_ + 0.4329510) + 0.238081) }
  @((1.60475 * $v[0] - 0.53108 * $v[1] - 0.07367 * $v[2]), (-0.10208 * $v[0] + 1.10813 * $v[1] - 0.00605 * $v[2]), (-0.00327 * $v[0] - 0.07276 * $v[1] + 1.07602 * $v[2])) | ForEach-Object { 255 * [Math]::Pow([Math]::Min(1.0, [Math]::Max(0.0, $_)), 1 / 2.2) }
}
$no = 0; $ev = 0.0; $fark = @(); $rapor = @(); $kam = ''; $kaldi = $false
function Add-Sonuc { if ($script:fark.Count) { $en = ($script:fark | Measure-Object -Maximum).Maximum; $or = ($script:fark | Measure-Object -Average).Average; if ($en -gt 0.25) { $script:kaldi = $true }; $script:rapor += "$($script:kam)  ev $($script:ev)  kanal $($script:fark.Count)  ortalama fark $($or.ToString('F3',$SG_IC))  en buyuk $($en.ToString('F3',$SG_IC)) (8 bit adimi)  $(if($en -le 0.25){'GECTI'}else{'KALDI'})"; $script:fark = @() } }
foreach ($l in [IO.File]::ReadAllLines("$w\veri\ton_dogrula.log")) {
  $b = $l -split '\|'
  if ($b[0] -eq 'KAM') { Add-Sonuc; $no++; $kam = $b[1]; $ev = [double]::Parse($b[2], $SG_IC); $rapor += "boru hatti $kam`: $($b[3])" }
  elseif ($b[0] -eq 'P') { $t = Get-Ton @(4..6 | ForEach-Object { [double]::Parse($b[$_], $SG_IC) }) $ev; foreach ($i in 0..2) { $fark += [Math]::Abs($t[$i] - 255 * [Math]::Pow([Math]::Min(255.0, [Math]::Max(0.0, [double]::Parse($b[7 + $i], $SG_IC))) / 255, 1 / 2.2)) } }
}
Add-Sonuc
$rapor += $(if ($kaldi) { 'TON DOGRULAMASI KALDI: ton.glsl bu sahne / surum icin oldugu gibi kullanilamaz' } else { 'TON DOGRULAMASI GECTI' })
[IO.File]::WriteAllLines("$w\olcum\ton\ton_dogrula.txt", [string[]]$rapor, $SG_UTF); $rapor
if (-not $MaxAcikKalsin) { Stop-MaxIsci $P $K }