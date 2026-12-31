# Corona iç mekân: tefriş, doku, ışık, kamera, render

Genel kurallar `SKILL.md`'de. Bu dersler 2026-12-25'te oradan olduğu gibi taşındı.

## model kütüphanesi'den tefriş + Corona iç mekân (2026-12-24, örnek kat c,03)
- Modeller: `userScripts\\Kutuphane\Kutuphane.ms` → `TDCE_KT_place yol pos: root: name:`; yol ve ölçü sqlite dizininden aranır. Hazır örnek: `D:\calisma\Projeler_2026\ornek_kat\3d_model\kaynak\tefris_yerlestir.ms` (parça seç → grupla → instance çoğalt) ve `kamera_isik.ms`.
- Yerleştirmeyi önce BOŞ Max'te yap, `saveNodes` ile kaydet, sahneye tek seferde al: kalabalık sahnede her model baştan taranır (453 sn sürdü). Uzun döngüye ilerleme dosyası yazdır.
- `matchPattern` köşeli parantez (`[6-9]`) bilmez; ad listesini `findItem` ile ver. Kopyalanan nesnenin numarası değişir (`vase_04` → `vase_017`): malzemeyi çoğaltmadan önce ver.
- Etkileşimli render kare boyu Corona penceresi kadardır: önce `SetWindowPos` ile pencereyi büyüt, sonra başlat. Pas sayısı `CoronaFp.getStatistic 0`. 1542x867, 15 pas ≈ 2 dk (5950X).
- Pozlama `renderers.current.colorMap_pipeline` zincirinde: `nextOperator` ile gez, `simpleExposure` ve `colorTemperature` özelliğini bul. Akşamüstü iç mekân için tutan ayar: 3500 K 900 lm spot, beyaz 4200, poz +1, gökyüzü 0,08, güneş 0,06.

## Müşteri kalitesinde Corona iç mekân (2026-12-25, örnek kat c,04)
- Uzun kurulum biter bitmez sahneyi KAYDET; sonra dene. Kaydetmeden çalıştırılan küçük bir malzeme taraması (`getClassInstances` + `Bitmaptexture.reload()`) Max'i çökertti, 6 dakikalık kurulum gitti.
- `CoronaMultiMap name:"x"` kurucusu Corona 13'ü çökertir: boş kur, adı sonra ver.
- Max malzemeyi instance'lara YAYAR: iki kopyaya ayrı renk için önce `InstanceMgr.MakeObjectsUnique #(n) #individual`. Şablon kopyalar orijinde kalır, sonunda sil (580 parça kalmıştı).
- Köprüyle `-File` gönderilen script kendi klasörünü yanlış bulur: `fileIn @"tam yol"` kullan. Düğme `CustButton` sınıfıdır; gerçek tıklama = `windows.postMessage hwnd 0x201` + `0x202`, sonra ayrı çağrıda durumu oku.
- Etkileşimli render: kamera değişmeden önce ayrı çağrıda `stopRender()` ve 2 sn bekle, yoksa önceki kare hayalet kalır. Pencereyi ekrandan büyük yapmak için `SetWindowPos` bayrağı `0x414`; o zaman tam 1920x1080 çıkar. Dolu sahnede 20 pas 3-5,5 dk.
- Doğal görünüm ayarı: gökyüzü 0,7, güneş 0,35, spot 4500 K 520 lm, beyaz 4800-6000 ve kareye özel EV. Turuncu çıkarsa neden spot sıcaklığıdır.
- Uçta kalan harita `CoronaDistance` "no objects" yazısı basar (kütüphane saksısı): sade malzeme ver. İnce dokuma ve ahşap damarı uzaktan hareli görünürse dokunun ince kontrastını yarıya indir.
- Oturan figürde bacak kanepenin içinden geçmesin: oturma kenarını yukarıdan ışınla ölç, baldırı kenara daya. Yeni kumaşı önce yakın planda tek düşük paslı kareyle dene, sonra toplu çek.
- MAXScript büyük/küçük harf ayırmaz (`M` ile `m` aynı değişken) ve `-x^2` işaretini üsten önce alır: `-1.0*(x^2)` yaz. Kodla kurulan parçanın min/max ölçüsünü yazdır; 1,4 cm'ye düşen puf ancak karede fark edildi.
- Render sürerken aynı Max'e ağır sorgu (katman x nesne döngüsü) gönderme: 50 sn kilitler, sıradaki yoklama zaman aşımına düşer. Yoklama sınırı 180 sn olsun.
- 3-4 paslık denemede görüntüyü pas dolmadan alma: önceki kamera üst üste görünür, hata sanılır.
- İç mekânda insan (2026-12-25): 3B figür yakında balmumu durur (Gemini 4-6 verdi). Temiz render'da kutu seç, Photoshop Üretken Dolgu (`syntheticFill`, 17 sn) ile arkadan ya da iş yapan kişi üret (8-9 aldı); yalnız kişiyi `autoCutout` ile alıp temiz render'a koy, yoksa eşyalar değişir. Saç için seçim başı aşmasın (ikinci baş, askıda gömlek çıkıyor). Araçlar: `örnek kat...\3d_model\kaynak\insan_rotus`. Photoshop simge durumundayken belge açamaz.
- Gemini'de aynı anda en çok 2 sekme: 7 sekme açılınca Google robot doğrulaması istedi. Kredi harcamadan önce bakiyeyi oku.
- İnsan için ilk yol Flux (2026-12-25, kullanıcı istedi): Photoshop `syntheticFill`, serviceID `fluxkontext`, serviceVersion `flux_kontext_2`, görüntü 20 kredi, 20 sn; 24 üretimde 20 kare. Kimlik yanlışsa Photoshop sessizce Firefly'a döner: PSD'de `service_version` içinde "flux" ara. Kareyi olduğu gibi alma (eşya ve ton değişir): `flux.py` → `kes.py` → `fbir.py` (hizalar, yalnız kişi+gölge) → `kur.py`. Sonra yakından bak: maske kenarında yarım kalan eşya, kesik gölge, ayakkabı logosu. Daha yeni ve temiz zincir (2026-12-30, 25 üretimde 23 kare): `ornek_daire\3d_model\kaynak\c06\insan` (`oturt.py` kişinin kenarını kendi rengiyle doldurur, hale kalmaz; ayna yansıması ve eşya `ayar.json`'da çokgenle eklenir; `kur.py` 16 bit katmanlı PSD kurar). Teslimden önce `python ~/.claude/tools/insan_denetim.py` (2026-12-30): temas gölgesini ve `--kamera-h` ile gerçek boyu ölçer (235 cm'lik kişiyi ne ben ne Gemini gözle fark etti), ayna, cam, ışık, el ve kenar sorularını yanıtlatır; `--kapi` geçmeden sunulmaz. İstemde kişinin boyunu bir eşyaya göre söyle, kapalı camlı dolaba uzandırma, perdeye dokundurma. Ayağın altına elle gölge çizme (kullanıcı "tam oturmamış" dedi): ayak çevresindeki zemini gölgesiyle Flux'tan al, rengini odadan ver, kenarını çok ölçekli karıştır (hazır betikler ve kılavuz: `araclar/insan-ekleme/BENIOKU.md`; `oturt.py`, `dogal`); kutu tabanın altında da boşluk bıraksın.
- İnsan ekleme: aynı kamerayla ikinci render (insanlar açık) + farktan maske + Photoshop katmanı; ışık ve gölge kendiliğinden doğru. Hazır: `örnek kat...\3d_model\kaynak\insan_yerlestir_c04.ms`. Photoshop'a VBScript ile bağlan (`CreateObject("Photoshop.Application.210")`), PowerShell COM çalışmıyor.

## Gerçek doku ve kütüphane modeli (2026-12-25, örnek daire c,02)
- Doku sırası: Poliigon → model kütüphanesi → bilgisayar. Poliigon ailelerinin çoğu diskte ve sunucuda; dönüştürücü ve kaynak listesi `D:\calisma\Projeler_2026\ornek_daire\3d_model\kaynak\doku_gercek.py`. Max'in interneti güvenlik duvarında kapalı, Poliigon eklentisi çalışmaz; ayara dokunma.
- `CoronaTriplanar` render'da doğru, görünüm penceresinde leopar gibi görünür: düz bitmap + `CoronaNormal` + gerçek ölçülü `UVWmap maptype:4` ver. Normal haritanın mavi ortalaması 240'ın altındaysa yumuşat, yoksa beyaz kumaş gri görünür.
- Yuvarlak taş kolona kutu kaplama verme, desen dilimlenir ve instance kolonlar aynı lekeyi taşır: `ornek_daire\3d_model\KatPlani_ornek c,02.ms` içindeki `k10Sar` dokuyu gövdeye sarar, her kolona ayrı kayma verir. Mermer haritası en uzun parçadan (kaide, tezgâh) geniş olsun, yoksa damar tekrar eder.
- Kütüphane koltuğunun rengini değiştirince `levelDiffuse` çarpanını da 1'e yakın yap (0,42 çarpan beji koyu kahveye çevirmişti).
- `polyop.setVert`'e binlerce noktalık dizi verme, bit dizisi ver: aynı iş 5 dakikada bitmiyordu, 0,2 sn oldu. Uzun adıma ilerleme dosyası yazdır.
- `windows.processPostedMessages()` kurulum sırasında ikinci tıklamayı da işler: `mesgul` kilidi koy, düğmeyi kapat. Boş sahnede sistem birimini script ayarlasın; son sınamada çift tıkla ve dolu sahnede yeniden bas.
- Aynalı blokta CIRCLE merkezi blok koordinatındadır: WCS'ye çevir; bina dışına düşen çizgi varsa üretimi durdur (16 daire 2 km uzaktaydı, "zoom extents" bozulmuştu).
- Yol onarımı ve eksik doku sayımında `Bitmaptexture` ile `CoronaBitmap`'i birlikte tara.
- Kütüphane örtüsünü kendi yatağına oturtma: `kaynak\tefris_yerlestir.ms` içinde `tfHar` (eksen eşleme) ve `tfSar` (döşeğin dışına itme); sonra `tefris_carpisma.py` ile ölç, `plan_tefris.py` ile planın üstüne bindir.
- Köprü zincirinde hata verende dur; çıktıyı `Select-Object -First` ile kesme, kalan adımlar hiç çalışmaz.

## Işık, kamera, etkileşimli render ve Gemini denetimi (2026-12-25, ornek_daire c,03)
- Hazır: `D:\calisma\Projeler_2026\ornek_daire\3d_model\kaynak\isik_kamera.ms` (kamera listesi, lamba ışıkları, HDRI; açık sahnede yeniden çalışınca kendi katmanlarını yeniler) ve `cek.ps1 -MaxPid N -Kam 1,2` (kameraları sırayla çeker; 1600x900, 8 geçiş 40-45 sn).
- Pozlama kamerada: CoronaCam `colorMappingOverride` + kendi zinciri. Pencere manzarası `directOverrideTexmap` ile kameradan ayrı pozlanır; karanlık odada pencere patlamaz. `verticalShift` artı = kadraj aşağı.
- Güneş beyaz yüzeyi patlatıyorsa pozlamayı değil güneşi kıs: HDRI'da 20'den parlak pikselleri yarıya indirip `.hdr` kaydet (4 sn, gökyüzü değişmez) ve zincire `ReinhardOperatorPlugin` 2 ekle. Sıkıştırma 3 kareyi soluklaştırdı.
- Kamera ve lambayı kütüphane modeline koyarken: CoronaLight diski difüzörün DIŞINDA dursun (içinde kalırsa oda karanlık); lamba "yanıyor" görünsün diye opal gövdeye `levelSelfIllum` 0,5 ver (2 verince biçimi kayboldu, düz beyaz leke oldu); aplik camına lümenden şiddet hesapla (450 lm ≈ 19). Kuzey odasında pencere dışına görünmez dikdörtgen ışık (şiddet 3, 6300 K) koy, avizeyle aydınlatma düz durur. Uçtaki spotu duvara 25 derece çevir: ışık konisi mekâna derinlik verir.
- Max'te malzeme rengi doğrusaldır: 13/255 = %5, güneşte gri görünür. Siyah cam ve ekran için 1/255.
- Pencere camında beyaz yuvarlak yansıma = lambanın görünen difüzörü. İnce modlu cam yansıması `CoronaRaySwitchMtl`'in reflect'ini değil direct'ini kullanır (renkli denemeyle ölçüldü); çözüm difüzör şiddetini 30'dan 3'e indirmek, aydınlatmayı gizli CoronaLight'a bırakmak.
- İnce damarlı ahşap masa üstünde sunta gibi kumlanır: `kaynak\mese_c03.py` (geniş damarı güçlendir, en ince çizgiyi zayıflat, 180 cm döşe, pürüzü aynı fotoğraftan çıkar). Sonucu referans fotoğrafla yan yana koy, fazla güçlendirince rustik oluyor. Pürüz haritası olmayan ahşap ve %60 pürüzlü karo iç mekânda donuk durur: ahşap 0,30-0,54, karo 0,36, lake 0,27.
- Yeni ışık şeridi kurunca karede çizgi mi nokta mı bak: dikdörtgenin eni ve boyu ters eksende kalabiliyor. Spot diskini 4,5 cm yap, 2,8'de gölge fazla sert.
- Köprü klasöründe aynı numaralı eski Max'ten `hazir.txt` kalmış olabilir: dosyanın saatini Max'in açılış saatiyle karşılaştır, yoksa komut boşa gider.
- Gemini "programlanmadım" gibi boş yanıt verirse: Yeniden yap > Tekrar dene ya da yeni sohbet. İki sohbete aynı anda sorma: 3 soru takıldı, ikisi hiç kaydedilmedi. Sırayla sor, her sorudan önce sayfayı yenile (yanıt 1 dakikada geldi); 2 dakikada gelmezse yenileyip bak.
- Işıklı sahneyi tavanlar AÇIK kaydet, tavanlara `boxMode = true` ver: üstten kat görünür, kamerayı görünümden seçip render alınca ışık yukarıdan sızmaz.
- Kaydedilen dosyayı başka yeni Max'te açıp bir kareyi TAM ayarla çek ve teslim karesiyle piksel farkını ölç (1'in altı = aynı). Az geçiş yarım kare verir, dosya bozuk sanılır (`cek.ps1` artık kendisi yükseltiyor).
- Kuzey odası düz duruyorsa pencere ışığını güçlendirip avizeyi kıs (Gok 2,67 kat, avize 1200 → 700 lm) ve kadraja yatağı al: 6/7'den 8/8'e çıktı.
- Yeni Max'te sınama takımı hazır: `D:\calisma\Projeler_2026\ornek_daire\3d_model\kaynak\sinama` (`max_ac.ps1`, `zincir.ps1`, gerçek düğme tıklama, sayım, kutu ve kamera denetimi, kaydet, aç).
- Gemini'ye dosya adıyla, "Işık /10, Doku /10, ONAY ya da DÜZELT, tek kusur ve çözüm" biçiminde sor; 4-6 karelik gruplar 30-60 sn'de yanıtlanıyor. Bütün kareleri çekmeden ilk iki kareyi göster: genel kusur o zaman ucuz düzelir. "Düzelttim" yazmadan önce o yeri yakından kırpıp bak.
