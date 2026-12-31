# Independent check of <Kok>\ham, writes <Kok>\olcum\aktarim\denetim.txt.   powershell -File denetle.ps1 -Kok D:\is     (aktar.ps1 calls it at the end)
param([Parameter(Mandatory = $true)][string]$Kok)
. "$PSScriptRoot\..\ortak.ps1"
$P = Get-Proje $Kok; $w = $P.Kok; $null = New-Item -ItemType Directory -Force "$w\olcum\aktarim"
Add-Type -Path (Get-Derleme @("$PSScriptRoot\HamDenetle.cs") "$w\max\derleme" 'HamDenetle' -Kitaplik)
$j = ConvertFrom-Json ([IO.File]::ReadAllText("$w\ham\sahne.json"))
$ns = [string[]]@($j.nesneler | ForEach-Object { '{0}|{1}|{2}|{3}|{4}|{5}|{6}|{7}|{8}' -f $_.ad, $_.vIlk, $_.vSay, $_.tIlk, $_.tSay, $_.atlanan, (($_.min | ForEach-Object { ([double]$_).ToString('R', $SG_IC) }) -join ' '), (($_.max | ForEach-Object { ([double]$_).ToString('R', $SG_IC) }) -join ' '), [int][bool]$_.kapali })
$ek = @(); foreach ($m in $j.malzemeler) { foreach ($k in 'renkDoku', 'puruzDoku', 'normalDoku', 'kabartmaDoku', 'opaklikDoku', 'gecirgenlikDoku', 'isimaDoku') { if ($m.$k) { if (-not (Test-Path -LiteralPath "$w\ham\doku\$($m.$k)")) { $ek += "$($m.ad) $k $($m.$k)" } } } }
$s = [HamDenetle]::Calistir("$w\ham", $ns, [string[]]@($j.malzemeler | ForEach-Object { $_.ad }), "$w\veri\max_sayim.txt")
$s += "`r`n" + $(if ($ek.Count) { 'HATA  eksik doku: ' + ($ek -join '; ') } else { "TAMAM tum malzeme dokulari ham\doku icinde: $($j.dokular.Count)" }) + "`r`nnesne $($j.nesneler.Count) malzeme $($j.malzemeler.Count) kamera $($j.kameralar.Count) isik $($j.isiklar.Count) (acik $(@($j.isiklar | Where-Object { $_.acik }).Count))"
[IO.File]::WriteAllText("$w\olcum\aktarim\denetim.txt", $s, $SG_UTF); ($s -split '-- malzeme')[0]; ($s -split "`r`n")[-2..-1]