# Kukla oyunculuğu: sıra, yürüyüş, kukla kurma, kamera

`hareket.py` tek tek hareketin biçimini verir (akış, bakış, kırpma, iniş). Bu dosya "ne zaman, hangi sırayla, ne kadar süreyle" sorusunun ölçülerini verir. Süreler saniyedir; 30 kare/sn'de 0,1 sn = 3 kare.

**Durum (2026-12-22):** ölçüler aşağıdaki depoların verdiği başlangıç değerleridir, çoğu Blender ve elle çizim derslerinden derlenmiş. Bizim kuklalarda henüz denenmedi; yalnız yürüyüş çözücüsü sayıyla sınandı. Bir filmde tutan ya da tutmayan ölçünün yanına tarihiyle not düş. `hareket.py` ile çelişirse `hareket.py` geçerli (o Karabaş kuklasında denendi).

## 1. Bir eylemin sırası
| An | Ölçü |
|---|---|
| Hazırlık: ters yöne küçük hareket | eylemden 0,1-0,2 sn önce; küçük jestte 0,06-0,12 sn |
| Düşme, çarpma, başaramama | önce 0,2-0,5 sn hazırlık ya da tepki; sakinlikten doğrudan kazaya geçilmez |
| Dönme, bir şeyi fark etme | baş gövdeden 0,13-0,2 sn önce döner (göz baştan da önce: `bakis`) |
| 45 dereceden büyük dönüş | yaklaşık 0,35 sn'lik dönme anı ister |
| Durma | parçalar aynı karede durmaz: baş, gövde, kollar 0,1-0,2 sn arayla yerleşir. Yürüyüş biterken baş yaklaşık 0,13 sn erken varır, bir el kalçadan birkaç kare sonra |
| Saç, kuyruk, kulak, atkı | 0,03-0,1 sn geç gelir; duruştan sonra yaklaşık 0,1 sn taşar, geri döner. Kuyruk hız kesip yön değiştirince ters poza geçer |
| Temas karesi (yere basma, çarpma) | ezilme 2 kare tutulur |
| Düşüş | çıkıştan 1 kare kısa sürer |
| Oturan ya da diz çökmüş karakter | doğrudan yürümez: önce yaklaşık 0,3 sn'lik kalkış |
| Jest (selam, el sallama) | yürürken yapılmaz: 0,4 sn'de durur, jest, sonra yürür. Örnek süreler: eğilerek selam 2,6 sn, şapka çıkarma 1,6 sn, kedinin uyanıp gerinmesi 8 sn |

Her vuruşu şu sırayla planla: amaç ve duygu değişimi → ana poz ve siluet → hazırlık → eylem ve temas → yerleşme ve bekleme → bakış ve elin niyeti. Uzuvları düzeltmeden önce hareket çizgisine ve silüete bak. Organik eklem yay çizer; düz çizgi makine gibi durur.

## 1b. Hareketin boyu: iyi filmler ve biz (2026-12-24, kare kare ölçüldü)
Sekiz iyi çizgi film (Blender açık filmleri) ve bizim ilk altı film. Hız: saniyede kare boyunun yüzdesi.

| Ölçü | İyi filmler, ortanca (en az-en çok) | İlk altı |
|---|---|---|
| Hızlı anların payı | %23,5 (10-35) | %7 |
| En hızlı %5'in hızı | 174 (113-353) | 86 |
| İçinde hızlı an olmayan 3 sn'lik dilim | %8 (0-54) | %40 |
| Karede hareket eden yer | %19 (12-64) | %8 |
| Hızlanma ve yavaşlama süresi | 0,17 / 0,19 sn | 0,17 / 0,18 sn |

- Süremiz doğru, hareketin **boyu küçük**. Vurguyu uzatma, büyüt: 4-5 kare geri çekil, 3-4 karede git, biraz aş, **tut** (`hareket.firla`).
- Kabaca her 3 saniyede bir hızlı an olsun. Her şey hızlı olmaz: vurgudan sonra poz tutulur, yalnız göz, kulak, kuyruk oynar.
- **Bakan oyuncu donmaz:** olaydan 6-8 kare sonra göz, sonra baş döner. İlk altıda en sık kusur buydu; Kırmızı Balon'da yavru uçarken köpekle kedi başını kaldırmıyordu (kareden doğrulandı).
- Oyuncuyu yakına al. Ölçü %12'nin altındaysa kadrajı daralt.
- Hızlı karede ara örnek 11 olsun; 3 örnekte bulanıklık üç kopya gibi görünür.
- Denetim: `python ~/.claude/tools/hareket_olc.py film.mp4` (teslim kapısında da var). Örnek: `D:/calisma/Varyasyonlar/Tumu_analiz/ogrenme_2026-12-24/deneme/acilis.py`; aynı olay 8,9 yerine 3,3 sn'de, en hızlı anlar 49'dan 174'e çıktı. Kullanıcının beğenisi bekleniyor.

## 2. Bekleyiş
- Bekleme döngüsü 1,6-3,2 sn. Göğüs, baş, kollar birbirinden 0,07-0,1 sn kaydırılır, yoksa tek nabız gibi atar. Arada ağırlık değiştirme.
- Aralıkları rastgele yap, biçimleri değil: kuyruk ucu birkaç saniyede bir oynar, kulak seğirir, kuş 1-4 sn arayla hoplar, döner, tüyünü düzeltir. Rastgelelik tohumlu olsun (aynı kare her çizimde aynı çıksın).
- Belirgin bir pozda beklemek, durmadan kıpırdamaktan iyi okunur: pozu tut, yalnız nefes ve kırpma sürsün.

## 3. Yürüyüş
İki ayak: `python ~/.claude/tools/yuruyus.py` (kullanımı dosyanın başında). Dört ayak: kukla motorundaki `gait` (basma evresinde pati sabit hızla geri gider).

- Gövde tam `y.hiz` ile ilerler. Başka hızda ayak kayar. Uzun yolda döngü yerinde kurulur, karakter yol boyunca taşınır.
- Elle poz verirken sıra: temas, iniş, geçiş, yükseliş. Rahat yürüyüşte bir adım 0,67 sn: temas 0, iniş 0,17, geçiş 0,33, yükseliş 0,5. Yetişkin doğal hızda saniyede 2 adım atar; çocuk koşarken saniyede 4 adım, gövde öne eğik.
- Kalça öndeki ayağa doğru döner, omuz ters yöne. Baş ve eller 0,07-0,1 sn gecikir. Kollar bacaklara ters sallanır. Gövde kalçanın iniş çıkışına biner, 1-2 derece öne eğilir.
- Yavaşlama: adım adım kısalır, gövde yavaşlar. Duruş geçiş pozunda olur.
- Döngünün son karesi ilk kareden bir önceki karedir; aynı poz iki kez gösterilmez.
- Tekdüzeliği boz: yolda bir engel, bir bakış, bir duraksama.
- Uzun etek, şalvar, palto: bacak yine çözülür, giysi ondan çizilir. Ön kenar belden öndeki dizin üstünden ön bileğin biraz ötesine iner; etek ucu ön bilekten arka bileğe gider (bacaklar açılınca A biçimi alır).

Yürüyüş denetimi: basan ayak yerde sabit · gövdenin yolu adım boyuna eşit · diz hep aynı yöne bükülür · uzuv boyu sıçramaz · gövde ve kalça ağırlığı taşır · döngü başında çift kare takılması yok · sarkan parçalar döngüde sıçramaz. İlk dördünü `yuruyus.py` kendi sınamasında sayıyla ölçer.

**Yürüyüş ve koşu için kuklasız yol: poz sayfası.** Gemini'de düz yeşil zemin (#00B140) üstünde 4 sütun 2 satır, sekiz pozluk tek görsel üret (karakter referans görseliyle). İstemde: önce kare sayısı, "aynı karakter", yalnız ana pozlar, her poz kendi hücresinin alt ortasında, hepsi aynı boyda. Sonra:
```bash
python "D:/calisma/skill_kutuphanesi/huashu-art-motion/scripts/key_split.py" poz_sayfasi.png --out kareler/yuru    # yuru_0.png ... saydam zeminli
```
Kareler ara kare üretmeden sırayla değişir: `kare = int(t * 9) % 8`. Karakter ayak ortasından sabitlenir, ters yöne giderken yatay çevrilir. Ayırma betiği yapay bir sayfada denendi (4 poz doğru ayrıldı, zemin saydam); gerçek Gemini sayfasında denenmedi. Ayrıntı: `huashu-art-motion\references\10-角色.md`, yöntem B ve C.

**Gri ya da düz zeminli poz sayfası (2026-12-23):** `python ~/.claude/tools/sayfa_bol.py bol sayfa.png <klasör> --ad <ad>`. Dört gerçek Gemini sayfasında denendi; pozları saydam keser, aynı satırdakileri eşit tuvale ve aynı taban çizgisine getirir. Ölçüler, uyarılar ve sınırlar: `cizgi-film-kitapligi` § Poz sayfası. Yürüyüş döngüsü sayfası henüz üretilip denenmedi.

## 4. Kukla kurma (görselden parça keserken)
- Parçayı hareket sorumluluğuna göre ayır: bağımsız dönen, arkada kalan, değişen, bir şeye tutunan yer ayrı parça olur. Az parça oyunu kısıtlar; çok parça dikiş ve katman sırası hatası üretir.
- Her uzuv parçasını göründüğünden uzun kes: eklem yerinde taşma payı olsun, bükülünce boşluk açılmasın.
- Dönme noktası eklemin üstünde; piksel yerini not et.
- Katman sırası: uzak bacak ve uzak kol gövdenin arkasında, kalça iki bacağın üstünde, gövde kalçanın üstünde, baş gövdenin üstünde, yakın kol en üstte. Leğen ayrı parça olursa gövde bükülebilir.
- Omurga, baş, kuyruk, saç: üstten alta dönerek (FK). Yere basan ayak, masaya dayanan el, tutulan eşya: uç noktadan çözülür (IK). Dizin ve dirseğin bükülme yönü sabitlenir; çözücü kendisi seçerse tam uzamada ters döner. El yay çizecekse FK kullan.
- Değişen parçalar (el, ağız, göz): çeşitler aynı boyda, tek şeritte; geçiş basamaklıdır, ara değer verilmez.
- Eşyanın tutunacağı yerleri (ağız, eller, ayaklar) karakterin yerine, boyuna ve dönüşüne bağlı işlev olarak ver; eşyayı oradan yerleştir. Sabit yazılmış koordinat karakter kıpırdayınca kayar. Bir eşyanın tek sahibi olur: ya ele bağlıdır ya kendi hareketi vardır.
- Karakteri sahnelerden önce tek başına çiz: senaryonun istediği bütün ifade ve pozlar tek sayfada. Hata orada tek kareye mal olur, filmin içinde her denemede yeniden çizime.

## 5. Kukla denetimi (çekimlere başlamadan bir kez)
Dinlenme pozuna gidiş dönüş · her eklemin iki ucu, tam uzama ve tam bükülme · el ve ayak temasları · bütün yüz ifadeleri tek sayfada · göz kırpma ve bakışın uçları · yürüyüş ve bekleme döngülerinin birleşim yeri · yandan ve önden görünüm · teslim kadrajı (9:16) ve aynı karenin iki kez aynı çıkması.

Kusur adları: **dikiş** (taşma payı ya da dönme noktası zemini gösteriyor) · **sıçrama** (tek karelik yer, parça ya da katman değişimi) · **kayma** (basılı nokta yerinde durmuyor) · **çökme** (hacim ya da siluet kayboluyor) · **ters dönme** (dirsek ya da diz öbür yana bükülüyor) · **sapma** (oran, yüz ya da eşya yeri onaylı halden uzaklaşıyor) · **katman hatası** (yanlış parça önde) · **döngü takılması** (baş ve son kare uyuşmuyor). Kare numarasını, nedeni ve düzeltmeyi yaz. Kusur kukladaysa çekim çekim yamama, kuklayı düzelt.

## 6. Kamera
Oynatmadan önce üç soru:
1. İzleyici şu an nereye bakmalı, bu kadrajda okunuyor mu? Okunuyorsa kamera durur. Görüntünün kendisi hareket ediyorsa (karakter oynuyor, bir şey dökülüyor) kamera yine durur; oynarsa sahneyi çalar.
2. Bu hareket geçiş mi, vurgu mu? Gözü bir yere götürmek, ilişkiyi göstermek, duyguyu hazırlamak geçiştir, yavaş yapılır. Açığa çıkma, ters köşe, espri vurgudur, yalnız o hızlı olur.
3. Bir önceki hareket neydi? Yaklaştıysan sıradaki uzaklaşma ya da kaydırma olsun. Aynı hareket üç kez üst üste gelince izleyici ritmi sayar.

| Hareket | Ne için | Süre |
|---|---|---|
| Durma | karakter oynuyor, izleyici bakıyor, esprinin ardındaki sessizlik | sınır yok |
| Yavaş yaklaşma | gözü bir ayrıntıya götürme, duyguyu bir adım ilerletme | 0,6-1,5 sn, yumuşak başlar ve biter; görülecek şey okunana kadar, çoğu kez %10-40 |
| Uzaklaşma | bütünü gösterme, "nerede" sorusu, bölüm ve film sonu | 0,8-2 sn; hızlı başlar, uzun kuyrukla yerleşir |
| Kaydırma | aynı mekânda bir şeyden ötekine, hareket edeni izleme | 0,5-0,9 sn |
| Hızlı yaklaşma | vurgu | 0,25-0,35 sn'de %18-32, sonra durur |
| Savurma | bakışın aniden dönmesi, komedi | 0,26-0,30 sn, hareket bulanıklığıyla |
| Kesmeyle yakına atlama | tepki yakın planı; hikâye ve komedide asıl yol | 0 kare |
| Yavaş süzülme | atmosfer, 5 sn'den uzun duygu planı | saniyede %1-4 |

- Hikâye ve komedide asıl yol durup kesmeyle yakına atlamaktır (`yeniden_kadraj.py`); yaklaşma seyrek kullanılır.
- Hızlı hareketler çekimlerin üçte birini geçmez. Üç çekim üst üste yaklaşılmaz. Dakikada 8'den çok yaklaşma varsa filme normal hızda bak.
- Her çekimde birkaç yüzde yavaş yaklaşmak slayt gösterisi gibi durur. Her kesmeden sonra yaklaşmayı baştan başlatma.
- Kötü örnek (kaynağın kendi ölçümü): 102 sn, 44 çekim, yaklaşık 48 yaklaşma, hepsi içeri doğru, her biri 0,28 sn. İzleyen "çok fazla, çok hızlı, akıcı değil" dedi.
- Yatay görsel dikey kadraja bütün konmaz, ortada şerit kalır: o an anlatılan parçayı dikey kes.
- Kameranın akıcılığı tek kareden anlaşılmaz. Bunu ölçemediysen teslimde söyle.

## 7. Çok parçalı sahnede sıra (2026-12-23; kuklalarımızda denenmedi)
- **Her anda tek baş oyuncu.** En büyük ya da ilk hareket onundur; öbürleri daha az, daha yavaş, daha küçük oynar. Göz baş oyuncuyu yarım saniyede bulmalı.
- **Neden sonuçtan önce oynar:** el bardaktan, rüzgâr yapraktan önce. Tepki 2-4 kare sonra gelir, aynı karede değil.
- Tek olaya birkaç şey tepki veriyorsa hepsi aynı karede başlar ve olayın olduğu yerden uzağa gider; ayrı karelerde dururlar.
- Üç ve daha çok hareketli parça varsa aynı anda en çok üçte biri ana hareketini yapar: ilki yerleşirken üçüncüsü başlar.
- İkincil hareket (iniş tozu, büyüyen gölge, su halkası): ana hareketin %30-50'si kadar, 1-2 kare sonra başlar.
- Canlı şey yay çizer: düz yol, ortasında boyunun %5-20'si kadar bükülür. Eşit aralıklı (doğrusal) canlı hareket makine gibi durur.
- Hedefi geçip dönme (taşma): sakin sahnede %2-5, vurguda %5-10, şakacı anda %15-25. En yaylı iniş filmde en çok bir kez.
- Fon, oyuncunun yolunun %20-30'u kadar ters yöne kayar. Katman hızı: ön 1, orta 0,5, arka 0,2.
- İniş karesi sesin vuruşuna denk gelir: hareket kendi süresi kadar önce başlar, hazırlık ondan da önce.
- Denetim tek karede değil şeritte yapılır (`arac7.py sayfa`, 0,1 sn arayla): tek baş oyuncu · neden önce · her başlangıç yumuşak ya da hazırlıklı, her duruş yerleşiyor · bağlı parça gövdeyle aynı karede durmuyor · her inişten sonra kısa duruş, duruşta nefes.

## Kaynaklar (hepsi MIT; yalnız fikirleri alındı ya da kitaplıkta duruyor)
`codepawl/creator-generalist` (animate-characters, rig-characters) · `calesthio/generative-media-skills` (2d-character-rig-animation) · `iart-ai/motion-skills` (animation-principles, javascript-animation) · `alchaincyf/huashu-art-motion` (镜头语言, 10-角色) · `JDhruv14/line-art-animation` (motion.md, gait.ts) · `sarpstar/cinecode` (motion.md; § 7). İlk ikisi 1.000 yıldızın altında olduğu için kurulmadı; kalanlar `D:\calisma\skill_kutuphanesi` içinde, kapısı `cizgi-film-kitapligi` skill'i.
