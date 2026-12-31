# Hazir uygulamayi gorunmeyen tarayicida acar ve dener. Oda, kamera, dosya adi uygulamadan okunur; sahneye gore degisiklik gerekmez.
#   dene.ps1 -Kok D:\is -Is kamera [-Kam Sunum_01,Sunum_02] -Cikis D:\is\olcum\t1   sahne kameralarinin resmi (adlarin basi yeter; verilmezse "kameralar" deseni)
#   dene.ps1 -Kok D:\is -Is oda                                                    her odanin baslangicindan 4 yon -> tek levha (kameralarin gostermedigi yer icin)
#   dene.ps1 -Kok D:\is -Is serbest -Serbest "ad;x;y;z;yaw;pitch[;ev]"             Max cm; ev bos = otomatik pozlama
#   dene.ps1 -Kok D:\is -Is perf [-N 180]                                          oda oda kare suresi (tam tur), 1920x1080
#   dene.ps1 -Kok D:\is -Is yuru                                                   odadan odaya yururken gercek kare araliklari, kacan kareler
#   dene.ps1 -Kok D:\is -Is arayuz | hareket                                       GECTI / KALDI listeleri      (-Taslak: isik verisi olmadan, yalniz harita ve odalarla)
#   dene.ps1 -Kok D:\is -Is js -Js "__gezinti.durum()" | -JsDosya x.js              kendi denemeniz
#   ortak: -Tarayici edge|chrome  -Kalite dusuk|orta|yuksek  -En 1600 -Boy 900  -Once "js"  -Sure 120  -Uygulama <baska klasor>
# Tarayiciyi max-otomasyon\araclar\cdp.py surer. Cizim gercek ekran kartinda olur: basliktaki "kart" satiri SwiftShader / Basic Render diyorsa sayilar gecersizdir.
param([string]$Kok = $env:SAHNE3D_KOK, [ValidateSet('kamera', 'oda', 'serbest', 'perf', 'yuru', 'arayuz', 'hareket', 'js')][string]$Is = 'kamera', [string[]]$Kam = @(), [string[]]$Serbest = @(), [string]$Cikis = '', [string]$Js = '', [string]$JsDosya = '', [string]$Once = '',
  [string]$Tarayici = 'edge', [string]$Kalite = 'yuksek', [int]$En = 0, [int]$Boy = 0, [int]$Kare = 3, [int]$N = 180, [double]$FovY = 0, [int]$Sure = 120, [switch]$Taslak, [string]$Uygulama = '', [string]$Cdp = '')
$ErrorActionPreference = 'Stop'; $inv = [Globalization.CultureInfo]::InvariantCulture
if (-not $Uygulama) { if (-not $Kok) { throw '-Kok ya da -Uygulama verin' }; $Uygulama = Join-Path $Kok 'uygulama' }; $Uygulama = (Resolve-Path -LiteralPath $Uygulama).ProviderPath
if (-not $Cikis) { $Cikis = Join-Path $(if ($Kok) { $Kok } else { Split-Path $Uygulama -Parent }) "olcum\$Is" }; $null = New-Item -ItemType Directory -Force $Cikis, "$Cikis\gecici"; $Cikis = (Resolve-Path -LiteralPath $Cikis).ProviderPath
$otomasyon = Join-Path (Split-Path (Split-Path (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent) -Parent) -Parent) 'max-otomasyon\araclar'
if (-not $Cdp) { $Cdp = "$otomasyon\cdp.py" }; $o = & "$otomasyon\ortam.ps1"; if (-not $o.Python) { throw '3ds Max ile gelen Python bulunamadi' }
if (-not $En) { $En = $(if ($Is -in 'perf', 'yuru', 'arayuz') { 1920 } elseif ($Is -eq 'oda') { 960 } else { 1600 }) }; if (-not $Boy) { $Boy = [int]($En * 9 / 16) }
$utf = New-Object Text.UTF8Encoding $false; $kayit = "$Cikis\sonuc_$Is.json"; if (Test-Path -LiteralPath $kayit) { Remove-Item -LiteralPath $kayit -Force }

# resim kaydetme denenirken Indirilenler klasorune dosya yazilmasin
$adim = New-Object Collections.ArrayList; $null = $adim.Add(@{ js = 'HTMLAnchorElement.prototype.click=function(){window.__indirilen=this.download};1' }); if ($Once) { $null = $adim.Add(@{ js = $Once; await = $true }) }
function Add-Serbest([string]$tanim) { $p = $tanim -split ';'; $ev = $(if ($p.Count -gt 6 -and $p[6] -ne '') { ",ev:$($p[6])" } else { '' }); $fv = $(if ($FovY) { ",fovY:$($FovY.ToString($inv))" } else { '' })
  $yer = (([double]::Parse($p[1], $inv) / 100), ([double]::Parse($p[3], $inv) / 100), (-[double]::Parse($p[2], $inv) / 100) | ForEach-Object { $_.ToString($inv) }) -join ','
  $null = $adim.Add(@{ js = "__gezinti.serbest({konum:[$yer],yaw:$($p[4]),pitch:$($p[5])$ev$fv},$Kare).then(()=>1)"; await = $true }); $null = $adim.Add(@{ shot = "$Cikis\$($p[0]).png" }) }
$yerler = $null; function Read-Yerler { $ham = [IO.File]::ReadAllText("$Uygulama\veri\yerler.js"); $b64 = [regex]::Match($ham, '_VERI\("yerler","([^"]+)"\)').Groups[1].Value; $gz = New-Object IO.Compression.GZipStream((New-Object IO.MemoryStream(, [Convert]::FromBase64String($b64))), [IO.Compression.CompressionMode]::Decompress); $r = New-Object IO.StreamReader($gz, $utf); $m = $r.ReadToEnd(); $r.Close(); ConvertFrom-Json $m }
$ek = '?arayuz=0&kalite=' + $Kalite; $oku = $null
switch ($Is) {
  'kamera' {
    $yerler = Read-Yerler; $desen = 'Sunum_*'; if ($Kok -and (Test-Path -LiteralPath "$Kok\proje.json")) { $pj = ConvertFrom-Json ([IO.File]::ReadAllText("$Kok\proje.json")); if ($pj.kameralar) { $desen = @($pj.kameralar) } }
    $ad = @($yerler.kameralar | ForEach-Object { $_.ad } | Where-Object { $k = $_; if ($Kam.Count) { @($Kam | Where-Object { $k -like "$_*" }).Count } else { @($desen | Where-Object { $k -like $_ }).Count } }); if (-not $ad.Count) { throw "kamera bulunamadi: $Kam $desen" }
    $null = $adim.Add(@{ js = "__gezinti.kamera('$($ad[0])',2)"; await = $true }); $null = $adim.Add(@{ sleep = 1.4 }); foreach ($k in $ad) { $null = $adim.Add(@{ js = "__gezinti.kamera('$k',$Kare).then(()=>1)"; await = $true }); $null = $adim.Add(@{ shot = "$Cikis\$k.png" }) }
  }
  'serbest' { if (-not $Serbest.Count) { throw '-Serbest "ad;x;y;z;yaw;pitch" verin' }; Add-Serbest $Serbest[0]; $null = $adim.Add(@{ sleep = 1.4 }); foreach ($k in $Serbest) { Add-Serbest $k } }
  'oda' { $yerler = Read-Yerler; if (-not $FovY) { $FovY = 58.7 }; $ilk = $true; foreach ($q in $yerler.odalar) { foreach ($yon in 0, 90, 180, 270) { # uygulamanin koydugu yer: dolu baslangic en yakin bosluga kayar
    $a = @{ js = "(()=>{const o=__gezinti.ic.odalar.find(q=>q.no===$($q.no)),p=__gezinti.ic.harita.enYakinBos(o.x,o.y,8);return __gezinti.serbest({konum:[p[0]/100,1.65,-p[1]/100],yaw:(o.yaw+$yon)%360,pitch:-8,fovY:$($FovY.ToString($inv))},$Kare).then(()=>1)})()"; await = $true }; $null = $adim.Add($a); if ($ilk) { $null = $adim.Add(@{ sleep = 1.4 }); $null = $adim.Add($a); $ilk = $false }; $null = $adim.Add(@{ shot = "$Cikis\oda$($q.no)_$yon.png" }) } } }
  'perf' { $null = $adim.Add(@{ js = "(async()=>{ const G=__gezinti.ic.goruntu,o=[]; G.ic.dinamik(1); await __gezinti.serbest(null); for(let i=0;i<__gezinti.ic.odalar.length;i++){ __gezinti.ic.odayaGit(i,true); await new Promise(r=>setTimeout(r,250)); const r=await __gezinti.olc($N),b=__gezinti.bilgi(); o.push({oda:__gezinti.durum().oda,ortancaMs:r.ortanca,p95Ms:r.p95,enCokMs:r.enCok,gpuMs:b.gpuMs,cagri:b.cagri,binUcgen:Math.round(b.ucgen/1000)}); } return {oda:o,bilgi:__gezinti.bilgi()}; })()"; await = $true; save = $kayit }) }
  'yuru' { $null = $adim.Add(@{ js = [IO.File]::ReadAllText("$PSScriptRoot\yuru_perf.js"); await = $true; save = $kayit }) }
  'arayuz' { $ek = $(if ($Taslak) { '?taslak=1' } else { '' }); $null = $adim.Add(@{ js = [IO.File]::ReadAllText("$PSScriptRoot\arayuz_testi.js"); await = $true; save = $kayit }) }
  'hareket' { $null = $adim.Add(@{ js = [IO.File]::ReadAllText("$PSScriptRoot\hareket_testi.js"); await = $true; save = $kayit }) }
  'js' { $null = $adim.Add(@{ js = $(if ($JsDosya) { [IO.File]::ReadAllText($JsDosya) } else { $Js }); await = $true; save = $kayit }) }
}
if ($Taslak -and $Is -ne 'arayuz') { $ek += '&taslak=1' }
$null = $adim.Add(@{ js = 'JSON.stringify(window.GEZINTI_HATALI?{hata:document.getElementById("giris").innerText}:__gezinti.bilgi())' })
$istek = @{ url = 'file:///' + (($Uygulama -replace '\\', '/') -replace ' ', '%20') + "/Gezinti.html$ek"; w = $En; h = $Boy; dpr = 1; timeout = $Sure; ready = 'window.__gezinti&&__gezinti.hazir||window.GEZINTI_HATALI'; browser = $Tarayici; steps = @($adim.ToArray()); log = "$Cikis\konsol.txt" }
$dosya = "$Cikis\gecici\is.json"; [IO.File]::WriteAllText($dosya, (ConvertTo-Json $istek -Depth 12), $utf)
$eskiT = $env:TEMP; $eskiP = $env:PYTHONIOENCODING; $env:TEMP = "$Cikis\gecici"; $env:TMP = $env:TEMP; $env:PYTHONIOENCODING = 'utf-8' # tarayici profili is diskinde acilsin
try { $yanit = (& $o.Python -I $Cdp $dosya) -join "`n" } finally { $env:TEMP = $eskiT; $env:TMP = $eskiT; $env:PYTHONIOENCODING = $eskiP; Remove-Item -LiteralPath "$Cikis\gecici" -Recurse -Force -ErrorAction SilentlyContinue }
$y = ConvertFrom-Json $yanit; $son = $y.PSObject.Properties | Where-Object { $_.Name -match '^js\d+$' -and "$($_.Value)" -like '{*' } | Select-Object -Last 1; $b = $(if ($son) { ConvertFrom-Json $son.Value } else { $null })
if ($b) { if ($b.hata) { "SAYFA HATASI: $($b.hata)" } else { "kart: $($b.kart)  yukleme $($b.yuklemeMs) ms  doku $($b.dokuMB) MB  hedef $([int]$b.hedefMB) MB" } }; if ($y.hata) { "HATA: $($y.hata)" }
$uyari = @(Get-Content -LiteralPath "$Cikis\konsol.txt" -Encoding UTF8 -ErrorAction SilentlyContinue | Where-Object { $_ -and $_ -notmatch 'X4000|READ-usage' } | Group-Object | Select-Object -First 8); foreach ($g in $uyari) { "konsol $($g.Count)x $($g.Name.Substring(0,[Math]::Min(240,$g.Name.Length)))" }
if (Test-Path -LiteralPath $kayit) { $oku = ConvertFrom-Json ([IO.File]::ReadAllText($kayit)) }
switch ($Is) {
  'perf' { if ($oku) { ($oku.oda | Format-Table -AutoSize | Out-String).Trim(); "sure (ms): $(ConvertTo-Json $oku.bilgi.sure -Compress)" } }
  { $_ -in 'arayuz', 'hareket' } { if ($oku) { foreach ($r in $oku) { "$($r[0])  $($r[1])  $(if ($r[0] -eq 'KALDI' -or $Is -eq 'hareket') { ConvertTo-Json $r[2] -Compress })" }; "TOPLAM: $(@($oku | Where-Object { $_[0] -eq 'GECTI' }).Count) gecti, $(@($oku | Where-Object { $_[0] -ne 'GECTI' }).Count) kaldi" } }
  { $_ -in 'yuru', 'js' } { if ($oku -ne $null) { ConvertTo-Json $oku -Depth 6 } }
  'oda' {
    Add-Type -AssemblyName System.Drawing; $od = @($yerler.odalar); $g = 480; $h = 270; $l = New-Object Drawing.Bitmap ($g * 4), ($h * $od.Count); $gr = [Drawing.Graphics]::FromImage($l); $gr.InterpolationMode = 'HighQualityBicubic'
    for ($i = 0; $i -lt $od.Count; $i++) { $j = 0; foreach ($yon in 0, 90, 180, 270) { $f = "$Cikis\oda$($od[$i].no)_$yon.png"; if (Test-Path -LiteralPath $f) { $im = [Drawing.Image]::FromFile($f); $gr.DrawImage($im, $g * $j, $h * $i, $g, $h); $im.Dispose() }; $j++ } }; $gr.Dispose(); $l.Save("$Cikis\levha.png"); $l.Dispose(); "levha: $Cikis\levha.png"
  }
  default { "resimler: $Cikis" }
}
