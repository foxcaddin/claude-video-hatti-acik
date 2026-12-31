-- Linear reference pictures of the scene cameras for referans.ps1: beauty and shading parts as raw EXR in <Kok>\veri\ref. Does not save the scene.
-- Colour mapping stays ON with every operator but exposure off (akDogrusal): only then are the parts free of the tone curve AND rendered with the camera's exposure (Corona clamps bright samples after exposure).
-- Elements are written linear and unclamped only by "max quick render" with a file name; "render camera:" clamps them at 1.
global WK_KOK, WK_JOB, RF_GECIS, RF_OLCEK, RF_KAMERA
fileIn ((getFilenamePath WK_JOB) + "..\\aktar\\sahne_ortak.ms")
global HR = WK_KOK + "veri\\ref\\", rfOge, rfCiz, rfIs, rfAlb
fn rfOge nm lst = ( local e = CShading_Components(); for q in #(#addDirectDiffuse, #addDirectReflect, #addDirectRefract, #addDirectTranslucency, #addIndirectDiffuse, #addIndirectReflect, #addIndirectRefract, #addIndirectTranslucency, #addEmission, #addDirectVolumetrics, #addIndirectVolumetrics) do setProperty e q ((findItem lst q) > 0); e.elementName = nm; e.useDenoise = true; e )
fn rfAlb = ( local e = CShading_SourceColor(); e.which = 0; e.elementName = "alb"; e )
fn rfCiz cam w h ana ogeler ps = (
	local rm = maxOps.GetCurRenderElementMgr(), i = 0
	rm.removeAllRenderElements(); rm.setElementsActive true
	for q in ogeler do ( rm.addRenderElement q[1]; rm.setRenderElementFilename i q[2]; deleteFile q[2]; i += 1 )
	deleteFile ana; renderers.current.progressive_passLimit = ps; viewport.setCamera cam
	rendOutputFilename = ana; rendSaveFile = true; rendShowVFB = false; renderWidth = w; renderHeight = h; rendTimeType = 1
	max quick render
	rendSaveFile = false; rm.removeAllRenderElements()
)
fn rfIs = (
	akYukle(); makeDir HR all:true
	local w = (PR_EN * RF_OLCEK) as integer, h = (PR_BOY * RF_OLCEK) as integer
	for c in (for c in cameras where (superClassOf c) == camera and matchPattern c.name pattern:RF_KAMERA collect c) do (
		local t0 = timeStamp(), n = c.name, md = undefined, ev
		for q in c.modifiers where (classOf q) == CoronaCameraMod do md = q
		renderers.current.colorMap_enabled = true -- a camera override wins over the renderer settings: change the pipeline that is really used
		local r = akDogrusal (if md != undefined and md.colorMappingOverride then md.colorMappingPipeline else renderers.current.colorMap_pipeline) undefined; ev = r[1]; if r[3] != 1 do akLog ("UYARI " + n + ": renk eslemesinde " + r[3] as string + " pozlama adimi var, 1 olmali")
		rfCiz c w h (HR + "lin_" + n + ".exr") #(
			#(rfOge "dif" #(#addDirectDiffuse, #addIndirectDiffuse), HR + "dif_" + n + ".exr"),
			#(rfOge "yan" #(#addDirectReflect, #addIndirectReflect), HR + "yan_" + n + ".exr"),
			#(rfOge "kir" #(#addDirectRefract, #addIndirectRefract), HR + "kir_" + n + ".exr"),
			#(rfOge "gec" #(#addDirectTranslucency, #addIndirectTranslucency), HR + "gec_" + n + ".exr"),
			#(rfOge "isi" #(#addEmission), HR + "isi_" + n + ".exr"),
			#(rfAlb(), HR + "alb_" + n + ".exr")) RF_GECIS
		akLog ("REF|" + n + "|" + formattedPrint (ev as float) format:".9g" + "|" + (akSure t0) as string)
	)
	akLog "BITTI"
)
rfIs()
