# Ses zanaatı: hiza, katman, düzey, döngü

Kaynaklar (2026-12-07'de okundu, hiçbiri kurulmadı):
- `Leonxlnx/earshot` (MIT) — `docs/motion-sfx-study.md`, `motion-sfx-techniques.md`, `SFX.md`, `LIMITS.md`, `VALIDATION.md`, `skills/real-sound/references/`
- `calesthio/generative-media-skills` (MIT) — `sound-design-foley`, `elevenlabs-sound-effects`, `audio-mixing-mastering`
- `guia-matthieu/clawfu-skills` (MIT) — `sound-design-film`

**Bu sayılara nasıl bakılmalı:** earshot'ın ölçümleri müzikli ürün tanıtım filmlerinden; sevimli hayvanlı, müziksiz anlatı filminden değil. Öbür iki kaynak çoğunlukla yazar görüşü. Her maddede hangisi olduğu yazılı: **[ölçüm]** repoda ölçülmüş, **[görüş]** yazarın kuralı. Hepsi başlangıç değeridir; bu hatta denenmedi. Ana `SKILL.md` ile çelişirse ana skill geçerlidir.

Alınmayanlar: üç kaynak da yakınlık için nefes sesi öneriyor (bu hatta yasak); diyalog, anlatıcı, müzik prodüksiyonu, telif bölümleri.

**2026-12-23 güncellemesi:** düzey ve adım kuralının bu hatta ölçülmüş hâli ana `SKILL.md` § Katmanlar'dadır (taban 8 dB, ölçen araç `ses_pay.py`); § 2'deki "2-3 çapa adım" yalnız ayağın görünmediği çekim içindir, § 3'teki "en az 6 dB" yerine 8 dB geçerlidir. § 5 ve § 6'daki "web yolu", "4 varyant" ve mp3 sözleri ElevenLabs dönemindendir. § 4'teki "doruktan önce yatağı indir" için `ses_taslak.json` biçiminde alan yok: şimdilik uygulanmaz, dönüşte belirtilir.

## 1. Hiza: dosyanın başı değil, sesin atağı
Üretilen dosyanın başında sessizlik ve yavaş bir yükseliş olabilir; "başlangıç = olay saniyesi" yazılırsa ses geç duyulur.
- Her tek atım için **baş sessizliği** (ms) ölç; `timeline.json` başlangıcı = olay karesi − baş sessizliği. Ölçüm: `klip_denetim.py ses --ham` çıktısındaki `bas_sessizlik` sütunu.
- **Hiza noktası sesin türüne göre değişir** [görüş, earshot]; ses planına "hiza" sütunu olarak yaz:

| Ses türü | Olay karesine oturan nokta |
|---|---|
| çarpma, adım, tık, kırılma | atak (sesin başladığı an) |
| geçip giden hareket (sıçrama, savrulma) | tepe, hareketin en hızlı karesine |
| yükselen ses (şişme) | bitiş; olaydan 30-250 ms önce de bitebilir |
| ambiyans | başlangıç, görüntü kesmesiyle birlikte |

- **Tolerans:** ses olaydan en çok 1 kare önce, en çok 2 kare sonra (24 fps'te yaklaşık −45 / +75 ms). Erken ses geç sesten daha az rahatsız eder. Kaynaklar tam uyuşmuyor: earshot vuruşlar için −45 / +75 ms [ölçüm, kendi film seti], yayın önerileri −45 / +125 ms ve +40 / −60 ms (earshot'ın ikincil kaynaktan aktardığı), calesthio "0-2 kare erken" [görüş].

## 2. Aynı anda kaç ses
- **Aynı anda en çok üç belirgin ses**; dördüncüsü hepsini bulandırır. Doruk çekiminde bilinçli olarak 4-6'ya çıkılabilir [görüş; Murch'e atfedilen "iki buçuk" kuralı, kaynağı gösterilmemiş].
- **Her görünen harekete ses koyma.** Nedenselliği, malzemeyi, ritmi ya da duyguyu taşıyanı seç [görüş]. Her adıma ses yerine 2-3 çapa adım yeter.
- **Bütün katmanlar aynı anda doruk yapmasın.**
- **Her katmana bir frekans bölgesi** [görüş]: gövde 100-400 Hz, keskin temas 2-6 kHz. Aynı anda iki kalın gövdeli ses (iki "güm") 200 Hz civarında çamur yapar; birini incelt ya da kaydır. 2-6 kHz telefonda ilk yoran bölge: tiz, çınlayan efektleri üst üste koyma.
- **Küçük karakter küçük ses ister** [görüş]: yakın, kuru, kısa, biraz tiz. İsteme `small`, `light`, `close`, `dry`, `short` yaz; büyük hayvan için `heavy`, `low`, `slow`.

## 3. Düzey: farkı dB ile düşün
Doğrusal ses seviyesi (0.4, 0.8) iki dosyanın gerçek farkını söylemez; dosyalar −19 ile −60 dB arasında gelir.
- Olay sesi, altındaki ambiyanstan **en az 6 dB**, olağan olarak **8-15 dB** yüksek olmalı [ölçüm, tanıtım filmlerinde 8-20 dB; alt sınır earshot'ın duyulabilirlik kuralı]. 3 dB'nin altı maskelenir.
- Kumaş, hışırtı gibi yumuşak foley fark edilmekten çok hissedilir; alt sınıra yakın tut [görüş].
- **Tekrarlanan ses** (adım, tıkırtı): aynı dosyayı art arda aynı seviyede kullanma. Her tekrarda seviyeyi ±1-2 dB oynat ya da farklı varyant kullan [görüş]. Web yolunun verdiği 4 varyanttan elenmeyenleri bu iş için sakla.

## 4. Sessizlik bir araçtır
- **Doruktan önce çek:** önemli vuruştan önceki 0,3-0,5 sn'de ambiyansı 6-12 dB indir, vuruşta geri getir. Güçlü vuruşların yarısından fazlası böyle bir düşüşten sonra geliyor [ölçüm: %53, rastgele anlarda %9; tanıtım filmleri].
- **Kazara sessizlik bırakma:** kasıtlı değilse kısık bir yatak hep sürsün; iki ambiyans arasında delik kalmasın. Denetim: `klip_denetim.py ses <önizleme>` çıktısındaki `sessiz_delik` satırı.

## 5. İstem kalıbı
Ana skill'deki "sahne anlat" kuralının sırası [görüş, calesthio]:

`[kaynak ve eylem], [malzeme], [ortam ve mikrofon uzaklığı], [zaman yapısı], [kısıt]`

- Örnek: `Small paw stepping on dry autumn leaves, light and crisp, quiet forest, close-mic, single step with short tail, no music, no voice, no breathing`
- **Tek olay iste:** `single ..., no extra movements`. Tek atımda iki olay gelirse (denetimde `olay` sütunu 2+) yeniden üret ya da kurguda kes.
- **Zamanı yaz:** `quick attack, short tail` · `slow swell over one second`.
- **Olumsuz liste her istemde:** `no music, no voice, no breathing, no vocalization`.
- **Duygu sıfatını duyulur özelliğe çevir:** "tense" yerine `low distant hum, sparse`; "cozy" yerine `soft, warm, close, slow crackle`.
- Onarım sırası: acele çıkıyorsa önce **süreyi uzat**; kalabalıksa ikincil olayları istemden sil ve influence'ı düşür; bas fazlaysa `controlled low end, no boom` ekle.

## 6. Ambiyans döngüsü
- **mp3 döngüsü ek yerinde küçük bir boşluk bırakır** (kodlayıcı dolgusu) [earshot `LIMITS.md`]. Bu hat mp3 üretip kurguda döngülüyor: ek yeri duyuluyorsa çare, tekrarları 0,3-0,5 sn bindirip çapraz geçiş yapmak ya da tek parçada daha uzun yatak üretmek.
- **Döngüde tekil olay olmasın:** kuş ötüşü, tek çıtırtı patlaması ek yerini ele verir. Ambiyans istemini sade tut (`steady`, `even`, `no distinct events`); tekil sesleri ayrı tek atım üret.
- `loop: true` ek yeri denetimini kaldırmaz: kullanıcıya en az üç tekrarı art arda dinlet.
- **Mekan başına tek yatak;** görüntü kesmesiyle değişir, önemli eylemde kısılır.

## 7. Açık sorular (karar verilmedi, denenmedi)
- **Ambiyans süresi:** hat 8-12 sn üretip döngülüyor; calesthio daha az tekrar için 15-30 sn öneriyor [görüş]. Uzun yatak kredi harcar; döngü ek yeri duyulan projede denenebilir.
- **Film ses yüksekliği:** hat −16…−14 LUFS hedefliyor. earshot'ın incelediği tek müziksiz, yalnız efektli film −22 LUFS [ölçüm, tek örnek]. Müziksiz filmi −14'e itmek ambiyansı şişirebilir; kullanıcı kararı.
- **Duygu vurgusunda çan ve synth şişmesi:** earshot bunları tanıtım filminde "ucuz ses" sayıyor [görüş]; sevimli animasyonda geçerli olmayabilir.
- **Final:** hat son karede 1,5-2 sn bekleyip yavaşça karartıyor; earshot tanıtım filmleri için 0,5 sn içinde bitirmeyi ölçmüş. Tür farkı; hattın kuralı kalıyor.
