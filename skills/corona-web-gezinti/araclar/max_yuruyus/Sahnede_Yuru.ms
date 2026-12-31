-- Sahnede_Yuru.ms | 3ds Max penceresinde klavyeyle yuruyus (gorunum penceresi kalitesi; Corona gorunumu icin tarayici gezintisi gerekir)
-- Kullanim: sahne acikken bu dosyayi Max penceresine surukleyip birakin (ya da Scripting > Run Script). SahneYuru.cs yaninda durmali; ilk calismada derlenir.
-- W A S D / ok tuslari yurutur, sag fare tusu basiliyken fareyle bakilir, 1-9 odaya gider, Esc bitirir.
-- Odalar: sahnenin klasorundeki ya da bir ustundeki proje.json (odalar, gecilir, atla, disari). Yoksa sahnenin kameralari, o da yoksa acik perspektif gorunum.
-- Carpisma haritasi: proje.json yanindaki veri\engel_haritasi.bin; yoksa ilk yuruyuste sahneden hesaplanir (1 milyon ucgen: 20-60 sn) ve <Kok>\max\yuruyus'a yazilir.
-- Sahneye kalici bir sey eklemez: gecici kamera bitince silinir, gorunum eski haline doner. Kapi kanatlari carpar: proje.json "gecilir": ["Kapi_Kanat*"] ile acilir.
-- Istege bagli genel degiskenler (calistirmadan once): SG_YURU_KOK = proje.json klasoru, SG_YURU_PANELSIZ = true (panel acilmaz, deneme icin)
global SG_YURU, sgYuruPanel, SG_YURU_KOK, SG_YURU_PANELSIZ
try ( if SG_YURU != undefined do SG_YURU.bitir() ) catch ()
try ( destroyDialog sgYuruPanel ) catch ()

struct sgYuruStr (
	klasor = "", kaynak = "", G = undefined, kam = undefined, acik = false, haritaVar = false, proje = "", hata = "", yer = "",
	bir = 1.0, zemin = 0.0, -- sahne birimi / cm; zemin yuksekligi
	px = 0.0, py = 0.0, yon = 0.0, egim = 0.0, goz = 165.0, gozZ = 165.0,
	hiz = 140.0, donus = 85.0, fareH = 0.14, carpisma = true,
	vx = 0.0, vy = 0.0, vd = 0.0, ve = 0.0, sonT = 0, eski = undefined, oda = "", kare = 0, sureT = 0.0, fps = 0.0, yenile = false, dikey = 58.0,
	odalar = #(), -- #(ad, x, y, bakis yonu, tus no, dikdortgenler, bakis yonu verildi mi); yon 0 = kuzey (+Y), 90 = dogu (+X)
	gecilir = #(), sinir = #(0.0, 0.0, 0.0, 0.0),

	fn derle = ( -- SahneYuru.cs -> SahneYuru_<ozet>.dll; Max yuklenen dosyayi kilitledigi icin adi icerige baglidir
		local cs = kaynak + "SahneYuru.cs"
		if not doesFileExist cs then ( hata = "SahneYuru.cs, bu dosyanın yanında olmalı."; false )
		else (
			local metin = (dotNetClass "System.IO.File").ReadAllText cs, dll = klasor + "SahneYuru_" + (bit.intAsHex (getHashValue metin 17)) + ".dll"
			if not doesFileExist dll do (
				local p = dotNetObject "System.Diagnostics.Process"
				p.StartInfo.FileName = (systemTools.getEnvVariable "WINDIR") + "\\Microsoft.NET\\Framework64\\v4.0.30319\\csc.exe"
				p.StartInfo.Arguments = "/nologo /target:library /platform:x64 /optimize+ /codepage:65001 \"/out:" + dll + "\" \"" + cs + "\""
				p.StartInfo.UseShellExecute = false; p.StartInfo.CreateNoWindow = true; p.StartInfo.RedirectStandardOutput = true
				if doesFileExist p.StartInfo.FileName then ( p.Start(); local c = p.StandardOutput.ReadToEnd(); p.WaitForExit(); if p.ExitCode != 0 do hata = "Derleme hatası: " + c ) else hata = "csc.exe yok (.NET Framework 4 gerekir)."
			)
			if doesFileExist dll then ( dotNet.loadAssembly dll; G = dotNetClass "SahneYuru"; G != undefined ) else false
		)
	),
	fn kameraYeri tm &x &y &yn = ( x = tm.row4.x; y = tm.row4.y; local f = -tm.row3; if abs f.x > 0.001 or abs f.y > 0.001 do yn = atan2 f.x f.y ),
	fn kati o = ( -- carpisilan nesne mi
		local v = superClassOf o == GeometryClass and classOf o != TargetObject and not o.isHidden and o.layer.on and o != kam
		if v do for q in gecilir where matchPattern o.name pattern:q do v = false
		v
	),
	fn sahneyeBak = ( -- birim, zemin, sinirlar, odalar
		bir = 1.0; try ( bir = (units.decodeValue "100cm") / 100.0 ) catch ()
		if bir <= 0 do bir = 1.0
		odalar = #(); gecilir = #(); local kutu = undefined
		if proje != "" do (
			local h = G.ProjeOku proje
			if h != "" then ( hata = "proje.json okunamadı: " + h ) else (
				gecilir = (G.Desenler "gecilir") + (G.Desenler "atla") + (G.Desenler "disari")
				local enAlt = 1e9
				for i = 1 to (G.OdaSay()) do (
					local s = G.OdaSayi (i - 1), d = for v in (G.OdaDik (i - 1)) collect (v * bir), b = G.OdaBas (i - 1)
					enAlt = amin #(enAlt, s[2])
					for k = 1 to d.count by 4 do ( if kutu == undefined do kutu = #(d[k], d[k + 1], d[k + 2], d[k + 3]); kutu = #(amin #(kutu[1], d[k]), amin #(kutu[2], d[k + 1]), amax #(kutu[3], d[k + 2]), amax #(kutu[4], d[k + 3])) )
					if b.count >= 2 then append odalar #(G.OdaAdi (i - 1), b[1] * bir, b[2] * bir, b[3], s[1] as integer, d, true)
					else if d.count >= 4 do append odalar #(G.OdaAdi (i - 1), undefined, undefined, 0.0, s[1] as integer, d, false)
				)
				if odalar.count > 0 do ( zemin = enAlt * bir; yer = "Odalar: proje.json" )
			)
		)
		if odalar.count == 0 do ( -- sahneden
			local a = [1e9, 1e9, 1e9], b = [-1e9, -1e9, -1e9]
			for o in geometry where kati o do ( a = [amin #(a.x, o.min.x), amin #(a.y, o.min.y), amin #(a.z, o.min.z)]; b = [amax #(b.x, o.max.x), amax #(b.y, o.max.y), amax #(b.z, o.max.z)] )
			if a.x > b.x do ( a = [-500, -500, 0] * bir; b = [500, 500, 300] * bir )
			zemin = (if a.z <= bir and b.z >= 50 * bir then 0.0 else a.z)
			for c in cameras where superClassOf c == Camera and odalar.count < 9 do (
				local x = 0.0, y = 0.0, yn = 0.0, z = c.transform.row4.z - zemin
				kameraYeri c.transform &x &y &yn
				if z > 60 * bir and z < 300 * bir do append odalar #(c.name, x, y, yn, odalar.count + 1, #(), true)
			)
			yer = "Yerler: sahnenin kameraları"
			if odalar.count == 0 do ( -- acik perspektif gorunum, o da yoksa sahnenin ortasi
				local x = (a.x + b.x) / 2, y = (a.y + b.y) / 2, yn = 0.0
				if viewport.getType() == #view_persp_user or viewport.getType() == #view_camera do ( local tm = inverse (viewport.getTM()); if tm.row4.x > a.x and tm.row4.x < b.x and tm.row4.y > a.y and tm.row4.y < b.y do kameraYeri tm &x &y &yn )
				odalar = #(#("Başlangıç", x, y, yn, 1, #(), true)); yer = "Yer: açık görünüm"
			)
			-- cok buyuk sahnede (arazi, gok kubbesi) yerlerin cevresindeki 100 x 100 m
			local ox = 0.0, oy = 0.0; for q in odalar do ( ox += q[2] / odalar.count; oy += q[3] / odalar.count )
			kutu = #(amax #(a.x, ox - 5000 * bir), amax #(a.y, oy - 5000 * bir), amin #(b.x, ox + 5000 * bir), amin #(b.y, oy + 5000 * bir))
		)
		sinir = #(kutu[1] - 40 * bir, kutu[2] - 40 * bir, kutu[3] + 40 * bir, kutu[4] + 40 * bir)
	),
	fn yerleriTamamla = ( if haritaVar do for q in odalar where q[2] == undefined or q[6].count > 0 and not q[7] do ( local e = G.EnAcik q[6]; if e.count == 3 then ( q[2] = e[1]; q[3] = e[2]; q[4] = G.EnUzunYon e[1] e[2] ) else ( q[2] = (q[6][1] + q[6][3]) / 2; q[3] = (q[6][2] + q[6][4]) / 2 ) ) ),
	fn benimHarita = klasor + "engel_" + (getFilenameFile (if maxFileName == "" then "adsiz" else maxFileName)) + ".bin",
	fn haritaAc = ( -- kendi hesapladigi harita ile boru hattinin haritasindan yenisi
		local ortakH = (if proje == "" then "" else (getFilenamePath proje) + "veri\\engel_haritasi.bin"), ben = benimHarita()
		haritaVar = false
		if ortakH != "" and G.DahaYeni ortakH ben then haritaVar = G.HaritaYukle ortakH (20.0 * bir) bir
		else haritaVar = G.HaritaYukle ben (20.0 * bir) 1.0
		yerleriTamamla(); haritaVar
	),
	fn haritaYenile = ( -- sahnedeki esyalarin zeminden 12-185 cm arasindaki izini cikarir
		local gecici = klasor + "yuru_ucgen.bin", f = fopen gecici "wb", n = 0, zA = zemin + 12 * bir, zU = zemin + 185 * bir
		for o in geometry where kati o and o.max.z > zA and o.min.z < zU and o.max.x > sinir[1] and o.min.x < sinir[3] and o.max.y > sinir[2] and o.min.y < sinir[4] do (
			local m = undefined
			try ( m = snapshotAsMesh o ) catch ()
			if m != undefined do (
				for i = 1 to m.numfaces do (
					local w = getFace m i, a = getVert m (w.x as integer), b = getVert m (w.y as integer), c = getVert m (w.z as integer)
					if (amax #(a.z, b.z, c.z)) > zA and (amin #(a.z, b.z, c.z)) < zU do (
						for p in #(a, b, c) do ( writeFloat f p.x; writeFloat f p.y; writeFloat f p.z )
						n += 1
					)
				)
				delete m
			)
		)
		fclose f
		G.HaritaKur gecici (benimHarita()) sinir[1] sinir[2] sinir[3] sinir[4] zA zU (4.0 * bir)
		deleteFile gecici
		haritaVar = G.HaritaYukle (benimHarita()) (20.0 * bir) 1.0
		yerleriTamamla()
		n
	),
	fn kamYaz = (
		local f = [cos egim * sin yon, cos egim * cos yon, sin egim], r = [cos yon, -sin yon, 0]
		undo off ( kam.transform = matrix3 r (cross r f) (-f) [px, py, gozZ] )
	),
	-- yatay gorus acisi pencere oranindan: dikeyde hep ayni genislikte gorulur
	fn gorusAcisi = ( local v = getViewSize(), en = v.x / (amax #(1.0, v.y)); amin #(110.0, 2 * atan ((tan (dikey / 2)) * en)) ),
	fn odayaGit i = (
		if i <= odalar.count and odalar[i][2] != undefined do (
			local q = odalar[i]
			oda = q[1]; px = q[2]; py = q[3]; yon = q[4]; egim = 0.0; vx = vy = vd = ve = 0.0; yenile = true
			if haritaVar do ( G.EnYakinBos px py; px = (G.SonX()) as float; py = (G.SonY()) as float )
		)
	),
	fn yukle = (
		kaynak = getFilenamePath (getThisScriptFilename())
		if SG_YURU_KOK != undefined and classOf SG_YURU_KOK == String then ( local k = SG_YURU_KOK; if k[k.count] != "\\" and k[k.count] != "/" do k += "\\"; if doesFileExist (k + "proje.json") do proje = k + "proje.json" )
		else if maxFilePath != "" do (
			if doesFileExist (maxFilePath + "proje.json") then proje = maxFilePath + "proje.json"
			else ( local ust = pathConfig.removePathLeaf (pathConfig.normalizePath maxFilePath); if ust != "" and doesFileExist (ust + "\\proje.json") do proje = ust + "\\proje.json" )
		)
		klasor = (if proje != "" then (getFilenamePath proje) + "max\\yuruyus\\" else (getDir #temp) + "\\sahnede_yuru\\")
		makeDir klasor all:true
		if derle() then ( sahneyeBak(); haritaAc(); odayaGit 1; true ) else false
	),
	-- dt saniyelik tek adim; bir sey degistiyse true dondurur
	fn adim dt = (
		local ox = px, oy = py, oyon = yon, oeg = egim, oz = gozZ
		local ileri = 0.0, yan = 0.0, dd = 0.0, de = 0.0
		if G.Tus 87 or G.Tus 38 do ileri += 1; if G.Tus 83 or G.Tus 40 do ileri -= 1
		if G.Tus 68 do yan += 1; if G.Tus 65 do yan -= 1
		if G.Tus 39 or G.Tus 69 do dd += 1; if G.Tus 37 or G.Tus 81 do dd -= 1
		if G.Tus 33 do de += 1; if G.Tus 34 do de -= 1
		if G.Tus 36 do ( egim = 0.0; ve = 0.0 )
		for i = 1 to odalar.count where odalar[i][5] >= 1 and odalar[i][5] <= 9 do if G.Tus (48 + odalar[i][5]) do odayaGit i
		local h = hiz * bir * (if G.Tus 16 then 2.2 else 1.0), b = sqrt (ileri * ileri + yan * yan)
		if b > 1 do ( ileri /= b; yan /= b )
		-- hiz yumusak artar ve azalir: ani sicrama olmaz
		local k = amin #(1.0, dt * 9.0), k2 = amin #(1.0, dt * 12.0)
		vx += ((ileri * sin yon + yan * cos yon) * h - vx) * k
		vy += ((ileri * cos yon - yan * sin yon) * h - vy) * k
		vd += (dd * donus - vd) * k2; ve += (de * donus * 0.6 - ve) * k2
		if abs vx < 0.5 * bir and abs vy < 0.5 * bir and b == 0 do ( vx = 0.0; vy = 0.0 )
		if abs vd < 0.3 and dd == 0 do vd = 0.0; if abs ve < 0.3 and de == 0 do ve = 0.0
		yon += vd * dt + (G.FareX()) * fareH; egim += ve * dt - (G.FareY()) * fareH
		egim = amax #(-80.0, amin #(80.0, egim)); if yon > 360 do yon -= 360; if yon < -360 do yon += 360
		if vx != 0 or vy != 0 do (
			if carpisma and haritaVar then (
				G.Ilerle px py (vx * dt) (vy * dt)
				local yx = (G.SonX()) as float, yy = (G.SonY()) as float
				if dt > 0 do ( if abs (yx - px) < 0.01 * bir do vx *= 0.5; if abs (yy - py) < 0.01 * bir do vy *= 0.5 )
				px = yx; py = yy
			) else ( px += vx * dt; py += vy * dt )
		)
		local hz = zemin + (if G.Tus 67 then 105.0 else goz) * bir
		gozZ += (hz - gozZ) * k; if abs (hz - gozZ) < 0.1 * bir do gozZ = hz
		local dg = yenile; yenile = false
		dg or ox != px or oy != py or oyon != yon or oeg != egim or oz != gozZ
	),
	fn nitrous = ( try ( NitrousGraphicsManager.GetActiveViewportSetting() ) catch ( undefined ) ),
	fn basla = (
		if not acik and G != undefined do (
			if not haritaVar do haritaYenile()
			local ns = nitrous(), gs = undefined
			if ns != undefined do try ( gs = #(ns.VisualStyleMode, ns.ShowEdgedFacesEnabled, ns.LightOption, ns.DefaultLightMode, ns.DefaultLightsFollowCamera) ) catch ()
			eski = #(viewport.getType(), viewport.getTM(), getActiveCamera(), getSaveRequired(), hideByCategory.lights, hideByCategory.cameras, hideByCategory.shapes, hideByCategory.helpers, gs, viewport.getGridVisibility viewport.activeViewport, viewport.numViews, viewport.getFOV(), getCurrentSelection(), ambientColor, escapeEnable)
			escapeEnable = false -- Esc yuruyusu bitirir, calisan scripti yarida kesmez
			undo off (
				clearSelection()
				kam = Freecamera name:"Yuruyus_Gecici_Kamera" fov:78 isSelected:false
				kam.wirecolor = color 90 90 90
				if oda == "" do odayaGit 1
				if haritaVar do ( G.EnYakinBos px py; px = (G.SonX()) as float; py = (G.SonY()) as float )
				gozZ = zemin + goz * bir
				kamYaz()
				if viewport.numViews > 1 do max tool maximize
				viewport.setCamera kam
				kam.fov = gorusAcisi()
				viewport.setGridVisibility viewport.activeViewport false
				hideByCategory.lights = true; hideByCategory.cameras = true; hideByCategory.shapes = true; hideByCategory.helpers = true
				if ns != undefined do try (
					ns.VisualStyleMode = #Realistic; ns.ShowEdgedFacesEnabled = false
					-- kamerayla gezen iki isik ve ortam isigi: tavan ve duvarlar karanlikta kalmaz
					ns.LightOption = #DefaultLight; ns.DefaultLightMode = #TwoLights; ns.DefaultLightsFollowCamera = true
				) catch ()
				ambientColor = color 105 105 105
			)
			vx = vy = vd = ve = 0.0; kare = 0; sureT = 0.0
			G.Basla(); sonT = timeStamp(); acik = true
			redrawViews()
		)
		acik
	),
	fn bitir = (
		if acik do (
			acik = false
			G.Bitir()
			undo off (
				try (
					hideByCategory.lights = eski[5]; hideByCategory.cameras = eski[6]; hideByCategory.shapes = eski[7]; hideByCategory.helpers = eski[8]
					if eski[3] != undefined and isValidNode eski[3] then viewport.setCamera eski[3]
					else ( viewport.setType (if eski[1] == #view_camera then #view_persp_user else eski[1]); viewport.setTM eski[2]; try ( viewport.setFOV eski[12] ) catch () )
					viewport.setGridVisibility viewport.activeViewport eski[10]
					local ns = nitrous()
					if ns != undefined and eski[9] != undefined do try ( ns.VisualStyleMode = eski[9][1]; ns.ShowEdgedFacesEnabled = eski[9][2]; ns.LightOption = eski[9][3]; ns.DefaultLightMode = eski[9][4]; ns.DefaultLightsFollowCamera = eski[9][5] ) catch ()
					ambientColor = eski[14]
					if eski[11] > 1 do max tool maximize
				) catch ()
				if isValidNode kam do delete kam
				try ( select (for o in eski[13] where isValidNode o collect o) ) catch ()
			)
			kam = undefined
			if not eski[4] do setSaveRequired false
			redrawViews()
			escapeEnable = eski[15]
		)
	),
	-- zamanlayici her tiklamada bunu cagirir
	fn tikla = (
		if acik do (
			if not isValidNode kam or G.Tus 27 then ( bitir(); false )
			else (
				local t = timeStamp(), dt = (t - sonT) / 1000.0
				sonT = t
				if dt < 0 or dt > 0.1 do dt = 0.1
				if adim dt do ( kamYaz(); redrawViews(); kare += 1; sureT += dt; if sureT >= 0.5 do ( fps = kare / sureT; kare = 0; sureT = 0.0 ) )
				true
			)
		)
	)
)
SG_YURU = sgYuruStr()

rollout sgYuruPanel "Sahnede yürüyüş" width:270 height:496 (
	button bBasla "Yürümeye başla" pos:[10,10] width:250 height:38
	label l1 "W A S D  ya da  ↑ ↓     yürü" pos:[14,58] width:245
	label l2 "← →  ya da  Q E             sağa sola dön" pos:[14,76] width:245
	label l3 "Sağ fare tuşu + fare      etrafa bak" pos:[14,94] width:245
	label l4 "Page Up / Page Down   yukarı aşağı bak" pos:[14,112] width:245
	label l5 "Home  düz bak    Shift  koş    C  eğil" pos:[14,130] width:245
	label l6 "Rakam  odaya git     Esc  bitir" pos:[14,148] width:245
	groupBox g1 "Odalar" pos:[8,172] width:254 height:134
	button o1 "" pos:[16,190] width:116
	button o2 "" pos:[138,190] width:116
	button o3 "" pos:[16,212] width:116
	button o4 "" pos:[138,212] width:116
	button o5 "" pos:[16,234] width:116
	button o6 "" pos:[138,234] width:116
	button o7 "" pos:[16,256] width:116
	button o8 "" pos:[138,256] width:116
	button o9 "" pos:[16,278] width:116
	spinner sHiz "Yürüme hızı (cm/sn) " range:[30,400,140] type:#integer pos:[60,316] width:190 fieldwidth:50
	spinner sGoz "Göz yüksekliği (cm) " range:[60,230,165] type:#integer pos:[62,338] width:188 fieldwidth:50
	spinner sFare "Fare hassasiyeti " range:[0.2,4,1] type:#float pos:[80,360] width:170 fieldwidth:50
	checkbox cCarp "Duvar ve eşyalara çarpınca dur" checked:true pos:[14,386]
	button bHarita "Eşyaları taşıdım: engelleri yenile" pos:[10,408] width:250
	label lDurum "" pos:[14,438] width:245 height:48
	timer tm interval:15 active:false

	fn durumYaz = (
		bBasla.text = (if SG_YURU.acik then "Yürüyüşü bitir (Esc)" else "Yürümeye başla")
		if SG_YURU.G == undefined or SG_YURU.hata != "" then lDurum.text = SG_YURU.hata
		else if not SG_YURU.haritaVar then lDurum.text = SG_YURU.yer + ". Engeller ilk başlatmada hesaplanır (büyük sahnede bir dakikayı bulabilir)."
		else if not SG_YURU.acik do lDurum.text = SG_YURU.yer + ". Hazır."
	)
	fn baslat = (
		if not SG_YURU.haritaVar do ( setWaitCursor(); lDurum.text = "Engeller hesaplanıyor..." )
		if not SG_YURU.acik do SG_YURU.basla()
		setArrowCursor()
		tm.active = SG_YURU.acik
		if SG_YURU.acik do ( setFocus bBasla; lDurum.text = "Yürüyüş açık." )
		durumYaz()
	)
	fn git i = ( if not SG_YURU.acik do baslat(); SG_YURU.odayaGit i; if SG_YURU.acik do ( SG_YURU.kamYaz(); redrawViews() ) )
	on sgYuruPanel open do (
		local d = #(o1, o2, o3, o4, o5, o6, o7, o8, o9), n = amin #(9, SG_YURU.odalar.count), bos = 22 * (5 - (amax #(1, (n + 1) / 2)))
		for i = 1 to 9 do if i <= n then ( local q = SG_YURU.odalar[i]; d[i].text = (if q[5] >= 1 and q[5] <= 9 then (q[5] as string) + "  " else "") + q[1] ) else d[i].visible = false
		if bos > 0 do ( g1.height -= bos; for c in #(sHiz, sGoz, sFare, cCarp, bHarita, lDurum) do c.pos = [c.pos.x, c.pos.y - bos]; sgYuruPanel.height -= bos )
		durumYaz()
	)
	on sgYuruPanel close do ( tm.active = false; SG_YURU.bitir() )
	on bBasla pressed do ( if SG_YURU.acik then ( tm.active = false; SG_YURU.bitir(); durumYaz() ) else baslat() )
	on o1 pressed do git 1
	on o2 pressed do git 2
	on o3 pressed do git 3
	on o4 pressed do git 4
	on o5 pressed do git 5
	on o6 pressed do git 6
	on o7 pressed do git 7
	on o8 pressed do git 8
	on o9 pressed do git 9
	on sHiz changed v do SG_YURU.hiz = v as float
	on sGoz changed v do SG_YURU.goz = v as float
	on sFare changed v do SG_YURU.fareH = 0.14 * v
	on cCarp changed v do SG_YURU.carpisma = v
	on bHarita pressed do ( tm.active = false; SG_YURU.bitir(); setWaitCursor(); lDurum.text = "Engeller hesaplanıyor..."; SG_YURU.haritaYenile(); setArrowCursor(); durumYaz() )
	on tm tick do (
		if SG_YURU.acik then ( if not (SG_YURU.tikla()) do ( tm.active = false; durumYaz() ) )
		else ( tm.active = false; durumYaz() )
	)
)

(
	SG_YURU.yukle()
	if SG_YURU_PANELSIZ != true do createDialog sgYuruPanel style:#(#style_titlebar, #style_border, #style_sysmenu, #style_minimizebox) escapeEnable:false
)
