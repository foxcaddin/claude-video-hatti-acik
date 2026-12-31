# Islemci sicakligi, islemci gucu ve fan devirlerini okur. Ayar degistirmez, fanlara dokunmaz.
# Kullanim: powershell -NoProfile -ExecutionPolicy Bypass -File sicaklik.ps1 [-Saniye 10]
# Gerekenler: %LOCALAPPDATA%\Programs\LibreHardwareMonitor (0.9.6) ve PawnIO surucusu (2.2.0). Yonetici izni ister.
param([int]$Saniye = 10, [string]$Cikti)
$ErrorActionPreference = 'Stop'
if (-not $Cikti) {
  $c = Join-Path $env:TEMP "sicaklik_$PID.txt"
  Start-Process powershell -Verb RunAs -WindowStyle Hidden -Wait -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File',"`"$PSCommandPath`"",'-Saniye',$Saniye,'-Cikti',"`"$c`""
  if (Test-Path $c) { Get-Content $c -Encoding UTF8; Remove-Item $c } else { 'HATA: cikti yok (izin verilmemis olabilir)'; exit 1 }
  exit
}
try {
  $k = "$env:LOCALAPPDATA\Programs\LibreHardwareMonitor"
  Add-Type -TypeDefinition @'
using System; using System.IO; using System.Reflection;
public static class LhmBul { public static void Kur(string k) { AppDomain.CurrentDomain.AssemblyResolve += (s, e) => {
  string y = Path.Combine(k, new AssemblyName(e.Name).Name + ".dll"); return File.Exists(y) ? Assembly.LoadFrom(y) : null; }; } }
'@
  [LhmBul]::Kur($k)
  Add-Type -Path "$k\LibreHardwareMonitorLib.dll"
  $pc = New-Object LibreHardwareMonitor.Hardware.Computer
  $pc.IsCpuEnabled = $true; $pc.IsMotherboardEnabled = $true
  $pc.Open()
  $o = [ordered]@{}
  for ($i = 0; $i -lt [math]::Max(2, $Saniye); $i++) {
    foreach ($h in $pc.Hardware) {
      $h.Update(); foreach ($a in $h.SubHardware) { $a.Update() }
      foreach ($s in @($h.Sensors) + @($h.SubHardware | ForEach-Object { $_.Sensors })) {
        if ("$($s.SensorType)" -in 'Temperature','Fan','Power' -and $null -ne $s.Value -and $s.Name -notlike 'Core #*(SMU)') {
          $ad = "$($s.SensorType) | $($s.Hardware.Name) | $($s.Name)"
          if (-not $o.Contains($ad)) { $o[$ad] = New-Object System.Collections.Generic.List[double] }
          $o[$ad].Add([double]$s.Value)
        }
      }
    }
    Start-Sleep 1
  }
  $pc.Close()
  $r = foreach ($e in $o.GetEnumerator()) { $m = $e.Value | Measure-Object -Average -Minimum -Maximum; "{0}: son {1:n1} | en az {2:n1} | en cok {3:n1}" -f $e.Key, $e.Value[$e.Value.Count - 1], $m.Minimum, $m.Maximum }
  if (-not $r) { $r = 'algilayici okunamadi' }
} catch { $r = "HATA: $($_.Exception.Message) $($_.Exception.InnerException.Message)" }
$r | Out-File $Cikti -Encoding utf8
