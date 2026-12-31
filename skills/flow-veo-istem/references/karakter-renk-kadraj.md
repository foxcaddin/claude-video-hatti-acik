# Karakter tasarımı, renk ve kadraj

Kaynak: `jamesrochabrun/skills` deposundaki `book-illustrator` skill'i (MIT, © 2025 James Rochabrun), 2026-12-07'de okundu. Oradan yalnız **yapay zekayla kare ve klip üretimine uyan** kısımlar alındı ve bu hatta göre yeniden yazıldı. Alınmayanlar: baskı (CMYK), sayfa düzeni ve metin yerleşimi, çizim takvimi, renk çemberi kuramı.

Uyarı: kaynak, kurallarına araştırma göstermiyor; buradakiler **illüstratör zanaat bilgisi**, ölçülmüş bulgu değil. Bu dosya ile ana `SKILL.md` çelişirse ana skill geçerlidir.

## Karakter bloğunu yazmadan önce: dört denetim
1. **Siluet testi.** Karakter düz siyaha boyansa yine tanınır mı ve öbür karakterden ayrılır mı? Ayırt edici **tek** öğe seç ve karakter bloğunun ilk cümlesine yaz: kulak biçimi, kuyruk, başlık, duruş. İki karakterin silueti benziyorsa (iki küçük yuvarlak hayvan) model onları karıştırır; birinin boyunu, kulağını ya da kuyruğunu değiştir.
2. **3-4 renk kuralı.** Karakter başına en çok dört renk, alan sırasıyla: ana renk (en büyük alan: kürk) · ikinci renk (göğüs, kuyruk ucu) · vurgu rengi (tek küçük aksesuar: atkı) · ayrıntı (göz, burun). Renkleri karakter bloğunda **adıyla** yaz, her istemde aynı sözcükle tekrarla. Dördü geçen her renk, kareler arasında kayan bir ayrıntıdır.
3. **Sadelik.** Çizgi, benek, desen, çok parçalı kıyafet kareden kareye değişir. Desen şartsa sayısını yaz ("three white spots on the back") ve karakter sayfasında göster.
4. **Şekil dili role uysun.** Yuvarlak = güvenli, sevimli. Kare = sağlam, koruyucu. Üçgen/sivri = tehlike, hız. Karışım kişilik verir: yuvarlak baş + kare gövde = yumuşak dev. Sevimli orantı: büyük baş, büyük ve yüzde aşağıda duran yuvarlak göz, kısa uzuv, yuvarlak gövde.

İki karakter varsa aralarındaki farkı üç eksenden en az ikisinde kur: **boy** (oranı `cekimler.json` → `varliklar` içinde sayıyla), **siluet**, **ana renk** (biri sıcak, biri soğuk).

## Duyguyu yüzle ve duruşla yazmak
Konuşmasız filmde duygu isteme **görünür beden tarifi** olarak girer; "üzgün görünüyor" yazma, aşağıdakini yaz.

| Duygu | Yüz | Duruş |
|---|---|---|
| Mutlu | yanaklar kalkık, gözler hilal ya da açık | göğüs önde, baş yukarıda |
| Üzgün | kaş iç uçları yukarı, göz kapakları düşük | omuzlar düşük, baş önde, sırt kavisli |
| Kızgın | kaşlar çatık ve eğik, gözler kısık | gergin, öne eğik |
| Şaşkın | gözler ve ağız açık, kaşlar yukarıda | dik, donmuş |
| Korkmuş | gözler çok açık | geri çekilmiş, büzülmüş |
| Utangaç | bakış yana ya da yere | baş hafif eğik, kapalı duruş |
| Kararsız | tek kaş yukarıda | baş yana yatık |

Karakter sayfasına nötr duruşun yanında filmde geçecek **iki-üç ifadeyi** de koy; model ifadeyi sıfırdan uydurmak yerine referanstan alır. Kulak ve kuyruk da ifade taşır (düşük kulak = üzgün); hayvan karakterde kullan.

## Renk: duyguya göre palet
Bunlar **stil bloğuna değil**, her çekimin kendi ışık ve ortam cümlesine yazılır (ana skill: stil bloğuna ışık rengi yazma).

| Duygu | Renkler | Doygunluk | Kontrast |
|---|---|---|---|
| Neşe | parlak sarı, sıcak turuncu, gök mavisi, çimen yeşili | yüksek | orta-yüksek |
| Huzur | yumuşak mavi, açık yeşil, krem, lavanta | düşük-orta | düşük |
| Macera | cesur kırmızı, turuncu, koyu mavi | yüksek | yüksek |
| Gizem | koyu mor, gece mavisi, zümrüt, altın | orta-yüksek | orta |
| Sıcak yuva | sıcak kahve, kiremit, krem | orta | düşük-orta |
| Hüzün | gri-mavi, soluk mor, soluk tonlar | düşük | düşük |

- **Renk senaryosu:** `03_bible.md`'deki "renk yolculuğu"nu çekim çekim tek satırlık tabloya dök (çekim · baskın renk · doygunluk). Art arda üç çekim aynı paletteyse ve duygu değişiyorsa palet de değişmeli.
- **Karakter arka plandan ayrılsın:** sıcak renkli karakter soğuk zeminde, soğuk renkli karakter sıcak zeminde; açık karakter koyu zeminde. Turuncu tilki sonbahar yapraklarının önünde kaybolur: ya zemini soğut ya da arkasına açık bir yüzey koy.
- **Gri sınaması:** kareyi siyah-beyaza çevir; karakter ve hikaye nesnesi hâlâ okunuyorsa ayrım yalnız renge dayanmıyor demektir. Renk körü çocuk için de geçerli; kırmızı-yeşil ayrımına tek başına güvenme.

## Kadraj: çocuk nereye bakacak
- **Karede tek odak.** Hikayeyi taşıyan şey en büyük, en kontrastlı, en doygun ve en ayrıntılı öğe olsun; arka plan soluk ve sade. Küçük çocuk için hiyerarşi çok açık olmalı; emin değilsen sadeleştir.
- **Yalnız bırak:** önemli nesnenin çevresinde boşluk bırak; kalabalığın içindeki nesne okunmaz.
- **Üç düzlem:** ön (çerçeveleyen, kısmen kesik öğe) · orta (eylem ve karakter) · arka (mekan, soluk ve yumuşak). İsteme üçünü ayrı ayrı yaz; derinlik buradan gelir.
- **Kamera yüksekliği duygudur** (kamera sabit kalır, yalnız yüksekliği seçilir):
  - göz hizası = eşit, dostça; varsayılan
  - yukarıdan = karakter küçük, yalnız, çaresiz
  - aşağıdan = cesaret, zafer, heybet
  - eğik ufuk = kargaşa; model eğik ufukta mekanı tutturamıyor, kullanma
- **Yön:** soldan sağa hareket ilerleme, sağdan sola geri dönüş ya da direnç gibi okunur. Yukarı çapraz yükseliş, aşağı çapraz düşüş. `cekimler.json`'daki ekran yönüyle çelişme; eksen kuralı önce gelir.
- **Duyguya göre kadraj:**
  - neşe: açık, havadar, çok gökyüzü
  - hüzün: karakter karede küçük, çok boşluk, ağırlık altta
  - gerilim: dar kadraj, sınırlı ışık (korkutucu anı hemen yumuşatma kuralı geçerli)
  - huzur: yatay çizgiler, simetri, nefes payı

## Teslimden önce
- [ ] Her karakterin siluet öğesi ve 3-4 rengi karakter bloğunda adıyla yazılı
- [ ] İki karakter boy, siluet, ana renk eksenlerinden en az ikisinde ayrışıyor
- [ ] Karakter sayfasında filmde geçen ifadeler var
- [ ] Renk senaryosu tablosu `03_bible.md`'de
- [ ] Her çekimde tek odak; karakter zeminden renk ya da açıklık-koyulukla ayrılıyor
