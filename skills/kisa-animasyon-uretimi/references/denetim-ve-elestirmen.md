# Denetim ve eleştirmen: dış repolardan alınanlar

Kaynaklar (2026-12-07'de okundu, hiçbiri kurulmadı):
- `win4r/video-director` (MIT) — `METHODOLOGY.md`, `references/quality.md`, `sound.md`, `craft.md`, `scripts/qa_video.py`
- `kajisho5/ffmpeg-skill` (MIT) — `scripts/_common/probe.py`, `references/gotchas.md`, `docs/design-decisions.md`
- `echris6/motion-video-kit` (MIT) — `references/gauntlet.md`, `critic-prompts.md`, `audio.md`, `quality-bar.md`

Üçü de başka tür video için yazılmış (kodla üretilen video, canlı çekim, işletme reklamı). Etiketler: **[gerekçeli]** repoda ölçüm ya da olay anlatılıyor · **[tek vaka]** tek müşteri ya da tek deneme · **[görüş]** yazarın varsayılanı. Hiçbir eşik bu hattın kliplerinde ayarlanmadı. Bu dosya ile ana `SKILL.md` ya da el kitabı çelişirse onlar geçerlidir.

## 1. Bağımsız eleştirmen turu (brifli; kör anlama testinin yerine değil, yanına)
Kör anlama testi senaryoyu yasaklar ve "anlaşılıyor mu" sorusunu yanıtlar. Bu tur ise senaryoyu bilen ama **işi yapmamış** bir ajanın kusur avıdır.
- **Eleştirmen kareleri kendi çıkarır**, asıl dosyadan (`klip_denetim.py klip` ve `film`). Yapanın seçtiği kareler, akıl yürütmesi ve "şunları düzelttim" listesi verilmez. [tek vaka: yapanın bütün denetimlerinden geçen 36 saniyelik filmin yaklaşık 10 saniyesi donuktu]
- **Rapor biçimi:** varsayılan karar rettir. Her kusur: önem (P0 yayın engeli / P1 düzeltilmeli / P2 küçük) · saniye · belirti · olası neden · **ölçülebilir** düzeltme. Sonda: "yayınla" ya da "bir tur daha" ve filmin **en zayıf tek çekimi**. Kanıtsız "genel olarak iyi" yasak; bakamadığı şeyi "doğrulanamadı" diye yazar.
- **Doğrulama turu ayrı kalıptır:** **yeni** bir ajana önceki rapor verilir. Her madde için DÜZELDİ / KISMEN / DURUYOR + saniye; ardından **yeni kusurlar** ("düzeltme çoğu zaman yeni kusur doğurur"). En çok 3 düzeltme turu.
- **Tur defteri** (`qc/turlar.md`): tur · dosya · eleştirmenin bulguları · yapılan değişiklik · ölçülen sonuç. Yeni sürüm eskisinin yerine ancak yan yana karşılaştırmada daha iyiyse geçer; iyi bulunan çekime dokunulmaz.
- **"Yayınla" son söz değildir:** eleştirmenler onayladıktan sonra müşteri 9 kusur daha bulmuş [tek vaka]. Kullanıcının yakaladığı her şey eleştirmen kalıbına soru olarak eklenir (bu hatta: `dersler.md`).
- **Düzeltme kartı** (düzeltme işi verirken): kapsam (saniye aralığı) · değişmeyecek olan · kusurun şimdiki görünüşü · gözlenebilir hedef · "bunu taklit edecek kestirmeler" (büyütmek, kamerayı oynatmak, stili değiştirmek yasak).

## 2. Göz denetimi için kare seçimi
- **Genel bakış karesini kesmeden 0,3 sn sonra al;** tam sınırda alınan kare içeride olanı kaçırır [görüş].
- **Kanca sayfası:** 0-3 sn arası yarım saniyede bir, 360 px genişlikte 7 kare. Soru: "yalnız bu karelerden, sessiz: kim var, ne istiyor?"
- **Telefon sayfası:** bütün film saniyede bir kare, 360 px. Soru: karakter kilit anlarda kare yüksekliğinin en az üçte biri mi? Bu sayfa **yalnız telefonda okunurluk** içindir; hattın "1 fps ile onay verilmez" kuralı sürer.
- **Boy oranını tam çözünürlükte ölç;** küçültülmüş kontak sayfası büyüklük konusunda yanıltır.
- **Shorts (9:16) güvenli bölge:** üst %15, alt %22, sağ %15, sol %5 arayüzle kapanır; karakterin yüzü ve hikaye nesnesi bu şeritlere düşmesin [yazar ölçümü, resmi piksel değeri yok].

## 3. Film düzeyinde ölçümler
Aşağıdaki komut 2026-12-07'de yapay bir test videosunda çalıştırıldı ve iki kusuru da buldu; **gerçek yapay zeka klibinde (kürk, ateş, yağmur) yanlış alarm oranı bilinmiyor.** İlk kullanımda bitmiş bir filmde eşikleri ayarla.
```
ffmpeg -hide_banner -nostats -i film.mp4 -vf "freezedetect=n=-60dB:d=0.5,blackdetect=d=0.1:pix_th=0.10" -an -f null - 2>&1 | grep -E "freeze_|black_start"
```
- **Donuk aralık** (`freeze_start` / `freeze_duration`): her biri ya `timeline.json`'da planlı beklemedir (final karesi) ya kusurdur (sonu donan klip, unutulmuş durağan kare). Üç repo üç ayrı eşik kullanıyor [görüş].
- **Siyah aralık** (`black_start`): film ortasında siyah kare = geçişte boş kare. İlk kare siyah ya da düz renk olmamalı: YouTube küçük resmi ve sessiz otomatik oynatma ilk kareyi gösterir.

Henüz araca eklenmemiş, eklenmeye değer ölçümler (yapılacaklar):
- **Kesmeler plana uyuyor mu:** dışa aktarılan filmde kesmeleri bul, `capcut_build.py --kuru` saniyeleriyle karşılaştır; sapma en çok 1 kare. Plansız kesme = klibin içinde modelin yaptığı sıçrama ya da CapCut'ta elle değişiklik. Yerel medyana göre uyarlanan eşik, sabit `scene` eşiğinden daha az yanlış alarm verir [görüş].
- **Tek karelik parlama, bütün karede:** kare n ile n−1 ve n+1 çok farklı, n−1 ile n+1 neredeyse aynı. Kırpma noktasında kalmış yabancı kareyi yakalar. "Geri dönüş" koşulu olmadan hızlı kaydırmada 6 saniyede 58 yanlış alarm vermiş [gerekçeli].
- **Düşen ya da tekrarlanan kare, değişken kare hızı:** `ffprobe` ile kare zamanlarını oku; adım medyanın 1,5 katını aşıyorsa eksik kare. `r_frame_rate` ile `avg_frame_rate` %1'den fazla ayrışıyorsa değişken kare hızı.
- **Düzeltme turunda kapsam denetimi:** v1 → v2'de "değişti" denen aralıkların dışındaki kareler aynı kalmalı (`ssim`; ortalama 0,98'in altı beyan dışıysa hata). Sonraki seslerin kaymasını ve yan etkileri yakalar [görüş].

ffmpeg tuzakları:
- **`-c copy` ile kırpma** anahtar kare dışından kesilirse klip 1-10 sn erken ya da donuk kareyle başlar. Önizleme ve yama kırpmalarını yeniden kodla [gerekçeli].
- **Tepe düzeyi kodlamadan sonra ölçülür.** AAC kodlama geçici bir sesi −2,4 dBFS'ten +3,7'ye çıkarmış [gerekçeli]. Kodlamadan önce −1,5…−2 dBTP hedefle; ölçümü önizlemede değil **CapCut'tan çıkan asıl dosyada** tekrarla.
- Kısa ve dinamik filmde `loudnorm`'un kendi "Input Integrated" değerine güvenme; `ebur128` ile ölç (hat zaten öyle ölçüyor) [tek vaka].

## 4. Sesi katmana ayırarak sunmak
- Kullanıcıya **yalnız ambiyans** sürümünü de ver; "şu ses" denince önce hangi katmanda olduğu bulunur. Turda tek şey değişir ve saniyeyle adlandırılır [tek vaka].
- Sevilmeyen sesi silme, daha temiziyle değiştir (silineni müşteri fark edip geri istemiş) [tek vaka].
- Seçenekleri **aynı ses yüksekliğinde** sun; yoksa kıyaslanan ses değil yükseklik olur.
- Varyant eleme için spektrum fikri [tek vaka]: enerjisinin yarısından fazlası 150 Hz altında olan efekt "gümbürtülü", %40'tan fazlası 6 kHz üstünde olan "tıslamalı" çıkıyor. Araca eklenmedi.

## 5. Senaryo ve durum defteri için fikirler
- **Değişimi görünür bir niceliğe bağla ve çekim başına değerini yaz:** "iki karakter arası mesafe 3 m → 2 m → 1 m → yan yana". Nicelik sahnelenir ve denetlenir; duygu sözcüğü denetlenemez [görüş]. `cekimler.json`'a alan olarak eklenebilir.
- **Okuma listesi çekim süresini belirler:** çekimde izleyicinin sırayla anlaması gerekenleri say. Bilgi taşıyan öğe kesmeden önce en az 1 sn durur; kesme anında hâlâ kadraja giren bir şey olmaz; küçük, uzak ya da hızlı şeyin okunması daha uzun sürer. Tempo notu hep tek yönlü: yavaşlat [tek vaka: 1,3 saniyelik final yedi okuma sayılınca yaklaşık 4 saniyeye çıkmış].
- **Sol/sağ beyanı:** senaryoda kimin ekranın solunda, kimin sağında olduğunu yaz; ilk kare buna karşı denetlenir (üretimde sahneleme ayna gibi ters çıkabiliyor).
- **Doruk filmin %60-90'ında;** erken harcanmaz [görüş].
- **Üretim defteri:** klip başına model, istem, sürüm ve **kabul edilen aralık** (kullanılacak saniyeler).

## 6. Alınmayanlar
| Repolarda | Neden alınmadı |
|---|---|
| "0,6 saniyeden uzun hareketsiz bekleme olmaz" | Reklam temposu; hat duygusal anda ve finalde bilerek bekler. Yalnız "bekleme planlı mı" sorusu alındı |
| İlk 3 saniyede büyük kanca yazısı, altyazı | Kullanıcının değişmez tercihi: ekranda yazı yok |
| Shorts için 30 fps'e çevirme, 60 fps ara kare | Hat kaynak kare hızını korur |
| İstemde `no people, no text, no morphing` | Hattın "istenmeyeni anma" dersi kendi denemesine dayanıyor |
| Çözülme geçişi tümden yasak | Hat zaman ve mekan atlamasında izin verir |
| "Ham ffmpeg çalıştırma, yalnız hazır betikler" | Hattın bütün araçları ham ffmpeg üstüne kurulu |

Ses yüksekliği hedefi konusunda üç repo da hattın −16…−14 LUFS bandını müziksiz film için sıkı buluyor ("seyrek miks ezilmeden −14'e çıkmaz"; onaylanan sakin film −19 LUFS). Karar kullanıcının; ayrıntı `elevenlabs-ses-tasarimi/references/ses-zanaati.md` § 7.
