-- Turns a downloaded model (.max .obj .fbx .3ds) into one clean mesh for coLoad: transforms applied, mirrored normals repaired, anchor at the origin, material ids numbered. The source is only read.
--   & max_is.ps1 -Kok D:\is -K B -Job model_hazirla.ms -Log D:\is\model.txt -Deger @{ PM_KAYNAK='D:\is\ham\koltuk.fbx'; PM_AD='Koltuk'; PM_CIKIS='D:\is\sahne\modeller\'; PM_CIPA='orta' }
-- PM_CIPA   orta = x,y centre, bottom at z 0 (furniture) | arka = x centre, back (largest y) at 0, z unchanged | duvar = x,z centre, back at 0 (wall things)
-- PM_DESEN  optional name pattern(s) of the wanted parts, e.g. @('seat*','leg*').  PM_OLCEK  factor when the file is not in cm.  PM_SURUM  save for an older Max
-- The log lists the material of every id with its maps: give coLoad a material list in this order. Prefer obj/fbx to unknown .max files: a .max can carry script viruses.
-- Compare the size in the log with the size measured in the video before you place it.
global PM_KAYNAK, PM_AD, PM_CIKIS, PM_CIPA, PM_DESEN, PM_OLCEK, PM_SURUM, WK_LOG
fn pmLog s = ( local f = if doesFileExist WK_LOG then (openFile WK_LOG mode:"at") else (createFile WK_LOG encoding:#utf8); format "%\n" s to:f; close f )
fn pmAl = (
	resetMaxFile #noPrompt
	units.SystemType = #centimeters; units.SystemScale = 1.0
	if (getFilenameType PM_KAYNAK) == ".max" then ( try ( renderers.current = Corona() ) catch (); mergeMaxFile PM_KAYNAK #autoRenameDups #useSceneMtlDups quiet:true )
	else importFile PM_KAYNAK #noPrompt
	local ds = (if PM_DESEN == undefined then #("*") else if (classOf PM_DESEN) == String then #(PM_DESEN) else PM_DESEN)
	for o in geometry where (classOf o) != Targetobject and (for q in ds where matchPattern o.name pattern:q collect q).count > 0 and (getPolygonCount o)[1] > 0 collect o
)
-- world space copy of the surface as an own mesh
fn pmBake src mats = (
	local nd = mesh vertices:#([0,0,0]) faces:#(), m = src.material
	nd.mesh = snapshotAsMesh src
	nd.transform = matrix3 1
	if PM_OLCEK != undefined do for i = 1 to getNumVerts nd do setVert nd i ((getVert nd i) * PM_OLCEK)
	for f = 1 to getNumFaces nd do (
		local q = m
		if (classOf m) == Multimaterial do q = m.materialList[1 + (mod ((getFaceMatID nd f) - 1) m.numsubs) as integer]
		local k = findItem mats q
		if k == 0 do ( append mats q; k = mats.count )
		setFaceMatID nd f k
	)
	update nd
	nd
)
fn pmIs = (
	if not (doesFileExist PM_KAYNAK) do ( pmLog ("HATA kaynak yok " + PM_KAYNAK); return false )
	local arr = pmAl(), mats = #()
	if arr.count == 0 do ( pmLog ("HATA geometri yok " + PM_KAYNAK); return false )
	local parca = for o in arr collect (pmBake o mats), nd = parca[1]
	for i = 2 to parca.count do meshop.attach nd parca[i] attachMat:#neither condenseMat:false
	update nd
	local a = nd.min, b = nd.max, d = [-(a.x + b.x) / 2.0, -(a.y + b.y) / 2.0, -a.z]
	if PM_CIPA == "arka" do d = [-(a.x + b.x) / 2.0, -b.y, 0.0]
	if PM_CIPA == "duvar" do d = [-(a.x + b.x) / 2.0, -b.y, -(a.z + b.z) / 2.0]
	for i = 1 to getNumVerts nd do setVert nd i ((getVert nd i) + d)
	update nd
	nd.name = PM_AD; nd.wirecolor = color 190 190 190
	local boy = nd.max - nd.min
	pmLog (PM_AD + " | " + arr.count as string + " parca, " + (getNumFaces nd) as string + " ucgen | boyut cm " + boy as string + " | en alt " + nd.min.z as string)
	for i = 1 to mats.count do (
		pmLog ("  id " + i as string + " = " + (if mats[i] == undefined then "(malzemesiz)" else mats[i].name + " " + (classOf mats[i]) as string))
		if mats[i] != undefined do try ( for t in (getClassInstances Bitmaptexture target:mats[i]) do pmLog ("       " + t.filename) ) catch ()
	)
	nd.material = undefined
	for q in (for q in objects where q != nd collect q) do try ( delete q ) catch ()
	makeDir PM_CIKIS all:true
	local p = PM_CIKIS + PM_AD + ".max", ok = (if PM_SURUM == undefined then saveMaxFile p quiet:true else saveMaxFile p saveAsVersion:PM_SURUM quiet:true)
	pmLog ("kayit " + ok as string + " " + p)
	ok
)
deleteFile WK_LOG
try ( pmIs() ) catch ( pmLog ("HATA " + (getCurrentException())) )
pmLog "BITTI"