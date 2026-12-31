# Stage 3: bakes the light with Corona in headless workers. Safe to stop and to call again: finished pictures are skipped, a running bake is joined.
#   powershell -ExecutionPolicy Bypass -File pisir.ps1 -Kok D:\is -Deneme            trial: one run (number 0) with pisirme.gecisDeneme passes
#   ... pisir.ps1 -Kok D:\is                                                         final: pisirme.kosu runs that share pisirme.gecisSon passes
#   ... -Durum | -Dur                                                                state | stop the workers of this work folder
#   ... -Sure 540                                                                    return after 540 s, the workers go on (call again to wait further)
#   ... -Kumeler g1,g2_mutfak  -Isciler P,Q  -Gecis 12  -Kosu 1                      override proje.json
# Trial and final runs are averaged by their passes (isle.ps1), so a trial is never wasted. Few runs with many passes: every run repeats the setup of the scene.
param([string]$Kok = '', [switch]$Deneme, [int]$Gecis = 0, [int]$Kosu = 0, [string[]]$Kumeler = @(), [string[]]$Isciler = @(), [int]$Sure = 0, [switch]$Durum, [switch]$Dur, [switch]$MaxAcikKalsin)
. "$PSScriptRoot\..\ortak.ps1"
$P = Get-Proje $Kok; $w = $P.Kok; $ps = $P.Pisirme; $kl = "$w\veri\pisir"; $null = New-Item -ItemType Directory -Force $kl
if (-not $Isciler.Count) { $Isciler = $ps.isciler }; $Isciler = @($Isciler | ForEach-Object { $_ -split ',' } | Where-Object { $_ }); $Kumeler = @($Kumeler | ForEach-Object { $_ -split ',' } | Where-Object { $_ })
if (-not (Test-Path -LiteralPath "$w\max\pisirme.max")) { throw "pisirme sahnesi yok -> once pisir_hazirla.ps1 -Kok `"$w`"" }
$dug = @([IO.File]::ReadAllLines("$w\veri\atlas\dugumler.txt") | Where-Object { $_ } | ForEach-Object { , ($_ -split '\|') } | Where-Object { [int]$_[1] -gt 0 })
if ($Kumeler.Count) { foreach ($ad in $Kumeler) { if (-not ($dug | Where-Object { $_[0] -eq "PIS_$ad" })) { throw "kume yok: $ad (var olanlar: $(($dug | ForEach-Object { $_[0].Substring(4) }) -join ', '))" } }; $dug = @($dug | Where-Object { $Kumeler -contains $_[0].Substring(4) }) }
if ($Deneme) { $kosular = @(0); $gec = if ($Gecis) { $Gecis } else { $ps.gecisDeneme } } else { $ks = if ($Kosu) { $Kosu } else { [Math]::Max(1, $ps.kosu) }; $kosular = @(1..$ks); $gec = if ($Gecis) { $Gecis } else { [int][Math]::Ceiling($ps.gecisSon / [double]$ks) } }

function Get-Satirlar([string]$yol) { if (-not (Test-Path -LiteralPath $yol)) { return @() }; $a = New-Object IO.FileStream($yol, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::ReadWrite); try { $o = New-Object IO.StreamReader($a); @($o.ReadToEnd() -split "`r?`n" | Where-Object { $_ }) } finally { $a.Close() } }
function Get-Eksik { foreach ($d in $dug) { foreach ($t in $kosular) { $ad = $d[0].Substring(4); $g = "$w\veri\pisme\${ad}_r$t.gecis.txt"; $n = 0; if ((Test-Path -LiteralPath $g) -and (Test-Path -LiteralPath "$w\veri\pisme\${ad}_r$t.exr")) { $n = [int]([IO.File]::ReadAllText($g).Trim()) }; if ($n -lt $gec) { [pscustomobject]@{ Ad = $ad; Tur = $t; Is = 3e6 + [double]$d[1] * $ps.sayfa * $gec } } } } } # work: a fixed part per run + pixels x passes
function Test-Calisiyor([string]$h) { "$(& $global:SG_MAXIS -Kok $w -K $h -Sec 1 -Log "$kl\is_$h.log")" -match "$h suruyor" }
function Get-Acik { @(Get-ChildItem $kl -Filter 'kuyruk_*.txt' | ForEach-Object { $_.BaseName.Substring(7) } | Where-Object { Test-Calisiyor $_ }) }
function Start-Isciler($isler) {
  $kuy = @{}; $yuk = @{}; foreach ($h in $Isciler) { $kuy[$h] = New-Object Collections.ArrayList; $yuk[$h] = 0.0 }
  foreach ($i in ($isler | Sort-Object @{ Expression = 'Is'; Descending = $true })) { $h = $Isciler | Sort-Object { $yuk[$_] } | Select-Object -First 1; $null = $kuy[$h].Add("$($i.Ad):$($i.Tur):$gec"); $yuk[$h] += $i.Is }
  Get-ChildItem $kl -Filter 'kuyruk_*.txt' | ForEach-Object { [IO.File]::Delete($_.FullName) }
  foreach ($h in $Isciler) {
    if (-not $kuy[$h].Count) { continue }
    [IO.File]::WriteAllLines("$kl\kuyruk_$h.txt", [string[]]@($kuy[$h].ToArray() + 'SON')); if (Test-Path "$kl\is_$h.log") { [IO.File]::Delete("$kl\is_$h.log") }
    $deger = Get-SahneDeger $P; $deger['PB_SAHNE'] = "$w\max\pisirme.max"; $deger['PB_ANAHTAR'] = "$((Get-Item "$w\max\pisirme.max").LastWriteTime.Ticks)"; $deger['PB_DUGUM'] = "$w\veri\atlas\dugumler.txt"; $deger['PB_KUYRUK'] = "$kl\kuyruk_$h.txt"; $deger['PB_PISME'] = "$w\veri\pisme\"; $deger['PB_SN'] = $ps.sayfa
    $c = @(& $global:SG_MAXIS -Kok $w -K $h -Max $P.Max -Job "$PSScriptRoot\kuyruk_is.ms" -Deger $deger -Sec 1 -Log "$kl\is_$h.log") -join "`n"
    if ($c -match 'DISK DAR|ISCI ACILMADI|ISCI COKTU|bitti: HATA') { if (@(Get-Acik).Count) { Write-Warning "isci $h baslamadi, isi sonraki turda verilir: $c"; continue }; throw "isci $h baslamadi: $c" }
    Write-Gunluk "isci $h basladi: $($kuy[$h] -join '  ')"
  }
}

if ($Dur) { foreach ($h in @($Isciler + @(Get-ChildItem $kl -Filter 'kuyruk_*.txt' | ForEach-Object { $_.BaseName.Substring(7) }) | Select-Object -Unique)) { Stop-MaxIsci $P $h }; Write-Gunluk 'isciler durduruldu; pisir.ps1 kaldigi yerden devam eder'; return }
if ($Durum) { foreach ($h in @(Get-ChildItem $kl -Filter 'kuyruk_*.txt' | ForEach-Object { $_.BaseName.Substring(7) })) { "== isci $h $(if (Test-Calisiyor $h) { 'calisiyor' } else { 'calismiyor' }); kuyruk: $((Get-Satirlar "$kl\kuyruk_$h.txt") -join '  ')"; Get-Satirlar "$kl\is_$h.log" | Select-Object -Last 4 }; "eksik ($gec gecis): $((@(Get-Eksik) | ForEach-Object { "$($_.Ad) kosu $($_.Tur)" }) -join ', ')"; return }

$kay = Get-Kaynak; if ($kay.SistemGB -lt 2 -or $kay.BellekGB -lt 16) { Write-Warning "bos sanal bellek $($kay.BellekGB) GB, $env:SystemDrive surucusunde bos yer $($kay.SistemGB) GB: 3ds Max iz birakmadan kapanabilir. Yer acin ya da tek isci kullanin (-Isciler P)" }
$bas = Get-Date; $yazilan = @{}; $deneme2 = 0
while ($true) {
  $acik = @(Get-Acik)
  if (-not $acik.Count) {
    $eksik = @(Get-Eksik); if (-not $eksik.Count) { break }
    $deneme2++; if ($deneme2 -gt 3) { throw "3 denemede bitmeyen isler: $(($eksik | ForEach-Object { "$($_.Ad) kosu $($_.Tur)" }) -join ', '). Gunlukler: $kl\is_*.log. Isci iz birakmadan kapandiysa sebep cogunlukla bellektir: simdi bos sanal bellek $((Get-Kaynak).BellekGB) GB, $env:SystemDrive bos $((Get-Kaynak).SistemGB) GB" }
    Write-Gunluk "$($eksik.Count) is pisirilecek ($gec gecis)$(if ($deneme2 -gt 1) { ", deneme $deneme2" })"; $yazilan = @{}; Start-Isciler $eksik
  }
  elseif (-not $deneme2) { $deneme2 = 1; Write-Gunluk "calisan pisirmeye baglanildi: isci $($acik -join ', ')" }
  Start-Sleep -Seconds 4
  foreach ($g in Get-ChildItem $kl -Filter 'is_*.log') { $s = @(Get-Satirlar $g.FullName); $n = [int]$yazilan[$g.Name]; for ($i = $n; $i -lt $s.Count; $i++) { if ($s[$i] -match 'PISTI|HATA|UYARI') { "$($g.BaseName.Substring(3)) | $($s[$i])" } }; $yazilan[$g.Name] = $s.Count }
  if ($Sure -and ((Get-Date) - $bas).TotalSeconds -gt $Sure) { Write-Gunluk "SURUYOR: isciler arkada calisiyor. Beklemek icin ayni komutu yeniden verin, bakmak icin -Durum"; return }
}
if (-not $MaxAcikKalsin) { foreach ($h in $Isciler) { Stop-MaxIsci $P $h } }
Write-Gunluk "PISIRME BITTI: $($dug.Count) kume x $($kosular.Count) kosu, kosu basina $gec gecis. Siradaki: isle.ps1 -Kok `"$w`""
