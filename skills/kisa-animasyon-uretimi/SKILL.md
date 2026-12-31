---
name: kisa-animasyon-uretimi
description: Ana video üretim hattı. YouTube/Reels için animasyon, çizgi film, masal ya da video üretimi istendiğinde KULLAN — konuşmasız kısa hikaye, simülasyon videosu (yapay zeka X'i öğreniyor), kodla hareketli grafik ya da anlatımlı açıklayıcı video, Shorts, var olan filmin varyasyonu. Tür seçimi, adım sırası, ajanlar, teslim koşulları, yayın paketi.
---

# Video Üretim Hattı

Kredi, zaman, tek önizleme ve yerel kurgu kuralları `~/.claude/CLAUDE.md`'dedir. Serinin kendi notları (`00_brief.md`, `DEVIR.md`, `_sablon\`) bu dosyadan önce gelir. Seri filmde önceki filmin yalnız brief ve analiz dosyasını oku.

## Kullanıcının değişmez tercihleri
- **Konuşmasız** hikaye: replik, anlatıcı, ekranda yazı yok; ambiyans ve efekt var. Konuşmalı istenirse kredi harcamadan önce hatırlat: 42 sn'lik deneme ≈1.670 ElevenLabs + 74 CapCut kredisi ve 4 milyon token tuttu, replikler ağza oturmadı. Karar onun. (Tür C/D anlatımlıdır, bu kural onlara değil.)
- **Dikey 9:16, 1080x1920.**
- **İmza `@hesabiniz` her yeni filmde** (kullanıcı isteği, 2026-12-31): köşeye değil, sahnedeki bir eşyaya işlenir (kutu, kapı, tabela); uygun eşya yoksa ortaya yakın, küçük, yarı saydam ve her planda yer değiştiren yazı. Kapağa ve dosya bilgisine de yazılır; imzasız asıl `imzasiz/` klasöründe kalır. "Ekranda yazı yok" kuralının istisnasıdır. Çalışan kod: `D:\calisma\Varyasyonlar\Sensorlu_Lamba\kod\film.py` (`YER`, `isle`, `imza`).
- **Küçük çocuk yalnız görüntüden anlamalı.** Bitmiş filmi kullanıcı denetler; Gemini'ye onaylatılmaz, danışılabilir (Ricks Clips notundaki "her fazda Gemini onayı" yalnız o filme aitti).
- Yeni bir tarz ya da yöntemde bütün filmi üretmeden önce bir örnek kare göster; denetimden geçmesi beğenildiği anlamına gelmez.

## Tür seçimi
| Tür | Ne zaman | Yol |
|---|---|---|
| A. Konuşmasız hikaye | Duygusal, karakterli | Aşağıdaki iki yöntemden biri |
| B. Simülasyon | Yapay zeka bir şeyi sıfırdan öğreniyor | Kod → kare kayıt → anlatım (`references/video-turleri.md`) |
| C. Hareketli grafik / açıklayıcı | Bilgi, tarih, liste | HyperFrames ya da Remotion (`references/video-turleri.md`) |
| D. Yumurta kafa Shorts | Şaşırtıcı gerçek hikaye, anlatımlı | `yumurta-stili` |

Konuya uyan başka skill varsa (papercraft, futbolcu-reels, cartoon-shorts-kit…) onu kullan.

**Tür A yöntemleri** (seçim, kullanıcı kararı 2026-12-25: kukla dizilerinde 1; 7a ve 8a gibi 3B görünümlü dizilerde 2)
1. **Görseli giydir, kodla canlandır** (beğenildi: Sarman & Karabaş): Gemini yalnız görsel üretir, görsel 2D/3D kuklaya giydirilir, hareket kodla verilir. "Görselleri hareket ettir" bu demektir. Düz kodla çizilmiş kart kukla beğenilmedi. Tam çizim TEK kez yapılır; önce `adana-kedi-kopek-5\kod` içindeki `tara.py`, `sicrama.py`, `kirinti.py` ve bütün filmin `taslak.py` şeritleri temiz olmalı.
2. **Görselden klip:** hikâyeyi taşıyan kilit anlar (alma, verme, düşme, tepki, final) gerçek klip, kalan çekimler `veosuz-canlandirma` tablosundan. Araçlar ve sıra `flow-veo-istem`'de.

Özel durumlar: var olan filmin varyasyonu → `references/varyasyon-uretimi.md`; konuşmalı çocuk bilim filmi → `references/cocuk-bilim-filmi-zanaati.md` ve `references/konusmali-sahne-teknik.md`.

## Adımlar
1. **Brief** (`00_brief.md`): istek, tür, süre, tavan, kararlar. Kullanıcı konu vermediyse 3 farklı fikir sun.
2. **Senaryo** (`senarist`): `02_senaryo.md`, `cekimler.json`, `03_bible.md`. `hikaye_defteri.py denetle` GECTI ve `zincir_denetim.py senaryo` 0 hata. Bilgi içeren senaryoda iddiaları kaynakla doğrula.
3. **İstemler** (`gorsel-yonetmen`) ve ses planı (`ses-tasarimci`) birlikte: `04_istemler.md`, `ses/ses_plani.md`.
4. **Kareler** (`flow-operatoru`): tek partide, tek tarayıcı ajanı. Kontak sayfasını kendin aç ve denetle; istemdeki eylem ya da konumu tutmayan kareyi klibe gönderme.
5. **Klipler ya da kod animasyonu:** çekim listesi bitince her çekime `yol` yazılır (`veosuz-canlandirma` tablosu). Önce her çekimin ilk ve son karesi `kare_kukla.py bak`'tan geçer; kodla yapılabilen çekim için Veo istenmez (`flow-veo-istem`). Kalanlarda en riskli çekim ilk; tutmazsa çekim tasarımını değiştir. Onaylı karelerin klipleri toplu gönderilir, birlikte indirilir.
6. **Kurgu** (`kurgucu`, `capcut-kurgu`): `zincir_denetim.py kurgu` + tek önizleme + **`izleyici_denetim.py` GECTI**.
7. **Teslim kapısı (tek komut, bir dakika; `--sahne` ile üç dakika):** `python ~/.claude/tools/teslim_kapisi.py film.mp4 --cikti qc/teslim --cekimler cekimler.json`; kodla çizilen kukla filmde ayrıca `--ses kod/ses.py --sahne kod/sahne.py`. Bütün denetimleri birlikte çalıştırır. Film kendi parçaları ve kendi ses karışımıyla da karşılaştırılır (`gizli_kusur.py`; `birlestir.sh` bulunamazsa `--liste` ve `--karisim` ver). **Yabancı göz zorunlu:** `yabanci_goz.py hazirla film.mp4 --cikti qc/yabanci`, çıkan `SORU.md` hikâyeyi görmemiş yeni bir ajana (Sonnet) ya da Gemini'ye verilir, yanıt `--yabanci qc/yabanci/YANIT.json` ile kapıya girer; tam çizimden önce aynısı `--kareler` ile taslakta yapılır. Nedeni: ilk altı film eski kapıdan geçmişti, yabancı gözle 54 kusur çıktı; eski kapı bilerek bozulan 24 kopyanın 19'una GEÇTİ diyordu. "Derdi 4. saniyede belli" yalnız giriş biletidir, tutma tahmini değildir (22 çiftte ayırmadı); en iyi ayıran soru "arkadaşına gönderir misin" oldu (16'ya 5). **KALDI varsa film sunulmaz**; her `BAK` satırına gözle bakılır, kararı tek cümleyle yazılır; `_kor.jpg` hikâyeyi bilmeyen birine sorulur (§ Devam kapısı). Denetimler ayrı ayrı dururken hep biri atlanıyordu, kusurlar teslimden sonra bulundu (2026-12-24). **Teslim mesajı:** ilk cümle yüklenecek dosyanın tam yoludur; eski bir sürüm varsa "onu yükleme" diye anılır (22 Aralık'ta onarılmış kopyalar verildi ama "bunları yükle" denmedi, 8 film eski dosyayla yüklendi). Yayını durduracak bir kusur varsa (siyah kenar, simsiyah ilk kare, kesmede değişen oyuncu) ilk cümle odur (listenin beşinci maddesi olursa okunmuyor) ve düzeltilmiş dosya yanında hazırdır; sonra dosya yolu, `_TESLIM.txt` SONUC satırı, harcanan kredi, kalan kusurlar, kulakla dinlenecek yerler (saniyesiyle), ses dinleme sayfasının yolu (`ses/DINLE.html`) ve tek satır "bu filmde kullanılan skill ve araçlar".
8. **Yayın paketi** (`haluk`): `YAYIN.md`; `python ~/.claude/tools/yayin_denetim.py YAYIN.md` çalıştırılır, KALDI varsa teslim edilmez (yapıştırılan metinde iç not, boş `[link]` ve yanlış ad kalıyordu). Film yayınlandıktan 2 ve 7 gün sonra kullanıcıdan izlenme sayılarını iste, `references/izlenme_defteri.csv`'ye yaz. Sonraki senaryodan önce bu dosyayı oku: beğenilen tarzı tahmin değil sayı söyler.
9. **Kapanış:** `KULLANIM_RAPORU.md` + kodla grafik; `HIZ_VE_TASARRUF_ANALIZI.md`; yeni ve kalıcı ders varsa `references/dersler.md`.

Uzun oturumda kurallar bu arada değişmiş olabilir: kurgudan önce `~/.claude/CLAUDE.md` § Video'yu ve bu dosyadaki "Teslim etmeme koşulları"nı yeniden oku.

Ajan görevine hedefi, nedenini, sınırları (tavan, dokunulmayacak dosyalar) ve "bitti" ölçütünü yaz. Paralel ajanlar aynı dosyaya yazmaz. Düzeltmede uzun ömürlü ajanı diriltme; kısa brifli yeni ajan aç.

## Sormadan kullanılacaklar
Kullanıcı skill ya da araç adı söylemez; her adımda aşağıdaki satır kendiliğinden uygulanır (2026-12-23, kullanıcı isteği). Adımı ajan yapıyorsa o adımın satırını görev metnine yaz: ajan bu dosyayı görmez. Tabloda olmayıp işe yarayan kurulu skill varsa onu da kullan. Teslimde kullanılanları tek satırla bildir.

| Adım | Skill | Araç ya da dosya |
|---|---|---|
| 1 Fikir | `sessiz-hikaye-senaryo` | `hikaye_defteri.py bos`; fikirler benzeşirse tohum (`cizgi-film-kitapligi` § Fikir tohumu) |
| 2 Senaryo | `sessiz-hikaye-senaryo`; kukla filmde ayrıca `kukla-film-kalitesi` § Sahne yazmadan önce | `hikaye_defteri.py denetle`, `zincir_denetim.py senaryo` |
| 3 İstemler | `flow-veo-istem` | karakter başına poz sayfası istemi (§ Tutarlılık 8); gerçek yer çizilecekse önce `mekan_defteri.py bul "Büyük Saat"`, çıkan görsel referans verilir |
| 3 Ses planı | `elevenlabs-ses-tasarimi` + `cizgi-film-kitapligi` § Ses | gerçek adım, kumaş, kapı sesi `sounds.py`; ambiyans kodla `sound.py`; düzey `ses_pay.py` (her olay sesi ortamdan en az 8 dB yüksek); kukla filmde `ses_vurus.py olc ses.py` (temas sesi temasla aynı karede mi; `ALTTA`: ses var ama müziğin altında, duyulmuyor); `ses_dinle.py` |
| 4 Kareler | `flow-veo-istem` | poz sayfası gelince `sayfa_bol.py bol`, `kontak.jpg`'ye bak. Eksik yüz ifadesi (üzgün, şaşkın) aynı karakterin görselini Gemini'ye verip yalnız ifadeyi değiştirterek alınır: kirpi ilk denemede üzgün çıktı, kredisiz (24.12.2026) |
| 5 Hareket | `veosuz-canlandirma`; kukla filmde `kukla-film-kalitesi`; 3B mekânda `blender-kitapligi`; three.js'te `threejs-motoru` | `kare_kukla.py bak`, `derinlik_kamera.py`, `hareket.py` (vurgu: `firla`); `veosuz-canlandirma/references/kukla-oyunculugu.md` § 1 süreler, § 1b hareketin boyu, § 7 sıra; çizim bitince `hareket_olc.py` (iyi filmlerin aralığında mı) |
| 6 Kurgu | `capcut-kurgu` | bitmiş ya da yatay film yeniden kurulacaksa `dikey_kurgu.py kurgu.json bak` (kesim, kadraj, ses tek dosyada); `zincir_denetim.py kurgu`, `ses_pay.py timeline.json`, `ses_hedef.py` (ses sert ya da uğultuluysa), `izleyici_denetim.py`, `ses_bant.py` (uğultu var mı), `yuz_tara.py` (ağız ve gaga: her planda her karakterin yüzü ayrı kutu, 0,1 sn adım), `plan_kareleri.py film.mp4 qc/planlar --ozet` (her planın ilk ve son karesi: kaybolan eşya, değişen karakter, olaydan önce duran iz; şef kendisi bakar); film durgun çıkarsa `cizgi-film-kitapligi` § Film teşhisi |
| 7 Teslim | | `ses/DINLE.html` yolu, kullanılanlar satırı |
| 8 Yayın | `viral-hooks`, `storytelling`, `humanizer` (`haluk`) | `qc.py hook`: ilk 2 saniye hareket ediyor mu |
| 9 Ölçüm (yayından 2 ve 7 gün sonra) | `kanal-karnesi` | `kanal_olc.py olc karne CIKTI.png`: yedi kanalın herkese açık sayıları, erken yargı vermez |

Tür B-D ve hazır stiller (`papercraft`, `yumurta-stili`, `cartoon-shorts-kit`, `ricksclips-style-shorts`, `hyperframes`) kendi skill'iyle yürür; ses planı, kurgu ve teslim satırları onlarda da geçerlidir.

## Teslim etmeme koşulları
Düzelt, sonra sun; "bilinen kusur" diye teslim etme:
- Bir kesmede nedeni gösterilmeden beliren, kaybolan, yer ya da boy değiştiren nesne/karakter. Sıra: yapan → eylem → sonuç.
- Hikayeyi taşıyan anın kırpılmış ya da eksik olması; filmin sonuca bağlanmaması.
- Kopya karakter, morflaşma, kıyafet/kürk değişimi, bible'daki boy oranından sapma, camın/kapının yanlış tarafı.
- Hikaye nesnesinin çekimler arasında biçim, renk ya da boy değiştirmesi (her karede yakın kırpıp yan yana koy).
- Gerçek bir yerin iki filmde iki ayrı bina gibi durması (Büyük Saat böyle çıktı). Yeni istem yazmadan önce o yerin ilk filmdeki görselini aç ve referans ver.
- Dizinin önceki bölümleriyle aynı açılış. İlk kareleri yan yana koy; Sarman ve Karabaş'ın sekiz filminin yedisi yatan köpekle açılıyor.
- Konuşmasız filmde konuşur gibi ağız oynaması (12 fps yüz kırpımıyla bakılır).
- Filigran.
- `izleyici_denetim.py` KALDI: siyah bant, karanlık ya da bembeyaz ilk kare, aynı kadraja 14 sn'den uzun bakış, dakikada 8'den az farklı kadraj, filmin dörtte birinden çoğu donuk kare ya da 2,5 sn'den uzun kıpırtısız aralık (fotoğraflı, anlatımlı türde `--duragan`). Yatay film dikeye siyah bantla çevrilmez.

Ajan sesi duyamaz: ölç, doğrulanamadığını yaz. Ek güvence gerekirse `references/denetim-ve-elestirmen.md` ya da hikayeyi bilmeyen bir ajana kare şeritleriyle "ne oldu, neden, sonunda ne değişti?" sor.

## Devam kapısı
Film, içinde daha önce görünmüş bir şeyi sürdürebiliyorsa tek bir merak sorusuyla biter. Sürdüremiyorsa duygunun en yüksek anında biter ve `cekimler.json`'a `"kapi": "yok: nedeni"` yazılır (kullanıcı kararı, 2026-12-25).

Soruyla biten filmde:
- Duygu tamamlanır, son 2–3 saniyede tek bir yeni şey görünür; hareket bitmeden kesilir (son karede bekleme en çok 0,3 sn), siyaha kararmaz. Kimse uyanmaz, kimse üzülmez.
- Soru o bölümün içinde anlaşılır; bölümde hiç görünmemiş birine soru kurulmaz.
- Yeni şey canlıdır, hareketinin nedeni karede görünür, sahnedeki biri ona tepki verir. Karenin soldan %6–84, yukarıdan %12–76 alanında en az 1 sn görünür.
- `cekimler.json`: `"kapi": {"cekim", "nesne", "soru", "cevap"}`. Bitince `kapi_olc.py film.mp4 --resim kare.jpg --serit kor.jpg`; `kor.jpg` hikâyeyi bilmeyen birine gösterilir.

Son sahneyi yazmadan ve ölçmeden önce `references/devam-kapisi.md`'yi oku: ses ve süre sınırları, sorulacak sorular, sınanmış örnekler.

## Klasör
`00_brief.md 01_fikirler.md 02_senaryo.md 03_bible.md 04_istemler.md cekimler.json timeline.json YAYIN.md` · `gorseller/ klipler/ ses/ kod/ qc/`

## Araçlar (`~/.claude/tools/`)
`hikaye_defteri.py` (`bos`, `denetle`, `ekle`, `liste`, `acilislar`) · `mekan_defteri.py` (`bul`, `sayfa`, `ekle`, `liste`: gerçek yerlerin geçerli görseli) · **`teslim_kapisi.py` (bitmiş filmin bütün kapıları tek komutta)** · `yabanci_goz.py` (`hazirla`, `denetle`: hikâyeyi bilmeyen biri anlıyor mu, her kesmenin öncesi ve sonrası) · `gizli_kusur.py` (kapının içinde: eksik ses, ters ya da yinelenen parça, araya giren yabancı kare, başa dönen ortam sesi) · `yatak_yap.py` (kısa ortam kaydından başa sarmayan yatak) · `parca_esitle.py` (parça yamandıysa birleştirmeden önce: hepsi aynı ayarda mı) · `izleyici_denetim.py` (bitmiş film kapısı; ilk kare önceki filmlerle aynı mı, o da burada) · `kapi_olc.py` (son saniyedeki yeni şey görünüyor mu) · `sicrama_denetim.py` (tek karelik sıçrama ve benzer kadraja kesme) · `ses_vurus.py` (kukla filmde temas sesi temasla aynı karede mi) · `hayalet_kare.py` (tek kare yarı saydam kalan kukla) · `parca_taze.py` (kukla düzeldikten sonra yeniden çizilmeyen eski parça kaldı mı) · `plan_kareleri.py` (her planın büyük kareleri, gözle denetim sayfası; `--ozet` ilk ve son kareler) · `yeniden_kadraj.py` (`oner`, `uygula`: kredisiz yakın plan ve 16:9 → 9:16) · `kare_kukla.py` (`bak`, `nokta`, `ornek`: iki kareden Veo'suz klip) · `derinlik_kamera.py` (tek kareden derinlikli kamera) · `hareket.py` (kukla oyunculuğu) · `yuruyus.py` (iki ayaklı yürüyüş) · `sayfa_bol.py` (`bol`, `sina`: poz sayfası → saydam, hizalı kareler) · `ses_pay.py` (`timeline.json` ya da ses taslağı: her olay sesi ortamdan kaç dB yüksek; taslak karışım) · `ses_dinle.py` (sesleri kullanıcıya dinleten sayfa) · `ses_bant.py` (film sesinde uğultu ve tıslama arar) · `ara_kare.py` (ağır çekim, Blender ara karesi) · `zincir_denetim.py` (`senaryo`, `kurgu`, `ornek`) · `klip_denetim.py` (`klip`, `kesme`, `titreme`, `film`, `ses`) · `capcut_build.py --kuru` (timeline ön denetimi) · `kullanim_grafik.py` · `kanal_olc.py` (`olc`, `karne`, `goruntu`: YouTube izlenme karnesi ve yüklenen filmin ilk karesi, kenarları) · `capcut_yukle.js` · `clip2png.ps1` (panodan PNG).
Dış repolar: `references/arac-ve-repolar.md`. Servis tuzakları: `references/dersler.md`.
