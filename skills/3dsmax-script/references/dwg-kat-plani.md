# DWG kat planından model

Genel kurallar `SKILL.md`'de. Bu dersler 2026-12-25'te oradan olduğu gibi taşındı.

## DWG kat planından model (2026-12-24, örnek kat)
- Hazır yol: `D:\calisma\Projeler_2026\ornek_kat\3d_model\kaynak` (NOTLAR.md'yi oku). Oda ve balkon alanı çizimdeki m² ile karşılaştırılır; balkonu atlayınca döşemede delik kaldı. INSUNITS'e güvenme, birimi kapı ölçüsünden bul. Aynalı blokta polyline `vertices_in_wcs()` ile okunur. Oda etiketinin noktası yazının sol ucudur, komşu odaya düşebilir.
- Görüntü almadan önce `viewport.setLayout`, sonra `SetRenderLevel #smoothhighlights`; ters sırada tel kafes kalır. Viewport'ta simsiyah duvar varsayılan ışıktandır; ters yüzü işaretli hacimle ölç.
- İç görünüşten mobilya: örnek `kaynak\kat_ic.py` (duvar çerçevesi u/d/z, oluklu yüzey, kulpsuz çekmece, yuvarlak köşe). Görünüş ile plan ölçüsü çelişebilir, ikisini de oku.
- `polyop.autoSmooth` tek argüman alır, açı `o.autoSmoothThreshold`. Kutu kaplamada doku eki nesnenin ortasına ya da köşesine düşer: dokuyu eksiz yap (`kaynak\mermer_doku.py`), Mirror kullanma (kelebek deseni yapar).

## DWG'den kat + görünüşü verilmiş mobilya (2026-12-25, örnek daire)
- Hazır yol: `D:\calisma\Projeler_2026\ornek_daire\3d_model\kaynak` (NOTLAR.md'yi oku). `uret.py` modeli kurar ve dört denetim yapar: dörtgen ve kapalı ağ, iç içe geçme, lento ve pencere altı duvarı, havada duran parça. Biri kalırsa veri dosyası yazılmaz. Max scripti veriyi okur, 488 nesne 6 sn.
- DWG'de duvar çizgisi kapı ve pencerede kesilir: lento ve pencere altı duvarı ayrıca kurulmazsa boşluk kalır, ağ ve çakışma denetimi bunu görmez. `denet.py` içindeki `lento()` görür.
- Önce bütün paftanın yazılarını dök: tasarımcı notu görünüşün uzağında durabilir (duvar kağıdı notu böyle kaçtı). Plan ile görünüş çelişirse ikisini de tabloya yaz, hangisini seçtiğini belirt.
- Görünüşü verilmiş mobilyayı `bindir.py` ile çizimin üstüne bindir; kırmızı (model) ile siyahın (çizim) ayrıldığı her yeri açıkla.
- İç içe geçmeyi kutuyla değil `manifold3d` ile tam hesapla (`kaynak\paket`): 833 katı 4 sn.
- Daireyi ortak alandan ayıran duvarı daireye yaz. Bölüm gizleyen kutu varsa her birini kapatıp dışarıdan bak: ortak alan kapanınca dairenin bir yanı açık kalmıştı.
- Ahşap damarı: veri dosyasında yüz numarası eksiyse UV 90 derece döner, raf ve tabla boyuna damarlı olur. Yuvarlak kulp gibi kısa parçayı döndürme.
- Hızlı önizleme: `kaynak\bakis.ms`, `k10RendTek` (takım tek başına, 640 kare). Beyaz mobilya beyaz fonda kaybolur: `bg_overrideDirect = true` + gri `bg_colorDirect`.
- "Düzelttim" demeden önce düzeltmeyi dosyada ara ve eski/yeni çıktıyı karşılaştır (`fark.py`): özetten okunan damar düzeltmesi koda hiç girmemişti.
