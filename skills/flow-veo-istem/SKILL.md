---
name: flow-veo-istem
description: Görsel ve video istemi (prompt) yazarken, karakter tutarlılığı sağlarken, 2D/3D stil bloğu tanımlarken, Gemini, Google Flow (Veo 3.1 Lite) ya da CapCut web ile kare ve klip üretirken KULLAN.
---

# Kare ve Klip Üretimi

## Araçlar
Fiyat ve modeller değişir: tur başında ve sonunda bakiyeyi arayüzden oku.
- **Kareler:** Gemini (yalnız model **Neon**, efor **Orta**; başka moda geçme) ya da Flow Nano Banana (0 kredi). Bir filmin bütün kareleri aynı modelle.
- **Önce kod, sonra Veo** (hangi çekim hangi yolla: `veosuz-canlandirma` tablosu; 3B görünümlü dizide kilit anlar doğrudan klip)**:** ilk ve son kare hazır olunca her çekimde `python ~/.claude/tools/kare_kukla.py bak ilk.png son.png`. Değişen alan %6'ya kadarsa klip kodla yapılır (hoplama, kayma, düşme, baş eğme, göz kapanma, üzülme): kredi yok, karakter onaylı karenin aynısı. %6–12 arası önce kodla denenir, çekim "önce / sonra" diye bölünebilir. Uzun yürüyüş, sarılma ve gövdece dönüş Veo'da kalır. Çalışan iki örnek: `kare_kukla.py ornek`.
- **Klipler (kalanlar):** 9:16, model her zaman **Veo 3.1 Lite**; başka modele geçmeden kullanıcıya sor. Sıra: Flow (8 sn = 10 kredi, ilk + son kare, sesli) → Gemini "Video oluştur" (kredi düşmez, yalnız ilk kare) → ikisi de bitince CapCut web (Seedance 2.0 Mini, 5 sn = 15 kredi; önce bedelini söyle). Firefly ve yerel video modeli (LTX) kullanılmaz: kullanıcı ikisini de istemedi (2026-12-22). Serinin notu başka araç diyorsa o geçerli.
- Servise özgü tuzaklar: `kisa-animasyon-uretimi/references/dersler.md` (tarayıcı işinden önce ilgili bölümü oku).

## Tutarlılık
1. `03_bible.md`'de tek paragraf İngilizce **stil bloğu** ve karakter blokları; durağan görsel istemlerinde kelimesi kelimesine aynı. Stil bloğuna ışık rengi yazma; ışığı her istemde ayrı cümleyle ver.
2. Karakter sayfası (nötr arka plan; ön, yan, 3/4) ve hikaye nesnesi referansı.
3. Gerçek bir yer çizilecekse önce `python ~/.claude/tools/mekan_defteri.py bul "Adana Garı"`: daha önce çizildiyse o görsel referans verilir (iki filmde iki ayrı Büyük Saat ve iki ayrı gar çıkmıştı); ilk kez çiziliyorsa film bitince `ekle`. Mekan başına **tek ana geniş plan**; bütün kareler ondan düzenlemeyle türetilir. Bu tutarlılık içindir, filmin tek kadrajı olsun diye değil: her klip için ayrıca hangi yakın planın kesileceğini yaz (`yeniden_kadraj.py`, ölçek 1,5–2,2). Yüzü çok yakından isteyen 2–3 duygu anında aynı kareyi 1. referans verip "same scene, camera moved closer" ile ayrı yakın kare üret (Gemini, 0 kredi). Sonuç karesi eylem karesinden türetilir. Son çekimin karesi önceki kareden değil, plaka + karakter referansından istenir; ardışık türetme kopya üretir.
4. Düzenleme istemi kısa ve tek değişiklikli: korunacak kare 1. referans, doğru karakter 2. referans, renk sözle.
5. Kamera ve boy sayıyla: "lens 3 cm above the ground, horizon in the lower third", "exactly as wide as the turtle's shell", "characters 30% smaller".
6. İlk ve son karede hikaye nesnesinin boyu %10'dan fazla farklı olmasın; klip nesneyi uzatır. Son karede yanlış olan klipte de yanlış çıkar.
7. Küçük renk/nesne kusurunu yerelde düzelt (temiz plaka yaması, maskeli renk).
8. **Poz sayfası** (kukla filmi ve kodla hareket): bir karakterin filmde gereken pozlarını ayrı ayrı üretme; ayrı üretimde karakter başka çizime dönüşüyor (6. bölüm, kusur 5). Pozları **tek görselde** iste, sonra `python ~/.claude/tools/sayfa_bol.py bol sayfa.png gorseller/<ad>_pozlar --ad <ad>` ile saydam, hizalı karelere ayır ve `kontak.jpg`'ye bak.
   - **Boy:** araç her poza hangi plana yettiğini yazar (`kukla-film-kalitesi` tablosu: orta planda oyuncu kare yüksekliğinin en az %18'i = 346 px, yakın planda %30'u = 576 px; kısa poz büyütülünce bulanır). Başlangıç: dik duran karakterde sayfa başına 4 poza kadar, yatay (dört ayaklı, kuş) ya da küçük karakterde 2 poz; sonra tahmin etme, aracın yazdığına bak. Ölçülenler (1344x756 ve 1376x768 sayfalar): dik duran karakterin 4 pozu 635-691 px, 2 pozu 612-619 px; kuşun 4 pozu 269-375 px, ayının 6 pozu 302-349 px (çoğu orta plana da yetmedi). İndirilen görselin boyutu yola göre değişiyor (eldeki klasörlerde uzun kenar 1344 ile 2720 px arası; 6. ve 7. bölümün görselleri 2688x1512): görsel inince boyutuna bak.
   - **Poz sığmazsa ya da araç "yetmez" derse:** yakın planda kullanılacak pozları ikinci sayfaya al (sayfa başına 2 poz) ve ikinci sayfayı birinci sayfayı referans vererek iste. "Tek görsel" kuralının amacı aynı çizimdir, sayfa sayısı değil (referanslı ikinci sayfa denenmedi).
   - **Oynatılacak pozda** (yürüyüş, el ya da kuyruk hareketi) bacaklar, kollar ve kuyruk birbirine ve gövdeye değmeden ayrık dursun: kod parçaları tek görselin üstünde maskeyle ayırır (`kukla.py`), ayrı parça görseli istenmez.

   İstem kalıbı (stil ve karakter bloğu 1. maddedeki gibi kelimesi kelimesine; eldeki sayfalar bu düzendeydi, kalıbın kendisi Gemini'de denenmedi):
```
STYLE: <stil bloğu>
<KARAKTER>: <karakter bloğu>
Character pose sheet of the same <character> from the reference image: exactly <N> full-body poses side by side in ONE row on a plain flat light grey studio background, no floor line, no cast shadows, no text, no labels, no frames. All poses face <right|left>, <strict side view|three-quarter view>, mouth closed. Poses from left to right: <poz 1>; <poz 2>. Every pose is the same size, feet on the same invisible ground line, legs and tail clearly apart from each other and from the body, wide empty space between poses, nothing overlaps, nothing is cut by the image edge. The poses fill most of the image height.
```

Karakter ve palet tasarlarken `references/karakter-renk-kadraj.md`; takılan çekim için `references/istem-deneme-adaylari.md` (kural değil, denenmemiş fikirler).

## Video istemi (≈100 kelimeyi geçmez)
```
[Shot size + angle]. [Character, short], [ONE visible action]. [Setting]. [Light sentence].
Exactly one <A> and exactly one <B> are in the scene. The camera is static.
The <character>'s mouth stays fully closed the whole time. No dialogue, no subtitles, no on-screen text.
```
- Klip başına tek eylem, tek mekan. Kamera hareketi kurguda. Kullanılacak bölümü klibin başına tasarla.
- İlk + son kareyi birlikte ver; yalnız ilk kareyle karakter değişebiliyor. Klibin son 1,5 saniyesine güvenme.
- Tırnak işareti kullanma; konuşma ya da yazı sanılır.
- İstenmeyeni anma ("unlit", "no fire" tam tersini üretir); durumu olumlu cümleyle sabitle.
- Benzetme yazma ("tail like an umbrella" gerçek şemsiye üretti).
- Nesneyi sahibine bağla: `the red leaf stays on the hedgehog; the mouse carries nothing`. Veren karakter nesneyi çekim boyunca hareket halinde taşır.

## Bilinen kusurlar
| Kusur | Çare |
|---|---|
| Uçan/gelen karakterin kopyası çıkıyor | Karakter ilk karede varış yerinde, eylem küçük |
| Kapı, el, tutma, açma bozuluyor | Önce/sonra durumunu iki çekimle göster |
| Kırılmıyor, bükülüyor | İki klip: bük; bükülmüş kareden başla ve kır |
| Ön planda dev, giysisiz el/kol | `one slender arm in a <renk> knitted sleeve, small in frame`; ilk 1,5–2 sn'yi kullan |
| Sayım cümlesine rağmen kopya nesne ya da ikinci karakter | Sabit kırpma, dar kadraj ya da temiz plaka yaması; klibi kurgudan önce saniyede 4 kareyle tara |
| Karanlıkta fener/mum yanıyor | Nesneyi eyleme sokma; baştan elde tasarla |
| Dışarıdaki yağış içeri giriyor | Pencereyi buzlu/kapalı tasarla |
| Azalan/yok olan nesne geri doluyor | Durum değişimini iki çekime böl |
| Biten filme eklenen klipte karakter ya da mekan tutmuyor | İlk kare filmin kendi karesi olsun (poz sayfası değil). Gelen klipte karakterin rengini ve boyunu, bitişeceği çekimin karesiyle yan yana koyup bak |

## Tarayıcı kuralları
- Kullanıcının Chrome'u, yeni sekme, pencere görünür. En çok iki tarayıcı ajanı. Flow'da tek ajan, istediği kadar sekme. Bağımsız Gemini kareleri iki sekmede paralel üretilebilir (7 sekmede Google robot doğrulaması istedi, 25.12.2026); Gemini videoda tek sekme.
- İşe başlamadan önce `list_connected_browsers`: birden çok Chrome bağlıysa görevde yazan bilgisayarınkinde çalış, yazmıyorsa dur ve sor. 8a'da iki kez indirme öteki bilgisayarın İndirilenler klasörüne düştü.
- Çıktı x1. Onaylı karelerin klipleri toplu gönderilir, sonra birlikte indirilip denetlenir. Çekim başına en çok 2 deneme.
- Üretimi diske almadan sekmeyi kapatma; indirince hemen adıyla taşı ve ilk kareyi doğrula. Bozuk klibi silme, numarala (`s04_v2.mp4`).
- Giriş, captcha, ödeme, plan yükseltme, hizmet şartı, Chrome izin penceresi: tıklama, dur, bildir. Tek istisna: Gemini'nin video hak beyanı kutusu; kullanıcı onaylama izni verdi.
- Gemini'ye ad, e-posta, dosya yolu yazma.
