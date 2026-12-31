-- Builds the bake scene for pisir_hazirla.ps1: loads the original scene, replaces its geometry by one merged mesh per bake set, rebuilds the light lists, saves <Kok>\max\pisirme.max.
-- The original .max file is only read. Lights, environment and renderer settings stay as they are.
-- A ray that comes straight from the bake sees a texture-less stand-in with the average colour, the same ior and roughness; every other ray sees the original material.
-- So the bounced light is right, black materials do not divide by almost zero, and Corona's loss under the specular layer is measured in place.
global WK_KOK, WK_JOB, PK_DLL, PK_ARA, PK_CIKTI, PK_G, pkOku, pkSwitch, pkIs
fileIn ((getFilenamePath WK_JOB) + "..\\aktar\\sahne_ortak.ms")
fn pkOku ad = ( local f = openFile (PK_ARA + ad) encoding:#utf8, r = #(); if f == undefined do throw ("DOSYA YOK " + ad); while not (eof f) do ( local s = readLine f; if s != "" do append r s ); close f; r )
fn pkSwitch m q = (
	if m == undefined or (classOf m) == CoronaLightMtl do return m
	local r = CoronaRaySwitchMtl(), b = CoronaPhysicalMtl()
	r.name = "P_" + m.name; b.name = "D_" + m.name
	b.baseColor = color (q[1] as float) (q[2] as float) (q[3] as float); b.baseIor = (q[4] as float); b.baseRoughness = (q[5] as float); r.directMtl = b
	if (classOf m) == CoronaRaySwitchMtl then ( r.reflectMtl = m.reflectMtl; r.refractMtl = m.refractMtl; r.giMtl = m.giMtl ) else ( r.reflectMtl = m; r.refractMtl = m; r.giMtl = m )
	r
)
fn pkIs = (
	local t0 = timeStamp()
	akYukle()
	dotNet.loadAssembly PK_DLL; PK_G = dotNetClass "MaxAg"
	-- material numbers: the same walk as in aktar.ms, compared by name
	local nes = (akNesneler())[1], adlar = pkOku "malzeme_adlari.txt", fark = 0
	for o in nes do akMalListe o.material
	for i = 1 to (amax adlar.count AK_ADLAR.count) do if adlar[i] != AK_ADLAR[i] do ( fark += 1; if fark < 6 do akLog ("MALZEME FARKI " + i as string + " ham: " + adlar[i] as string + " sahne: " + AK_ADLAR[i] as string) )
	if fark > 0 do throw "SAHNE AKTARIMDAN SONRA DEGISMIS: aktar.ps1 ve pisir_hazirla.ps1 yeniden calistirilmali"
	local pm = for s in (pkOku "pisirme_malzeme.txt") collect (filterString s "|"), mp = Multimaterial numsubs:AK_MAL.count name:"PIS_MALZEME"
	for k = 1 to AK_MAL.count do mp.materialList[k] = pkSwitch AK_MAL[k] pm[k]
	-- light lists: remember which object groups each list names before the objects are deleted
	local listeli = #()
	for l in lights where (classOf l) == CoronaLight and l.excludeList.count > 0 do (
		local gs = #()
		for o in l.excludeList where o != undefined and (findItem nes o) > 0 do ( local g = akGrup o.name; if g == 0 then akLog ("UYARI ISIK LISTESINDEKI NESNE AYRIGRUPTA DEGIL, liste ona uygulanmaz: " + l.name + " / " + o.name) else appendIfUnique gs g )
		append listeli #(l, gs, l.excludeIncludeMod)
	)
	delete (for o in objects where ((superClassOf o) == GeometryClass or (superClassOf o) == Shape) and (classOf o) != Targetobject collect o) -- light targets stay: they aim the lights
	local kat = LayerManager.getLayer 0; kat.current = true; kat.on = true; kat.renderable = true
	local dug = #(), dugGrup = #()
	for s in (pkOku "dugumler.txt") do (
		local q = filterString s "|" splitEmptyTokens:true, o = Editable_Mesh() -- created here, not in .NET: Corona crashes on light lists that hold nodes made by .NET
		o.name = q[1]; o.pos = [0, 0, 0]
		local r = PK_G.Kur (PK_ARA + q[1] + ".bin") q[1] o.inode.handle
		akLog r; if not (matchPattern r pattern:"OK*") do throw ("DUGUM KURULAMADI " + q[1])
		o.material = mp; if q[6] == "2" do ( o.isHidden = true; o.renderable = false )
		append dug o; append dugGrup (findItem PR_GRUPAD q[4])
	)
	for q in listeli do (
		local l = q[1], yeni = #(); for i = 1 to dug.count where dugGrup[i] > 0 and (findItem q[2] dugGrup[i]) > 0 do append yeni dug[i]
		if yeni.count == 0 and q[3] then ( l.on = false; akLog ("ISIK KAPATILDI (listesindeki hicbir nesne aktarilmamis) " + l.name) )
		else ( l.excludeList = yeni; l.excludeIncludeMod = q[3]; akLog ("isik listesi " + l.name + (if q[3] then " yalniz: " else " haric: ") + (for o in l.excludeList collect o.name) as string) )
	)
	local cr = renderers.current; cr.denoise_filterType = 0; cr.progressive_timeLimit = 0
	saveMaxFile PK_CIKTI useNewFile:false quiet:true clearNeedSaveFlag:true
	akLog ("BITTI " + dug.count as string + " dugum, " + AK_MAL.count as string + " malzeme, " + listeli.count as string + " listeli isik, " + (akSure t0) as string + " sn")
)
pkIs()
