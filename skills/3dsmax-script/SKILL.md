---
name: 3dsmax-script
description: Kullanıcının 3ds Max / MAXScript çalışma kuralları — sürüm adlandırma (c,NN), yeni açılmış Max'te gerçek buton testi, proje notlarını okuma, model kalitesi (quad topoloji) ve sahne analizi tuzakları. 3ds Max ile ilgili HER işte kullan: .ms/.mcr script yazma, düzeltme, yeni sürüm kaydetme, Max sahnesini analiz etme, SketchUp/DWG→Max aktarma, tefriş/yerleştirme, unwrap, Listener hatası düzeltme — kullanıcı "skill" demese bile.
---

# 3ds Max / MAXScript

Kullanıcı deneyimli bir CGI profesyoneli; ilk çalıştırmada çıkan hataya ve yarım işe tahammülü yok.

## Başlarken
- Proje klasöründeki `CLAUDE.md`, `NOTLAR.md`, `ILERLEME.md`, `README.md`'yi önce oku; proje notu bu dosyadan önce gelir.
- Listener hatası gelirse yalnız ilgili kısmı düzelt.

## Sürüm
- Her sürüm ayrı dosya: `Ad c,01.ms`, `c,02`… En yüksek `c,NN`'in bir sonrası. Eskileri silme. Numarayı script ve rollout başlığına da yaz.
- Proje klasörü yoksa `C:\Users\kullanici\Documents`.

## Kod tuzakları
- Bütün fonksiyonları dosyanın en üstünde `global` bildir; sonra tanımlanan fonksiyon temiz Max'te "undefined" olur.
- MAXScript büyük/küçük harf ayırmaz (`C` = `c`). Struct üye başlatıcısında `local` kullanma.
- Max 2023 Unwrap API notları: `D:\calisma\unwrap\docs\unwrap_api.md`.

## Teslimden önce test (zorunlu)
"Test edildi" = **yeni açılmış** Max'te kullanıcının yaptığı gibi çalıştırılıp geçti.
1. `3dsmax.exe -U MAXScript wrapper.ms`; wrapper önce en üst seviyede `fileIn <script>`, sonra `fileIn max_kopru.ms`. Köprü üzerinden (`Invoke-Max 'fileIn …'`) yüklemek üst seviye hatalarını gizler, test sayılmaz.
2. "MAXScript FileIn Exception" penceresi çıktı mı bak.
3. Gerçek butonlara bas (`rollout.btX.pressed()`; CustButton için WM_LBUTTONDOWN/UP). Boş seçim ve varsayılan yolu da dene.
4. Viewport'u Edged Faces açıkken yakın açılardan gözle incele.

Köprü: `D:\calisma\Projeler_2026\ornek_site\kopru\` (`MaxKopru.ps1`, `max_kopru.ms`). Buton tıklama: `D:\calisma\analiz\kopru\ui_tikla.ps1`.

Test yapılamadıysa açıkça söyle.

## Geometri kalitesi
- Elde Edit Poly ile modellenmiş gibi: yalnız quad; çapraz kenar, duvarda gömülü dikdörtgen, kutular arası dikiş, iç içe model, çakışan eş düzlemli yüz yok.
- Cam korkuluk tek kutu (6 quad); pencere camı ayrı eleman, 1 cm. İnce çubuklar tek obje; tekrar edenler instance.
- Ağaçlara dokunma.
- Quad saymak yetmez; yakın plan görüntüyle doğrula.

## Sahne analizi / tefriş
- Binalar grup olmayabilir: katman mesh'lerini ("Layer:A_WALL") de say. Grup kutusu komşu binayı içerebilir; "ÇEVRE ŞEFFAF BİNALAR" kütlelerini çıkar.
- Odayı onu içeren en küçük binaya ata; çakışma denetimi yap.
- "Öğren ve uygula" = kaynağın her bölgesi (her kat, balkon, revak, dış alan). Yapılamayan bölgeyi son mesajda yaz.
- Bitti demeden her binanın görüntüsüne bak.

## Kamera ve render (açık sahnede)
- Render kullanıcının açık Max'inde alınmaz: otomatik yedeğin kopyası ayrı Max'te açılır (`-q -silent -U MAXScript`, sonra köprü), render orada alınır. 2026-12-23'te açık Max'teki render bellek hatası verdi, aynı sahne ayrı Max'te sorunsuz çıktı. Her komuttan sonra `setSaveRequired false` (yoksa ikinci Max otomatik yedeklerin üzerine yazar).
- Render'dan önce kadraja viewport'ta bak: `viewport.setCamera c; completeRedraw(); gw.getViewportDib()` (1 sn; render 2-3 dk).
- Physical kamera: `horizontal_shift` artı = kadraj SOLA, eksi = sağa; `vertical_shift` artı = kadraj aşağı.
- Kamera oda dışındaysa kesme düzlemi eksenle birlikte döner, yandaki dolabı keser: ekseni az döndür, kalanı shift ile al.
- Malzemesi doğru hızlı görüntü: `CoronaRenderer.CoronaFp.startInteractive()` sonra `getVfbContent 0 true false` (açı değişince 5-7 sn). Çözünürlüğü pencerenin boyu ve `interactive_resolutionWidth/Height` birlikte sınırlar; `interactive_resolutionLocked = true` yalnız görünen bölümü hesaplar, gerisi siyah kalır. MAXScript `render` bittikten sonra bu çağrı boş kare döndürür.
- "İki kare arasında fark yok" hazır demek değildir: boş (tek renk) ve yarısı siyah kareyi ayrıca ele, sonuca gözle bak.
- `pngio` ayarını `b.filename = ...` satırından önce yap (sonra yapılırsa etkisiz). `keyboard.escPressed` başka programda basılan Esc'yi de okur, döngü kesmek için kullanma. `on` ayrılmış sözcüktür, değişken adı olmaz.
- Max simge durumundayken `Start-MaxKopru` listener bulamaz: görünürlük şartı olmadan ana pencerenin MXS_Scintilla alanına yaz, imleci sona al, sayısal Enter gönder.
- Simge durumundaki Max'te `gw.getViewportDib()` hep eski kareyi verir: önce `Show-MaxArkada -MaxPid N` (öne gelmeden açar), bitince `-Simge`. Köprü koduna üst düzeyde `local` yazma, `( )` içine al.

## Teslim
- Açık Max'e eklenen şey (kamera vb.) iş bitince kullanıcıya kaydettirilir. `autoback` silinmeden önce `python ~/.claude/tools/max_yedek_fark.py yedek.max kayitli.max` çalıştırılır; KALDI ise silinmez, sorulur (2026-12-23: yeni mutfak kamerası yalnız yedekteydi). Yedekler `D:\calisma\Max_otomatik_yedek` içinde; `Documents\3ds Max 2023\autoback` oraya bağlantıdır, oradan silmek D'dekini siler. Bir numara geçici olarak eksik görünebilir: Max sıradaki yedeğin eskisini, yenisini yazmadan dakikalar önce siliyor (2026-12-24: 02 11:57'de yoktu, 12:06'da yenisi geldi).
Ne değişti, tam yol (`c,NN`), nasıl test edildi. Proje notunu güncelle.

## İş dersleri
Yalnız işine uyan dosyayı oku. Yeni ders önce o işin `NOTLAR.md`'sinde kalır; ikinci kez yaşanırsa aşağıdaki dosyaya yazılır, buraya değil.

| İş | Dosya |
|---|---|
| Aplik, lamba, fotoğraftan ya da teknik çizimden ölçülü ürün, FBX → Corona | `references/aplik-ve-urun.md` |
| DWG kat planından bina ya da daire, görünüşten mobilya | `references/dwg-kat-plani.md` |
| Corona iç mekân: kütüphaneden tefriş, gerçek doku, ışık, kamera, etkileşimli render, insan ekleme, Gemini denetimi | `references/corona-ic-mekan.md` |

Doku sırası her işte: Poliigon → model kütüphanesi → bilgisayar; kodla doku üretilmez.
