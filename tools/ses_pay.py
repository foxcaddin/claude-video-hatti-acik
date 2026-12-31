#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ses_pay.py - olay sesi, caldigi andaki ortamdan (yatak, klip sesi, pad, obur efektler) kac dB yuksek?

Kullanim:
  python ses_pay.py <timeline.json> [--en-az 8] [--json cikti.json] [--karisim taslak.wav]
     (timeline.json yerine yalniz "audio" listesi tasiyan bir taslak da olur: {"audio": [...]})
     --karisim: ortam + olaylari tek kanalli taslak olarak yazar (tepe -1 dB'yi asarsa kisilir); kullaniciya
                sesleri filmdeki sirasiyla dinletmek icindir, kurgunun yerini tutmaz (pan, master, sinirlayici yok).
  python ses_pay.py sina                      # kendi sinamasi

Neden: ajan sesi duyamaz; "ambiyans 0.5, efekt 1.0" gibi ezber degerler dosyalarin gercek farkini soylemez.
Son karisim hedef LUFS'a tek kazancla cikarilir: olay sesi ortamdan yuksek degilse o kazanc ortami da olay kadar
yukseltir ("firtina gibi ruzgar", "kaybolan tikirti"; 8a, 23 Aralik 2026). Kural bu hatta iki kez olculdu:
Karga ile Keci 2 (kod/ses_iz.py: en az 8 dB; 175 olayin 40'i altindaydi) ve 8a (_ortak/pay.py: en az 9 dB).

Olay  = "olay": true tasiyan ses: gorunen bir ana bagli temas sesi (zincir_denetim.py de ayni alana bakar).
        "track" yalniz iz adidir (yatak0, k3, s7, efekt2 ...), tur bildirmez. Dosyada hic "olay" yoksa track adi
        "efekt" ile baslayanlar olay sayilir ve bu yazilir.
Ortam = olay olmayan her sey; "mute_video_audio": false ise video listesindeki kliplerin kendi sesi de.
Olcu (8a/_ortak/pay.py ile ayni tanim):
  olay duzeyi = sesin filmde calan bolumunun ilk 1,5 saniyesindeki en yuksek 80 ms'lik RMS x volume
  ortam       = o en yuksek anin 0,5 sn oncesi ile 0,5 sn sonrasi arasindaki ortam RMS'i
  pay         = olay duzeyi - ortam (dB)
  (Ilk surum en yuksek 80 ms'yi yalniz ilk 0,4 saniyede ariyor ve ortami baslangic aninda olcuyordu. Bu hatta sesler
   vurus anina hizalanip erken baslatilir: ilk 0,4 saniye cogu zaman sessizdir, yumurta catirtisi -79 dB okunmustu.)
Okunan alanlar (8a/_ortak/render.py ile ayni anlam): file, start, volume, trim_start (eski adi kaynak_ofset), duration,
  dongu, fade_in, fade_out, hp, lp, olay, pay_yok.
  dongu: true   -> ses duration'a (yoksa filmin sonuna) kadar basa sarar. dongu yoksa ses dosyanin bittigi yerde biter;
                   duration dosyadan uzunsa UYARI verilir (ortam erken biter).
  pay_yok: true -> bilerek kisik birakilan olay: olculur, sayilmaz.
Film suresi = video surelerinin toplami - gecisler + son_tutus; video yoksa en gec biten ses.

Cikti: her olay icin en yuksek aninin saniyesi, pay ve karar. Pay tabanin altindaysa cikis kodu 1; her kaybolan olay
icin gereken yukseltme ve o anda en baskin ortam kaynagi yazilir. 25 dB ustu pay yalniz BILGIDIR (bu esik yazarin
secimi; 8a'da 13 dB'den yuksek olay 13'e indiriliyor: 24 dB'lik hapsirik sinirlayicida ezilmisti).
Cok vuruslu ses: tek temas icin secilen dosyada birden cok vurus varsa BILGI satiri yazilir (8a/3, 24 Aralik 2026: konma sesinde 3,
gicirtida 17 vurus vardi, Gemini "mekanik tahta takirtisi" dedi; ajan sesi duymadigi icin iki tur fark etmedi). Gecme kosulu degismez.
Olcmedikleri: kanal yerlesimi, son sinirlayici, kulagin frekansa gore duyarliligi. Bu arac sesin iyi oldugunu soylemez,
yalniz duyulur mu onu olcer. Cift kanalli dosyada kanallar toplanmaz, en yuksek kanal alinir; yeniden ornekleme
48 kHz'in altina inmez (ikisi de olculmus sapmalar: +3 dB ve -3 dB).
"""
import json
import math
import os
import subprocess
import sys

import numpy as np

SR = 48000      # 24 kHz'e indirince genis bantli yatak (yagmur, ruzgar) 3 dB dusuk olculuyordu (sinama yakaladi)
EN_UZUN = 900   # bir dosyadan en cok bu kadar saniye okunur
_onbellek = {}


def _kanal(yol):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels",
                        "-of", "csv=p=0", str(yol)], capture_output=True)
    try:
        return max(1, int(r.stdout.decode("ascii", "replace").strip().split(",")[0]))
    except ValueError:
        return 1


def oku(yol, hp=None, lp=None):
    """Dosyanin sesini tek kanal olarak dondurur (onbellekli); ses kanali yoksa bos dizi.
    Cok kanalli dosyada kanallar TOPLANMAZ: en yuksek kanal alinir. ffmpeg'in "-ac 1" indirgemesi kayan noktada
    L+R'yi 0,707 ile toplar ve iki kanali ayni olan yatagi 3 dB yuksek gosterir (2026-12-23'te yakalandi)."""
    anahtar = (os.path.abspath(str(yol)), hp, lp)
    if anahtar in _onbellek:
        return _onbellek[anahtar]
    kanal = _kanal(yol)
    komut = ["ffmpeg", "-v", "error", "-i", str(yol), "-t", str(EN_UZUN), "-vn", "-map", "0:a:0"]
    suzgec = ([f"highpass=f={float(hp):g}"] if hp else []) + ([f"lowpass=f={float(lp):g}"] if lp else [])
    if suzgec:
        komut += ["-af", ",".join(suzgec)]
    komut += ["-ar", str(SR), "-f", "f32le", "-"]
    r = subprocess.run(komut, capture_output=True)
    x = np.frombuffer(r.stdout, dtype=np.float32)
    if kanal > 1 and len(x) >= kanal:
        x = x[:len(x) // kanal * kanal].reshape(-1, kanal)
        x = x[:, int(np.argmax((x.astype(np.float64) ** 2).mean(0)))].copy()
    _onbellek[anahtar] = x
    return x


def rms(x):
    return float(np.sqrt((np.asarray(x, dtype=np.float64) ** 2).mean())) if len(x) else 0.0


def rms80(x):
    """(en yuksek 80 ms'lik RMS, o pencerenin orta ornegi)."""
    n = int(0.08 * SR)
    if len(x) <= n:
        return rms(x), len(x) // 2
    c = np.concatenate([[0.0], np.cumsum(np.asarray(x, dtype=np.float64) ** 2)])
    e = (c[n:] - c[:-n]) / n
    i = int(np.argmax(e))
    return float(np.sqrt(max(e[i], 0.0))), i + n // 2


def db(v):
    return 20 * np.log10(max(float(v), 1e-9))


def vuruslar(x):
    """Sesin icindeki ayri vuruslarin saniyeleri: 10 ms'lik zarfta tepeye 18 dB'den yakin, onceki 60 ms'nin en dusugunden
    en az 9 dB yuksek ve birbirinden en az 60 ms uzak tepeler."""
    n = int(0.01 * SR)
    m = len(x) // n
    if m < 3:
        return [0.0] if len(x) else []
    e = 20 * np.log10(np.sqrt((np.asarray(x[:m * n], dtype=np.float64).reshape(m, n) ** 2).mean(1)) + 1e-7)
    L = []
    for i in range(m):
        once = e[max(0, i - 6):i]
        yukselis = e[i] - (once.min() if len(once) else -140.0)
        if e[i] > e.max() - 18 and yukselis > 9 and e[i] >= e[max(0, i - 2):i + 3].max() and (not L or i * 0.01 - L[-1] >= 0.06):
            L.append(round(i * 0.01, 2))
    return L


def _koy(hat, x, bas_sn):
    i = max(0, int(round(bas_sn * SR)))
    if i >= len(hat) or len(x) == 0:
        return
    n = min(len(x), len(hat) - i)
    hat[i:i + n] += x[:n]


def _kes(a):
    return float(a.get("trim_start") or a.get("kaynak_ofset") or 0)


def _parca(a, ham, toplam):
    """Kaydin filmde calan bolumu (volume ve fade uygulanmis) ve varsa uyari."""
    x = ham[int(round(_kes(a) * SR)):]
    bas = float(a.get("start") or 0)
    d = a.get("duration")
    uy = None
    if a.get("dongu") and len(x):
        n = int(round((float(d) if d else max(0.0, toplam - bas)) * SR))
        if len(x) < n:
            x = np.tile(x, n // len(x) + 1)
        x = x[:n]
    elif d:
        n = int(round(float(d) * SR))
        if len(x) < n - SR // 4:
            uy = (f"{a.get('file')}: duration {float(d):g} sn ama dosyada {len(x) / SR:.2f} sn var; "
                  f"\"dongu\": true yoksa ses {bas + len(x) / SR:.2f}. saniyede biter")
        x = x[:n]
    x = x.astype(np.float64) * float(a.get("volume", 1.0))
    for alan, ters in (("fade_in", False), ("fade_out", True)):
        f = int(float(a.get(alan) or 0) * SR)
        if 0 < f <= len(x):
            egri = np.linspace(0, 1, f)
            if ters:
                x[-f:] *= egri[::-1]
            else:
                x[:f] *= egri
    return x, uy


def hesapla(timeline_yolu, en_az=8.0, karisim=None):
    kok = os.path.dirname(os.path.abspath(timeline_yolu))
    t = json.load(open(timeline_yolu, encoding="utf-8"))
    sesler = list(t.get("audio") or [])
    video = t.get("video") or []
    yol = lambda f: f if os.path.isabs(f) else os.path.join(kok, f)
    uyari = []
    if video and t.get("mute_video_audio") is False:        # klibin kendi sesi de ortam
        imlec = 0.0
        for v in video:
            imlec -= float(v.get("gecis") or 0)
            d = float(v.get("duration") or 0)
            if d > 0:
                sesler.append({"file": v.get("file", ""), "start": imlec, "trim_start": _kes(v), "duration": d,
                               "track": "klip sesi", "_klip": True})
            imlec += d
    okunan = []
    for a in sesler:
        p = yol(a.get("file", ""))
        if not os.path.exists(p):
            if not a.get("_klip"):
                uyari.append(f"dosya yok: {a.get('file')}")
            continue
        ham = oku(p, a.get("hp"), a.get("lp"))
        if len(ham) == 0:
            if not a.get("_klip"):
                uyari.append(f"ses okunamadi: {a.get('file')}")
            continue
        okunan.append((a, ham))
    if any("volume" not in a and ("kazanc_db" in a or "tepe_dbfs" in a) for a, _ in okunan):
        uyari.append("bu dosya eski bicimde (volume alani yok, duzey baska alanda): volume 1 sayildi, paylar guvenilmez")
    isaretli = any(a.get("olay") for a, _ in okunan)
    if not isaretli and any(str(a.get("track", "")).startswith("efekt") for a, _ in okunan):
        uyari.append("hicbir seste \"olay\": true yok; track adi 'efekt' ile baslayanlar olay sayildi. "
                     "Gorunen bir ana bagli seslere \"olay\": true yaz (zincir_denetim.py de ona bakar)")
    olay_mi = lambda a: bool(a.get("olay")) if isaretli else str(a.get("track", "")).startswith("efekt")
    if video:
        toplam = (sum(float(v.get("duration") or 0) for v in video) - sum(float(v.get("gecis") or 0) for v in video)
                  + float(t.get("son_tutus") or 0))
    else:
        toplam = max([float(a.get("start") or 0) + (float(a["duration"]) if a.get("duration") else
                                                    max(0.0, len(h) / SR - _kes(a)))
                      for a, h in okunan if not (a.get("dongu") and not a.get("duration"))] + [0.0])
        if toplam == 0.0 and okunan:
            toplam = max(len(h) / SR for _, h in okunan)
    N = int(toplam * SR) + SR
    ortam = np.zeros(N)
    yataklar, olaylar = [], []
    for a, ham in okunan:
        x, uy = _parca(a, ham, toplam)
        bas = float(a.get("start") or 0)
        if olay_mi(a):
            olaylar.append((bas, a, x))
            continue
        if uy:
            uyari.append(uy)
        _koy(ortam, x, bas)
        yataklar.append((int(round(bas * SR)), x, a))
    satirlar = []
    for bas, a, x in sorted(olaylar, key=lambda o: o[0]):
        e, k = rms80(x[:int(1.5 * SR)])
        i = int(round(bas * SR)) + k
        a0, a1 = max(0, i - SR // 2), min(N, i + SR // 2)
        o_rms = rms(ortam[a0:a1]) if a1 > a0 else 0.0
        sessiz = o_rms < 1e-4                    # -80 dBFS alti: o anda ortam yok
        pay = None if sessiz else db(e) - db(o_rms)
        baskin = None
        if not sessiz:                           # o anda en cok enerji tasiyan ortam kaynagi
            en = 0.0
            for b0, y, ya in yataklar:
                s0, s1 = max(a0, b0), min(a1, b0 + len(y))
                if s1 > s0:
                    g = float((y[s0 - b0:s1 - b0] ** 2).sum())
                    if g > en:
                        en, baskin = g, f"{ya.get('file')} [{ya.get('track', '-')}]"
        if e < 1e-6:
            karar = "OLAY SESI BOS"
        elif sessiz:
            karar = "ortam yok"
        elif a.get("pay_yok"):
            karar = "pay_yok"
        elif pay < en_az:
            karar = "KAYBOLUR"
        elif pay > 25:
            karar = "ortam geride"
        else:
            karar = "ok"
        satirlar.append({"saniye": round(i / SR, 2), "baslangic": round(bas, 2), "dosya": a.get("file"),
                         "volume": float(a.get("volume", 1.0)), "olay_db": round(db(e), 1),
                         "ortam_db": None if sessiz else round(db(o_rms), 1),
                         "pay_db": None if pay is None else round(pay, 1), "karar": karar, "baskin": baskin,
                         "vurus": vuruslar(x)})
    satirlar.sort(key=lambda r: r["saniye"])
    if karisim:
        import wave
        hat = ortam.copy()
        for bas, a, x in olaylar:
            _koy(hat, x, bas)
        o = hat[:int(toplam * SR)]
        tepe = float(np.abs(o).max()) if len(o) else 0.0
        if tepe > 10 ** (-1 / 20):
            o = o * (10 ** (-1 / 20) / tepe)
            uyari.append(f"taslak karisim tepeyi asiyordu, {db(10 ** (-1 / 20) / tepe):.1f} dB kisildi")
        with wave.open(karisim, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(o, -1, 1) * 32767).astype(np.int16).tobytes())
    return satirlar, uyari


def yazdir(satirlar, uyari, en_az):
    for u in uyari:
        print("UYARI:", u)
    if not satirlar:
        print("olay sesi yok (\"olay\": true tasiyan ya da track adi 'efekt' ile baslayan ses bulunamadi)")
        return 0
    print(f"{'saniye':>7} {'olay dB':>8} {'ortam dB':>9} {'pay dB':>7}  {'karar':<14} dosya")
    for s in satirlar:
        o = "-" if s["ortam_db"] is None else f"{s['ortam_db']:.1f}"
        p = "-" if s["pay_db"] is None else f"{s['pay_db']:.1f}"
        print(f"{s['saniye']:>7.2f} {s['olay_db']:>8.1f} {o:>9} {p:>7}  {s['karar']:<14} {s['dosya']}")
    say = lambda k: [s for s in satirlar if s["karar"] == k]
    kayip, bos, geride, yok, muaf = say("KAYBOLUR"), say("OLAY SESI BOS"), say("ortam geride"), say("ortam yok"), say("pay_yok")
    print(f"{len(satirlar)} olay: {len(kayip)} ortamda kayboluyor (pay < {en_az:g} dB), {len(geride)} olayda ortam geride "
          f"(pay > 25 dB), {len(yok)} olayda ortam yok" + (f", {len(muaf)} olay pay_yok ile sayilmadi." if muaf else "."))
    if kayip:
        # Oneri uygulaninca bu aractan gecmeli: 0,5 dB guvenlik payi, carpan guvenli yone yuvarlanir.
        print("Duzeltme: kaybolan her olay icin gereken yukseltme ve o anda en baskin ortam kaynagi:")
        for s in kayip:
            b = en_az - s["pay_db"] + 0.5
            if b <= 6.0:
                print(f"   {s['saniye']:>6.2f} sn  {s['dosya']}: volume {s['volume']:.2f} -> "
                      f"{math.ceil(s['volume'] * 10 ** (b / 20) * 100) / 100:.2f} (+{b:.1f} dB); baskin ortam: {s['baskin']}")
            else:
                print(f"   {s['saniye']:>6.2f} sn  {s['dosya']}: +{b:.1f} dB gerekir. Olayi 6 dB'den cok yukseltme "
                      f"(kayit gurultusu ve sinirlayici); o andaki ortami indir: {s['baskin']}")
        eksik = max(en_az - s["pay_db"] for s in kayip) + 0.5
        print(f"   Hepsi icin tek yol: ortamdaki seslerin volume degerini {math.floor(10 ** (-eksik / 20) * 100) / 100:.2f} "
              f"ile carp ({-eksik:.1f} dB).")
    olculen = [s for s in satirlar if s["pay_db"] is not None and s["karar"] != "pay_yok"]
    if olculen:
        zayif = min(olculen, key=lambda s: s["pay_db"])
        print(f"En dusuk pay: {zayif['pay_db']:.1f} dB ({zayif['saniye']:.2f} sn, {zayif['dosya']}).")
        bosluk = zayif["pay_db"] - en_az
        if geride and bosluk > 1.0:
            bosluk -= 0.5
            print(f"Bilgi: ortam bazi olaylarin cok altinda. Ortami duyurmak istersen volume degerini en cok "
                  f"{math.floor(10 ** (bosluk / 20) * 100) / 100:.2f} ile carpabilirsin (+{bosluk:.1f} dB); fazlasinda en zayif olay tabanin altina duser.")
    cok = [s for s in satirlar if len(s.get("vurus") or []) > 1]
    if cok:
        print("Bilgi: birden cok vurus tasiyan olay sesleri. Goruntude tek temas varsa dosyayi ilk vurusta kes (duration), yoksa \"nedensiz takirti\" duyulur:")
        for s in cok:
            v = s["vurus"]
            print(f"   {s['saniye']:>6.2f} sn  {s['dosya']}: {len(v)} vurus ({', '.join(f'{q:.2f}' for q in v[:6])}{' ...' if len(v) > 6 else ''})")
    if yok:
        print("Bilgi: 'ortam yok' olan anlarda olayin altinda hic ses yok; kasitli degilse altina kisik yatak koy.")
    return 1 if (kayip or bos) else 0


def sina():
    import contextlib
    import io
    import tempfile
    import wave
    with tempfile.TemporaryDirectory() as k:
        def yaz(ad, x, hz=48000, kanal=1):
            with wave.open(os.path.join(k, ad), "wb") as w:
                w.setnchannels(kanal); w.setsampwidth(2); w.setframerate(hz)
                w.writeframes(np.repeat((np.clip(x, -1, 1) * 32767).astype(np.int16), kanal).tobytes())
        rng = np.random.default_rng(1)
        g = rng.standard_normal(48000 * 2); g = g / np.sqrt((g ** 2).mean()) * 10 ** (-30 / 20)      # yatak: -30 dBFS RMS, 2 sn
        yaz("yatak.wav", g)
        yaz("yatak_cift.wav", g, kanal=2)                                                            # ayni yatak, iki kanal ayni
        z = np.arange(int(48000 * 0.1)) / 48000
        ton = np.sin(2 * np.pi * 1000 * z) * 10 ** (-20 / 20) * np.sqrt(2)                            # olay: -20 dBFS RMS, 0,1 sn
        yaz("olay.wav", ton)
        yaz("gec.wav", np.concatenate([np.zeros(int(48000 * 0.6)), ton]))                            # vurusu 0,6 sn sonra gelen ses

        def kur(yatak_v, olay_v, olay_sn=4.0, yatak_sure=6, yatak="yatak.wav", dongu=True, olay="olay.wav", ek=None, tam=False, **olay_ek):
            ses = [{"file": yatak, "start": 0, "duration": yatak_sure, "volume": yatak_v, "track": "yatak0", "dongu": dongu},
                   {"file": olay, "start": olay_sn, "volume": olay_v, "track": "s1", "olay": True, **olay_ek}] + (ek or [])
            p = os.path.join(k, "timeline.json"); json.dump({"audio": ses}, open(p, "w", encoding="utf-8"))
            s, u = hesapla(p)
            return (s, u) if tam else s[0]
        a = kur(1.0, 1.0)            # -20 - (-30) = 10 dB; olay, 2 sn'lik yatagin basa saran kisminda (4. sn)
        assert abs(a["pay_db"] - 10.0) < 0.7 and a["karar"] == "ok", a
        a2 = kur(1.0, 1.0, yatak="yatak_cift.wav")   # cift kanalli ayni yatak ayni payi vermeli (toplanirsa 3 dB sapar)
        assert abs(a2["pay_db"] - a["pay_db"]) < 0.2, (a, a2)
        b = kur(1.0, 0.5)            # olay 6 dB iner -> 4 dB -> kaybolur
        assert abs(b["pay_db"] - 4.0) < 0.7 and b["karar"] == "KAYBOLUR" and b["baskin"].startswith("yatak.wav"), b
        c = kur(0.5, 1.0)            # yatak 6 dB iner -> 16 dB
        assert abs(c["pay_db"] - 16.0) < 0.7 and c["karar"] == "ok", c
        d = kur(0.1, 1.0)            # yatak 20 dB iner -> 30 dB -> ortam geride
        assert abs(d["pay_db"] - 30.0) < 0.7 and d["karar"] == "ortam geride", d
        e = kur(1.0, 1.0, olay_sn=8.0)   # yatak 6. sn'de bitti: olay aninda ortam yok
        assert e["karar"] == "ortam yok" and e["pay_db"] is None, e
        s, u = kur(1.0, 1.0, dongu=False, tam=True)          # dongu yok: 2 sn'lik dosya 6 sn'ye uzamaz, 4. sn'de ortam kalmaz
        assert s[0]["karar"] == "ortam yok" and any("dongu" in x for x in u), (s, u)
        f = kur(1.0, 1.0, olay="gec.wav", olay_sn=3.4)       # vurus dosyanin 0,65. saniyesinde: an 4,05 sn, pay yine 10 dB
        assert abs(f["saniye"] - 4.05) < 0.05 and abs(f["pay_db"] - 10.0) < 0.7 and f["baslangic"] == 3.4, f
        h = kur(1.0, 1.0, olay="gec.wav", trim_start=0.6)    # bastaki sessizlik kirpilinca an 4,05 sn
        assert abs(h["saniye"] - 4.05) < 0.05 and abs(h["pay_db"] - 10.0) < 0.7, h
        m = kur(1.0, 0.5, pay_yok=True)                      # bilerek kisik olay: olculur, sayilmaz
        assert m["karar"] == "pay_yok" and abs(m["pay_db"] - 4.0) < 0.7, m
        n = kur(1.0, 1.0, lp=300)                            # 1 kHz'lik olay 300 Hz alcak gecirenden gecince cok duser
        assert n["pay_db"] < a["pay_db"] - 10, (a, n)
        q = kur(0.0001, 0.5, ek=[{"file": "yatak.wav", "start": 3.0, "volume": 1.0, "track": "k7"}])   # baskin kaynak: k7
        assert q["karar"] == "KAYBOLUR" and q["baskin"] == "yatak.wav [k7]", q
        p = os.path.join(k, "eski.json")                     # "olay" isareti olmayan duz bicim: track adi efekt ile baslar
        json.dump({"audio": [{"file": "yatak.wav", "start": 0, "volume": 1.0, "track": "ambiyans"},
                             {"file": "olay.wav", "start": 1.0, "volume": 1.0, "track": "efekt2"}]}, open(p, "w", encoding="utf-8"))
        s, u = hesapla(p)
        assert len(s) == 1 and abs(s[0]["pay_db"] - 10.0) < 0.7 and any("olay" in x for x in u), (s, u)
        uc = np.zeros(int(48000 * 0.8))                      # uc vuruslu "tek" ses: 0, 0,27 ve 0,52. sn (8a/3'teki ahsap_tas.wav gibi)
        for bas_, g_ in ((0.0, 1.0), (0.27, 0.6), (0.52, 0.3)):
            i_ = int(bas_ * 48000); uc[i_:i_ + len(ton)] += ton * g_ * np.exp(-z * 40)
        yaz("uc.wav", uc)
        assert len(kur(1.0, 1.0, olay="uc.wav")["vurus"]) == 3 and len(kur(1.0, 1.0, olay="uc.wav", duration=0.25)["vurus"]) == 1, kur(1.0, 1.0, olay="uc.wav")
        assert len(a["vurus"]) == 1, a
        kur(1.0, 1.0)
        hesapla(os.path.join(k, "timeline.json"), karisim=os.path.join(k, "taslak.wav"))
        with wave.open(os.path.join(k, "taslak.wav"), "rb") as w:
            sure = w.getnframes() / w.getframerate()
            v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16) / 32767
        assert abs(sure - 6.0) < 0.05, sure                                     # yatak 6 sn'ye basa sardi
        olay_an = float(np.sqrt((v[int(4.0 * 48000):int(4.08 * 48000)] ** 2).mean()))
        assert abs(db(olay_an) - (-19.6)) < 0.8, db(olay_an)                    # -20 dB olay + -30 dB yatak = -19,6 dB
        cok = kur(1.0, 0.2)                                                     # 12 dB'den cok eksik: olayi yukseltme, ortami indir
        with contextlib.redirect_stdout(io.StringIO()) as cikti:
            assert yazdir([b], [], 8.0) == 1, "kaybolan olayda cikis kodu 1 olmali"
            assert yazdir([a], [], 8.0) == 0 and yazdir([d], [], 8.0) == 0 and yazdir([m], [], 8.0) == 0, "kaybolan olay yokken cikis kodu 0 olmali"
            assert yazdir([cok], [], 8.0) == 1
        yazi = cikti.getvalue()
        assert "volume 0.50 -> 0.84" in yazi, yazi                              # 4 dB eksik + 0,5 dB guvenlik -> x1,68
        assert "ortami indir: yatak.wav [yatak0]" in yazi, yazi
    print("sinama gecti: pay 10 / 4 / 16 / 30 dB; cift kanal, dongu ve dongusuz yatak, gec vuran ses, trim_start, pay_yok, "
          "lp, baskin kaynak, isaretsiz eski bicim, cikis kodu, duzeltme onerisi ve taslak karisim calisiyor")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "sina":
        sina()
        sys.exit(0)
    import argparse
    ap = argparse.ArgumentParser(description="Olay sesi ortamdan kac dB yuksek? (timeline.json)")
    ap.add_argument("timeline")
    ap.add_argument("--en-az", type=float, default=8.0, help="taban pay, dB (varsayilan 8; bu hatta olculen kural)")
    ap.add_argument("--json", help="sonuclari bu dosyaya da yaz")
    ap.add_argument("--karisim", help="ortam + olaylarin tek kanalli taslak karisimini bu wav dosyasina yaz")
    a = ap.parse_args()
    satirlar, uyari = hesapla(a.timeline, a.en_az, a.karisim)
    if a.json:
        json.dump({"olaylar": satirlar, "uyarilar": uyari, "en_az": a.en_az}, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(yazdir(satirlar, uyari, a.en_az))
