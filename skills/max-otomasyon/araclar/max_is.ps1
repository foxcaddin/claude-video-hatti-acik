# Runs MAXScript jobs in a headless 3ds Max that stays open (one 3dsmaxbatch session per letter; scene and globals stay in the session).
#   & max_is.ps1 -Kok D:\is -K A -Job is.ms -Sec 500 -Log is.log                     give a job, wait until done or -Sec is over, show errors, warnings and the end of the log
#   & max_is.ps1 -Kok D:\is -K A -Job is.ms -Deger @{RL_GECIS=8; RL_KLASOR='D:\r\'}  the same with values: they arrive as MAXScript globals (string, number, bool, array)
#   & max_is.ps1 -Kok D:\is -K A -Sec 500 -Log is.log                                no new job: go on waiting for the running one
#   & max_is.ps1 -Kok D:\is -K A -Durum  |  -Dur                                     state  |  stop this letter's session (only processes started here)
# -Kok: work folder, worker files go to <Kok>\max\w<K> (default: env SAHNE3D_KOK, else the current folder). -Max: 3ds Max folder (default: see ortam.ps1).
# From cmd.exe or a .cmd file (hashtables do not pass through -File):
#   powershell -NoProfile -ExecutionPolicy Bypass -Command "& 'C:\...\max_is.ps1' -Kok D:\is -K A -Job is.ms -Deger 'RL_GECIS=8','RL_KLASOR=D:/r'"
# First line of the answer: "A bitti: OK | 3.2 sn", "A bitti: HATA ...", "A suruyor ...", "ISCI COKTU ...", "ISCI ACILMADI ...", "DISK DAR ...".
# -EnAzDisk: no new job while the system drive has fewer GB free (default 3, 0 = off). The Windows page file grows there with every 3ds Max; a full drive also breaks the saving of other programs.
param([string]$K = 'A', [string]$Job = '', [int]$Sec = 60, [string]$Log = '', [switch]$Durum, [switch]$Dur, [string]$Kok = '', [string]$Max = '', [object]$Deger = $null, [int]$Acilis = 240, [double]$EnAzDisk = 3)
$ErrorActionPreference = 'Stop'
if ($K -cnotmatch '^[A-Za-z0-9_]+$') { throw "-K harf ya da rakam olmali: $K" }
if (-not $Kok) { $Kok = $env:SAHNE3D_KOK }; if (-not $Kok) { $Kok = (Get-Location -PSProvider FileSystem).ProviderPath }
$Kok = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Kok).TrimEnd('\')
if ($Log) { $Log = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Log) }
$klasor = "$Kok\max\w$K"; $kimlikDosya = "$klasor\pid.txt"; $bittiDosya = "$klasor\bitti.txt"; $cikti = "$klasor\out.txt"
$utfBom = New-Object Text.UTF8Encoding $true

function Remove-Dosya([string]$yol) { if ([IO.File]::Exists($yol)) { [IO.File]::Delete($yol) } }
# text of a file that another process may still write: 3dsmaxbatch output is UTF-16 without BOM, MAXScript logs are UTF-8 or the Windows code page
function Read-Metin([string]$yol, [long]$bas = 0) {
  if (-not [IO.File]::Exists($yol)) { return '' }
  $akis = New-Object IO.FileStream($yol, [IO.FileMode]::Open, [IO.FileAccess]::Read, ([IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete))
  try { if ($bas -gt $akis.Length) { $bas = 0 }; $null = $akis.Seek($bas, 'Begin'); $ham = New-Object byte[] ($akis.Length - $bas); $okunan = 0; while ($okunan -lt $ham.Length) { $adet = $akis.Read($ham, $okunan, $ham.Length - $okunan); if ($adet -le 0) { break }; $okunan += $adet } } finally { $akis.Close() }
  if ($okunan -eq 0) { return '' }
  $sifir = 0; $bakilan = [Math]::Min($okunan, 400); for ($i = 1; $i -lt $bakilan; $i += 2) { if ($ham[$i] -eq 0) { $sifir++ } }
  if ($sifir -gt $bakilan / 6) { return [Text.Encoding]::Unicode.GetString($ham, 0, $okunan).TrimStart([char]0xFEFF) }
  try { return (New-Object Text.UTF8Encoding($false, $true)).GetString($ham, 0, $okunan).TrimStart([char]0xFEFF) } catch { return [Text.Encoding]::Default.GetString($ham, 0, $okunan) }
}
# pid.txt: launcher id, its start time, 3dsmax.exe id, its start time. The start time guards against ids that Windows gave to someone else after a restart.
function Get-Kimlik { $kimlik = @{ b = 0; bt = [long]0; m = 0; mt = [long]0 }; if ([IO.File]::Exists($kimlikDosya)) { $satirlar = @([IO.File]::ReadAllLines($kimlikDosya)); if ($satirlar.Count -ge 2) { $kimlik.b = [int]$satirlar[0]; $kimlik.bt = [long]$satirlar[1] }; if ($satirlar.Count -ge 4) { $kimlik.m = [int]$satirlar[2]; $kimlik.mt = [long]$satirlar[3] } }; $kimlik }
function Get-Bizimki([int]$no, [long]$baslangic, [string]$ad) { if (-not $no) { return $null }; $surec = Get-Process -Id $no -ErrorAction SilentlyContinue; if ($surec -and $surec.ProcessName -eq $ad) { try { if ($surec.StartTime.Ticks -eq $baslangic) { return $surec } } catch { } }; $null }
function Get-Isci { $kimlik = Get-Kimlik; Get-Bizimki $kimlik.b $kimlik.bt '3dsmaxbatch' }
function Save-Cocuk {   # find 3dsmax.exe under our launcher once and remember it
  $kimlik = Get-Kimlik; if ($kimlik.m -or -not (Get-Isci)) { return }
  foreach ($cocuk in @(Get-CimInstance Win32_Process -Filter "ParentProcessId=$($kimlik.b)" | Where-Object { $_.Name -eq '3dsmax.exe' })) {
    $surec = Get-Process -Id $cocuk.ProcessId -ErrorAction SilentlyContinue
    if ($surec) { try { $surec.PriorityClass = 'BelowNormal' } catch { }; [IO.File]::WriteAllLines($kimlikDosya, [string[]]@($kimlik.b, $kimlik.bt, $surec.Id, $surec.StartTime.Ticks)); return }
  }
}
function Get-Cokus {   # '' = alive
  $kimlik = Get-Kimlik
  if ($kimlik.m -and -not (Get-Bizimki $kimlik.m $kimlik.mt '3dsmax')) { return '3dsmax.exe kapandi' }
  if (-not (Get-Isci)) { return 'baslatici 3dsmaxbatch.exe kapandi' }
  ''
}
function Stop-Isci {   # the child first: a killed launcher leaves its 3dsmax.exe rendering
  $kimlik = Get-Kimlik; $say = 0
  $cocuklar = @(); if (Get-Isci) { $cocuklar = @(Get-CimInstance Win32_Process -Filter "ParentProcessId=$($kimlik.b)" | Where-Object { $_.Name -eq '3dsmax.exe' } | ForEach-Object { [int]$_.ProcessId }) }
  $kayitli = Get-Bizimki $kimlik.m $kimlik.mt '3dsmax'; if ($kayitli -and $cocuklar -notcontains $kayitli.Id) { $cocuklar += $kayitli.Id }
  foreach ($no in $cocuklar) { Stop-Process -Id $no -Force -Confirm:$false -ErrorAction SilentlyContinue; $say++ }
  $baslatici = Get-Isci; if ($baslatici) { Stop-Process -Id $baslatici.Id -Force -Confirm:$false -ErrorAction SilentlyContinue; $say++ }
  foreach ($no in $cocuklar) { try { Wait-Process -Id $no -Timeout 15 -ErrorAction Stop } catch { } }
  Remove-Dosya $kimlikDosya; if ($say) { "isci $K kapandi" } else { "isci $K zaten kapali" }
}
function ConvertTo-Mxs($deg) {
  $inv = [Globalization.CultureInfo]::InvariantCulture
  if ($null -eq $deg) { return 'undefined' }
  if ($deg -is [bool]) { return $deg.ToString().ToLower() }
  if ($deg -is [int] -or $deg -is [long]) { return $deg.ToString($inv) }
  if ($deg -is [double] -or $deg -is [single] -or $deg -is [decimal]) { $yazi = ([double]$deg).ToString('R', $inv); if ($yazi -notmatch '[.eE]') { $yazi += '.0' }; return $yazi }
  if ($deg -is [Collections.IEnumerable] -and $deg -isnot [string]) { return '#(' + (@($deg | ForEach-Object { ConvertTo-Mxs $_ }) -join ', ') + ')' }
  '"' + ([string]$deg).Replace('\', '\\').Replace('"', '\"').Replace("`r`n", '\n').Replace("`n", '\n') + '"'
}
function Get-Degerler($gelen) {   # hashtable, or text pairs AD=deger (number, true/false, JSON list, else text)
  $tablo = @{}; if ($null -eq $gelen) { return $tablo }
  if ($gelen -is [Collections.IDictionary]) { foreach ($ad in $gelen.Keys) { $tablo[[string]$ad] = $gelen[$ad] } }
  else { foreach ($cift in @($gelen)) { $kesim = ([string]$cift).IndexOf('='); if ($kesim -lt 1) { throw "-Deger AD=deger bekler: $cift" }; $ad = $cift.Substring(0, $kesim).Trim(); $yazi = $cift.Substring($kesim + 1); $sayi = 0.0
      if ($yazi -match '^-?\d{1,9}$') { $tablo[$ad] = [int]$yazi } elseif ([double]::TryParse($yazi, [Globalization.NumberStyles]::Float, [Globalization.CultureInfo]::InvariantCulture, [ref]$sayi)) { $tablo[$ad] = $sayi } elseif ($yazi -match '^(true|false)$') { $tablo[$ad] = ($yazi -eq 'true') } elseif ($yazi -match '^\s*\[') { $tablo[$ad] = @((ConvertFrom-Json $yazi) | ForEach-Object { $_ }) } else { $tablo[$ad] = $yazi } } }
  # -cnotmatch: on a Turkish Windows -match refuses the letter I in [A-Za-z]
  foreach ($ad in $tablo.Keys) { if ($ad -cnotmatch '^[A-Za-z_][A-Za-z0-9_]*$') { throw "-Deger: gecersiz MAXScript adi '$ad'" } }
  $tablo
}
function Show-Uyari {   # what 3ds Max and the renderer said since this job was given
  $bas = 0; if ([IO.File]::Exists("$klasor\out_bas.txt")) { $bas = [long][IO.File]::ReadAllText("$klasor\out_bas.txt") }
  $satirlar = (Read-Metin $cikti $bas) -split "`r?`n" | Where-Object { $_ -match 'WARNING|ERROR|Exception|HATA' } | ForEach-Object { $_ -replace '^\d+[./]\d+[./]\d+ \d+:\d+:\d+( [AP]M)?;\s*', '' }
  foreach ($grup in @($satirlar | Group-Object | Select-Object -First 12)) { "  MAX DIYOR ($($grup.Count)x): $($grup.Name.Substring(0,[Math]::Min(300,$grup.Name.Length)))" }
}

function Show-Yer {   # place of a MAXScript error: file, line and text (the character offset comes from the worker)
  $yerDosya = "$klasor\yer.txt"; if (-not [IO.File]::Exists($yerDosya)) { return }
  $yerSatir = (Read-Metin $yerDosya).Trim() -split "`r?`n"; if ($yerSatir.Count -lt 2) { return }
  $kaynak = $yerSatir[1]; if (-not [IO.File]::Exists($kaynak)) { return }
  $metin = Read-Metin $kaynak; $ofset = [Math]::Min([int]$yerSatir[0], $metin.Length); $no = $metin.Substring(0, $ofset).Split("`n").Count; $tumu = $metin.Split("`n")
  if ($kaynak -eq "$klasor\running.ms" -and [IO.File]::Exists("$klasor\is_yolu.txt")) { $kaynak = [IO.File]::ReadAllText("$klasor\is_yolu.txt") }
  # compile errors point into the line; run time errors often point at the line break before or after the failing one, so two lines are shown
  $bitis = $no; if ((Read-Metin $bittiDosya) -cnotmatch 'Syntax error|Compile error') { $bitis = [Math]::Min($no + 1, $tumu.Count) }
  "  YER: $kaynak satir $no$(if($bitis -gt $no){"-$bitis"})"; for ($i = $no; $i -le $bitis; $i++) { "    ${i}: $($tumu[$i-1].TrimEnd())" }
}

if ($Dur) { Stop-Isci; return }
$calisiyor = { [IO.File]::Exists("$klasor\job.ms") -or ([IO.File]::Exists("$klasor\running.ms") -and -not [IO.File]::Exists($bittiDosya)) }
if ($Durum) {
  if (-not (Get-Isci)) { $kimlik = Get-Kimlik; $yetim = Get-Bizimki $kimlik.m $kimlik.mt '3dsmax'; "isci $K kapali$(if($yetim){", ama 3dsmax.exe $($yetim.Id) yetim kalmis ve calisiyor: -Dur ile kapatin"})"; return }
  $kimlik = Get-Kimlik; $maxSurec = Get-Bizimki $kimlik.m $kimlik.mt '3dsmax'; $ek = ''
  if ($maxSurec) { $once = $maxSurec.TotalProcessorTime.TotalSeconds; Start-Sleep -Milliseconds 1500; $maxSurec.Refresh(); $ek = " islemci: son 1.5 sn'de $([Math]::Round($maxSurec.TotalProcessorTime.TotalSeconds-$once,1)) sn, bellek $([Math]::Round($maxSurec.WorkingSet64/1GB,1)) GB" }
  "isci $K acik (baslatici $($kimlik.b), 3dsmax $($kimlik.m)) hazir:$([IO.File]::Exists("$klasor\hazir.txt")) calisiyor:$(& $calisiyor)$ek"; return
}

if ($Job) {
  $Job = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Job)
  if (-not [IO.File]::Exists($Job)) { "IS DOSYASI YOK: $Job"; return }
  if ((Get-Isci) -and -not (Get-Cokus) -and (& $calisiyor)) { "isci $K hala onceki isi yapiyor; bekleyin ya da -Dur ile kapatin"; return }
  $bosDisk = (New-Object IO.DriveInfo $env:SystemDrive).AvailableFreeSpace / 1GB
  if ($bosDisk -lt $EnAzDisk) { "DISK DAR: $env:SystemDrive $([Math]::Round($bosDisk,1)) GB bos, en az $EnAzDisk GB gerekir; is verilmedi. Yer acilinca ayni komutu yeniden verin (2 dakikada bir bakin), bu arada yeni Max acmayin."; return }
  $degerler = Get-Degerler $Deger
  $null = New-Item -ItemType Directory -Force $klasor
  if ((Get-Kimlik).b -and (Get-Cokus)) { $null = Stop-Isci }   # leftovers of a crashed session
  if (-not (Get-Isci)) {
    $ortam = & "$PSScriptRoot\ortam.ps1" -Max $Max -Kok $Kok
    if (-not $ortam.Batch) { "ISCI ACILMADI: 3dsmaxbatch.exe bulunamadi (3ds Max 2018 ve sonrasi gerekir)"; return }
    "3ds Max $($ortam.Yil), Corona: $(if($ortam.Corona){$ortam.Corona}else{'YOK'})"
    foreach ($ad in 'hazir.txt', 'bitti.txt', 'job.ms', 'running.ms', 'quit.txt', 'deger.ms', 'deger_adlari.txt', 'out_bas.txt', 'out.txt', 'err.txt', 'yer.txt', 'is_yolu.txt') { Remove-Dosya "$klasor\$ad" }
    [IO.File]::WriteAllText("$klasor\isci.ms", "global WK_DIR = $(ConvertTo-Mxs "$klasor\")`r`nfileIn $(ConvertTo-Mxs "$PSScriptRoot\worker.ms")`r`n", $utfBom)
    $surec = Start-Process $ortam.Batch -ArgumentList "`"$klasor\isci.ms`" -v 2" -PassThru -WindowStyle Hidden -RedirectStandardOutput $cikti -RedirectStandardError "$klasor\err.txt"
    try { $surec.PriorityClass = 'BelowNormal' } catch { }
    [IO.File]::WriteAllLines($kimlikDosya, [string[]]@($surec.Id, $surec.StartTime.Ticks))
    $son = (Get-Date).AddSeconds($Acilis); while (-not [IO.File]::Exists("$klasor\hazir.txt") -and (Get-Date) -lt $son -and -not $surec.HasExited) { Start-Sleep -Milliseconds 400 }
    if (-not [IO.File]::Exists("$klasor\hazir.txt")) {
      $durumYazi = if ($surec.HasExited) { "3dsmaxbatch kapandi, cikis kodu $($surec.ExitCode)" } else { "$Acilis sn doldu, surec yasiyor; -Durum ile bakin, -Dur ile kapatin" }
      "ISCI ACILMADI: $durumYazi"; (Read-Metin $cikti) -split "`r?`n" | Where-Object { $_ } | Select-Object -Last 12; return
    }
  }
  Save-Cocuk
  # values: globals of the previous call that are not given again are cleared, so an "if X == undefined do X = ..." default works again
  $adDosya = "$klasor\deger_adlari.txt"; $eskiAdlar = @(); if ([IO.File]::Exists($adDosya)) { $eskiAdlar = @([IO.File]::ReadAllLines($adDosya)) }
  $yaz = @("global WK_KOK = $(ConvertTo-Mxs "$Kok\")", "global WK_LOG = $(ConvertTo-Mxs $Log)", "global WK_JOB = $(ConvertTo-Mxs $Job)")
  foreach ($ad in $eskiAdlar) { if ($ad -and -not $degerler.ContainsKey($ad)) { $yaz += "global $ad = undefined" } }
  foreach ($ad in ($degerler.Keys | Sort-Object)) { $yaz += "global $ad = $(ConvertTo-Mxs $degerler[$ad])" }
  [IO.File]::WriteAllText("$klasor\deger.ms", ($yaz -join "`r`n") + "`r`n", $utfBom); [IO.File]::WriteAllLines($adDosya, [string[]]@($degerler.Keys))
  $uzunluk = 0; if ([IO.File]::Exists($cikti)) { $uzunluk = (New-Object IO.FileInfo $cikti).Length }; [IO.File]::WriteAllText("$klasor\out_bas.txt", [string]$uzunluk)
  [IO.File]::WriteAllText("$klasor\is_yolu.txt", $Job, $utfBom); Remove-Dosya $bittiDosya; Remove-Dosya "$klasor\job.tmp"; [IO.File]::Copy($Job, "$klasor\job.tmp"); [IO.File]::SetAttributes("$klasor\job.tmp", 'Normal'); [IO.File]::SetLastWriteTimeUtc("$klasor\job.tmp", [DateTime]::UtcNow)
  Remove-Dosya "$klasor\job.ms"; [IO.File]::Move("$klasor\job.tmp", "$klasor\job.ms")   # move, so a half written job is never read
}
elseif (-not (Get-Isci) -and -not [IO.File]::Exists($bittiDosya)) { "isci $K kapali"; return }

$kimlik = Get-Kimlik; $maxSurec = Get-Bizimki $kimlik.m $kimlik.mt '3dsmax'; $islemciOnce = 0; if ($maxSurec) { $islemciOnce = $maxSurec.TotalProcessorTime.TotalSeconds }
$beklemeBasi = Get-Date; $son = $beklemeBasi.AddSeconds($Sec); $cokus = ''
while (-not [IO.File]::Exists($bittiDosya) -and (Get-Date) -lt $son) { $cokus = Get-Cokus; if ($cokus) { Start-Sleep -Milliseconds 500; break }; Start-Sleep -Milliseconds 300 }
$isBasi = $null; foreach ($ad in 'running.ms', 'job.ms') { if (-not $isBasi -and [IO.File]::Exists("$klasor\$ad")) { $isBasi = [IO.File]::GetLastWriteTimeUtc("$klasor\$ad") } }
if ([IO.File]::Exists($bittiDosya)) { "$K bitti: $(((Read-Metin $bittiDosya).Trim() -split "`r?`n" | ForEach-Object { $_.Trim() }) -join ' ')"; Show-Yer }
elseif ($cokus) {
  "ISCI COKTU: $cokus. Bir sonraki -Job yeni oturum acar (sahne ve degiskenler gitti)."
  if ($isBasi) { Get-ChildItem $env:TEMP -Filter '3dsmax_minidump*.dmp' -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTimeUtc -gt $isBasi } | ForEach-Object { "  dokum dosyasi: $($_.FullName)" } }
}
else {
  $gecen = [Math]::Round(((Get-Date) - $beklemeBasi).TotalSeconds); $satir = "$K suruyor"; if ($isBasi) { $satir += " | $([Math]::Round(([DateTime]::UtcNow-$isBasi).TotalSeconds)) sn oldu" }
  if ($maxSurec) { $maxSurec.Refresh(); $harcanan = [Math]::Round($maxSurec.TotalProcessorTime.TotalSeconds - $islemciOnce, 1); $satir += " | son $gecen sn'de $harcanan islemci-sn"; if ($gecen -ge 15 -and $harcanan -lt 0.3) { $satir += ' | UYARI: Max hic calismiyor, takilmis ya da bir pencere bekliyor olabilir' } }
  $satir
}
Show-Uyari
if ($Log) {
  if (-not [IO.File]::Exists($Log)) { "(log yok: $Log)" }
  elseif ($isBasi -and [IO.File]::GetLastWriteTimeUtc($Log) -lt $isBasi.AddSeconds(-2)) { "(log ESKI, bu is henuz hic yazmadi: $Log)" }
  else {
    $satirlar = @((Read-Metin $Log).TrimEnd() -split "`r?`n"); $gizli = $satirlar.Count - 40
    if ($gizli -gt 0) { $satirlar[0..($gizli - 1)] | Where-Object { $_ -clike 'HATA*' } | Select-Object -First 10 | ForEach-Object { "$_   (logun yukarisindan)" }; "... $gizli satir yukarida: $Log" }
    $satirlar | Select-Object -Last 40
  }
}
