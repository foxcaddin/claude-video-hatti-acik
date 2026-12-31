# Kaynaklar — hangi kural nereden geldi

Bu skill 2026-12-09'da aşağıdaki dosyalardan damıtıldı. Kural eklerken ya da değiştirirken kaynağını bu tabloya yaz; kaynağı olmayan sayı "şef kararı" ya da "tahmin" diye işaretlenir.

## 1. Ham madde dosyaları
| Kısaltma | Dosya | İçerik | Güven |
|---|---|---|---|
| [YT] | `D:\calisma\Futbol_Varyasyonlari\_arastirma\youtube_arastirma.md` (+ `youtube_veri.json`) | 60 en çok izlenen futbolcu Shorts'u, 15 videonun kare/döküm ölçümü, reçete (§ 4), Zidane özeli (§ 5) | Ölçülmüş; sınırlar § 6'da (ses dinlenmedi, Türkçe örnek yok, Hintçe/Arapça döküm düşük güvenli, ~230/988 meta veri) |
| [VD] | `...\_arastirma\video_dersleri_UyYWh2BcZYA.md` | Kullanıcının gösterdiği eğitim videosundan (Claude + Premiere ile 30 futbolcu Shorts'u) dersler ve BİZE UYMAZ listesi | İzlenme/abone sayıları ve "kanca düzeltmesi izlenmeyi artırdı" çıkarımı anlatıcının ekranından, doğrulanamadı |
| [TL] | `...\_arastirma\telif_ve_yayin_kurallari.md` | YouTube telif, AI bildirimi, likeness, YPP, kişilik hakkı (ABD/FR/TR), marka, araç şartları, müzik, hazır açıklama metni | Birincil kaynak URL'li; doğrulanamayanlar § 6'da. Hukuki danışmanlık değil |
| [RP] | `D:\calisma\Futbol_Varyasyonlari\_skill_indirilen\RAPOR.md` § 3 | GitHub skill'lerinden damıtılmış senaryo, kanca, tempo, altyazı, güvenli alan, paketleme, TTS, telif kuralları | Kaynak satır numaralı; kaynaksız yüzdeler (§ 5) alınmadı |
| [BR] | `D:\calisma\Futbol_Varyasyonlari\Zinedi_Zidan\1\00_brief.md` | Kullanıcı kararları; karar günlüğünün SONUNDAKİ kayıtlar geçerli (Veo 3.1 Lite, CapCut 0 kredi, ElevenLabs ≤ 40.000) | Kullanıcı ve şef kararı |
| [BF] | `...\Zinedi_Zidan\1\qc\bakiye_ve_fiyat.md` | Flow, CapCut, ElevenLabs fiyat ve bakiye okuması, Türkçe ses adayları | 2026-12-09 okuması; her filmde A2'de yeniden okunur |

## 2. RAPOR.md'nin dayandığı GitHub repoları (betikleri çalıştırılmadı; yalnız RAPOR okundu)
| Repo | Lisans | Bu skill'de kullanılan |
|---|---|---|
| artemnovitckii/content-skills (`storytelling`, `viral-hooks`) | MIT | ama/bu yüzden bağlacı, önce son cümle, bakış açısı hamleleri, ritim, dört kanca hatası, yasaklı açılışlar. Bu iki skill `~/.claude/skills/` altında kurulu; uzun anlatım orada |
| ISpEedTEST/youtube-seo-skill | MIT | hibrit başlık formülü, Shorts başlığı ≈ 50 karakter, 1–3 hashtag, 5–15 etiket, kapak ≤ 4 kelime, döngü, Related video |
| social-media-skills/remotion-shorts-skill (`references/writing-shorts.md`) | MIT | kanca ≤ 10 kelime, 60 sn telif engeli (59 sn hedef), müzik kütüphanesi riskleri, inauthentic content, tek CTA |
| 45ck/content-machine (micro-doc, karaoke-ass, short-form-captions, retention-pass, hook-packaging, publish-prep-review) | MIT | mini belgesel iskeleti, beş satır, karaoke ASS, altyazı ölçüleri, tempo borcu, paket varyantları, hak defteri |
| iart-ai/tiktok-video-skills | MIT | tek fikir, açılan döngü, düzensiz kesme, punch-in %10–12, güvenli alan pikselleri, döngü. Kaynaksız yüzdeleri ("%87, 3 sn", "%58'e karşı %41", "%70 eşik") ALINMADI |
| coreyhaines31/marketingskills (edit-anatomy, motion-video-ads) | MIT | referans Reels'ten beat sheet, TTS-Whisper özel ad riski, loudnorm −16 / −1,5 |
| rediumvex/viral-hooks-skill | MIT (formüllerin geldiği `jakeolschewski/social-media-hooks-database` lisansı kontrol edilmedi) | kanca kategorileri (efsane/gerçek, kesinlik, hikaye), 3 varyant |
| Magerko/short-video-skill | MIT | nefes sınırı 4,5–4,7 sn, sayıların okunuşla sayılması, güvenli alanın resmi olmadığı uyarısı |
| yerinsabraham/video-edit-skill | Apache-2.0 (silindi) | ses miksi: efekt sesin 12–20 dB altında, 0,5 sn'de tek efekt, ducking |
| boring-marketing-com/ai-short-form-video-skill | Lisans yok, indirilmedi | yalnız iki fikir: senaryoyu sesli oku, seslendirme görüntüden önce |

Hiçbir repo kopyalanmadı; kurallar Türkçe olarak yeniden yazıldı ve kaynak satırı gösterildi.

## 3. Kural → kaynak haritası
| Kural (dosya § madde) | Kaynak |
|---|---|
| 9:16, 1080×1920, 30 fps, 55–60 sn, TR ses + altyazı, dilden bağımsız görsel | [BR] |
| ≤ 59 sn | [TL S1] + [RP 3.8/1] |
| Telif ve yüz kuralları | [BR] + [TL § 3] |
| Araçlar: Flow NB + Gemini Neon/Orta; Veo 3.1 Lite; CapCut yalnız kurgu | [BR] karar günlüğü sonu + kullanıcının kalıcı kuralı + [TL S7] |
| 2–4 klip, çekim başına 2 deneme | kullanıcı kararı (görev metni) + [BR] |
| Seri farklılığı (telif § 5) | kullanıcı kararı + [TL S4] + [RP 3.8/3] |
| Tek anlık açı, kaçınılacak 2006 (senaryo § 1) | [YT § 1, § 4.9, § 5] |
| Bakış açısı hamleleri, tek fikir (senaryo § 1) | [RP 3.1/1, 3.1/6] |
| Yapı kalıpları Y1–Y4 (senaryo § 2) | [YT § 4.4], [RP 3.1/3, 3.1/13], [VD § 4] |
| Saniye saniye tablo ve oranlar (senaryo § 3) | [YT § 4.4] |
| 145–165 kelime, 2,5–2,8 k/sn (eski tahmin; ölçümle değişti: 125–130) | [YT § 4.1] |
| Cümle 8–14 kelime (senaryo § 4) | [YT § 4.1] |
| Kanca ≤ 3 sn, ≤ 10 kelime, 8 kalıp, 4 hata, yasaklı açılışlar, 3 varyant (senaryo § 5) | [YT § 4.3], [RP 3.2], [VD § 3d] |
| Kapanış kalıpları K1–K5 (senaryo § 7) | [YT § 4.6], [RP 3.1/5, 3.1/10–11] |
| Plan sayısı 32–38, ortalama 1,6–1,9 sn, ilk 5 sn ≤ 1,2 sn (görsel § 5) | [YT § 4.2] |
| Palet 4 HEX + beyaz, stil bloğu 12 başlık, sahne türleri (görsel § 2–4) | [VD § 3a, § 4] |
| Ölçek %98 → %103,5, punch-in %10–12 (görsel § 9) | [VD § 4], [RP 3.3/3] |
| Altyazı 1–3 kelime, %62–70, 56–80 px, dış çizgi 2–6 px (görsel § 11) | [YT § 4.5], [RP 3.4/6] |
| Güvenli alan 900×1400 (görsel § 11/6) | [RP 3.5] (organik içerik için resmi değil) |
| Sessizlik ≤ 0,3 sn, efekt −12…−20 dB, −16…−14 LUFS (görsel § 12) | [YT § 3c], [RP 3.3/8–9], `capcut-kurgu` § 4 |
| Veo 3.1 Lite fiyatları, ses adayları (görsel § 8, § 10) | [BF] |
| YAP/YAPMA, kontrol listesi, hazır metin, AI bildirimi (telif § 2–7) | [TL § 2–5] |
| Kare denetiminin 8 sorusu (telif § 3) | [TL § 3 Görsel] maddelerinden soruya çevrildi |
| Başlık kalıpları ve oranları, %0,79 beğeni/izlenme (paket § 1, § 6) | [YT § 4.7–4.8] |
| ≈ 50 karakter, 1–3 hashtag, 5–15 etiket, kapak ≤ 4 kelime (paket) | [RP 3.6] |
| %70–75 "stayed to watch", günde ≈ 5 yükleme (paket § 5–6) | [VD § 4] — anlatıcının görüşü, doğrulanamadı |

## 4. Kaynaklar arasında çelişkiler ve seçilen yol
| Konu | Kaynak A | Kaynak B | Seçilen |
|---|---|---|---|
| Türkçe 60 sn kelime | [YT] 145–165 (tahmin) | [RP 3.1/9] 110–135 (kaba tahmin) | 125–130 (Zidane ölçümü: 2,27 kelime/sn) |
| Plan süresi | [YT] ölçülen ~1,3 sn (anlatımlı), 1,6–1,9 sn öneri | [RP 3.3/1] 2–4 sn (belgesel 1,5–3) | [YT]: türün kendi ölçümü |
| Altyazı | [YT] 1–3 kelime, %55–72 | [VD] tek satır ≤ 35 karakter, küçük, 4–6 kelimelik blok; [RP] 2–4 kelime, %62–70 | 1–3 kelime (ölçülen çok izlenenler), konum %62–70 (kesişim) |
| Hashtag | [YT] 8–12 (çok izlenenlerde sık) | [RP 3.6/4] 1–3 | Seri içinde A/B (paket § 3) |
| Kapanış | [VD] her filmde aynı yorum çağrısı | kullanıcı kararı: aynı kapanış art arda yok; [TL S4] aynı çıkış serbest | Kullanıcı kararı (daha sıkı) |
| Klip modeli / müzik | `kisa-animasyon-uretimi` ve `flow-veo-istem`'de Seedance ve CapCut kütüphanesi seçenek | kullanıcı kararı 2026-12-08/09 | Bu seride yalnız Veo 3.1 Lite; CapCut kütüphanesi yok |
| `elevenlabs-ses-tasarimi` "Müzik … CapCut kütüphanesinden kullanıcı ekler" | — | [TL S7] CapCut müziği YouTube'da lisanssız | Bu seride CapCut müziği yok |
| Yasak satırı "no logos, no text" | `flow-veo-istem`: istenmeyeni anma (ışık/ateş için) | [TL § 3]: istemlere "no logos…" ekle | Olumlu tarif + yasak satırı + her karede göz denetimi |
| Ses yüksekliği | `capcut-kurgu` −16…−14 LUFS, ≤ −1 dBTP | [RP 3.3/9] −16 LUFS, −1,5 dBTP; [YT] ölçülen −8…−15 | −16…−14 LUFS, tepe ≤ −1,5 dBTP |

## 5. Lisans notu
- RAPOR'daki repoların hepsi MIT (biri Apache-2.0); rediumvex'in formül kaynağının lisansı kontrol edilmedi. Bu skill hiçbir repodan metin kopyalamadı; kuralların Türkçe özetini ve kaynak satırını içerir.
- Araştırma dosyalarındaki video başlıkları ve kanal adları yalnız ölçüm kaydıdır; o videolardan senaryo, görüntü, müzik alınmaz.
