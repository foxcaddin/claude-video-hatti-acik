-- Sahnede_Yuru.ms denemesi, gorunmeyen Max'te (max-otomasyon\araclar\max_is.ps1 ile). Sahneyi KAYDETMEZ.
--   & max_is.ps1 -Kok D:\is -K Y -Job yuruyus_testi.ms -Deger @{YT_SAHNE='D:\is\sahne\ornek.max'} -Sec 500 -Log yt.log
--   YT_SAHNE: acilacak sahne (yoksa acik olan)   YT_KOK: proje.json klasoru ("" = arama kurali, "-" = proje.json yok say)   YT_RESIM: gorunum resimlerinin klasoru
-- Tuslar SG_YURU.G.Dene (tus kodu, basili) ile verilir; gercek klavye ve fare bununla denenmis olmaz.
global YT_SAHNE, YT_KOK, YT_RESIM, WK_JOB, WK_LOG, SG_YURU_KOK, SG_YURU_PANELSIZ, SG_YURU
fn ytYaz t = ( format "%\n" t; if WK_LOG != undefined and WK_LOG != "" do ( local h = if doesFileExist WK_LOG then (openFile WK_LOG mode:"at") else (createFile WK_LOG encoding:#utf8); format "%\n" t to:h; close h ) )
fn ytSina ad k x = ( ytYaz ((if k then "GECTI  " else "KALDI  ") + ad + "  " + (x as string)); if k then 0 else 1 )
(
	if YT_SAHNE != undefined and YT_SAHNE != "" do ( if not (loadMaxFile YT_SAHNE useFileUnits:true quiet:true) do throw ("sahne acilamadi: " + YT_SAHNE) )
	setSaveRequired false
	SG_YURU_PANELSIZ = true; SG_YURU_KOK = (if YT_KOK == undefined or YT_KOK == "" then undefined else YT_KOK)
	local dugum = objects.count, gizli = #(hideByCategory.lights, hideByCategory.cameras), esc = escapeEnable, tur = viewport.getType(), ort = ambientColor
	fileIn ((getFilenamePath WK_JOB) + "Sahnede_Yuru.ms") -- WK_JOB: worker.ms verir
	local Y = SG_YURU, G = Y.G, kaldi = 0
	kaldi += ytSina "yuklendi" (G != undefined and Y.hata == "") (Y.yer + " | birim " + (Y.bir as string) + " | zemin " + (Y.zemin as string) + " | " + Y.hata)
	if G == undefined do throw "SahneYuru yuklenemedi"
	ytYaz ("harita hazir: " + (Y.haritaVar as string) + "  sinir " + (Y.sinir as string))
	local t0 = timeStamp(), n = Y.haritaYenile()
	kaldi += ytSina "harita kuruldu" (Y.haritaVar and n > 0) ((n as string) + " ucgen, " + ((timeStamp() - t0) as string) + " ms")
	local nokta = #(); for q in Y.odalar where q[2] != undefined do ( append nokta (q[2] as double); append nokta (q[3] as double) )
	local u = G.Ulasim (dotNet.ValueToDotNetObject nokta (dotNetClass "System.Double[]"))
	ytYaz ("ulasilan alan " + ((u[1] * 16 / 10000.0) as string) + " m2 (cm sahnesinde)")
	for i = 1 to Y.odalar.count do kaldi += ytSina ("ulasilir: " + Y.odalar[i][1]) (u[i + 1] == 1) (#(Y.odalar[i][2], Y.odalar[i][3], Y.odalar[i][4]) as string)
	Y.basla()
	kaldi += ytSina "yuruyus acildi" (Y.acik and isValidNode Y.kam) (Y.kam.name)
	for i = 1 to Y.odalar.count do (
		G.Dene (48 + Y.odalar[i][5]) true; Y.adim 0.016; G.Dene (48 + Y.odalar[i][5]) false; Y.kamYaz(); redrawViews()
		local x = Y.px, yy = Y.py, enDar = true
		G.Dene 87 true; for k = 1 to 120 do ( Y.adim 0.016; if not (G.Bos Y.px Y.py) do enDar = false ); G.Dene 87 false
		kaldi += ytSina ("oda " + Y.oda + ": 1,9 sn ileri") (enDar and (distance [x, yy] [Y.px, Y.py]) > 5 * Y.bir) ((distance [x, yy] [Y.px, Y.py]) / Y.bir)
		if YT_RESIM != undefined and YT_RESIM != "" do ( Y.odayaGit i; Y.kamYaz(); completeRedraw(); local b = gw.getViewportDib(); b.filename = YT_RESIM + "\\yer_" + (i as string) + ".png"; save b quiet:true; close b )
	)
	Y.odayaGit 1; local y0 = Y.yon; G.Dene 39 true; for k = 1 to 120 do Y.adim 0.016; G.Dene 39 false
	kaldi += ytSina "sag ok: 1,9 snde ~155 derece doner" (abs (Y.yon - y0 - 155) < 12 or abs (Y.yon + 360 - y0 - 155) < 12) (Y.yon - y0)
	for k = 1 to 60 do Y.adim 0.016
	G.Dene 67 true; for k = 1 to 120 do Y.adim 0.016; kaldi += ytSina "C: egilir" (abs ((Y.gozZ - Y.zemin) / Y.bir - 105) < 1) ((Y.gozZ - Y.zemin) / Y.bir); G.Dene 67 false
	t0 = timeStamp(); G.Dene 39 true; for k = 1 to 60 do ( Y.adim 0.016; Y.kamYaz(); redrawViews() ); G.Dene 39 false; ytYaz ("gorunum karesi: " + (((timeStamp() - t0) / 60.0) as string) + " ms, " + (getViewSize() as string))
	kaldi += ytSina "yururken escapeEnable kapali" (not escapeEnable) escapeEnable
	G.Dene 27 true; local s = Y.tikla(); G.Dene 27 false
	kaldi += ytSina "Esc bitirir, sahne eskisi gibi" (s == false and not Y.acik and objects.count == dugum and hideByCategory.lights == gizli[1] and hideByCategory.cameras == gizli[2] and escapeEnable == esc and viewport.getType() == tur and ambientColor == ort and not (getSaveRequired())) (#(objects.count, dugum, viewport.getType(), getSaveRequired()) as string)
	ytYaz ("TOPLAM KALDI: " + (kaldi as string))
)
