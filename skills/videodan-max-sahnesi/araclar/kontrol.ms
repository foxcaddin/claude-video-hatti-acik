-- Delivery check: opens the finished .max in ANOTHER worker than the one that built it and reports what is missing. A session that built a scene cannot prove that the file is complete.
--   & max_is.ps1 -Kok D:\is -K B -Job kontrol.ms -Log D:\is\render\kontrol.txt -Deger @{ KN_SAHNE='D:\is\sahne\sahne.max' }
-- Reads only. Last line: KONTROL TEMIZ or the number of findings.
global KN_SAHNE, WK_LOG, KN_EKSIK, KN_HEPSI
fn knLog s = ( local f = if doesFileExist WK_LOG then (openFile WK_LOG mode:"at") else (createFile WK_LOG encoding:#utf8); format "%\n" s to:f; close f )
fn knYaz ad ls = ( knLog (ad + ": " + ls.count as string + (if ls.count > 0 then ("  " + (with printAllElements on (ls as string))) else "")); if ls.count > 0 then 1 else 0 )
fn knIs = (
	local k = 0, kok = toLower (getFilenamePath KN_SAHNE), sf = #(), dis = #()
	if not (doesFileExist KN_SAHNE) do ( knLog ("HATA dosya yok " + KN_SAHNE); return 1 )
	local ok = loadMaxFile KN_SAHNE useFileUnits:true quiet:true
	knLog ("ACILDI " + ok as string + " | nesne " + objects.count as string + " | geometri " + geometry.count as string + " | " + (getFileModDate KN_SAHNE))
	KN_EKSIK = #(); KN_HEPSI = #()
	fn knE f = appendIfUnique KN_EKSIK f
	fn knH f = appendIfUnique KN_HEPSI (toLower f)
	enumerateFiles knE #missing
	enumerateFiles knH
	for f in KN_HEPSI where not (matchPattern f pattern:(kok + "*")) do append dis f
	k += knYaz "Eksik dosya" KN_EKSIK
	k += knYaz "Proje klasoru disindaki dosya" dis
	k += knYaz "Malzemesiz nesne" (for o in geometry where o.material == undefined and (classOf o) != Targetobject collect o.name)
	k += knYaz "Bos nesne" (for o in geometry where (o.max - o.min) == [0,0,0] and (classOf o) != Targetobject collect o.name)
	knLog ("Dosya " + KN_HEPSI.count as string + " | kamera " + cameras.count as string + " | isik " + lights.count as string + ", acik " + (for o in lights where (isProperty o #on) and o.on collect o).count as string)
	knLog ("Renderer " + (classOf renderers.current) as string + " | birim " + units.SystemType as string + " x" + units.SystemScale as string + " | renk yonetimi " + (try ( ColorPipelineMgr.Mode as string ) catch ( "gamma (eski surum)" )))
	-- unused files in maps\ next to the scene: move them away before delivery
	for f in (getFiles (kok + "maps\\*.*")) where (findItem KN_HEPSI (toLower f)) == 0 do append sf (filenameFromPath f)
	knLog ("maps icinde kullanilmayan: " + sf.count as string + (if sf.count > 0 then "  " + (with printAllElements on (sf as string)) else ""))
	k
)
deleteFile WK_LOG
( local n = knIs(); knLog (if n == 0 then "KONTROL TEMIZ" else ("KONTROL: " + n as string + " BULGU")) )