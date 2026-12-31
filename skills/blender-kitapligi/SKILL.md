---
name: blender-kitapligi
description: Blender ile iş yaparken KULLAN - sahne, ışık, kamera kadrajı, yağmur, kar, sis, ıslak yol, kürk, kemik ve kukla, çizgi film görünümü (toon, kontur), malzeme, render ayarı, üçgenli modeli sadeleştirme, çakışan yüzey denetimi, FBX/GLB/USD dönüşümü. 28 hazır Blender skill'inin yerini ve denenmiş komutlarını verir; yalnız gereken dosya okunur.
---

# Blender kitaplığı

Yer: `D:\calisma\skill_kutuphanesi\blender-skills\skills\<ad>\SKILL.md` (EL4CTEO/blender-skills, MIT, Blender 5.2-5.3). İşe uyan **tek** dosyayı oku. Klasör yoksa: `git clone --depth 1 https://github.com/EL4CTEO/blender-skills D:/calisma/skill_kutuphanesi/blender-skills`

## Çalıştırma
```bash
export BLENDER_EXE="D:/Blender/blender.exe"
R="D:/calisma/skill_kutuphanesi/blender-skills/skills/blender-core/scripts/run_in_blender.py"
python "$R" --list                                                # bütün araçlar
python "$R" --blend a.blend --tool <araç> -- --help               # seçenekler
python "$R" --blend a.blend --tool <araç> -- ... --save b.blend   # kaynak dosya değişmez
```
Araçlar JSON yazar: `ok` çalıştı demektir, `pass` denetimden geçti demektir.

## İş ve dosya
| İş | `blender-…` |
|---|---|
| Gün saati, sis, yağmur, kar, ıslak yol, şimşek | `weather-fx` |
| Kadraj, güvenli alan, 9:16'ya kamera oturtma | `camera-framing` |
| Işık kurma, HDRI, döner tabla | `lighting-lookdev` |
| Render ayarı, gürültü giderme, kare dizisi | `rendering` · sonrası `compositing` |
| Çizgi film görünümü, kontur çizgisi | `stylized-npr` |
| Kürk, saç | `hair-grooming` |
| Kemik, ağırlık, IK | `character-rigging` · yüz `facial-shapekeys` · hareket `animation` · giysi `clothing` |
| Arazi, ağaç serpme, modüler duvar | `environment-kits` · düğümler `geometry-nodes` |
| Su, kumaş, düşen cisim, duman | `simulation` |
| Mobilya, araç, sert yüzey | `hardsurface-modeling` · malzeme `pbr-materials` · UV `retopology-uv` · pişirme `texture-baking` |
| Model denetimi (çakışan yüzey, boşta parça, ters normal) | `asset-qa` |
| Toplu dosya dönüştürme | `pipeline-automation` · dışa aktarma `export-pipelines` |
| Blender hatası, sürüm farkı | `core` |
| Seyrek gerekenler | `scene-setup` · `sculpting` · `video-editing` · `addon-development` · `game-optimization` · `gaussian-splats` |

## Denenmiş (2026-12-22, bu bilgisayar)
- **Yağmurlu sokak:** `scene_mood --time blue_hour` → `precipitation --type rain --ground Yol --loop-frames 48` → `surface_weather --objects Yol --wetness 0.8 --puddles 0.5 --ripples 0.6`. Her adım 3-5 sn. 1080x1920 EEVEE, 32 örnek, yoğun yağmur: 48 kare 213 sn, yani 4 sn'lik çekim 7 dakika (basit kutu sokakta; kürk ve kalabalık sahne uzatır). İlk render bir kez 75 sn sürdü, süreyi ikinci kareden ölç. Zemin sık bölünmüş ızgara olsun.
- `--time` değerleri: afternoon, blue_hour, golden, moonless, morning, night, noon, sunrise, sunset. "dusk" yok.
- `--fog-visibility 120` sokağın rengini soldurdu; belgedeki 250 ile başla.
- **SketchUp'tan gelen üçgenli duvar:** `auto_retopo --objects Duvar --method planar --save b.blend` üç pencereli duvarı 72 üçgenden 21 yüze indirdi (17'si dörtgen, kalan 4'ü pencereli büyük yüzler). Adı `<nesne>_low` olur, kaynak gizlenir. 3ds Max'e göndermeden önce işe yarar; Max'te yakından bak.
- **Çakışan yüzey:** `qa_check --objects Duvar Duvar_kopya Bosta --profile render --no-uv` aynı yere binmiş iki duvarı `zfighting`, havada duran parçayı `floating` diye yakaladı. Nesne adlarını ver; vermezsen yalnız etkin nesneye bakıp GEÇTİ diyor.
- Uzun dizide her ikinci kareyi çiz, arasını `ara_kare.py kareler` doldursun; "riskli" dediği kareleri Blender'da çiz.

Karar kuralı: çekim Blender istiyor mu, yoksa kareden kodla olur mu? Önce `veosuz-canlandirma` tablosu.
- **Tek ürün fotoğrafından model (2026-12-23, aplik):** önce kamerayı ve oranları fotoğraftan çöz (`Desktop\aplik\blender\olcum\fit.py`: dış hat + vida/açıklık noktaları, sapma 0,2 piksel), oluk/girinti derinliğini de kenardan ölç (`prof.py`); gözle verilen ilk oluk derinliği fazla çıktı. Aynı kameradan çizip fotoğrafla yan yana bak. Örnek: `aplik_modelle.py` (hepsi dörtgen, FBX çıkışlı).
