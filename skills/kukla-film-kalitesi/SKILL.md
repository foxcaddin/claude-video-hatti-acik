---
name: kukla-film-kalitesi
description: Görselden kesilmiş kuklalarla kodla çizgi film yaparken KULLAN (Sarman & Karabaş gibi "görseli giydir, kodla canlandır" filmleri). Sahne yazmadan önce kusur önleme kuralları, çizimden önce sahne verisinden kusur denetimi, ayak kayması / beliren oyuncu / ayna izi / küçük oyuncu / donuk kare ölçüleri. "Aynı hataları yapma", "kuklalar kayıyor", "karakter zemine oturmuyor", "hep aynı yerde geçiyor" denince de.
---

# Kukla film kalitesi

Kaynak: 6. bölümün 20 kusuru (kullanıcı, kendi kare denetimim, Gemini'nin izlemesi) ve 7. bölümde hepsinin önlenmesi. Çalışan kod: `D:\calisma\Varyasyonlar\Adana cizgi filmleri\adana-kedi-kopek-9\kod` (8. bölümün `kod\gorseller` klasörünü de okur). Yeni bölüm bu klasörün kopyasıyla başlar; motor yeniden yazılmaz.

## Sahne yazmadan önce
1. **Her bölüm en az 3 ayrı yerde geçer**, son bölümün yeri ana yer olmaz: `hikaye_defteri.py denetle --mekan`.
2. **Saat geri gitmez.** Her çekime `saat` ve `mekan` yazılır, `zincir_denetim.py` bakar. Işık çekim içinde değişmez, kesmede ve yeni yerde değişir.
3. **Kahraman nesne karakterle aynı renkte olmaz** (turuncu simit turuncu kedide okunmadı, beyaz pamuk okundu).
4. **En çok 3 karakter, karede tek fikir.** Çekimin olayı 1 saniyelik taslak şeritte anlaşılmıyorsa çekim yeniden kurulur.
5. Kamera çeşidi listeye yazılır: alttan, tepeden, arkadan, kayan, geri çekilen. Aynı kadraj yalnız bilerek tekrarlanır (tekrar eden an).
6. **Bir karakterin bütün pozları tek görselden gelir** (kusur 5: ayrı üretilen pozda Karabaş başka çizime dönüştü). Poz sayfası istenir, `~/.claude/tools/sayfa_bol.py bol` ile ayrılır; istem kalıbı `flow-veo-istem` § Tutarlılık 8, ölçü ve sınırlar `cizgi-film-kitapligi` § Poz sayfası. Ayırma aracı dört eski sayfada denendi (2026-12-23); istem kalıbı Gemini'de, sonuç da bir filmin içinde henüz denenmedi. Araç her poza hangi plana yettiğini yazar (aşağıdaki tablo: orta plan 346 px, yakın plan 576 px); yetmeyen poz o planda kullanılmaz.
7. **Mekân görseli gelmezse film durmaz:** iskele, deniz, kale (`plaka9.py`, `mekan3d.py`) ve su altı (`sualti3d.py`) 3B kodla kurulur, `boya.py` boya dokusu verir; aynı mekân yaz, kış, sis ve akşamda piksel piksel çakışır, derinliği bilindiği için kamera gerçekten kayar (9. bölüm: Gemini 14 görselin 1'ini verdi).
8. **Bir oyuncunun önden, yandan ve arkadan görselleri yan yana konup kıyafeti karşılaştırılır** (9. bölüm: balıkçı önden bereli, arkadan beresizdi; hiçbir ölçüm yakalamadı).

## Sahne yazarken
- **Ayak kilidi:** bir çevrimde gidilen yol = `2*amp/duty*M` (kodda `ADIM`). Hız bundan bağımsız seçilirse pati kayar. Duruş da aynı `ph` ile yavaşlar, `move` 0'a çekilmez.
- **Zıplama, savrulma, düşme:** `sub` 7-13 (3-5 adım hayalet kulak yapıyor). Yatay uçuşta `psub` 5+, kalkışın ilk 4 karesinde 20.
- **Havada kimse belirmez:** kadraj dışından girer ya da kesme anında yerindedir. Çekim içinde poz görseli değişecekse aynı çekimde kesme yapılır (S14).
- **Fon aynalanarak uzatılmaz.** Geniş plan için ayrı, uzatılmış fon kurulur (`yapma.py genis`). Paralaks `x` 0,12'yi geçerse kenar açılır.
- **Yapıştırma nesne dikdörtgen kesik bırakmaz:** buhar ve pamuk dokusu kenara doğru söner; koyu dal parçası ağaç tacından ayıklanır.
- **Gece gümüş mavi ay ışığı:** ay fonda görünür, kenar ışığı var; parlayan düz göz yok.
- **Kuyruk ya da el bir noktaya değecekse** eğri hedeften geriye çözülür (`kuy_coz`), elle poz denenmez.
- **Çimende yatan ya da duran oyuncunun önüne ot sırası konur** (`cimen.py`, sahnede `OT(...)`): yoksa karnı düz çizgi gibi biter, yapıştırma durur. Temas, yalnız uzak karede değil tam boy yakın kırpımda denetlenir.
- **Uzak planda da oyuncu tepki verir.** Kamera, yaprak ve toz canlılık sayılmaz; olayın nedeni (rüzgâr) görünür, oyuncu büyükçe tepki verir (titrer, büzülür), kamera ona yaklaşır.
- **Fondan oyuncu kesilince yeri doldurulur** (`agac_dolgu.py`): portakalların yerinde iki yuvarlak aydınlık çimen kalmıştı. Kesilen parçanın koyu kenarı da atılır.
- **Baş eğilen kuklada ense de iner** (`Kedi.pose`, `ense`): yoksa boyun ucu kambur gibi çıkar.
- Bölünmüş ekranda iki yarı ayrı kamera ister; ayaklar çizginin 40 px üstünde kalır.
- **Duruş tek karede değişmez** (ayakta ↔ yatık): 4-5 kare ezilme, en ezik karede görsel değişir, 4-5 kare yaylanma; ya da değişim kesmeye saklanır. Nesne tek karede el ya da ağız değiştirmez (yay çizerek 8-10 kare). Düşen ya da fırlayan nesne en az 10 kare görünür ve sahnede kalır (Karga ile Keçi 2: kapak 4 karede düştü, 5 karede kayboldu).
- **İki ayrı poz görseli arasında geçiş (ayakta → eğik, kanat kapalı → açık):** saydamlıkla eritilmez, çift baş ve çift göz görünür (Mavi Boncuk'ta 20 yerde, dörder kare). Eski poz 2 karede yenisinin duruşuna eğilir, tek karede yerini bırakır, yenisi oradan doğrulur; baş hep aynı yöne gider. Hızlı kanatta en çok 1 kare silik iz. Örnek: `Ilk_6_film\kod\6_mavi_boncuk\kod\mavi.py` → `gecis()`.
- **Uyanık ↔ uyur geçişi:** baş resmi en çok 3 karede ve göz kapalıyken değişir; 12-14 karelik erimede kulak çift görünür (ilk üç filmde beş yerde). Kapanan göze büyütüp bakılır: kapak tam indiğinde kirpik çizgisi görünmeli, kapağın kenarı daire gibi durmamalı. 1-3. bölümün motorunda bozuktu, 4. bölümden beri `kapali()` doğru çiziyor; düzeltilmiş eski motor `Ilk_6_film\kod\1_simit_hirsizi\kod\motor.py`. Çizilmiş kapalı göz resmi varsa önce kapak iner (o resmin kendi tüyüyle dolu), resim en sonda gelir; açık göze doğrudan eritilirse bir kare saydam göz yuvarlağı görünür (Simitçi Amca, 289 kare; doğrusu o filmin `motor.py`'sinde).
- **Niyet gözle verilir:** yatan ya da çöken oyuncunun gözü kapalıysa "uyudu, yoruldu" diye okunur (Karga ile Keçi 2: hediye eden oğlak uyuyor sanıldı); gözler açık, bakış hedefte olur. Bir olayın nedeni (kanat çırptı, ip koptu) en az yarım saniye görünür.
- **Nesne el ya da ağız değiştirirken yapan görünür:** veren eğilir ve atar, alan kapar; nesne kendi kendine uçmaz (Karga ile Keçi 2: portakal ilk turda yerden ağza kendiliğinden uçtu, 3 parça yeniden çizildi).

- **Paytak yürüyen kuklada ayak ile gövde arasında boşluk ve yırtık tüy kalır:** gövdenin alt çizgisi temiz bir eğriyle kesilir (`KARIN`), ayağa göbeğin arkasına uzanan kısa bacak eklenir (`BACAK`), adım boyu küçük tutulur (`BADIM`; `balikci.py`). Küçük taslakta görünmez, tam boy kırpımla bakılır (`yakin8.py cikti.png kukla kare`).
- **Örtülen ışık sönmüş sanılır:** fener, mum örtülünce camı yanık kalır, örtünün kenarından sıcak hale sızar (`fener_koy(hal=, siz=)`). Örtme anına çan sesi konmaz.
- **Müzik en duygulu anda geri çekilir** (2-3 sn yalnız doğa sesi). Yürüyüş montajı en çok 8 sn.
- **Tutulan eşya için önce eşyanın yolu, sonra kol çözülür** (`uzanan(G,H,egil)`, 8. bölüm `_fk.txt`): yüzgecin ucu hep eşyanın tutma noktasında, eşya alçaksa gövde kendiliğinden eğilir. Tutma noktası kolun yetiştiği yükseklikte seçilir (balıkçıda en az 0,15 m), yoksa gövde seğirir.
- **Işık söndürme sahnesinde fener gerçek ışık kaynağı olur** (`set_sahil(yan=)`): yanan, örtülen ve sızan ışık tek sayıdan gelir; oyuncu, kum ve sandık birlikte değişir.
- **Suda sıra:** yansıma, sonra su altı gölgesi (`su['golge']`); tersinde gölge görünmez. Sıçrayan damla fonla aynı renkte olmaz (denizin önünde beyaz ve iri).
- **Ortak çizim ayarının anlamı değişirse bütün çekimlerden birer kareye yeniden bakılır.** 8. bölümde `su_kes` değişince Karabaş iki sahnede görünmez olmuştu; hiçbir ölçüm yakalamadı.

- **Üstüne ayrı parça konacak görselin kabartması (`k`) 0 olur:** kabartma görseli birkaç piksel kaydırır, düz konan parça yerinde kalmaz (Mavi Boncuk: saniye ibresi saatin ortasından 25 px kaydı, düğme yumurtalaştı; küçük taslakta görünmedi).

## Tam çizimden önce (kredisiz, 1 dakika)
```
python arac9.py canli                 # donuk aralık, taslakta; UZUN yazan çekim düzeltilmeden tam çizim başlamaz
python arac9.py denetle S01 S02 ...   # 5 kola böl, aynı anda çalıştır
python tasma9.py S14                  # TAŞMA yazan çekimde hangi kenar, hangi kare
python kesme9.py                      # aynı yerde aynı kadraja kesme (sıçrama gibi görünür): birini yakın plana al
bash serit9.sh cikti.jpg "S07:2.2 S07:2.3 ..." "S08:..."  # hareketli anlar 0,1 sn arayla; satırlar paralel
bash tam9.sh cikti.jpg S16:1.2 S18:2.0 ...              # her yeni yerin tam boy karesi, yan yana
```
| Ölçü | Sınır | Açıklanabilir istisna |
|---|---|---|
| Ayak kayması | 4 px/kare | Fren (yanında toz ve sürtme sesi varsa) |
| Fon dışı (TAŞMA) | %0,05 | yok |
| Oyuncu boyu | orta plan %18, yakın %30 | çok geniş plan |
| Beliren / sıçrayan oyuncu | 0 | çekim içi kesme |
| Sahipsiz eşya (tutan uca değmeden giden fener, sandık) | 0 | başka eşyanın içindeki |
| Donuk kare | 2 | yok |
| Hayalet kare (poz değişirken tek kare yarı saydam karakter) , 6 kareyi geçen resim geçişi (çift kulak) ve iki pozun üst üste erimesi (çift baş, KALDI): `hayalet_kare.py sahne.py`, çizmeden | 0 (yaprak, böcek gibi küçük şeyler dışında) | yok; katman toplamı kuklanın GÖRÜNDÜĞÜ ara kare sayısına bölünür |
| Donuk aralık (`canli`) | 1,5 sn | duygusal duraklama, tek yer |

Her yerden en az bir kare TAM BOY görülür: halı gibi kum ve ufuktaki dikey çizgiler küçük taslakta görünmüyordu (8. bölüm).

**İlk altı filmde kapıdan geçmiş 54 kusurun sınıfı (24.12.2026, kare kare bakıldı), çizmeden önce tek tek sor:**
| Kaç | Kusur | Önleyen soru |
|---|---|---|
| 17 | Resmin kendisi hatalı (kavanoz tebeşir çizgisi, boyunda bej yama, eksik bacak) | Eşya 200 piksele küçülünce ne olduğu belli mi, oyuncunun dört ayağı sayılıyor mu? |
| 12 | Kesmede eşya, boy, poz ya da ışık değişiyor (küçük bez bir karede dev şal) | Kesmenin iki yanı yan yana konunca değişen her şeyin nedeni görünüyor mu? |
| 10 | Dokunmadan oluyor (simit kendi bölünür, pamuk yere değmez, balon kendi iner) | Bu işi kim yapıyor, eli ya da ağzı o karede değiyor mu, altında gölge var mı? |
| 9 | Oyuncu tek pozda (hep aynı üzgün yüz, dönüşte çubuk gibi incelen karga) | Dönüm noktasında yüz değişiyor mu? Yarım dönük poz yoksa dönüş çizilmez, kesme yazılır. |
| – | Hayvanın türü okunmuyor: Mavi Boncuk'taki oğlağa 7 yanıtın 4'ü köpek dedi (sarkık kulak, kırmızı tasma, minik boynuz) | İki belirgin boynuz ve toynak her karede görünüyor mu, türünü söyleten bir sesi var mı (meleme)? |
| 6 | Önemli şey kenarda (yüz telefon düğmelerinin altında) | Olay karenin soldan %6–84, yukarıdan %12–76 alanında mı? |

**Bitmiş filmde tek kapı:** `python ~/.claude/tools/teslim_kapisi.py film.mp4 --cikti qc/teslim --cekimler cekimler.json --ses kod/ses.py --sahne kod/sahne.py --yabanci qc/yabanci/YANIT.json` (aşağıdaki denetimlerin hepsini birlikte çalıştırır, KALDI varsa film sunulmaz; yabancı yanıtı `yabanci_goz.py` ile alınır). Denetim GEÇTİ dese de hareketli anlar 0,1 saniye arayla gözle bakılır: hayalet kulak, havada kalan şapka ve oyuncunun önünü kapatan pamuk yalnız gözle bulundu. Bitmiş filmde `python ~/.claude/tools/sicrama_denetim.py film.mp4 --serit qc/sicrama` çalıştırılır ve işaretlediği her şeride bakılır: yarım saniyelik kontak sayfası tek karelik sıçramayı göstermez. `BENZER` satırı, iki yanı aynı yerin az kaymış hâli olan kesmedir; izleyen sıçrama sanır: kadraj en az 1,35 kat değişir ya da kesme kalkar (ilk altı filmin beşinde vardı, 2026-12-24). Ardından `python ~/.claude/tools/plan_kareleri.py film.mp4 qc/planlar` ile her planın büyük karelerine bakılır; kukla sıçrar ya da irkilirse en çok kalktığı karede gövde ile ayak arasına bak (8a/7'de baykuş 0,3 sn ayaklarından ayrıldı, denetim ajanı "temiz" yazmıştı).

**Kör okuma tam çizimden ÖNCE, taslakla yapılır:** 1/3 saniyede bir kare (`arac9.py sayfa`), hikâyeyi bilmeyen tek bir Sonnet ajanına "ne oldu, neden, sonunda ne değişti, ne anlaşılmadı" sorulur; her madde karede sınanır. 9. bölümde bitmiş filmde yapıldı, 9 çekim ikinci kez çizildi. Bulduğu yanlış okumalar: çekim sonundaki göz kırpması "uyudu", son sahnenin kapalı gözle başlaması "hepsi rüyaymış", yarım saniyeden kısa anı kaçıyor, siste kaybolacak nesne kadrajdan çıkıyor (derine sürüklenip `sol` ile siste silinmeli).

## Tam çizim
Süreç başına tek çekirdek ve yaklaşık 310 MB ekran belleği. 32 iş parçacıklı bilgisayarda 10-11 süreç birlikte: `hepsi 5` ve `hepsi 6 ters`. 65 saniye 30-50 dakika sürer (su yansımalı 9. bölüm: 11 süreçle 51 dakika); o sırada ses ve belgeler yazılır.

Parça yamandıysa birleştirmeden önce `python ~/.claude/tools/parca_esitle.py kod/out --uygula`: farklı crf ile yazılmış parça kopyalanarak birleşince bilgisayarda düzgün oynar, bazı telefonlarda görüntü bozulur (ilk altı filmin üçünde vardı).

**Kukla ya da motor düzeldiyse önce çizilmiş parçalar filmde eski kalır:** birleştirmeden önce `python ~/.claude/tools/parca_taze.py kod <sahne modülü>`; ESKI yazan plan baştan çizilir (Simitçi Amca'da ense çentiği ve yere basmayan ayak "düzeltildi" diye yazılmış, altı parçada kalmıştı). Birkaç kare yamanacaksa yalnız değişen bölge konur (`Ilk_6_film\kod\ortak\kare_koy.py`); tam kare konursa komşusundan ayrılır, titreme olur.

Kesmenin iki yanında poz aynı, ölçek aynı ve kadraj yalnız yana kayıyorsa kesme yazma, 20-24 karelik kaydırma yaz ve karakterin dönüşüne bindir; yoksa sıçrama gibi durur (Mavi Boncuk 31,0; kapı `BENZER … olcek 1.00` diye gösterir). Duruş da değişiyorsa (köpek ayakta → yatmış) ikinci plan en az 1,5 kat yakından girer, 0,9 sn'de açılır; erime aynı karakteri üst üste bindirir. Nesne kesmede bırakıldığı yerden sürer: dünya koordinatı önceki planın son karesinden alınır (balon 2,4 m'de bırakılıp 1,55 m'den başlıyordu).

## Ses
Ayak basma kareleri sahneden çıkar (`adim_bul.py`), elle yazılmaz. **Kısa kesit dosyanın başından alınmaz:** efektler 0,05-0,6 sn sessizlikle başlar; vuruş anı ölçülür, kesit oradan başlar. **Birleştirmeden önce `python ~/.claude/tools/ses_vurus.py olc ses.py`** KALDI derse `uygula` ile düzelt (ilk altı filmin altısında, 762 sesin 475'i gecikmişti: simidin "çıt"ı 0,6 sn, adımlar 0,11–0,17 sn geç geliyordu; LUFS ve donukluk denetimi bunu görmez; Mavi Boncuk'ta ip kopması, çakılın kafaya çarpması ve toynak hiç duyulmuyordu, 155 olayın 90'ı ortamın 8 dB üstüne çıkmıyordu). Adım, kumaş, kapı ve gıcırtı için gerçek kayıt kullan (kusur 18: bu sesler zayıf bulundu): zemin başına 5 ayrı adım kaydı, kumaş ve kapı sesleri CC0 olarak `cizgi-film-kitapligi` § Ses'te (`sounds.py`); her adımda sıradaki kayıt. Bitince sesler `ses_dinle.py` sayfasıyla kullanıcıya dinletilir. Dış ses (çan, düdük) filmin tonuna akort edilir: baskın frekans ölçülür, hız oranı `2**(yarım ses/12)`. Müziğin tonu bölüm bölüm ölçülür. Ses dinlenemez; teslimde dinlenecek saniyeler yazılır. Efektle ortam ayrı kanalda toplanır ve her temas sesi o andaki ortamdan en az 8 dB yüksek mi diye ölçülür (Karga ile Keçi 2'de 175 olayın 40'ı altındaydı; `Adana_01\1a\2\kod\ses_iz.py`, `_yerlestir`). Ortam yatağı efektlerin 6-9 dB altında tutulur (15 dB altı duyulmadı). Tekrarlanan seste (kanat, çıngırak, adım) her vuruşa ±%3-8 perde ve ±2-3 dB sapma verilir. Olay sesleri `ses_olay.py`'ye yazılır, `ses9.py` her birini ortama göre kendisi açar, `ses_olc.py` zayıf kalanı sayar (9. bölüm: 41/58 → 0). Yavaş başlayan ses (hışırtı, rüzgâr) temas sesi gibi yükseltilmez: düzeyi ilk 0,4 saniyesinden okununca tavana kadar açıldı; ortam katmanına konur, düzeyi karışımda sahne sahne ölçülür.

## Gemini'ye danışırken
Bitmiş film Neon / Orta ile izletilir, "yalnız kusur söyle, saniyesini yaz" denir. Her iddia karede sınanır (6. bölümde 20 iddiadan 1'i yanlış, 2'si yanlış okuma çıktı). Güvenlik kutusu çıkarsa dokunulmaz; kalan görseller eldekilerden kurulur (`yapma.py`). Dosya adı ve ilk soru hikâyeyi ele vermez: önce "hikâyeyi sen anlat" denir (okunup okunmadığı böyle anlaşılır), niyet ikinci mesajda söylenir. İnceleme kopyası 720p ve 10 MB'ın altında, oturumun geçici klasöründen yüklenir. Gemini saniyenin altındaki olayları kaçırır (düşüş, uçuş, sıçrayış için "gösterilmiyor" dedi; karede vardı), ama o olayın nedeni okunmuyorsa haklıdır. Videodan sonraki takip sorusuna üç kez hazır ret cümlesi verdi (23 Aralık): kör soru ilk mesajda, niyetli soru yeni sohbette filmle birlikte sorulur. Ortam düzeyi oranla değil sessiz anlardaki mutlak düzeyle ölçülür (−30/−35 dBFS "ölü sessizlik" duyuldu).

Video sorusu 10 dakikada yanıt vermezse bekleme: aynı soru, sahnenin 0,25–0,4 sn arayla kare şeridi resim olarak yüklenince yeni sohbette bir dakikada yanıtlandı; hazır ret cümlesi gelirse "Yeniden yap" ▸ "Tekrar dene". Şerit göz kırpma gibi kısa olayı kaçırır, "hiç kıpırdamadı" derse önce şeride bak. İlk yanıtla yetinme, bir tur itiraz et: kendi önerisini ikinci turda 5/10'a indirdi, karşı öneriye 8/10 verdi (23 Aralık).
