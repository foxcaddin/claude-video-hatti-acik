# Cokme denetimi: yalniz okur, ayar degistirmez.
# Kullanim: powershell -NoProfile -ExecutionPolicy Bypass -File cokme_bak.ps1 [-Gun 7]
# Neden var: 2026-12-24'te cokmeler BIOS'un DERLEME tarihine bakilip BIOS'a baglandi, yanlisti.
# BIOS'un kurulum gunu burada olay 1801'den okunur; tahmin edilmez.
param([int]$Gun = 7)
$ErrorActionPreference = 'SilentlyContinue'
$beri = (Get-Date).AddDays(-$Gun)
function Veri($o) { $h = @{}; ([xml]$o.ToXml()).Event.EventData.Data | ForEach-Object { $h[$_.Name] = $_.'#text' }; $h }
'--- BIOS surumu hangi gun degisti'
$on = ''
Get-WinEvent -FilterHashtable @{LogName='System';ProviderName='Microsoft-Windows-TPM-WMI';Id=1801} | Sort-Object TimeCreated | ForEach-Object {
  $v = [regex]::Match($_.Message, 'FirmwareVersion:([^;]+)').Groups[1].Value
  if ($v -and $v -ne $on) { "$($_.TimeCreated.ToString('yyyy-MM-dd HH:mm'))  $v"; $on = $v }
}
"--- Son $Gun gundeki cokmeler"
$hata = @(Get-WinEvent -FilterHashtable @{LogName='System';ProviderName='Microsoft-Windows-WHEA-Logger';Id=18;StartTime=$beri})
$cok = @(Get-WinEvent -FilterHashtable @{LogName='System';ProviderName='Microsoft-Windows-Kernel-Power';Id=41;StartTime=$beri} | Sort-Object TimeCreated)
foreach ($c in $cok) {
  $iz = foreach ($w in $hata) {
    if ([math]::Abs(($w.TimeCreated - $c.TimeCreated).TotalSeconds) -lt 120) {
      $h = Veri $w; $cek = [math]::Floor([int]$h.ApicId / 2)
      if ($h.MCABank -eq '27') { 'guc/kesme birimi (bank 27)' }
      elseif ($h.MciAddr -like '*2f67') { "cekirdek $cek, derin uyku komutu" }
      elseif ($h.MCABank -eq '5') { "cekirdek $cek, takilma" }
      else { "bank $($h.MCABank), cekirdek $cek" }
    }
  }
  $kod = (Veri $c).BugcheckCode
  "$($c.TimeCreated.ToString('yyyy-MM-dd HH:mm'))  " + $(if ($iz) { $iz -join ' + ' } elseif ($kod -ne '0') { "mavi ekran, kod $kod" } else { 'IZ YOK (guc kesintisi ya da donma dislanamaz)' })
}
"toplam $($cok.Count)"
$son = Get-WinEvent -FilterHashtable @{LogName='System';ProviderName='Microsoft-Windows-Kernel-Power';Id=41} -MaxEvents 1
if ($son) { "son cokmeden beri {0:n1} saat" -f ((Get-Date) - $son.TimeCreated).TotalHours }
'--- Suan'
$b = powercfg /qh SCHEME_CURRENT SUB_PROCESSOR PERFBOOSTMODE | Select-String 'AC Power Setting Index: (0x[0-9a-f]+)'
"turbo ayari: $($b.Matches[0].Groups[1].Value) (0x00000000 = kapali)"
# Sayac adi Turkce Windows'ta farkli oldugu icin Get-Counter bos doner; Ingilizce adla PDH'den okunur.
Add-Type -TypeDefinition @'
using System; using System.Runtime.InteropServices; using System.Threading;
public static class CokmeSayac {
  [DllImport("pdh.dll", CharSet = CharSet.Unicode)] static extern uint PdhOpenQueryW(string k, IntPtr u, out IntPtr q);
  [DllImport("pdh.dll", CharSet = CharSet.Unicode)] static extern uint PdhAddEnglishCounterW(IntPtr q, string y, IntPtr u, out IntPtr c);
  [DllImport("pdh.dll")] static extern uint PdhCollectQueryData(IntPtr q);
  [DllImport("pdh.dll")] static extern uint PdhGetFormattedCounterValue(IntPtr c, uint b, out uint t, out Deger d);
  [DllImport("pdh.dll")] static extern uint PdhCloseQuery(IntPtr q);
  [StructLayout(LayoutKind.Explicit)] public struct Deger { [FieldOffset(0)] public uint Durum; [FieldOffset(8)] public double Sayi; }
  public static double Oku(string yol, int ms) {
    IntPtr q, c; uint t; Deger d;
    if (PdhOpenQueryW(null, IntPtr.Zero, out q) != 0) return -1;
    try {
      if (PdhAddEnglishCounterW(q, yol, IntPtr.Zero, out c) != 0) return -1;
      if (PdhCollectQueryData(q) != 0) return -1;
      Thread.Sleep(ms);
      if (PdhCollectQueryData(q) != 0) return -1;
      if (PdhGetFormattedCounterValue(c, 0x200, out t, out d) != 0 || d.Durum > 1) return -1;
      return d.Sayi;
    } finally { PdhCloseQuery(q); }
  }
}
'@
$c2 = [CokmeSayac]::Oku('\Processor Information(_Total)\C2 Transitions/sec', 3000)
if ($c2 -ge 0) { "derin uykuya gecis: {0:n0}/sn (0 ise derin uyku kapali)" -f $c2 } else { 'derin uyku sayaci okunamadi' }
