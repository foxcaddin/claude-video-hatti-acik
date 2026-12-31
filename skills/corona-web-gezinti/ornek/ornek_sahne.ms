-- Example scene for the walkthrough pipeline: two rooms (Salon 5 x 4 m, Mutfak 3 x 4 m) joined by a door opening. Units cm, x east, y north, z up.
--   & max_is.ps1 -Kok D:\is -K A -Job ornek_sahne.ms -Sec 500 -Log D:\is\ornek_sahne.log
-- Writes <Kok>\sahne\ornek.max, <Kok>\sahne\doku\*.png and, unless OS_CIZ = false, the reference pictures <Kok>\sahne\cizim\Sunum_0*.png.
-- Values (max_is -Deger): OS_KOK (default WK_KOK), OS_CIZ (true), OS_GECIS (60 passes), OS_EN x OS_BOY (800 x 450).
-- It holds on purpose what broke the tools before: a light with an exclude list and one with an include list, a mirrored node, a renderable spline,
-- open sheets lit from behind, an opacity map, a normal map, a multi-material, a ray switch material, an emitter mesh, rect / disk / sphere lights, two exposures.
global OS_KOK, OS_CIZ, OS_GECIS, OS_EN, OS_BOY, OS_DOKU, WK_KOK, WK_LOG
global osLog, osLin, osMal, osMetal, osRenk, osVeri, osParla, osKutu, osSil, osYap, osUV, osIsik, osKam, osResim, osDokular, osGurultu
if OS_KOK == undefined do OS_KOK = WK_KOK
if OS_CIZ == undefined do OS_CIZ = true
if OS_GECIS == undefined do OS_GECIS = 60
if OS_EN == undefined do OS_EN = 800
if OS_BOY == undefined do OS_BOY = 450
OS_DOKU = OS_KOK + "sahne\\doku\\"
fn osLog t = ( if WK_LOG != undefined and WK_LOG != "" do ( local f = if doesFileExist WK_LOG then (openFile WK_LOG mode:"at") else (createFile WK_LOG encoding:#utf8); format "%\n" t to:f; close f ) )
if WK_LOG != undefined and WK_LOG != "" do deleteFile WK_LOG

-- ---- generated textures (no picture files are shipped) ----
fn osResim ad w h fnk gam dogrusal:false = ( -- fnk x y -> [r,g,b] 0..255, the numbers that stand in the file (gam 2.2) or, for gam 1.0, a data map
	-- setPixels takes LINEAR values and a plain save writes them with gamma 2.2. So colours are made linear first, and data maps are saved with gamma:1.0;
	-- without it a flat normal map becomes 186,186,255 instead of 128,128,255. 3ds Max also writes the gamma into the PNG and obeys it when it loads the file.
	local b = bitmap w h color:black gamma:gam filename:(OS_DOKU + ad)
	for y = 0 to h - 1 do ( local s = for x = 0 to w - 1 collect ( local p = fnk x y, c = color p.x p.y p.z; if gam > 1.5 or dogrusal then osLin c else c ); setPixels b [0, y] s )
	if gam > 1.5 then save b else save b gamma:1.0
	close b
)
fn osGurultu x y n = ( local v = sin (x * 127.1 + y * 311.7 + n * 74.7) * 43758.5453; v - floor v ) -- 0..1, always the same
fn osParke x y = (
	local t = y / 32, k = mod (x + t * 197) 512, p = (k as integer) / 256, u = osGurultu t p 1, d = osGurultu y (x / 24) 2, e = sin (x * 1.4 + 40.0 * sin (y * 11.25 + u * 360)) * 0.5 + 0.5
	local g = 0.62 + 0.30 * u + 0.10 * d + 0.08 * e; if (mod y 32) < 1 or (mod k 256) < 1 do g *= 0.45
	[g * 178, g * 122, g * 78]
)
fn osParkeP x y = ( local q = 78 + 26 * (osGurultu (x / 40) (y / 32) 3) + 10 * (osGurultu x y 4); [q, q, q] ) -- data map, gamma 1
fn osKaroN x y = ( local nx = 0.0, ny = 0.0; if x < 8 do nx = -0.55; if x > 247 do nx = 0.55; if y < 8 do ny = 0.55; if y > 247 do ny = -0.55; local nz = sqrt (1.0 - (amin 0.9 (nx * nx + ny * ny))); [127.5 + 127.5 * nx, 127.5 - 127.5 * ny, 127.5 + 127.5 * nz] ) -- DirectX green
fn osYaprakO x y = ( local u = (x - 64) / 64.0, v = (y - 64) / 64.0, w = 0.62 * (1.0 - v * v) * (1.0 - 0.25 * v); local a = if (abs u) < w then 255 else 0; [a, a, a] )
fn osYaprakR x y = ( local u = abs (x - 64) / 64.0, d = if u < 0.03 or (mod (y + u * 60) 16) < 1.5 then 1.25 else 1.0; [70 * d, 112 * d, 48 * d] )
fn osEkran x y = ( if y < 24 then [40, 60, 90] else ( local s = (y - 24) / 20, w = 40 + 180 * (osGurultu s 1 5); if x > 16 and x < 16 + w and (mod (y - 24) 20) < 10 then [120, 190, 235] else [22, 26, 34] ) )
fn osDis x y = ( local v = y / 255.0; if v < 0.55 then [170 + 60 * v, 200 + 40 * v, 235] else ( local g = 0.7 + 0.5 * (osGurultu (x / 6) (y / 6) 6); [84 * g, 112 * g, 62 * g] ) )
fn osTablo x y = ( local r = sqrt ((x - 90.0) ^ 2 + (y - 70.0) ^ 2); if r < 44 then [214, 122, 58] else if y > 88 + 14 * sin (x * 3.0) then [46, 74, 92] else [228, 214, 186] )
fn osDokular = (
	makeDir OS_DOKU all:true
	osResim "parke.png" 512 512 osParke 2.2; osResim "parke_puruz.png" 256 256 osParkeP 1.0; osResim "karo_normal.png" 256 256 osKaroN 1.0
	osResim "yaprak_opak.png" 128 128 osYaprakO 2.2; osResim "yaprak.png" 128 128 osYaprakR 2.2; osResim "ekran.png" 256 160 osEkran 2.2; osResim "dis_manzara.png" 256 256 osDis 2.2; osResim "tablo.png" 180 128 osTablo 1.0 dogrusal:true -- a colour map with gamma 1.0 on purpose: the export must convert it
)
-- ---- materials: colours are given as sRGB-like 0..255 and stored linear ----
fn osLin c = color (255.0 * pow (c.r / 255.0) 2.2) (255.0 * pow (c.g / 255.0) 2.2) (255.0 * pow (c.b / 255.0) 2.2)
fn osMal ad c p = ( local m = CoronaPhysicalMtl(); m.name = ad; m.baseColor = osLin c; m.baseRoughness = p; m )
fn osMetal ad c p = ( local m = osMal ad c p; m.metalnessMode = 1; m )
fn osRenk ad ut:1.0 vt:1.0 = ( local b = Bitmaptexture filename:(OS_DOKU + ad); b.name = getFilenameFile ad; b.coords.U_Tiling = ut; b.coords.V_Tiling = vt; b )
fn osVeri ad ut:1.0 vt:1.0 = ( local b = Bitmaptexture bitmap:(openBitMap (OS_DOKU + ad) gamma:1.0); b.name = getFilenameFile ad; b.coords.U_Tiling = ut; b.coords.V_Tiling = vt; b )
fn osParla ad c g dk: yayar:true = ( local m = CoronaLightMtl(); m.name = ad; m.color = osLin c; m.intensity = g; m.emitLight = yayar; if dk != unsupplied do m.texmap = osRenk dk; m )
-- ---- geometry ----
fn osUV o s = ( local m = Uvwmap maptype:4; addModifier o m; m.width = s; m.length = s; m.height = s; o ) -- box projection, s cm per repeat
fn osYap o ad mt = ( o.name = ad; o.material = mt; o )
fn osKutu x1 x2 y1 y2 z1 z2 ad mt r:0 uv:0 = (
	local o = if r > 0 then ChamferBox width:(x2 - x1) length:(y2 - y1) height:(z2 - z1) fillet:r Fillet_Segments:2 smooth:on else Box width:(x2 - x1) length:(y2 - y1) height:(z2 - z1)
	o.pos = [(x1 + x2) / 2.0, (y1 + y2) / 2.0, z1]
	if uv > 0 do osUV o uv
	osYap o ad mt
)
fn osSil c r h ad mt kn:24 = osYap (Cylinder radius:r height:h sides:kn heightsegs:1 pos:c smooth:on) ad mt
-- ---- lights: n = direction the plane shines to ----
fn osIsik sekil c w h n g ad col = (
	local o = CoronaLight(); o.shape = sekil; o.width = w; o.height = h; o.intensity = g; o.color = col
	if sekil == 0 then o.pos = c
	else ( local z0 = -(normalize n), y0 = if (abs z0.z) > 0.9 then [0,1,0] else [0,0,1]; local x0 = normalize (cross y0 z0); o.transform = matrix3 x0 (cross z0 x0) z0 c )
	o.visibleDirectly = false; o.visibleRefl = true; o.visibleRefr = false; o.occludeOtherLights = false; o.name = ad; o
)
fn osKam ad c yaw pitch fov ev = ( -- yaw 0 = north, + = east
	local r0 = [cos yaw, -sin yaw, 0], f0 = [cos pitch * sin yaw, cos pitch * cos yaw, sin pitch], u0 = [-sin pitch * sin yaw, -sin pitch * cos yaw, cos pitch]
	local o = Freecamera fov:fov; o.transform = matrix3 r0 u0 (-f0) c; o.name = ad
	local m = CoronaCameraMod(); addModifier o m; m.colorMappingOverride = true
	local p = m.colorMappingPipeline
	while p != undefined do ( if isProperty p #colorMappingOperator_simpleExposure do p.colorMappingOperator_simpleExposure = ev; p = (try ( p.colorMappingOperator_nextOperator ) catch ( undefined )) )
	o
)

resetMaxFile #noPrompt
try ( if ColorPipelineMgr.Mode != #Gamma do ColorPipelineMgr.Mode = #Gamma ) catch () -- 3ds Max 2025 starts every new scene in OCIO mode: other textures from the same numbers, a darker and more saturated picture
units.SystemType = #centimeters; units.SystemScale = 1.0; units.DisplayType = #Metric; units.MetricType = #centimeters
setRefCoordSys #world
osLog "dokular"; osDokular()
global mParke = osMal "Parke" (color 180 130 90) 0.3; mParke.baseTexmap = osRenk "parke.png"; mParke.baseRoughnessTexmap = osVeri "parke_puruz.png"
global mDuvar = osMal "Duvar_Boya" (color 226 222 212) 0.85, mYesil = osMal "Duvar_Yesil" (color 122 148 132) 0.85, mTavan = osMal "Tavan_Boya" (color 238 238 234) 0.9
global mKaro = osMal "Karo" (color 232 234 232) 0.18, mAhsap = osMal "Ahsap" (color 150 104 68) 0.42, mBeyaz = osMal "Lake_Beyaz" (color 236 236 232) 0.25, mSiyah = osMal "Plastik_Siyah" (color 34 34 36) 0.35
( local n = CoronaNormal(); n.name = "karo_normal"; n.normalMap = osVeri "karo_normal.png"; n.addGamma = false; mKaro.baseBumpTexmap = n; mKaro.baseBumpMapAmount = 1.0 )
global mGranit = osMal "Tezgah_Koyu" (color 48 50 54) 0.12, mKrom = osMetal "Krom" (color 214 216 218) 0.16, mAyna = osMetal "Ayna" (color 245 246 246) 0.0, mTas = osMal "Tas" (color 206 196 178) 0.6
global mCam = osMal "Cam" (color 250 252 252) 0.0; mCam.refractionAmount = 1.0; mCam.useThinMode = true; mCam.baseIor = 1.5
global mPerde = osMal "Perde" (color 232 224 208) 0.8; mPerde.useThinMode = true; mPerde.translucencyFraction = 0.3; mPerde.translucencyColor = osLin (color 236 226 206)
global mYaprak = osMal "Yaprak" (color 90 130 60) 0.45; mYaprak.baseTexmap = osRenk "yaprak.png"; mYaprak.opacityTexmap = osRenk "yaprak_opak.png"; mYaprak.useThinMode = true; mYaprak.translucencyFraction = 0.3; mYaprak.translucencyColor = osLin (color 130 170 60)
global mKumas = osMal "Kumas_Kirmizi" (color 176 52 44) 0.8, mKumasGi = osMal "Kumas_Gi" (color 140 92 86) 0.8
global mOturak = CoronaRaySwitchMtl(); mOturak.name = "Oturak"; mOturak.directMtl = mKumas; mOturak.reflectMtl = mKumas; mOturak.refractMtl = mKumas; mOturak.giMtl = mKumasGi -- red to the eye, less colour bleeding
global mTablo = osMal "Tablo" (color 200 200 200) 0.5; mTablo.baseTexmap = osRenk "tablo.png"
global mEkran = osParla "Ekran" (color 255 255 255) 1.6 dk:"ekran.png", mDis = osParla "Dis_Resim" (color 255 255 255) 2.2 dk:"dis_manzara.png" yayar:false, mLamba = osParla "Lamba_Camı" (color 255 226 190) 7.0, mAmpul = osParla "Ampul" (color 255 214 170) 9.0 yayar:false
global mDolap = Multimaterial numsubs:2; mDolap.name = "Dolap_Coklu"; mDolap.materialList[1] = mBeyaz; mDolap.materialList[2] = mSiyah

-- shell: closed boxes, floor and ceiling one piece over both rooms
osLog "kabuk"
osKutu -20 830 -20 420 -10 0 "Zemin" mParke uv:200
osKutu -20 830 -20 420 270 280 "Tavan" mTavan
osKutu -20 0 0 400 0 90 "Duvar_Bati_Alt" mDuvar; osKutu -20 0 0 400 230 270 "Duvar_Bati_Ust" mDuvar; osKutu -20 0 0 120 90 230 "Duvar_Bati_Guney" mDuvar; osKutu -20 0 260 400 90 230 "Duvar_Bati_Kuzey" mDuvar
osKutu -20 830 400 420 0 270 "Duvar_Kuzey" mDuvar; osKutu -20 505 -20 0 0 270 "Duvar_Guney_Salon" mYesil; osKutu 505 830 -20 0 0 270 "Duvar_Guney_Mutfak" mDuvar; osKutu 810 830 0 400 0 270 "Duvar_Dogu" mDuvar
osKutu 500 510 0 150 0 270 "Duvar_Ara_Guney" mDuvar; osKutu 500 510 240 400 0 270 "Duvar_Ara_Kuzey" mDuvar; osKutu 500 510 150 240 210 270 "Duvar_Ara_Lento" mDuvar
osKutu 498 512 150 154 0 210 "Kasa_Guney" mAhsap; osKutu 498 512 236 240 0 210 "Kasa_Kuzey" mAhsap; osKutu 498 512 154 236 206 210 "Kasa_Ust" mAhsap
-- window
osKutu -14 -6 120 126 90 230 "Pencere_Kasa_1" mBeyaz; osKutu -14 -6 254 260 90 230 "Pencere_Kasa_2" mBeyaz; osKutu -14 -6 126 254 90 96 "Pencere_Kasa_3" mBeyaz; osKutu -14 -6 126 254 224 230 "Pencere_Kasa_4" mBeyaz; osKutu -14 -6 187 193 96 224 "Pencere_Kasa_5" mBeyaz
osKutu -10.4 -9.6 126 187 96 224 "Pencere_Cam_1" mCam; osKutu -10.4 -9.6 193 254 96 224 "Pencere_Cam_2" mCam
osYap (Plane width:900 length:600 widthsegs:1 lengthsegs:1 transform:(matrix3 [0,1,0] [0,0,1] [1,0,0] [-300,190,200])) "Dis_Manzara" mDis
osYap (Plane width:64 length:96 widthsegs:1 lengthsegs:1 transform:(matrix3 [0,1,0] [0,0,1] [1,0,0] [3,223,180])) "Perde_01" mPerde
osKutu 1 6 188 258 228 232 "Perde_Kutusu" mBeyaz
-- furniture of the Salon
osLog "esyalar"
osKutu 180 320 190 270 72 76 "Masa_Tabla" mAhsap r:0.6 uv:120
for q in #([188,198,0], [312,198,0], [188,262,0], [312,262,0]) do osSil q 2.5 72 (uniqueName "Masa_Ayak_") mKrom
for q in #([215,165,0], [285,165,0], [250,297,0]) do (
	osYap (ChamferCyl radius:17 height:5 fillet:1.5 Fillet_Segments:2 sides:28 smooth:on pos:(q + [0,0,43])) (uniqueName "Tabure_Oturak_") mOturak
	for a in #(30, 150, 270) do osSil (q + [11 * cos a, 11 * sin a, 0]) 1.3 43 (uniqueName "Tabure_Ayak_") mSiyah kn:10
)
( local t = Teapot radius:9 segs:8 smooth:on pos:[225,232,76]; osYap t "Caydanlik" mKrom )
osKutu 45 85 325 365 0 62 "Kaide" mBeyaz r:0.5
( local g = Geosphere radius:20 segs:36 baseType:2 smooth:on pos:[65,345,86]; addModifier g (Noisemodifier scale:16 strength:[9,9,9] fractal:true iterations:3 seed:7); osYap g "Heykel_Yogun" mTas ) -- dense mesh, 25920 faces
osKutu 330 410 398.5 400 85 205 "Ayna_Cerceve" mSiyah; osKutu 333 407 398.1 398.4 88 202 "Ayna_Cam" mAyna
osKutu 497 500 40 140 95 160 "Ekran_Govde" mSiyah; osYap (Plane width:96 length:61 widthsegs:1 lengthsegs:1 transform:(matrix3 [0,-1,0] [0,0,1] [-1,0,0] [496.8,90,127.5])) "Ekran_01" mEkran
osKutu 150 240 0 2.5 120 184 "Tablo_01" mTablo; ( local u = Uvwmap maptype:0; addModifier $Tablo_01 u; u.axis = 1; u.width = 90; u.length = 64 )
osSil [100,45,0] 11 2 "Lambader_Taban" mSiyah; osSil [100,45,2] 1.2 146 "Lambader_Govde" mKrom kn:12; osYap (Sphere radius:7.4 segs:24 smooth:on pos:[100,45,156]) "Lambader_Ampul" mAmpul
osYap (Cylinder radius:26 height:4 sides:40 smooth:on pos:[250,210,266]) "Tavan_Lamba" mLamba
-- plant: trunk and pot closed, leaves open sheets in one mesh
osYap (Cone radius1:12 radius2:16 height:28 sides:28 smooth:on pos:[440,350,0]) "Bitki_Saksi" mTas; osSil [440,350,28] 1.5 70 "Bitki_Govde" mAhsap kn:10
(
	local v = #(), f = #(), uvs = #()
	for i = 0 to 27 do (
		local a = i * 137.5, h = 45 + i * 2.6, e = 15 + 40.0 * i / 27.0, d = [cos a * cos e, sin a * cos e, sin e], yan = [-sin a, cos a, 0], k = [440,350,h], b = v.count
		join v #(k - yan * 7, k + yan * 7, k + yan * 7 + d * 24, k - yan * 7 + d * 24); join f #([b + 1, b + 2, b + 3], [b + 1, b + 3, b + 4]); join uvs #([0,0,0], [1,0,0], [1,1,0], [0,1,0])
	)
	local o = mesh vertices:v faces:f; setNumTVerts o uvs.count; for i = 1 to uvs.count do setTVert o i uvs[i]
	buildTVFaces o; for i = 1 to f.count do setTVFace o i f[i]; update o; osYap o "Bitki_Yaprak" mYaprak
)
-- shelf bracket pair: the second node is mirrored (negative determinant)
for i = 1 to 2 do ( local o = L_Ext sideLength:22 frontLength:14 sideWidth:3 frontWidth:3 height:4 pos:[0,0,0]; osYap o ("Raf_Destek_" + i as string) mKrom; o.transform = (if i == 2 then scaleMatrix [-1,1,1] else matrix3 1) * (rotateXMatrix -90) * (transMatrix [(if i == 1 then 354 else 446), 0, 172]) )
osKutu 340 460 0 24 172 175 "Raf" mAhsap r:0.4 uv:120
-- kitchen: Mutfak_* is named in light lists
osKutu 560 800 340 400 0 86 "Mutfak_Dolap" mDolap; ( local o = $Mutfak_Dolap; convertToMesh o; for i = 1 to getNumFaces o do setFaceMatID o i (if (getFaceNormal o i).z > 0.5 then 2 else 1) )
osKutu 556 804 336 400 86 90 "Mutfak_Tezgah" mGranit r:0.4; osKutu 560 800 398.8 400 90 150 "Mutfak_Karo" mKaro uv:15
osKutu 560 800 365 400 150 225 "Mutfak_Ust_Dolap" mBeyaz r:0.3
for i = 0 to 3 do osKutu (616 + i * 60) (618 + i * 60) 337.2 340 30 60 (uniqueName "Mutfak_Kulp_") mKrom
osSil [700,366,90] 9 20 "Mutfak_Kavanoz" mTas
osSil [660,180,196] 16 14 "Avize_Baslik" mSiyah; osYap (Cylinder radius:14.5 height:0.4 sides:32 pos:[660,180,195.4]) "Avize_Cam" mAmpul
( local s = SplineShape pos:[660,180,210]; addNewSpline s; for p in #([660,180,210], [664,181,230], [657,179,250], [660,180,270]) do addKnot s 1 #smooth #curve p; updateShape s; s.render_renderable = true; s.render_displayRenderMesh = true; s.render_thickness = 1.0; s.render_sides = 10; osYap s "Avize_Kablo" mSiyah )
-- objects the export must leave out: a guide by name, a hidden box
osKutu 0 810 0 400 300 301 "Plan_Kilavuz" mSiyah; ( local o = osKutu 200 260 40 100 0 60 "Gizli_Kutu" mKumas; o.isHidden = true )

-- freeze the mapping: a Uvwmap whose gizmo was never moved by hand is centred again when the file is loaded, and the picture on the wall would shift by half its height
for o in (for p in objects where (for m in p.modifiers where (classOf m) == Uvwmap collect m).count > 0 collect p) do convertToMesh o

osLog "isiklar"
( local p = osIsik 1 [-1,190,160] 128 128 [1,0,0] 13.0 "Gun_Pencere_01" (color 224 240 255); p.excludeList = #($Mutfak_Dolap, $Mutfak_Tezgah, $Mutfak_Karo, $Mutfak_Ust_Dolap, $Mutfak_Kavanoz) + ($Mutfak_Kulp_* as array) ) -- daylight must not reach the kitchen units
( local p = osIsik 1 [195,60,262] 20 20 [0,-60,-110] 30.0 "Vurgu_Tablo" (color 255 238 214); p.excludeList = #($Tablo_01); p.excludeIncludeMod = true; p.visibleRefl = false )
osIsik 2 [660,180,195] 14 14 [0,0,-1] 60.0 "Avize_Isigi" (color 255 222 184)
osIsik 0 [100,45,156] 8 8 [0,0,-1] 14.0 "Lambader_Isigi" (color 255 214 170)
osKam "Sunum_01" [462,40,150] -50 -9 78 1.0
osKam "Sunum_02" [540,48,152] 32 -9 78 1.8
osKam "Sunum_03" [70,250,150] 98 -8 78 1.0

renderers.current = Corona()
( local cr = renderers.current; cr.denoise_filterType = 2; cr.denoise_blendAmount = 0.95; cr.shading_maxSampleIntensity = 6.0; cr.progressive_passLimit = OS_GECIS )
backgroundColor = color 0 0 0; useEnvironmentMap = false; renderWidth = OS_EN; renderHeight = OS_BOY
osLog ("nesne " + objects.count as string)
if saveMaxFile (OS_KOK + "sahne\\ornek.max") quiet:true useNewFile:true then osLog "kaydedildi" else osLog "HATA kaydedilemedi"
if OS_CIZ do (
	loadMaxFile (OS_KOK + "sahne\\ornek.max") quiet:true useFileUnits:true -- render what the file holds, not what the session holds: every later stage sees only the file
	makeDir (OS_KOK + "sahne\\cizim") all:true
	for c in cameras where matchPattern c.name pattern:"Sunum_*" do (
		local t0 = timeStamp(), d = OS_KOK + "sahne\\cizim\\" + c.name + ".png", b = render camera:c outputwidth:OS_EN outputheight:OS_BOY vfb:false quiet:true
		b.filename = d; save b; close b; osLog (c.name + " " + ((timeStamp() - t0) / 1000.0) as string + " sn")
	)
)
osLog "BITTI"