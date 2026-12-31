-- Prints class names, property names and default values of the installed renderer, so nothing has to be written from memory.
--   & max_is.ps1 -Kok D:\is -K A -Job incele.ms -Log D:\is\incele.txt -Sec 120                              every class that matches *Corona* (long, search it)
--   ... -Deger @{IN_DESEN='CoronaLight*'}                          only matching classes;  @('*Physical*','Corona*Mod') = several patterns
--   ... -Deger @{IN_RENDERCI=$true}                                current renderer only: every property with its value (denoiser, passes, colour mapping)
--   ... -Deger @{IN_SAHNE='D:/is/x.max'; IN_RENDERCI=$true}        the same for the renderer stored in a scene (the scene is loaded, never saved)
--   ... -Deger @{IN_NESNE='Lamba*'}                                nodes of the open scene: class, properties, modifiers, material
-- Render elements are not called Corona...: ask for 'CShading*', 'CGeometry*', 'CEssential*'. The physical material shows up as _CoronaPhysicalMtl.
-- Makes one object of every class in the open session and deletes it again: do not run it in a session with unsaved work.
global WK_LOG, IN_DESEN, IN_RENDERCI, IN_SAHNE, IN_NESNE
fn inYaz s = ( local f = if doesFileExist WK_LOG then (openFile WK_LOG mode:"at") else (createFile WK_LOG encoding:#utf8); format "%\n" s to:f; close f )
fn inUygun ad = ( local v = false; for d in IN_DESEN while not v do v = matchPattern ad pattern:d; v )
fn inKisa v = ( local s = try ( v as string ) catch ( "?" ); if s.count > 110 do s = (substring s 1 110) + "..."; s )
fn inOzellik o girinti = (
	local adlar = try ( getPropNames o ) catch ( #() ), say = 0
	for p in adlar do (
		local v = try ( inKisa (getProperty o p) ) catch ( "(okunamadi)" )
		inYaz (girinti + (p as string) + " = " + v); say += 1
	)
	if say == 0 do inYaz (girinti + "(getPropNames bos; showProperties: " + (try ( local ss = stringstream ""; showProperties o to:ss; substituteString (ss as string) "\n" " ; " ) catch ( "yok" )) + ")")
	say
)
-- operators of Corona's tone mapping hang on each other like a chain
fn inTon cr = (
	if isProperty cr #colorMap_pipeline do (
		local p = cr.colorMap_pipeline, i = 0
		while p != undefined and i < 40 do (
			i += 1; inYaz ("  ton islemi " + (i as string) + ": " + ((classOf p) as string)); inOzellik p "      "
			p = try ( p.colorMappingOperator_nextOperator ) catch ( undefined )
		)
	)
)
fn inBasla = (
	if WK_LOG == undefined or WK_LOG == "" do throw "incele.ms: -Log gerekli"
	deleteFile WK_LOG
	if IN_DESEN == undefined do IN_DESEN = #("*Corona*")
	if classOf IN_DESEN == String do IN_DESEN = #(IN_DESEN)
	inYaz ("3ds Max " + ((maxVersion())[1] as string) + " | kurulu renderer'lar: " + (RendererClass.classes as string))
	if IN_SAHNE != undefined do inYaz ("sahne: " + IN_SAHNE + " yuklendi: " + ((loadMaxFile IN_SAHNE quiet:true useFileUnits:true) as string))
	if IN_RENDERCI == true do (
		-- a fresh batch session has the scanline renderer; take the wanted one unless a scene brought its own
		if IN_SAHNE == undefined and not (inUygun ((classOf renderers.current) as string)) do for c in RendererClass.classes where inUygun (c as string) do renderers.current = c()
		local cr = renderers.current
		inYaz ("== suanki renderer: " + ((classOf cr) as string)); inOzellik cr "  "; inTon cr
		return true
	)
	if IN_NESNE != undefined do (
		for o in objects where matchPattern o.name pattern:IN_NESNE do (
			inYaz ("== " + o.name + " | " + ((classOf o) as string) + " | malzeme " + (inKisa o.material)); inOzellik o "  "
			for m in o.modifiers do ( inYaz ("  -- degistirici " + m.name + " | " + ((classOf m) as string)); inOzellik m "    " )
		)
		return true
	)
	-- constants in the global name space (enumerations, functions) help when a class name is not known
	local ss = stringstream ""; try ( apropos (substituteString (IN_DESEN[1] as string) "*" "") to:ss ) catch ()
	inYaz ("== global adlar\n" + (ss as string))
	local gruplar = #(#("renderer", RendererClass), #("malzeme", Material), #("harita", TextureMap), #("isik", Light), #("kamera", Camera), #("geometri", GeometryClass), #("yardimci", Helper), #("degistirici", Modifier), #("render elemani", RenderElement), #("pisirme elemani", BakeElement), #("atmosfer", Atmospheric))
	for g in gruplar do (
		local sinif = try ( g[2].classes ) catch ( #() )
		for c in sinif where inUygun (c as string) do (
			local o = try ( c() ) catch ( undefined )
			inYaz ("== " + g[1] + " | " + (c as string) + (if o == undefined then " | OLUSTURULAMADI" else ""))
			if o != undefined do ( inOzellik o "  "; if isValidNode o do try ( delete o ) catch () )
		)
	)
	true
)
with undo off ( with redraw off ( inBasla() ) )
inYaz "BITTI"
