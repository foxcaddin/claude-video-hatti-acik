-- Scene library for scripted 3ds Max + Corona interiors. Copied to <scene>\scripts\00_sahne_lib.ms by sahne_kur.ps1; loaded first by build.ms.
-- Units cm. Axes: x east, y north, z up. Every object gets a name with number, a material and the current layer (coLayer).
-- Boxes and walls   bx x1 x2 y1 y2 z1 z2 "Ad" M r:0.4 uv:60          box by its limits; r = rounded edge, uv = real size of the texture in cm
--                   wx x1 x2 y1 y2 z1 z2 "Ad" M holes:#(#(a1,a2,b1,b2))   wall along x, holes in (x,z); a hole that touches the floor becomes a door notch
--                   wy ...                                           wall along y, holes in (y,z)        sl pts z1 z2 "Ad" M holes:#(pts)  slab from [x,y] points
--                   exX pts x1 x2 / exY pts y1 y2                    profile (y,z) along x / (x,z) along y
-- Round things      cy a b r "Ad" M r2:                              cylinder or cone from point a to b
--                   wr pts d "Ad" M r:0 closed: rw:                  cable, tube, rail along points (r = bend radius, rw = flat profile width)
--                   rv prof c "Ad" M                                 lathe: profile #([radius,z],...) from the bottom outside up and inside down
--                   coPad pts hw0 hw1 t0 t1 rc dish "Ad" M           cushion along a (y,z) centre line
-- Planes            vp c w h n "Ad" M  upright picture facing n (0-1 UV)     hp c w l "Ad" M  lying picture
-- Many parts        coMerge #(parts) "Ad"  one mesh + multi material, pivot in the world origin; build furniture around [0,0,0], then coPut o c angle / coInst o c angle
-- Library models    coLoad "Ad" M sc:[1,1,1]  loads modeller\Ad.max (made by model_hazirla.ms); M = one material or a list in material-id order
-- UV                coUV o size, coWoodUV o grainAxis size ou ov, coUVKaydir o [du,dv,0]
-- Materials         mk "Ad" (color r g b) roughness (sRGB colour), mkMetal, mkTex "Ad" "map.jpg" rough, mkKumas (colour + scanned normal map), mkCam, mkFilm, mkGlow, mkAyri
-- Light and camera  coRectLight c w h n power "Ad", coDiscLight, coCam "Ad" pos yaw pitch roll focalPx ev:, coEV, coRender, coPlan
-- Steps             coRun "Step" function: try/catch, one log line with object count and seconds, error counter CO_HATA
global CO_ROOT, CO_MAPS, CO_LOGFILE, CO_LAYER, CO_OUT, CO_KARE, CO_SURUM, CO_HATA, CO_ADLAR, CO_BASLA

fn coLog s = (
	if CO_LOGFILE != undefined and CO_LOGFILE != "" do (
		local fs = if doesFileExist CO_LOGFILE then (openFile CO_LOGFILE mode:"at") else (createFile CO_LOGFILE encoding:#utf8) -- openFile would create a missing file itself, in the Windows code page
		if fs != undefined do ( format "%\n" s to:fs; close fs )
	)
	format "%\n" s
)
fn coSure t0 = ( local d = timeStamp() - t0; while d < 0 do d += 86400000; d / 1000.0 ) -- timeStamp() starts again at midnight
fn coRun nm f = (
	local t0 = timeStamp(), n0 = objects.count
	if CO_HATA == undefined do CO_HATA = 0
	if f == undefined then ( CO_HATA += 1; coLog ("HATA " + nm + " | boyle bir islev yok (adi yanlis ya da dosyasi yuklenmedi)") )
	else (
		try ( f(); coLog ("OK   " + nm + " | nesne " + (objects.count - n0) as string + " | " + (coSure t0) as string + " sn") )
		catch (
			local h = getCurrentException(), y = ""
			try ( y = " | " + (filenameFromPath (getErrorSourceFileName())) + " satir " + ((getErrorSourceFileLine()) as integer) as string ) catch ()
			CO_HATA += 1; coLog ("HATA " + nm + " | " + h + y)
		)
	)
)
fn coLayer nm = (
	local l = LayerManager.getLayerFromName nm
	if l == undefined do l = LayerManager.newLayerFromName nm
	CO_LAYER = l
	l
)
fn coReg o nm mt = (
	o.name = uniqueName (nm + "_") numDigits:2
	if mt != undefined do o.material = mt
	if CO_LAYER != undefined do CO_LAYER.addNode o
	o
)
-- box projection in real size: s = texture width in cm, sv = other size along local Z, sl = other size along local Y
fn coUV o s sv:0 sl:0 = (
	local m = Uvwmap maptype:4
	addModifier o m
	m.width = s; m.length = (if sl > 0 then sl else s); m.height = (if sv > 0 then sv else s)
	o
)
-- rounded box: big flat faces keep their own normal, only the edge strips are smoothed (no bent reflections on glossy doors)
fn coDuzle o = (
	convertToMesh o
	for f = 1 to (getNumFaces o) do ( local n = getFaceNormal o f; setFaceSmoothGroup o f (if (amax #(abs n.x, abs n.y, abs n.z)) > 0.9999 then 0 else 1) )
	update o
	o
)
fn bx x1 x2 y1 y2 z1 z2 nm mt r:0 uv:0 uvv:0 seg: = (
	local o, w = abs (x2 - x1), l = abs (y2 - y1), h = abs (z2 - z1), c = [(x1 + x2) / 2.0, (y1 + y2) / 2.0, amin #(z1, z2)]
	if r > 0 then (
		o = ChamferBox width:w length:l height:h fillet:(amin #(r, w * 0.45, l * 0.45, h * 0.45)) pos:c
		o.Fillet_Segments = 2
		if seg == unsupplied then coDuzle o else ( o.Length_Segments = seg.x; o.Width_Segments = seg.y )
	) else o = Box width:w length:l height:h pos:c
	coReg o nm mt
	if uv > 0 do coUV o uv sv:uvv
	o
)
fn cy a b r nm mt sides:24 r2:-1 = (
	local o, d = normalize (b - a), h = distance a b
	if r2 >= 0 then o = Cone radius1:r radius2:r2 height:h sides:sides heightsegs:1 dir:d pos:a
	else o = Cylinder radius:r height:h sides:sides heightsegs:1 dir:d pos:a
	coReg o nm mt
)
fn coCmp u v = ( if u[1] < v[1] then -1 else if u[1] > v[1] then 1 else 0 )
-- outer rectangle + holes #(a1,a2,b1,b2); holes that touch the bottom become notches (doors)
fn coLoops a1 a2 b1 b2 holes = (
	local outer = #([a1, b1, 0]), inner = #(), notch = #()
	for q in holes do (
		if q[3] <= b1 + 0.01 then append notch q
		else append inner #([q[1], q[3], 0], [q[2], q[3], 0], [q[2], q[4], 0], [q[1], q[4], 0])
	)
	qsort notch coCmp
	for q in notch do ( append outer [q[1], b1, 0]; append outer [q[1], q[4], 0]; append outer [q[2], q[4], 0]; append outer [q[2], b1, 0] )
	append outer [a2, b1, 0]; append outer [a2, b2, 0]; append outer [a1, b2, 0]
	join #(outer) inner
)
fn coExtr loops tm amt nm mt uv:0 uvl:0 = (
	local s = SplineShape()
	for q in loops do (
		local k = addNewSpline s
		for g in q do addKnot s k #corner #line g
		close s k
	)
	updateShape s
	addModifier s (Extrude amount:amt)
	s.transform = tm
	coReg s nm mt
	if uv > 0 do coUV s uv sl:uvl
	s.pivot = s.center
	s
)
-- wall along x / wall along y / horizontal slab
fn wx x1 x2 y1 y2 z1 z2 nm mt holes:#() uv:0 uvl:0 = coExtr (coLoops x1 x2 z1 z2 holes) (matrix3 [1,0,0] [0,0,1] [0,-1,0] [0,y2,0]) (y2 - y1) nm mt uv:uv uvl:uvl
fn wy x1 x2 y1 y2 z1 z2 nm mt holes:#() uv:0 uvl:0 = coExtr (coLoops y1 y2 z1 z2 holes) (matrix3 [0,1,0] [0,0,1] [1,0,0] [x1,0,0]) (x2 - x1) nm mt uv:uv uvl:uvl
fn sl pts z1 z2 nm mt uv:0 holes:#() = (
	local ls = #(for g in pts collect [g.x, g.y, 0])
	for q in holes do append ls (for g in q collect [g.x, g.y, 0])
	coExtr ls (matrix3 [1,0,0] [0,1,0] [0,0,1] [0,0,z1]) (z2 - z1) nm mt uv:uv
)
-- (y,z) profile along x, (x,z) profile along y
fn exX pts x1 x2 nm mt uv:0 = coExtr #(for g in pts collect [g.x, g.y, 0]) (matrix3 [0,1,0] [0,0,1] [1,0,0] [x1,0,0]) (x2 - x1) nm mt uv:uv
fn exY pts y1 y2 nm mt uv:0 = coExtr #(for g in pts collect [g.x, g.y, 0]) (matrix3 [1,0,0] [0,0,1] [0,-1,0] [0,y2,0]) (y2 - y1) nm mt uv:uv
fn coCirc cx cy_ r n = ( for i = 0 to n - 1 collect [cx + r * cos (360.0 * i / n), cy_ + r * sin (360.0 * i / n), 0] )
-- path with rounded corners
fn coRound pts r closed = (
	local res = #(), n = pts.count
	for i = 1 to n do (
		if (i > 1 or closed) and (i < n or closed) then (
			local a = pts[if i == 1 then n else i - 1], b = pts[i], c = pts[if i == n then 1 else i + 1]
			local qa = amin #(r, 0.48 * (distance a b)), qc = amin #(r, 0.48 * (distance b c))
			local p0 = b + qa * (normalize (a - b)), p1 = b + qc * (normalize (c - b))
			for k = 0 to 5 do ( local t = k / 5.0; append res (((1 - t) * (1 - t)) * p0 + (2 * t * (1 - t)) * b + (t * t) * p1) )
		) else append res pts[i]
	)
	res
)
fn wr pts d nm mt r:0 sides:12 closed:false rw:0 = (
	local q = (if r > 0 then coRound pts r closed else pts)
	local s = SplineShape pos:q[1]
	addNewSpline s
	for k in q do addKnot s 1 #corner #line k
	if closed do close s 1
	updateShape s
	s.render_renderable = true; s.render_displayRenderMesh = true
	if rw > 0 then ( s.render_rectangular = true; s.render_length = d; s.render_width = rw )
	else ( s.render_thickness = d; s.render_sides = sides )
	coReg s nm mt
)
-- smooths a lathe profile (Catmull-Rom), for soft shapes
fn coEgri p n:6 = (
	local r = #()
	for i = 1 to p.count - 1 do (
		local a = p[amax #(1, i - 1)], b = p[i], c = p[i + 1], d = p[amin #(p.count, i + 2)]
		for j = 0 to n - 1 do (
			local t = j / (n as float), q = 0.5 * ((2.0 * b) + (c - a) * t + (2.0 * a - 5.0 * b + 4.0 * c - d) * (t * t) + (3.0 * b - a - 3.0 * c + d) * (t * t * t))
			append r [amax #(0.0, q.x), amax #(0.0, q.y)]
		)
	)
	append r p[p.count]
	r
)
-- lathe: prof = #([r,z],...) from the bottom outwards, up, then inwards
fn rv prof c nm mt segs:32 sm:40 sx:1.0 sy:1.0 = (
	local vv = #(), ff = #(), n = prof.count
	for i = 1 to n do for j = 0 to segs - 1 do ( local a = 360.0 * j / segs; append vv [sx * prof[i].x * cos a, sy * prof[i].x * sin a, prof[i].y] )
	for i = 1 to n - 1 do for j = 0 to segs - 1 do (
		local j2 = (if j == segs - 1 then 0 else j + 1), a = (i - 1) * segs + j + 1, b = (i - 1) * segs + j2 + 1, c2 = i * segs + j2 + 1, d = i * segs + j + 1
		append ff [a, b, c2]; append ff [a, c2, d]
	)
	local o = mesh vertices:vv faces:ff
	meshop.weldVertsByThreshold o #{1..o.numverts} 0.001
	meshop.deleteIsoVerts o
	meshop.autoSmooth o #{1..o.numfaces} sm
	update o
	o.pos = c
	coReg o nm mt
)
-- upright plane facing n (0-1 UV)
fn vp c w h n nm mt = (
	local o = Plane width:w length:h lengthsegs:1 widthsegs:1
	o.transform = matrix3 (normalize (cross [0,0,1] n)) [0,0,1] n c
	coReg o nm mt
)
fn hp c w l nm mt a:0 = (
	local o = Plane width:w length:l lengthsegs:1 widthsegs:1
	o.transform = (rotateZMatrix a) * (transMatrix c)
	coReg o nm mt
)
-- parts -> one mesh + multi material (parts that already have a multi material keep their sub-materials); pivot = world origin
fn coMerge arr nm = (
	local mats = #(), a = Box length:0.01 width:0.01 height:0.01 pos:[0,0,0]
	convertToMesh a
	for o in arr do (
		local mt = o.material, cok = (classOf mt) == Multimaterial
		if not cok do appendIfUnique mats mt
		convertToMesh o
		for f = 1 to o.numfaces do (
			local q = mt
			if cok do ( q = mt.materialList[1 + (mod ((getFaceMatID o f) - 1) mt.numsubs) as integer]; appendIfUnique mats q )
			setFaceMatID o f (findItem mats q)
		)
		update o
	)
	for o in arr do meshop.attach a o attachMat:#neither condenseMat:false
	meshop.deleteFaces a #{1..12}
	update a
	if mats.count == 1 then a.material = mats[1]
	else (
		local mm = Multimaterial numsubs:mats.count
		mm.name = nm + "_multi"
		for i = 1 to mats.count do mm.materialList[i] = mats[i]
		a.material = mm
	)
	a.name = uniqueName (nm + "_") numDigits:2
	if CO_LAYER != undefined do CO_LAYER.addNode a
	a
)
fn coPut o c ang = ( o.transform = (rotateZMatrix ang) * (transMatrix c); o )
fn coInst o c ang = (
	local k = instance o
	k.name = uniqueName ((trimRight o.name "0123456789") as string) numDigits:2
	k.transform = (rotateZMatrix ang) * (transMatrix c)
	if CO_LAYER != undefined do CO_LAYER.addNode k
	k
)
-- library model: loads the clean one-object file made by model_hazirla.ms. mt = one material or a list in material-id order, sc = scale per axis
fn coLoad nm mt sc:[1,1,1] lbl: = (
	local p = CO_ROOT + "modeller\\" + nm + ".max"
	if not (doesFileExist p) do ( CO_HATA += 1; coLog ("EKSIK MODEL " + p); return undefined )
	clearSelection()
	mergeMaxFile p #select #autoRenameDups #useSceneMtlDups quiet:true
	local o = selection[1]
	if o == undefined do ( CO_HATA += 1; coLog ("BOS MODEL " + p); return undefined )
	clearSelection()
	if sc != [1,1,1] do (
		local n = getNumVerts o
		for i = 1 to n do ( local q = getVert o i; setVert o i [q.x * sc.x, q.y * sc.y, q.z * sc.z] )
		if (sc.x * sc.y * sc.z) < 0 do meshop.flipNormals o #{1..(getNumFaces o)}
		update o
	)
	local m = mt
	if (classOf mt) == Array do (
		m = Multimaterial numsubs:mt.count
		m.name = nm + "_multi"
		for i = 1 to mt.count do m.materialList[i] = mt[i]
	)
	coReg o (if lbl == unsupplied then nm else lbl) m
	o
)
-- shifts a texture on the mesh (UVW Map has no reachable gizmo in batch mode)
fn coUVKaydir o d = ( convertToMesh o; for i = 1 to getNumTVerts o do setTVert o i ((getTVert o i) + d); update o; o )
-- wood: every face gets the grain along axis g (1 x, 2 y, 3 z), s = real size of the texture in cm, ou/ov = offset so that parts differ
fn coWoodUV o g s ou ov = (
	convertToMesh o
	local nf = getNumFaces o, ax = #([1,0,0], [0,1,0], [0,0,1])
	setNumTVerts o (nf * 3)
	buildTVFaces o
	for f = 1 to nf do (
		local fc = getFace o f
		local p = #(getVert o (fc.x as integer), getVert o (fc.y as integer), getVert o (fc.z as integer))
		local n = cross (p[2] - p[1]) (p[3] - p[1])
		local a = #(abs n.x, abs n.y, abs n.z), k = 1
		if a[2] > a[k] do k = 2
		if a[3] > a[k] do k = 3
		local ua = g, va = 1
		if k == g do ua = (if g == 1 then 2 else 1)
		for i = 1 to 3 do if i != k and i != ua do va = i
		for i = 1 to 3 do setTVert o ((f - 1) * 3 + i) [(dot p[i] ax[ua]) / s + ou, (dot p[i] ax[va]) / s + ov, 0]
		setTVFace o f ((f - 1) * 3 + 1) ((f - 1) * 3 + 2) ((f - 1) * 3 + 3)
	)
	update o
	o
)
-- cushion: pts = (y,z) centre line, hw0/hw1 half width and t0/t1 thickness at start/end, rc corner radius, dish = how far the sides curve forward
fn coPad pts hw0 hw1 t0 t1 rc dish nm mt = (
	local q = #(), np = pts.count
	for i = 1 to np - 1 do (
		local p0 = pts[amax (i - 1) 1], p1 = pts[i], p2 = pts[i + 1], p3 = pts[amin (i + 2) np]
		for k = 0 to 7 do (
			local u = k / 8.0
			append q ((p1 * 2.0 + (p2 - p0) * u + (p0 * 2.0 - p1 * 5.0 + p2 * 4.0 - p3) * (u * u) + (p1 * 3.0 - p0 - p2 * 3.0 + p3) * (u * u * u)) * 0.5)
		)
	)
	append q pts[np]
	local len = #(0.0)
	for i = 2 to q.count do append len (len[i - 1] + distance q[i] q[i - 1])
	local tot = len[q.count]
	fn padAt q len d = ( local i = 1; while i < q.count - 1 and len[i + 1] < d do i += 1; local w = (d - len[i]) / (amax (len[i + 1] - len[i]) 0.0001); q[i] + (q[i + 1] - q[i]) * w )
	local ed = #(0.0, 0.2, 0.6, 1.2, 2.0, 3.2, 5.0, 7.5), sv = #()
	for d in ed do append sv d
	for k = 1 to 13 do append sv (7.5 + (tot - 15.0) * k / 14.0)
	for i = ed.count to 1 by -1 do append sv (tot - ed[i])
	local ex = #(0.0, 0.2, 0.6, 1.2, 2.0, 3.2)
	local nv = ex.count * 2 + 5, vA = #(), vB = #(), ff = #()
	for d in sv do (
		local c = padAt q len d, a = padAt q len (amax (d - 0.6) 0.0), b = padAt q len (amin (d + 0.6) tot)
		local tg = normalize (b - a), nn = [tg.y, -tg.x, 0], s = d / tot, eg = amin d (tot - d)
		local ins = (if eg < rc then rc - sqrt (rc * rc - (rc - eg) * (rc - eg)) else 0.0)
		local hw = hw0 + (hw1 - hw0) * s - ins, tt = t0 + (t1 - t0) * s
		if eg < 2.2 do tt *= sqrt (amax 0.0 (1.0 - ((2.2 - eg) / 2.2) ^ 2))
		for j = 1 to nv do (
			local x = (if j <= ex.count then -hw + ex[j] else if j > nv - ex.count then hw - ex[nv - j + 1] else -hw + 3.2 + (2.0 * hw - 6.4) * (j - ex.count) / (nv - 2.0 * ex.count + 1.0))
			local dx = hw - abs x, tk = tt
			if dx < 2.2 do tk *= sqrt (amax 0.0 (1.0 - ((2.2 - dx) / 2.2) ^ 2))
			tk = amax tk 0.02
			local o = dish * (x / hw) * (x / hw), f = c + nn * (o + tk * 0.5), k = c + nn * (o - tk * 0.5)
			append vA [x, f.x, f.y]; append vB [x, k.x, k.y]
		)
	)
	local ns = sv.count, nA = vA.count
	for i = 1 to ns - 1 do for j = 1 to nv - 1 do (
		local p = (i - 1) * nv + j
		append ff [p, p + nv, p + nv + 1]; append ff [p, p + nv + 1, p + 1]
		append ff [nA + p, nA + p + nv + 1, nA + p + nv]; append ff [nA + p, nA + p + 1, nA + p + nv + 1]
	)
	local o = mesh vertices:(vA + vB) faces:ff
	meshop.weldVertsByThreshold o #{1..(getNumVerts o)} 0.05
	meshop.deleteIsoVerts o
	meshop.autoSmooth o #{1..(getNumFaces o)} 75
	update o
	coReg o nm mt
)

-- ---------- materials (Corona Physical). Colours are given as seen on screen (sRGB); coLin makes them linear.
fn coLin c = color (255.0 * pow (c.r / 255.0) 2.2) (255.0 * pow (c.g / 255.0) 2.2) (255.0 * pow (c.b / 255.0) 2.2)
fn mk nm c rough ior:1.5 = ( local m = CoronaPhysicalMtl(); m.name = nm; m.baseColor = coLin c; m.baseRoughness = rough; m.baseIor = ior; m )
fn mkMetal nm c rough = ( local m = mk nm c rough; m.metalnessMode = 1; m )
fn coHarita fl = ( local p = CO_MAPS + fl; if not (doesFileExist p) do ( if CO_HATA == undefined do CO_HATA = 0; CO_HATA += 1; coLog ("EKSIK DOKU " + p) ); p )
fn tx fl ut:1 vt:1 = ( local b = Bitmaptexture filename:(coHarita fl); b.name = getFilenameFile fl; b.coords.U_Tiling = ut; b.coords.V_Tiling = vt; b )
-- data map (roughness, normal): gamma 1.0
fn txLin fl = ( local b = Bitmaptexture bitmap:(openBitMap (coHarita fl) gamma:1.0); b.name = getFilenameFile fl; b )
-- rough: number; puruz: roughness map (linear). Glossy floors and panels: joints and variation go in here, NOT in a bump map (bump = grain that no pass count removes)
fn mkTex nm fl rough puruz: bump: amt:0.2 ior:1.5 = (
	local m = mk nm (color 200 200 200) rough ior:ior
	m.baseTexmap = tx fl
	if puruz != unsupplied do m.baseRoughnessTexmap = txLin puruz
	if bump != unsupplied do ( m.baseBumpTexmap = tx bump; m.baseBumpMapAmount = amt )
	try ( showTextureMap m m.baseTexmap true ) catch ()
	m
)
-- fabric, leather: colour measured in the video, relief from a scanned normal map (nor_dx). Give the object coUV o <real size of the scan in cm>
fn mkKumas nm c rough nrm amt = (
	local m = mk nm c rough, n = CoronaNormal()
	n.name = getFilenameFile nrm; n.normalMap = txLin nrm; n.addGamma = false
	m.baseBumpTexmap = n; m.baseBumpMapAmount = amt
	m
)
fn mkCam nm c rough:0.0 ince:true = ( local m = mk nm c rough; m.refractionAmount = 1.0; m.useThinMode = ince; m ) -- glass; ince:false = solid body
fn mkFilm nm c fl: = ( -- frosted film on glass; fl = opacity picture for lettering
	local m = mk nm c 0.55
	m.useThinMode = true; m.translucencyFraction = 0.55; m.translucencyColor = coLin c
	if fl != unsupplied do m.opacityTexmap = tx fl
	m
)
-- screen, LED, picture outside the window. isik:false = only visible, does not light the room (use that for the outside picture)
fn mkGlow nm c pw fl: isik:true = (
	local m = CoronaLightMtl(); m.name = nm; m.intensity = pw; m.color = coLin c; m.emitLight = isik
	if fl != unsupplied do ( m.texmap = tx fl; try ( showTextureMap m m.texmap true ) catch () )
	m
)
-- strong wall colour that would tint the whole room: gorunen = seen surface, gi = paler colour for the light it gives back
fn mkAyri nm gorunen gi = ( local m = CoronaRaySwitchMtl(); m.name = nm; m.directMtl = gorunen; m.reflectMtl = gorunen; m.refractMtl = gorunen; m.giMtl = gi; m )

-- ---------- lights. n = direction in which the light shines
fn coRectLight c w h n pw nm col:(color 232 246 255) yansir:false = (
	local o = CoronaLight(), z = -(normalize n), y = [0,0,1]
	if abs z.z > 0.9 do y = [0,1,0]
	local x = normalize (cross y z)
	o.shape = 1; o.width = w; o.height = h; o.intensity = pw; o.color = col
	o.transform = matrix3 x (cross z x) z c
	o.visibleDirectly = false; o.visibleRefl = yansir; o.visibleRefr = false; o.occludeOtherLights = false -- yansir:true = window glare on glossy floors
	coReg o nm undefined
)
-- r = radius in cm (measured in Corona 13.2: "width" of a disc light IS the radius). Shines down; yukari:true = up (glow on the ceiling)
fn coDiscLight c r pw nm col:(color 255 236 212) dirn:0.0 on_:true yukari:false = (
	local o = CoronaLight()
	o.shape = 2; o.width = r; o.height = r; o.intensity = pw; o.color = col
	o.directionality = dirn; o.on = on_
	o.transform = (rotateXMatrix (if yukari then 180 else 0)) * (transMatrix c)
	o.visibleDirectly = false; o.occludeOtherLights = false
	coReg o nm undefined
)

-- ---------- cameras. Same yaw / pitch / roll as demet.ps1: yaw 0 = north, + = east, pitch + = up; fpx = focal length in pixels of a wpx wide frame
fn coEV o ev = (
	local m = CoronaCameraMod(), k = 0
	addModifier o m
	m.colorMappingOverride = true
	local p = m.colorMappingPipeline
	while p != undefined do (
		if isProperty p #colorMappingOperator_simpleExposure do ( p.colorMappingOperator_simpleExposure = ev; k += 1 )
		p = (try ( p.colorMappingOperator_nextOperator ) catch ( undefined ))
	)
	if k == 0 do ( CO_HATA += 1; coLog ("POZLAMA YAZILAMADI " + o.name) )
)
fn coCam nm c yaw pitch roll fpx wpx: ev:0.0 = (
	if wpx == unsupplied do wpx = (if CO_KARE != undefined then CO_KARE.x else 1280)
	local r0 = [cos yaw, -sin yaw, 0], u0 = [-sin pitch * sin yaw, -sin pitch * cos yaw, cos pitch], f0 = [cos pitch * sin yaw, cos pitch * cos yaw, sin pitch]
	local r1 = r0 * cos roll + u0 * sin roll, u1 = u0 * cos roll - r0 * sin roll
	local o = Freecamera fov:(2 * atan (wpx / 2.0 / fpx))
	o.transform = matrix3 r1 u1 (-f0) c
	coReg o nm undefined
	o.name = nm
	coEV o ev -- always, also for 0: a camera without the modifier would use the scene's tone mapping instead of the same pipeline as its neighbours
	o
)
-- renderer settings that proved right for batch renders: denoiser type 2 is the one that also reaches the saved picture, sensitivity 3 removes the last fine grain
fn coRender w:1600 h:900 gecis:60 = (
	local cr = renderers.current
	try ( cr.denoise_filterType = 2; cr.denoise_blendAmount = 0.95; cr.denoise_sensitivity = 3.0; cr.shading_maxSampleIntensity = 6.0 ) catch ( coLog ("RENDER AYARI: " + (getCurrentException())) )
	cr.progressive_passLimit = gecis
	renderWidth = w; renderHeight = h
	backgroundColor = color 220 232 246
	useEnvironmentMap = false
)
-- plan view from above, cut at height zk (just under the ceiling). Call it after all rooms. Makes camera Plan_Ustten, a fill light that derle_ciz.ms switches on only for it,
-- and dark caps on every object whose name matches one of the patterns in kapak (walls, columns), because cut walls are hollow
fn coPlan zk kapak:#("*Duvar*") mt: ev:0.0 = (
	coLayer "93_Plan"
	local mn = [1e9,1e9], mx = [-1e9,-1e9]
	for o in geometry where (o.max.z - o.min.z) > 100 do ( mn = [amin mn.x o.min.x, amin mn.y o.min.y]; mx = [amax mx.x o.max.x, amax mx.y o.max.y] )
	local c = (mn + mx) / 2.0, s = mx - mn, yan = s.y > s.x -- yan: the long side is north-south, so the right side of the picture is north
	local en = (if yan then s.y else s.x), boy = (if yan then s.x else s.y), a = renderWidth / (renderHeight as float), gen = 1.04 * (amax en (boy * a)), yk = gen / 2.0 / (tan 15.0) + zk
	local p = Freecamera fov:30
	p.transform = (if yan then matrix3 [0,1,0] [-1,0,0] [0,0,1] [c.x, c.y, yk] else matrix3 [1,0,0] [0,1,0] [0,0,1] [c.x, c.y, yk])
	p.clipManually = true; p.nearclip = yk - zk; p.farclip = yk + 50
	coReg p "Plan_Ustten" undefined; p.name = "Plan_Ustten"; coEV p ev
	local l = coRectLight [c.x, c.y, zk - 2] s.x s.y [0,0,-1] 1.6 "Plan_Dolgu_Isigi" col:(color 255 252 246)
	l.on = false
	local hedef = for o in geometry where o.min.z < zk - 1 and o.max.z > zk and (for q in kapak where matchPattern o.name pattern:q collect q).count > 0 collect o
	for o in hedef do try (
		local m = snapshot o
		convertToPoly m
		polyop.slice m #{1..(polyop.getNumFaces m)} (ray [0,0,zk - 0.5] [0,0,1])
		local ust = #{}
		for f = 1 to polyop.getNumFaces m where (polyop.getFaceCenter m f).z > zk - 0.49 do append ust f
		if not ust.isEmpty do polyop.deleteFaces m ust delIsoVerts:true
		local n = polyop.getNumFaces m
		polyop.capHolesByEdge m (polyop.getOpenEdges m)
		if polyop.getNumFaces m > n then ( polyop.deleteFaces m #{1..n} delIsoVerts:true; coReg m ("Plan_Kapak_" + o.name) (if mt == unsupplied then mk "Plan_Kesit" (color 46 48 50) 0.9 else mt) )
		else delete m
	) catch ( coLog ("PLAN KAPAK " + o.name + " " + (getCurrentException())) )
	p
)

-- ---------- end of a build: counters, then save. Called by build.ms
fn coBitir = (
	local v = 0, bos = #(), mlsz = #(), tnsz = #(), eks = #()
	for o in geometry do (
		v += (getPolygonCount o)[1]
		if (o.max - o.min) == [0,0,0] do append bos o.name
		if o.material == undefined do append mlsz o.name
	)
	for a in CO_ADLAR where matchPattern a pattern:"M_*" ignoreCase:false and (globalVars.get a) == undefined do append tnsz a
	fn eksEkle f a = append a f
	enumerateFiles eksEkle eks #missing
	coLog ("Toplam nesne " + objects.count as string + ", geometri " + geometry.count as string + ", ucgen " + v as string + ", isik " + lights.count as string + ", kamera " + cameras.count as string)
	for q in #(#("BOS NESNE", bos), #("MALZEMESIZ", mlsz), #("TANIMSIZ MALZEME ADI", tnsz), #("EKSIK DOSYA", eks)) where q[2].count > 0 do ( CO_HATA += 1; coLog (q[1] + " " + q[2].count as string + ": " + (with printAllElements on (q[2] as string))) )
	if CO_KARE != undefined do fileProperties.addProperty #custom "SAHNE_KARE" ((CO_KARE.x as integer) as string + "x" + (CO_KARE.y as integer) as string)
	if doesFileExist CO_OUT do ( local e = (getFilenamePath CO_OUT) + (getFilenameFile CO_OUT) + "_onceki.max"; deleteFile e; renameFile CO_OUT e )
	local ok = (if CO_SURUM == undefined then saveMaxFile CO_OUT quiet:true else saveMaxFile CO_OUT saveAsVersion:CO_SURUM quiet:true)
	if not ok do CO_HATA += 1
	coLog ("Kayit " + ok as string + " " + CO_OUT)
	coLog ("SONUC: " + (if CO_HATA == 0 then "TEMIZ" else (CO_HATA as string + " HATA")) + " | " + (coSure CO_BASLA) as string + " sn")
)