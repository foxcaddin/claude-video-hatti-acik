# Moves a folder to another drive while its old path keeps working (a junction stays behind), e.g. to empty a full C:.
#   & klasor_tasi.ps1 -Kaynak C:\is\Proje -Hedef D:\is\Proje [-Dene]                       -Dene: only check and tell what would happen
#   & klasor_tasi.ps1 -Kaynak ... -Hedef ... -Saat 20                                       folder in use: wait up to 20 h until it is free (run in the background)
# Order: copy, rename the source to <name>.eski (fails while a program uses it: nothing is closed by force), copy late changes, compare every file by SHA-256,
#   make the junction, read a file through it, only then delete .eski. On any error before that: junction away, source back under its old name.
# -SinaDosya <relative path>: file that must be readable through the link (default: the largest). -EskiyiTut: do not delete .eski.
# Afterwards never delete the junction: scenes and programs keep the old path. Not for folders inside OneDrive (not tested).
# Last line: TASINDI | KILITLI | DURDU ... ; exit code 0 only for TASINDI, for -Dene and when the source is already a junction.
param([Parameter(Mandatory = $true)][string]$Kaynak, [Parameter(Mandatory = $true)][string]$Hedef, [double]$Saat = 0, [int]$Aralik = 60, [string]$SinaDosya = '', [switch]$EskiyiTut, [switch]$Dene)
$ErrorActionPreference = 'Stop'
$Kaynak = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Kaynak).TrimEnd('\'); $Hedef = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Hedef).TrimEnd('\'); $eski = "$Kaynak.eski"
function Test-Baglanti([string]$yol) { [bool]([IO.File]::GetAttributes($yol) -band [IO.FileAttributes]::ReparsePoint) }
function Get-Liste([string]$klasor) { $liste = @{}; Get-ChildItem -LiteralPath $klasor -Recurse -File -Force | ForEach-Object { $liste[$_.FullName.Substring($klasor.Length + 1)] = $_ }; $liste }
# not Get-FileHash: for a file it cannot open it prints an error, returns nothing and goes on, and nothing -eq nothing would count as "identical"
function Get-Ozet([string]$yol) { $akis = New-Object IO.FileStream($yol, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::Read, 1048576); $sha = [Security.Cryptography.SHA256]::Create(); try { [BitConverter]::ToString($sha.ComputeHash($akis)) } finally { $akis.Close(); $sha.Dispose() } }
function Copy-Agac([string]$nereden) { $rapor = & robocopy.exe $nereden $Hedef /E /COPY:DAT /DCOPY:DAT /MT:8 /R:1 /W:1 /NP /NFL /NDL /NJH; if ($LASTEXITCODE -ge 8) { throw "robocopy hata kodu $LASTEXITCODE`: $(($rapor | Where-Object { $_ }) -join ' ')" }; $global:LASTEXITCODE = 0 }

if (-not [IO.Directory]::Exists($Kaynak)) { throw "kaynak klasor yok: $Kaynak" }
if (Test-Baglanti $Kaynak) { "zaten baglanti, yapacak is yok: $Kaynak"; exit 0 }
if ("$Hedef\".StartsWith("$Kaynak\", 'OrdinalIgnoreCase') -or "$Kaynak\".StartsWith("$Hedef\", 'OrdinalIgnoreCase')) { throw 'kaynak ile hedef ic ice olamaz' }
if ([IO.Directory]::Exists($eski)) { throw "onceki denemeden kalmis klasor var, once ona bakin: $eski" }
$icBaglanti = @(Get-ChildItem -LiteralPath $Kaynak -Recurse -Force | Where-Object { $_.Attributes -band [IO.FileAttributes]::ReparsePoint } | Select-Object -First 5)
if ($icBaglanti.Count) { throw "klasorun icinde baglanti var, elle karar verin: $($icBaglanti.FullName -join ', ')" }
$kaynakListe = Get-Liste $Kaynak; $boyut = ($kaynakListe.Values | Measure-Object Length -Sum).Sum; if (-not $boyut) { $boyut = 0 }
$bos = (New-Object IO.DriveInfo ([IO.Path]::GetPathRoot($Hedef))).AvailableFreeSpace; $hazirda = 0
if ([IO.Directory]::Exists($Hedef)) { $hedefListe = Get-Liste $Hedef; $fazla = @($hedefListe.Keys | Where-Object { -not $kaynakListe.ContainsKey($_) }); if ($fazla.Count) { throw "hedefte kaynakta olmayan $($fazla.Count) dosya var, uzerine tasinmaz: $(($fazla | Select-Object -First 5) -join ', ')" }; $hazirda = ($hedefListe.Values | Measure-Object Length -Sum).Sum }
"$($kaynakListe.Count) dosya, $([Math]::Round($boyut/1MB)) MB; hedef diskte bos $([Math]::Round($bos/1MB)) MB"
if ($bos - ($boyut - $hazirda) -lt 1GB) { throw 'hedef diskte tasimadan sonra 1 GB bile kalmiyor' }
if ($Dene) { $kilitli = $false; foreach ($dosya in $kaynakListe.Values) { try { $akis = [IO.File]::Open($dosya.FullName, 'Open', 'Read', 'ReadWrite, Delete'); $akis.Close() } catch { $kilitli = $true; "  simdi acilamiyor: $($dosya.FullName)" } }; "deneme: tasima yapilmadi$(if($kilitli){', bazi dosyalar kilitli'})"; exit 0 }

Copy-Agac $Kaynak
$son = (Get-Date).AddHours($Saat)
while ($true) {
  try { [IO.Directory]::Move($Kaynak, $eski); break }   # the only sure test whether somebody uses the folder
  catch { if ((Get-Date) -ge $son) { "KILITLI: klasor kullanimda ($($_.Exception.InnerException.Message)). Kopya hedefte hazir, kaynak yerinde ve degismedi. Programi kullanici kapatinca yeniden calistirin."; exit 2 }; Start-Sleep -Seconds $Aralik }
}
try {
  Copy-Agac $eski   # what changed while we waited
  $kaynakListe = Get-Liste $eski; $hedefListe = Get-Liste $Hedef
  if ($kaynakListe.Count -ne $hedefListe.Count) { throw "dosya sayisi farkli: $($kaynakListe.Count) / $($hedefListe.Count)" }
  foreach ($ad in $kaynakListe.Keys) { if (-not $hedefListe.ContainsKey($ad)) { throw "hedefte yok: $ad" }; if ((Get-Ozet "$eski\$ad") -cne (Get-Ozet "$Hedef\$ad")) { throw "icerik farkli: $ad" } }
  $null = New-Item -ItemType Junction -Path $Kaynak -Target $Hedef
  if (-not $SinaDosya) { $SinaDosya = [string]($kaynakListe.Keys | Sort-Object { $kaynakListe[$_].Length } -Descending | Select-Object -First 1) }
  if ($SinaDosya -and (Get-Ozet "$Kaynak\$SinaDosya") -cne (Get-Ozet "$eski\$SinaDosya")) { throw "baglanti uzerinden okunamadi: $SinaDosya" }
}
catch {
  $neden = $_.Exception.Message
  if ([IO.Directory]::Exists($Kaynak) -and (Test-Baglanti $Kaynak)) { [IO.Directory]::Delete($Kaynak) }   # removes only the link
  if (-not [IO.Directory]::Exists($Kaynak)) { [IO.Directory]::Move($eski, $Kaynak) }
  "DURDU, kaynak eski haline alindi: $neden"; exit 1
}
if ($EskiyiTut) { "TASINDI: $($kaynakListe.Count) dosya dogrulandi. Eski kopya duruyor: $eski"; exit 0 }
Get-ChildItem -LiteralPath $eski -Recurse -Force | Where-Object { $_.Attributes -band [IO.FileAttributes]::ReadOnly } | ForEach-Object { $_.Attributes = $_.Attributes -band -bnot [IO.FileAttributes]::ReadOnly }
try { [IO.Directory]::Delete($eski, $true) } catch { "TASINDI, ama eski kopya tam silinemedi, sonra silin: $eski ($($_.Exception.Message))"; exit 0 }
"TASINDI: $($kaynakListe.Count) dosya, $([Math]::Round($boyut/1MB)) MB dogrulandi. $Kaynak artik $Hedef klasorune baglanti; bu baglantiyi silmeyin."; exit 0
