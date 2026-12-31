# Büyük ve kütüphane eşyalı sahne (30 Aralık 2026, 10 oda, 1,7 M üçgen, 1682 nesne)

3ds Max 2023 + Corona 13.2, Ryzen 9 5950X (10 çekirdek), GTX 980 Ti 6 GB. Betikler: `araclar/buyuk/` (kullanıcının Python'u: numpy, scipy, Pillow).

| Belirti | Neden | Çözüm |
|---|---|---|
| Sayfa siyah, konsolda "Doku sayisi fazla: r1" | kütüphane eşyası yüzlerce küçük doku getirir | aktarımdan sonra `doku_azalt.py <kok>`: küçük yüzeyin dokusu ortalama renge iner, büyük PNG JPG olur (581 → 312 doku, 1131 → 342 MB) |
| Cam vazo ve lamba simsiyah | eski Corona malzemesinde camın yayılım rengi siyahtır | `<kok>/cam.txt` ile aynı betik; `attenuationDistance = 0` ise emilim KAPALIDIR, cam renksizdir |
| Füme cam render'dan açık | cam kutunun iki yüzü var, renk iki kez çarpar | `--kutu=MalzemeAdi` (oran = rengin kendisi: 0,73 0,66 0,61) |
| Koltuk kolu benekli, sandalye sırtı krom gibi | içe dönük yüzler; Corona göstermez, pişirme gösterir | `ters_bul.py <kok>`, listeyi sahne kopyasında Normal çevirerek düzelt, yeniden aktar. PİŞİRMEDEN ÖNCE bak |
| Taş ve mermer deseni küçük ya da kaymış | görüntüleyici Coordinates döşemesini yok sayıyordu | `aktar.ms` ve `hazirla.cs` düzeltildi (döşeme UV'ye işlenir) |
| Perde kıvrımında açık benekler | uzun dar üçgen ışık haritası şeridine düşer, kenardan sızar | perdeleri `bitki` listesine ekle (`Perde_*`): ışık köşelere yazılır; sınır kenar 26 cm |
| Pencerenin dışı düz gri | gökyüzü yalnız tek renkti | `paketle.ps1 -Ad gok` ile eşdikdörtgen JPG (değer = (doğrusal/ölçek)^(1/2,2)) ve `veri/ayar.js` içinde `gokOlcek`. Her `veri_hazirla` sonrası yeniden paketle |
| Render'daki manzara ile yön tutmuyor | Corona arka planı `enviroMapping` ekrana gerilmiş olabilir (küp yüzlerinin altısında aynı görüntü çıkar) | panoramayı HDR'den üret; rengi tek kareyle doğrusal dönüşümle eşle |
| Karşılıklı aynalarda yakın eşyanın büyümüş lekesi | ikinci ayna birincinin görüntüsünü yanlış açıdan okuyordu; aynadaki ayna keskin sondadan geliyordu | `goruntu.js` düzeltildi: önce bütün aynalar çizilir, sonra bağlanır; aynadaki ayna yumuşak okunur |
| Nervürlü cam düz görünüyor | kırılma çizilmez | malzeme adında `nervur / flute / reeded / buzlu` varsa bulanık geçirgen çizilir |
| Ayna düzlemi bulanık | düzlem kutunun arka yüzüne verilmiş | `duzlem_bul.py` görünen yüzü yazar |

## Ortam
- 3ds Max 2023'te `3dsmaxbatch` lisans penceresi açıp bekledi; işçi doğrudan `3dsmax.exe -q -silent -U MAXScript isci.ms` ile çalıştı.
- `oiiotool` 2023'te yok: `pip install --target` ile OpenImageIO (Apache-2.0) proje klasörüne kuruldu.
- Süreler (10 çekirdek, düşük öncelik): aktarım 215 sn, yerleşim 394 sn, 6 geçiş deneme 36 dk, 20 kamera 10 geçiş referans 30 dk (yanında başka iş varken).
- Son pişirme 2 x 12 geçiş 8618 sn; sonuç 20 karede ortalama 7,0 / 255, kare 3,5-6,9 ms.
- Önce 6 geçişle bütün evi pişir, 20 kamera + her odaya dört yönden bak, bulunan her şeyi düzelt, sonra yerleşimi yenileyip son pişirmeyi başlat. Yerleşim değişince eski ışık çöpe gider.
