-- Second opinion from 3ds Max itself (snapshotAsMesh): face count, box and up to 6 random triangles per object, read by HamDenetle.cs. Called by aktar.ps1 after aktar.ms.
-- Objects whose render mesh differs from the viewport mesh (TurboSmooth render iterations, proxies) are reported there as a face difference; that is not an export error.
global WK_KOK, WK_JOB
fileIn ((getFilenamePath WK_JOB) + "sahne_ortak.ms")
global dnP, dnIs
fn dnP p = ( formattedPrint p.x format:".9g" + " " + formattedPrint p.y format:".9g" + " " + formattedPrint p.z format:".9g" )
fn dnIs = (
	akYukle()
	local f = createFile (WK_KOK + "veri\\max_sayim.txt") encoding:#utf8, r = akNesneler()
	seed 4242
	for o in r[1] do (
		local m = snapshotAsMesh o, tm = o.objectTransform, ay = (dot (cross tm.row1 tm.row2) tm.row3) < 0, nf = getNumFaces m, uv = (meshop.getMapSupport m 1) and (getNumTVerts m) > 0, mi = [1e9,1e9,1e9], ma = [-1e9,-1e9,-1e9], ad = akAd o
		for v = 1 to m.numverts do ( local p = getVert m v; mi = [amin mi.x p.x, amin mi.y p.y, amin mi.z p.z]; ma = [amax ma.x p.x, amax ma.y p.y, amax ma.z p.z] )
		format "N|%|%|%|%|%|%\n" ad nf m.numverts (dnP mi) (dnP ma) (getNumTVerts m) to:f
		for k = 1 to (amin nf 6) do (
			local i = random 1 nf, w = getFace m i, mt = o.material, n = meshop.getFaceRNormals m i, s = "", id = getFaceMatID m i
			if (classOf mt) == Multimaterial do ( local q = findItem mt.materialIDList id; if q == 0 do q = 1 + (mod (id - 1) mt.materialList.count) as integer; mt = mt.materialList[q] )
			for q in (if ay then #(w.x, w.z, w.y) else #(w.x, w.y, w.z)) do s += -- mirrored node: snapshotAsMesh leaves the winding inside out
			 (dnP (getVert m (q as integer))) + ";"
			s += "|"
			if uv then ( local t = getTVFace m i; for q in (if ay then #(t.x, t.z, t.y) else #(t.x, t.y, t.z)) do s += (dnP (getTVert m (q as integer))) + ";" ) else s += "-"
			s += "|"
			if n != undefined and n.count == 3 then ( for q in (if ay then #(-n[1], -n[3], -n[2]) else n) do s += (dnP q) + ";" ) else s += "-"
			format "U|%|%|%\n" ad (if mt == undefined then "?" else mt.name) s to:f
		)
		delete m
	)
	close f
	akLog "BITTI"
)
dnIs()