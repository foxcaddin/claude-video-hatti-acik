-- Worker job: build a scene (or open a .max, or keep the scene that is open) and render cameras to PNG. Values come with -Deger of max_is.ps1:
--   & "${CLAUDE_SKILL_DIR}/../max-otomasyon/araclar/max_is.ps1" -Kok D:\is -K A -Job derle_ciz.ms -Sec 590 -Log D:\is\render\r3\A.txt -Deger @{
--       SN_SAHNE='D:\is\sahne\build.ms'; SN_KAMERA=@('Video_0855','Plan_*'); SN_KLASOR='D:\is\render\r3\'; SN_GECIS=12; SN_OLCEK=0.7 }
-- SN_SAHNE   build.ms = build from zero; x.max = open; missing = the scene that is open in this worker (fast: change a light, render again)
-- SN_KAYIT   file the build writes. Default: oturum.max in the worker's own folder, so that parallel workers do not overwrite each other; the delivered file is written only when named here
-- SN_KAMERA  names or patterns; missing = build only.  SN_GECIS passes (12 = look, 16-60 = final), SN_OLCEK size factor, SN_KLASOR output folder (new folder per round)
-- Video_* cameras are rendered at frame size x SN_OLCEK, all others at the scene's render size x SN_OLCEK. Plan_* : only the plan fill light is on.
-- Ends with "BITTI". Look at the pictures only when the log has no line with HATA, EKSIK, BOS, MALZEMESIZ, TANIMSIZ, KAMERA YOK.
global SN_SAHNE, SN_KAYIT, SN_KAMERA, SN_KLASOR, SN_GECIS, SN_OLCEK, WK_LOG, WK_DIR, CO_LOGFILE, CO_OUT, CO_KARE
CO_LOGFILE = (if WK_LOG != undefined and WK_LOG != "" then WK_LOG else (if SN_KLASOR != undefined then SN_KLASOR + "log.txt" else WK_DIR + "log.txt"))
fn snLog s = ( local f = if doesFileExist CO_LOGFILE then (openFile CO_LOGFILE mode:"at") else (createFile CO_LOGFILE encoding:#utf8); if f != undefined do ( format "%\n" s to:f; close f ) )
fn snCiz c = (
	local t0 = timeStamp(), pth = SN_KLASOR + c.name + ".png", plan = matchPattern c.name pattern:"Plan_*", acik = #(), sz = [renderWidth, renderHeight]
	if matchPattern c.name pattern:"Video_*" do (
		local i = fileProperties.findProperty #custom "SAHNE_KARE"
		if CO_KARE != undefined then sz = CO_KARE else if i > 0 do ( local p = filterString (fileProperties.getPropertyValue #custom i) "x"; sz = [p[1] as float, p[2] as float] )
	)
	sz *= (if SN_OLCEK == undefined then 0.7 else SN_OLCEK)
	if plan do for o in lights where isProperty o #on do ( append acik #(o, o.on); o.on = matchPattern o.name pattern:"Plan_Dolgu*" )
	deleteFile pth
	try (
		renderers.current.progressive_passLimit = (if SN_GECIS == undefined then 12 else SN_GECIS)
		-- no outputfile: in the render call, it writes an empty picture in batch mode; take the bitmap and save it
		local bm = render camera:c outputwidth:((sz.x + 0.5) as integer) outputheight:((sz.y + 0.5) as integer) vfb:false quiet:true
		bm.filename = pth; save bm; close bm
	) catch ( snLog ("RENDER HATASI " + c.name + " | " + (getCurrentException())) )
	for q in acik do q[1].on = q[2]
	local d = timeStamp() - t0, b = getFileSize pth
	if d < 0 do d += 86400000
	snLog (c.name + " " + (d / 1000.0) as string + " sn, " + ((b / 1024.0) as integer) as string + " KB" + (if b < 4096 then "  HATA: resim yok ya da bos" else ""))
)
fn snIs = (
	if SN_SAHNE != undefined and SN_SAHNE != "" do (
		if not (doesFileExist SN_SAHNE) do ( snLog ("HATA sahne yok " + SN_SAHNE); return false )
		if (getFilenameType SN_SAHNE) == ".max" then ( CO_KARE = undefined; snLog ("Acildi " + (loadMaxFile SN_SAHNE useFileUnits:true quiet:true) as string + " " + SN_SAHNE) )
		else ( CO_OUT = (if SN_KAYIT != undefined and SN_KAYIT != "" then SN_KAYIT else WK_DIR + "oturum.max"); fileIn SN_SAHNE )
	)
	if SN_KAMERA != undefined do (
		makeDir SN_KLASOR all:true
		if (classOf SN_KAMERA) == String do SN_KAMERA = #(SN_KAMERA)
		for q in SN_KAMERA do (
			local ls = for c in cameras where matchPattern c.name pattern:q collect c
			if ls.count == 0 do snLog ("KAMERA YOK " + q)
			for c in ls do snCiz c
		)
	)
	true
)
makeDir (getFilenamePath CO_LOGFILE) all:true
if SN_SAHNE == undefined or (getFilenameType SN_SAHNE) == ".max" do deleteFile CO_LOGFILE
snIs()
snLog "BITTI"