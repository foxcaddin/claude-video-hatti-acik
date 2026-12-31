-- Test of sahne_lib.ms: calls every building function once and compares the bounding box with the expected one. Run it once with a new 3ds Max or Corona version.
--   & max_is.ps1 -Kok D:\is\sinama -K A -Job sinama_lib.ms -Log D:\is\sinama\lib.txt        last line: KITAPLIK TAMAM or KITAPLIK HATALI. It RESETS the scene of that worker.
-- Leaves the objects and camera "Deneme" in the session: render it with derle_ciz.ms (no SN_SAHNE, SN_KAMERA='Deneme') to see normals and materials.
global CO_ROOT, CO_MAPS, CO_LOGFILE, CO_LAYER, CO_HATA, CO_KARE, CO_ADLAR, WK_LOG, WK_DIR, WK_JOB, SL_KOTU = 0
CO_LOGFILE = WK_LOG; CO_HATA = 0; CO_LAYER = undefined; CO_KARE = undefined; CO_ADLAR = #(); CO_ROOT = WK_DIR; CO_MAPS = WK_DIR + "maps\\"
deleteFile CO_LOGFILE; makeDir CO_MAPS
fileIn ((getFilenamePath WK_JOB) + "sahne_lib.ms") -- WK_JOB = path of this file
fn slBak nm o a b = (
	local ok = o != undefined and (distance o.min a) < 0.15 and (distance o.max b) < 0.15
	if not ok do SL_KOTU += 1
	coLog ((if ok then "tamam  " else "HATA   ") + nm + (if ok then "" else (" | " + (if o == undefined then "yok" else (o.min as string + " " + o.max as string)) + " | beklenen " + a as string + " " + b as string)))
)
fn slDogru nm ok = ( if not ok do SL_KOTU += 1; coLog ((if ok then "tamam  " else "HATA   ") + nm) )
fn slVur w x z = (intersectRay w (ray [x, 100, z] [0,1,0])) != undefined
fn slResim ad c1 c2 = ( local b = bitmap 64 64 color:c1; for y = 0 to 63 do setPixels b [0, y] (for x = 0 to 63 collect (if (x / 16 + y / 16) as integer / 2 * 2 == (x / 16 + y / 16) as integer then c1 else c2)); b.filename = CO_MAPS + ad; save b; close b )
fn slIs = (
	resetMaxFile #noPrompt
	units.SystemType = #centimeters; units.SystemScale = 1.0
	try ( if ColorPipelineMgr.Mode != #Gamma do ColorPipelineMgr.Mode = #Gamma ) catch ()
	renderers.current = Corona()
	slResim "sinama_renk.png" (color 200 150 90) (color 90 60 40); slResim "sinama_puruz.png" (color 120 120 120) (color 60 60 60); slResim "sinama_normal.png" (color 128 128 255) (color 150 128 240)
	coLayer "Sinama"
	local mA = mk "A" (color 200 60 40) 0.4, mB = mkMetal "B" (color 200 200 205) 0.2, mC = mkTex "C" "sinama_renk.png" 0.4 puruz:"sinama_puruz.png" bump:"sinama_renk.png" amt:0.05
	local mD = mkKumas "D" (color 70 90 120) 0.8 "sinama_normal.png" 0.5, mE = mkCam "E" (color 235 245 240), mF = mkFilm "F" (color 230 235 235) fl:"sinama_puruz.png", mG = mkGlow "G" (color 255 240 220) 2.0 fl:"sinama_renk.png", mH = mkAyri "H" mA mD
	slDogru "malzemeler" ((classOf mA) == CoronaPhysicalMtl and mB.metalnessMode == 1 and mC.baseTexmap != undefined and mD.baseBumpTexmap != undefined and (classOf mG) == CoronaLightMtl and (classOf mH) == CoronaRaySwitchMtl and CO_HATA == 0)
	slDogru "duz veri dokusu gamma 1.0" (abs (mC.baseRoughnessTexmap.bitmap.gamma - 1.0) < 0.001)
	hp [250, 150, -0.1] 900 700 "Zemin" (mk "Z" (color 190 190 190) 0.6)
	slBak "bx" (bx 0 40 0 30 0 20 "Kutu" mA) [0,0,0] [40,30,20]
	slBak "bx r uv" (bx 60 100 0 30 0 20 "Kutu_Yuvarlak" mC r:1.0 uv:20) [60,0,0] [100,30,20]
	slBak "cy yatay" (cy [120,5,10] [170,5,10] 5 "Silindir" mB) [120,0,5] [170,10,15]
	slBak "cy koni" (cy [195,10,0] [195,10,30] 10 "Koni" mB r2:4) [185,0,0] [205,20,30]
	local w = wx 0 200 200 212 0 120 "Duvar_X" mA holes:#(#(30, 80, 0, 90), #(120, 160, 40, 90))
	slBak "wx" w [0,200,0] [200,212,120]
	-- ray through the door, the window and the wall
	slDogru "wx delikler" (not (slVur w 55 40) and not (slVur w 140 60) and (slVur w 100 60) and (slVur w 55 105))
	local v = wy (-12) 0 212 330 0 120 "Duvar_Y" mA holes:#(#(250, 290, 40, 90))
	slBak "wy" v [-12,212,0] [0,330,120]
	slDogru "wy delik" ((intersectRay v (ray [-100, 270, 60] [1,0,0])) == undefined and (intersectRay v (ray [-100, 230, 60] [1,0,0])) != undefined)
	local dose = sl #([240,200], [340,200], [340,300], [240,300]) 10 15 "Doseme" mC holes:#(#([270,230], [310,230], [310,270], [270,270])) uv:50
	slBak "sl" dose [240,200,10] [340,300,15]
	slDogru "sl delik" ((intersectRay dose (ray [290, 250, 100] [0,0,-1])) == undefined)
	slBak "exX" (exX #([0,0], [20,0], [0,30]) 360 400 "Kesit_X" mA) [360,0,0] [400,20,30]
	slBak "exY" (exY #([420,0], [440,0], [420,30]) 0 40 "Kesit_Y" mA) [420,0,0] [440,40,30]
	slBak "wr" (wr #([360,100,2], [420,100,2], [420,140,2]) 4 "Kablo" mB r:8) [360,98,0] [422,140,4]
	slBak "wr yassi" (wr #([360,160,5], [420,160,5]) 2 "Serit" mB rw:6) [360,157,4] [420,163,6]
	slBak "rv" (rv #([0,0], [10,0], [14,20], [13,20], [9,1], [0,1]) [460,20,0] "Kase" mE) [446,6,0] [474,34,20]
	slBak "vp" (vp [100,199,60] 40 30 [0,-1,0] "Levha" mG) [80,199,45] [120,199,75]
	slBak "hp" (hp [380,220,1] 40 20 "Kagit" mC) [360,210,1] [400,230,1]
	local p = coMerge #(bx 0 60 0 30 40 44 "p" mC, cy [5,5,0] [5,5,40] 2 "p" mB, cy [55,25,0] [55,25,40] 2 "p" mB) "Sehpa"
	slDogru "coMerge" (classOf p.material == Multimaterial and p.material.numsubs == 2 and p.min == [0,0,0])
	local p2 = coMerge #(p, bx 20 30 10 20 44 54 "p" mA) "Sehpa2"
	slDogru "coMerge ic ice" (p2.material.numsubs == 3 and p2.material.materialList[getFaceMatID p2 p2.numfaces] == mA)
	slBak "coPut 90" (coPut p2 [480,100,0] 90) [450,100,0] [480,160,54]
	slBak "coInst 180" (coInst p2 [480,260,0] 180) [420,230,0] [480,260,54]
	local ah = coWoodUV (bx 520 620 0 20 0 5 "Tahta" mC) 1 50.0 0.0 0.0, u = for i = 1 to getNumTVerts ah collect (getTVert ah i).x
	slDogru "coWoodUV gercek olcu" (abs ((amax u) - 620 / 50.0) < 0.001) -- long faces: u = x / 50 cm
	local ilk = (getTVert ah 1).x; coUVKaydir ah [0.25,0,0]
	slDogru "coUVKaydir" (abs ((getTVert ah 1).x - ilk - 0.25) < 0.001)
	local m = coPad #([0,0], [20,1], [40,0]) 25 23 8 6 3 2 "Minder" mD
	slDogru ("coPad " + m.min as string + " " + m.max as string) ((m.max.x - m.min.x) > 48 and (m.max.x - m.min.x) < 51)
	m.pos = [560, 120, 10]
	slBak "coLoad yok ise kayit" (bx 0 1 0 1 -1 0 "x" mA) [0,0,-1] [1,1,0]
	local h0 = CO_HATA; coLoad "olmayan_model" mA; slDogru "eksik model sayilir" (CO_HATA == h0 + 1); CO_HATA = h0
	local l = coRectLight [250, -150, 300] 300 200 [0,0.6,-0.8] 12 "Isik_Dikdortgen"
	slDogru "coRectLight yonu" ((distance (-l.transform.row3) (normalize [0,0.6,-0.8])) < 0.001)
	coDiscLight [100, 190, 110] 10 20 "Isik_Disk"
	-- the same yaw/pitch/roll/focal as izdus.ps1: a point is projected by hand and by the camera matrix
	local c = coCam "Deneme" [250, -420, 300] 0 -30 2 700 wpx:960 ev:0.5, q = [100,200,120] * (inverse c.transform)
	slDogru ("coCam " + [480 + 700 * q.x / -q.z, 270 - 700 * q.y / -q.z] as string) (abs (c.fov - 2 * atan (480 / 700.0)) < 0.01 and q.z < 0)
	coRender w:960 h:540 gecis:12
	local n = 0; for o in geometry where (getPolygonCount o)[1] == 0 do n += 1
	slDogru "bos nesne yok" (n == 0)
)
try ( with redraw off ( slIs() ) ) catch ( SL_KOTU += 1; coLog ("HATA " + (getCurrentException())) )
coLog (if SL_KOTU == 0 then "KITAPLIK TAMAM" else ("KITAPLIK HATALI: " + SL_KOTU as string + " madde"))