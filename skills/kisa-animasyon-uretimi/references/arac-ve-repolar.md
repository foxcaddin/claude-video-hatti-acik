# Dış Repolar

Kurma koşulları `~/.claude/CLAUDE.md` § Skill ve repolar. Yeni kurulan buraya tek satırla işlenir.

Kurarken iki ders (2026-12-22): kapı skill'ine yazılan her komut, yazıldığı biçimiyle bir kez çalıştırılır; paketin belgesinden ya da akıldan kopyalanmaz (`--set` yazımı yanlış yazılmıştı, denemede yakalandı). Süre tahmini için ölçü: 1.635 depo tarama, 15 aday indirme, 5 paket deneme ve belgeler 55 dakika sürdü (20-30 dakika denmişti).

İki ders daha (2026-12-23): yeni denetim ya da araç önermeden önce `~/.claude/tools` ve skill'lerde aynı işi yapan var mı diye ara (`scene_check.py pops` yeni sanıldı, `sicrama_denetim.py` zaten vardı). Ölçüm yazan araç, değeri bilinen bir dosyada ffmpeg'in kendi ölçümüyle karşılaştırılır (`ses_dinle.py` tepeyi 3 dB yanlış gösteriyordu: örnekleme hızını düşürüp ölçüyordu; kendi sınamasına keskin vuruş eklendi).

Üç ders daha (2026-12-23; ses adımı sekiz saniyelik bir işte ajanla baştan sona denenince çıktı): (1) belge değişince ilgili ajanı küçük bir işte çalıştır ve talimatlardaki pürüzleri sor; okuyarak görülmeyen 10 pürüz çıktı (yanlış dosya uzantısı, çelişen iki düzey kuralı, arama boş dönünce ne yapılacağı). (2) LUFS 0,4 sn'den kısa seste ölçülemez, −70 çıkar ve ses "çok kısık" diye elenir; `klip_denetim.py ses --ham` artık kısa sesi 1 sn'ye tamamlıyor. (3) Ölçüm aracı sesi yeniden örneklemez: 24 kHz'e indirilen geniş bantlı yatak 3 dB düşük ölçüldü, `ses_pay.py`'nin kendi sınaması yakaladı. Paket denemesi bitince `~/.cinecode/shown-sounds.json` ve `sparks-seen.json` boşaltılır: deneme klasörleri "film" sayılıp ilk gerçek filmin aramasını bozuyordu. Aynı deneme düzeltmelerden sonra yinelenince üç şey daha çıktı: tam düzeye getirilmiş temiz kayıt "kırpılmış" diye eleniyordu (`klip_denetim.py` artık tepeye kaç kez değdiğine bakıp "BAK: tam tepede" diyor); ffmpeg'in `-ac 1` indirgemesi kayan noktada iki kanalı 0,707 ile toplar ve iki kanalı aynı olan sesi 3 dB yüksek gösterir (`ses_pay.py` en yüksek kanalı alır); skill'e yazılan komutun çalışması yetmez, sonucu da ölçülür (0,03 sn'lik fade "kuyruk kesik" uyarısını kaldırmadı, 0,15 sn kaldırdı). **Yeni ortak araç, bitmiş filmlerin gerçek dosyalarında çalıştırılmadan duyurulmaz:** `ses_pay.py` belgedeki örnek biçimle sınanmıştı; gerçek `timeline.json`'larda `track` yalnız iz adıydı (yatak0, k3, s7), sesler `trim_start` ile kırpılıp vuruştan önce başlatılıyordu ve yatak `dongu` ile sarıyordu: araç yanlış ölçtü, 8a oturumu aynı kusuru bulup kendi `pay.py`'sini yazdı. Araç gerçek biçime ve onların tanımına çekildi, 8 filmde çalıştırıldı. Görsel adımı denemesinde de kendi aracımın eşiği yanlış çıktı: `sayfa_bol.py` "orta plan 480 px" diyordu, kullanıcının tablosu %18 ve %30 (346 ve 576 px) diyor; araca sayı koymadan önce skill'lerdeki ölçü aranır.

## Kurulu
| Ne | Ne için | Not |
|---|---|---|
| `hyperframes`, `-cli`, `-registry`, `media-use`, `reverse-any-video`, `style-sampling` (Apache-2.0) | HTML'den video, başlık, altyazı, geçiş blokları | HeyGen'in ücretli kısmı onaysız kullanılmaz; `reverse-any-video` yalnız kullanıcının kendi videosu ya da stil incelemesi için |
| `yumurta-stili` (MIT) | Anlatımlı yumurta kafa Shorts | Yeni bilgisayarda `engine/` içinde `npm install`; Whisper için torch vb. (~4 GB) kurulu değil |
| `cartoon-shorts-kit` (MIT) | 2D kart karakter + 3D dünya | Çalışma kopyası `C:\Users\kullanici\my-shorts`; `npm.cmd` kullan |
| `ricksclips-style-shorts` (MIT) | Aynı tarz, 3 otomatik denetim | Yeni bilgisayarda `starter/` içinde `npm install` |
| `threejs-motoru` (MIT) | three.js sahnesi, kare denetimi | avenoxbeyin'den |
| `tools/kullanim-paneli` (MIT) | Claude kullanım paneli | `panel.py ac` / `durdur` |
| `humanizer` (MIT) | Başlık, açıklama, anlatım metni | İngilizce; Türkçeye uyarla |
| `watch` (MIT) | Video inceleme (kare + döküm) | Sesi duymaz |
| `librosa` (ISC) | Vuruş bulma | pip |
| `scenedetect` = PySceneDetect 0.7.4 (BSD-3) | Kesme sayımı ve çekim süreleri | pip, 2026-12-22. 16 filmde `izleyici_denetim.py` sayımıyla karşılaştırıldı: uyum 0,99. Günlük iş için `izleyici_denetim.py` yeter (daha hızlı); şüphede ikinci görüş olarak kullan |
| `blender-skills` = EL4CTEO (MIT) | 28 Blender skill'i, çalışan betikler: yağmur, ışık, kadraj, sadeleştirme, model denetimi | `D:\calisma\skill_kutuphanesi`; kapısı `blender-kitapligi` skill'i. 2026-12-22'de denendi |
| `anidoodle` (Apache-2.0) | Kodla 32 çizim tarzı: masal kitabı, kesme kâğıt, guaş | Aynı kitaplıkta; tarif `veosuz-canlandirma/references/cizim-tarzlari.md` |
| `rossark-motion-skill` (MIT) | Kukla hareket ölçüleri | Aynı kitaplıkta; ölçüler `tools/hareket.py`'ye işlendi |
| Depth Anything V2 Small, ONNX (Apache-2.0, 99 MB) | Tek kareden derinlik | `tools/derinlik_kamera.py` kullanır |
| `sound-studio` = conardli/garden-skills (MIT) | Kodla ses efekti ve ambiyans, CC0 ses arama ve indirme (lisans kaydıyla), düzey kapısı | Aynı kitaplıkta; kapısı `cizgi-film-kitapligi` skill'i. 2026-12-22'de denendi. Dinleme sayfası 12-23'te hazırlandı, kullanıcının sonucu bekleniyor. Aramada `--license cc0` yaz |
| `huashu-art-motion` (MIT) | Poz sayfasını saydam karelere ayırma, sanat akımı görünümünde çizim motoru, kamera ölçüleri | Aynı kitaplık ve kapı. Motor `tools/chrome_ile.py` ile kurulu Chrome'da çalışır; hazır sahneler yatay. Belgeler Çince |
| `line-art-animation` (MIT) | İnce mürekkep çizgili figür ve sahne (SVG), yürüyüş çözücüsü | Aynı kitaplık ve kapı. Çözücü Python'a çevrildi: `tools/yuruyus.py` (çubuk adamla sınandı, kuklada denenmedi) |
| `motion-skills` = iart-ai (MIT) | Tek HTML'de kodla kare kare film, yumuşatma eğrileri, 12 ilke | Aynı kitaplık ve kapı. Yalnız 3 skill alındı; anahtar isteyen `packages/iart-local` alınmadı |
| `threejs-skills` = cloudai-x (MIT) | three.js konu başvurusu, 18 dosya | Aynı kitaplık ve kapı. Yalnız metin |
| `cinecode` = sarpstar (MIT) | Gerçek adım, kumaş, kapı sesi (525 CC0 kayıt, Türkçe arama), açık arşivlerde CC0 ses arama, dilim dilim hareket ve ses teşhisi, konuşmasız film yazım ve hareket başvurusu | Aynı kitaplık ve kapı; 2026-12-23'te denendi. Paketin kendi SKILL.md'si her araç çağrısına kanca bağlıyor: skill olarak kurulmadı. `usage.py`, `tts.py`, `keys.py`, `make.py` çalıştırılmaz. Müzik araması güvenilir değil |
| `antialgorithm` = mankidev (MIT) | Fikirler benzeşince rastgele tohum; "varsayılan" görünümden kaçınma soruları | Aynı kitaplık ve kapı; tohum komutu `sessiz-hikaye-senaryo`'da. Hikâyeyi iyileştirdiği ölçülmedi |
| `sakuga-vfx` = finktheartist (MIT) | Düz 2B filme toz, çarpma, su, hız çizgisi efekti (saydam kare dizisi) | Aynı kitaplık ve kapı. Boyalı kukla filminde yapıştırma gibi duruyor (gözle bakıldı): yalnız düz 2B film. Aslı web arayüzü düğmeleri için |
| `tools/sayfa_bol.py` (kendi aracımız) | Gemini poz sayfası → saydam, eşit tuvalli, taban çizgisi hizalı kareler | 2026-12-23, 4 gerçek sayfada denendi; bir filmde henüz kullanılmadı. Her poza hangi plana yettiğini yazar (346 / 576 px). rembg `isnet-general-use` |
| `tools/ses_dinle.py` (kendi aracımız) | Sesleri kullanıcıya dinleten tek sayfa: dinle, işaretle, kopyala, yapıştır | 2026-12-23; gerçek Chrome'da sınandı |
| `tools/ses_pay.py` (kendi aracımız) | Her olay sesi, çaldığı andaki ortamdan kaç dB yüksek (`timeline.json` ya da `ses_taslak.json`); "KAYBOLUR" varsa düzeltmeyi yazar; `--karisim` ile taslak karışım | 2026-12-23; kendi sınaması, 8 sn'lik deneme sahnesi ve 8 bitmiş filmin `timeline.json`'u (7'sinde en az bir olay 8 dB'nin altında; 5a/2 ilk sürümde filmin kendi sesiyle sağlandı). Olay = `"olay": true`; ölçü 8a `_ortak/pay.py` ile aynı. Üst bilgi eşiği (25 dB) kulakla ayarlanmadı |
| `tools/ses_bant.py` (kendi aracımız) | Bitmiş filmin sesinde uğultu (bas) ve tıslama (tiz) arar; `--dosya` ile tek sesin frekans dağılımı | 2026-12-23; üç tonlu sınama dosyasında ffmpeg `astats` ile 0,01 dB tuttu. 8a'da yedi filmin beşinde kapanış tonunun uğultusunu buldu |
| `tools/dikey_kurgu.py` (kendi aracımız) | Bitmiş filmi eldeki kliplerden yeniden kurar: tek JSON'dan kesim, hareketli kadraj, netleştirme, vuruşu kareye oturan ses, 1080x1920; ses tepesini AAC'den sonra ölçüp kendi düzeltir | 2026-12-24, 28 filmin onarımında kullanıldı. Sıra: `bak` → `ciz --hizli` → `ciz` → `teslim_kapisi.py` |
| `tools/buyut.py` + `waifu2x-ncnn-vulkan` (MIT) | Yatay ya da küçük klipten dikey yakın plan kesilirken netleştirerek büyütme, ekran kartıyla | 2026-12-24, `D:\calisma\skill_kutuphanesi\waifu2x`. Kazanç küçük ama görünür; büyütme 1,7 kattan azsa gerekmez |
| `tools/yuva.py` (kendi aracımız) | Aynı anda en çok n ağır iş: çok ajan çizerken bilgisayar boğulmaz | 2026-12-24; `with yuva.Yuva('cizim', 4):` |
| `playwright` 1.66.1 (Apache-2.0) | `tools/chrome_ile.py` için tarayıcı sürücüsü | pip, 2026-12-22. Ayrı tarayıcı indirilmedi |
| `kukla-film-kalitesi` (kendi skill'imiz) | Kuklayla kodla film: kusur önleme kuralları ve sahne verisinden denetim | 2026-12-22, 6. bölümün 20 kusurundan. Aranıp kurulmayanlar: OpenMontage (AGPL), dylantarre/animation-principles (799 yıldız), video-shotcraft (ilgisiz) |
| avenoxbeyin kasası (MIT) | `D:\calisma\Beyin` | Köprüsüz; yalnız o klasörde açılan oturumda |

## Yapay zekâ siteleri
Şartlar 2026-12-24'te sitelerin kendi sayfasından okundu. Programla kullanım yasaksa ajan sürüsü gönderilmez; kullanıcı açıkça isterse tek sohbet açılır, insan hızında yazılır ve hesabın kısıtlanabileceği bir cümleyle söylenir. Yeni sitede önce bu iki sütun doldurulur, sonra iş verilir.

| Site | İşe yaradığı yer | Çıktısı para kazanan filme girer mi | Programla kullanım | Kaynak |
|---|---|---|---|---|
| Gemini | kare, yüz ifadesi, ses tanıma, izletme | evet | sohbet sayfaları robots.txt'te kapalı | policies.google.com/terms, gemini.google.com/robots.txt |
| ChatGPT | kör izleyici, fikir | evet | yasak | openai.com/policies/row-terms-of-use |
| DeepSeek | eleştiri, kör izleyici | evet | yasak | cdn.deepseek.com/policies/en-US/deepseek-terms-of-use.html |
| Grok | güncel bilgi | "Created with Grok" atfıyla | yasak | x.ai/legal/acceptable-use-policy |
| Meta AI | kör izleyici, taslak resim | şartında geçmiyor, taslak dışında kullanma | yasak | meta.ai/robots.txt, facebook.com/legal/ai-terms |
| Poe | günde 300 puan, tek bakışlık | modele bağlı | yasak | poe.com/tos |
| Qwen, Copilot | kullanma | hayır | yasak | qwen.ai/termsservice, microsoft.com/en-us/copilot/termsofuse |
| Cabina | kullanma | bedava hesapta hayır | bakılmadı | |

## Değerlendirildi, kurulmadı
`earshot` (≈2,2 GB) · `MMAudio` (GPU ister) · `apify-mcp-server` (ücretli) · `addyosmani/agent-skills` (video hattına katkısı yok) · `kajisho5/ffmpeg-skill` (hattın araçlarıyla çakışır) · `motion-video-kit`, `ai-film-skills`, `visual-skills`, `video-prompting-skill`, `director-skills` (işe yarayan fikirleri skill'lere alındı) · `lemo-opuscar` (lisansı belirsiz).
2026-12-22, ikinci tur: `youtube-agent-skill` (uzun, İngilizce, konuşmalı videoya göre: Shorts'ta ilk 30 sn'yi kanca sayıyor, Türkçe harfleri bölüyor) · `claude-youtube` (YouTube girişi ister) · `photoshop-mcp` (koşullar tamam; kullanıcı Photoshop kullanmıyor, isterse kurulur) · `3dsmax-mcp` (470 yıldız, kural dışı: kullanıcıya soruldu) · AutoCAD ve SketchUp köprüleri (1.000 yıldızın altında, birinin lisansı yok) · `rife-ncnn-vulkan` (2024'ten beri güncellenmedi) · `AnimatedDrawings`, `frame-interpolation` (arşivlendi) · `see-through` (12-16 GB ekran belleği) · `stickman-video-director` (1 GB, çöp adam).
2026-12-22, üçüncü tur (çizgi film skill'leri; 1.635 depo ve 2.567 skill tarandı, ayrıntı `github_bulgulari.md`): `codepawl/creator-generalist` (446 yıldız) ve `calesthio/generative-media-skills` (292 yıldız): yıldız kuralı tutmadı, ölçüleri `veosuz-canlandirma/references/kukla-oyunculugu.md`'ye alındı · `mromidev/claude-animated-shorts`, `fahniazz/shorts-studio-skills` (beğenilmeyen kart kukla tarzı) · `openmontageinc/openmontage` (AGPL; karakter skill'leri birkaç satır) · `remotion-dev/skills`, `vibe-motion/skills`, `minimax-ai/minimax-h3` (lisans yok) · `0x0funky/agent-sprite-forge`, `aldegad/sprite-gen` (ücretli API, oyun için) · `artemnovitckii/claude-animation-skills` (belirli oyunların görünümünü taklit ediyor) · `cth9191/animate` (anidoodle ile aynı iş) · `arjun988/blender-skills` (kurulu paketle çakışır, MCP ister) · `whaleyxbt/claude-motion` (sound-studio daha kapsamlı) · `google-gemini/demolab` (Gemini API anahtarı ister) · `dozentwelve/papermorph` (826 MB, anlatımlı kitap) · `dylantarre/animation-principles` (810 yıldız, sayısız genel metin) · hareketli grafik ve anlatımlı açıklayıcı paketleri (çizgi film değil).
2026-12-23, dördüncü tur (skills.sh'te 6.955 skill, depo aramasında 1.831, SKILL.md içi aramada 2.097 depo; önceki turda görülmeyen 4.639 depodan 4.546'sının künyesi okundu, 211'i lisans, yıldız, tarih ve boyut koşulunu tutuyor, 16'sının skill tanımları okundu; ayrıntı `github_bulgulari.md`): `ffroliva/gflow-cli` (MIT, 2.479 yıldız; Flow'u tarayıcı ajanı olmadan komutla sürer, ama Google'ın yayımlanmamış iç adresini kullanıcının oturumuyla çağırır, bir kez elle giriş ister ve kendi belgesi hesap riskini kabul eder: **karar kullanıcının**) · `nidhinjs/prompt-master` (genel istem yazımı; Veo ve Nano Banana'ya özel bir şey yok) · `pyang5166/gbro-collage-broll` (Gemini API anahtarı ister, anlatımlı video için) · `OpenSenseNova/SenseNova-Skills` (kurulu kodla video skill'leriyle aynı iş) · `ChatCut-Inc/agent-plugin` (hesaba bağlı) · `samuelgursky/davinci-resolve-mcp` (kullanıcı Resolve kullanmıyor) · `melonjs/melonJS`, `esengine/estella` (oyun motoru) · `googlecloudplatform/genmedia-creative-studio` (ücretli bulut). Koşulu tutmadığı için kullanıcıya bırakılanlar: `anbeime/skill` (10.681 yıldız, lisansı belirsiz) · `liangdabiao/Seedance2-Storyboard-Generator` (3.118, lisans yok) · `HeyChengC/vibe-knowledge-film` (2.089, lisansı belirsiz) · `YouMind-OpenLab/nano-banana-pro-prompts-recommend-skill` (1.956, lisans yok) · `cayden970207/nb3-pixel-character-craft` (1.448, lisansı belirsiz) · `AKCodez/higgsfield-claude-skills` (539, lisans yok).
2026-12-23, kanal ve yayın skill'leri: `coreyhaines31/marketingskills` (67.946 yıldız, MIT) ve `anthropics/knowledge-work-plugins` (38.560 yıldız) koşulları tutuyor ama LinkedIn, X ve şirket reklamı için yazılmış, İngilizce; sözsüz çizgi filme katkısı yok · `anthropics/skills` (211 bin yıldız): kanal ölçümü, kapak ya da çıkartma skill'i yok; `slack-gif-creator` yalnız Slack boyutları · `yutu` (766), `sergebulaev/youtube-skills` (135), `social-media-skills` (660): yıldız kuralı tutmadı, `yutu` ayrıca hesaba erişim ister · TubeLab (ücretli). Boşluk için kendi skill'imiz yazıldı: `kanal-karnesi`.

## İhtiyaç olursa bak
2026-12-22 incelemesi (ayrıntı `D:\calisma\Varyasyonlar\Tumu_analiz\github_bulgulari.md`): `Fannovel16/ComfyUI-Frame-Interpolation` (MIT; ağır çekim ve ara kare için artık yerel `tools/ara_kare.py` var) · `ACE-Step-1.5` (MIT, yerel müzik, ≈10 GB: önce sor) · `ComfyUI-SeedVR2` (Apache, video büyütme, ≈4 GB: önce sor).
`remotion-dev/remotion` (şirket kullanımı ücretli olabilir) · `ManimCommunity/manim` (matematik/bilim) · `patch-gg/pixelfx` (piksel-art) · `ahujasid/mcp-for-blender` (GPL: önce sor) · `win4r/video-director` (kodla video denetimi; 1.000 yıldızın altında: önce sor) · `ace-step/ACE-Step-1.5` (yerel müzik; telif iddiası doğrulanmadı) · `sindresorhus/awesome` (konu listeleri dizini).
2026-12-22, üçüncü tur: `greensock/gsap-skills` (MIT; web animasyonu) · `jtydhr88/screenwriting-skills` (MIT; senaryo yazımı, İngilizce) · `img2threejs` (Apache-2.0; görselden three.js nesnesi, dokulu yolu ücretli Tripo ister) · `scottstts/threejs-awesome-graphics-agent-skills` (gerçekçi su, yağmur, bulut; içinde GPL örnekler var: önce sor) · `doorlessai/explainer-video` (anlatımlı açıklayıcı) · `xikhar/pixelcore` (piksel resim).
2026-12-23, dördüncü tur: `emily2040/seedance-2.0` (MIT, 8.685 yıldız; Seedance 2.0 istem zanaatı: CapCut'ta Seedance kullanılırsa kur) · `azakhary/humanoit` (3B insan karakter düzenleyici; insan karakterli 3B seri olursa) · `daymade/claude-code-skills` içinden `video-comparer` (iki sürümü yan yana karşılaştırma) · yıldız kuralı tutmayanlar, önce sor: `danjdewhurst/story-skills` (571; hikâye yazımı), `langchain-ai/design-agent` (842), `Jane-xiaoer/paper-collage-ad-codex` (429), `qualixar/brief2mp4` (144), `vargHQ/skills` (125).

### avenoxbeyin: hangi işte ne

Eklerin tamamı `D:\calisma\avenoxbeyin_ekler` klasöründe (başka bilgisayarda yoksa github.com/avenoxai/avenoxbeyin, `extras/`). Yalnız gereken dosya okunur.

| İş | Parça | Durum |
|---|---|---|
| three.js sahnesi, kodla 3D çizgi film | `threejs-motoru` skill'i: `arac/bak.mjs` ile kare denetimi, `TAKTIKLER.md` (ışık, malzeme, post), `KAHRAMAN.md` (karakter önce döner tablada) | kurulu |
| Kullanım ve tasarruf raporu | `~/.claude/tools/kullanim-paneli/panel.py ozet --json`; çıktısı uzundur, dosyaya yazıp gerekeni oku, `kullanim_grafik.py` ile çiz | kurulu |
| Kapak, karakter sayfası, seri içinde tutarlı görsel | `gorsel-tasarim/SKILL.md`: onaylı referans ve düzeltme defteri | dosyadan okunur |
| Beğenilen videodan ders çıkarma, seri defteri | `video-motoru/REFERANS.md` ve `sablonlar/`; render için hyperframes skill'i geçerli | dosyadan okunur |
| Bitmiş filmi izletip hata bulma, ses dinletme | `kulak-goz` | Antigravity CLI (`agy`) ve giriş ister, dosyayı Google'a yollar; önce kullanıcıya sor. Film onayı kullanıcıda kalır |
| Unutulan bir kuralı kancayla yakalama | `kanit-denetcisi` | kanca ister; önce kullanıcıya sor |
| Notları Codex vb. ile paylaşma, Obsidian | `D:\calisma\Beyin` kasası | kurulu, köprüsüz |

`kapak-uretimi` ücretli API ya da ayrı üyelik kotası kullanabilir; onaysız çalıştırma. `hivemind`, `web-kopru`, `ruya` şu anki işlere uymuyor.

- **OpenImageIO 3.2.3.0** (Apache-2.0, 30 Aralık 2026): EXR/HDR dönüştürme ve bilgi (`oiiotool`). Yalnız proje içinde kurulu: `D:\calisma\Projeler_2026\ornek_daire\3d_model\gezinti\oiio`. 3ds Max 2023'te oiiotool olmadığı için gerekti.
