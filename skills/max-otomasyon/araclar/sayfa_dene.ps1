# Tests a page (local file or address) in a hidden Edge or Chrome on the real graphics card. Front end of cdp.py; needs only 3ds Max's Python.
#   & sayfa_dene.ps1 -Sayfa D:\is\uygulama\Sayfa.html -Resim D:\is\olcum\ilk.png                       open, wait until complete, picture
#   & sayfa_dene.ps1 -Sayfa x.html -Sorgu '?kalite=yuksek' -Hazir 'window.hazir===true' -Js 'location.href'   own ready condition, one expression
#   & sayfa_dene.ps1 -Sayfa x.html -Adimlar adimlar.json -Tarayici chrome -Log konsol.txt               list of steps (see cdp.py), whole console to a file
#   & sayfa_dene.ps1 -Sayfa x.html -Adimlar olc.js -Kayit sonuc.json                                    a .js file runs as one (awaited) expression
# Relative "shot"/"save"/"jsDosya" paths in the step file are relative to the step file. Downloads are always refused and listed under "indirilen";
# -IndirmeKlasoru D:\is\indirilen lets them through into that folder (for ONE test of the real download).
# -Gecici: folder for the browser profile (default <SAHNE3D_KOK>\tmp or %TEMP%), deleted afterwards. -Yuk: also print the 3D load of other programs.
# Output: JSON of cdp.py. Exit code ($LASTEXITCODE) 0 good, 1 failed, 3 hard limit (-EnCok seconds) reached.
param([Parameter(Mandatory = $true)][string]$Sayfa, [string]$Sorgu = '', [string]$Hazir = '', [string]$Adimlar = '', [string]$Js = '', [string]$Resim = '', [string]$Kayit = '', [string]$Log = '',
  [int]$En = 1600, [int]$Boy = 900, [double]$Dpr = 1, [ValidateSet('edge', 'chrome')][string]$Tarayici = 'edge', [int]$Sure = 60, [int]$EnCok = 480,
  [string]$Gecici = '', [string]$IndirmeKlasoru = '', [string[]]$Arg = @(), [switch]$Yuk, [string]$Max = '')
$ErrorActionPreference = 'Stop'
function Get-TamYol([string]$yol, [string]$taban = '') { if (-not $yol) { return '' }; if ($taban -and -not [IO.Path]::IsPathRooted($yol)) { return [IO.Path]::GetFullPath((Join-Path $taban $yol)) }; $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($yol) }
function Read-EkranYuku { # other programs falsify speed measurements
  $olcum = (Get-Counter '\GPU Engine(*engtype_3D)\Utilization Percentage' -SampleInterval 1 -MaxSamples 3 -ErrorAction SilentlyContinue).CounterSamples | Where-Object { $_.CookedValue -gt 1 } |
    ForEach-Object { [pscustomobject]@{ ad = (Get-Process -Id ([int][regex]::Match($_.InstanceName, 'pid_(\d+)').Groups[1].Value) -ErrorAction SilentlyContinue).ProcessName; deger = $_.CookedValue } }
  if ($olcum) { ($olcum | Group-Object ad | ForEach-Object { "$($_.Name) %{0:F0}" -f (($_.Group | Measure-Object deger -Sum).Sum / 3) }) -join ', ' } else { 'yok' }
}
$ortam = & "$PSScriptRoot\ortam.ps1" -Max $Max; if (-not $ortam.Python) { throw 'Python bulunamadi (3ds Max 2021 ve sonrasi kendi Python''unu getirir)' }
$exe = $(if ($Tarayici -eq 'edge') { $ortam.Edge } else { $ortam.Chrome }); if (-not $exe) { throw "tarayici kurulu degil: $Tarayici" }

if ($Sayfa -match '^(https?|file|data|about):') { $adres = $Sayfa + $Sorgu }
else { $tamSayfa = Get-TamYol $Sayfa; if (-not [IO.File]::Exists($tamSayfa)) { throw "sayfa dosyasi yok: $tamSayfa" }; $adres = (New-Object Uri $tamSayfa).AbsoluteUri + $Sorgu }

$liste = @()
if ($Adimlar) {
  $adimYolu = Get-TamYol $Adimlar; $adimKlasoru = Split-Path $adimYolu
  if ($adimYolu -like '*.js') { $liste = @(@{ js = [IO.File]::ReadAllText($adimYolu); await = $true }); if ($Kayit) { $liste[0].save = Get-TamYol $Kayit } }
  else {
    $liste = @(ConvertFrom-Json ([IO.File]::ReadAllText($adimYolu)) | ForEach-Object { $_ })
    foreach ($adim in $liste) {
      foreach ($alan in 'shot', 'save') { if ($adim.$alan) { $adim.$alan = Get-TamYol $adim.$alan $adimKlasoru } }
      if ($adim.jsDosya) { $adim | Add-Member js ([IO.File]::ReadAllText((Get-TamYol $adim.jsDosya $adimKlasoru))) -Force }
    }
  }
}
if ($Js) { $tekAdim = @{ js = $Js; await = $true }; if ($Kayit -and $Adimlar -notlike '*.js') { $tekAdim.save = Get-TamYol $Kayit }; $liste += $tekAdim }
if ($Resim) { $liste += @{ shot = Get-TamYol $Resim } }

if (-not $Gecici) { $Gecici = $(if ($env:SAHNE3D_KOK) { "$env:SAHNE3D_KOK\tmp" } else { $env:TEMP }) }; $Gecici = Get-TamYol $Gecici; $null = New-Item -ItemType Directory -Force $Gecici
$is = @{ url = $adres; exe = $exe; browser = $Tarayici; w = $En; h = $Boy; dpr = $Dpr; ready = $Hazir; timeout = $Sure; enCok = $EnCok; indir = (Get-TamYol $IndirmeKlasoru); log = (Get-TamYol $Log); steps = @($liste); args = @($Arg) }
$isDosyasi = Join-Path $Gecici "sayfa_is_$PID.json"; [IO.File]::WriteAllText($isDosyasi, (ConvertTo-Json $is -Depth 12), (New-Object Text.UTF8Encoding $false))
$eski = $env:TEMP, $env:TMP
if ($Yuk) { "baska programlarin 3B yuku (once): $(Read-EkranYuku)" }
try { $env:TEMP = $Gecici; $env:TMP = $Gecici; & $ortam.Python -I "$PSScriptRoot\cdp.py" $isDosyasi; $kod = $LASTEXITCODE } finally { $env:TEMP = $eski[0]; $env:TMP = $eski[1]; [IO.File]::Delete($isDosyasi) }
if ($Yuk) { "baska programlarin 3B yuku (sonra): $(Read-EkranYuku)" }
$global:LASTEXITCODE = $kod
