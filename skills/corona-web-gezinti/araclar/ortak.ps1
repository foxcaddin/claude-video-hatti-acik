# Shared by aktar.ps1, referans.ps1, pisir_hazirla.ps1, pisir.ps1, isle.ps1:   . "$PSScriptRoot\..\ortak.ps1"
# Get-Proje reads <Kok>\proje.json and fills every missing field with its default (list: referans\proje-json.md). Get-Isci calls the worker tool of the skill max-otomasyon.
$ErrorActionPreference = 'Stop'
$global:SG_UTF = New-Object Text.UTF8Encoding $true
$global:SG_IC = [Globalization.CultureInfo]::InvariantCulture
$global:SG_ARAC = $PSScriptRoot
$global:SG_MAXIS = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..\max-otomasyon\araclar\max_is.ps1'))

function Get-Alan($nesne, [string]$ad, $yoksa) { if ($null -ne $nesne -and $nesne.PSObject.Properties[$ad] -and $null -ne $nesne.$ad -and "$($nesne.$ad)" -ne '') { return $nesne.$ad }; $yoksa }
function Get-TamYol([string]$kok, [string]$yol) { if (-not $yol) { return '' }; $yol = $yol.Replace('/', '\'); if ([IO.Path]::IsPathRooted($yol)) { $yol } else { [IO.Path]::GetFullPath((Join-Path $kok $yol)) } }
# Name patterns with * and ?: upper and lower case equal on every Windows language (-like does not match I with i under Turkish settings)
function Test-Desen([string]$ad, $desen) { foreach ($q in @($desen)) { if ($q -and [regex]::IsMatch($ad, '^' + [regex]::Escape($q).Replace('\*', '.*').Replace('\?', '.') + '$', 'IgnoreCase,CultureInvariant')) { return $true } }; $false }
function Write-Gunluk([string]$metin) { Write-Host ("{0}  {1}" -f (Get-Date -Format 'HH:mm:ss'), $metin) }

function Get-Proje([string]$Kok) {
  if (-not $Kok) { $Kok = $env:SAHNE3D_KOK }; if (-not $Kok) { throw 'Calisma klasoru verilmedi: -Kok D:\is (icinde proje.json olmali)' }
  $Kok = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Kok).TrimEnd('\'); $dosya = "$Kok\proje.json"
  if (-not (Test-Path -LiteralPath $dosya)) { throw "proje.json yok: $dosya  (ornek: beceri klasorunde ornek\proje.json, alanlar: referans\proje-json.md)" }
  try { $j = ConvertFrom-Json ([IO.File]::ReadAllText($dosya)) } catch { throw "proje.json okunamadi: $($_.Exception.Message)" }
  $odalar = @(Get-Alan $j 'odalar' @()); if ($odalar.Count -eq 0) { throw 'proje.json: "odalar" bos. Her oda icin no, ad, dikdortgenler [[x1,y1,x2,y2]], zAlt, zUst, ev gerekir.' }
  $no = 0; foreach ($o in $odalar) {
    $no++; if (-not (Get-Alan $o 'no' $null)) { $o | Add-Member no $no -Force }; if (-not (Get-Alan $o 'ad' $null)) { $o | Add-Member ad "Oda $($o.no)" -Force }
    if ($null -eq (Get-Alan $o 'zAlt' $null)) { $o | Add-Member zAlt 0 -Force }; if ($null -eq (Get-Alan $o 'zUst' $null)) { $o | Add-Member zUst 270 -Force }; if ($null -eq (Get-Alan $o 'ev' $null)) { $o | Add-Member ev 0.0 -Force; Write-Warning "oda '$($o.ad)': ev verilmemis, 0 alindi. Pisirme kamera pozlamasiyla ayni ev ile yapilmali." }
    foreach ($d in $o.dikdortgenler) { if (@($d).Count -ne 4 -or $d[2] -le $d[0] -or $d[3] -le $d[1]) { throw "oda '$($o.ad)': dikdortgen [x1,y1,x2,y2] olmali ve x2 > x1, y2 > y1" } }
  }
  if (@($odalar | Group-Object ad | Where-Object { $_.Count -gt 1 }).Count) { throw 'proje.json: oda adlari tekil olmali' }
  $grup = @(Get-Alan $j 'ayriGrup' @()); foreach ($g in $grup) { if (-not $g.ad -or -not $g.desen) { throw 'proje.json: ayriGrup ogesi { "ad": ..., "desen": [...] } olmali' }; if ($g.ad -cnotmatch '^[A-Za-z0-9_]+$') { throw "ayriGrup adi yalniz harf (Turkce harf yok), rakam ve _ olabilir: $($g.ad)" } }
  $ps = Get-Alan $j 'pisirme' ([pscustomobject]@{}); $boyut = @(Get-Alan $j 'kameraBoyut' @(1280, 720))
  $ps2 = [pscustomobject]@{ sayfa = [int](Get-Alan $ps 'sayfa' 2048); sayfaSay = [int](Get-Alan $ps 'sayfaSay' 0); yogunluk = [double](Get-Alan $ps 'yogunluk' 1.0); gecisDeneme = [int](Get-Alan $ps 'gecisDeneme' 8); gecisSon = [int](Get-Alan $ps 'gecisSon' 40); kosu = [int](Get-Alan $ps 'kosu' 2); isciler = @(Get-Alan $ps 'isciler' @('P', 'Q') | ForEach-Object { [string]$_ }) }
  if (512, 1024, 2048, 4096 -notcontains $ps2.sayfa) { throw 'pisirme.sayfa 512, 1024, 2048 ya da 4096 olmali' }
  if ($ps2.sayfaSay -gt 6) { throw 'pisirme.sayfaSay en cok 6 olabilir (goruntuleyici siniri)' }
  $s = Get-TamYol $Kok ([string](Get-Alan $j 'sahne' '')); if (-not $s) { throw 'proje.json: "sahne" (.max yolu) yok' }
  [pscustomobject]@{ Kok = $Kok; Dosya = $dosya; Json = $j; Sahne = $s; Referans = (Get-TamYol $Kok ([string](Get-Alan $j 'referans' ''))); Max = [string](Get-Alan $j 'max' '')
    Atla = @(Get-Alan $j 'atla' @() | ForEach-Object { [string]$_ }); AyriGrup = $grup; Bitki = @(Get-Alan $j 'bitki' @() | ForEach-Object { [string]$_ }); Disari = @(Get-Alan $j 'disari' @() | ForEach-Object { [string]$_ }); Gecilir = @(Get-Alan $j 'gecilir' @() | ForEach-Object { [string]$_ })
    Odalar = $odalar; Kameralar = [string](Get-Alan $j 'kameralar' 'Sunum_*'); En = [int]$boyut[0]; Boy = [int]$boyut[1]; Pisirme = $ps2 }
}

# MAXScript globals read by aktar\sahne_ortak.ms
function Get-SahneDeger($P) { @{ PR_SAHNE = $P.Sahne; PR_ATLA = @($P.Atla); PR_DISARI = @($P.Disari); PR_GRUPAD = @($P.AyriGrup | ForEach-Object { [string]$_.ad }); PR_GRUPDESEN = @($P.AyriGrup | ForEach-Object { , @($_.desen | ForEach-Object { [string]$_ }) }); PR_KAMERA = $P.Kameralar; PR_EN = $P.En; PR_BOY = $P.Boy } }
function Get-Ortam($P) { & (Join-Path (Split-Path $global:SG_MAXIS) 'ortam.ps1') -Max $P.Max -Kok $P.Kok }

# Runs a MAXScript job and returns the lines of the answer; throws when the job or the worker failed. $Deger: hashtable of MAXScript globals.
function Invoke-MaxIsi($P, [string]$K, [string]$Is, [string]$Log, [hashtable]$Deger, [int]$EnCokDk = 60) {
  if (-not (Test-Path $global:SG_MAXIS)) { throw "max_is.ps1 bulunamadi: $($global:SG_MAXIS) (max-otomasyon beceri klasoru corona-web-gezinti klasorunun yaninda olmali)" }
  if (Test-Path -LiteralPath $Log) { [IO.File]::Delete($Log) }
  $cevap = @(& $global:SG_MAXIS -Kok $P.Kok -K $K -Job $Is -Deger $Deger -Sec 240 -Log $Log); $son = (Get-Date).AddMinutes($EnCokDk)
  while ("$($cevap -join "`n")" -match "(?m)^$K suruyor" -and (Get-Date) -lt $son) { Write-Gunluk "isci $K calisiyor: $(@($cevap)[0])"; $cevap = @(& $global:SG_MAXIS -Kok $P.Kok -K $K -Sec 240 -Log $Log) }
  if ("$($cevap -join "`n")" -notmatch "(?m)^$K bitti: OK") { throw "Max isi basarisiz ($([IO.Path]::GetFileName($Is))):`n$($cevap -join "`n")" }
  $cevap
}
# A 3ds Max that disappears without a message has almost always run out of memory: the page file cannot grow when the system drive is full.
function Get-Kaynak { $o = Get-CimInstance Win32_OperatingSystem; [pscustomobject]@{ BellekGB = [Math]::Round($o.FreeVirtualMemory / 1MB, 1); SistemGB = [Math]::Round((Get-PSDrive $env:SystemDrive.Substring(0, 1)).Free / 1GB, 1) } }
function Stop-MaxIsci($P, [string]$K) { $null = & $global:SG_MAXIS -Kok $P.Kok -K $K -Dur }

# Compiles C# 5 sources with the .NET Framework compiler; the name carries a hash of the sources, so an open session that locks the old file does not matter.
function Get-Derleme([string[]]$Kaynak, [string]$Klasor, [string]$Ad, [string[]]$Bas = @(), [switch]$Kitaplik) {
  $csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'; if (-not (Test-Path $csc)) { throw "csc.exe yok: $csc (.NET Framework 4 gerekir)" }
  $null = New-Item -ItemType Directory -Force $Klasor; $sha = [Security.Cryptography.SHA1]::Create()
  $metin = ($Kaynak | Sort-Object | ForEach-Object { [IO.File]::ReadAllText($_) }) -join "`n"; $kod = [BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($metin + ($Bas -join ';')))).Replace('-', '').Substring(0, 10)
  $uz = if ($Kitaplik) { 'dll' } else { 'exe' }; $cikis = "$Klasor\${Ad}_$kod.$uz"
  if (-not (Test-Path -LiteralPath $cikis)) {
    $arg = @('/nologo', "/target:$(if($Kitaplik){'library'}else{'exe'})", '/platform:x64', '/optimize+', '/unsafe', '/warn:0', '/codepage:65001', "/out:$cikis", '/r:System.Web.Extensions.dll', '/r:System.Drawing.dll') + @($Bas | ForEach-Object { "/r:$_" }) + $Kaynak
    $yazi = & $csc $arg; if ($LASTEXITCODE -ne 0) { throw "derleme hatasi:`n$($yazi -join "`n")" }
    if (-not $Kitaplik) { [IO.File]::WriteAllText("$cikis.config", '<?xml version="1.0"?><configuration><runtime><gcAllowVeryLargeObjects enabled="true"/><gcServer enabled="false"/></runtime></configuration>') }
  }
  $cikis
}

# Bake tool (araclar\pisir\*.cs): compiles it, finds oiiotool and the OpenImageDenoise library that Corona installed.
function Get-Pisir($P) {
  $o = Get-Ortam $P; if (-not $o.Oiiotool) { throw 'oiiotool.exe bulunamadi (3ds Max 2024 ve sonrasi ile gelir; proje.json "max" alanina boyle bir surum yazin)' }; $env:SG_OIIO = $o.Oiiotool
  if (-not $env:SG_OIDN) {
    $yer = @("$env:ProgramFiles\Chaos\Corona", "$env:ProgramFiles\Corona", "$env:ProgramFiles\Chaos Group\Corona") | Where-Object { Test-Path $_ }
    $dll = @($yer | ForEach-Object { Get-ChildItem $_ -Recurse -Filter '*OpenImageDenoise*.dll' -ErrorAction SilentlyContinue } | Where-Object { $_.Name -notmatch '_core|_device' } | Sort-Object { if ($_.DirectoryName -match 'Standalone$') { 0 } else { 1 } }, FullName)
    if ($dll.Count) { $env:SG_OIDN = $dll[0].FullName } else { Write-Warning 'Corona OpenImageDenoise kitapligi bulunamadi: gurultu temizlenmez (SG_OIDN degiskeniyle yol verilebilir)' }
  }
  Get-Derleme @(Get-ChildItem "$global:SG_ARAC\pisir\*.cs" | Where-Object { $_.Name -ne 'MaxAg.cs' } | ForEach-Object { $_.FullName }) "$($P.Kok)\max\derleme" 'pisir'
}
# Runs one job of pisir.exe; exit code 3 = finished, but a check failed (returned as $false), 1 = error (throws).
function Invoke-Pisir([string]$Exe, $P, [string[]]$Is) { & $Exe $P.Kok @Is | Out-Host; if ($LASTEXITCODE -eq 3) { return $false }; if ($LASTEXITCODE -ne 0) { throw "pisir.exe $($Is -join ' ') basarisiz; gunluk: $($P.Kok)\veri\atlas\$($Is[0]).log" }; $true }
