-- Corona's own geometry elements (shading normal, face normal, uv) for some views; aov.ps1 compares them with <Kok>\ham. Values: AO_NESNE = object names to look at from close by.
global WK_KOK, WK_JOB, AO_NESNE
fileIn ((getFilenamePath WK_JOB) + "sahne_ortak.ms")
global AO = WK_KOK + "olcum\\aktarim\\", aoCam, aoRen, aoIs, aoS, aoYon
fn aoS p = ( formattedPrint p.x format:".9g" + " " + formattedPrint p.y format:".9g" + " " + formattedPrint p.z format:".9g" )
fn aoCam nm goz hedef fv = ( local o = Freecamera fov:fv, f = normalize (hedef - goz), r = normalize (cross f [0,0,1]); o.transform = matrix3 r (cross r f) (-f) goz; o.name = nm; o )
fn aoYon o c r = ( -- free side of the object: a fixed direction may end behind a wall
	local en = 0.0, yon = [0.7,-0.6,0.45]
	for a = 0 to 315 by 45 do for e in #(25, 0, -25) do (
		local d = [cos a * cos e, sin a * cos e, sin e], uz = r * 1.6, l = intersectRayScene (ray c d)
		for q in l where q[1] != o and not q[1].isHidden do uz = amin uz (0.9 * distance c q[2].pos)
		if uz > en do ( en = uz; yon = d )
	)
	yon * en
)
fn aoRen cam ad = (
	local re = maxOps.GetCurRenderElementMgr(), i = 0, t = cam.transform
	re.removeAllRenderElements()
	for c in #(CGeometry_NormalsShading, CGeometry_NormalsGeometry, CGeometry_UvwCoords) do (
		local e = c(); try ( e.filter = false ) catch () -- without this the edge pixels are mixed
		re.addRenderElement e; re.SetRenderElementFilename i (AO + ad + "_" + #("nsh","ngeo","uvw")[i + 1] + ".exr"); i += 1
	)
	re.SetElementsActive true
	render camera:cam outputWidth:640 outputHeight:360 outputFile:(AO + ad + "_renk.exr") vfb:off quiet:true progressBar:false
	akLog ("aov " + ad + "|" + aoS t.row1 + "|" + aoS t.row2 + "|" + aoS (-t.row3) + "|" + aoS t.row4 + "|" + formattedPrint cam.fov format:".9g" + "|" + (if cam.clipManually then formattedPrint cam.nearclip format:".9g" else "0"))
)
fn aoIs = (
	akYukle(); makeDir AO all:true
	local cr = renderers.current, n = 0
	cr.progressive_passLimit = 6; cr.denoise_filterType = 0
	for c in cameras where (superClassOf c) == camera and matchPattern c.name pattern:PR_KAMERA and n < 3 do ( n += 1; aoRen c ("aov_kam" + n as string) )
	for i = 1 to AO_NESNE.count do (
		local o = getNodeByName AO_NESNE[i]
		if o == undefined then akLog ("nesne yok " + AO_NESNE[i]) else ( local c = (o.min + o.max) / 2.0, r = amax 3.0 (distance o.min o.max); aoRen (aoCam "AOV_Yakin" (c + aoYon o c r) c 45) ("aov_nesne" + i as string) )
	)
	akLog "BITTI"
)
if AO_NESNE == undefined do AO_NESNE = #()
aoIs()