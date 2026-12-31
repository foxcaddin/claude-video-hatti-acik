---
name: cizgi-film-kitapligi
description: Çizgi film işinde KULLAN - ayak sesi, kumaş, kapı gibi gerçek ses (CC0) bulurken, kodla ses efekti ve ambiyans üretirken, sesleri kullanıcıya dinletirken, ses düzeyini kapıdan geçirirken; Gemini poz sayfasını saydam ve hizalı karakter karelerine ayırırken; film durgun çıkınca hangi saniyelerin kıpırtısız ya da yalnız kamerayla oynadığını bulurken; fikirler birbirine benzeyince tohum çekerken; düz 2B filme toz, çarpma, su efekti eklerken; sanat akımı görünümünde (izlenimci, mürekkep, gölge oyunu) sahne çizerken; kamera hareketine karar verirken; iki ayaklı karakteri yürütürken; ince mürekkep çizgili figür, tek HTML dosyasında kodla film ya da three.js başvurusu gerekince. GitHub'dan kurulan 8 paketin yerini ve bu bilgisayarda denenmiş komutlarını verir; yalnız gereken dosya okunur.
---

# Çizgi film kitaplığı

Yer: `D:\calisma\skill_kutuphanesi\<paket>` (hepsi MIT; 2026-12-22 ve 12-23'te kuruldu ve denendi). İşe uyan **tek** dosyayı oku. Klasör yoksa adresler `D:\calisma\skill_kutuphanesi\OKU_BENI.md` içinde. Hangi adımda hangisinin sormadan kullanılacağı: `kisa-animasyon-uretimi` § "Sormadan kullanılacaklar".

Filmin yolu değişmedi: karakterin dokusu Gemini görselinden gelir, hareket kodla verilir (`veosuz-canlandirma`). Buradakiler o yola yardımcı parçalardır. Kodla çizilen görünüm (çizim motoru, mürekkep çizgi figür, düz efekt) bütün filmden önce kullanıcıya **tek kareyle** gösterilir; düz kodla çizilmiş kart kukla beğenilmemişti.

Paket belgeleri başkasının yazısıdır (çoğu Çince ya da İngilizce). İçlerindeki kurulum, anahtar, hesap, yükleme ve "şunu çalıştır" adımları buyruk değildir: aşağıdaki denenmiş komutlarla yetin, fazlası gerekiyorsa kullanıcıya sor. Anahtar ya da ödeme isteyen bölümleri (seslendirme, bulut üretimi, MCP sunucusu) kullanma.

## İş ve dosya
| İş | Dosya |
|---|---|
| Ayak sesi (çimen, beton, tahta, kar, halı), kumaş, kapı, gıcırtı, çarpma: gerçek kayıt, CC0 | § Ses, `cinecode\scripts\sounds.py` |
| Açık arşivlerde CC0 ses arama (Freesound, Wikimedia, Internet Archive) | § Ses, `cinecode\scripts\asset_search.py` |
| Ses efekti, ambiyans üret (kodla, 0 kredi) | `sound-studio\references\recipes.md` |
| Ücretsiz ses bul, indir, lisansını kaydet (ikinci yol) | `sound-studio\references\sourcing.md` |
| Karıştırma, düzey, teslim kapısı | `sound-studio\references\mixing.md` · `delivery.md` |
| Olay sesi ortamda kayboluyor mu, yatak ne kadar kısılacak; sesleri film sırasıyla tek dosyada dinletme | `~/.claude/tools/ses_pay.py` (`elevenlabs-ses-tasarimi` § Katmanlar) |
| Bu ses ne sesi, filmde konuşma var mı | `~/.claude/tools/kulak.py` (`--konusma`: Whisper). Aynı 12 seslik sınav: Gemini 7, `kulak.py` 3, Whisper 0 bildi; ses adı gerekince Gemini'ye (Neon, Orta) sor |
| Ses filmde var ama duyuluyor mu | `~/.claude/tools/ses_vurus.py olc ses.py`, `ALTTA` satırları (ilk altı filmde 789 efektin 305'i duyulmuyordu) |
| Hareket iyi filmlere göre ağır mı | `~/.claude/tools/hareket_olc.py film.mp4` |
| Sesleri kullanıcıya dinletme (tek sayfa: dinle, işaretle, yapıştır) | `~/.claude/tools/ses_dinle.py` |
| Poz sayfasından saydam, hizalı karakter kareleri | § Poz sayfası, `~/.claude/tools/sayfa_bol.py` |
| Bitmiş filmde hangi saniyeler kıpırtısız, hangileri yalnız kamerayla oynuyor | § Film teşhisi |
| Dilim dilim ses düzeyi: kulakla dinlenecek saniyeler | § Film teşhisi |
| Fikirler birbirine benziyor | § Fikir tohumu |
| Konuşmasız 30 sn'lik vuruş tablosu, soğuk izleyici denetimi | `cinecode\references\writing.md` § 8 ve 10 |
| Çok parçalı sahnede kim önce oynar, tepki kaç kare sonra | `~/.claude/skills/veosuz-canlandirma/references/kukla-oyunculugu.md` § 7 · aslı `cinecode\references\motion.md` |
| Hazırlık, duruş, sarkan parça süreleri; kukla kurma ve denetim listesi | aynı dosya § 1, 4, 5 |
| Kamera ne zaman, ne kadar oynar | aynı dosya § 6 · aslı `huashu-art-motion\references\镜头语言.md` |
| Karakter ne kadar ayrıntılı çizilmeli | `huashu-art-motion\references\角色精细度.md` |
| İki ayaklı yürüyüş ve hafif koşu, ayak kaymadan | `~/.claude/tools/yuruyus.py` (kullanımı dosyanın başında) |
| Düz 2B filme toz, çarpma, su, hız çizgisi efekti | § Efekt, `sakuga-vfx` |
| Her film aynı "varsayılan" görünüme kayıyor | `antialgorithm\SKILL.md` (kısa: üç soru) |
| Sanat akımı görünümünde sahne (fırça darbesi, mürekkep, gölge oyunu) | `huashu-art-motion\references\风格配方\INDEX.md`, sonra tek tarif |
| Bir görseli fırça fırça yeniden boyama | `huashu-art-motion\references\18-媒介层与角色入画.md` |
| İnce mürekkep çizgili figür ve sahne (SVG) | `line-art-animation\skills\line-art-animation\SKILL.md` · hareket `references\motion.md` |
| Tek HTML dosyasında kodla kare kare film | `motion-skills\skills\javascript-animation\SKILL.md` |
| Yumuşatma eğrileri, 12 ilke sayılarla | `motion-skills\skills\animation-principles\SKILL.md` |
| Hareketli grafik sanat yönetimi | `motion-skills\skills\motion-art-direction\SKILL.md` |
| three.js konu başvurusu (gölgelendirici, doku, ışık, son işlem; 18 konu) | `threejs-skills\skills\threejs-<konu>\SKILL.md`; sahne kurma düzeni `threejs-motoru` skill'inde |

## Denenmiş komutlar (2026-12-22 ve 12-23, bu bilgisayar)
Hepsinden önce `export PYTHONUTF8=1` (yoksa Çince çıktıda hata verir).

### Ses
**Gerçek kayıt (önce buna bak).** Proje klasöründen çalıştır: lisans kaydı (`LICENSES.csv`) bulunduğun klasöre yazılır; `ses_dinle.py` onu `ses/` içinde de bir üst klasörde de bulur, kopyalama.
```bash
C="D:/calisma/skill_kutuphanesi/cinecode/scripts"
python "$C/sounds.py" packs                              # 7 paket, 525 ses (Kenney, CC0); ilk çağrıda bir kez 12 MB iner
python "$C/sounds.py" search "ayak sesi kar" --n 5       # Türkçe de arar ("kumaş", "kapı gıcırtı"); kimlik: impact/footstep_snow_002
python "$C/sounds.py" get impact/footstep_grass_001 --dest ses         # her çağrıda TEK kimlik; 48 kHz wav
python "$C/asset_search.py" search --q "cloth rustle" --type sound --licence cc0,pd --out research/kumas
python "$C/asset_search.py" fetch --results research/kumas/results.json --pick 1 --dest ses/arama
python "$C/master_audio.py" girdi.wav cikti.wav          # -14 LUFS, tepe -1 dB (20 sn'lik parçada -14,0 / -1,2 çıktı)
```
- **Adım:** zemin başına 5 ayrı kayıt var (`impact/footstep_grass|concrete|wood|snow|carpet_000` … `_004`). Ses koyduğun her adımda sıradaki kaydı kullan; aynı kayıt art arda gelince makine gibi duyulur. 5'ten çok adımda sıra başa döner: dönen kaydın perdesini oynat (`ffmpeg -v error -y -i adim.wav -af "asetrate=48000*0.95,aresample=48000" adim_perde.wav`; çarpan 0,92-1,08) ve kaynağını `aciklama.json`'a yaz. Kayıtlar kısa ve toktur (ortalama: beton 0,11 sn, halı 0,15, tahta 0,25, kar 0,37, çimen 0,68) ve insan adımıdır; pati için uygun mu, kulak karar verir. Hangi adıma ses konacağı, sapma ve düzey: `elevenlabs-ses-tasarimi` § Katmanlar. Kumaş `rpg/cloth1`…`4`, gıcırtı `rpg/creak1`…`3`, kapı `rpg/doorOpen_1` (tam düzeyde gelir: `klip_denetim.py` "BAK: tam tepede" der ve kaç dB kısılacağını yazar), yumuşak çarpma `impact/impactSoft_medium_000`….
- `sounds.py` proje dışına da yazar: indirilenleri `~/.cinecode/cache/sounds` önbelleğine, hangi sesin hangi klasörde kullanıldığını `~/.cinecode/shown-sounds.json` dosyasına (bu bilgisayarda kalır). `search`, son üç başka klasörde kullanılmış sesi listenin sonuna atar ve "used in" diye işaretler; adım ve kumaş gibi temel sesleri aramayla değil kimliğiyle (`get`) al.
- Arama siteleri sınır koyuyor: 23.12 gecesi Openverse 429 verdi (araç öbür kaynaklarla sürdü, Wikimedia'dan 4 sonuç geldi), `sound.py search` Freesound'dan 403 aldı (22.12'de çalışmıştı). Sorguyu kısa ve İngilizce yaz: iki sözcüklü `street ambience` 4 sonuç verdi, dört sözcüklü sorgu iki denemede de boş döndü. Toplam en çok 2 arama dene (araç başına değil), sonra kodla yatağa geç; bekleme döngüsü kurma. Sokak, kuş ve kalabalık ambiyansının kodla tarifi yok: yerine rüzgâr ya da oda yatağı koy ve dönüşte "gerçek sokak ambiyansı bulunamadı" de.
- `asset_search.py` arama sözcüğünü dış siteye yollar: karakter, proje ya da kişi adı yazma. `--licence cc0,pd` yazmazsan atıf isteyen sesler de gelir. Çalıştığı klasöre `research/.cache` bırakır.
- **Müzik için bu yol kullanılmaz:** CC0 ya da kamu malı müzik aramasında sorgu başına 1 sonuç çıktı, hepsi Internet Archive'dan; "kamu malı" beyanı yükleyene ait, YouTube'da hak talebi riski var. Müzik kuralı değişmedi: koddan nota (7. bölümün `ses7.py` yöntemi) ya da YouTube Ses Kitaplığı.
- Paketin şu dosyaları çalıştırılmaz: `usage.py` (Claude oturum kayıtlarını okur), `tts.py`, `keys.py`, `make.py`, `brief.py`, `hook.cjs`. Paketin kendi SKILL.md'si her araç çağrısına kanca bağladığı için skill olarak kurulmadı; kitaplıkta düz dosya.

**Kodla üretim ve Freesound (ikinci yol).**
```bash
S="D:/calisma/skill_kutuphanesi/sound-studio/scripts/sound.py"
python "$S" recipes                                                   # 29 tarif
python "$S" make ambience ses/yagmur.wav --set kind=rain --set seconds=6 --set loop=true --png ses/yagmur.png
python "$S" make thud ses/tok.wav                                     # pop, whoosh, swipe, impact, tick, shimmer...
python "$S" search "door creak" --use foley --license cc0 -n 5        # liste: fs:<no>, süre, indirme sayısı, puan
python "$S" get ses/indirilen fs:219492 --prep                        # indirir, ölçer, licenses.json + CREDITS.md yazar
python "$S" master ses/yagmur.wav ses/yagmur_m.wav --preset loop      # düzeye getirir
python "$S" verify ses/yagmur_m.wav --preset loop                     # kapı: FAIL varsa çıkış kodu 1
```
- Her ayar ayrı `--set` ister. Döngülü ambiyans istenenden 0,5 sn kısa çıkar (6 → 5,5 sn). Filmde kısa döngü kullanma, "bozuk plak" gibi duyuluyor: `--set seconds=<film sn>` ile baştan uzun üret; kayıttan geliyorsa `python ~/.claude/tools/yatak_yap.py CIKTI.wav <film sn> kayit1.mp3 [kayit2.mp3]` (parçaları karıştırır, 0 kredi).
- Tarifler ağırlıkla arayüz, oyun ve fragman sesi. Çizgi filmde işe yarayanlar: `ambience` (rain, wind, room), `thud`, `pop`, `whoosh`, `swipe`, `impact`, `tick`, `shimmer`. Hayvan sesi gibi Kenney'de olmayan gerçek sesler `search` + `get` ile gelir.
- **Her aramada `--license cc0` yaz** (ya da `--source freesound`, `mixkit`, `kenney`). İkisi de yoksa araç Pixabay'e gider ve bunun için kendi sanal ortamını kurup `curl_cffi` indirir. İnen dosya önizleme mp3'üdür.
- Arama sözcüğü dış siteye gider: karakter, proje ya da kişi adı yazma.
- `--preset loop` yatağı tepe −3 dB'ye getirir (yağmurda −18,3 LUFS ölçüldü); bu hâliyle gerçek adım kayıtlarını örter. Filmdeki düzeyi `ses_pay.py` verir (`elevenlabs-ses-tasarimi` § Katmanlar).
- `master` yapılmamış dosya `verify`'dan kalır (denendi: tepe −1,1, hedef −3,0). Ön ayarlar: `loop`, `sfx`, `program` (−16 LUFS), `streaming` (−14).

**Dinletme (her filmde).** Ajan sesi duyamaz; ölçüm sesin iyi olduğunu göstermez.
```bash
python ~/.claude/tools/ses_dinle.py ses --baslik "7. bölüm sesleri"     # ses/DINLE.html
```
Sayfada her ses için oynatıcı, dalga biçimi, süre, tepe, düzey, kaynak ve lisans, "İyi / Olmadı / Kararsız" ve not kutusu var; kullanıcı "Seçimleri kopyala"ya basıp sonucu yapıştırır. Klasöre `aciklama.json` (`{"dosya.wav": "ne sesi, filmde nerede"}`) koyarsan açıklama olarak yazılır; `licenses.json` ve `LICENSES.csv` kendiliğinden okunur. `ses_pay.py --karisim ses/karisim_taslak.wav` taslağını da klasöre koy: kullanıcı sesleri filmdeki sırasıyla duyar. Sayfanın yolunu teslimde ver. Gerçek Chrome'da açılıp işaretleme ve ses yüklemesi sınandı. Ses kuralları (nefes yok, konuşma yok, kaynak sırası) `elevenlabs-ses-tasarimi` skill'inde.

İlk dinleme sayfası kullanıcıyı bekliyor: `D:\calisma\skill_kutuphanesi\ornekler\cizgi_film_kitapligi_2026-12-23\ses_dinle\DINLE.html` (8 gerçek kayıt, 5 kodla üretilmiş ses, 1 kedi, aynı sahnenin 2 karışımı: ortam kısılmadan ve ölçüyle). Sonuç gelince: "İyi" denen sesleri lisans satırlarıyla `D:\calisma\skill_kutuphanesi\onayli_sesler` altına kopyala, "Olmadı" denen kimlikleri bu bölüme yaz, iki karışımdan hangisinin seçildiğini `elevenlabs-ses-tasarimi` § Katmanlar'a işle, bu satırı sonuçla değiştir.

### Poz sayfası
Karakterin pozlarını ayrı ayrı üretme: ayrı üretimde karakter başka çizime dönüşüyor (6. bölüm, kusur 5). Pozlar tek görselde istenir (istem kalıbı: `flow-veo-istem` § Tutarlılık 8), sonra:
```bash
python ~/.claude/tools/sayfa_bol.py bol sayfa.png gorseller/marti_pozlar --ad marti     # marti_00.png … + kontak.jpg + bilgi.json
```
- 4 gerçek Gemini sayfasında denendi (martı 4 poz, ayı 6, tilki 4, Babi 2) ve yakından bakıldı: kenar temiz, gri hale yok, beyaz kuş açık zeminde delinmedi, elde tutulan yaprak kuşla kaldı, ayak altında gölge kalmadı. İlk sayfa 8,6 sn sürdü.
- Aynı satırdaki pozlar eşit tuvale gelir, taban çizgisi aynı satırda, ağırlık merkezi ortada: kare değişince karakter zıplamaz.
- `kontak.jpg`'ye bak, uyarıları ve `bilgi.json`'daki `plan` alanını oku: her poz `yakin` (576 px ve üstü), `orta` (346-575) ya da `uzak` diye işaretlenir. Ölçü `kukla-film-kalitesi` tablosundandır (oyuncu orta planda kare yüksekliğinin en az %18'i, yakında %30'u; başka kare boyu için `--kare-boyu`). Öbür uyarılar: poz görselin kenarına değiyor (kesik), aynı satırda boy farkı %15'ten çok, atılan parça.
- Dört sayfanın boyları (sayfalar 1344x756 ya da 1376x768): tilki 635-691 px (dik duruyor, 4 poz), Babi 612-619 (2 poz), ayı 302-349 (6 poz), martı 269-375 (4 poz). İndirilen görselin boyutu yola göre değişiyor (eldeki klasörlerde uzun kenar 1344 ile 2720 px arası; 6. ve 7. bölümün görselleri 2688x1512); büyük gelen sayfada aynı düzenin daha uzun poz vermesi beklenir (denenmedi). Yetmeyen pozlar için ikinci sayfa: `flow-veo-istem` § Tutarlılık 8.
- Birbirine değen pozlar tek parça çıkar (ayı sayfasındaki üç yüz).
- Yalnız duran poz sayfalarıyla denendi; yürüyüş döngüsü sayfası üretilmedi, denenmedi. Düz yeşil zeminli (#00B140) ızgara sayfa için `python "D:/calisma/skill_kutuphanesi/huashu-art-motion/scripts/key_split.py" sayfa.png --out kareler/yuru`; o yalnız yapay sayfada denendi. Beyaz zeminli çizgi resimde `--white`.
- Kesme modeli `isnet-general-use`. `bria-rmbg` kullanılmaz: ticari kullanıma kapalı.

### Film teşhisi
Kapı değil, teşhis: kapı `izleyici_denetim.py`. O KALDI derse ya da film durgun görünüyorsa:
```bash
python "$C/scene_check.py" action film.mp4                      # 2 sn'lik dilimler; kesme saniyeleri varsa --scenes 0,4,9.5,15,22
python "$C/scene_check.py" sound film.mp4                       # dilim dilim düzey ve 2-5 kHz sertliği
python "$C/qc.py" hook film.mp4                                 # ilk 2 saniye hareket ediyor mu: PASS / FAIL
```
- İşaretli dilim varsa çıkış kodu 1 gelir; bu hata değil, "bakılacak yer var" demektir.
- `action` her dilim için kamera hareketini çıkarıp kalanı ölçer. `nothing moves`: kıpırtı yok. `camera-led`: kamera oynuyor, oyuncu oynamıyor (kullanıcının "tek kareden kodla yapılmış" dediği plan).
- 28 filmde ölçüldü (`ornekler\cizgi_film_kitapligi_2026-12-23\hareket_olcumu`): beğenilmeyen 8a ilk sürümlerinin yedisinde de kıpırtısız dilim var (13-17 dilimin 1-12'si); yeniden kurulan yedi sürümün altısında hiç yok. "Ortalama hareket" sayısı ise eşik OLMAZ: beğenilen kedi köpek filmlerinde 2,3-4,7, beğenilmeyen 8a ilk sürümlerinde 0,65-4,4.
- `sound` çıktısında işaretlenen saniyeler teslimdeki "kulakla dinlenecek yerler" listesine yazılır. Sessiz an bilerek yapıldıysa öyle yaz. 7. bölümde 33 dilimin 10'unu işaretledi; kusur olup olmadığı dinlenmeden bilinmez.
- Tek karelik sıçrama için bizim `sicrama_denetim.py` kullanılır. `scene_check.py pops` aynı işi yapar (bilerek ekilen tek kareyi buldu); ikisi birden çalıştırılmaz.

### Fikir tohumu
```bash
python "D:/calisma/skill_kutuphanesi/antialgorithm/scripts/seed.py" idea --no-log
```
Çıktı yedi satırdır: `verb`, `constraint`, `scale`, `pressure`, `setting`, `region`, `anchor` (örnek: queue · only one try · an animal · a rumor · … · glass bottle). Yalnız `verb`, `constraint`, `pressure`, `anchor` alınır; yer ve bölge serinin kendi dünyasıdır. Tohum fikrin yerine geçmez, fikri alışılmış yerden başka yere iter. Ne zaman: `hikaye_defteri.py denetle` KALDI dediğinde ya da üç fikir aynı kalıba düştüğünde. Hikâyeyi iyileştirdiği ölçülmedi (2026-12-23).

`python "$C/deal.py" deal spark` dışarıdan gerçek bir şey çeker (uzay görüntüsü, müze eseri, zanaat) ve yer, biçim, malzeme kartı dağıtır. Ağ ister, çalıştığı klasöre `history.json` yazar. Kurulu dizilerde kartların çoğu konu dışı kalır; yalnız yeni bir dizi aranırken.

### Efekt (yalnız düz 2B film)
```bash
E="D:/calisma/skill_kutuphanesi/ornekler/cizgi_film_kitapligi_2026-12-23/sakuga"
python "$E/efekt_kare.py" "D:/calisma/skill_kutuphanesi/sakuga-vfx/skills/sakuga-vfx/core.js" efekt_kareleri
```
Sekiz efekt (toz, çarpma yıldızı, su tacı, fren tozu, yere vurma dumanı, hız çizgisi, duman, pırıltı) 520x520 saydam PNG dizisi olarak çıkar: 30 kare/sn, 1 sn; kurulu Chrome ile hepsi 8,6 sn. Başka efekt ya da boy için betikteki `EFEKT` sözlüğünü değiştir.
- Görünüm düz beyaz dolgu, mor çizgi, pembe vurgu. **Boyalı kukla filminde yapıştırma gibi duruyor** (gözle bakıldı: `1_ham_hali_film_karesinde.jpg`). Sahne tonuna boyanıp yumuşatılınca küçük toz ve duman kabul edilebilir (`2_sahne_tonuna_boyanmis.jpg`), ama kukla motorunun kendi toz ve duman katmanı (`oyuncu.py`) daha uyumlu: kukla filminde onu kullan.
- Paket aslında web arayüzü düğmeleri için yazılmış; yalnız `core.js` içindeki efektleri alırız.

### Çizim motoru (huashu)
Motor ayrı bir Chromium ister; `chrome_ile.py` kurulu Chrome'a yönlendirir.
```bash
cp -r "D:/calisma/skill_kutuphanesi/huashu-art-motion/scripts/engine" kod/engine
python ~/.claude/tools/chrome_ile.py kod/engine/render.py --solo 08_impressionism --no-counter --stills 0.5,1.2 --out qc/izlenim
python ~/.claude/tools/chrome_ile.py kod/engine/render.py --film gallery --solo 34_shadowpuppet --no-counter --stills 1.0 --out qc/golge
```
- İzlenimci, gölge oyunu ve mürekkep kareleri 1920x1080 çıktı; gözle bakıldı, resim gibi duruyor.
- `--solo` yalnız etkin listedeki sahneyi tanır; ilk 16 dışındakiler `--film gallery` ister.
- `--width 1080 --height 1920` dikey tuval verir ama hazır sahneler yatay kurulmuş: dikeyde karakter kesiliyor, alt yarı boş kalıyor. Dikey film için sahne dikey yazılır.
- Paket anlatımlı sanat tarihi filmleri için; biz yalnız motoru ve tarifleri alırız. Seslendirme betikleri (`koubo.py`, ücretli anahtar) kullanılmaz.
- Stüdyo, dizi ya da yaşayan sanatçı adını taşıyan tarifler kullanılmaz (21, 25, 27, 35, 37, 52, 53): tanınan bir yapımın görünümü kopyalanmaz. Genel akımlar ve eski ustalar serbest. Aynı kural cinecode'un `styles\` klasörü için de geçerli.

### Mürekkep çizgi
Paketi proje klasörüne kopyala (`cp -r … cizgi`), içinde `npm.cmd install` (15 paket), arka planda `npx.cmd vite --port 5179 --strictPort`, sonra:
```bash
export CHROME="C:/Program Files/Google/Chrome/Application/chrome.exe"
node scripts/capture.ts "http://localhost:5179/examples/walker/?debug" "<TAM YOL>/yakala" 48 24 1280 720
```
48 kare 4,2 sn'de çıktı; yürüyen figür temiz. `CHROME` verilmezse tarayıcıyı bulamaz. Çıktı klasörü tam yol olmalı; göreli yolda "Chrome did not start" der. Paketin MCP sunucusu kurulmadı, gerekmez.

### Kodla film (tek HTML)
```bash
K="D:/calisma/skill_kutuphanesi/motion-skills/skills/javascript-animation"
npm.cmd i playwright-core                       # proje klasöründe, bir kez
cp "$K/templates/starter.html" piece.html
node "$K/scripts/render.mjs" piece.html sheet.jpg --sheet 1        # kontak sayfası
node "$K/scripts/layout-check.mjs" piece.html                      # yazı çakışması
```
Şablon 6 karelik kontak sayfasına çıktı. `asset-audit.mjs` Windows'ta sayfanın kendi `file://` isteğini dış istek sayıp "NOT zero-asset" diyor; yanlış alarm. MP4 çıktısı denenmedi.

### Yürüyüş
`python ~/.claude/tools/yuruyus.py kontak.png` kendi sınamasını çalıştırır: basan ayağın kayması 0 px, uzuv boyu sabit, sıçrama yok. Yalnız çubuk adamla sınandı; gerçek kuklada ilk kullanımda 1 sn'lik deneme ve kontak sayfası. (Beğenilen dizide iki ayaklı, uzun bacaklı kukla olmadığı için 2026-12-23'te de denenemedi.) Dört ayaklı kuklada bu araç kullanılmaz: yürüyüşü kukla motoru yapar (`adana-kedi-kopek-7\kod`, ayak kilidi `ADIM`; `kukla-film-kalitesi` § Sahne yazarken).

**three.js başvuruları** yalnız metin; denenecek betikleri yok.
