-- Shared by aktar.ms, max_sayim.ms, aov.ms, referans.ms and kur.ms: which objects belong to the walkthrough and in which order materials are numbered.
-- One place on purpose: the bake scene finds materials by the number the export gave them, so both must walk the scene in the same way.
-- Values from proje.json arrive as globals: PR_SAHNE, PR_ATLA, PR_DISARI, PR_GRUPAD, PR_GRUPDESEN, PR_KAMERA, PR_EN, PR_BOY.
global PR_SAHNE, PR_ATLA, PR_DISARI, PR_GRUPAD, PR_GRUPDESEN, PR_KAMERA, PR_EN, PR_BOY, WK_LOG
global AK_MAL = #(), AK_ADLAR = #(), AK_NES = #(), AK_NESAD = #()
global akLog, akUyar, akGrup, akMalNo, akMalListe, akNesneler, akAd, akYukle, akSure, akDogrusal, akRenkNotu
fn akLog t = ( local f = if doesFileExist WK_LOG then (openFile WK_LOG mode:"at") else (createFile WK_LOG encoding:#utf8); format "%\n" t to:f; close f ) -- openFile would create a missing file itself, in the Windows code page
fn akSure t0 = ( local d = timeStamp() - t0; while d < 0 do d += 86400000; d / 1000.0 )
fn akUyar ad ls = ( local r = false; for p in ls while not r do r = matchPattern ad pattern:p; r )
fn akGrup ad = ( local r = 0; for i = 1 to PR_GRUPDESEN.count while r == 0 do if akUyar ad PR_GRUPDESEN[i] do r = i; r ) -- 0 = none, else index in ayriGrup
-- Colour mapping chain reduced to exposure: only then are render elements linear light. ev undefined keeps the exposure of the chain.
-- Returns #(exposure, names of the operators that were on, number of exposure operators; anything but 1 is an error for the caller).
fn akDogrusal p ev = (
	local e = 0.0, n = 0, s = ""
	while p != undefined do (
		if isProperty p #colorMappingOperator_simpleExposure then ( n += 1; if ev != undefined do p.colorMappingOperator_simpleExposure = ev; e = p.colorMappingOperator_simpleExposure )
		else if isProperty p #colorMappingOperator_enabled do ( if p.colorMappingOperator_enabled do s += (classOf p) as string + " "; p.colorMappingOperator_enabled = false )
		p = (try ( p.colorMappingOperator_nextOperator ) catch ( undefined ))
	)
	#(e, s, n)
)
-- What the tone curve of the walkthrough (exposure + ACES OT, ton.glsl) cannot show: names of active operators that are not neutral, "" = nothing.
fn akRenkNotu p = (
	local s = "", aces = false
	while p != undefined do (
		local ac = (try ( p.colorMappingOperator_enabled ) catch ( true )), nt = false
		if isProperty p #colorMappingOperator_simpleExposure do nt = true
		if (classOf p) == AcesOtOperatorPlugin do ( nt = true; aces = ac )
		if isProperty p #colorMappingOperator_saturation do nt = p.colorMappingOperator_saturation == 0
		if isProperty p #colorMappingOperator_contrast do nt = p.colorMappingOperator_contrast == 1
		if isProperty p #colorMappingOperator_greenMagentaTint do nt = p.colorMappingOperator_greenMagentaTint == 0
		if isProperty p #colorMappingOperator_colorTemperature do nt = p.colorMappingOperator_colorTemperature == 6500
		if ac and not nt do s += (classOf p) as string + " "
		p = (try ( p.colorMappingOperator_nextOperator ) catch ( undefined ))
	)
	if not aces do s += "(ACES OT kapali) "
	s
)
fn akYukle = (
	if not (doesFileExist PR_SAHNE) do throw ("SAHNE YOK: " + PR_SAHNE)
	if not (loadMaxFile PR_SAHNE quiet:true useFileUnits:true) do throw ("SAHNE ACILMADI: " + PR_SAHNE)
	-- 3ds Max 2025 creates new scenes in OCIO colour mode and the mode is stored in the file. Everything here is written for gamma mode (textures = value ^ 2.2, picture = curve ^ (1/2.2)), so the open copy is switched.
	local kip = (try ( if ColorPipelineMgr.Mode != #Gamma then ColorPipelineMgr.Mode as string else "" ) catch ( "" )) -- older versions have no such manager
	if kip != "" do (
		ColorPipelineMgr.Mode = #Gamma
		-- after the switch alone, maps opened with gamma 1.0 (normal, roughness) are read as 2.2 although they still report 1.0: release all bitmaps and open them again (measured: then equal to the scene that never left gamma mode)
		local acik = for b in (getClassInstances Bitmaptexture) where b.bitmap != undefined and (doesFileExist b.filename) collect #(b, b.filename, b.bitmap.gamma)
		for q in acik do q[1].bitmap = undefined
		freeSceneBitmaps(); gc light:true
		for q in acik do q[1].bitmap = openBitMap q[2] gamma:q[3]
		akLog ("UYARI RENK YONETIMI: sahne " + kip + " kipinde kayitli, butun asamalar gama 2.2 kipinde yapilir; bu kipte cizilmis bitmis resimler baska gorunur (referans\\ton.md, bolum 3)")
	)
	if (matchPattern ((classOf renderers.current) as string) pattern:"Corona*") == false do throw ("SAHNENIN CIZICISI CORONA DEGIL: " + (classOf renderers.current) as string)
	if units.SystemType != #centimeters do akLog ("UYARI sistem birimi cm degil: " + units.SystemType as string + " (olculer cm sayilir)")
)
-- returns #(geometry to export, names skipped by pattern, hidden or not renderable, without material)
fn akNesneler = (
	local r = #(#(), #(), #(), #())
	for o in objects where (superClassOf o) == GeometryClass or (superClassOf o) == Shape do (
		if akUyar o.name PR_ATLA then append r[2] o.name
		else if o.isHidden or not o.renderable or not o.primaryVisibility or o.layer.isHidden or not o.layer.renderable then append r[3] o.name
		else if (superClassOf o) == Shape and not (try ( o.render_renderable ) catch ( false )) then append r[3] o.name -- helper lines
		else if (classOf o) == Targetobject then append r[3] o.name
		else if o.material == undefined then append r[4] o.name
		else append r[1] o
	)
	AK_NES = r[1]; AK_NESAD = #()
	for o in AK_NES do ( local ad = o.name, k = 1; while (findItem AK_NESAD ad) > 0 do ( k += 1; ad = o.name + "#" + k as string ); append AK_NESAD ad )
	r
)
fn akAd o = ( local i = findItem AK_NES o; if i > 0 then AK_NESAD[i] else o.name ) -- name in ham\sahne.json: equal names get #2, #3 ...
fn akMalNo m = ( -- 0-based number; equal names get #2, #3 ...
	if m == undefined do return -1
	local i = findItem AK_MAL m
	if i == 0 do (
		append AK_MAL m; i = AK_MAL.count
		local ad = m.name, k = 1
		while (findItem AK_ADLAR ad) > 0 do ( k += 1; ad = m.name + "#" + k as string )
		append AK_ADLAR ad
	)
	i - 1
)
fn akMalListe m = ( -- "5" or, for a multi-material, one number per face ID from 1 up
	if (classOf m) != Multimaterial do return (akMalNo m) as string
	local s = "", en = 0
	for i = 1 to m.materialIDList.count do en = amax en m.materialIDList[i]
	for id = 1 to en do ( local k = findItem m.materialIDList id; if k == 0 do k = 1 + (mod (id - 1) m.materialList.count) as integer; s += (if id > 1 then "," else "") + (akMalNo m.materialList[k]) as string )
	s
)