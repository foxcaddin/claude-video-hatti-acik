# 04 — İstemler v2: Son Odun (Proje 1)

Kaynak: `02_senaryo_v2.md` (şef düzeltmeleri dahil: Ç08 yok, Ç06/Ç09 ilk kareleri değişti, Ç10 yeniden üretilir) + `03_bible.md` (v2 oda planı, stil bölümü güncel) + `arastirma\github_bulgular.md` kuralları. Eski `04_istemler.md`'ye dokunulmadı.
16 çekim, ≈77 sn. Görseller 16:9, Nano Banana Pro (0 kredi). Bu dosya üretim yapmaz.

## 0. Platform kararları (Flow ekranından doğrulandı, 6 Ara 2026)
- **Ana yol: Veo 3.1 Lite, Kareler kipi, Başlat + Bitir yuvaları (ilk+son kare).** 10 kredi/klip, klip HER ZAMAN 8 sn, 720p. Kurguda senaryodaki süreye kırpılır.
- Her video isteminde eylem ~3-5 sn'de biter ve sonra poz tutulur ("then holds still"). Böylece 8 sn'lik klip gerçek hızda kalır, son kareye doğru ağır çekime uzamaz; kırpma eylemin bittiği yerden yapılır.
- **Omni 1.2 Flash (ilk+son kare, 3-15 sn, 720p 3 kredi/sn):** en riskli üç çekim Ç04, Ç05, Ç11 için aynı istem Omni'de de kullanılabilir. Önerilen süreler (eylem + 1 sn): **Ç04 7 sn (21 kr), Ç05 5 sn (15 kr), Ç11 4 sn (12 kr)**. Lite iki kez tutmazsa Omni'ye geç.
- **Görsel düzenleme:** onaylı görsel açılır, "neyi değiştirmek istiyorsunuz" kutusuna aşağıdaki kısa "Change only" istemi yapıştırılır, "+" ile ek referans eklenir (en fazla 3 referans; ilk referans HER ZAMAN düzenlenen görseldir). Düzenleme istemleri kasıtlı olarak kısa.
- Çıktı sayısı x1. Klipler tek tek üretilir, her biri şef denetiminden geçer.

---

## 1. Sabit bloklar (KELİMESİ KELİMESİNE kopyala; video istemlerinde zaten yerleştirildi)

**[STİL]** (bible, değişmez)
stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field.

**[PORSUK]**
The old badger is an elderly badger with silver-grey fur, faded black and white face stripes, a small notch in his left ear and small dark brown eyes. He wears only a moss green knitted sleeveless vest with a mustard yellow stitched patch on the left chest; his arms are bare silver-grey fur.

**[SERÇE]**
The sparrow is one tiny plump house sparrow the size of a walnut, small enough to fit in the badger's cupped paws, with light beige-brown feathers, brown-black streaked wings, a pale grey-beige chest, a short dark beak, shiny black eyes and a small raised cream-white tuft on top of its head.

**[SAYIM]** (çekime göre biri)
- N2: Exactly one badger and exactly one sparrow are in the scene. No other characters or animals appear.
- N-P0 (kuş henüz yok, Ç01-Ç02): Exactly one badger is in the scene. No bird is in the scene. No other characters or animals appear.
- N-P (kuş kadraj dışında): Exactly one badger is in the frame. No bird is in the frame. No other characters or animals appear.
- N-S: Exactly one sparrow is in the frame. The badger stays out of frame. No other characters or animals appear.
- N0: No characters or animals are in the frame. No bird is in the frame.

**[KAMERA]** Locked-off static camera, no zoom, no pan. 24 fps, real-time speed.

**[KIŞ]** The window stays closed. Snow is visible only outside, blurred behind the frosted glass. The air inside the room is clear and still. No breath vapor is visible.

**[AÇIK-KIŞ]** (yalnız Ç05) The window is open inward. Outside is dark and blurred, and nothing falls from the sky. Snow lies only as a packed layer on the outer sill. The air inside the room is clear and still. No breath vapor is visible.

**[BAHAR]** The window is open. Outside are blurred fresh green leaves in soft sunlight. The air inside the room is clear and still.

**[SABİT]** All other objects keep their shape and position.

**[KAPANIŞ]** No dialogue, no speech, no subtitles, no on-screen text.

**Sıra (her video istemi):** [STİL] → [PORSUK] / [SERÇE] → [SAYIM] → [KAMERA] → çekim + tek eylem (başlangıç → bitiş, ≤ ~40 kelime) → durum sabitleyiciler → [KAPANIŞ]. Tırnak yok, ses satırı yok (ses ElevenLabs).

**Düzenleme istemlerinin sabit kuyruğu** (görsel; porsuk/serçe karedeyse ilgili cümle eklenir):
- Porsuk: Keep the badger exactly as in the reference: silver-grey fur, notched left ear, moss green sleeveless vest with the mustard patch, bare grey fur arms.
- Serçe: Keep the sparrow walnut-sized, with its cream-white head tuft.
- Her zaman son cümle: 16:9, no text or letters anywhere.

---

## 2. Genel kabul soruları (HER klip; beklenen yanıt parantezde)
G1 Klip içinde kesme var mı? (Hayır) · G2 Kamera kayıyor, yakınlaşıyor mu? (Hayır) · G3 Yazı, harf, logo var mı? (Hayır) · G4 Porsuğun ağzı açılıyor mu? (Hayır) · G5 Görünür nefes buharı var mı? (Hayır) · G6 Kışta oda içinde (havada, zeminde, pervazda) kar tanesi var mı? (Hayır; tünel ağzının karı ve Ç05'te dış pervaz karı hariç) · G7 Porsuk karedeyse: yelek kolsuz ve yosun yeşili mi? Sol göğüste hardal yama var mı? Kollar çıplak gümüş-gri kürk mü? Kürk kahverengiye kayıyor mu? (Evet/Evet/Evet/Hayır) · G8 Serçe karedeyse: her karede tam bir kuş mu var? Krem perçem görünüyor mu? Boyu ceviz kadar mı? (Evet ×3) · G9 Hareket gerçek hızda mı? (Evet) · G10 Eylem 6 sn'den önce bitiyor mu? (Evet) · G11 Herhangi bir nesne çoğalıyor, eriyor, biçim değiştiriyor mu? (Hayır)

---

## 3. Referans sayfaları

### R1 · Porsuk — `gorseller\porsuk_sayfa.png` GEÇERLİ, yeniden üretilmez.
### R2 · Serçe — `gorseller\serce_sayfa.png` GEÇERLİ, yeniden üretilmez.

### R3 · YENİ nesne sayfası → `gorseller\v2\nesne_sayfa_v2.png`
Şef kararı: v1 klibi (s07) kullanılmıyor; baston ona uydurulmaz. Tasarım okunaklılık ve tutarlılık için sade: düz, açık bal rengi ahşap, yuvarlak topuz, topuzun yüzünde tek sade oyma papatya. Referans yok (sıfırdan).
**Görsel istemi (sıfırdan):**
Prop reference sheet on a plain warm grey background, evenly lit, four objects in a row. 1) A walking stick of smooth light honey-colored wood, straight, medium thickness, as tall as a badger's shoulder, topped by one round wooden knob; on the front face of the knob one simple carved five-petal daisy, shallow carving in the same wood color, petals outlined by thin dark grooves; no other carving anywhere. 2) A small round pale straw wicker basket without handles, empty. 3) One short dry log with bark. 4) A long straight fresh branch, same length as the stick, pale green-cream, bark peeled in places, with a tiny fork at the top holding one fresh white daisy with a yellow center. stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field. 16:9, no text or letters anywhere.

**Kabul:** Baston düz ve açık bal rengi mi? Topuz yuvarlak ve üstünde tek sade oyma papatya mı? Bastonda başka oyma/harf var mı? (Hayır) Papatya boyalı değil, ahşap renginde oyma mı? Sepet kulpsuz ve boş mu? Dal düz mü (v1'deki eğri, bağlı çubuk demeti değil)? Şal var mı? (Hayır)

---

## 4. Çekimler

> Dosya adı kuralı: `gorseller\v2\cNN_ilk.png`, `cNN_son.png`; klip `klipler\v2\cNN.mp4`.
> Süre: hepsi Lite 8 sn üretilir; parantezdeki süreye kırpılır.

### Ç01 · 5,5 sn · ANA GENİŞ PLAN · ilk+son kare
**Süreklilik:** Ateş cılız · sepette 1 kütük · baston porsuğun sağ pençesinde (ilk) → dizlerde yatay, topuz ekranın solunda (son) · kuş yok · pencere kapalı · buz köşelerde · tünel karla tıkalı · porsuk ayakta → sekide.

**(a) İlk kare = ANA GENİŞ PLAN** → `c01_ilk.png` (sıfırdan üretilir; ONAY KAPISI, tüm film buna dayanır; 2 aday üret)
Referanslar: `porsuk_sayfa.png`, `v2\nesne_sayfa_v2.png`.
Locked-off wide shot at a seated badger's eye level, looking straight at the back wall of a small round burrow room dug under tree roots: low domed earthen ceiling with thick hanging roots, walls of packed earth and flat stones, floor of packed earth and flat stones. Center: a hearth built of large smooth round dark stones with an arched mouth and a small weak fire, a wide flat hearthstone set in the floor in front of it, nothing above the hearth. Right, one short step from the hearth: a low earth-and-stone bench built out of the wall, turned three-quarters toward the hearth, a thick round moss-brown wool cushion on it. On the floor between the bench and the hearth: a small round pale straw basket without handles holding one single short log. Upper right, just above the right end of the bench at seated head height: a small round four-pane window in a thick stone frame with a deep stone inner sill, fully visible, white frost flowers only in the corners of the glass, a blurred white blizzard behind the glass. Left wall: a round earthen tunnel mouth as tall as the badger, packed to its top with white snow, a fan of spilled snow on the floor below it. Bottom edge: the front half of a round faded red and cream braided wool rug. The only objects in the room are the hearth, the bench with its cushion, the basket, the rug and the walking stick. In front of the bench the old badger stands bent double, leaning all his weight with his right paw on the honey-colored carved walking stick with the round knob. The old badger is an elderly badger with silver-grey fur, faded black and white face stripes, a small notch in his left ear and small dark brown eyes. He wears only a moss green knitted sleeveless vest with a mustard yellow stitched patch on the left chest; his arms are bare silver-grey fur. Exactly one badger is in the scene. No bird is in the scene. The window is closed; snow is visible only outside, blurred behind the frosted glass; the air inside the room is clear. Cold blue snow light from the window at upper right, weak orange firelight. stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field. 16:9, no text or letters anywhere.

**(b) Son kare** → `c01_son.png` (düzenleme: `c01_ilk.png` açılır)
Same image. Change only: the badger now sits on the wool cushion on the bench, turned three-quarters toward the hearth, the walking stick lying horizontally across his knees with the round knob and carved daisy on the screen-left side. Everything else stays exactly the same. Keep the badger exactly as in the reference: silver-grey fur, notched left ear, moss green sleeveless vest with the mustard patch, bare grey fur arms. 16:9, no text or letters anywhere.

**(c) Video** (Başlat `c01_ilk` · Bitir `c01_son`)
stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field. The old badger is an elderly badger with silver-grey fur, faded black and white face stripes, a small notch in his left ear and small dark brown eyes. He wears only a moss green knitted sleeveless vest with a mustard yellow stitched patch on the left chest; his arms are bare silver-grey fur. Exactly one badger is in the scene. No bird is in the scene. No other characters or animals appear. Locked-off static camera, no zoom, no pan. 24 fps, real-time speed. Wide shot of the whole room, cold blue snow light, weak fire. Bent double and leaning on his carved walking stick, the badger slowly sits down on the bench cushion and lays the stick across his knees, knob on screen left, then holds still. The window stays closed. Snow is visible only outside, blurred behind the frosted glass. The air inside the room is clear and still. No breath vapor is visible. All other objects keep their shape and position. No dialogue, no speech, no subtitles, no on-screen text.

**(d) Tek-kare yedeği:** yalnız Başlat `c01_ilk`; istem (c) aynen.

**(e) Kabul:** Odada ocak, seki+minder, sepet, kilim, pencere, karlı tünel dışında nesne var mı? (Hayır) Ahşap mobilya/raf/kapı var mı? (Hayır) Sepette tam bir kütük mü var? Tünel tavana kadar karla dolu mu? Buz yalnız cam köşelerinde mi? Porsuk son karede minderde mi oturuyor? Baston dizlerde yatay ve topuz ekranın solunda mı? Pencere tamamen görünüyor ve kapalı mı? (hepsi Evet, aksi belirtilmedikçe)

---

### Ç02 · 5,0 sn · alçak açı, ocak ağzı + sepet · tek kare
**Süreklilik:** Ateş cılız → tek kütük, kısa parlama, küçük · sepet 1 kütük → BOŞ · baston dizlerde (kadraj dışı) · kuş yok · pencere kapalı (kadraj dışı) · porsuk sekide öne eğik.

**(a) İlk kare** → `c02_ilk.png` (düzenleme: `c01_son.png` açılır; + `porsuk_sayfa.png`, `nesne_sayfa_v2.png`)
Same room, same props, same character design as the reference images. Change only: low-angle close-up of the hearth mouth and the straw basket. Foreground: the basket holding one single short log. Behind it the arched stone hearth mouth with a small weak fire. The badger's left paw, short and blunt, bare silver-grey fur arm with no sleeve, enters from the right edge and rests on top of the log. Warm orange glow on the nearest stones, cold blue light at the frame edges. No bird. Keep the badger exactly as in the reference: silver-grey fur, notched left ear, moss green sleeveless vest with the mustard patch, bare grey fur arms. 16:9, no text or letters anywhere.

**(c) Video** (Başlat `c02_ilk`)
stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field. The old badger is an elderly badger with silver-grey fur, faded black and white face stripes, a small notch in his left ear and small dark brown eyes. He wears only a moss green knitted sleeveless vest with a mustard yellow stitched patch on the left chest; his arms are bare silver-grey fur. Exactly one badger is in the scene. No bird is in the scene. No other characters or animals appear. Locked-off static camera, no zoom, no pan. 24 fps, real-time speed. Low-angle close-up; only his paw and bare forearm are in frame. The paw lifts the single log from the basket and drops it into the small fire; a few sparks, the flame flares once and shrinks back small. The empty basket stays in the foreground, then all holds still. The window stays closed. Snow is visible only outside, blurred behind the frosted glass. The air inside the room is clear and still. No breath vapor is visible. All other objects keep their shape and position. No dialogue, no speech, no subtitles, no on-screen text.

**(e) Kabul:** Son karede sepet BOŞ ve net mi? Pençe kürklü, küt, insan eli değil mi? Kolda kumaş/yen var mı? (Hayır) Kütük tek mi (ikinci kütük belirmiyor)? Alev ocak ağzını taşıyor mu? (Hayır) Alev sonunda küçülüyor mu?

---

### Ç03 · 4,5 sn · orta plan, seki + pencere · tek kare
**Süreklilik:** Ateş küçük · sepet boş (kadraj dışı) · baston dizlerde, topuz ekranın solunda · kuş dış pervazda, camın ardında bulanık · pencere kapalı · buz camın üst yarısında · porsuk sekide → pencereye (ekranın SAĞINA) dönük.
**Karar:** Kuş cama uçarak girmez (Lite'ta uçuş = kopya kuş). İlk karede camın dibine yapışmış bulanık küçük bir şekil olarak zaten var; eylem kısa bir kayma + kıpırtı. "Tık" sesle verilir.

**(a) İlk kare** → `c03_ilk.png` (düzenleme: `c01_son.png` açılır; + `serce_sayfa.png`)
Same room, same props, same character design as the reference images. Change only: medium shot at seated eye level of the bench and the window. The badger sits on the cushion, both paws held out toward the small fire at the left edge of frame, the walking stick across his knees with the knob on screen left. The window at upper right: frost flowers now cover the upper half of the glass; behind the clearer lower half, outside, a tiny blurred sparrow is pressed against the bottom of the glass above the snowy outer sill. Cold blue window light, weak orange firelight from the left. Keep the badger exactly as in the reference: silver-grey fur, notched left ear, moss green sleeveless vest with the mustard patch, bare grey fur arms. Keep the sparrow walnut-sized, with its cream-white head tuft. 16:9, no text or letters anywhere.

**(c) Video** (Başlat `c03_ilk`)
stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field. The old badger is an elderly badger with silver-grey fur, faded black and white face stripes, a small notch in his left ear and small dark brown eyes. He wears only a moss green knitted sleeveless vest with a mustard yellow stitched patch on the left chest; his arms are bare silver-grey fur. The sparrow is one tiny plump house sparrow the size of a walnut, small enough to fit in the badger's cupped paws, with light beige-brown feathers, brown-black streaked wings, a pale grey-beige chest, a short dark beak, shiny black eyes and a small raised cream-white tuft on top of its head. Exactly one badger and exactly one sparrow are in the scene. No other characters or animals appear. Locked-off static camera, no zoom, no pan. 24 fps, real-time speed. Medium shot. Outside the closed window, the blurred sparrow slides down the glass into the sill snow and stirs. The seated badger turns his head right toward the window, ears up, then holds still. The sparrow stays outside the glass. The window stays closed. Snow is visible only outside, blurred behind the frosted glass. The air inside the room is clear and still. No breath vapor is visible. All other objects keep their shape and position. No dialogue, no speech, no subtitles, no on-screen text.

**(e) Kabul:** Kuş her karede camın DIŞINDA mı? Her karede tam bir kuş mu? Porsuk başını ekranın sağına (pencereye) mı çeviriyor? Buz camın üst yarısında mı? Baston dizlerde yatay mı? Kuş uçuyor ya da içeri giriyor mu? (Hayır)

---

### Ç04 · 6,0 sn · içeriden pencere yakını · ilk+son kare · EN RİSKLİ 3'TEN BİRİ
**Süreklilik:** Ateş küçük (kadraj dışı; yüzde turuncu kenar ışığı) · sepet boş · baston dizlerde (kadraj dışı) · kuş dış pervazda, karda · pencere kapalı, ortası silinir · buz neredeyse tam · porsuk sekide pervaza eğik, ekranın sağına bakıyor.
**Model:** Lite 8 sn (ana) · Omni 1.2 Flash **7 sn** (yedek model; aynı istem, aynı iki kare).

**(a) İlk kare** → `c04_ilk.png` (düzenleme: `c03_ilk.png` açılır; + `c01_ilk.png`, `serce_sayfa.png`; 2 aday)
Same room, same props, same character design as the reference images. Change only: close-up from inside the room, from behind the badger's left shoulder, looking at the round window. Foreground left: the badger's head and shoulder in profile facing right, leaning toward the window; one paw pressed flat on the frosted glass. Foreground bottom: the thick inner stone sill. Center: the four-pane window in its stone frame, the glass almost fully covered in white frost flowers, a faint orange reflection of the hearth on the glass. Behind the glass, outside, only a faint small dark shape on the snowy outer sill. Cold blue light through the glass, thin orange rim light on his face. Keep the badger exactly as in the reference: silver-grey fur, notched left ear, moss green sleeveless vest with the mustard patch, bare grey fur arms. 16:9, no text or letters anywhere.

**(b) Son kare** → `c04_son.png` (düzenleme: `c04_ilk.png` açılır; + `serce_sayfa.png`)
Same image. Change only: a round patch in the center of the glass is wiped clear of frost; through it, outside the glass, the sparrow sits huddled in the snow on the outer sill, fluffed into a ball, eyes open, cream-white tuft visible. The badger's paw rests at the edge of the wiped circle; his eyes are wide and his ears raised, worried. The glass and the stone frame stay between him and the sparrow. Keep the sparrow walnut-sized, with its cream-white head tuft. 16:9, no text or letters anywhere.

**(c) Video** (Başlat `c04_ilk` · Bitir `c04_son`)
stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field. The old badger is an elderly badger with silver-grey fur, faded black and white face stripes, a small notch in his left ear and small dark brown eyes. He wears only a moss green knitted sleeveless vest with a mustard yellow stitched patch on the left chest; his arms are bare silver-grey fur. The sparrow is one tiny plump house sparrow the size of a walnut, small enough to fit in the badger's cupped paws, with light beige-brown feathers, brown-black streaked wings, a pale grey-beige chest, a short dark beak, shiny black eyes and a small raised cream-white tuft on top of its head. Exactly one badger and exactly one sparrow are in the scene. No other characters or animals appear. Locked-off static camera, no zoom, no pan. 24 fps, real-time speed. Close-up from inside: his profile and the inner stone sill in the foreground. His paw wipes a clear circle in the frost; through it, outside on the snowy sill, the shivering sparrow blinks. His eyes widen, ears rise, then he holds still. The window stays closed. Snow is visible only outside, blurred behind the frosted glass. The air inside the room is clear and still. No breath vapor is visible. All other objects keep their shape and position. No dialogue, no speech, no subtitles, no on-screen text.

**(d) Tek-kare yedeği:** Başlat `c04_ilk`; istem (c) + kapanıştan önce: The sparrow stays outside the glass the whole time.

**(e) Kabul:** Kuş camın DIŞINDA mı (cam ve taş çerçeve kuşla porsuk arasında mı)? Her karede tam bir kuş mu (silinen dairede "ikinci" kuş belirmiyor mu)? Kuş gözünü kırpıyor mu (canlı)? Kamera içeride mi (ön planda iç pervaz + porsuk profili)? Pencere kapalı mı? İç pervazda kar var mı? (Hayır) Porsuğun gözleri açılıp kulakları dikleşiyor mu?

**(f) YEDEK — ikiye böl (+1 klip, 10 kr):**
- Y1 (yüz + silme; kuş görünmez): Başlat `c04_ilk`, istem (c), yalnız eylem cümlesi değişir: His paw wipes a clear circle in the frost; behind it only a blurred dark shape is visible outside. His eyes widen, ears rise, then he holds still.
- Y2 (dairenin içinden kuş): ilk kare düzenlemesi `c04_son.png` açılır → `c04y2_ilk.png`: Same image. Change only: closer framing on the wiped circle of glass; the inner stone sill fills the bottom foreground, the badger's profile is a soft dark edge at the left. The sparrow outside on the snowy sill is the sharp subject. 16:9, no text or letters anywhere. Video: [STİL] [SERÇE] Exactly one sparrow is in the frame. No other characters or animals appear. [KAMERA] Close-up through a wiped circle in frosted glass, inner stone sill in the foreground. Outside on the snowy sill, the huddled sparrow shivers and slowly blinks twice, then holds still. The sparrow stays outside the glass. [KIŞ] [SABİT] [KAPANIŞ]

---

### Ç05 · 4,5 sn · içeriden, pencere AÇIK · ilk+son kare (görsel yönetmen ekledi) · EN RİSKLİ 3'TEN BİRİ
**Süreklilik:** Ateş küçük (kadraj dışı) · sepet boş · baston dizlerde (kadraj dışı) · kuş dış pervaz → porsuğun avucunda, içeride · pencere AÇIK · buz camda · porsuk sekide, pencereye uzanmış.
**Model:** Lite 8 sn (ana) · Omni 1.2 Flash **5 sn**. Pencerenin açılışı/kapanışı görüntüde YOK (ses: "klik", "tak").

**(a) İlk kare** → `c05_ilk.png` (düzenleme: `c04_son.png` açılır; + `c01_ilk.png`, `porsuk_sayfa.png`; 2 aday)
Same room, same props, same character design as the reference images. Change only: the window is now open inward, its frosted glass swung aside to the right edge of frame. Through the open round stone frame, outside is dark and blurred, nothing falling. The sparrow sits huddled in packed snow on the outer sill. The badger's two paws, bare silver-grey fur arms reaching from the bottom-left foreground over the inner stone sill, rest in the snow on either side of the sparrow. No snowflakes in the air, no snow on the inner sill. Keep the badger exactly as in the reference: silver-grey fur, notched left ear, moss green sleeveless vest with the mustard patch, bare grey fur arms. Keep the sparrow walnut-sized, with its cream-white head tuft. 16:9, no text or letters anywhere.

**(b) Son kare** → `c05_son.png` (düzenleme: `c05_ilk.png` açılır)
Same image. Change only: the badger's two paws are cupped together and pulled back inside over the inner stone sill toward the camera, holding the sparrow; only the sparrow's head and cream-white tuft show above his paws. A small hollow remains in the outer sill snow where the sparrow sat. 16:9, no text or letters anywhere.

**(c) Video** (Başlat `c05_ilk` · Bitir `c05_son`)
stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field. The old badger is an elderly badger with silver-grey fur, faded black and white face stripes, a small notch in his left ear and small dark brown eyes. He wears only a moss green knitted sleeveless vest with a mustard yellow stitched patch on the left chest; his arms are bare silver-grey fur. The sparrow is one tiny plump house sparrow the size of a walnut, small enough to fit in the badger's cupped paws, with light beige-brown feathers, brown-black streaked wings, a pale grey-beige chest, a short dark beak, shiny black eyes and a small raised cream-white tuft on top of its head. Exactly one badger and exactly one sparrow are in the scene. No other characters or animals appear. Locked-off static camera, no zoom, no pan. 24 fps, real-time speed. Close-up from inside, inner stone sill and his bare-fur arms in the foreground. Both paws gently scoop the sparrow from the sill snow and draw it inside over the inner sill toward the camera, cupped in his paws, then hold still. The window is open inward. Outside is dark and blurred, and nothing falls from the sky. Snow lies only as a packed layer on the outer sill. The air inside the room is clear and still. No breath vapor is visible. All other objects keep their shape and position. No dialogue, no speech, no subtitles, no on-screen text.

**(d) Tek-kare yedeği:** Başlat `c05_ilk`; istem (c) aynen.

**(e) Kabul:** Havada ya da odada kar tanesi var mı? (Hayır) Dışarıda yağış görünüyor mu? (Hayır) Pençe sayısı iki ve biçimleri bozulmuyor mu? Kuş sonunda avuçta ve içeride mi? Avuçtan yalnız baş + perçem mi taşıyor? Tam bir kuş mu (pervazda ikinci kuş kalmıyor mu)? Cam kanadı yerinde duruyor mu (kapanmıyor, bükülmüyor)?

**(f) YEDEK A — kuş zaten avuçta:** ilk kare `c05ya_ilk.png` (düzenleme: `c05_ilk.png` açılır): Same image. Change only: the badger's two paws are already cupped together around the sparrow, resting on the outer sill snow; only the sparrow's head and cream-white tuft show. 16:9, no text or letters anywhere. Bitir: `c05_son`. Video: (c) ile aynı, eylem cümlesi: His cupped paws, holding the sparrow, slowly draw back inside over the inner stone sill toward the camera, then hold still.
**YEDEK B (kredisiz):** kar içeri taşarsa sabit kamera temiz plaka kompoziti (kurgu): `c05_ilk`'in ilk karesinden kar bulunmayan pencere içi bölgesi maske ile klibin üstüne konur; yalnız titreme ölçümü temizse.

---

### Ç06 · 5,0 sn · alçak açı, ocak taşı · ilk+son kare (şef düzeltmesi 2)
**Süreklilik:** Ateş son alev → SÖNDÜ, köz · sepet boş · baston dizlerde (kadraj dışı) · kuş avuçta → ocak taşında, yalnız · pencere kapalı · porsuk sekiden ocağa eğik (yalnız pençeleri kadrajda) · kuş porsuğun ekranın SOLUNDA.

**(a) İlk kare** → `c06_ilk.png` (düzenleme: `c01_son.png` açılır; + `porsuk_sayfa.png`, `serce_sayfa.png`)
Same room, same props, same character design as the reference images. Change only: low-angle close-up of the flat hearthstone in front of the hearth. Foreground center: the badger's two paws cupped together just above the hearthstone, the sparrow sitting fluffed in them, only its head and cream-white tuft above his paws; his bare silver-grey fur forearms enter from the right edge. Behind, softly blurred: the hearth mouth with one log and one last small flame over red embers. Dim light: weak orange from the flame, cold blue from the right. Keep the badger exactly as in the reference: silver-grey fur, notched left ear, moss green sleeveless vest with the mustard patch, bare grey fur arms. Keep the sparrow walnut-sized, with its cream-white head tuft. 16:9, no text or letters anywhere.

**(b) Son kare** → `c06_son.png` (düzenleme: `c06_ilk.png` açılır)
Same image. Change only: the paws are gone from the frame; the sparrow sits alone on the hearthstone, fluffed into a round ball, eyes half closed; the flame is out, only dark red embers glow on the log; cold blue light settles over the sparrow. 16:9, no text or letters anywhere.

**(c) Video** (Başlat `c06_ilk` · Bitir `c06_son`)
stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field. The old badger is an elderly badger with silver-grey fur, faded black and white face stripes, a small notch in his left ear and small dark brown eyes. He wears only a moss green knitted sleeveless vest with a mustard yellow stitched patch on the left chest; his arms are bare silver-grey fur. The sparrow is one tiny plump house sparrow the size of a walnut, small enough to fit in the badger's cupped paws, with light beige-brown feathers, brown-black streaked wings, a pale grey-beige chest, a short dark beak, shiny black eyes and a small raised cream-white tuft on top of its head. Exactly one badger and exactly one sparrow are in the scene. No other characters or animals appear. Locked-off static camera, no zoom, no pan. 24 fps, real-time speed. Low-angle close-up; only his paws and forearms are in frame. The paws set the sparrow on the hearthstone and slide out to the right; the sparrow huddles and shivers as the last flame behind it shrinks out to red embers, then holds. The window stays closed. Snow is visible only outside, blurred behind the frosted glass. The air inside the room is clear and still. No breath vapor is visible. All other objects keep their shape and position. No dialogue, no speech, no subtitles, no on-screen text.

**(d) Tek-kare yedeği:** Başlat `c06_ilk`; istem (c) aynen.

**(e) Kabul:** Kuş ocak taşına bırakılıyor mu (düşmüyor, uçmuyor)? Pençeler kadrajdan sağa çıkıyor mu? Son karede alev yok, yalnız köz mü? Ateş büyüyor mu? (Hayır) Kuş titriyor ve gözleri arada açık mı (ölü gibi değil)? Tam bir kuş mu?

---

### Ç07 · 4,0 sn · omuz üstü, tünel ağzı · tek kare
**Süreklilik:** Ateş köz · sepet boş · baston dizlerde · kuş ocak taşında (kadraj dışı) · pencere kapalı (kadraj dışı) · tünel karla tıkalı · porsuk sekide, sol duvara dönük.
**Not:** Kamera güney yarıda, sekinin güneyinde, kuzey-batıya bakar. Ön planda sağda porsuğun başı ve omzu; tünel solda/orta-solda.

**(a) İlk kare** → `c07_ilk.png` (düzenleme: `c01_son.png` açılır; + `porsuk_sayfa.png`)
Same room, same props, same character design as the reference images. Change only: over-the-shoulder medium shot from the front-right of the room, looking toward the left wall. Right foreground, soft focus: the back of the seated badger's head and his shoulder in the vest, turned toward the left wall. Background center-left, sharp: the round tunnel mouth packed to the top with white snow, a fan of spilled snow on the floor below it. The room is almost dark: dark red ember glow from the hearth at the right, faint cold blue light; the packed snow reads pale blue-white. No bird. Keep the badger exactly as in the reference: silver-grey fur, notched left ear, moss green sleeveless vest with the mustard patch, bare grey fur arms. 16:9, no text or letters anywhere.

**(c) Video** (Başlat `c07_ilk`)
stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field. The old badger is an elderly badger with silver-grey fur, faded black and white face stripes, a small notch in his left ear and small dark brown eyes. He wears only a moss green knitted sleeveless vest with a mustard yellow stitched patch on the left chest; his arms are bare silver-grey fur. Exactly one badger is in the frame. No bird is in the frame. No other characters or animals appear. Locked-off static camera, no zoom, no pan. 24 fps, real-time speed. Over-the-shoulder shot toward the snow-packed tunnel mouth, almost dark. The badger stretches his head toward the tunnel and looks, then lowers his ears and slowly shakes his head, then holds still. The snow in the tunnel stays packed solid and does not move. The window stays closed. Snow is visible only outside, blurred behind the frosted glass. The air inside the room is clear and still. No breath vapor is visible. All other objects keep their shape and position. No dialogue, no speech, no subtitles, no on-screen text.

**(e) Kabul:** Tünel ağzı tavanına kadar karla dolu mu? Kar akıyor/yağıyor mu? (Hayır) Porsuk başını iki yana sallıyor ve kulaklarını indiriyor mu? Porsuk sağ ön planda, tünel solda mı (eksen doğru)? Kapı ya da ahşap nesne beliriyor mu? (Hayır) Son anda bakışı aşağı, boş sepet yönüne iniyor mu? (Senaryo: Ç07 sonu bakış sepete iner. Tutmazsa kurguda Ç09'a kesme yeterli.)

---

### Ç09 · 5,0 sn · köz seviyesi, ocak içi · tek kare (yedek: ilk+son) · (şef düzeltmesi 1: Ç08 yok)
**Süreklilik:** Ateş köz → hasır kısa parlama → köz · sepet pençelerde → közlerde → YANDI, kara pul/kül · baston dizlerde (kadraj dışı) · kuş ocak taşında (kadraj dışı) · porsuk sekiden ocağa eğik (yalnız pençeler).
**Karar:** Sepet sonunda "kara iskelet" değil, közlerin arasına çöken **kara pullar** olarak kalır; Ç12-Ç13'te parçaların yanında ikinci bir kara biçim olmaz (kopya/morf karışıklığı önlenir).

**(a) İlk kare** → `c09_ilk.png` (düzenleme: `c06_son.png` açılır; + `c01_ilk.png`, `nesne_sayfa_v2.png`)
Same room, same props, same character design as the reference images. Change only: close-up inside the hearth at ember level, the same smooth round dark hearth stones. Dark red embers and the charred log fill the bottom of the frame. The badger's two paws, bare silver-grey fur forearms entering from the top right, hold the empty round straw basket just above the embers, about to set it down. Almost dark: ember glow from below, faint cold blue edge light from the right. No flames, no bird. Keep the badger exactly as in the reference: silver-grey fur, notched left ear, moss green sleeveless vest with the mustard patch, bare grey fur arms. 16:9, no text or letters anywhere.

**(c) Video** (Başlat `c09_ilk`)
stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field. The old badger is an elderly badger with silver-grey fur, faded black and white face stripes, a small notch in his left ear and small dark brown eyes. He wears only a moss green knitted sleeveless vest with a mustard yellow stitched patch on the left chest; his arms are bare silver-grey fur. Exactly one badger is in the frame. No bird is in the frame. No other characters or animals appear. Locked-off static camera, no zoom, no pan. 24 fps, real-time speed. Ember-level close-up inside the hearth. His paws set the empty straw basket on the embers and draw back out of frame. The straw flares bright for a moment, then quickly darkens and collapses into black flakes among the embers. The window stays closed. Snow is visible only outside, blurred behind the frosted glass. The air inside the room is clear and still. No breath vapor is visible. All other objects keep their shape and position. No dialogue, no speech, no subtitles, no on-screen text.

**(e) Kabul:** Sepet tek ve boş mu? Pençeler sepeti bırakıp kadrajdan çıkıyor mu? Hasır bir kez parlayıp sönüyor mu (iki yönlü ateş hareketi görünüyor mu)? Alev ocak ağzını taşıyor mu? (Hayır) Son karede alev yok, yalnız köz ve kara pullar mı? Sepet bütün olarak duruyor mu? (Hayır, çökmüş olmalı)

**(f) YEDEK — ilk+son kare (tutuşma ve sönüş iki kareyle sabitlenir):**
- `c09y_ilk.png` (düzenleme: `c09_ilk.png` açılır): Same image. Change only: the paws are gone; the empty straw basket sits on the embers, caught in one bright orange flare that lights the hearth stones. 16:9, no text or letters anywhere.
- `c09y_son.png` (düzenleme: `c09_ilk.png` açılır): Same image. Change only: the paws and the basket are gone; only dark red embers, the charred log and a few black flakes remain; almost dark. 16:9, no text or letters anywhere.
- Video (Başlat `c09y_ilk` · Bitir `c09y_son`): (c) ile aynı, eylem cümlesi: The burning straw basket flares bright for a moment, then quickly darkens and collapses into black flakes among the embers, then all holds still. (Pençe hareketi feda edilir; Ç07 sonundaki bakış + bu parlama "sepeti o koydu"yu taşır.)

---

### Ç10 · 5,0 sn · yüz yakını · tek kare (YENİDEN ÜRETİM; v1 klibi kullanılmaz)
**Süreklilik:** Ateş köz · sepet yandı · baston dizlerde, topuz ve papatya alt kenarda · kuş ocak taşında (kadraj dışı, ekranın SOLUNDA) · pencere kapalı · porsuk sekide.

**(a) İlk kare** → `c10_ilk.png` (düzenleme: `c01_son.png` açılır; + `porsuk_sayfa.png`, `nesne_sayfa_v2.png`)
Same room, same props, same character design as the reference images. Change only: close-up of the seated badger's face and upper chest, his body turned slightly toward screen left. The room is almost dark: dark red ember glow from below and from the left, a thin cold blue rim light from the window at upper right; his eyes and white face band stay clearly readable. His eyes are lowered to the walking stick across his knees; at the bottom edge of the frame the round knob and the carved daisy, sharp. Serious, gentle expression, mouth closed, no smile. Plain dark earthen wall behind him. Keep the badger exactly as in the reference: silver-grey fur, notched left ear, moss green sleeveless vest with the mustard patch, bare grey fur arms. 16:9, no text or letters anywhere.

**(c) Video** (Başlat `c10_ilk`)
stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field. The old badger is an elderly badger with silver-grey fur, faded black and white face stripes, a small notch in his left ear and small dark brown eyes. He wears only a moss green knitted sleeveless vest with a mustard yellow stitched patch on the left chest; his arms are bare silver-grey fur. Exactly one badger is in the frame. No bird is in the frame. No other characters or animals appear. Locked-off static camera, no zoom, no pan. 24 fps, real-time speed. Close-up, ember glow below, blue rim light. He looks down at the stick on his knees, raises his eyes toward screen left, then closes his eyes and bows his head slightly. Serious and gentle, mouth closed. Then holds. The window stays closed. Snow is visible only outside, blurred behind the frosted glass. The air inside the room is clear and still. No breath vapor is visible. All other objects keep their shape and position. No dialogue, no speech, no subtitles, no on-screen text.

**(e) Kabul:** Arka planda koltuk ya da ahşap mobilya var mı? (Hayır) Porsuk gülümsüyor mu? (Hayır) Bakış önce aşağı (baston), sonra ekranın SOLUNA mı gidiyor? Gözler kapanıyor ve baş hafifçe eğiliyor mu? Yüz tam siyaha düşüyor mu? (Hayır) Papatya alt kenarda görünüyor mu?
**Sadeleştirme (iki kez tutmazsa):** eylem: He looks down at the stick on his knees, then slowly closes his eyes and bows his head. (Kuşa bakış Ç06'nın kesmesiyle zaten kurulu.)

---

### Ç11 · 4,0 sn · göğüs + pençeler + diz · ilk+son kare · EN RİSKLİ ÇEKİM
**Süreklilik:** Ateş köz · baston BÜTÜN → İKİ PARÇA, topuzlu parça ekranın solundaki pençede · kuş ocak taşında (kadraj dışı) · pencere kapalı · porsuk sekide.
**Model:** Lite 8 sn (ana) · Omni 1.2 Flash **4 sn** (eylem ~2-3 sn + 1).

**(a) İlk kare** → `c11_ilk.png` (düzenleme: `c10_ilk.png` açılır; + `nesne_sayfa_v2.png`, `porsuk_sayfa.png`; 2 aday)
Same room, same props, same character design as the reference images. Change only: close-up of the seated badger's chest, both paws and one knee; his face is above the frame, the vest and the mustard patch visible at the top. The walking stick, whole and unbroken, lies horizontally across his knee, its middle on the knee, gripped in both closed paws, one paw on each side of the knee; the round knob and carved daisy next to the paw on screen left. Almost dark: ember glow from the lower left, blue rim light from the upper right. Keep the badger exactly as in the reference: silver-grey fur, notched left ear, moss green sleeveless vest with the mustard patch, bare grey fur arms. 16:9, no text or letters anywhere.

**(b) Son kare** → `c11_son.png` (düzenleme: `c11_ilk.png` açılır)
Same image. Change only: the stick is snapped in the middle into exactly two pieces, one piece in each closed paw, held slightly apart above the knee, the broken ends showing pale splinters; the knob piece with the carved daisy is in the paw on screen left. Both pieces keep the same thickness and color. 16:9, no text or letters anywhere.

**(c) Video** (Başlat `c11_ilk` · Bitir `c11_son`)
stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field. The old badger is an elderly badger with silver-grey fur, faded black and white face stripes, a small notch in his left ear and small dark brown eyes. He wears only a moss green knitted sleeveless vest with a mustard yellow stitched patch on the left chest; his arms are bare silver-grey fur. Exactly one badger is in the frame. No bird is in the frame. No other characters or animals appear. Locked-off static camera, no zoom, no pan. 24 fps, real-time speed. Close-up of his chest, paws and knee. With one quick press of both closed paws he snaps the whole walking stick in two over his knee, then holds the two pieces still. The wood stays rigid and never bends. The window stays closed. Snow is visible only outside, blurred behind the frosted glass. The air inside the room is clear and still. No breath vapor is visible. No dialogue, no speech, no subtitles, no on-screen text.

**(d) Tek-kare yedeği:** Başlat `c11_ilk`; istem (c) + kapanıştan önce: He ends with exactly two pieces, one in each paw, pale splinters at the broken ends.

**(e) Kabul:** Baston kırılmadan önce lastik gibi bükülüyor mu? (Hayır) Sonunda tam iki parça mı var (üçüncü parça yok, parça kaybolmuyor)? Topuzlu parça ekranın solundaki pençede mi? Kırık uçlarda açık renk kıymık var mı? Pençeler eriyor, parmak sayısı değişiyor mu? (Hayır) Kolda kumaş/yen var mı? (Hayır) Kırılma tek, ani bir hareket mi?

**(f) YEDEK A — daha yakın kadraj:** `c11ya_ilk.png` / `c11ya_son.png`: `c11_ilk` / `c11_son` açılır: Same image. Change only: tighter framing on the knee, the stick and the two closed paws only; the vest is out of frame. 16:9, no text or letters anywhere. Video istemi (c) aynen; "Close-up of his chest, paws and knee" yerine "Extreme close-up of his knee, the stick and his two paws".
**YEDEK B (kredisiz):** onaylı `c11_ilk` → 2 karelik kesme → `c11_son`, üstünde ÇAT sesi; iki kareye hafif Ken Burns (≤%3 büyütme). Kırılma yine görüntüde (önce bütün, sonra kırık).

---

### Ç12 · 3,5 sn · köz seviyesi (Ç09 ile aynı açı) · ilk+son kare
**Süreklilik:** Ateş köz (Ç09'un kara pulları közlerin arasında) + baston parçaları · baston pençelerde → közlerde · kuş ocak taşında (kadraj dışı) · porsuk ocak önünde ayakta, eğik (yalnız pençeler).
**Aynı açı zinciri:** Ç12'nin SON karesi = Ç13'ün İLK karesi (aynı dosya, `c12_son.png`). Ç12 klibi Bitir karesine tam varmazsa Ç13 yine `c12_son.png`'den başlar; Ç12 klibi son net karesinden kırpılır.
**Üretim sırası:** önce son kare (parçaların yeri sabitlenir), sonra ilk kare ondan türetilir.

**(b) Son kare** → `c12_son.png` (düzenleme: `c09_ilk.png` açılır; + `nesne_sayfa_v2.png`)
Same room, same props as the reference images. Change only: the paws and the basket are gone. The walking stick from the reference lies on the embers broken into exactly two pieces, side by side, a small gap between their pale splintered ends: the knob piece on the left, its round knob in the center of the frame with the carved daisy facing the camera, sharp; the plain piece on the right. A few black flakes among the embers; only dark red embers glow, no flames yet. 16:9, no text or letters anywhere.

**(a) İlk kare** → `c12_ilk.png` (düzenleme: `c12_son.png` açılır; + `porsuk_sayfa.png`)
Same image. Change only: the two broken stick pieces are lifted a little above the embers, each held in one of the badger's paws entering from the top right, bare silver-grey fur forearms; the knob piece stays on the left, the carved daisy clearly visible. Keep the badger exactly as in the reference: silver-grey fur, notched left ear, moss green sleeveless vest with the mustard patch, bare grey fur arms. 16:9, no text or letters anywhere.

**(c) Video** (Başlat `c12_ilk` · Bitir `c12_son`)
stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field. The old badger is an elderly badger with silver-grey fur, faded black and white face stripes, a small notch in his left ear and small dark brown eyes. He wears only a moss green knitted sleeveless vest with a mustard yellow stitched patch on the left chest; his arms are bare silver-grey fur. Exactly one badger is in the frame. No bird is in the frame. No other characters or animals appear. Locked-off static camera, no zoom, no pan. 24 fps, real-time speed. Ember-level close-up inside the hearth. His paws let go of the two broken stick pieces, which drop onto the embers, and the paws draw out of frame, then all holds still. The two wooden pieces keep their shape; the carved daisy stays carved wood. The window stays closed. Snow is visible only outside, blurred behind the frosted glass. The air inside the room is clear and still. No breath vapor is visible. All other objects keep their shape and position. No dialogue, no speech, no subtitles, no on-screen text.

**(d) Tek-kare yedeği:** Başlat `c12_ilk`; istem (c) + kapanıştan önce: The knob piece lands on the left with its carved daisy facing the camera.

**(e) Kabul:** Tam iki parça mı düşüyor? Papatya kameraya dönük ve net mi? Parçalar düştükten sonra yuvarlanıp kadrajdan çıkıyor mu? (Hayır) Pençeler kadrajdan çıkıyor mu? Son kare `c12_son` ile örtüşüyor mu (parça yerleri)? Ocak taşları Ç09'dakiyle aynı mı?

---

### Ç13 · 4,5 sn · köz seviyesi (Ç12 ile aynı kadraj) · ilk+son kare · YENİDEN ÜRETİM (şef kararı: v1 s07 klibi kullanılmaz)
**Süreklilik:** Ateş köz → GÜR · baston iki parça, yanıyor ama biçimini koruyor · kuş ocak taşında (kadraj dışı) · porsuk ocak önünde (kadraj dışı).

**(a) İlk kare** = `c12_son.png` (aynı dosya; yeni görsel üretilmez).

**(b) Son kare** → `c13_son.png` (düzenleme: `c12_son.png` açılır)
Same image. Change only: a big warm bright fire now fills the hearth mouth and the stones glow warm orange; the two broken stick pieces are still clearly two separate wooden pieces in the same places, their edges blackened, flames rising around and behind them; the knob piece stays in the center with its carved daisy still readable as carved wood, lit orange by the fire. The flames stay inside the hearth. 16:9, no text or letters anywhere.

**(c) Video** (Başlat `c12_son` · Bitir `c13_son`)
stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field. No characters or animals are in the frame. No bird is in the frame. Locked-off static camera, no zoom, no pan. 24 fps, real-time speed. Ember-level close-up inside the hearth. The two broken stick pieces on the embers catch fire; warm flames grow quickly and fill the hearth mouth, then the fire burns steadily. The two wooden pieces keep their shape; the carved daisy stays carved wood. The window stays closed. Snow is visible only outside, blurred behind the frosted glass. The air inside the room is clear and still. No breath vapor is visible. All other objects keep their shape and position. No dialogue, no speech, no subtitles, no on-screen text.

**(d) Tek-kare yedeği:** Başlat `c12_son`; istem (c) aynen.

**(e) Kabul:** Alev büyüyor mu (sönmüyor)? Alev ocak ağzını taşıyor mu? (Hayır) Her karede tam iki ahşap parça seçiliyor mu? Parçalardan biri kömür demetine/başka nesneye dönüşüyor mu? (Hayır) Papatya oyma ahşap olarak mı kalıyor (parlayan/turuncu çiçeğe dönüşmüyor)? Parçalar yer değiştiriyor mu? (Hayır) Işık sıcak turuncuya dönüyor mu?
**Kare denetimi notu:** v1'de morf 2,8 sn'de başladı; bu klipte 2-4 sn aralığı tam kare hızında incelenmeli.

---

### Ç14 · 5,0 sn · alçak açı, ocak taşı (Ç06 ile aynı açı) · tek kare
**Süreklilik:** Ateş GÜR · kuş ocak taşında, canlanıyor · porsuk ocak önünde (kadraj dışı) · pencere kapalı (kadraj dışı).

**(a) İlk kare** → `c14_ilk.png` (düzenleme: `c06_son.png` açılır; + `serce_sayfa.png`)
Same image. Change only: warm flickering orange firelight now fills the frame and the blue light is gone; behind the sparrow, softly blurred, the hearth is full of a big bright fire; the charred log is replaced by burning wood. The sparrow sits on the hearthstone fluffed into a ball, eyes closed. Keep the sparrow walnut-sized, with its cream-white head tuft. 16:9, no text or letters anywhere.

**(c) Video** (Başlat `c14_ilk`)
stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field. The sparrow is one tiny plump house sparrow the size of a walnut, small enough to fit in the badger's cupped paws, with light beige-brown feathers, brown-black streaked wings, a pale grey-beige chest, a short dark beak, shiny black eyes and a small raised cream-white tuft on top of its head. Exactly one sparrow is in the frame. The badger stays out of frame. No other characters or animals appear. Locked-off static camera, no zoom, no pan. 24 fps, real-time speed. Low-angle close-up, warm firelight. The sparrow stops shivering, opens its eyes, puffs up and shakes its whole body like a wet puppy; its cream tuft is left sticking straight up, then it holds still. The sparrow stays on the hearthstone. The window stays closed. Snow is visible only outside, blurred behind the frosted glass. The air inside the room is clear and still. No breath vapor is visible. All other objects keep their shape and position. No dialogue, no speech, no subtitles, no on-screen text.

**(e) Kabul:** Silkelenme sırasında kuş ikiye bölünüyor/çoğalıyor mu? (Hayır) Kuş uçuyor mu? (Hayır) Perçem sonunda dik mi? Gözler açık mı? Boyu Ç06'dakiyle aynı mı? Işık sıcak turuncu mu?

---

### Ç15 · 6,0 sn · orta plan (Ç01'den yakın) · ilk+son kare
**Süreklilik:** Ateş gür · baston YOK, sepet YOK · kuş ocak taşında (ekranın SOLUNDA) · pencere kapalı · buz camda → köşelere çekilmiş · porsuk ayakta, sekiye tutunmuş → sekide, kuşa gülümsüyor. Geçiş: sonda ~1 sn çapraz geçiş Ç16'ya.

**(a) İlk kare** → `c15_ilk.png` (düzenleme: `c01_ilk.png` açılır; + `porsuk_sayfa.png`, `c14_ilk.png`)
Same room, same props, same character design as the reference images. Change only: medium shot, closer than this image: the bench center-right, the window at upper right, the hearthstone with the sparrow at the left edge and the big fire partly visible at the left. Warm flickering orange firelight fills the room; blue remains only in the window. The badger stands in front of the bench with no walking stick, bent double, knees trembling, his right paw gripping the edge of the bench, his other paw empty. The sparrow sits plump and upright on the hearthstone, its tuft standing up. The window glass is still covered with frost flowers. No basket anywhere. Keep the badger exactly as in the reference: silver-grey fur, notched left ear, moss green sleeveless vest with the mustard patch, bare grey fur arms. Keep the sparrow walnut-sized, with its cream-white head tuft. 16:9, no text or letters anywhere.

**(b) Son kare** → `c15_son.png` (düzenleme: `c15_ilk.png` açılır)
Same image. Change only: the badger now sits on the cushion, paws empty in his lap, head turned to screen left toward the sparrow, a small closed-mouth smile; the window glass is clear, frost only in its corners, a few water drops running down. 16:9, no text or letters anywhere.

**(c) Video** (Başlat `c15_ilk` · Bitir `c15_son`)
stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field. The old badger is an elderly badger with silver-grey fur, faded black and white face stripes, a small notch in his left ear and small dark brown eyes. He wears only a moss green knitted sleeveless vest with a mustard yellow stitched patch on the left chest; his arms are bare silver-grey fur. The sparrow is one tiny plump house sparrow the size of a walnut, small enough to fit in the badger's cupped paws, with light beige-brown feathers, brown-black streaked wings, a pale grey-beige chest, a short dark beak, shiny black eyes and a small raised cream-white tuft on top of its head. Exactly one badger and exactly one sparrow are in the scene. No other characters or animals appear. Locked-off static camera, no zoom, no pan. 24 fps, real-time speed. Medium shot, warm firelight. Gripping the bench, the badger lowers himself onto the cushion on trembling knees, turns his head left to the sparrow and smiles, mouth closed. Behind him the window frost melts back to the corners. The window stays closed. Snow is visible only outside, blurred behind the frosted glass. The air inside the room is clear and still. No breath vapor is visible. All other objects keep their shape and position. No dialogue, no speech, no subtitles, no on-screen text.

**(d) Tek-kare yedeği:** Başlat `c15_ilk`; istem (c) aynen.

**(e) Kabul:** Porsuğun elinde ya da odada baston var mı? (Hayır) Sepet var mı? (Hayır) Oturma sekiye tutunarak, zorlanarak mı (düşme/sıçrama yok)? Baş ekranın SOLUNA, kuşa dönüyor mu? Gülümseme küçük ve ağız kapalı mı? Buz kenarlara çekiliyor mu? Kuş ocak taşında yerinde kalıyor mu, tek mi?

**(f) YEDEK — buz erimesi tutmazsa:** Önce (c)'yi buz cümlesi olmadan dene (eylem: Gripping the bench, the badger lowers himself onto the cushion on trembling knees, turns his head left to the sparrow and smiles, mouth closed.); Bitir yuvası yine `c15_son` (temiz cam). Cam hâlâ sıçrıyorsa ayrı cam yakını (+10 kr, 3 sn kullanım):
- `c15c_ilk.png` (düzenleme: `c04_ilk.png` açılır): Same image. Change only: the badger is gone from the foreground; only the inner stone sill and the closed frosted window fill the frame; warm orange firelight glows on the frost and the stone. 16:9, no text or letters anywhere.
- Video: [STİL] No characters or animals are in the frame. No bird is in the frame. [KAMERA] Close-up of the closed frosted window from inside, warm orange firelight. The frost flowers slowly melt back toward the corners and a few drops run down the glass, then hold. [KIŞ] [SABİT] [KAPANIŞ]

---

### Ç16 · 4,0 sn · içeriden pencere, AÇIK, bahar (Ç05 kadrajı) · tek kare
**Süreklilik:** Ateş küçük, sakin (kadraj dışı) · yeni dal iç pervazdan odaya uzanıyor → aşağı kayıp kadrajdan çıkıyor · kuş iç pervazda · pencere AÇIK · buz yok · tünel açık (kadraj dışı) · porsuk sekide (kadraj dışı). Önünde ~1 sn çapraz geçiş.
**Karar:** Papatyalı uç YUKARIDA, iç pervazın üstünde; dalın gövdesi aşağı, odaya doğru eğik. Serçe papatyalı ucun yanında. Dal kayınca gövdesi önde iner → Ç17'de papatya yukarıda kalır.

**(a) İlk kare** → `c16_ilk.png` (düzenleme: `c05_ilk.png` açılır; + `serce_sayfa.png`, `nesne_sayfa_v2.png`)
Same room, same props, same character design as the reference images. Change only: it is a spring day. The window is open inward, the clear glass swung aside, no frost, no snow anywhere; outside are blurred fresh green leaves in soft golden sunlight. The badger's paws are gone. A long straight fresh branch, pale green-cream with peeled bark, lies across the inner stone sill, its top end with a small fork and a fresh white daisy resting on the sill, its long body sloping down into the room and out of the bottom-left of the frame. The sparrow, sleek and upright, stands on the inner sill right beside the daisy end. Warm golden-green daylight, a few floating dust motes. Keep the sparrow walnut-sized, with its cream-white head tuft. 16:9, no text or letters anywhere.

**(c) Video** (Başlat `c16_ilk`)
stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field. The sparrow is one tiny plump house sparrow the size of a walnut, small enough to fit in the badger's cupped paws, with light beige-brown feathers, brown-black streaked wings, a pale grey-beige chest, a short dark beak, shiny black eyes and a small raised cream-white tuft on top of its head. Exactly one sparrow is in the frame. The badger stays out of frame. No other characters or animals appear. Locked-off static camera, no zoom, no pan. 24 fps, real-time speed. Close-up of the open window from inside, spring light. The sparrow gives the branch end one last push with its beak; the branch slides off the inner sill and down out of frame, and the sparrow looks down after it, then holds still. The sparrow stays on the sill. The window is open. Outside are blurred fresh green leaves in soft sunlight. The air inside the room is clear and still. All other objects keep their shape and position. No dialogue, no speech, no subtitles, no on-screen text.

**(e) Kabul:** Kuş pervazda kalıyor mu (uçmuyor)? Tam bir kuş mu? Dal tek ve düz mü, kayarken bükülüyor mu? (Hayır) Papatya dalda kalıyor mu? Kar/buz var mı? (Hayır) Kuş sonunda aşağı (odaya) bakıyor mu?

**(f) YEDEK — dal pervazda kalır:** Başlat `c16_ilk`; (c) ile aynı, eylem cümlesi: The sparrow nudges the branch end once with its beak, then turns its head and looks down into the room, then holds still. ("Tok" sesi kurguda Ç17 başına kayar.)

---

### Ç17 · 5,5 sn · ANA GENİŞ PLANIN AYNISI, bahar · ilk+son kare
**Süreklilik:** Ateş küçük, sakin · eski baston yok · yeni dal porsuğun sağ pençesinde, dik, papatya tepede · sepet yok · kuş iç pervazda (ekranın SAĞ ÜSTÜNDE) · pencere AÇIK · buz yok · tünel açık, altın ışık · porsuk sekide → ayakta. Son 0,5 sn kararma (kurgu).

**(a0) Ara kare** → `c17_ara.png` (düzenleme adım 1: `c01_ilk.png` açılır)
Same image. Change only the light and the season: a spring day; the round window is open inward with clear glass, blurred fresh green leaves and soft sunlight outside, no frost; the tunnel mouth on the left is open and empty, golden daylight streaming in from it, no snow anywhere in the room; warm golden-green daylight with a few floating dust motes; a small calm fire in the hearth. Camera, room, bench, rug, hearth and the badger's position stay exactly the same. 16:9, no text or letters anywhere.

**(a) İlk kare** → `c17_ilk.png` (düzenleme adım 2: `c17_ara.png` açılır; + `serce_sayfa.png`, `nesne_sayfa_v2.png`)
Same image. Change only the props and the pose: the straw basket is gone; the carved walking stick is gone; the badger sits on the cushion, his right paw resting on top of the long straight fresh branch standing upright beside him, the small fork with the fresh white daisy at its top; the sparrow, sleek and upright, stands on the inner stone sill of the open window. Keep the badger exactly as in the reference: silver-grey fur, notched left ear, moss green sleeveless vest with the mustard patch, bare grey fur arms. Keep the sparrow walnut-sized, with its cream-white head tuft. 16:9, no text or letters anywhere.

**(b) Son kare** → `c17_son.png` (düzenleme: `c17_ilk.png` açılır)
Same image. Change only: the badger now stands in front of the bench leaning on the upright branch with his right paw, less bent than before, head raised toward the sparrow on the window sill at upper right, a small closed-mouth smile. 16:9, no text or letters anywhere.

**(c) Video** (Başlat `c17_ilk` · Bitir `c17_son`)
stylized 3D animated film, soft rounded shapes, soft fur and feathers, matte handcrafted textures, motivated practical lighting, muted earthy palette, 35mm lens, shallow depth of field. The old badger is an elderly badger with silver-grey fur, faded black and white face stripes, a small notch in his left ear and small dark brown eyes. He wears only a moss green knitted sleeveless vest with a mustard yellow stitched patch on the left chest; his arms are bare silver-grey fur. The sparrow is one tiny plump house sparrow the size of a walnut, small enough to fit in the badger's cupped paws, with light beige-brown feathers, brown-black streaked wings, a pale grey-beige chest, a short dark beak, shiny black eyes and a small raised cream-white tuft on top of its head. Exactly one badger and exactly one sparrow are in the scene. No other characters or animals appear. Locked-off static camera, no zoom, no pan. 24 fps, real-time speed. Wide shot, golden spring light. Leaning on the new branch, the badger slowly stands up from the bench, raises his head to the sparrow on the window sill and smiles, mouth closed, then holds still. The sparrow stays on the sill. The window is open. Outside are blurred fresh green leaves in soft sunlight. The air inside the room is clear and still. All other objects keep their shape and position. No dialogue, no speech, no subtitles, no on-screen text.

**(d) Tek-kare yedeği:** Başlat `c17_ilk`; istem (c) aynen.

**(e) Kabul:** `c01_ilk` ile %50 bindirmede ocak, seki, pencere, tünel, kilim aynı yerde mi? Odada kar ya da buz var mı? (Hayır) Sepet ve oyma baston yok mu? Dal düz, tek ve papatya tepede mi? Kuş pervazda kalıyor mu (uçmuyor), tek mi? Porsuk dala dayanarak kalkıyor mu? Baş ekranın sağ üstüne (kuşa) kalkıyor mu?

---

## 5. Riskli çekimler ve kolay alternatifler (özet)
| Çekim | Risk | Ana önlem | Kolay alternatif |
|---|---|---|---|
| Ç11 | Bükülen baston, parça çoğalması, pençe bozulması | ilk+son, tek ani hareket, "rigid" | Omni 4 sn → Yedek A yakın kadraj → Yedek B kredisiz 2 kare kesme + ÇAT |
| Ç05 | El-nesne etkileşimi, kar odaya taşar | ilk+son, dışarısı koyu, yağış yok | Omni 5 sn → Yedek A kuş zaten avuçta → Yedek B temiz plaka |
| Ç04 | Kuş camın içinde okunur / ikinci kuş | ilk+son, ilk karede gölge zaten var, iç pervaz ön planda | Omni 7 sn → ikiye böl (Y1 + Y2) |
| Ç09 | İki yönlü ateş hareketi + pençe | sepet közlere yakın başlar | ilk+son: parlama → kül (pençe feda) |
| Ç15 | Oturma + buz erimesi aynı anda | ilk+son (son: temiz cam) | buz cümlesiz dene; olmazsa ayrı cam yakını (+10) |
| Ç16 | Dalın kayıp inmesi | papatyalı uç pervazda, kısa yol | dal kalır, kuş dürtüp aşağı bakar |
| Ç13 | Papatya parlayan çiçeğe, parça kömür demetine morf (v1'de 2,8 sn) | ilk+son, "keep their shape / stays carved wood" | yalnız ilk ~2,5 sn + Ç14'e kesme; ya da daha küçük alevle yeniden üret (flames grow steadily) |
| Ç06 | Bırakma + sönme aynı anda | ilk+son | tek kare; sönmezse kurguda Ç06 son karesine 0,5 sn bindirme |
| Ç14 | Silkelenmede kopya/morf kuş | sayım cümlesi, kuş yerinde | yalnız göz açma + kabarma (silkeleme sesle) |
| Ç01 | Oturma hareketinde baston kayması | ilk+son | tek kare (c) |
| Ç07 | Yeni açı (omuz üstü) geniş plandan türetilemeyebilir | 2 aday | porsuk başı sağ kenarda siluet, tünel net |

---

## 6. Üretim sırası

**(1) Nesne sayfası:** `gorseller\v2\nesne_sayfa_v2.png` → onay (sade baston: düz bal rengi, yuvarlak topuzda tek oyma papatya).

**(2) Ana geniş plan:** `c01_ilk.png` (2 aday) → **ONAY KAPISI**. Onaysız hiçbir türetme yapılmaz.

**(3) Türetilen ilk kareler (Ç02 → Ç17):** c02_ilk, c03_ilk, c04_ilk (2 aday), c05_ilk (2 aday; c04_son gerekir, bu yüzden c04_son c05'ten önce), c06_ilk, c07_ilk (2 aday), c09_ilk (c06_son'dan; c06_son önce), c10_ilk, c11_ilk (2 aday), c12_ilk (önce c12_son üretilir; c12_son aynı zamanda Ç13'ün ilk karesi), c14_ilk (c06_son'dan), c15_ilk, c16_ilk (c05_ilk'ten), c17_ara → c17_ilk.
Pratik sıra (bağımlılıklarla): c01_ilk → c01_son → c02 → c03 → c04_ilk → c04_son → c05_ilk → c06_ilk → c06_son → c07 → c09 → c10 → c11_ilk → c12_son → c12_ilk → c14 → c15_ilk → c16 → c17_ara → c17_ilk.

**(4) Son kareler:** c01_son, c04_son, c05_son, c06_son, c11_son, c12_son (= Ç13 ilk), c13_son, c15_son, c17_son.

**(5) Kare animatiği** (önce bu; anlaşılırlık testi geçmeden video kredisi harcanmaz). İlk+son çekimlerde süre ikiye bölünür (ilk kare ilk yarı, son kare ikinci yarı).

| Çekim | Görsel(ler) | Süre (sn) |
|---|---|---|
| Ç01 | gorseller\v2\c01_ilk.png → c01_son.png | 5,5 (2,5 + 3,0) |
| Ç02 | gorseller\v2\c02_ilk.png | 5,0 |
| Ç03 | gorseller\v2\c03_ilk.png | 4,5 |
| Ç04 | gorseller\v2\c04_ilk.png → c04_son.png | 6,0 (2,5 + 3,5) |
| Ç05 | gorseller\v2\c05_ilk.png → c05_son.png | 4,5 (2,0 + 2,5) |
| Ç06 | gorseller\v2\c06_ilk.png → c06_son.png | 5,0 (2,0 + 3,0) |
| Ç07 | gorseller\v2\c07_ilk.png | 4,0 |
| Ç09 | gorseller\v2\c09_ilk.png | 5,0 |
| Ç10 | gorseller\v2\c10_ilk.png | 5,0 |
| Ç11 | gorseller\v2\c11_ilk.png → c11_son.png | 4,0 (2,0 + 2,0) |
| Ç12 | gorseller\v2\c12_ilk.png → c12_son.png | 3,5 (1,5 + 2,0) |
| Ç13 | gorseller\v2\c12_son.png → c13_son.png | 4,5 (2,0 + 2,5) |
| Ç14 | gorseller\v2\c14_ilk.png | 5,0 |
| Ç15 | gorseller\v2\c15_ilk.png → c15_son.png | 6,0 (2,5 + 3,5) |
| Ç16 | gorseller\v2\c16_ilk.png | 4,0 |
| Ç17 | gorseller\v2\c17_ilk.png → c17_son.png | 5,5 (2,5 + 3,0; son 0,5 kararma) |
| **Toplam** | | **77,0** |

**(6) Klipler** (tek tek, her biri denetlenir): önce Ç01 (stil/hareket testi ve Lite ilk+son kipinin ilk denemesi), sonra riskliler Ç11 → Ç05 → Ç04 → Ç09 → Ç15 → Ç16, sonra kalanlar Ç02, Ç03, Ç06, Ç07, Ç10, Ç12 → Ç13 (aynı kadraj, ardışık), Ç14, Ç17.

**Sayılar:** Yeni görsel (yedekler hariç): 1 sayfa + 15 ilk kare + 1 ara kare (c17_ara) + 9 son kare = **26** (riskli çekimlerin 2. adaylarıyla ~31). Ç13'ün ilk karesi c12_son ile ortak, ayrıca sayılmadı. Klip: **16** yeni Lite (160 kr), 9'u ilk+son kare. Omni yedekleri: Ç04 7 sn 21 kr, Ç05 5 sn 15 kr, Ç11 4 sn 12 kr.
