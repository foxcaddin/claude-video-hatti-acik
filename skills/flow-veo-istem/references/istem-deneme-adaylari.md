# İstem deneme adayları (dış repolardan)

Kaynaklar (2026-12-07'de okundu, hiçbiri kurulmadı):
- `nigo-studio/ai-film-skills` (MIT) — `video-prompt-director`, `character-consistency`
- `smixs/visual-skills` (CC BY 4.0, atıf zorunlu) — `video/references/` (veo, seedance, universal-rules), `image/references/`
- `square-zero-labs/video-prompting-skill` (Apache-2.0) — Veo 3 ve Seedance rehberleri, `workflows/character-sheets.md`
- `0xhughs/director-skills` (MIT) — süreklilik ve karakter kimlik şablonları

**Bunlar kural değil, deneme adayıdır.** Dört repoda da ölçülmüş deney yok; en iyi kanıt "resmi kılavuzdan aktarıldı" ya da "kendi üretimimizde gördük". Üstelik hattın kullandığı sürümler (Seedance 1.5 Pro, Veo 3.1 Lite, Omni Flash) neredeyse hiç anlatılmıyor; Seedance bilgisinin çoğu 2.0 ve 2.5 içindir. Bir adayı **tek çekimde** dene; tuttuysa ana `SKILL.md`'ye ve `dersler.md`'ye taşı, tutmadıysa buradan sil. Ana skill ile çelişen her şeyde ana skill geçerlidir.

## A. Hattın kuralına uyan, eklenebilecek cümleler
| # | Aday | Örnek | Hangi derde çare |
|---|---|---|---|
| 1 | **Konumu ekran yönüyle değil, sabit nesneye göre yaz** (iç/dış, ön/arka, aradaki yapı) | `The bird always stays on the outer side of the window glass, facing inward` | "Kuş camın hangi tarafında" türü hatalar |
| 2 | **Klibi tutulan bir bitiş durumuyla kapat:** son cümlede görünür son durum ve kısa durağan bekleme | `The shot ends with the leaf resting on the hedgehog's back; both stay still` | Modelin sona fazladan olay uydurması; kesme noktası |
| 3 | **Kadraj dışındakini adıyla değil, görünen etkisiyle yaz** | `a band of warm light sweeps across the wall` (arabayı, feneri yazmadan) | Yazılan her nesne kadrajda belirir |
| 4 | **Düzeltmede "don't" ekleme; sorunu çağıran cümleyi sil.** Turda yalnız o cümle değişir | — | Hattın "istenmeyeni anma" kuralının düzeltme turundaki karşılığı |
| 5 | **Klip içinde de önce neden, sonra tepki** (temas → sonuç hareket) | — | Tek eylemli klipte sözcük sırası |
| 6 | **Örtülme:** karakter bir nesnenin arkasından geçiyorsa nereden girip öbür yandan hangi nesneyle ve hangi yöne çıkacağını yaz | — | Arkadan çıkınca değişen karakter ya da kaybolan nesne |
| 7 | **Duygu geçişi başına 2-4 görünür işaret;** fazlası abartılı oyunculuk verir | — | `karakter-renk-kadraj.md` ifade tablosuna sayı sınırı |
| 8 | **Süre ve eylem:** 4 sn = tek jest; 6-8 sn = tek eylem + sonucu. Basit çekim uzayıp tekrara düşüyorsa dolgu yazma, süreyi kısalt | — | Veo Lite'ın sabit 8 saniyesi: eylem + sonuç + bekleme diye tasarla (son cümle bu hattın çıkarımı) |
| 9 | **Karedeki her nesne bir iş görsün:** durumu gösteriyor, eylemi ilerletiyor ya da sonraki kareye köprü değilse çıkar | — | Süs nesnesi kareler arasında kayar |
| 10 | **Kamerayı istemin başına al** | `Locked-off wide shot. ...` | "static yazsam da itiyor": Veo için iki repo "kamera talimatı başta olmazsa yok sayılır" diyor; bir repo tersini söylüyor |

## B. Referans görsel ve karakter sayfası
- **Her referansa tek satırda rol ve dışlama yaz:** `Image 1 defines the fox's features and scarf. Do not use its grey background or panel layout.` Toplu ifade ("1-3 karakterleri tanımlar") kullanma. Üç repo aynı şeyi söylüyor; sözdizimi Seedance 2.5 için yazılmış, Flow'da düz cümle olarak denenebilir.
- **Yeni durum = yeni sayfa.** Kıyafet ya da nesne durumu değişiyorsa (bütün/kırık baston, ıslak/kuru kürk) değişimi istemde tarif etme; o durumun ayrı referansını üret. Hattın "sonuç karesi eylem karesinden türetilir" kuralıyla birlikte kullanılır.
- **Karakter filmde arkadan görünecekse sayfaya arka panel ekle** (hattın sayfası ön + yan + 3/4). Panellerde tam boy, kollar gövdeden ayrık.
- **Sayfaya filmin renk tonunu ve ışığını gömme;** düz, nötr sayfa her sahneye oturur. Dramatik, gölgeli ya da kısmen örtülü kareyi kimlik referansı yapma. Hattın "stil bloğuna ışık rengi yazma" kuralını destekler.
- **Panel düzeni bozuk çıktıysa istemle düzeltmeye uğraşma;** yeni aday üret ve seç (Flow'da görsel kredisiz).
- **Karakter bloğuna "değişmez" ve "bozulursa kimlik gider" listesi ekle** (`03_bible.md`): örnek "kulak ucu hep siyah; atkı hep yeşil ve tek renk; benek sayısı üç". Kare denetiminde bu liste tek tek sorulur.
- **Sayfa zemini konusunda repolar çelişiyor:** biri "soğuk gri, beyaz parlak alanları keser" diyor, ikisi beyaz ya da açık gri öneriyor. Hattın "nötr arka plan" kuralı yeterli; sorun çıkarsa gri dene.
- **Kolaj mı ayrı görsel mi, yine çelişki:** bir repo tek sayfada üç panel, öbürü "görünüş başına ayrı görsel kolajdan iyidir" diyor (Seedance 2.5 için).

## C. Modele özgü notlar
**Veo (3 / 3.1; Lite için ayrı bilgi yok)**
- İlk kareden videoda karede görüneni yeniden tarif etme; yalnız hareketi, kamerayı ve ışık değişimini yaz. Üç repo aynı görüşte. Hattın kalıbındaki `[Setting]` cümlesini çıkarıp bir çekimde denemeye değer.
- Ruh hali sözcükleri nesnenin rengine sızar ("warm", "golden"); hattın ışık rengi dersiyle aynı gözlem.
- Yokluğu "no X" diye değil sahne tarifine gömerek yaz: `an empty snowy clearing`.

**Seedance (sürümüyle; hat 1.5 Pro kullanıyor)**
- 1.x / 2.0: olumsuz istem yok ya da kırılgan; her şeyi olumluya çevir. Hattın dersiyle uyumlu.
- 1.x / 2.0: bir repo "istemediğin yazıyı ve müziği anma, anmak çağırır" diyor, **aynı repo** başka yerde "no music yaz" diyor. Hattın kalıbındaki `No dialogue, no subtitles, no on-screen text` kuyruğu Seedance 1.5 Pro'da kuyruklu ve kuyruksuz birer çekimle sınanabilir.
- 1.x / 2.0: istem sonuna `--camerafixed true` kamerayı kilitler deniyor. CapCut web'in bunu okuyup okumadığı bilinmiyor; tek kliplik deneme adayı.
- 2.5 (hatta yok): ilk kare en-boy oranını kilitler, uymayan son kare gerilir. **Bugün de sorulabilecek denetim:** ilk ve son kare aynı oran ve çözünürlükte mi? (hattın "nesne uzadı" dersine ek)
- 2.5 hakkında repolar üç konuda birbirini tutmuyor (yasak cümleleri, zaman damgasına uyma, sonucu yazıp yazmama). 2.5'e geçilirse bu dosyayı değil, o günkü arayüzü ve tek çekimlik denemeyi esas al.

## D. Hattın kuralıyla çelişen ve ALINMAYANLAR
| Repolarda | Hatta | Neden alınmadı |
|---|---|---|
| Tek istemde zaman damgalı 2-5 çekim | Klip başına tek eylem | Hattın kendi denemesi: 3-4 eylemden yalnız ilki yapılıyor |
| Çekim başına bir kamera hareketi (yavaş yaklaşma) | Sabit kamera, hareket kurguda | Hattın tutarlılık dersi; repolarda karşı kanıt yok |
| Birkaç yüz kelimelik istem iskeleti | ≈100 kelime | Onlar referanstan-video için; ilk kare verilmiş kısa klip için değil |
| `no identity drift, no extra fingers...` yasak listeleri | İstenmeyeni anma | Hattın kuralı kendi denemesine dayanıyor |
| Çekim başına 2-3 video varyasyonu üret, kötüleri at | x1 çıktı, en çok 2 deneme | Kredi israfı |
| Sayım cümlesi (`Only one of each character`) | Sayım cümlesine tek başına güvenme | Repolarda kanıt yok |
| Işık cümlesini her klipte kelimesi kelimesine tekrarla | Işık her istemde ayrı | Işığın hikayede değiştiği filmde (sönen ateş) çatışır |
