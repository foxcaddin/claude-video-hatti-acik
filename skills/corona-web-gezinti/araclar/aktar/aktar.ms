-- Writes the scene to <Kok>\ham (called by aktar.ps1; values come as globals, see sahne_ortak.ms). Does not change or save the scene.
-- Log lines that start with BILINMEYEN / TASINMAYAN / OZEL name what the walkthrough cannot show as Corona does: read them.
global WK_KOK, WK_JOB, AK_DLL
fileIn ((getFilenamePath WK_JOB) + "sahne_ortak.ms")
global AK_G, AK_DOKU = #(), AK_BMT = #()
global akS, akN, akY, akC, akP, akSt, akDoku, akDokuAd, akUV, akPbr, akIsik, akMalz, akKamera, akLamba, akB, akIs, akNormalNotu, akHedefAd
fn akS s = ( "\"" + (substituteString (substituteString (s as string) "\\" "\\\\") "\"" "\\\"") + "\"" )
fn akN v = ( if v == undefined then "null" else ( local q = formattedPrint (v as float) format:".7g"; if (findString q "n") != undefined then "null" else q ) )
fn akY v b = ( local k = 10.0d0 ^ b; akN (((floor (v as double * k + 0.5d0)) / k) as float) ) -- b basamaga yuvarlar
fn akB v = ( if v == true then "true" else "false" )
fn akC c = ( "[" + akN (c.r / 255.0) + "," + akN (c.g / 255.0) + "," + akN (c.b / 255.0) + "]" )
fn akP p = ( "[" + akN p.x + "," + akN p.y + "," + akN p.z + "]" )
-- A normal map is 128,128,255 on the average. Another mean = read or written with the wrong gamma; everything with it is then lit from a wrong side, in Corona too.
fn akNormalNotu m b = (
	local bt = (try ( b.bitmap ) catch ( undefined )), r = 0.0, g = 0.0, n = 0
	if bt == undefined do return undefined
	for j = 0 to 31 do for i = 0 to 31 do ( local c = getPixels bt [((i + 0.5) * bt.width / 32) as integer, ((j + 0.5) * bt.height / 32) as integer] 1 linear:true; if c.count == 1 do ( r += c[1].r; g += c[1].g; n += 1 ) )
	if n > 0 and ((abs (r / n - 127.5)) > 12 or (abs (g / n - 127.5)) > 12) do akLog ("UYARI NORMAL DOKU " + m.name + " " + (filenameFromPath b.filename) + ": ortalama " + (r / n) as string + ", " + (g / n) as string + " (128 olmali; gama 1.0 ile okunmali ve kaydedilmeli)")
)
-- 3ds Max gives every bitmap its own gamma (a PNG with a gAMA chunk, an EXR, a manual override), but the readers of ham\doku assume 2.2 for colour maps and 1.0 for data maps.
-- A bitmap with another gamma, or in a format that .NET and browsers cannot read, gets a new name here; aktar.ps1 writes the converted file.
fn akHedefAd b hedef = (
	local g = (try ( b.bitmap.gamma ) catch ( hedef )), uz = toLower (getFilenameType b.filename)
	if (abs (g - hedef)) < 0.02 and (findItem #(".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".gif") uz) > 0 then filenameFromPath b.filename
	else (getFilenameFile b.filename) + "_g" + ((hedef * 10 + 0.5) as integer) as string + ".png"
)
-- Bitmaptexture'u kaydeder, dosya adini dondurur
fn akDokuAd b hedef:2.2 = (
	if b == undefined then undefined
	else if (classOf b) != Bitmaptexture then ( akLog ("BILINMEYEN DOKU SINIFI " + b.name + " " + (classOf b) as string); undefined )
	else (
		if (for q in AK_BMT where q[1] == b and q[2] == hedef collect q).count == 0 do append AK_BMT #(b, hedef)
		akHedefAd b hedef
	)
)
fn akDoku b acik miktar hedef:2.2 = ( if b == undefined or not acik or miktar == 0 then undefined else akDokuAd b hedef:hedef )
fn akSt s = ( if s == undefined then "null" else akS s )
fn akUV b hedef = ( local c = b.coords, q = c.UVTransform; "{\"m\":[" + akN q.row1.x + "," + akN q.row1.y + "," + akN q.row2.x + "," + akN q.row2.y + "," + akN q.row4.x + "," + akN q.row4.y + "],\"u\":" + akN c.U_Tiling + ",\"v\":" + akN c.V_Tiling + ",\"uo\":" + akN c.U_Offset + ",\"vo\":" + akN c.V_Offset + ",\"aci\":" + akN c.W_Angle + ",\"gama\":" + akN hedef + "}" )
fn akPbr m ad ekler:"" = (
	local s = "{\"ad\":" + akS ad + ",\"tur\":\"pbr\"", slot = #(), n = undefined, nm = undefined, kb = undefined, bm = m.baseBumpTexmap, dx = 1.0
	local rd = akDoku m.baseTexmap m.baseTexmapOn m.baseMapAmount
	local pd = akDoku m.baseRoughnessTexmap m.baseRoughnessTexmapOn m.baseRoughnessMapAmount hedef:1.0
	local od = akDoku m.opacityTexmap m.opacityTexmapOn m.opacityMapAmount
	local gd = akDoku m.translucencyColorTexmap m.translucencyColorTexmapOn m.translucencyColorMapAmount
	local id = akDoku m.selfIllumTexmap m.selfIllumTexmapOn m.selfillumMapAmount
	if bm != undefined and m.baseBumpTexmapOn do (
		if (classOf bm) == CoronaNormal then ( n = akDokuAd bm.normalMap hedef:1.0; nm = bm.normalMap; if n != undefined do akNormalNotu m nm; dx = bm.multiplier; if bm.flipred or bm.flipgreen or bm.swapRedGreen or bm.addGamma or bm.additionalBump != undefined do akLog ("NORMAL OZEL AYAR " + m.name) )
		else ( kb = akDokuAd bm; nm = bm )
	)
	for q in #(#("renkDoku", rd, m.baseTexmap), #("puruzDoku", pd, m.baseRoughnessTexmap), #("opaklikDoku", od, m.opacityTexmap), #("gecirgenlikDoku", gd, m.translucencyColorTexmap), #("isimaDoku", id, m.selfIllumTexmap), #((if n != undefined then "normalDoku" else "kabartmaDoku"), (if n != undefined then n else kb), nm)) where q[2] != undefined do append slot ("\"" + q[1] + "\":" + akUV q[3] (if q[1] == "puruzDoku" or q[1] == "normalDoku" then 1.0 else 2.2))
	local ds = ""; for i = 1 to slot.count do ds += (if i > 1 then "," else "") + slot[i]
	s += ",\"renkLin\":" + akC (m.baseColor * m.baseLevel) + ",\"renkDoku\":" + akSt rd + ",\"metal\":" + (if m.metalnessMode == 1 then "1" else "0") + ",\"kenarRenkLin\":" + akC m.edgeColor + ",\"ior\":" + akN m.baseIor
	s += ",\"puruz\":" + akN m.baseRoughness + ",\"puruzDoku\":" + akSt pd + ",\"normalDoku\":" + akSt n + ",\"kabartmaDoku\":" + akSt kb + ",\"kabartmaMiktar\":" + akN (if nm == undefined then 0.0 else m.baseBumpMapAmount * dx)
	s += ",\"opaklik\":" + akN (m.opacityLevel * m.opacityColor.r / 255.0) + ",\"opaklikDoku\":" + akSt od + ",\"kirilma\":" + akN m.refractionAmount + ",\"ince\":" + akB m.useThinMode
	s += ",\"gecirgenlik\":" + akN (if m.useThinMode then m.translucencyFraction else 0.0) + ",\"gecirgenlikRenkLin\":" + akC m.translucencyColor + ",\"gecirgenlikDoku\":" + akSt gd
	s += ",\"isima\":" + akN m.selfIllumLevel + ",\"isimaRenkLin\":" + akC m.selfIllumColor + ",\"isimaDoku\":" + akSt id + ",\"doseme\":{" + ds + "}" + ekler + "}"
	-- bu bicimde yeri olmayan bir ozellik kullanilmissa soyle
	if m.clearcoatAmount != 0 or m.sheenAmount != 0 or m.sssAmount != 0 or m.baseAnisotropy != 0 or m.displacementTexmap != undefined or m.refractionAmountTexmap != undefined or m.translucencyFractionTexmap != undefined or m.metalnessTexmap != undefined or m.baseIorTexmap != undefined or m.useComplexIor or m.roughnessMode != 0 or m.iorMode != 0 or m.dispersionEnable or m.attenuationDistance != 0 or m.baseFilmAmount != 0 or m.opacityCutout do akLog ("TASINMAYAN OZELLIK " + m.name)
	for q in #(m.baseMapAmount, m.baseRoughnessMapAmount, m.opacityMapAmount, m.translucencyColorMapAmount, m.selfillumMapAmount) where q != 100.0 do akLog ("HARITA MIKTARI 100 DEGIL " + m.name)
	s
)
fn akIsik m ad = (
	local d = akDoku m.texmap m.texmapOn 100
	if m.opacityTexmap != undefined or m.directionality != 0 or m.twosidedEmission or m.excludeList.count > 0 do akLog ("TASINMAYAN ISIK OZELLIGI " + m.name)
	"{\"ad\":" + akS ad + ",\"tur\":\"isik\",\"renkLin\":[0,0,0],\"renkDoku\":null,\"metal\":0,\"ior\":1,\"puruz\":1,\"puruzDoku\":null,\"normalDoku\":null,\"kabartmaDoku\":null,\"kabartmaMiktar\":0,\"opaklik\":1,\"opaklikDoku\":null,\"kirilma\":0,\"ince\":false,\"gecirgenlik\":0,\"gecirgenlikRenkLin\":[0,0,0],\"gecirgenlikDoku\":null,\"isima\":" + akN m.intensity + ",\"isimaRenkLin\":" + akC m.color + ",\"isimaDoku\":" + akSt d + ",\"yayar\":" + akB m.emitLight + ",\"gorDogrudan\":" + akB m.visibleDirect + ",\"gorYansima\":" + akB m.visibleRefl + ",\"doseme\":{" + (if d == undefined then "" else "\"isimaDoku\":" + akUV m.texmap 2.2) + "}}"
)
fn akMalz m ad = (
	if (classOf m) == CoronaRaySwitchMtl and (classOf m.directMtl) == CoronaPhysicalMtl and (classOf m.giMtl) == CoronaPhysicalMtl then ( local g = m.giMtl; akPbr m.directMtl ad ekler:(",\"giRenkLin\":" + akC (g.baseColor * g.baseLevel) + ",\"giPuruz\":" + akN g.baseRoughness + ",\"giIor\":" + akN g.baseIor + ",\"isinAnahtari\":true") )
	else if (classOf m) == CoronaLightMtl then akIsik m ad
	else if (classOf m) == CoronaPhysicalMtl then akPbr m ad
	else ( akLog ("BILINMEYEN MALZEME " + m.name + " " + (classOf m) as string); "{\"ad\":" + akS ad + ",\"tur\":\"pbr\",\"renkLin\":[0.5,0.5,0.5],\"renkDoku\":null,\"metal\":0,\"kenarRenkLin\":[1,1,1],\"ior\":1.5,\"puruz\":0.8,\"puruzDoku\":null,\"normalDoku\":null,\"kabartmaDoku\":null,\"kabartmaMiktar\":0,\"opaklik\":1,\"opaklikDoku\":null,\"kirilma\":0,\"ince\":false,\"gecirgenlik\":0,\"gecirgenlikRenkLin\":[0,0,0],\"gecirgenlikDoku\":null,\"isima\":0,\"isimaRenkLin\":[0,0,0],\"isimaDoku\":null,\"doseme\":{}}" )
)
fn akKamera c = (
	local t = c.transform, f = -t.row3, w = PR_EN, h = PR_BOY, ev = 0.0, ov = false
	local pit = asin (amax -1.0 (amin 1.0 f.z)), y = atan2 f.x f.y
	if abs f.z > 0.9999 do y = atan2 (-f.z * t.row2.x) (-f.z * t.row2.y) -- dik bakis: yon yukari ekseninden
	local r0 = [cos y, -sin y, 0], u0 = [-sin pit * sin y, -sin pit * cos y, cos pit], ro = atan2 (dot t.row1 u0) (dot t.row1 r0)
	-- exposure of the camera; without an override the camera uses the one of the renderer
	local boru = undefined, p
	for m in c.modifiers where (classOf m) == CoronaCameraMod do if m.colorMappingOverride do ( boru = m.colorMappingPipeline; ov = true )
	if boru == undefined do ( boru = renderers.current.colorMap_pipeline; if not renderers.current.colorMap_enabled do akLog ("UYARI RENK ESLEMESI KAPALI " + c.name) )
	p = boru; while p != undefined do ( if isProperty p #colorMappingOperator_simpleExposure do ev = p.colorMappingOperator_simpleExposure; p = (try ( p.colorMappingOperator_nextOperator ) catch ( undefined )) )
	local rn = akRenkNotu boru; if rn != "" do akLog ("UYARI RENK ESLEMESI " + c.name + ": goruntuleyicide karsiligi olmayan adimlar: " + rn)
	"{\"ad\":" + akS c.name + ",\"konum\":" + akP t.row4 + ",\"yaw\":" + akY y 4 + ",\"pitch\":" + akY pit 4 + ",\"roll\":" + akY ro 4 + ",\"fpx\":" + akY (w / 2.0 / tan (c.fov / 2.0)) 2 + ",\"w\":" + w as string + ",\"h\":" + h as string + ",\"ev\":" + akN ev + ",\"evVar\":" + akB ov + ",\"fovX\":" + akN c.fov + ",\"kirpma\":" + (if c.clipManually then "[" + akN c.nearclip + "," + akN c.farclip + "]" else "null") + ",\"sag\":" + akP t.row1 + ",\"yukari\":" + akP t.row2 + ",\"ileri\":" + akP f + "}"
)
fn akLamba l = (
	local t = l.objectTransform, hs = "", n = 0, tip = "yok"
	if l.excludeList.count > 0 do tip = (if l.excludeIncludeMod then "dahil" else "haric")
	for o in l.excludeList where o != undefined and not (akUyar o.name PR_ATLA) do ( n += 1; hs += (if n > 1 then "," else "") + akS (akAd o) )
	if l.colorMode != 0 or l.intensityUnits != 0 or l.texmap != undefined or (l.iesFile != undefined and l.iesFile != "" and l.iesOn) or l.targeted do akLog ("TASINMAYAN ISIK AYARI " + l.name)
	"{\"ad\":" + akS l.name + ",\"acik\":" + akB l.on + ",\"matris\":[" + akP t.row1 + "," + akP t.row2 + "," + akP t.row3 + "," + akP t.row4 + "],\"sekil\":" + akS #("kure", "dikdortgen", "disk", "silindir")[l.shape + 1] + ",\"en\":" + akN l.width + ",\"boy\":" + akN l.height + ",\"guc\":" + akN l.intensity + ",\"renkLin\":" + akC l.color + ",\"yonluluk\":" + akN l.directionality + ",\"gorDogrudan\":" + akB l.visibleDirectly + ",\"gorYansima\":" + akB l.visibleRefl + ",\"gorKirilma\":" + akB l.visibleRefr + ",\"isikKeser\":" + akB l.occludeOtherLights + ",\"ciftYuz\":" + akB l.twosidedEmission + ",\"haricTip\":" + akS tip + ",\"haricAdlar\":[" + hs + "]}"
)
fn akIs = (
	local t0 = timeStamp(), hata = #(), ham = WK_KOK + "ham\\", parca = WK_KOK + "veri\\parca.json", listede = #(), listeTip = #()
	akYukle()
	akLog ("sahne acildi " + (akSure t0) as string + " sn, Max " + (maxVersion())[1] as string)
	dotNet.loadAssembly AK_DLL
	AK_G = dotNetClass "SahneAktar"
	akLog (AK_G.Basla ham (WK_KOK + "veri\\odalar.txt"))
	local r = akNesneler(), kacinci = 0
	for l in lights where (classOf l) == CoronaLight do for o in l.excludeList where o != undefined do appendIfUnique listede o
	for o in r[1] do (
		local g = akGrup o.name
		if g == 0 and (findItem listede o) > 0 do akLog ("UYARI IZINLI LISTEDE AMA AYRIGRUPTA DEGIL " + o.name + " (proje.json ayriGrup desenine ekleyin; yoksa pisirmede liste bu nesneye uygulanamaz)")
		local s = try ( AK_G.NesneEkle o.inode.handle (akAd o) o.layer.name (akMalListe o.material) (if g == 0 then "" else PR_GRUPAD[g]) (akUyar o.name PR_DISARI) ) catch ( "HATA " + (getCurrentException()) )
		if s != "OK" do ( append hata o.name; akLog ("ATLANDI " + o.name + " " + s) )
	)
	for i = 1 to PR_GRUPAD.count do ( local n = (for o in r[1] where (akGrup o.name) == i collect o).count; akLog ("ayri grup " + PR_GRUPAD[i] + ": " + n as string + " nesne"); if n == 0 do akLog ("UYARI AYRIGRUP DESENI HIC NESNE BULMADI " + PR_GRUPAD[i]) )
	-- objects of one separate group must be treated the same by every light: the group is one mesh in the bake scene
	for l in lights where (classOf l) == CoronaLight and l.excludeList.count > 0 do for i = 1 to PR_GRUPAD.count do ( local gn = (for o in r[1] where (akGrup o.name) == i collect o), v = (for o in gn where (findItem l.excludeList o) > 0 collect o).count; if v > 0 and v < gn.count do akLog ("UYARI ISIK LISTESI GRUBUN YALNIZ BIR KISMINI ICERIYOR " + l.name + " / " + PR_GRUPAD[i] + " " + v as string + "/" + gn.count as string + " (ayri bir ayriGrup acin)") )
	for q in r[4] do akLog ("MALZEMESIZ " + q)
	akLog ("nesneler islendi " + (akSure t0) as string + " sn | desenle atlanan " + r[2].count as string + ", gizli " + r[3].count as string + ", malzemesiz " + r[4].count as string + ", hata " + hata.count as string)
	local f = createFile parca encoding:#utf8
	format "\"malzemeler\":[\n" to:f
	for i = 1 to AK_MAL.count do format "%%\n" (akMalz AK_MAL[i] AK_ADLAR[i]) (if i < AK_MAL.count then "," else "") to:f
	format "],\n\"kameralar\":[\n" to:f
	local cs = (for c in cameras where (superClassOf c) == camera collect c)
	for c in cs where (classOf c) == CoronaCam do akLog ("BILINMEYEN KAMERA SINIFI " + c.name + " CoronaCam: pozlama ve gorus acisi okunmadi, Freecamera + CoronaCameraMod kullanin")
	cs = (for c in cs where (classOf c) != CoronaCam collect c)
	for c in cs where (classOf c) != Freecamera and (classOf c) != Targetcamera do akLog ("UYARI KAMERA SINIFI DENENMEDI " + c.name + " " + (classOf c) as string + ": gorus acisi ve pozlamayi resimle karsilastirin")
	for i = 1 to cs.count do format "%%\n" (akKamera cs[i]) (if i < cs.count then "," else "") to:f
	format "],\n\"isiklar\":[\n" to:f
	for l in lights where (classOf l) != CoronaLight and (superClassOf l) == light do akLog ("BILINMEYEN ISIK SINIFI " + l.name + " " + (classOf l) as string)
	local ls = (for l in lights where (classOf l) == CoronaLight and not (akUyar l.name PR_ATLA) collect l)
	for i = 1 to ls.count do format "%%\n" (akLamba ls[i]) (if i < ls.count then "," else "") to:f
	if useEnvironmentMap and environmentMap != undefined do akLog ("BILINMEYEN ORTAM HARITASI " + environmentMap.name + ": pisirmede isigi vardir, goruntuleyicide gokyuzu olarak cizilmez")
	format "],\n\"dokular\":[\n" to:f
	local gor = #(), satir = #()
	for bh in AK_BMT do (
		local b = bh[1], ad = akHedefAd b bh[2], yol = b.filename, k = findItem gor (toLower ad)
		if b.bitmap == undefined then akLog ("BILINMEYEN DOKU DOSYASI ACILMADI " + yol) else (
		if b.apply or b.coords.mapChannel != 1 or b.coords.mappingType != 0 or b.coords.realWorldScale or b.coords.U_Mirror or b.coords.V_Mirror or not b.coords.U_Tile or not b.coords.V_Tile or b.coords.U_Angle != 0 or b.coords.V_Angle != 0 or b.output.invert or b.output.enableColorMap or b.output.RGB_Level != 1 or b.output.Output_Amount != 1 or b.output.RGB_Offset != 0 or b.monoOutput != 0 or b.rgbOutput != 0 do akLog ("DOKU OZEL AYAR " + b.name)
		local g = floor (b.bitmap.gamma * 100 + 0.5) / 100.0
		if k == 0 then ( append gor (toLower ad); append satir #(ad, yol, b.bitmap.width, b.bitmap.height, g, bh[2]); if ad != (filenameFromPath yol) do akLog ("doku cevrilecek " + ad + " (gama " + g as string + " -> " + bh[2] as string + ")") )
		else ( if (toLower satir[k][2]) != (toLower yol) do akLog ("UYARI AYNI ADLI IKI DOKU DOSYASI " + yol + " ve " + satir[k][2] + " (biri obursunu ezer, yeniden adlandirin)") )
		)
	)
	for i = 1 to satir.count do ( local q = satir[i]; format "{\"dosya\":%,\"kaynak\":%,\"w\":%,\"h\":%,\"gama\":%,\"kaynakGama\":%}%\n" (akS q[1]) (akS q[2]) q[3] q[4] (akN q[6]) (akN q[5]) (if i < satir.count then "," else "") to:f )
	format "],\n\"atlananlar\":{\"desen\":%,\"gizli\":%,\"malzemesiz\":%,\"hata\":%}\n" r[2].count r[3].count r[4].count hata.count to:f
	close f
	akLog (AK_G.Bitir parca PR_SAHNE)
	akLog ("malzeme " + AK_MAL.count as string + " doku " + satir.count as string + " kamera " + cs.count as string + " isik " + ls.count as string)
	akLog ("BITTI " + (akSure t0) as string + " sn")
)
akIs()