# Stage 4: baked pictures -> light data of the walkthrough in <Kok>\isik, light direction map, checks.   No 3ds Max needed.
#   powershell -ExecutionPolicy Bypass -File isle.ps1 -Kok D:\is [-Eksik] [-YalnizDenetim]
# -Eksik: sets that are not baked yet are filled with grey (only to try the later stages). -YalnizDenetim: run the checks again without touching isik\.
# Pictures: olcum\pisirme\ (sayfa_*.png pages, ham_*.png raw bakes, yon_*.png directions, kiyas\*.png: Corona | ours | ratio, red = ours too bright | reason why a pixel is left out).
param([string]$Kok = '', [switch]$Eksik, [switch]$YalnizDenetim)
. "$PSScriptRoot\..\ortak.ps1"
$P = Get-Proje $Kok; $w = $P.Kok; $exe = Get-Pisir $P; $sonuc = [ordered]@{}; $s0 = Get-Date
if (-not $YalnizDenetim) {
  Write-Gunluk 'pisen resimler yerlesimle karsilastiriliyor'; $kap = Invoke-Pisir $exe $P @('kapsama'); if (-not $kap -and -not $Eksik) { throw 'pisen resimler eksik ya da yerlesimle ortusmuyor (yukaridaki satirlar, olcum\pisirme\ham_*.png)' }
  Write-Gunluk 'isik sayfalari hazirlaniyor'; $arg = @('isle'); if ($Eksik) { $arg += 'eksik' }; $null = Invoke-Pisir $exe $P $arg
  Write-Gunluk 'isik yonu hesaplaniyor'; $null = Invoke-Pisir $exe $P @('yon')
}
Write-Gunluk 'denetimler'
$sonuc['butunluk'] = Invoke-Pisir $exe $P @('sonkontrol'); $sonuc['karanlik nokta'] = Invoke-Pisir $exe $P @('siyahtara')
if (@(Get-ChildItem "$w\ref" -Filter 'dif_*.exr' -ErrorAction SilentlyContinue).Count) {
  $null = Invoke-Pisir $exe $P @('kiyas'); Write-Host ''; Write-Host 'albedo*E*V / Corona yayilim gecisi (1 = ayni):'
  foreach ($l in [IO.File]::ReadAllLines("$w\olcum\pisirme\kiyas.txt")) { # camera|median|mean EV error|percent compared|camera ev|room ev
    $b = $l -split '\|'; $o = [double]::Parse($b[1], $SG_IC); $h = [double]::Parse($b[2], $SG_IC); $ayni = $b[4] -eq $b[5]; $pay = if ($ayni) { 0.06 } else { 0.15 }; $iyi = [Math]::Abs($o - 1) -le $pay -and $h -lt 0.35
    Write-Host ("  {0,-14} ortanca {1:0.000}  ort. fark {2:0.000} EV  piksel %{3}  {4}{5}" -f $b[0], $o, $h, $b[3], $(if ($iyi) { 'iyi' } else { 'BAKIN: olcum\pisirme\kiyas\' + $b[0] + '.png' }), $(if ($ayni) { '' } else { "  (kamera ev $($b[4]), oda ev $($b[5]): bu fark dogal)" })); $sonuc["kiyas $($b[0])"] = $iyi }
} else { Write-Warning 'ref\ icinde dogrusal referans yok: araclar\ton\referans.ps1 calistirilirsa pisirme Corona ile karsilastirilir' }
$kotu = @($sonuc.Keys | Where-Object { -not $sonuc[$_] })
Write-Gunluk ("{0}  ({1:0} sn)" -f $(if ($Eksik -and -not $kap) { 'BITTI, YALNIZ DENEME: pisirilmemis kumeler gri dolduruldu, bu isik teslim edilmez' } elseif ($kotu.Count) { "BITTI, bakilacaklar: $($kotu -join ', ')" } else { 'BITTI: butun denetimler gecti. isik\ goruntuleyici paketine hazir' }), ((Get-Date) - $s0).TotalSeconds)
