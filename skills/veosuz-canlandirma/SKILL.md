---
name: veosuz-canlandirma
description: Veo klibi istemeden ÖNCE KULLAN - çekim listesi hazırlarken, bir kareyi ya da görseli hareket ettirirken, kuklaya rol yaptırırken, klibi yavaşlatırken. Her çekime kredisiz yol seçtiren tablo ve yerel araçların (derinlik_kamera, kare_kukla, hareket, ara_kare) denenmiş ölçüleri. "Veo'suz", "kredisiz", "görseli canlandır", "klip sayısını azalt", "kukla robot gibi duruyor", "masal kitabı ya da kesme kâğıt tarzı" denince de.
---

# Veo'dan önce

Veo 3.1 Lite son çaredir (8 sn'lik klip 10 Flow kredisi). Çekim listesi bitince her çekime `yol` yaz. `veo` dediğin klibin nedenini filmin başındaki `veo_neden` alanına tek cümleyle koy: `{"K2": "iki karakter sarılıyor"}`. `zincir_denetim.py senaryo`, yolu ya da nedeni yazılmayan klibi uyarır. Bütün film kuklaysa en üste bir kez `"yol": "kukla"` yeter.

## Önce film kararı
Aynı iki üç karakter film boyunca sahnedeyse ve görünüm 2B çizim olabiliyorsa bütün film `kukla`: 0 klip, kullanıcının sevdiği yöntem. 3B görünümlü seride (7a, 8a gibi) hikâyeyi taşıyan kilit anlar (alma, verme, düşme, tepki, final) `veo`; kalan çekimlerde tabloya bak (kullanıcı kararı, 2026-12-25).

## Hangi yol (ilk uyan satır)
| Çekimde ne oluyor | `yol` | Nasıl |
|---|---|---|
| Aynı anın geniş karesi ya da klibi zaten var, yakını lazım | `kadraj` | `yeniden_kadraj.py` |
| Kimse eylem yapmıyor: mekân, bakışma, bekleyiş, son kare | `kamera` | `derinlik_kamera.py` |
| Bir şey hoplar, kayar, düşer, devrilir; baş eğilir, göz kapanır; yaprak, kar, ışık; vakit geçer | `kare-kukla` | aynı kameradan ilk + son kare, `kare_kukla.py bak` |
| El alır, verir, koyar, giydirir, kapı açar | `kare-kukla` | iki çekim: önce ve sonra. Kesme tam temas anında, temas sesi kesmenin üstünde |
| Çok hızlı koşu, çarpma, hapşırma | `kare-kukla` | 1 saniyeden kısa tut; toz ya da yaprak bulutu geçişi örter |
| Klip iyi ama karakter yanlış yere bakıyor; duvara yeni bir gölge düşecek | `kare-kukla` | göz bebeği alınır, göz akı doldurulur, bebek yeni yerine konur (`goz_kaydir`); gölgenin koyuluğu ve kenar yumuşaklığı klipteki gerçek gölgeden ölçülür, uca doğru bulanır: `Varyasyonlar\8a\_fikir_denemeleri\film1_golge3\deneme.py` |
| Kamera 3B mekânda gerçekten dolaşır; yağmur, sis, ıslak yol | `blender` | `blender-kitapligi` skill'i |
| Sarılma, uzun yürüyüş, kumaş, akan su, gövdenin döndüğü ya da uzadığı eylem | `veo` | `flow-veo-istem` |

Senaryo yola uydurulabilir: "uzun uzun yürür" yerine "kapıda belirir", "sarılır" yerine "başını omzuna koyar". Ama hareketi azaltma: "riskli eylem yazma" yasağı bir ara filmleri kıpırdamaz yapmıştı. Hikâyeyi taşıyan an zayıflıyorsa Veo kullan. Tek kareyi buruşturup kaydıran plan klip sayılmaz: filmin en çok beşte biri olsun, hiçbiri 1,2 saniyeyi geçmesin (8a'da dörtte üçü böyleydi, kullanıcı "hiç beğenmedim" dedi; 2026-12-22).

## Araçlar (`~/.claude/tools`, 0 kredi)
**`derinlik_kamera.py`** Tek kareden derinlikli kamera: ön plan arka plandan ayrı kayar, karakter değişmez.
```bash
python ~/.claude/tools/derinlik_kamera.py kare.png cikti.mp4 --hareket yaklas --sn 3 --guc 0.8
#  --hareket yaklas|uzaklas|sag|sol|yukari|asagi|yay   --olcek 1.5 --odak 0.5,0.4 (yakın plan)   --parca toz|kar|ates
```
2 sn'lik klip 15-30 sn sürer. 7a'nın dört karesinde denendi: üçü temiz, birinde üç ayaklı sehpanın bacakları arasındaki taşlar hafif kırıldı. Yanına yazdığı `_serit.jpg`'ye bakmadan kurguya koyma. Arka arkaya ikiden fazla kullanma, slayt gösterisi gibi durur.

**`kare_kukla.py`** İki kareden klip. `bak` değişen alanı ölçer: %6'ya kadar kodla yapılır, %6-12 denenir, üstü bölünür ya da Veo. 6 sn'lik klip yaklaşık 1 dakika. Şablon: `kare_kukla.py ornek`. Veo ile yan yana kanıt: `D:\calisma\Varyasyonlar\Tumu_analiz\Veosuz_deneme\VEO_ve_KOD_yan_yana.mp4`.

**`hareket.py`** Kuklanın oyunculuğu; yalnız sayı üretir, her motorla çalışır. İşlevler dosyanın başında örnekli.

**`yuruyus.py`** İki ayaklı kuklanın yandan yürüyüşü ve hafif koşusu; yalnız sayı üretir (kalça, diz, bilek, ayak eğimi). Basan ayak yerde kaymaz, kalça yüksekliği bacaktan çözülür. Bacağı uyluk, baldır ve ayak diye ayrı parçalı kukla ister. `python ~/.claude/tools/yuruyus.py kontak.png` kendi sınamasını çalıştırır. 2026-12-22'de yalnız çubuk adamla sınandı, gerçek kuklada denenmedi: ilk kullanımda 1 sn'lik deneme ve kontak sayfası; tutmazsa çekim `veo` kalır.

**`ara_kare.py`** `video girdi.mp4 cikti.mp4 --kat 2` klibi yumuşak yavaşlatır (2 sn'lik 720p klip 30 sn sürdü; en hızlı anda birkaç kare bulanık çıkar: kaç tane olduğunu ve ilkinin yerini yazar, oraya bak). `kareler` Blender'ın yarım çizdiği diziyi tamamlar.

## Katmanlı kukla (kullanıcının sevdiği yöntem)
Gemini yalnız görsel üretir; görsel kesilip kuklaya giydirilir. Parçalar ayrı görsel olarak istenmez: kod tek görselin üstünde maskeyle katmanlara ayırır (`kukla.py`), bu yüzden oynatılacak pozda bacaklar ve kuyruk ayrık durur. Bir karakterin birden çok pozu gerekiyorsa pozlar tek görselde istenir ve `sayfa_bol.py` ile ayrılır (`flow-veo-istem` § Tutarlılık 8): ayrı üretilen pozlarda karakter başka çizime dönüşüyor. Sıfırdan motor yazma: `D:\calisma\Varyasyonlar\Adana cizgi filmleri\adana-kedi-kopek-N\` içinde filmi bitmiş en büyük N'nin `DEVIR.md`'sini oku, kodunu kopyala (23 Aralık'ta N = 7; `kukla-film-kalitesi` de aynı klasörü gösterir).

Kukla robot gibi duruyorsa neden ve çare:
| Görünen | Çare (`hareket.py`) |
|---|---|
| Her poza varıp duruyor | `akis`: pozlardan durmadan geçer |
| Beklerken donuyor | `bosta` + `nefes`, her kanala ayrı tohum; genlik küçük (baş 0,006-0,015 rad) |
| Göz ile baş birlikte dönüyor | `bakis`: önce göz atlar, baş 0,12 sn sonra gelir |
| Kulak, el, kuyruk, atkı gövdeyle aynı anda | `takip`, `kuyruk`: geç gelir, uca doğru büyür |
| Gövde eğilince baş da yatıyor | `karsi`: baş 0,11 sn sonra kendini doğrultur |
| Hiç kırpmıyor ya da eşit aralıkla kırpıyor | `kirpmalar` + `kirp`: 0,11 sn kapanır, 0,19 sn açılır, baş dönerken de kırpar |
| Zıplayınca ağırlığı yok | `zipla`, `inis`, `ez`: ezilir, hacim korunur |

Tam çizimden önce `print(denetle(poz, t0, t1))`: donuk kare %0, robot durak 0 olmalı. Karabaş kuklasında eski düzen 3 durak verdi, yenisi 0. Ayrıntılı yöntem ve ölçü tablosu: `D:\calisma\skill_kutuphanesi\rossark-motion\MOTION.md`.

Sıra ve süre ölçüleri (hazırlık, duruş, sarkan parçalar, yürüyüş pozları), poz sayfasından kare çıkarma, kukla kurma ve denetim listesi, kamera kararı, çok parçalı sahnede kimin önce oynayacağı (§ 7): `references/kukla-oyunculugu.md` (2026-12-22 ve 12-23; kuklalarımızda henüz denenmedi).

## Başka çizim tarzı
Masal kitabı, kesme kâğıt, guaş gibi 32 tarzda kodla resim ve film: `references/cizim-tarzlari.md`. Kullanıcı düz kodla çizilmiş kart kuklayı beğenmedi; bütün filmden önce tek kare göster.

Sanat akımı görünümü (izlenimci fırça, mürekkep, gölge oyunu), ince mürekkep çizgili figür, gerçek adım ve kumaş sesi (CC0), kredisiz ses üretimi, poz sayfası ayırma, durgun çıkan filmde hangi saniyelerin kıpırtısız olduğunu bulma: `cizgi-film-kitapligi` skill'i.
