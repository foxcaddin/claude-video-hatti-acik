# 03 — Hikaye İncili: Son Odun (Proje 1)

Bu dosya her klip isteminde DEĞİŞMEDEN kullanılacak tanımları içerir. Tanımlar kısa, somut ve tekrar edilebilir tutuldu. Ekranda hiçbir yerde yazı, harf, rakam, logo yok.

> **v2 notu (senarist, 6 Ara 2026):** Senaryo `02_senaryo_v2.md` ile yeniden yazıldı. "Karakterler", "Mekan", "Nesneler ve motifler" bölümleri v2'ye göre güncellendi. **Stil bölümüne dokunulmadı.** Stil bölümündeki S01-S08 numaraları, boş koltuk, lavanta şal, koltuk, dal baston ve "Ayna kadrajı S01/S08" atıfları v1'e ait. Görsel yönetmenin bunları v2 çekim numaralarına (Ç01-Ç17), sekiye ve aşağıdaki oda planına göre güncellemesi gerekiyor. Çakışma olursa aşağıdaki v2 tanımları geçerlidir.
> **Görsel yönetmen notu (6 Ara 2026):** Stil bölümündeki v1 atıfları Ç numaralarına, sekiye ve v2 oda planına göre güncellendi. STİL BLOĞU metni değiştirilmedi. v2 istemleri: `04_istemler_v2.md`.

## Stil (görsel yönetmen)

### Karar: 3D (stilize, mat, "el yapımı" dokulu)
- **Ateş ışığı:** Hikaye ışıkla anlatılıyor (mavi → kor → turuncu → bahar). 3D'de ateşin odaya yayılan titrek ışığı, kürkteki kenar ışığı ve sıcak/soğuk ışık karşıtlığı doğal sonuç; 2D'de Veo bu ışık geçişlerini kareden kareye "boyama" gibi yeniden yorumlar, ışık lekeleri kayar.
- **Kürk/tüy:** 3D yumuşak kürk ve kabarık tüy topu, porsuğun yaşlılığını ve küçük serçenin üşümesini dokuyla anlatır. Risk: aşırı gerçekçi kürk "doğa belgeseli"ne kayar → stil bloğu biçimleri yuvarlak ve dokuları mat tutar.
- **Veo tutarlılığı:** Veo'da 2D çizgi kalınlığı, yüz oranları ve renk alanları klipler arasında belirgin şekilde kayar (çizgi titremesi, yüz değişimi). 3D'de karakter sayfası + ilk kare ile kimlik daha iyi korunur. Senaristin 3D önerisi onaylandı.

### STİL BLOĞU (her görsel ve video isteminde KELİMESİ KELİMESİNE aynı, tek satır)
```
stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field
```
**Kullanım kuralları (v2, görsel yönetmen 6 Ara 2026)**
- v2 video istem sırası: STİL BLOĞU → karakter bloğu (porsuk ve/veya serçe, `04_istemler_v2.md` "Sabit bloklar") → varlık sayımı → kamera cümlesi → tek eylem (başlangıç → bitiş) → durum sabitleyiciler → kapanış cümlesi. Değişken kısım (çekim + eylem) ≤ ~40 kelime; sabit bloklar bu sınıra sayılmaz. (v1'deki "≤25 kelime betim, toplam ≤60" kuralı v2'de geçersiz: karakter bloğu ve sayım cümlesi kopya kuş / kıyafet kayması önlemi olarak zorunlu.)
- Ses Veo'dan alınmaz (ElevenLabs); video istemlerine `Ambient noise / SFX` satırı YAZILMAZ, Veo sesi kurguda kapatılır.
- Bloğa sahneye özel ışık/renk eklenmez; sahne ışığı (cold blue snow light, dark red ember glow, warm orange firelight, golden-green spring daylight) eylem/ışık cümlesinde yazılır.
- Kelime, sıra ve noktalama değiştirilmez; tırnak işareti kullanılmaz.

### Renk paleti (sabit)
| Rol | Renk | Yaklaşık hex |
|---|---|---|
| Porsuk yeleği | Yosun yeşili | #5E6B3A |
| Yelek yaması | Hardal sarısı | #C9A13B |
| Seki (toprak-taş) | Toprak kahvesi / taş grisi | #7A5A3E / #8C8478 |
| Yün minder | Yosun-kahve | #6B5B3A |
| Oyma baston | Açık bal rengi | #C89B5E |
| Hasır sepet | Açık saman | #D8C08A |
| Bahar dalı (yeni baston) | Açık yeşil-krem | #C9CFA0 |
| Kilim | Soluk kırmızı-krem | #A5553F / #E8DCC4 |
| Buz çiçekleri | Soğuk beyaz | #E6EEF4 |
| Kış dışı / pencere ışığı | Soğuk gece mavisi | #2E4A6B → #6F8FB0 |
| Ateş | Turuncu-kehribar | #F08A2B → #FFB347 |
| Köz | Koyu kızıl | #8E2A14 |
| Bahar ışığı | Altın-yeşil | #E6D27A / #9DBF5A |
Doygunluk genel olarak düşük; filmde tam doygun tek renk Ç13 ateşidir (Ç14-Ç15'te sürer).

### Renk / ışık yayı (çekime bağlı, v2)
| Çekim | Ana ışık | Oran (sıcak : soğuk) | Duygu |
|---|---|---|---|
| Ç01-Ç02 | Pencereden soğuk mavi kar ışığı; ocakta cılız turuncu (Ç02'de kısa parlama → küçülme) | 30 : 70 (Ç02 50 : 50 → 35 : 65) | Yalnızlık, kaynak tükeniyor |
| Ç03-Ç05 | Buzlu camdan mavi-gri ışık; yüzde ve camda sönük turuncu kenar/yansıma | 15 : 85 | Tehlike, şefkat |
| Ç06 | Son alev söner, köz kızılı; kuşun üstüne mavi çöker | 25 : 75 → 10 : 90 | Çaresizlik |
| Ç07 | Neredeyse karanlık; tünel ağzındaki kar soluk mavi-beyaz okunur | 10 : 90, düşük pozlama | Çıkış yok |
| Ç09 | Köz → hasırın kısa, parlak turuncu patlaması → yine köz | 10 : 90 → 70 : 30 → 10 : 90 | Boşa umut |
| Ç10-Ç12 | Alttan köz kızılı, sağ üstten (pencere) mavi kenar ışığı | 10 : 90, düşük pozlama | Karar, bedel |
| Ç13-Ç15 | Kırık bastonun tutuşmasıyla gelen gür, titrek sıcak turuncu odayı doldurur; mavi geri çekilir | 90 : 10 | Fedakarlık / umut |
| Ç16-Ç17 | Açık pencere ve açık tünel ağzından altın-yeşil gün ışığı, toz zerrecikleri; ocakta küçük sakin ateş | 85 : 15 (yumuşak, yüksek pozlama) | Karşılık, aidiyet |

### Işık kuralları
1. Tüm ışık motivasyonlu: yalnızca pencere (soğuk / gün ışığı), ocak (sıcak) ve baharda tünel ağzı (gün ışığı). Görünmez dolgu ışığı yok.
2. Karanlık çekimlerde (Ç06-Ç12) bile porsuğun gözleri ve yüz bandı okunur kalmalı: alttan köz ışığı + pencereden mavi kenar ışığı. Tam siyah yüz yasak (Veo karanlıkta yüzü bozar).
3. Ateş her çekimde ocağın içinde kalır; kıvılcımlar küçük, alev ocak ağzını taşmaz (Ç09 hasır parlaması ve Ç13 dahil).
4. Pencere ışığı her zaman sağ üstten gelir (ana geniş plana göre); yön çekimler arasında değişmez. Tünel ağzı ışığı (yalnız bahar) soldan gelir.
5. Görünür nefes buharı yok; oda havası her karede berrak.

### Kamera dili
1. Varsayılan ve v2'de TEK kamera: **locked-off static camera, no zoom, no pan**. v1'deki slow push in (eski Ç10 klibi) v2'de kullanılmıyor. Pan, tilt, orbit, el kamerası, zoom yok. 24 fps, gerçek hız.
2. Göz hizası = oturan porsuğun göz hizası. Alçak açı yalnızca Ç02, Ç06, Ç14 (ocak taşı / sepet seviyesi) ve Ç09, Ç12, Ç13 (köz seviyesi).
3. Lens hissi 35mm; yakın planlarda sığ alan derinliği, arka plan yumuşak.
4. Bir klip = bir çekim = bir eylem. Klip içinde kesme/çoklu çekim yok.
5. Kadrajlar sade: her karede en fazla bir ana özne + bir ikincil nesne.
6. Pencere çekimlerinde (Ç04, Ç05, Ç16) kamera İÇERİDE: ön planda taş iç pervaz ve porsuğun profili/kolu, ortada cam ve taş çerçeve, kuş camın ARDINDA (Ç16'da pencere açık, kuş iç pervazda).

### Ana geniş plan Ç01 / Ç17 (SABİT TANIM)
- Locked-off wide shot, seated badger's eye level, 35mm; kamera odanın güney yarısından kuzey duvara cepheden bakar.
- **Orta:** taş ocak kadrajın yatay merkezinde, kemerli ağzı merkezin biraz altında; önünde zemine gömülü düz, geniş ocak taşı. Ocağın üstünde raf YOK.
- **Sağ:** toprak-taş seki, üstünde yuvarlak yosun-kahve yün minder, ocağa 3/4 dönük. Seki ile ocak arasında, zeminde hasır sepet (Ç01: içinde tek kütük; Ç17: sepet yok).
- **Sağ üst:** sekinin sağ ucunun hemen üstünde, oturan porsuğun baş hizasında küçük, yuvarlak, dört bölmeli, taş çerçeveli pencere (tam görünür, kesilmez). Ç01: kapalı, köşelerinde buz çiçekleri, ardında bulanık beyaz fırtına. Ç17: içe açık, dışarısı bulanık yeşil, iç pervazda serçe.
- **Sol:** batı duvarında porsuk boyunda yuvarlak tünel ağzı. Ç01: tavanına kadar sıkışmış karla tıkalı, önünde zemine dökülmüş kar yelpazesi. Ç17: açık, içinden altın gün ışığı süzülür.
- **Ön plan alt kenar:** yuvarlak, soluk kırmızı-krem örgü yün kilimin ön yarısı. **Üst kenar:** kubbe toprak tavan ve sarkan kökler.
- **Yön:** porsuğun ocak tarafındaki omzu ekranın soluna bakan omzudur. Kuş ocak taşındayken (Ç06-Ç15) porsuk ona bakmak için başını ekranın SOLUNA çevirir; kuş pencerede/pervazdayken (Ç03-Ç05, Ç16-Ç17) ekranın SAĞINA/yukarı bakar.
- **Bastonun yönü:** baston dizlerde yatayken papatyalı topuz ekranın SOLUNDA (porsuğun sağ pençesi tarafı). Ç11'de topuzlu parça ekranın solundaki pençede kalır.
- Ç17 üretimi: Ç01'in onaylı ilk karesinden iki adımlı düzenleme (önce ışık/pencere/tünel, sonra nesne ve karakter durumu).

### Negatifler / kaçınılacaklar
Veo'da negatif alan yok; istemde olumlu ifadeyle karşılanır (örn. "the only creatures in the room are the badger and the sparrow"). Kontrol listesi:
- Ekranda yazı, harf, rakam, tabela, logo, filigran, altyazı yok.
- İnsan, insan eli, ekstra hayvan, ekstra kuş yok.
- Pençe deformasyonu (fazla/eksik parmak, eriyen pençe) → pençeler kısa, küt, çoğunlukla kapalı ya da kadraj kenarında.
- Konuşan/açılıp kapanan ağız, abartılı gülme/ağlama yok.
- Gerçekçi/belgesel kürk, korku/karanlık tonu, neon/doygun renk yok (Ç13-Ç15 ateşi hariç).
- Porsukta kollu giysi yok: yelek KOLSUZ, kollar çıplak gümüş-gri kürk. Kürk rengi kahverengiye kaymaz.
- Kış çekimlerinde odanın içinde kar tanesi yok; kar yalnızca camın ardında ve dış pervazda.
- Kıyafet değişimi, gözlük, şapka, atkı yok; kulak çentiği ve krem perçem kaybolmaz.
- Rafta, duvarda nesne birikmesi yok; mobilya yer değiştirmez.
- Kamera savrulması, hızlı hareket, kesme yok.

### Değişmez kapanış cümlesi (her video isteminin sonunda)
`No dialogue, no speech, no subtitles, no on-screen text.`

---

## Karakterler

### Porsuk (ana karakter) — "Yaşlı Porsuk"
- **Tür / yaş:** Avrasya porsuğu, çok yaşlı (insan karşılığı ~75). Sevimli-stilize, iri baş, kısa bacaklı, tombul gövde. Dört ayak üstünde değil, iki ayak üstünde yürür ve koltukta insan gibi oturur.
- **Kürk:** Gövde gümüş-gri, uçları açık; sırtta hafif kırlaşmış, seyrelmiş tüyler. Yüzde porsuğa özgü iki siyah şerit, ama solmuş — kömür grisine dönük. Burun ve ağız çevresi kar beyazı, beyaz yüz bandı alnın ortasından burna iner.
- **Ayırt edici özellikler (sabit):**
  - Sol kulağın ucunda küçük bir V çentik.
  - Küçük, koyu kahverengi, nemli, yumuşak bakışlı gözler; göz altlarında hafif sarkma.
  - Hafif kambur duruş, yavaş hareketler.
  - Pembe-siyah, kısa tırnaklı pençeler (tırnaklar küt, abartısız).
- **Kıyafet (sabit, tek kıyafet):** Yosun yeşili, kalın örgü, düğmesiz yün yelek; sol göğsünde hardal sarısı kare bir yama, kenarları iri dikişli. Başka giysi, gözlük, şapka, atkı YOK.
- **Boyut referansı:** Sekide oturunca minderi tam doldurur. Küçük serçe porsuğun iki pençesi birleşince oluşan avucun içine rahatça sığar.
- **Bastona bağımlılık (v2, sabit):** Ayaktayken her zaman iki büklüm, sağ pençesiyle bastona bütün ağırlığıyla dayanır. Bastonsuz ayakta durduğunda (Ç15) dizleri titrer ve bir yere tutunmadan duramaz. Oturunca baston dizlerinin üstünde yatay durur.
- **Oyunculuk notu:** Duygu yüzden çok baş ve göz hareketiyle taşınır (baş çevirme, göz indirme, göz kapama, kulak dikme/indirme). Gülümseme küçük ve ağız kapalı. Asla gülme/ağlama abartısı yok. Görünür nefes buharı yok.

### Küçük serçe (tek tasarım, tüm film)
- **Tür / boyut:** Ev serçesi, küçük ve tombul; ceviz büyüklüğünde. Kışta ve baharda AYNI kuş, aynı boyut, aynı desen — büyüme yok.
- **Sabit görünüm:** Açık kahve-bej yumuşak tüyler; sırt ve kanatlarda kahve-siyah çizgili serçe deseni; göğüs açık gri-bej; kısa küt kuyruk. Gaga kısa, koyu. İri, parlak siyah gözler.
- **Ayırt edici özellik (SABİT):** Başın tepesinde küçük, kalkık, krem beyazı bir tüy perçemi. Kimlik bu perçemle kurulur — asla çıkarılmamalı.
- **Kış hali (Ç03-Ç13):** Tüyler kabarık, top gibi büzülmüş; gözler yarı kapalı ama ARA ARA KIRPAR; titreyen. Kuş hiçbir karede ölü gibi görünmez: kanatları yayılmış, sırtüstü ya da gözleri kalıcı kapalı yatmaz. Çocuk için korkutucu değil, "üşümüş" görünür.
- **Isınmış hali (Ç14-Ç15):** Tüyler kabarık ve tombul ama dik; gözler tam açık; perçem silkelenmeden sonra komik biçimde dik kalır.
- **Bahar hali (Ç16-Ç17):** Tüyler düzgün ve parlak, duruş dik ve canlı, gözler tam açık.
- **ÖLÇEK (her çekimde aynı oran):** Kuş ceviz büyüklüğünde. Porsuğun iki pençesi birleşince oluşan avuca tam sığar, avuçtan yalnızca başı ve perçemi taşar. Porsuğun başı kuşun yaklaşık 4 katı. Ocak taşında dururken kuşun boyu ocak taşının kalınlığı kadardır. Pervazda dururken pencere çerçevesinin yüksekliğinin yaklaşık 1/5'i. Her ilk kare istemine "sparrow the size of a walnut, small enough to fit in the badger's cupped paws" yazılır.

---

## Mekan

### Ocak başı odası (tek mekan) — porsuğun ini
Ağaç köklerinin altına oyulmuş, küçük, yuvarlak bir oda. Tavan alçak ve kubbe biçimli; tavandan ve duvarlardan yer yer kalın ağaç kökleri sarkar (canlı kökler, kesilmiş odun değil, gövdeye bağlı ve duvara gömülü). Duvarlar sıkıştırılmış toprak ve düz taşlarla örülü; **zemin sıkıştırılmış toprak ve yassı taş**, ortada eski, yuvarlak, örgü yün kilim (soluk kırmızı-krem).

**v2 kuralı: ODADA YANACAK TAHTA YOK.** Mobilya yok; raf yok; ahşap koltuk yok; kapı yok. Yanabilecek tek şeyler: sepetteki tek kütük, hasır sepet ve baston. (Yün minder ve yün kilim yanmaz gibi okunur, hikayede yakılmaz.)

### Oda planı (kuşbakışı, v2 — tüm çekimlerde sabit)
```
                      KUZEY (arka duvar)
   +---------------------------------------------------+
   |                 [ TAŞ OCAK ]          (PENCERE)   |
   |                 [ocak taşı]   [sepet] [== SEKİ ==]|
   |(TÜNEL                                  [minder]   |
   | AĞZI)                                             |
   | BATI                ( KİLİM )               DOĞU  |
   |                                                   |
   |              ^  KAMERA BÖLGESİ  ^                 |
   |      (kamera hep burada, kuzeye bakar)            |
   +---------------------------------------------------+
                      GÜNEY (kamera arkası)
```
- **Taş ocak:** kuzey duvarın ortası, kaba yuvarlak taşlardan, kemerli ağızlı. Önünde zemine gömülü düz, geniş **ocak taşı** (kuşun yeri). Ocağın üstünde raf YOK.
- **Seki:** ocağın sağında (doğu), kuzey-doğu köşede, duvardan çıkan alçak toprak-taş oturma sekisi; üstünde kalın, yuvarlak, yosun-kahve **yün minder**. Ocağa 3/4 dönük. Porsuk oturunca ocak ekranın solunda kalır.
- **Hasır sepet:** seki ile ocak arasında, zeminde, sekinin sol (ocak) tarafında. Ç09'da yanar; Ç09'dan sonra hiçbir karede yok.
- **Pencere:** kuzey duvarda, sekinin sağ ucunun hemen üstünde, oturan porsuğun BAŞ HİZASINDA. Küçük (porsuğun başından biraz büyük, porsuk SIĞMAZ), yuvarlak, dört bölmeli, **taş çerçeveli**, içe açılır. İçeride kalın taş **iç pervaz**, dışarıda karla dolu **dış pervaz**. Cam kalın ve hafif yeşilimsi.
- **Tünel ağzı (tek çıkış):** batı (sol) duvarda, porsuk boyunda yuvarlak toprak ağız, yukarı kıvrılan kısa tünel. Kışta tavanına kadar sıkışmış beyaz karla TIKALI, önündeki zemine kar yelpazesi dökülmüş. Baharda açık, içeriden altın gün ışığı süzülür. Kapı yok.
- **Kilim:** odanın ortasında, kamera ile ocak arasında.

**Kamera ve eksen kuralı:** Kamera her zaman odanın güney yarısındadır ve kuzeye (ya da kuzey-batı/kuzey-doğuya) bakar. Ekranın solu = batı (tünel, ocak tarafı), ekranın sağı = doğu (seki, pencere). Hiçbir çekim duvarın içinden ya da kuzeyden güneye bakmaz. Pencere çekimlerinde kamera İÇERİDE, ön planda iç pervaz ve porsuğun omzu/profili, cam ve çerçeve ortada, kuş CAMIN ARDINDA dış pervazın karında. Kuş hiçbir kış karesinde iç pervazda görünmez (yalnızca Ç05'in sonunda porsuğun avucunda içeri geçer).

**Türetme kuralı:** Ç01'in onaylı ilk karesi = ANA GENİŞ PLAN görseli. Diğer tüm çekimlerin ilk kareleri bu görselden düzenlemeyle (kırpma/yakınlaştırma, ışık, nesne durumu) türetilir, sıfırdan üretilmez. Ç17, Ç01 kadrajının birebir aynısıdır.

**Işık durumları (v2):**
| Durum | Çekimler | Tanım |
|---|---|---|
| Kış gecesi, cılız ateş | Ç01-Ç05 | Pencereden soğuk mavi kar ışığı; ocaktan zayıf turuncu. |
| Kış gecesi, köz | Ç06-Ç12 | Neredeyse karanlık; yalnızca köz kızılı + pencereden mavi kenar ışığı (Ç09'da hasırın kısa, parlak turuncu patlaması). Yüzler okunur kalır. |
| Kış gecesi, gür ateş | Ç13-Ç15 | Sıcak turuncu, titrek ateş ışığı odayı doldurur; mavi geri çekilir. |
| Bahar günü | Ç16-Ç17 | Açık pencere ve açık tünel ağzından altın-yeşil gün ışığı, toz zerrecikleri; ocakta küçük, sakin ateş. |

**Pencereden dış görüntü:**
- Kış: dışarısı her zaman BULANIK. Cam buzlu/buğulu; kar yalnızca camın ardında yumuşak, bulanık beyaz hareket olarak görünür, asla odaya taşmaz. Dış pervazda birikmiş kar.
- Bahar: bulanık taze yeşil yapraklar, yumuşak güneş.

**Isı göstergesi: camdaki buz çiçekleri (görsel termometre):**
| Çekim | Buz durumu |
|---|---|
| Ç01-Ç02 | Yalnızca camın köşelerinde, beyaz eğrelti otu desenli buz çiçekleri. |
| Ç03 | Camın yarısına ilerlemiş. |
| Ç04-Ç05 | Camın neredeyse tamamı buzlu; Ç04'te ortası pençeyle silinmiş daire. |
| Ç15 | Ateş ışığında kenarlara doğru eriyerek geri çekiliyor, damlalar süzülüyor. |
| Ç16-Ç17 | Buz yok, pencere açık. |
İkinci ölçü ateşin boyu: cılız (Ç01) → kısa parlama (Ç02) → söner (Ç06) → hasır parlaması ve sönüş (Ç09) → gür (Ç13) → küçük, sakin (Ç17). Görünür nefes buharı KULLANILMAZ.

---

## Nesneler ve motifler

### Oyma baston (ana motif: ihtiyaç → son odun → geri dönüş)
- Kuru, açık bal rengi ahşap; elle oyulmuş, düz, porsuk boyunda (ayaktaki porsuğun omzuna kadar). Tutma ucu yuvarlak topuz. Orta kalınlıkta (iki pençeyle dizin üstünde kırılabilecek kadar).
- Topuzun ön yüzünde tek, sade oyma papatya (beş yapraklı, ahşapla aynı renk, yaprakları ince koyu oluklarla çizili). Başka oyma/yazı YOK. (Şef kararı 6 Ara: v1 klibi s07 kullanılmıyor; tasarım ona uydurulmadı, düz ve okunaklı tutuldu. Referans: `gorseller\v2\nesne_sayfa_v2.png`.)
- **Değeri ihtiyaçtan gelir:** porsuk ayaktayken her zaman ona dayanır (Ç01). Hatıra/yas anlamı yüklenmez.
- Ç01 sonundan Ç11'e kadar oturan porsuğun dizlerinde yatay. Ç11: dizin üstünde ikiye kırılır (GÖRÜNTÜDE; ilk kare bütün, son kare iki parça). Kırılma çizgisi bastonun ortası; topuzlu parça sol pençede. Ç12: iki parça közlere bırakılır. Ç13: tutuşur, oyma papatya alevde parlar. Ç14'ten sonra hiçbir karede yok.

### Hasır sepet (kaynak + fedakarlığın ilk basamağı)
- Küçük, yuvarlak, kulpsuz, açık saman rengi hasır sepet. Hep aynı yerde: seki ile ocak arasında.
- Ç01: içinde tek kütük. Ç02: son kütük alınır → BOŞ (yakın planda net). Ç08: porsuk boş sepeti iki pençesiyle kaldırır. Ç09: közlere konur, bir an parlak yanar, hemen kararıp çöker (yetmez). Ç09'dan sonra sepet yok; Ç12'de közlerde kara kalıntısı görülebilir (v1 klibi (i) ile uyuma göre).

### Tek kütük
- Kısa, kuru, kabuklu bir kütük (porsuğun pençesinden biraz büyük). Ç01-Ç02'de sepette, Ç02'de ateşe gider, Ç06'da son alevi söner.

### Yeni baston: bahar dalı (motifin dönüşü, Ç16-Ç17)
- Düz, uzun (eski bastonla aynı boyda), kabuğu yer yer soyulmuş, açık yeşil-krem taze bir dal. Tepesinde, çatallanan küçük bir dalcığa takılı TAZE gerçek bir papatya (beyaz yapraklı, sarı göbekli): oyma papatyanın yaşayan karşılığı.
- Ç16: serçenin getirdiği dal, dış pervazdan iç pervazın üstünden odaya uzanıyor; serçe son kez iter, dal sekiye kayar. Ç17: porsuk ona yaslanıp ayağa kalkar.
- Kuş dalı taşırken ya da uçarken GÖSTERİLMEZ; kuş her karede zaten dalın yanında durur.

### Ateş (sıcaklık / yaşam ölçeri)
- Ç01 cılız → Ç02 kısa parlama, küçülme → Ç06 söner, köz → Ç09 hasırla kısa parlama ve sönüş → Ç13 gürleşir → Ç15 gür → Ç17 küçük, sakin. Alev ocak ağzını taşmaz.

### Ses motifleri (v2; NEFES SESİ YOK)
- **"Tok":** bastonun zemine vuruşu (Ç01) ↔ yeni dalın sekiye/zemine "tok"u (Ç16-Ç17). Baston gitti, geri geldi.
- **"Tık":** Ç03'te camdaki yumuşak çarpma (rüzgarın savurduğu, sert değil) ↔ Ç16'da dalın taş pervazda sürtünmesi ve serçenin cıvıltısı.
- **"Çat":** Ç11, filmin tek sert, yüksek sesi; öncesinde Ç10 sessizliği. Ardından Ç12'de "tak-tak" düşüş.
- **İki tutuşma:** Ç09 hasır "fuuş" (kısa, boş) ↔ Ç12-Ç13 baston "fuuf" ve dolgun çıtırtı (kalıcı).
- **Fırtına → kuş sesleri:** dış dünyanın sesi düşmandan dosta döner.
- Porsuk hiçbir ses çıkarmaz (nefes, hırıltı, iç çekme yok).

### Ayna kompozisyon (Ç01 ↔ Ç17, ara ayna Ç15)
Ç01 ve Ç17 aynı ana geniş plan. Değişenler: ışık (mavi → altın-yeşil), pencere (kapalı, buzlu → açık, yeşil, iç pervazda serçe), tünel ağzı (karla tıkalı → açık, ışıklı), sepet (tek kütük → yok), baston (oyma baston → bahar dalı), hareket (bastona dayanıp OTURUR → yeni bastona dayanıp KALKAR). Ç15 ara ayna: bastonsuz, sekiye tutunarak zorlukla oturur.

---

## Yasaklar (tüm klipler)
- Ekranda yazı, harf, rakam, tabela, logo yok.
- Konuşan ağız hareketi yok; karakterler ses çıkarmaz (serçenin cıvıltısı hariç).
- Porsuğun kıyafeti, çentikli kulağı ve serçenin krem perçemi asla değişmez.
- Mevcut bilinen bir film/marka karakterine benzetme yok (ör. ünlü stüdyo porsuk/kuş karakterlerinin kıyafet ve renk kombinasyonları kullanılmaz).
- Üçüncü bir karakter (insan/hayvan) yok.
