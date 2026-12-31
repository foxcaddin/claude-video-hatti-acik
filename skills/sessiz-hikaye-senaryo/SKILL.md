---
name: sessiz-hikaye-senaryo
description: Konuşmasız (wordless), duygusal, içi ısıtan 30-90 saniyelik kısa hikaye/senaryo yazarken KULLAN. Süreye göre çekim sayısı, hikaye omurgası, neden-sonuç zinciri, çekim listesi ve durum defteri (cekimler.json) biçimi.
---

# Konuşmasız Kısa Hikaye Senaryosu

## Önce tekrar denetimi
62 filmin incelemesi (2026-12-22): 58 hikayenin 15'i öncekinin aynısıydı, 34'ü "yan yana oturur / uyur" ile bitiyordu. Fikir yazmadan önce:
```
python ~/.claude/tools/hikaye_defteri.py bos                 az kullanılan sorun, çözüm ve finaller
python ~/.claude/tools/hikaye_defteri.py denetle --ad … --cift … --sorun … --cozum … --yon … --nesne "…" --final … --surpriz "…" --oz "tek cümlelik öz" --mekan "…, …" --acilis "köpek yatıyor, kedi simit çalıyor"
```
Etiketleri ada bakarak değil öz cümlesinden çıkar. `denetle` en yakın üç filmin özünü de yazar: etiket tutmasa bile olay aynıysa fikri değiştir.
`--yon`: `kucuk-buyuge`, `buyuk-kucuge`, `karsilikli`, `kendi`, `toplu`. KALDI çıkan fikir kullanıcıya sunulmaz. GECTI tek başına yetmez (yalnız senin seçtiğin etiketlere bakar): `liste` çıktısında en çok benzeyen filmi ve farkını bir cümleyle yaz. Film bitince aynı seçeneklerle `ekle --kimlik 8a/1 --film film.mp4 --soru "…?"`: açılışı, ilk karesi ve sorduğu soru sonraki filmin denetimine girer. Karakter ve dünya sabit kalabilir; sorun, çözüm ve final değişir.

## İzlenme omurgası
1. **Kanca (0–2 sn):** ilk kare olayın içinden başlar; tehlike, komiklik ya da merak uyandıran nesne büyük görünür. "Sakin geniş planda otururlar" açılışı yok. Kahramanın derdi 2. saniyede görünür (ilk altı filmde yabancılar ortalama 10. saniyede anladı, kısaltılmış denemede 4. saniyede; kapı 4. saniyeden sonrasına KALDI der. Bu anlaşılma şartıdır, izlenme sözü değildir: tutan filmler sıradanlardan daha erken anlaşılır çıkmadı, 9'a 11). Sınama: ilk kareyi tek başına gören biri "ne olacak?" der mi? Aynı ikili aynı işle üst üste açılmaz (dokuz Sarman & Karabaş filminin sekizi yatan köpekle başlıyordu): `hikaye_defteri.py acilislar --cift … --cikti x.jpg` ile öncekileri gör, `--acilis` yaz.
2. **Bedel:** kahraman bir şeyi göze alır ya da kaybeder. "Yastığı biraz uzakta" bedel değildir.
3. **İki deneme:** ilk deneme görünür biçimde, mümkünse komik biçimde başarısız olur; ikincisi farklı bir yoldur.
4. **Sürpriz (%60–80):** seyircinin beklemediği ama geriye bakınca anladığı dönüş (hırsız sanılan kedi aç yavruyu doyuruyormuş). Tek cümleyle yazılamıyorsa hikaye hazır değildir. Sınama: bunu gören biri videoyu bir arkadaşına gönderir mi, neden? 22 çift filmde tutanı en iyi bu soru ayırdı (16'ya 5, küçük örnek).
5. **Espri:** en az bir küçük gülünç an.
6. **Final:** son 5 filmden farklı türde. Son kare ilk karenin kadrajına yakın biterse Shorts döngüsü kapanır; siyaha uzun kararma yok.
7. **Açık soru:** duygu tamamlandıktan sonra son 2–3 sn tek bir yeni şey görünür ve tek soru bırakır; o şey filmde daha önce görünmüş bir şeyin devamıdır, değilse yabancı "ilgisiz" der (altı filmin altısında oldu, 24.12.2026). Öyle bir şey yoksa film duygunun en yüksek anında biter, `kapi` alanına `yok: nedeni` yazılır (`kisa-animasyon-uretimi` § Devam kapısı). `cekimler.json`'a `kapi` yazılır; yazılmazsa `zincir_denetim.py` hata verir.
8. **İlgi:** `cekimler.json`'da her çekime `an` yaz: `carpma | tepki | yeni | ugras | yol | manzara | bekleme | yakinlik`. 32 sözsüz filmin YouTube "en çok tekrar izlenen" eğrisinde öne çıkan anların %56'sı çarpma, yüz tepkisi ya da yeni bir şeydi, atlanan anların %25'i; atlananların %35'i bir işle uzun uğraşmaydı (2026-12-24). `zincir_denetim.py` şunlarda uyarır: ilk 3 sn'de bunlardan biri yoksa, 8,4 sn'den uzun ara varsa, uğraş 4 sn'yi geçerse (4 sn başlangıç değeri, ölçülmedi). Son sürprizden önce uzun uyku ya da manzara koyma: izleyici film bitti sanır. **İlk saniye:** aynı türde bir ayda 10,3 milyon izlenen kanalda çok izlenen 5 filmin 4'ü ilk saniyede bir olayla başlıyor (el uzanıp yavruyu alıyor, kedi koşuyor), ortadaki 5 filmin hepsi duran kediyle; 10 filmin 10'unda ilk saniyede derdi söyleyen tek kısa cümle yazılı, son kare soru bırakabiliyor ("2. bölüm: onu bulacak mı?"). Beşe beş küçük örnek, ipucu say: `D:\calisma\Varyasyonlar\Tumu_analiz\ogrenme_2026-12-24\ornek_kanal\comma.md`.

## Fikir sınavı (senaryodan önce)
Yeni film fikri önce tek cümleyle puanlatılır: `references/fikir-sinavi.md`. 7'nin altındaki senaryoya geçmez. Film bitince son vuruş aynı dosyadaki kurallara göre denetlenir. Puan gerçek izlenmeyi göstermez (ilişki 0,20); yalnız zayıf fikri erken eler.

## Hikaye
- En çok 2 ana karakter (`davetsiz-misafir` ve `takim-isi` için üçüncü, sade biri olabilir), tek basit fiziksel istek, tek engel, bir dönüş. İstek ilk 2 saniyede görünür bir nesne ya da hedefle gösterilir.
- Hikayenin motoru görünür bir fiziksel sorundur; sıcaklık, anlam gibi görünmez şeyler olamaz.
- Bir nesne hikayeyi taşır, finalde anlamı değişir. Doruk küçük bir jesttir ama büyük beden hareketiyle okunur.
- Son çekim açılışın değişmiş yeni durumudur; "yalnız → birlikte" tek seçenek değildir (roller ters döner, eşya yeni işe yarar, oyun sürer). Yalnız bakış, ışık ya da duygu değişiyorsa film bitmemiştir.
- Nefes, iç çekme motifi yok. Yapay zekaya zor olanlardan kaçın: parmak işi, hızlı aksiyon, kalabalık, yazı, su/ateş.
- Fikir ararken `references/masal-kaliplari.md` (yedi kalıp, yaşa göre sınırlar); üç fikri farklı kalıplardan kur.
- `denetle` KALDI derse ya da üç fikir aynı kalıba düşerse tohum çek: `python "D:/calisma/skill_kutuphanesi/antialgorithm/scripts/seed.py" idea --no-log`. Yalnız `verb`, `constraint`, `pressure`, `anchor` satırlarını al (yer ve bölge serinin kendi dünyasıdır); tohum fikrin yerine geçmez, başlangıç noktasını değiştirir. Hikâyeyi iyileştirdiği ölçülmedi (2026-12-23); tutan ya da tutmayan denemeyi buraya yaz.

## Çekim sayısı
30 sn: 6–8 · 45 sn: 9–12 · 60 sn: 12–16 **görünen kadraj**. `S01…` izleyicinin gördüğü kadrajdır (1,5–8 sn); `K1…` üretilen kliptir (en çok 8 sn). Bir klipten geniş + yakın iki kadraj kesilir, yani 5–6 klip 12 kadraja yeter.
- Yakın plan 720p klipten en çok 2 kat kesilir (6a/5'te denendi, net). Karede üçte birden küçük duran karakterin yüzü için kesme değil, ayrı yakın kare iste.
- Aynı kadraj en çok 8 sn (hedef 3–5). Yan yana iki kadraj ya ölçek (geniş / yakın) ya yer değiştirir.
- Çekim listesinde her satıra kadraj yaz: `G` geniş, `O` orta, `Y` yakın, `D` nesne ayrıntısı. Duygu ve karar anları `Y`, nesne anları `D`.

## Neden-sonuç
Önce tek paragraf yaz: *Bir zamanlar… Her gün… Bir gün… Bu yüzden… Bu yüzden… Ta ki… O günden beri…* Bir "bu yüzden" boşsa hikayeyi değiştir.
1. Tetikten sonraki her vuruş öncekine "bu yüzden" ya da "ama" ile bağlanır.
2. Yer, durum ya da sahip değişimi ekranda gösterilir: yapan → eylem → sonuç. Taşıma ve zaman geçişi için köprü çekimi planla.
3. Olay, bakış ve tepki ayrı çekimlerdir.
4. Her vuruşta sor: "neden başka şeyi yapmıyor?" Yanıtı görüntüyle kapat.
5. Çözümü kahramanın önceden gösterilmiş eylemi ya da nesnesi sağlar, tesadüf değil. Verilen ile geri gelen aynı türden ve aynı kadrajda okunur.
6. Korkutucu anı hemen yumuşat. Taşıyıcı eylemi sese bırakma.
7. Mekan planı yaz, her çekimin `mekan` alanını doldur: yer daha önce bir filmde geçtiyse `zincir_denetim.py` o filmin görselini gösterir; yeni görsel ona bakılarak istenir. Kamera eylem çizgisinin tek tarafında kalır, her çekimde ekran yönü belli.
8. Karanlıkta fener/mum gibi ışık kaynağını eyleme sokma.

## Çıktılar
**`01_fikirler.md`** (istenirse): başlık · tek cümlelik öz · ilk kare · bedel · başarısız ilk deneme · sürpriz · final türü · defter etiketleri ve sonucu · en çok benzeyen film ve farkı · üretim riski.

**`03_bible.md`**: karakterlerin değişmez görsel tanımı, sayıyla boy oranları, hikaye nesnesi, mekan planı (sol/sağ).

**`02_senaryo.md`**: en üstte tek cümlelik öz ve klip tablosu (`Klip | İlk kare | Son kare | Kesilecek kadrajlar ve saniyeleri`), sonra her kadraj:
```
### S03 · 3 sn · Y · K2
Görüntü: [kamera] [kim] [tek eylem] [nerede] [ışık] [ekran yönü]
Duygu: ...
Sesler: ambiyans: ... | efekt: ...
İzleyici ne görür / ne anlar: ...
```

**`cekimler.json`**: biçim `python ~/.claude/tools/zincir_denetim.py ornek`; dolu örnek `kisa-animasyon-uretimi/references/ornek_cekimler.json`. Boy oranları `varliklar` içinde sayıyla; aynı durum hep aynı sözle; cam/kapı tarafı `taraf`; hikayeyi taşıyan çekim `"tasiyici": true`, sürpriz `"surpriz": true`. Her kayıtta `"kadraj": "G|O|Y|D"` ve `"klip": "K1"` yaz; betik kancayı, kadraj sayısını, klip sınırını ve sürprizin yerini bunlardan denetler.

0 hata olmadan teslim etme:
```
python ~/.claude/tools/zincir_denetim.py senaryo cekimler.json --html zincir.html
```
Betiğin göremediği: 6 yaşındaki çocuk her çekimde ne olduğunu ve nedenini yalnız görüntüden anlıyor mu?
