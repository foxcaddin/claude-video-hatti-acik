-- Renders a list of cameras to files in a headless session. Never saves the scene.
--   & max_is.ps1 -Kok D:\is -K A -Job render_listesi.ms -Log D:\is\r1.log -Sec 550 -Deger @{RL_SAHNE='D:/is/ornek.max'; RL_KAMERA='Sunum_*'; RL_KLASOR='D:/is/r1'; RL_GECIS=12; RL_OLCEK=0.5}
-- RL_SAHNE    scene file; without it the scene that is open in the session. An already open scene is not loaded again (RL_YENIDEN=true forces it).
-- RL_KAMERA   name, pattern, or list of them (default "*" = all cameras)
-- RL_KLASOR   output folder, files are called <camera>.<RL_UZANTI>
-- RL_EN, RL_BOY, RL_OLCEK   picture size (default: size stored in the scene) and factor
-- RL_GECIS    pass limit (Corona). The scene must not be left without any limit: 0 passes and no noise or time limit would never end.
-- RL_UZANTI   "png" (default), "jpg", "exr" (16 bit half float, values above 1 survive)
-- RL_DOGRUSAL true: Corona's colour mapping off, in the renderer AND in the camera modifiers, for linear exr
-- RL_AYAR     list of texts "property=value" for the renderer, e.g. 'denoise_filterType=2','denoise_blendAmount=0.95','denoise_sensitivity=3.0'
-- RL_ATLA     true: skip pictures that already exist (to go on after an interruption; files are renamed into place only when complete)
-- RL_GECIS and RL_AYAR stay set in the session (not in the file); RL_YENIDEN=true reloads the scene and forgets them.
-- Log per picture: seconds, KB, mean / smallest / largest value of a pixel sample; "SUPHELI" when the picture is empty or one single colour.
global WK_LOG, RL_SAHNE, RL_KAMERA, RL_KLASOR, RL_EN, RL_BOY, RL_OLCEK, RL_GECIS, RL_UZANTI, RL_DOGRUSAL, RL_AYAR, RL_ATLA, RL_YENIDEN
global rlLog, rlSure, rlOlc, rlAyar, rlCiz, rlYap, rlEksik, RL_EKSIK = 0

fn rlLog s = ( local f = if doesFileExist WK_LOG then (openFile WK_LOG mode:"at") else (createFile WK_LOG encoding:#utf8); format "%\n" s to:f; close f )
fn rlSure t0 = ( local d = timeStamp() - t0; if d < 0 do d += 86400000; (integer ((d / 1000.0) * 10)) / 10.0 )
fn rlEksik ad = ( RL_EKSIK += 1; if RL_EKSIK <= 10 do rlLog ("EKSIK DOSYA " + (ad as string)) )
-- mean, min, max over 24 rows, 0..1 (exr: real values)
fn rlOlc bm = (
	local n = 0, t = 0.0, mn = 1e30, mx = -1e30
	for i = 0 to 23 do (
		local satir = getPixels bm [0, integer (i * (bm.height - 1) / 23.0)] bm.width linear:true
		for k = 1 to satir.count by 7 do ( local c = satir[k], v = (c.r + c.g + c.b) / 765.0; t += v; n += 1; if v < mn do mn = v; if v > mx do mx = v )
	)
	#(t / (amax 1 n), mn, mx)
)
fn rlAyar cr = (
	if RL_GECIS != undefined do ( if isProperty cr #progressive_passLimit then cr.progressive_passLimit = (RL_GECIS as integer) else rlLog ("UYARI bu renderer'da gecis siniri yok: " + ((classOf cr) as string)) )
	local liste = if RL_AYAR == undefined then #() else (if classOf RL_AYAR == String then #(RL_AYAR) else RL_AYAR)
	for a in liste do (
		local p = filterString a "="
		if p.count != 2 do throw ("RL_AYAR ad=deger bekler: " + a)
		local ad = trimLeft (trimRight p[1])
		if not (isProperty cr ad) do throw ("renderer'da boyle bir ozellik yok (incele.ms ile bakin): " + ad)
		setProperty cr ad (execute p[2]); rlLog ("ayar " + ad + " = " + ((getProperty cr ad) as string))
	)
	if isProperty cr #progressive_passLimit and cr.progressive_passLimit == 0 do (
		local baska = false
		for q in #("progressive_timeLimit", "adaptivity_targetError") where isProperty cr q and (getProperty cr q) > 0 do baska = true
		if not baska do throw "ne gecis, ne sure, ne gurultu siniri var: render hic bitmez; RL_GECIS verin"
	)
)
fn rlCiz c en boy uz = (
	local yol = RL_KLASOR + "\\" + c.name + "." + uz, gecici = RL_KLASOR + "\\_yarim_" + c.name + "." + uz, t0 = timeStamp()
	if RL_ATLA == true and doesFileExist yol do ( rlLog ("VAR  " + c.name); return true )
	local degisen = #()
	if RL_DOGRUSAL == true do for m in c.modifiers where isProperty m #colorMappingOverride and m.colorMappingOverride do ( m.colorMappingOverride = false; append degisen m )
	local tamam = false
	try (
		-- no outputfile: here: with Corona in batch mode it writes an empty picture. Take the bitmap and save it.
		local bm = render camera:c outputwidth:en outputheight:boy vfb:false quiet:true outputHDRbitmap:(uz == "exr")
		if classOf bm != BitMap do throw "render resim dondurmedi"
		local o = rlOlc bm
		deleteFile gecici; bm.filename = gecici; save bm; close bm
		deleteFile yol; renameFile gecici yol
		local kb = integer (((getFileSize yol) + 1023) / 1024), tekRenk = (o[3] - o[2] < 1e-4)
		tamam = kb > 0 and not tekRenk
		rlLog ("RENDER " + c.name + " | " + (rlSure t0) as string + " sn | " + en as string + "x" + boy as string + " | " + kb as string + " KB | ort " + o[1] as string + " en az " + o[2] as string + " en cok " + o[3] as string + (if tekRenk then " | SUPHELI: tek renk (kamera nesnenin icinde? isik yok?)" else ""))
	) catch ( rlLog ("HATA " + c.name + " | " + (getCurrentException())) )
	for m in degisen do m.colorMappingOverride = true
	tamam
)
fn rlYap = (
	if RL_KLASOR == undefined do throw "RL_KLASOR verilmedi"
	RL_KLASOR = trimRight (substituteString RL_KLASOR "/" "\\") "\\"; makeDir RL_KLASOR all:true
	if RL_SAHNE != undefined do (
		local istenen = toLower (substituteString RL_SAHNE "/" "\\"), acik = toLower (maxFilePath + maxFileName)
		if istenen != acik or RL_YENIDEN == true do (
			local t0 = timeStamp()
			if not (loadMaxFile RL_SAHNE quiet:true useFileUnits:true) do throw ("sahne acilamadi: " + RL_SAHNE)
			rlLog ("sahne acildi, " + (rlSure t0) as string + " sn, " + objects.count as string + " nesne")
		)
	)
	RL_EKSIK = 0; enumerateFiles rlEksik #missing
	if RL_EKSIK > 0 do rlLog ("UYARI " + RL_EKSIK as string + " dosya eksik (doku yolu)")
	local desenler = if RL_KAMERA == undefined then #("*") else (if classOf RL_KAMERA == String then #(RL_KAMERA) else RL_KAMERA), secilen = #(), yok = 0
	for d in desenler do (
		local n = 0
		for c in cameras where superClassOf c == Camera and matchPattern c.name pattern:d do ( n += 1; appendIfUnique secilen c )
		if n == 0 do ( yok += 1; rlLog ("KAMERA YOK " + d) )
	)
	local olcek = if RL_OLCEK == undefined then 1.0 else (RL_OLCEK as float), uz = if RL_UZANTI == undefined then "png" else (toLower RL_UZANTI)
	local en = integer ((if RL_EN == undefined then renderWidth else RL_EN) * olcek + 0.5), boy = integer ((if RL_BOY == undefined then renderHeight else RL_BOY) * olcek + 0.5)
	rlAyar renderers.current
	rlLog ("renderer " + ((classOf renderers.current) as string) + " | " + secilen.count as string + " kamera | " + en as string + "x" + boy as string)
	local iyi = 0, cr = renderers.current, ton = (if isProperty cr #colorMap_enabled then cr.colorMap_enabled else undefined)
	if RL_DOGRUSAL == true and ton != undefined do cr.colorMap_enabled = false
	for c in secilen do ( if rlCiz c en boy uz do iyi += 1 )
	if RL_DOGRUSAL == true and ton != undefined do cr.colorMap_enabled = ton
	rlLog ((if iyi == secilen.count and iyi > 0 and yok == 0 then "BITTI " else "HATA eksik ya da supheli, iyi olan: ") + iyi as string + "/" + (secilen.count + yok) as string)
)
if WK_LOG == undefined or WK_LOG == "" do throw "render_listesi.ms: -Log gerekli"
deleteFile WK_LOG
try ( rlYap() ) catch ( rlLog ("HATA " + (getCurrentException())); throw() )
