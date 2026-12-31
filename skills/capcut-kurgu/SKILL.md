---
name: capcut-kurgu
description: Klipleri ve sesleri yerelde ffmpeg ile birleştirirken, klip ve film denetimi yaparken, timeline.json hazırlarken ya da kullanıcı isterse CapCut masaüstü taslağı oluştururken KULLAN.
---

# Yerel Kurgu + Denetim

Kurgu ffmpeg/Python ile yapılır. CapCut Online kullanılmaz; masaüstü taslağı yalnız kullanıcı isterse. Araçlar `~/.claude/tools/`.

## 1) Klip denetimi
```
python klip_denetim.py klip klipler/s01.mp4        5 fps şerit + ilk/son kare
python klip_denetim.py titreme klipler/s01.mp4
python klip_denetim.py kesme klipler/s01.mp4 klipler/s02.mp4 --a-bitis 5.5 --b-baslangic 0.4
```
- 1 fps ile karar verme. Yüz görünen çekimde ayrıca 12 fps yüz kırpımı: konuşur gibi ağız oynaması ret.
- Bak: karakter rengi/kıyafeti ve sayısı, boy oranı, hikaye nesnesi, yazı/logo, el/yüz bozulması, ışık, engelin (cam, kapı) hangi tarafı.
- Karar `qc/qc_rapor.md`'ye kare numarasıyla: GEÇ / KIRP / YENİDEN ÜRET.
- Hikayeyi taşıyan eylemi kırpma; bildir. Kırpma noktasını tam kare hızında seç.
- ffmpeg `fps=` süzgeci kareyi yarım aralık geç alır (1 fps'de 0,5 sn); şerit çıkarırken `fps=1:round=up` yaz.

### Kodla eklenen ve boyanan şeyler (25 Aralık onarımından)
- Eklenen iz, yaprak ya da eşyanın nedeni karede görünsün: iz, sahibi kalktığı kareden başlayarak orada dursun.
- Eklenen nesne kaynaktan kesilecekse tek parça olduğuna büyütüp bak; üst üste binmiş iki yaprak yırtık kâğıt gibi durdu.
- Kabartmada ışığın yönünü sahnenin gölgesinden al; ters ışıkta çukur, çıkıntı gibi okunur.
- Renk değiştirirken sert eşik lekelenir: elle çizilen çokgen, yumuşak kenar ve yumuşak renk eğrisi kullan, her kareye bak.
- Klipten gelen anlamsız leke ve çatlağı sil; izleyici ona hikâye arar.
- Arama sahnesinde arayan ile aranan en az bir kez aynı karede görünsün, yoksa neyin arandığı anlaşılmaz.
- Ajanın "eklendi, düzeldi" raporunu kareyi görmeden kabul etme.

## 2) timeline.json
```json
{
  "name": "film_adi_v1", "width": 1080, "height": 1920, "mute_video_audio": true,
  "video": [
    {"file": "klipler/s04.mp4", "trim_start": 0.4, "duration": 5.0, "cekim": "S04", "olay_sn": 2.8}
  ],
  "audio": [
    {"file": "ses/amb_yagmur.mp3", "start": 0, "duration": 28, "volume": 0.5, "track": "ambiyans", "fade_in": 1.5, "fade_out": 3},
    {"file": "ses/s04_yaprak.mp3", "start": 13.4, "volume": 1.0, "track": "efekt", "cekim": "S04", "olay": true}
  ]
}
```
- `fps` yazma; kaynak hızı kullanılır. Klip sesi kullanılacaksa `mute_video_audio: false` (konuşma ya da müzik olan parça hariç).
- `olay_sn`: eylemin kaynak klipte göründüğü saniye. Olay sesinin başlangıcı = klibin filmdeki başı + (`olay_sn` − `trim_start`).
- Ses alanları (yerel ffmpeg kurgusunda): `"olay": true` görünen bir ana bağlı ses (hizayı `zincir_denetim.py`, düzeyi `ses_pay.py` bu alana göre ölçer; `track` yalnız iz adıdır); `"dongu": true` ses `duration`'a, yoksa filmin sonuna kadar başa sarar (girişte `-stream_loop -1`), yazılmamışsa dosya bittiği yerde biter; `trim_start` kaynak dosyada başlangıç saniyesi; `"pay_yok": true` bilerek kısık bırakılan olay.
- Varsayılan geçiş kesme; zaman-mekan atlamasında 0,4–0,6 sn çözülme. Filmin ortasında siyaha kararma yok, akışta "bitti" sanılır (`izleyici_denetim.py` "siyah ara") (`"transition_out": "叠化"`, `alpha_in`/`alpha_out`). Aynı izde sesler çakışmaz.

## 3) Denetle, sonra tek önizleme
```
python capcut_build.py timeline.json --kuru
python zincir_denetim.py kurgu timeline.json cekimler.json
python ses_pay.py timeline.json                 her olay sesi ortamdan en az 8 dB yüksek; KAYBOLUR varsa baskın kaynağa göre düzelt (elevenlabs-ses-tasarimi § Katmanlar)
```
0 hata sonrası ffmpeg ile `onizleme_v1.mp4` (`adelay` + `amix`), ardından:
```
python klip_denetim.py film onizleme_v1.mp4 --kesmeler <--kuru çıktısındaki saniyeler>
python klip_denetim.py ses onizleme_v1.mp4      hedef −16…−14 LUFS, tepe ≤ −1 dBTP
```
Son kapı (KALDI varsa düzeltmeden teslim yok; sayfayı aç ve telefonda izler gibi bak):
```
python ~/.claude/tools/yabanci_goz.py hazirla onizleme_v1.mp4 --cikti qc/yabanci      SORU.md'yi hikayeyi gormemis yeni ajana ver, yaniti YANIT.json yaz
python ~/.claude/tools/teslim_kapisi.py onizleme_v1.mp4 --cikti qc/teslim --cekimler cekimler.json --yabanci qc/yabanci/YANIT.json
```
Her kesmenin iki yanında konum, bakış, eldeki nesne, boy, ışık aynı mı; değişenin nedeni önceki çekimde görünmüş mü.

## 4) Ritim
- İlk kare aydınlık ve olayın içinde: açılışta siyahtan açılma yok (`"acilis": 0`).
- Göz en geç 5 sn'de yeni bir kadraj görür. Klip uzunsa içinden yakın plan kes: geniş 3–4 sn, yakın 2–3 sn; ölçek farkı en az 1,5 kat, odak karakterin yüzü ya da hikaye nesnesi.
- Duygusal anda 1 sn fazladan bekle, aksiyonda keskin kes. Ambiyans kesmeden 5–10 kare önce başlasın.
- Final merak sahnesiyle biter: hareket bitmeden kesilir, bekleme en çok 0,3 sn, siyah yok, ses kesmede düşmez (`kisa-animasyon-uretimi` § Devam kapısı). Merak sahnesi olmayan tek filmde son kare en az 1 sn durur, kararma en çok 0,5 sn.
- Yatay kaynağı dikeye siyah bantla koyma: `yeniden_kadraj.py oner`, odakları kareye bakarak düzelt, `uygula`.

## 5) CapCut taslağı (yalnız istenirse)
CapCut kapalıyken `python capcut_build.py timeline.json`; `pycapcut==0.0.4` sabit. Var olan taslak `kurgu/taslak_yedek/`'e yedeklenir. Kullanıcının elle yaptığı değişikliği bozma.
