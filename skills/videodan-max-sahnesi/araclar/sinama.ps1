# Self test and worked example: draws a two-room flat of known size (Salon, Mutfak), picks its corners with 1.5 px noise, solves it from bad start values and compares with the truth.
#   & sinama.ps1 -Kok D:\is\sinama            run it once on a new computer (under a minute, no 3ds Max needed); last line: SINAMA TAMAM or SINAMA HATALI
# Afterwards the folder is a complete small project: video.json, kareler, olcum\salon.txt (how an input file looks). ornek\ holds the 3ds Max scene that belongs to it.
param([Parameter(Mandatory = $true)][string]$Kok, [double]$Gurultu = 1.5, [int]$Tohum = 7)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\ortak.ps1"
$Kok = Get-Kok $Kok; $en = 540; $boy = 960; $odak = 900.0; $script:kotu = 0
if ([IO.File]::Exists("$Kok\video.json") -and (Read-Video $Kok).video -ne 'sinama') { throw "bu klasorde baska bir is var: $Kok" }
$null = New-Item -ItemType Directory -Force "$Kok\kareler", "$Kok\olcum", "$Kok\render\sahte"
function Test-Sonuc([bool]$Tamam, [string]$Yazi) { if (-not $Tamam) { $script:kotu++ }; "$(if ($Tamam) { 'tamam' } else { 'HATA ' })  $Yazi" }

# --- the truth: name x1 x2 y1 y2 z1 z2 r g b checker(cm)
$oda = New-Object Sahne3D.SinamaOda
$kutular = @'
zemin -12 512 -12 712 -10 0 150 110 80 50
tavan -12 512 -12 712 270 282 235 235 230 0
duvar_dogu 500 512 -12 712 0 270 225 224 220 0
duvar_guney -12 500 -12 0 0 270 228 226 220 0
duvar_bati_1 -12 0 0 120 0 270 222 222 218 0
duvar_bati_2 -12 0 260 412 0 270 222 222 218 0
duvar_bati_3 -12 0 120 260 0 90 222 222 218 0
duvar_bati_4 -12 0 120 260 220 270 222 222 218 0
pencere -14 -10 120 260 90 220 190 220 255 0
duvar_kuzey_1 0 320 400 412 0 270 226 224 219 0
duvar_kuzey_2 410 500 400 412 0 270 226 224 219 0
duvar_kuzey_3 320 410 400 412 205 270 226 224 219 0
mutfak_bati 188 200 412 712 0 270 224 224 222 0
mutfak_kuzey 200 500 700 712 0 270 224 224 222 0
kolon 440 500 150 200 0 270 236 180 40 0
masa_tabla 60 200 250 320 71 75 110 70 45 0
masa_ayak_1 62 67 252 257 0 71 60 60 62 0
masa_ayak_2 193 198 252 257 0 71 60 60 62 0
masa_ayak_3 62 67 313 318 0 71 60 60 62 0
masa_ayak_4 193 198 313 318 0 71 60 60 62 0
tezgah 200 500 640 700 0 90 90 120 140 0
'@ -split "`r?`n"
foreach ($satir in $kutular) { $a = $satir.Split(' '); $oda.Ekle($a[0], $a[1], $a[2], $a[3], $a[4], $a[5], $a[6], $a[7], $a[8], $a[9], $a[10]) }
$pozlar = [ordered]@{ '0010' = @(420, 60, 160, -45, -15, 1.5); '0025' = @(300, 60, 155, 6, -8, -1); '0040' = @(110, 70, 165, 28, -12, 2); '0055' = @(366, 180, 158, 1, -10, 0.5); '0070' = @(60, 60, 150, 63, -6, -2); '0085' = @(380, 340, 162, -118, -16, 1); '0100' = @(400, 590, 155, 190, -8, 0); '0110' = @(320, 440, 160, 48, -12, -1); '0120' = @(480, 625, 160, -143, -10, 1.5); '0130' = @(80, 250, 156, 110, -5, 0.5) }
$dogru = [ordered]@{ xDogu = 500; yKuzey = 400; zTavan = 270; kapiX1 = 320; kapiX2 = 410; kapiZ = 205; duvarK = 412; mutfakX = 200; mutfakY = 700; tezY = 640; tezZ = 90; masaX = 60; masaY = 250; masaZ = 75; kolX = 440; kolY1 = 150; kolY2 = 200; penY1 = 120; penY2 = 260; penZ1 = 90; penZ2 = 220 }
# start values as a person would guess them from the frames; the table (75 high, 140 x 70) and the 90 cm door are the known products that fix the scale
$tahmin = [ordered]@{ xDogu = '460 60'; yKuzey = '430 60'; zTavan = '255 25'; kapiX1 = '345 60'; kapiX2 = '425 60'; kapiZ = '200 15'; duvarK = '415 40'; mutfakX = '170 60'; mutfakY = '650 80'; tezY = '600 80'; tezZ = '86 6'; masaX = '80 60'; masaY = '235 60'; masaZ = '75 1.5'; kolX = '430 60'; kolY1 = '135 60'; kolY2 = '215 60'; penY1 = '135 60'; penY2 = '245 60'; penZ1 = '95 30'; penZ2 = '210 30' }
$noktalar = @('0 0 0', 'xDogu 0 0', 'xDogu 0 zTavan', '0 0 zTavan', '0 yKuzey 0', '0 yKuzey zTavan', 'xDogu yKuzey 0', 'xDogu yKuzey zTavan', 'kapiX1 yKuzey 0', 'kapiX2 yKuzey 0', 'kapiX1 yKuzey kapiZ', 'kapiX2 yKuzey kapiZ', 'kapiX1 duvarK 0', 'kapiX2 duvarK 0', 'kapiX1 duvarK kapiZ', 'kapiX2 duvarK kapiZ', 'mutfakX mutfakY zTavan', 'xDogu mutfakY zTavan', 'mutfakX duvarK 0', 'mutfakX duvarK zTavan', 'mutfakX tezY tezZ', 'xDogu tezY tezZ', 'xDogu mutfakY tezZ', 'xDogu tezY 0', 'mutfakX tezY 0', 'masaX masaY masaZ', 'masaX+140 masaY masaZ', 'masaX masaY+70 masaZ', 'masaX+140 masaY+70 masaZ', 'kolX kolY1 0', 'kolX kolY2 0', 'kolX kolY1 zTavan', 'kolX kolY2 zTavan', 'xDogu kolY1 zTavan', 'xDogu kolY2 0', 'xDogu kolY2 zTavan', '0 penY1 penZ1', '0 penY2 penZ1', '0 penY1 penZ2', '0 penY2 penZ2')
$kenarlar = @('0 0 0 0 yKuzey 0', '0 0 zTavan 0 yKuzey zTavan', '0 yKuzey 0 xDogu yKuzey 0', '0 yKuzey zTavan xDogu yKuzey zTavan', 'xDogu 0 0 xDogu yKuzey 0', 'xDogu 0 zTavan xDogu yKuzey zTavan', '0 0 zTavan xDogu 0 zTavan', '0 yKuzey 0 0 yKuzey zTavan', 'xDogu 0 0 xDogu 0 zTavan', 'xDogu yKuzey 0 xDogu yKuzey zTavan', 'kapiX1 yKuzey 0 kapiX1 yKuzey kapiZ', 'kapiX2 yKuzey 0 kapiX2 yKuzey kapiZ', 'kapiX1 yKuzey kapiZ kapiX2 yKuzey kapiZ', 'kapiX1 duvarK 0 kapiX1 duvarK kapiZ', 'mutfakX tezY tezZ xDogu tezY tezZ', 'mutfakX mutfakY zTavan xDogu mutfakY zTavan', 'mutfakX mutfakY tezZ xDogu mutfakY tezZ', 'xDogu duvarK zTavan xDogu mutfakY zTavan', 'mutfakX duvarK zTavan mutfakX mutfakY zTavan', 'xDogu mutfakY tezZ xDogu mutfakY zTavan', 'mutfakX tezY 0 xDogu tezY 0', 'kolX kolY1 0 kolX kolY1 zTavan', 'kolX kolY2 0 kolX kolY2 zTavan', '0 penY1 penZ1 0 penY2 penZ1', '0 penY1 penZ2 0 penY2 penZ2', '0 penY1 penZ1 0 penY1 penZ2', '0 penY2 penZ1 0 penY2 penZ2')
function Get-Dogru([string]$Yazi) { $sayi = 0.0; if ([double]::TryParse($Yazi, [Globalization.NumberStyles]::Float, [Globalization.CultureInfo]::InvariantCulture, [ref]$sayi)) { return $sayi }; $q = $Yazi.Split('+'); [double]$dogru[$q[0]] + $(if ($q.Count -gt 1) { [double]$q[1] } else { 0 }) }
$kamlar = @{}; foreach ($no in $pozlar.Keys) { $kamlar[$no] = New-Object Sahne3D.Kam -ArgumentList $no, ([double[]]$pozlar[$no]), $odak, ($en / 2.0), ($boy / 2.0); $oda.Ciz($kamlar[$no], $en, $boy, "$Kok\kareler\f_$no.jpg") }

# --- picks: visible corners, noise, whole pixels; start poses 90 cm off and all looking north
$rast = New-Object Random $Tohum; function Get-Gauss { [Math]::Sqrt(-2 * [Math]::Log(1 - $rast.NextDouble())) * [Math]::Cos(2 * [Math]::PI * $rast.NextDouble()) }
$metin = @('# worked example written by sinama.ps1; truth: xDogu 500, yKuzey 400, zTavan 270, focal length 900 px'); foreach ($ad in $tahmin.Keys) { $metin += "par $ad $($tahmin[$ad])" }; $metin += 'd 90 1 kapiX1 yKuzey 0 kapiX2 yKuzey 0   # standard door leaf: a product size as scale anchor'; $metin += 'd 500 0.5 0 0 0 xDogu 0 0            # one long wall measured with a tape: the best scale anchor there is (delete this line to see the difference)'; $toplam = 0; $cizgiSay = 0; $ilkSatir = ''
foreach ($no in $pozlar.Keys) {
  $p = $pozlar[$no]; $metin += "cam $no $([int]($p[0] + 70 * [Math]::Sign($rast.NextDouble() - 0.5))) $([int]($p[1] + 60 * [Math]::Sign($rast.NextDouble() - 0.5))) 150 0 0 0"
  foreach ($nk in $noktalar) {
    $a = $nk.Split(' '); $x = Get-Dogru $a[0]; $y = Get-Dogru $a[1]; $z = Get-Dogru $a[2]; $q = $kamlar[$no].Piksel($x, $y, $z)
    if ($q[2] -lt 20 -or $q[0] -lt 3 -or $q[1] -lt 3 -or $q[0] -gt $en - 3 -or $q[1] -gt $boy - 3) { continue }; if (-not $oda.Gorunur($kamlar[$no], $x, $y, $z)) { continue }
    $satir = "p $no $([int][Math]::Round($q[0] + $Gurultu * (Get-Gauss))) $([int][Math]::Round($q[1] + $Gurultu * (Get-Gauss))) $nk"; $metin += $satir; $toplam++; if (-not $ilkSatir -and $nk -eq 'masaX+140 masaY masaZ') { $ilkSatir = $satir }
  }
  foreach ($kn in $kenarlar) {   # edge seen without its corner: the two outermost visible points become 'l' lines
    $s = @($kn.Split(' ') | ForEach-Object { Get-Dogru $_ }); $gorunen = @(for ($t = 0.04; $t -lt 0.97; $t += 0.02) { $x = $s[0] + $t * ($s[3] - $s[0]); $y = $s[1] + $t * ($s[4] - $s[1]); $z = $s[2] + $t * ($s[5] - $s[2]); $q = $kamlar[$no].Piksel($x, $y, $z); if ($q[2] -gt 20 -and $q[0] -gt 5 -and $q[1] -gt 5 -and $q[0] -lt $en - 5 -and $q[1] -lt $boy - 5 -and $oda.Gorunur($kamlar[$no], $x, $y, $z)) { , $q } })
    if ($gorunen.Count -lt 6) { continue }; foreach ($q in $gorunen[0], $gorunen[-1]) { $metin += "l $no $([int][Math]::Round($q[0] + $Gurultu * (Get-Gauss))) $([int][Math]::Round($q[1] + $Gurultu * (Get-Gauss))) $kn"; $cizgiSay++ }
  }
}
[IO.File]::WriteAllText("$Kok\olcum\salon.txt", ($metin -join "`n") + "`n")
$veri = [pscustomobject][ordered]@{ video = 'sinama'; kareler = 'kareler'; genislik = $en; yukseklik = $boy; fps = 0; sure = 0; cx = $en / 2.0; cy = $boy / 2.0; f = 820.0; kameralar = (New-Object PSObject); olculer = (New-Object PSObject) }; [IO.File]::WriteAllText("$Kok\video.json", (ConvertTo-Json $veri -Depth 8))

# --- solve and compare
"--- demet.ps1: $($pozlar.Count) kare, $toplam kose + $cizgiSay kenar noktasi, odak 820 px'den baslar (dogrusu $odak)"; & "$PSScriptRoot\demet.ps1" -Kok $Kok -Girdi 'olcum\salon.txt' -SF 80 -Tara -Yaz; $veri = Read-Video $Kok
$enKotu = 0.0; $enKotuAd = ''; $sigmaDisi = 0; foreach ($ad in $dogru.Keys) { $olcu = $veri.olculer.$ad; $fark = [Math]::Abs($olcu.deger - $dogru[$ad]); if ($fark -gt $enKotu) { $enKotu = $fark; $enKotuAd = $ad }; if ($fark -gt 3 * $olcu.hata + 0.3) { $sigmaDisi++ } }
$kamFark = 0.0; $aciFark = 0.0   # 0.0, not 0: [Math]::Max(0, 0.7) is 1 in PowerShell
foreach ($no in $pozlar.Keys) { $p = $veri.kameralar.$no.poz; $q = $pozlar[$no]; $kamFark = [Math]::Max($kamFark, [Math]::Sqrt([Math]::Pow($p[0] - $q[0], 2) + [Math]::Pow($p[1] - $q[1], 2) + [Math]::Pow($p[2] - $q[2], 2))); for ($i = 3; $i -lt 6; $i++) { $fark = [Math]::Abs($p[$i] - $q[$i]) % 360; if ($fark -gt 180) { $fark = 360 - $fark }; $aciFark = [Math]::Max($aciFark, $fark) } }
Test-Sonuc ($enKotu -lt 10) "$($dogru.Count) olcu, en buyuk hata $(Format-Say $enKotu) cm ($enKotuAd)"
Test-Sonuc ($sigmaDisi -le 1) "$sigmaDisi olcu kendi belirsizliginin 3 katindan fazla sapti"
Test-Sonuc ($kamFark -lt 10 -and $aciFark -lt 1.5) "kameralar: en buyuk yer hatasi $(Format-Say $kamFark) cm, aci hatasi $(Format-Say $aciFark '0.00') derece"
Test-Sonuc ([Math]::Abs($veri.f / $odak - 1) -lt 0.015) "odak $(Format-Say $veri.f) px (dogrusu $odak)"

# --- one wrong pick must be named and must not bend the room
$a = $ilkSatir.Split(' '); $bozuk = "p $($a[1]) $([int]$a[2] + 45) $([int]$a[3] - 20) $($a[4..6] -join ' ')"; [IO.File]::WriteAllText("$Kok\olcum\bozuk.txt", [IO.File]::ReadAllText("$Kok\olcum\salon.txt").Replace("$ilkSatir`n", "$bozuk`n"))
$cikti = (& "$PSScriptRoot\demet.ps1" -Kok $Kok -Girdi 'olcum\bozuk.txt' -SF 80 -Tara) -join "`n"; $artik = [regex]::Match($cikti, 'artik\s+([\d.]+) \([^)]*\)\s+(.+)'); $genis = [regex]::Match($cikti, 'par xDogu\s+([\d.]+)')
Test-Sonuc ($artik.Groups[2].Value.Trim() -eq $bozuk -and [Math]::Abs((ConvertTo-Say $genis.Groups[1].Value) - 500) -lt 2) "yanlis isaretlenen nokta listenin basinda ($($artik.Groups[1].Value) px), xDogu $($genis.Groups[1].Value)"

# --- the other tools
$u1 = $kamlar['0010'].Piksel(60, 250, 75); $u2 = $kamlar['0085'].Piksel(60, 250, 75); $yazi = & "$PSScriptRoot\izdus.ps1" -Kok $Kok -Ucgen "0010 $(Format-Say $u1[0]) $(Format-Say $u1[1]) 0085 $(Format-Say $u2[0]) $(Format-Say $u2[1])"; $m = [regex]::Match($yazi, '\[([-\d.]+), ([-\d.]+), ([-\d.]+)\]\s+aralik ([\d.]+)')
Test-Sonuc ([Math]::Abs((ConvertTo-Say $m.Groups[1].Value) - 60) -lt 4 -and [Math]::Abs((ConvertTo-Say $m.Groups[2].Value) - 250) -lt 4 -and (ConvertTo-Say $m.Groups[4].Value) -lt 4) "izdus.ps1 -Ucgen, masa kosesi (dogrusu 60, 250, 75): $yazi"
$null = & "$PSScriptRoot\ustten.ps1" -Kok $Kok -K 0010, 0025 -Alan '210 310 210 390' -Olcek 2 -Izgara 0 -Out 'olcum\zemin.png'; $karo = [Sahne3D.SinamaOda]::KaroSay("$Kok\olcum\zemin.png", 210, 390, 2, 50, 131)
Test-Sonuc ($karo[0] -ge 0.97 * $karo[1]) "ustten.ps1: 50 cm karolarin $($karo[0]) / $($karo[1]) noktasi dogru yerde"
[Sahne3D.SinamaOda]::Karart("$Kok\kareler\f_0025.jpg", 0.5, "$Kok\render\sahte\Video_0025.png"); $yazi = & "$PSScriptRoot\olcum.ps1" -Kok $Kok -Cizim 'render\sahte'; $ev = ConvertTo-Say ([regex]::Match($yazi, 'EV\s+([-\d.]+)').Groups[1].Value)
Test-Sonuc ([Math]::Abs($ev - 1) -lt 0.05) "olcum.ps1: isigi yariya indirilmis kare icin EV $ev (dogrusu 1)"
[Sahne3D.SinamaOda]::Salla("$Kok\kareler\f_0040.jpg", 12, "$Kok\olcum\bulanik.jpg"); $net = [Sahne3D.Olc]::Keskin("$Kok\kareler\f_0040.jpg"); $bulanik = [Sahne3D.Olc]::Keskin("$Kok\olcum\bulanik.jpg")
Test-Sonuc ($net -gt 1.15 * $bulanik) "keskinlik: net kare $(Format-Say $net '0.00'), hareketli kare $(Format-Say $bulanik '0.00')"
$k0 = $kamlar['0010']; $kose = (@(320, 400, 205), @(410, 400, 205), @(410, 400, 90), @(320, 400, 90) | ForEach-Object { $q = $kamlar['0025'].Piksel($_[0], $_[1], $_[2]); "$(Format-Say $q[0]),$(Format-Say $q[1])" }) -join ' '; $yazi = & "$PSScriptRoot\duzle.ps1" -Kok $Kok -Kare 0025 -Kose $kose -Boyut 180, 230 -Out 'olcum\duz.png'
$null = & "$PSScriptRoot\ustbin.ps1" -Kok $Kok -K 0010, 0025, 0100 -C 'kutu masa masaX masaX+140 masaY masaY+70 71 masaZ', 'kapi kapiX1 yKuzey 0 kapiX1 yKuzey kapiZ kapiX2 yKuzey kapiZ kapiX2 yKuzey 0', 'tavan 0 yKuzey zTavan xDogu yKuzey zTavan', 'kose 0 0 0' -Out 'olcum\ustbin.png'
$null = & "$PSScriptRoot\cetvel.ps1" -Kok $Kok -L '0025|200|190|120|120', '0010|0|480|200|200|1.6' -Out 'olcum\cetvel.png'
Test-Sonuc ([IO.File]::Exists("$Kok\olcum\ustbin.png") -and [IO.File]::Exists("$Kok\olcum\cetvel.png") -and [IO.File]::Exists("$Kok\olcum\duz.png")) 'bakilacak resimler: olcum\ustbin.png (cizgiler kenarlarin ustunde olmali), olcum\cetvel.png, olcum\duz.png (kapi dik ve dikdortgen)'
if ($script:kotu) { "SINAMA HATALI: $script:kotu madde" } else { 'SINAMA TAMAM' }
