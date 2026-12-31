# Konuşmalı sahne tekniği: Flow + ElevenLabs + CapCut
Araştırma tarihi: 7 Aralık 2026. Fiyatlar ve model adları sık değişir. Krediyi harcamadan önce Flow istem kutusundaki maliyet göstergesine bak.
Etiketler: **[resmi]** Google/ElevenLabs/CapCut/Netflix sayfası · **[3. taraf]** blog · **[doğrulanmadı]** kaynakta yok ya da çelişkili

## Önerilen üretim yolu
1. **Önce ses, sonra görüntü.** Replikleri ElevenLabs'te (Eleven v4, Türkçe) seslendir. Her replik dosyasının süresini ölç. Klip süresini (Omni 3–15 sn, Veo Lite 4/6/8 sn) bu süreye göre seç. Neden: dışarıdan ses kullanılacaksa zamanlamayı ses belirler.
2. **Görüntü modeli: Omni Flash 1.2, Frames (başlangıç karesi) modu.** 12 hazır kare başlangıç karesi olur. Denemeler 360p'de yapılır (1 kredi/sn). Seçilen klipler ücretli planda 1080p'ye ücretsiz büyütülür. Veo 3.1 Lite (10 kredi, Ultra'da 5) yedek seçenektir. Veo 3.1 Fast ve Quality 5 Aralık 2026'da kaldırıldı.
3. **Veo/Omni'nin kendi Türkçe sesi kullanılmaz.** Klipte karakter "konuşuyormuş gibi" hareket eder. CapCut'ta klip sesi kapatılır, ElevenLabs sesi üstüne konur. Kesin dudak eşleme beklenmez: denizanası ve güvede insan dudağı yok, "konuşurken ağız/gövde titreşimi" yeterli olur.
4. **Kurgu çözümleri birincil araçtır.** Uzun repliklerde kamera dinleyen karaktere geçer, konuşan kadraj dışında kalır. Karakter arkadan ya da uzaktan görünür, ya da ışık ve gövde nabzıyla "konuşur". Konuşan ağzın yakın planı yalnız kısa repliklerde kullanılır.
5. **Dudak eşleme aracı (CapCut, Higgsfield, Hedra) yalnız deneme sahnesinde sınanır.** Bu araçlar insan yüzüyle eğitilmiş. İnsan olmayan yüzde başarıları belirsiz ya da kötü.
6. **Tutarlılık:** Her karakter için düz arka planlı karakter sayfası hazırlanır (ön, 3/4, yan görünüş, 2 ifade). Ingredients'a aynı görseller verilir. Her istemde aynı karakter tanımı kelimesi kelimesine tekrarlanır.
7. **Miks:** Diyalog en önde olur. Müzik diyaloğun altında kısılır (ducking). Son çıktı yaklaşık −14 LUFS entegre, true peak ≤ −1 dBTP. Türkçe altyazı en fazla saniyede 13 karakter.
8. **Kredi tahmini** (4 dk ≈ 30 klip × 8 sn, klip başına 3 deneme): Omni 360p ≈ 30×3×8 = **720 kredi**, Veo 3.1 Lite ≈ 30×3×10 = **900 kredi** (Ultra'da 450). ElevenLabs: 4 dk diyalog ≈ 3.000 karakter × 3 alternatif ≈ **9.000 kredi** (arayüzde 1 karakter = 1 kredi).

## Deneme sahnesinde sınanacak şeyler (1 sahne, ~30–60 kredi)
- [ ] Omni 1.2, 360p, Frames: başlangıç karesi + "konuşuyor ama ses yok" istemi. Ağız ya da gövde hareketi doğal mı, altyazı ya da yazı çıkıyor mu?
- [ ] Aynı kareyle Omni'ye kısa bir Türkçe replik söylet (`karakter söyler: ...`). Türkçe anlaşılır mı, dudak uyumu kabul edilebilir mi? (Google Türkçeyi değerlendirmemiş.)
- [ ] Omni'nin ürettiği Türkçe sesi ElevenLabs Voice Changer (Multilingual STS v2) ile karakter sesine çevir. Zamanlama korunuyor mu?
- [ ] Flow'da başlangıç + bitiş karesi Omni 1.2'de seçilebiliyor mu? (Flow yardımında yazmıyor, API'de var.)
- [ ] CapCut masaüstü Lip Sync seçeneği denizanası ya da güve karesinde görünüyor mu, kendi sesini yüklemeye izin veriyor mu?
- [ ] Flow'da indirilen klipte ses kanalı var mı? CapCut'ta sesi kapatınca sorun çıkıyor mu?
- [ ] ElevenLabs v4: "Franklin, Edison, Volta, 1752" doğru okunuyor mu, IPA ve yazıyla yazma karşılaştırması.
- [ ] Karakter sayfası + Ingredients ile 3 farklı açıda aynı karakter çıkıyor mu?

---

## 1. Flow'daki video modelleri (7 Aralık 2026)
| Model | Süre | Kredi (Plus/Pro/ücretsiz) | Ultra | Başlangıç karesi | Başlangıç+bitiş | Ingredients |
|---|---|---|---|---|---|---|
| **Omni Flash 1.2** (varsayılan, 5 Kas 2026'dan beri) | 3–10 sn (ücretsiz), 3–15 sn (ücretli) | 360p: 1/sn · 720p: 3/sn (11–15. sn: 2/sn ve 6/sn) | aynı | Var (yalnız web) | Flow yardımında yok; API'de 3–10 sn için var **[doğrulanmadı: Flow arayüzünden bak]** | Var; API: en çok 6 görsel, karakter başına 3, en çok 2 karakter |
| **Veo 3.1 Lite** (720p) | 4/6/8 sn | 10 | 5 (Ultra 20x düşük öncelik: 0) | Var | Yardım tablosu "var" diyor, 3. taraf özet "yok" diyor **[çelişkili]** | Var, yalnız 8 sn |
| Veo 3.1 Fast / Quality, Omni 1.1 | — | 20 / 100 | 10 / 100 | — | — | **5 Aralık 2026'da kaldırıldı** (duyuruya göre; arayüzde kontrol et) |

- Uzatma (extend) yalnız Omni 1.2 ile ve ücretli planla yapılır: 3–10 sn eklenir, eklenen saniye başına aynı ücret. Veo Extend 5 Kasım 2026'da kaldırıldı. **[resmi]**
- 720p ve 1080p'ye büyütme ücretli planda ilk 10 sn için ücretsiz. 4K yalnız Ultra'da, 50 kredi. Başarısız üretimden kredi düşmez. **[resmi / 3. taraf]**
- Plan kredileri: ücretsiz günde 50 · Plus ayda 200 · Pro ayda 1.000 · Ultra $100 ayda 10.000 · Ultra $200 ayda 25.000. **[resmi]**
- **Neden Omni 1.2:** Veo Lite'ın ses ve dudak kalitesi bilinmiyor. Omni 1.2'nin 360p denemesi ucuz, 3–15 sn esnek süre replik süresine uyuyor, Ingredients'ta karakter referansı güçlü.
- Kaynak: https://support.google.com/labs/answer/16526234 · https://support.google.com/flow/answer/16352836 · https://aistudio.google.com/docs/omni · https://www.nereo.io/blog/google-flow-omni (7 Kas 2026)

## 2. Veo/Omni konuşma üretebiliyor mu, Türkçe ne durumda?
- **Konuşma üretebiliyor.** Omni 1.2'nin çıktısı yerel sesli video. Diyalog ve birden fazla konuşmacı destekleniyor. Flow'da "custom voice" var: hazır bir ses seçilip tarif edilir, `@Voice` ile çağrılır. Bu sesler yalnız Ingredients modunda çalışır, Frames modunda hata verir. **[resmi]**
- **Türkçe:** Google'ın kendi ifadesi: "English is fully supported… other languages have not been evaluated, so they may work but results can vary." Türkçe dudak uyumunu ölçen bağımsız bir test bulunamadı. → **Türkçe diyaloğu Veo/Omni'ye bırakma, ElevenLabs kullan.**
- **Dış ses yüklenemiyor:** API'de "Uploading audio inputs or audio references is unsupported". Flow'da yalnız hazır seslerden türetilen sesler var. ElevenLabs dosyası Flow'a verilip ona göre dudak hareketi ürettirilemez. **[resmi]**
- **Replik yazımı:** Vertex rehberi tırnak yerine iki nokta öneriyor (`Denizanası söyler: Merhaba!`). Neden: tırnaklı metin ekrana yazı olarak basılabiliyor. Gemini API rehberi tırnak kullanıyor. **[resmi ama çelişkili]** → Sınama: iki nokta, tırnaksız.
- **Altyazı çıkmasını engellemek:** Veo diyalogda anlamsız altyazı basabiliyor; Google bunu kabul etti. Omni'de negatif istem alanı yok, metne "no subtitles, no captions, no on-screen text" eklenir. Altyazı yine çıkarsa CapCut'ta alt %12–18 kırpılır ya da yeniden üretilir. **[3. taraf, 2025–2026]**
- **Dili belirtme:** İstemi İngilizce yaz, repliğin dilini ayrıca belirt (`speaks in Turkish: ...`). **[3. taraf, doğrulanmadı]**
- **Sesi kapatma:** Flow'da ses kapalı üretim ya da sessiz indirme ayarı bulunamadı. CapCut'ta klibin sesini kapat ya da ayır (Extract audio). Sessiz istem için: "silent, no dialogue, ambient only" (kesin sessizlik garanti değil). **[doğrulanmadı]**
- Kaynak: https://aistudio.google.com/docs/omni · https://support.google.com/flow/answer/16353334 · https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/best-practice · https://www.technologyreview.com/2025/07/15/1120156/googles-generative-video-model-veo-3-has-a-subtitles-problem/

## 3. Dışarıdan sesle dudak uyumu: ne gerçekçi?
**(a) Ağzı hareket eden klip + üstüne ses (önerilen).** İstem: `the jellyfish talks excitedly, its glowing bulb pulses with each word, no audible speech`. Hece hece uyum aranmaz; çizgi filmde gevşek "ağız açılıp kapanma" kabul edilir. CapCut'ta sesin başı ağız hareketinin başına oturtulur, klip ±0,5 sn kaydırılır ya da hızlandırılır.
**(a2) Omni'ye Türkçe söylet, sesi ElevenLabs Voice Changer ile değiştir.** Multilingual STS v2 Türkçeyi destekliyor (29 dil). Ağız hareketi Omni'nin kendi zamanlamasına uyar, ses karakter sesine dönüşür. Zamanlamanın korunduğu yalnız 3. taraf kaynakta yazıyor **[doğrulanmadı]**. Riskler: Omni Türkçeyi bozarsa kelimeler de bozuk gelir; her klipte ton farklı olur.
**(b) Dudak eşleme araçları:**
- CapCut masaüstü: Video > Basic > Lip Sync (Mart 2026). "Net yüz + ses parçası" gerekiyor. Yardım sayfası yalnız metin yazıp ses seçmeyi anlatıyor; kendi ses dosyanı yükleme yazılmamış. Türkçe desteği ve insan olmayan yüzde çalışması **[doğrulanmadı]**. https://www.capcut.com/help/lip-sync-feature
- Higgsfield Lipsync Studio: kendi MP3/WAV dosyan yüklenebiliyor. 8 model var (Kling Lipsync, Sync Lipsync 3, Wan 2.5 Speak…), çoğu Plus plan gerektiriyor. Çizgi film yüzünde başarısı yalnız Higgsfield'in kendi pazarlama metninde var. https://higgsfield.ai/creator-hub/help-center/ai-models/how-do-i-use-lipsync-voiceover-and-aspect-ratios
- Kling lip sync yalnız insan karakterde çalışıyor. Sync.so hayvan ve insan dışı yüzü desteklemiyor. Hedra çizgi filmde en iyi bulunuyor ama köpekte "insanlaşmış ağız" üretmiş. **[3. taraf, 2026]** https://agentpedia.codes/blog/best-ai-lip-sync-tools-2026 · https://lipsync.com/compare/kling-vs-hedra
- → **Cam ampul başlı denizanası ve tüylü güvede bu araçlar ya yüz bulamaz ya da insan ağzı yapıştırır.** Kullanma; yalnız denemede bak.
**(c) Kurgu çözümleri (her zaman çalışır):** dinleyenin tepki planı, omuz üstü ya da arkadan çekim, uzak plan, kadraj dışından ses, konuşmayı ışık ve gövde nabzıyla gösterme (ampul başlık her kelimede parlar). Diyaloğun yaklaşık yarısını bu planlarla kurmak hem kredi hem uyum riski açısından en güvenlisi.

## 4. ElevenLabs: Türkçe çocuk çizgi filmi sesleri
- **Model: Eleven v4** (28 Eylül 2026'da çıktı, 90+ dil, Türkçe `tr` listede). Ses etiketlerine (tag) v3'ten daha iyi uyuyor, konuşmacı kimliğini üretimler arasında daha iyi koruyor. v3 hâlâ duruyor. Multilingual v2 Türkçe destekliyor ama etiket kullanmıyor. Flash v2.5 ve Turbo düşük gecikme içindir; seslendirme için gerekmez. **[resmi]**
- **Kredi:** arayüzde 1 karakter = 1 kredi (tüm modellerde, çarpanlar hariç). Voice Design yalnız önizleme metninin karakteri kadar kredi harcar; tek üretimde 3 ses gelir, kaydetmek ücretsiz. **[resmi]** API'de v4 milyon karakter başına 80 $ **[3. taraf, TechCrunch]**.
- **Voice Design istem kalıbı (resmi):** `Native Turkish (Istanbul). Female, child (8 years old). Studio quality. Persona: curious glowing jellyfish. Emotion: excited, warm, playful. Bright, slightly airy timbre, quick pacing, rising intonation on questions.` Dil ve bölgeyi ilk cümlede yaz, "accent" yerine "intonation" kullan. "reverb, echo, phone" gibi efekt kelimeleri yazma. Önizleme metni tam bir cümle olsun. Doğruluk için guidance değerini yükselt (v3 blogu: 8–12). Çocuk sesine bir kısıt bulunamadı **[doğrulanmadı]**.
- **Etiketler:** `[excited]`, `[whispers]`, `[laughs]`, `[curious]`, `[sighs]` gibi köşeli parantezli İngilizce etiketler. Ses efekti gibi değil, ses niteliği olarak yaz (`[soft, wondering voice]`). Türkçe metinde çalıştıkları resmi olarak belirtilmemiş; Runway v3 için "yalnız İngilizce" diyor **[doğrulanmadı, sına]**. Duraklama için `<break>` değil, üç nokta ve noktalama kullan (v3/v4'te SSML break yok). Hız 0,7–1,2.
- **İki karakterli sahne:** v4 çok sesli istemi destekliyor, her konuşmacıya ayrı ses atanır. Kurgu kolaylığı için yine de **her repliği ayrı dosya** olarak üret.
- **Türkçe telaffuz:**
  - Sayı ve yılları yazıyla yaz: "bin yedi yüz elli iki", "on dokuzuncu yüzyıl". ElevenLabs bunu öneriyor. Türkçe sayıların İngilizce okunduğu kullanıcı raporları var (Vapi forumu). API'de `language_code: "tr"` normalleştirmeyi Türkçe kurala bağlar. **[resmi + kullanıcı raporu]**
  - Yabancı isimleri Türkçe okunuşuyla yaz: "Frenklin", "Edisın", "Volta". Ya da v4'te `/ˈfræŋklɪn/` biçiminde IPA kullan (sese göre değişir, sına). Multilingual v2'de alias ya da telaffuz sözlüğü (.PLS/.TXT) kullanılır; sözlük Türkçede çalışmadı diye rapor var **[doğrulanmadı]**.
  - Kısaltma ve simge yazma ("%", "3+1"); kelimeyle yaz.
- Kaynak: https://elevenlabs.io/docs/help-center/technical/what-models-do-you-offer-and-what-is-the-difference-between-them · https://elevenlabs.io/blog/eleven-v4 · https://elevenlabs.io/docs/best-practices/prompting/eleven-v4 · https://elevenlabs.io/docs/eleven-creative/voices/voice-design · https://elevenlabs.io/docs/help-center/product/voices/voice-design/how-much-does-voice-design-cost · https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/why-are-numbers-dates-symbols-and-acronyms-not-properly-pronounced-or-spoken-in-the-correct-language · https://techcrunch.com/2026/09/28/elevenlabs-new-v4-speech-model-supports-more-expression-control-and-90-languages/

## 5. 30 klipte aynı karakter
- **Karakter sayfası:** düz ya da kesilmiş arka plan; ön, 3/4, yan görünüş, nötr ve duygulu ifade. Videoya kredi harcamadan önce görsel aşamada kilitle. Omni API'de karakter başına 3 görsel, en çok 2 karakter, toplam 6 görsel. **[resmi + 3. taraf]**
- **Ingredients'ta hep aynı görseller** kullanılır, Flow'da `@isim` ile çağrılır. Tüm referans görseller aynı stil ve ışıkta olur. İstem referansla çelişmez. **[resmi]**
- **Değişmeyen tanım bloğu:** karakterin adı, yapısı, renkleri ve ayırt edici izleri her istemde kopyala-yapıştır, aynen. **[resmi, Vertex]**
- **İlk kareyi türetme:** Hazır 12 kare başlangıç karesi olur. Aynı sahnede yeni açı gerekirse önce görsel modelle (Flow'daki Nano Banana Pro) kareyi düzenle, sonra Frames'e ver. Bir klibin son karesini dışa alıp sonraki klibin başlangıç karesi yapmak süreklilik sağlar; ama her kuşakta bozulma birikir, 2–3 kuşaktan sonra ana kareye dön **[3. taraf genel uygulama]**.
- **Tohum (seed):** Vertex API'de var. Flow arayüzünde seed ayarı bulunamadı **[Flow'dan bak]**. Tutarlılığı seed değil referans görsel sağlıyor.
- **Frames ile Ingredients aynı anda kullanılamıyor olabilir** **[doğrulanmadı]**. Hazır kare varsa Frames, yeni açı gerekiyorsa Ingredients.
- Kaynak: https://support.google.com/flow/answer/16353334 · https://aistudio.google.com/docs/omni · https://www.renderforest.com/blog/maintain-character-consistency-ai-videos

## 6. 6–10 yaş için altyazı, ses yüksekliği ve miks
- **Altyazı hızı:** Netflix Türkçe rehberi çocuk programı için **en fazla saniyede 13 karakter** diyor (yetişkin 17). Satır başına en fazla 42 karakter ve 2 satır; mümkünse tek satır. 1–9 yazıyla, 10 ve üstü rakamla yazılır; binlik ayırıcı nokta ("3.500"). **[resmi]** https://partnerhelp.netflixstudios.com/hc/en-us/articles/215342858-Turkish-Timed-Text-Style-Guide
- 6–7 yaşta okuma henüz akıcı değil; çocuklar altyazıyı okuma akıcılaştıktan sonra (yaklaşık saniyede 1 kelime) izliyor. → Altyazıyı açılıp kapanabilir (.srt) ver, görüntüye gömme. Büyük, kalın, gölgeli yaz. **[akademik]** https://discovery-pp.ucl.ac.uk/10050653/1/journal.pone.0199331.pdf
- **Ses yüksekliği:** YouTube oynatımda yaklaşık **−14 LUFS** entegreye çekiyor (dosyaya dokunmadan, yalnız kısarak). True peak **−1 dBTP**. Daha yüksek sesle vermenin faydası yok. **[3. taraf, tutarlı]** https://workflow.frame.io/guide/loudness-for-youtube
- **Müzik ve efekt dengesi:** Diyalog sırasında müziği diyaloğun yaklaşık 15–20 dB altına indir (ducking), diyaloksuz geçişlerde yükselt. Efektler kısa ve diyalogla çakışmayacak yerde olsun. Bu yaygın bir miks pratiği; resmi bir sayısal standart bulunamadı **[doğrulanmadı]**. Kontrol: telefon hoparlöründe düşük seste her kelime anlaşılmalı.
- ElevenLabs çıktılarını CapCut'a koymadan önce birbirine eşitle (karakterler arasında ses yüksekliği farkı olmasın). Bitişte tüm filmi bir kez ölç.

## Doğrulanamayanlar (Flow arayüzünden ya da denemeden okunmalı)
- Omni 1.2'de Flow'da başlangıç + bitiş karesi; Veo 3.1 Lite'ta bitiş karesi (kaynaklar çelişkili).
- Omni ve Veo'nun Türkçe konuşma ve dudak kalitesi (Google değerlendirmemiş).
- Flow'da sessiz üretim ya da indirme seçeneği; Flow'da seed ayarı.
- CapCut Lip Sync'te kendi ses dosyanı yükleme, Türkçe desteği, insan olmayan yüzde çalışması.
- ElevenLabs etiketlerinin Türkçe metinde çalışması; Voice Changer'ın zamanlamayı koruması; telaffuz sözlüğünün Türkçede çalışması.
- Veo 3.1 Fast ve Quality'nin gerçekten kalkıp kalkmadığı (duyuruya göre 5 Aralık 2026).
