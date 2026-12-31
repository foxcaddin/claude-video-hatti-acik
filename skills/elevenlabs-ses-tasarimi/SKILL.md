---
name: elevenlabs-ses-tasarimi
description: Video/animasyon için ses efekti, ambiyans ve foley planlarken, ses kaynağı seçerken ve ses düzeyi ölçerken KULLAN. Katman planı, hiza, ölçüm; ElevenLabs üretimi yalnız kullanıcı yeniden üye olursa.
---

# Ses Tasarımı

**ElevenLabs üyeliği 2026-12-15'te bitti.** Kaynak sırası (tek sıra budur; ajan tanımı da bunu izler): 1) onaylı ses dosyaları (kullanıcının dinleme sayfasında "İyi" dediği sesler: `D:\calisma\skill_kutuphanesi\onayli_sesler`; klasör ilk onayla açılır, yoksa bu adımı geç) → 2) klibin kendi sesi (klip varsa; konuşma ve müzik yoksa) → 3) aşağıdaki kredisiz yol → 4) YouTube Ses Kitaplığı → 5) CapCut yapay zeka ses üretimi (kredili; önce bedeli oku). CapCut'ın hazır müzik/efekt kütüphanesi kullanılmaz.

**Kredisiz yol (sıranın 3. basamağı; 2026-12-22, 12-23):** komutlar `cizgi-film-kitapligi` skill'inin § Ses bölümünde; plan yazmadan önce onu yükle.
1. Gerçek kayıt: adım (çimen, beton, tahta, kar, halı; her birinde 5 ayrı kayıt), kumaş, kapı, gıcırtı, çarpma → `sounds.py` (525 ses, CC0, atıf gerekmez).
2. Orada olmayan gerçek ses (hayvan, kuş, sokak ve kalabalık ambiyansı) → `asset_search.py --licence cc0,pd`; olmazsa `sound.py search --license cc0`. Arama siteleri sınır koyuyor (23.12 gecesi biri 429, öbürü 403 verdi): toplam en çok 2 arama dene (araç başına değil; sorgu kısa ve İngilizce, örnek `street ambience`); yine yoksa 3. maddeye geç ve plana "gerçek kayıt bulunamadı, kodla yatak" yaz. Bekleme döngüsü kurma.
3. Hava yatağı ve soyut efekt (yağmur, rüzgâr, oda uğultusu, tok, pop, vın) → kodla, `sound.py make`. Kodla üretilen sesin kaynağını `ses/aciklama.json`'a "kodla üretildi" diye yaz; lisans kaydı gerekmez.
4. Düzey ölçümle verilir: § Katmanlar'daki `ses_pay.py` adımı.
5. Bitince `python ~/.claude/tools/ses_dinle.py ses --baslik "<film> sesleri"`: kullanıcı tek sayfada dinler ve işaretler. Sayfanın yolunu dönüşte ver. CC0 dışı ses alırsan atıf satırını `YAYIN.md`'ye koy.

İsteğe bağlı: bir **imza ses** seç; filmde iki üç kez döner, finalde değişmiş hâliyle gelir (aynı kapı gıcırtısı, sonda yumuşak). Görüntüde karşılığı olmalı.

## Kurallar
- Nefes, iç çekme, soluk sesi yok; konuşma ve şarkı sözü yok.
- Yalnız görüntüde olan olaya ses yaz.
- Sesi duyamazsın: süre ve düzey ölç, "kulakla doğrulanmadı" de, dinlenecek yerleri saniyesiyle listele.
- Plan yazmadan önce `references/ses-zanaati.md`'yi oku (hizalama, katman sayısı, dB farkları, döngü). Çelişkide bu dosya geçerli.

## Katmanlar
Ambiyans yatağı · foley tek atım · doruk vurgusu. Müzik isteğe bağlı.
**Yatak duyulur biçimde başa sarmaz.** 20 sn'den kısa tek kaydı filme döndürme: ilk altı filmin altısında gece sesi 9 sn'de bir başa dönüyordu, Gemini "bozuk plak" dedi, kimse ölçmemişti (24.12.2026). Kısa kayıttan uzun yatak: `python ~/.claude/tools/yatak_yap.py ses/yatak.wav <film sn> kayit1.mp3 [kayit2.mp3]` (aynı kayıtta benzerlik 0,68'den 0,10'a indi, 0 kredi). Rüzgâr ve yağmurda `sound.py make ambience … --set seconds=<film sn>` baştan uzun üretir. Kapı: `gizli_kusur.py` "donen ses".

**Düzey ezberle değil ölçümle verilir.** Dosyalar çok farklı düzeyde gelir: kodla üretilen rüzgâr yatağı kısılmadan konunca gerçek beton adımlarının payı −3,0 ile +1,5 dB çıktı (adımlar ortamda kayboluyor); yatak 0,26 ile çarpılınca en düşük pay 8,7 dB oldu (2026-12-23 ölçümü). Kural bu hatta iki kez ölçüldü (`kukla-film-kalitesi` § Ses; 8a filmlerinde `_ortak/pay.py` 9 dB ile): **her olay sesi, çaldığı andaki ortamdan en az 8 dB yüksek olur.** Olay sesi ortamdan yüksek değilse son karışımın tek kazancı ortamı da onun kadar yükseltir ("fırtına gibi rüzgâr", "kaybolan tıkırtı").
```bash
python ~/.claude/tools/ses_pay.py ses_taslak.json --karisim ses/karisim_taslak.wav     # ya da timeline.json
```
- `ses_taslak.json` proje kökünde durur ve `timeline.json`'un `audio` listesiyle aynı biçimdedir: `{"audio": [{"file": "ses/yatak.wav", "start": 0, "duration": 28, "volume": 0.26, "track": "ambiyans", "fade_in": 1.5, "fade_out": 3}, {"file": "ses/adim1.wav", "start": 3.4, "volume": 1.0, "track": "efekt", "olay": true}]}`. Kurgucu listeyi olduğu gibi alır. **Olay sesi `"olay": true` taşıyan sestir** (görünen bir ana bağlı temas sesi; hizayı `zincir_denetim.py`, düzeyi `ses_pay.py` bu alana göre ölçer); `track` yalnız iz adıdır, olay olmayan her ses ortam sayılır. Yatak dosyası filmden kısaysa `"dongu": true` yaz: ses `duration`'a (yoksa filmin sonuna) kadar başa sarar; yazmazsan dosya bittiği yerde biter ve araç uyarır. Kaynak dosyanın ortasından başlatmak için `trim_start` (saniye). Yatağın giriş ve çıkış yumuşatması `fade_in` / `fade_out` (saniye) ile yazılır; taslak karışım da uygular. Örnekteki 0.26 bir ölçüm sonucudur, başlangıç değeri değil: kendi dosyalarınla ölç.
- "KAYBOLUR" varsa çıkış kodu 1'dir. Araç her kaybolan olay için gereken yükseltmeyi ve **o anda en baskın ortam kaynağını** yazar; düzeltme ona göre seçilir ve yeniden ölçülür: baskın kaynak yataksa yatağı indir ya da olayı yükselt (en çok +6 dB; fazlası kayıt gürültüsünü de yükseltir). Baskın kaynak klibin kendi sesi ya da o anda çalan başka bir efektse önce bak: klipte o ses zaten varsa eklenen sesi kaldır ya da `"pay_yok": true` yaz, yoksa o izi o anda indir. Bilerek kısık bırakılan olay (uzaktan gelen ses, gölge uğultusu) `"pay_yok": true` ile işaretlenir, nedeni plana yazılır; araç onu ölçer ama saymaz. Ölçü: olayın ilk 1,5 saniyesindeki en yüksek 80 ms, ortam o anın yarım saniye öncesi ve sonrası. "ortam geride" yalnız bilgidir: yatak o anda çok kısık kalmış olabilir (`kukla-film-kalitesi`: efektlerin 15 dB altındaki yatak duyulmadı).
- `volume` çarpandır: d dB için `10^(d/20)` (−6 dB → 0,50; −12 dB → 0,25; −20 dB → 0,10). Eski başlangıç değerleri (ambiyans 0.4–0.6, foley 0.8–1.0, vurgu 0.6–0.8) yalnız dosyalar aynı düzeydeyken anlamlıdır.
- `--karisim` sesleri filmdeki sırasıyla tek dosyada verir; `ses/` altına yaz ki dinleme sayfasına girsin. Kurgunun yerini tutmaz.
- Tekrarlanan seste (adım, kanat, tıkırtı) her vuruşa sıradaki kayıt ve ±2-3 dB sapma; aynı dosya yinelenecekse perdesi ±%3-8 oynatılır (`kukla-film-kalitesi` § Ses).
- Yürüyüşte ayağı görünen her basışa ses konur (kukla filminde basış kareleri `adim_bul.py`'den); ayak kadraj dışındaysa ya da karakter uzaktaysa 2-3 çapa adım yeter (`ses-zanaati.md` § 2). Bu madde iki kuralın birleşimidir; kulakla onaylanmadı.

## Ölçüm
`python ~/.claude/tools/klip_denetim.py ses ses/*.wav --ham` (uzantıyı klasördekine göre yaz; mp3 de olur) → −45 LUFS altı ya da kırpılmış (tepe ≥ −0,1 dB) dosya elenir. 0,5 sn'den kısa ses (tek adım) sessizlikle 1 sn'ye tamamlanarak ölçülür; bu yüzden onun LUFS değeri uzun seslerle karşılaştırılmaz, karşılaştırmayı `ses_pay.py` yapar. `bas_sessizlik` hizada düşülür; tek atımda `olay` 2+ ise tek olayı kes; `kuyruk` kesikse sona 0,15 sn'lik fade ver (`ffmpeg -v error -y -i girdi.wav -af "areverse,afade=t=in:d=0.15,areverse" -c:a pcm_s24le cikti.wav`; denendi: 0,03 sn yetmedi, 0,15 sn uyarıyı kaldırdı); 0,1-0,2 sn'lik adım kayıtlarında bu uyarı beklenir, fade verme. "BAK: tam tepede" kırpılma değildir: kayıt tam düzeye getirilmiştir; aracın yazdığı kadar kıs (`-af volume=-1.0dB`) ve yeniden ölç. Elenen dosyayı `ses/elenen/` altına taşı (dinleme sayfası alt klasörleri almaz). Film ölçümünde `sessiz_delik` çıkarsa altına kısık yatak koy.

## Teslim (`ses/ses_plani.md`)
Her ses için: çekim · katman · kaynak ve lisans · bitmiş klipte olayın saniyesi · hiza noktası · baş sessizliği · düzey · fade. Yanında `ses_taslak.json` ve `ses_pay.py` çıktısının özet satırı.

## ElevenLabs (yalnız üyelik yenilenirse)
```
python ~/.claude/tools/elevenlabs_konusma.py efekt --json ses/ses_listesi.json --kuru
python ~/.claude/tools/elevenlabs_konusma.py efekt --json ses/ses_listesi.json --tavan <kredi>
```
Liste öğesi: `{"name","text","duration","loop","influence"}` (ambiyans 0.3–0.4, foley 0.5–0.7). Gerçek bedel ≈13 kredi/sn, araç 40/sn ile hesaplar: tavanı ona göre ver. Anahtar projenin `.env`'indedir; açma, okuma, yazdırma.
