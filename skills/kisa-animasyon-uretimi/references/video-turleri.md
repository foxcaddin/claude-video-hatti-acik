# Video Türleri ve YouTube Paketi

Tür A (konuşmasız hikaye) için `sessiz-hikaye-senaryo`, `flow-veo-istem`, `elevenlabs-ses-tasarimi`, `capcut-kurgu` skill'leri geçerlidir. Bu dosya tür B ve C'yi, sonra her türde ortak olan yayın paketini anlatır.

## Tür B — Simülasyon videosu ("yapay zeka X'i öğreniyor")

Kaynak: Berkan – YouTube Eğitim, "Claude ile 7 günde 470.000 izlenen simülasyon nişi" (2026-12-03). Örnek kanal tek videoyla 470 bin izlenme ve 1.000 abone almış; bu tek bir örnektir, garanti değildir.

**Neden işe yarıyor:** izleyici "başaracak mı" sorusunun yanıtı için sonuna kadar kalır. Görüntünün tamamı kendi simülasyonundan çıkar, başkasının görüntüsü kullanılmaz; bu yüzden telif ve "yeniden kullanılan içerik" sorunu doğmaz. Aynı kod her videoda yeni bir beceriyle yeniden kullanılır.

**Üretim adımları**
1. **Simülasyon** (`kod/` klasörü): tarayıcıda çalışan tek HTML dosyası. Basit bir karakter, genetik algoritma ya da pekiştirmeli öğrenme, her nesilde en iyi deneme gösterilir, köşede nesil sayısı ve ölçü (mesafe, skor), hızlandırma düğmesi, sıfırla düğmesi.
2. **Basit tut:** karakterin uzvu arttıkça öğrenme saatlerce uzar. İki bacaklı çöp adamla başla.
3. **Kilometre taşlarını kaydet:** her 100 nesilde en iyi denemeyi sakla. Kurguda "1. nesil → 300. nesil → 1000. nesil" bunlardan kurulur.
4. **Kayıt:** kullanıcı OBS ile tam ekran kaydedebilir. Daha iyisi, simülasyona sabit zaman adımlı bir "kayıt modu" yazdırıp kareleri dosyaya döktürmek ve ffmpeg ile videoya çevirmek; böylece takılma olmaz ve aynı tohumla yeniden üretilebilir. Uzun kayıt al; aynı simülasyonu birkaç kez çalıştır, en komik düşüşleri seç.
5. **Hikaye üç durak:** ① başarısızlık (karakter düşer, izleyici güler) ② ilk umut (ilk adım, ilk ilerleme) ③ ustalık (koşar, rekor kırar). Ham kaydı olduğu gibi yayımlama.
6. **Anlatım:** kilometre taşlarını (hangi nesilde ne oldu) temel alarak anlatıcı metnini yaz. Seslendirme kullanıcının kararı: kendi sesi, ücretsiz TTS ya da yalnız ekran yazısı.
7. **Kurgu:** yerelde, `capcut-kurgu` ile (`timeline.json`).

**Kanal kuralları**
- **Tek karakter, sabit isim.** İzleyici karaktere bağlanır; her videoda yeni karakter kullanma.
- **Yerelleştir:** yabancı kanalların yaptığını tekrar etme; Türk izleyicinin güleceği konular seç (halay çekmek, penaltı atmak, İstanbul trafiğinde araba kullanmak, simit satmak, iki yapay zekayı güreştirmek).
- **Süre:** uzun biçimde 8-10 dakika yeter.

## Tür C — Kodla hareketli grafik ve açıklayıcı video

Kaynak: en çok izlenen "Claude ile video" eğitimlerinin ortak noktası (Kasım-Aralık 2026). Ortak yöntem: video üretici model kullanmadan, HTML/JS ile sahne yazıp kare kare videoya çevirmek.

- **Motor:** HyperFrames (HTML → MP4, Apache-2.0) ya da Remotion (React; lisansını ticari kullanımdan önce oku). 3D için three.js. Matematik anlatımı için manim. Ayrıntı: `arac-ve-repolar.md`.
- **Sıra:** konu ve açı → olgu kontrolü → 5 kanca yaz, puanla, en iyi 2'yi sun → senaryo → durağan storyboard kareleri ⛔ onay → seslendirme (süreyi ses belirler) → sahneler sese göre kurulur → denetim → paket.
- **Durağan kare kapısı burada da geçerli:** render'dan önce her sahnenin tek karesini çıkar ve denetle (kamera yanlış yerde, renk yanlış gibi hatalar burada ucuza yakalanır).
- **Bağımsız jüri:** her düzeltme turundan sonra kareleri, işi yapmamış ayrı bir ajan 10 üzerinden puanlar; eşiği brifte yaz. Tur sayısına tavan koy (2-3), yoksa token tüketir.
- **Kamera ve geçiş:** sert kesme az olsun; kamera bir sonraki ana doğru hareket etsin. Geçişler yumuşak hızlanıp yavaşlasın (yaklaşık 20-25 kare). Yanal savrulma yerine tek eksende itme.
- **Görüntü:** saf siyah kullanma; sıcak ışık + soğuk gölge. Fazla temiz görüntü yapay durur: hafif gren, vinyet, yumuşak parlama ekle.
- **Ses:** oda tonu tabanı + olaya kareyle oturan efektler. Seviyeyi kulakla değil ölçerek ayarla (LUFS). Efekt için birkaç aday dene.
- **Tek tipleşme uyarısı:** hazır repoyu olduğu gibi kullanınca herkesle aynı video çıkar. İşe yarayan fikri al, kendi stil inciline göre uygula.

## Paket — her türde ortak (YAYIN.md)

- **Kanca (ilk 3 saniye):** bir soru ya da çelişki. Tür A'da görsel: ilk karede eksiklik ya da gariplik görünür olsun. Tür B'de açık soru: "Bu karakter 1000 denemede koşmayı öğrenebilecek mi?" Tür C'de ilk cümlede paradoks.
- **Yeniden kanca:** uzun videoda yaklaşık her 10 saniyede yeni bir merak ya da görsel değişim.
- **Başlık:** sayı + merak. "Yapay zekaya 1000 denemede yürümeyi öğrettim." 5 aday yaz, puanla, en iyi 2'yi öne koy.
- **Kapak:** ikiye bölünmüş önce / sonra karesi (anlatıcının kendi tahmini; denenmemiş).
- **Son:** açılışın aynası ya da ters köşe; izleyici bitirmenin karşılığını alsın.
- **Yayın insan elinde kalır.** Otomatik günlük yükleme kurma; her gün aynı kalıpta otomatik içerik "tekrarlayan içerik" riski taşır ve kullanıcı görmeden yayına çıkar.

## Bu videolardan alınmayanlar
- Gelir ve izlenme vaatleri ("günde 300 dolar", "14 günde para kazanma") doğrulanamaz; plan bunlara dayanmaz.
- "61 saniye tutuyor, 30 saniye batıyor" iki kanala dayalı gözlemdir; kural sayma.
- Başka kanalın videosunu vuruş vuruş yeniden yapmak: telif ve özgünlük riski.
- İzinleri toptan "auto"ya almak ve onaysız kredi harcayan akışlar.
