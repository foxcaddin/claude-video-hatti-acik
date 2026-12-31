-- Builds the scene from zero and saves it. Never edited: everything of the project is in scripts\*.ms, which are loaded in the order of their names.
--   In 3ds Max: Scripting > Run Script > build.ms (it RESETS the open scene). In a worker: araclar\derle_ciz.ms runs it.
--   <scene>\build.ms, scripts\00_sahne_lib.ms, scripts\10_...ms ... scripts\99_adimlar.ms (fn coAdimlar = ( coRun "Salon" coSalon; ... )), maps\, modeller\
-- Optional globals before the run: CO_OUT (file to write; default <scene>\<folder name>.max, an existing file is kept as ..._onceki.max), CO_LOGFILE, CO_SURUM (save for an older Max, e.g. 2023)
-- What it guards against: a name used in one file and defined in another (all functions, M_ and OL_ names are declared global first), leftovers of an earlier build in the same session
-- (the same names are set to undefined), half a scene after a syntax error (it stops there), silent losses (counters at the end, last line SONUC).
(
	global CO_ROOT, CO_MAPS, CO_LOGFILE, CO_OUT, CO_LAYER, CO_HATA, CO_KARE, CO_SURUM, CO_ADLAR, CO_BASLA, coAdimlar, coBitir
	local sdir = getFilenamePath (getThisScriptFilename()), tamam = true
	-- in a normal 3ds Max window: ask before an unsaved scene is thrown away (this question was never seen by a person: tested only without a window, where it is skipped)
	if not (try ( maxOps.isInNonInteractiveMode() ) catch ( false )) and objects.count > 0 and getSaveRequired() do tamam = queryBox "Acik sahnede kaydedilmemis degisiklik var. build.ms sahneyi SIFIRLAR. Devam edilsin mi?" title:"build.ms"
	if tamam then (
	CO_ROOT = sdir; CO_MAPS = CO_ROOT + "maps\\"; CO_LAYER = undefined; CO_KARE = undefined; CO_HATA = 0; CO_ADLAR = #(); CO_BASLA = timeStamp()
	if CO_LOGFILE == undefined or CO_LOGFILE == "" do CO_LOGFILE = CO_ROOT + "build_log.txt"
	if CO_OUT == undefined or CO_OUT == "" do CO_OUT = CO_ROOT + (filenameFromPath (trimRight sdir "\\")) + ".max"
	fn not_ s = ( local fs = if doesFileExist CO_LOGFILE then (openFile CO_LOGFILE mode:"at") else (createFile CO_LOGFILE encoding:#utf8); format "%\n" s to:fs; close fs; format "%\n" s )
	deleteFile CO_LOGFILE
	not_ ("BASLADI " + sdir)
	resetMaxFile #noPrompt
	seed 4711 -- two workers must build the same scene
	units.SystemType = #centimeters; units.SystemScale = 1.0; units.DisplayType = #metric; units.MetricType = #centimeters
	-- Max 2025 starts in OCIO mode, 2024 in gamma mode: the same colours and lights then render about half a stop darker and more saturated. Everything here is written for gamma 2.2
	try ( if ColorPipelineMgr.Mode != #Gamma do ( not_ ("Renk yonetimi " + ColorPipelineMgr.Mode as string + " -> gamma"); ColorPipelineMgr.Mode = #Gamma ) ) catch () -- Max 2023 and older: no such manager
	try ( renderers.current = Corona() ) catch ( not_ "HATA Corona kurulu degil ya da yuklenmedi: malzeme ve isiklar kurulamaz"; tamam = false )
	local dosyalar = sort (getFiles (sdir + "scripts\\*.ms"))
	-- 1. declare names, forget the values of an earlier build
	local rx = dotNetObject "System.Text.RegularExpressions.Regex" "(?m)^(?:mapped\\s+)?(?:fn|function)\\s+(\\w+)|\\b((?:M|OL)_\\w+)"
	for f in dosyalar do (
		local ms = rx.Matches ((dotNetClass "System.IO.File").ReadAllText f)
		for i = 0 to ms.count - 1 do ( local v = ms.item[i].value, p = filterString v " \t"; appendIfUnique CO_ADLAR p[p.count] )
	)
	for a in CO_ADLAR do execute ("global " + a + " = undefined")
	-- 2. load; the first error stops the build, because everything after it would only be a consequence
	for f in dosyalar while tamam do (
		try ( fileIn f ) catch (
			local h = getCurrentException(), s = ""
			try ( s = " | satir " + ((getErrorSourceFileLine()) as integer) as string ) catch ()
			not_ ("DERLEME HATASI " + (filenameFromPath f) + s + " | " + h); tamam = false
		)
	)
	-- 3. run
	if tamam and coAdimlar == undefined do ( not_ "HATA scripts icinde fn coAdimlar yok"; tamam = false )
	if tamam then (
		disableSceneRedraw()
		try ( with undo off ( coAdimlar() ) ) catch ( CO_HATA += 1; not_ ("HATA coAdimlar | " + (getCurrentException())) )
		enableSceneRedraw()
		coBitir()
	) else not_ "SONUC: KURULMADI"
	) else format "Vazgecildi, sahneye dokunulmadi\n"
)
