# Islemcinin derin uykusunu (C2) Windows guc planindan kapatir ya da geri acar. Yeniden baslatma gerekmez.
# Kapat: powershell -NoProfile -ExecutionPolicy Bypass -File derin_uyku.ps1 -Kapat
# Geri ac: ayni komut, -Ac    Yalniz olc: parametresiz
# Yontem: uykuya gecis esikleri 100 yapilir (eski degerler 60 / 40). IDLESTATEMAX=1 bu bilgisayarda ETKISIZ (olculdu 2026-12-24).
# Yalniz etkin guc planina yazar; plan degisirse yeniden calistirin.
param([switch]$Kapat, [switch]$Ac)
$yuk = '7b224883-b3cc-4d79-819f-8374152cbe7c'; $in = '4b92d758-5a24-4851-a470-815d78aee119'
function Set-Esik($y, $i) {
  foreach ($c in @(@($yuk, $y), @($in, $i))) {
    powercfg /setacvalueindex SCHEME_CURRENT SUB_PROCESSOR $c[0] $c[1]
    if ($LASTEXITCODE) { "HATA: ayar yazilamadi ($($c[0]))"; exit 1 }
  }
  powercfg /setactive SCHEME_CURRENT; if ($LASTEXITCODE) { 'HATA: plan etkinlestirilemedi'; exit 1 }
  Start-Sleep 3
}
if ($Kapat -and $Ac) { 'Yalniz birini secin'; exit 1 }
if ($Kapat) { Set-Esik 100 100 } elseif ($Ac) { Set-Esik 60 40 }
foreach ($g in $yuk, $in) { powercfg /qh SCHEME_CURRENT SUB_PROCESSOR $g | Select-String 'Current AC' | ForEach-Object { $_.Line.Trim() } }
& "$PSScriptRoot\cokme_bak.ps1" -Gun 1 | Select-Object -Last 4
