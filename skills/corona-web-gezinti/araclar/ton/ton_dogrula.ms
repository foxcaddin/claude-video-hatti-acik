-- Test chart for ton_dogrula.ps1: 192 self-lit patches in front of a scene camera, rendered once linear and once with the camera's own colour mapping. Does not save the scene.
global WK_KOK, WK_JOB
fileIn ((getFilenamePath WK_JOB) + "..\\aktar\\sahne_ortak.ms")
global tdBoru, tdIs, TD_KAM = #()
fn tdBoru p = ( -- operators of a pipeline as text, exposure separately
	local s = "", ev = 0.0
	while p != undefined do (
		s += (classOf p) as string + "[" + (if p.colorMappingOperator_enabled then "on" else "off")
		for q in getPropNames p where not matchPattern (q as string) pattern:"*nextOperator" and not matchPattern (q as string) pattern:"*_id" and not matchPattern (q as string) pattern:"*_enabled" and not matchPattern (q as string) pattern:"*_opacity" do s += " " + (substituteString (q as string) "colorMappingOperator_" "") + "=" + (getProperty p q) as string
		s += "] "
		if isProperty p #colorMappingOperator_simpleExposure do ev = p.colorMappingOperator_simpleExposure
		p = (try ( p.colorMappingOperator_nextOperator ) catch ( undefined ))
	)
	#(s, ev)
)
fn tdIs = (
	akYukle()
	local cr = renderers.current, w = 320, h = 240, nx = 16, ny = 12
	TD_KAM = for c in cameras where (superClassOf c) == camera and matchPattern c.name pattern:PR_KAMERA collect c
	delete (for o in objects where (findItem TD_KAM o) == 0 collect o)
	cr.progressive_passLimit = 2; cr.denoise_filterType = 0; useEnvironmentMap = false; backgroundColor = color 0 0 0
	local mm = Multimaterial numsubs:(nx * ny); seed 1717
	for i = 1 to nx * ny do ( local m = CoronaLightMtl(), g = 2.0 ^ (random -9.0 7.0), k = [random 0.0 1.0, random 0.0 1.0, random 0.0 1.0], b = amax 0.05 (amax k.x (amax k.y k.z)); if (mod i 4) == 0 do k = [b, b, b]; m.emitLight = false; m.intensity = g; m.color = color (255.0 * k.x / b) (255.0 * k.y / b) (255.0 * k.z / b); mm.materialList[i] = m )
	local n = 0
	for c in TD_KAM where n < 3 do (
		n += 1; local t = c.transform, u = 20.0, gen = 2.0 * u * tan (c.fov / 2.0), p = Plane width:gen length:(gen * h / w) widthsegs:nx lengthsegs:ny
		if c.clipManually do u = c.nearclip + 20.0
		convertToMesh p; for f = 1 to getNumFaces p do setFaceMatID p f (1 + (f - 1) / 2)
		p.material = mm; p.transform = matrix3 t.row1 t.row2 t.row3 (t.row4 - t.row3 * u)
		local md = undefined, ov = false, b
		for q in c.modifiers where (classOf q) == CoronaCameraMod do md = q
		b = tdBoru (if md != undefined and md.colorMappingOverride then md.colorMappingPipeline else cr.colorMap_pipeline)
		akLog ("KAM|" + c.name + "|" + b[2] as string + "|" + b[1])
		if md != undefined do ( ov = md.colorMappingOverride; md.colorMappingOverride = false )
		cr.colorMap_enabled = false
		local bl = render camera:c outputwidth:w outputheight:h vfb:false quiet:true outputHDRbitmap:true
		cr.colorMap_enabled = true; if md != undefined do md.colorMappingOverride = ov
		local bt = render camera:c outputwidth:w outputheight:h vfb:false quiet:true outputHDRbitmap:true -- float: the 8 bit conversion of 3ds Max alone is off by up to 1.5 steps (dark values cut, bright ones raised)
		bt.filename = WK_KOK + "olcum\\ton\\levha_" + n as string + ".png"; save bt
				for j = 0 to ny - 1 do for i = 0 to nx - 1 do ( local x = i * 20 + 10, y = j * 20 + 10, v = (getPixels bl [x, y] 1 linear:true)[1], q = (getPixels bt [x, y] 1 linear:true)[1]; akLog ("P|" + n as string + "|" + x as string + "|" + y as string + "|" + formattedPrint (v.r / 255.0) format:".9g" + "|" + formattedPrint (v.g / 255.0) format:".9g" + "|" + formattedPrint (v.b / 255.0) format:".9g" + "|" + formattedPrint q.r format:".9g" + "|" + formattedPrint q.g format:".9g" + "|" + formattedPrint q.b format:".9g") )
		close bl; close bt; delete p
	)
	akLog "BITTI"
)
tdIs()