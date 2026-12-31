# Compares pictures with reference pictures: numbers per picture and a sheet  reference | picture | difference.
#   & karsilastir.ps1 -Goruntu D:\is\olcum\tur1 -Ref D:\is\ref [-Desen 'Sunum_0*'] [-Cikis D:\is\olcum\k1] [-Tek]      folders, matched by file name
#   & karsilastir.ps1 -Goruntu D:\is\r1\Sunum_01.png -Ref D:\is\kare\f_0855.jpg -Ton gama                               one pair, any names
# Files written to -Cikis (default <Goruntu>\karsilastirma): levha.png (or levha_1.png, ... five per sheet), tablo.txt, tablo.csv, tablo.json; -Tek: one big sheet per picture.
# Columns: ORTFARK mean absolute difference (0-255), RMSE, EV median exposure offset of the mid tones (+ = picture brighter), EVceyr its spread (large = local, not global),
#   SSIM (and at a quarter of the size), dR dG dB, da* db* (Lab), dE, kayma = shift in reference pixels; then the 5 worst tiles with their colours.
# In the difference picture grey = equal, light = picture too bright, dark = too dark; numbered boxes = worst tiles.
# -Ton aces: both pictures went through Corona's ACES operator; -Ton gama: anything else (video frame, other renderer). It only changes the EV column.
param(
  [Parameter(Mandatory = $true)][string]$Goruntu,
  [Parameter(Mandatory = $true)][string]$Ref,
  [string]$Cikis = '',
  [string]$Desen = '*',                               # name filter for folders
  [int]$Genislik = 960,                               # both pictures are area averaged to this width before comparing
  [int]$Kare = 60,                                    # size of a tile in the list of worst tiles
  [double]$Buyut = 4,                                 # amplification of the difference picture
  [int]$Levha = 640,                                  # width of one picture on the sheet
  [ValidateSet('aces', 'gama')][string]$Ton = 'aces',
  [string]$SolYazi = 'Referans', [string]$OrtaYazi = 'Goruntu',
  [switch]$Tek
)
$ErrorActionPreference = 'Stop'
$kaynak = Join-Path $PSScriptRoot 'karsilastir.cs'
foreach ($ad in 'System', 'System.Core', 'System.Drawing', 'PresentationCore', 'WindowsBase', 'System.Xaml') { Add-Type -AssemblyName $ad }
if (-not ('Karsilastirma.Arac' -as [type])) {
  # compiled once per source version into TEMP; loaded from memory, so the file is never locked
  $dll = Join-Path $env:TEMP ('karsilastir_' + (Get-FileHash -LiteralPath $kaynak).Hash.Substring(0, 12) + '.dll')
  if (-not (Test-Path -LiteralPath $dll)) {
    $ayar = New-Object System.CodeDom.Compiler.CompilerParameters; $ayar.OutputAssembly = "$dll.$PID.tmp"; $ayar.CompilerOptions = '/optimize+ /unsafe'
    foreach ($ad in 'System', 'System.Core', 'System.Drawing', 'PresentationCore', 'WindowsBase', 'System.Xaml') { $null = $ayar.ReferencedAssemblies.Add(([AppDomain]::CurrentDomain.GetAssemblies() | Where-Object { $_.GetName().Name -eq $ad } | Select-Object -First 1).Location) }
    $derleme = (New-Object Microsoft.CSharp.CSharpCodeProvider).CompileAssemblyFromFile($ayar, $kaynak)
    if ($derleme.Errors.HasErrors) { $derleme.Errors | ForEach-Object { "$_" }; throw 'karsilastir.cs derlenmedi' }
    Move-Item -LiteralPath "$dll.$PID.tmp" -Destination $dll -Force
  }
  $null = [Reflection.Assembly]::Load([IO.File]::ReadAllBytes($dll))
}
$Goruntu = (Resolve-Path -LiteralPath $Goruntu).ProviderPath; $Ref = (Resolve-Path -LiteralPath $Ref).ProviderPath
if ([IO.File]::Exists($Goruntu)) {
  if (-not [IO.File]::Exists($Ref)) { throw '-Goruntu bir dosya ise -Ref de dosya olmali' }
  $ciftler = @(, @([IO.Path]::GetFileNameWithoutExtension($Goruntu), $Ref, $Goruntu)); if (-not $Cikis) { $Cikis = Join-Path (Split-Path $Goruntu) 'karsilastirma' }
}
else {
  if (-not $Cikis) { $Cikis = Join-Path $Goruntu 'karsilastirma' }
  $uzantilar = '.png', '.jpg', '.jpeg', '.bmp', '.tif', '.tiff'
  # ToLowerInvariant: on a Turkish Windows '.TIF'.ToLower() is not '.tif'
  $ciftler = @(foreach ($dosya in (Get-ChildItem -LiteralPath $Goruntu -File | Where-Object { $uzantilar -ccontains $_.Extension.ToLowerInvariant() -and $_.BaseName -like $Desen } | Sort-Object Name)) {
      $es = $null; foreach ($uz in $uzantilar) { $yol = Join-Path $Ref ($dosya.BaseName + $uz); if (Test-Path -LiteralPath $yol) { $es = $yol; break } }
      if ($es) { , @($dosya.BaseName, $es, $dosya.FullName) } else { Write-Warning "referansi yok: $($dosya.Name)" }
    })
  if ($ciftler.Count -eq 0) { throw "adi eslesen resim yok: $Goruntu <-> $Ref" }
}
$Cikis = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Cikis); $null = New-Item -ItemType Directory -Force $Cikis
[Karsilastirma.Arac]::Gama = ($Ton -eq 'gama'); [Karsilastirma.Arac]::SolYazi = $SolYazi; [Karsilastirma.Arac]::OrtaYazi = $OrtaYazi
[Karsilastirma.Arac]::Calistir([string[]]@($ciftler | ForEach-Object { $_[0] }), [string[]]@($ciftler | ForEach-Object { $_[1] }), [string[]]@($ciftler | ForEach-Object { $_[2] }), $Cikis, $Genislik, $Kare, $Buyut, $Levha, [bool]$Tek)
