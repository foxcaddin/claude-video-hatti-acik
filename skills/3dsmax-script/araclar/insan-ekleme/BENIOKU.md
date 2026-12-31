# İç mekân karesine Flux ile insan ekleme

Photoshop'un Üretken Dolgu'su (ortak model FLUX.2) kişiyi üretir. Betikler kişiyi, gölgesini ve dokunduğu eşyayı alıp temiz kareye oturtur; odanın gerisi temiz kareyle aynı kalır.

**Gerekenler:** Windows, açık Photoshop 2027, Python 3.12 (`opencv-python numpy scipy tifffile`). Her üretim 20 Adobe kredisi harcar; öteki adımlar ücretsizdir.

## Klasörler (ortam değişkeni)
| Değişken | İçinde ne var |
|---|---|
| `INSAN_IS` | `isler.py` (kutu ve istem), `ayar.json` (oturtma ayarı); ara dosyalar `cik/` içine yazılır |
| `INSAN_TEMIZ` | insansız bitmiş kareler `NN_Ad.png` ve `PSD/NN_Ad.psd` |
| `INSAN_CIKIS` | teslim: PNG ve `PSD/` |

Örnekler `ornek/` klasöründe. Kare numarası iki hanelidir, sondaki harf denemenin adıdır (`08_a`).

## Sıra (Photoshop kullanan adımlar aynı anda çalıştırılmaz)
1. `python flux.py 08 _a` kişiyi üretir (20 kredi)
2. `python kes.py 08_a` kişiyi seçer. Yanlış yeri seçerse `ayar.json` → `alt` ile kutu ver.
3. `python oturt.py 08_a` temiz kareye oturtur
4. `python ayna.py 12` yalnız aynalı karelerde, `oturt.py`'den sonra
5. `python kur.py 08` en üste "9 İnsanlar" katmanını koyar, PNG ve PSD yazar
6. `python denet.py --teslim`, levhalara bakıp yanıtları doldur, sonra `python ~/.claude/tools/insan_denetim.py --kapi INSAN_IS/denet`

## Teslimden önce sorulacaklar
1. **Yere basıyor mu?** Gölge tabanın altından mı başlıyor, taban ile zemin arasında boşluk var mı? Oturan kişinin altında kumaş çöküyor mu?
2. **Boyu kaç cm?** Kamera yüksekliğinden hesaplanır (`--kamera-h`); göz kararı yetmez.
3. **Ayna doğru yüzü mü gösteriyor?** Aynaya dönükse yüzü, arkası dönükse sırtı. Giysi, duruş ve eldeki eşya aynı mı?
4. El kapalı camın ya da mobilyanın içinden geçiyor mu?
5. İki ayakkabı aynı mı, marka izi var mı?
6. Kişinin ışığı bulunduğu yere uyuyor mu (pencere önünde sırt gölgede)?
7. Eller, parmaklar, yüz doğal mı? Elin ne yaptığı belli mi?
8. Baş, arkadaki lamba ya da çizgiyle kötü çakışıyor mu?
9. Kenarda hale, artık parça, siyah leke var mı?

## Dersler
- Ayağın altına elle bulanık gölge (`temas`) çizme. Flux'un kendi gölgesini al (`dogal`), rengini oda versin. Halı deseni değişmişse yalnız gölge alınır (`"tur":"golge"`).
- Üretim kutusu tabanın altında en az %10 boşluk bıraksın; ayak kutunun ortasında kesilmesin.
- Kişi büyütülürken ayak yerinde kalmalı: `olcek` ile birlikte `bilek` ver.
- Temas ölçümü yalnız koyuluğa bakar, çizilmiş lekeyi de geçirir. Ayak yakın planını ham üretimle yan yana koyup bak. Yatan ya da bacağı eşya arkasında kalan kişide ölçüm anlamsızdır.
