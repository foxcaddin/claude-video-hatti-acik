# -*- coding: utf-8 -*-
"""Izleyici gozuyle film kapisi: bitmis filmi olcer, GECTI / UYARI / KALDI yazar.

  python izleyici_denetim.py film.mp4 [film2.mp4 ...] [--sayfa qc/izleyici.jpg] [--json cikti.json] [--yatay] [--duragan]

Neden var: kurallar yazili oldugu halde uygulanmiyordu (or. "ilk kare siyah olmasin" kurali varken 7a/1 ve
7a/2 siyah acildi). Bu arac kurali kapiya cevirir: KALDI varsa cikis kodu 1, film teslim edilmez.

Olctukleri (esikler 2026-12-22'de D:/calisma/Varyasyonlar altindaki 62 filmle ayarlandi):
  dolu ekran     siyah bant var mi (9:16 icine konmus yatay film ekranin %32'sini kullaniyordu)
  ilk kare       karanlik/siyah mi (akista ilk gorunen sey odur)
  ilk 2 sn       ekranin yuzde kaci kipirdiyor (durgun acilis)
  ayni kadraj    gozun ayni goruntuye en uzun baktigi sure (guclu filmler 3-9 sn, zayiflar 15-52 sn)
  farkli kadraj  dakikada kac ayri goruntu (guclu filmler 15+, zayiflar 4-10)
  kapanis        sondaki karanlik (Shorts dongusunde bosluk)
  ses            LUFS ve gercek tepe
  donuk kare     filmin yuzde kaci ve en uzun kac saniyesi kipirtisiz (canlilik.py; kamera hareketi sayilmaz).
                 2026-12-22'de eklendi: 8a'nin yedi filmi yarisi duragan kare oldugu halde bu kapidan GECTI
                 almisti, kullanici "hic begenmedim" dedi. Fotograf + anlatimli turde (futbolcu Reels'i gibi)
                 --duragan ver: olcum yazilir ama KALDI saymaz.
  siyah ara      filmin ortasinda tam siyah ekran var mi (zaman atlamasi kararmasi). Akista siyah ekran "bitti" sanilir; 0,4-0,6 sn'lik
                 erime ya da duz kesme koy. 2026-12-23'te eklendi: ilk alti filmin ucunde vardi, biri 10. saniyede.
  goruntu boyu   goruntu akisi sesle ayni boyda mi. 2026-12-23'te eklendi: Pamuk Kucak son parcasi cizilmeden birlestirildi,
                 film 1,3 sn erken bitiyordu ama ses suruyordu; oteki olcumler bunu gormedi (213 filmde fark en cok 0,12 sn).
  ayni acilis    ilk kare, defterdeki onceki filmlerin ilk karesiyle ayni resim mi (hikaye_defteri.py, ilk_kareler/).
                 2026-12-23'te eklendi: Sarman & Karabas 1, 2, 3 ayni bank ve ayni yatan kopekle aciliyordu. Bir filmle
                 ayniysa UYARI, iki ve daha cogu ile ayniysa KALDI. Cozum ucuz: ilk 1-1,5 sn'ye yakin kadraj koy.

Gozun gordugu cekim sayisi, timeline'daki parca sayisi degildir: ayni sabit plandan 9 parca tek cekim gibi gorunur.
Gerekenler: numpy, ffmpeg, ffprobe; donuk kare olcumu icin opencv-python (yoksa UYARI yazar, kapi calisir).
"""
import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

N, FPS = 64, 12
ESIK = {
    "dolu_min": 0.95,
    "ilk_kare_oran": 0.55,                 # ilk karenin isigi / 1.-3. saniyenin isigi
    "ilk_kare_parlak": (1.25, 1.5),        # ustu beyaz patlama: uyari, kaldi (62 filmde temiz acilislar en cok 1.06)
    "ilk2_hareket": 1.5,                   # % ekran alani, uyari
    "ayni_kadraj_uyari": 10.0, "ayni_kadraj_kaldi": 14.0,   # sn
    "farkli_kadraj_uyari": 12.0, "farkli_kadraj_kaldi": 8.0,  # dakikada
    "kapanis_uyari": 1.0,                  # sn
    "lufs": (-16.5, -13.5), "tepe": -0.9,
    "boy_farki": 0.25,                     # sn, goruntu akisi ile ses akisi
}


def _kos(c):
    return subprocess.run(c, capture_output=True)


def bilgi(p):
    j = json.loads(_kos(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p]).stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    return int(v["width"]), int(v["height"]), float(j["format"]["duration"]), any(s["codec_type"] == "audio" for s in j["streams"])


def boy_farki(p):
    """Ses akisinin boyu - goruntu akisinin boyu (sn). mkv/webm akis boyu yazmaz: None."""
    al = lambda t: _kos(["ffprobe", "-v", "error", "-select_streams", t, "-show_entries", "stream=duration", "-of", "csv=p=0", p]).stdout.decode().split("\n")[0].strip(", \r")
    try:
        return float(al("a:0")) - float(al("v:0"))
    except ValueError:
        return None


def ses(p):
    e = _kos(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr.decode("utf-8", "replace")
    al = lambda k: (lambda r: float(r[-1]) if r else None)(re.findall(k, e))
    return al(r"I:\s+(-?[\d.]+) LUFS"), al(r"Peak:\s+(-?[\d.]+) dBFS")


def kareler(p):
    r = _kos(["ffmpeg", "-v", "error", "-i", p, "-an", "-vf", f"fps={FPS},scale={N}:{N}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, N, N, 3).astype(np.float32)


def olc(p):
    p = str(p)
    with ThreadPoolExecutor(4) as ex:
        fb, fs, fk, ff = ex.submit(bilgi, p), ex.submit(ses, p), ex.submit(kareler, p), ex.submit(boy_farki, p)
        (W, H, D, sesli), (lufs, tepe), a, fark = fb.result(), fs.result(), fk.result(), ff.result()
    n = len(a)
    g = a.mean(-1)
    # siyah bant: zaman boyunca hep karanlik kalan ust/alt satirlar ve yan sutunlar
    satir, sutun = np.percentile(g.max(2), 98, axis=0), np.percentile(g.max(1), 98, axis=0)

    def bos(x):
        b = 0
        while b < N // 2 and x[b] < 24:
            b += 1
        return b
    u, al, so, sa = bos(satir), bos(satir[::-1]), bos(sutun), bos(sutun[::-1])
    dolu = (1 - (u + al) / N) * (1 - (so + sa) / N)
    if dolu < 0.95 and u + al < N - 8 and so + sa < N - 8:
        a = a[:, u:N - al, so:N - sa]
        g = a.mean(-1)
    L = g.mean((1, 2))
    ref = float(np.median(L[FPS:3 * FPS])) if n > 3 * FPS else float(np.median(L))
    ilk_oran = float(L[0] / max(ref, 1))
    son_ref = float(np.median(L[-5 * FPS:-3 * FPS])) if n > 8 * FPS else ref
    s = 0
    while s < n and L[n - 1 - s] < 0.5 * son_ref:
        s += 1
    # ortadaki siyah ekranlar: ne bastaki acilis ne sondaki kapanis; en parlak yeri bile karanlik olan kareler
    kara = [i for i in range(FPS, n - s - FPS) if np.percentile(g[i], 99) < 20]
    siyah = [round(i / FPS, 1) for j, i in enumerate(kara) if j == 0 or i - kara[j - 1] > 2]
    # ilk 2 saniyede kipirdayan alan (acilma karartmasi sayilmasin diye 0,4 sn'den baslar)
    al2 = [float((np.abs(a[i] - a[i - 3]).max(-1) > 18).mean() * 100) for i in range(8, min(n, int(2.4 * FPS)))]
    ilk2 = float(np.mean(al2)) if al2 else 0.0
    # gozun gordugu kadrajlar: 2 fps, 16x16 ozet
    h, w = a.shape[1:3]
    k = a[::FPS // 2]
    yi, xi = np.linspace(0, h, 17).astype(int), np.linspace(0, w, 17).astype(int)
    oz = np.stack([k[:, yi[i]:max(yi[i + 1], yi[i] + 1), xi[j]:max(xi[j + 1], xi[j] + 1)].mean((1, 2)) for i in range(16) for j in range(16)], 1).reshape(len(k), -1)
    kes = max(1, len(oz) - int(np.ceil(s / (FPS // 2))))
    oz = oz[1:kes] if kes > 3 else oz
    best = cur = 1
    bas = bitis = 0
    for i in range(1, len(oz)):
        if np.abs(oz[i] - oz[i - 1]).mean() < 9 and np.abs(oz[i] - oz[bas]).mean() < 22:
            cur += 1
        else:
            cur, bas = 1, i
        if cur > best:
            best, bitis = cur, i
    # farkli kadraj: ornekleme anina bagli kalmasin diye 6 ayri baslangicla sayilir, ortancasi alinir
    def ozet(k):
        return np.stack([k[:, yi[i]:max(yi[i + 1], yi[i] + 1), xi[j]:max(xi[j + 1], xi[j] + 1)].mean((1, 2)) for i in range(16) for j in range(16)], 1).reshape(len(k), -1)
    sayilar = []
    for ph in range(6):
        z = ozet(a[ph:max(n - s, ph + 1)][::FPS // 2])
        kume = []
        for i in range(len(z)):
            if all(np.abs(z[i] - z[c]).mean() >= 14 for c in kume):
                kume.append(i)
        sayilar.append(len(kume))
    kadraj = int(round(float(np.median(sayilar))))
    # goze carpan kesmeler
    d = np.concatenate([[0], np.abs(np.diff(a, axis=0)).mean((1, 2, 3))])
    kesme = [0.0]
    for i in range(2, n - 1):
        cev = np.concatenate([d[max(1, i - 6):i], d[i + 1:i + 7]])
        if d[i] > 7 and d[i] > 3 * np.median(cev) + 2 and d[i] >= d[max(0, i - 5):i + 6].max() and i / FPS - kesme[-1] > 0.35:
            kesme.append(round(i / FPS, 2))
    dk = max(D - s / FPS, 1) / 60
    return dict(film=Path(p).name, yol=p, en=W, boy=H, sure=round(D, 1), dolu=round(float(dolu), 2), ilk_kare=round(ilk_oran, 2),
                ilk2_hareket=round(ilk2, 1), ayni_kadraj=round(best / 2, 1), ayni_kadraj_yer=[round((bitis - best + 2) / 2, 1), round((bitis + 2) / 2, 1)],
                farkli_kadraj=kadraj, farkli_kadraj_dk=round(kadraj / dk, 1), cekim=len(kesme), kesmeler=kesme[1:],
                kapanis_karanlik=round(s / FPS, 1), siyah_ara=siyah, lufs=lufs, tepe=tepe, sesli=sesli, boy_farki=None if fark is None else round(fark, 2))


def yargi(o, yatay=False):
    E, r = ESIK, []
    if o["dolu"] < E["dolu_min"]:
        r.append(("KALDI", "dolu ekran", f"goruntu ekranin yalniz %{o['dolu'] * 100:.0f}'ini dolduruyor; yeniden_kadraj.py ile dikeye cevir"))
    if not yatay and (o["en"], o["boy"]) != (1080, 1920):
        r.append(("UYARI", "boyut", f"{o['en']}x{o['boy']}; Shorts/Reels icin 1080x1920"))
    if o["ilk_kare"] < E["ilk_kare_oran"]:
        r.append(("KALDI", "ilk kare", f"karanlik (isik orani {o['ilk_kare']}); karartmadan acilisi kaldir, olay karesiyle basla"))
    elif o["ilk_kare"] > E["ilk_kare_parlak"][0]:
        r.append(("KALDI" if o["ilk_kare"] > E["ilk_kare_parlak"][1] else "UYARI", "ilk kare", f"beyaz patlama (isik orani {o['ilk_kare']}); birkac kare sonrasindan basla, ilk kareyi ac ve bak"))
    if o["ilk2_hareket"] < E["ilk2_hareket"]:
        r.append(("UYARI", "ilk 2 sn", f"ekranin yalniz %{o['ilk2_hareket']}'i kipirdiyor; olayla basla ya da yakin kadraj koy"))
    x, y = o["ayni_kadraj"], o["ayni_kadraj_yer"]
    if x > E["ayni_kadraj_uyari"]:
        r.append(("KALDI" if x > E["ayni_kadraj_kaldi"] else "UYARI", "ayni kadraj", f"{x} sn ayni goruntu ({y[0]}-{y[1]}. sn); araya yakin plan ya da farkli aci koy"))
    f = o["farkli_kadraj_dk"]
    if f < E["farkli_kadraj_uyari"]:
        r.append(("KALDI" if f < E["farkli_kadraj_kaldi"] else "UYARI", "farkli kadraj", f"dakikada {f} (filmde {o['farkli_kadraj']}); hedef 14+"))
    if o["kapanis_karanlik"] > E["kapanis_uyari"]:
        r.append(("UYARI", "kapanis", f"{o['kapanis_karanlik']} sn karanlik; Shorts dongusunde bosluk, en cok 0,5 sn"))
    if o.get("siyah_ara"):
        r.append(("UYARI", "siyah ara", "ortada tam siyah ekran (" + ", ".join(f"{t:g}" for t in o["siyah_ara"]) + ". sn); akista 'bitti' sanilir, 0,4-0,6 sn'lik erime koy"))
    bf = o.get("boy_farki")
    if bf is not None and abs(bf) > E["boy_farki"]:
        r.append(("KALDI", "goruntu boyu", f"goruntu sesten {abs(bf):.1f} sn {'kisa' if bf > 0 else 'uzun'}; birlestirmede bir parca eksik ya da fazla, parca listesine bak"))
    if not o.get("sesli", True):
        r.append(("UYARI", "ses", "filmde ses yok"))
    if o["lufs"] is not None and not E["lufs"][0] <= o["lufs"] <= E["lufs"][1]:
        r.append(("UYARI", "ses duzeyi", f"{o['lufs']} LUFS; hedef -16..-14"))
    if o["tepe"] is not None and o["tepe"] > E["tepe"]:
        r.append(("UYARI", "ses tepesi", f"{o['tepe']} dBTP; en cok -1"))
    return r


def donuk_olc(p):
    """canlilik.py ile donuk kare olcumu. Arac ya da opencv yoksa (None, neden) doner; kapi yine calisir."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import canlilik
        o = canlilik.olc(p)
        return o, canlilik.yargi(o)
    except Exception as e:                 # eksik paket, bozuk dosya: kapiyi dusurme, soyle
        return None, f"{type(e).__name__}: {e}"


def acilis_olc(p):
    """Ilk kare onceki filmlerden biriyle ayni resim mi? Olculemezse UYARI doner, kapi calismaya devam eder."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import hikaye_defteri as h
        a = [(n, x) for n, x in h.ayni_cizim(p) if n >= h.AYNI_CIZIM]
    except Exception as e:
        return [("UYARI", "ayni acilis", f"olculemedi ({type(e).__name__}: {e})")]
    if not a:
        return []
    return [("KALDI" if len(a) > 1 else "UYARI", "ayni acilis", "ilk kare su filmlerle ayni resim: " + ", ".join(f"{x['ad']} ({x['kimlik']})" for _, x in a[:4]) +
             "; akista ayni video sanilir, ilk 1-1,5 sn'ye yakin kadraj ya da baska bir an koy")]


def sayfa(p, cikti, dikey):
    """Telefon sayfasi: saniyede bir kare, izleyicinin gordugu boyda. Claude bunu acip bakar."""
    en = 108 if dikey else 240
    Path(cikti).parent.mkdir(parents=True, exist_ok=True)
    _kos(["ffmpeg", "-y", "-v", "error", "-i", str(p), "-an", "-vf", f"fps=1:round=up,scale={en}:-2,tile={15 if dikey else 8}x{5 if dikey else 10}:padding=3", "-frames:v", "1", "-q:v", "4", str(cikti)])


def main():
    ap = argparse.ArgumentParser(description="Izleyici gozuyle film kapisi")
    ap.add_argument("film", nargs="+")
    ap.add_argument("--sayfa")
    ap.add_argument("--json")
    ap.add_argument("--yatay", action="store_true")
    ap.add_argument("--duragan", action="store_true", help="fotograf + anlatimli tur: donuk kare olcumu yazilir ama KALDI saymaz")
    x = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    yok = [f for f in x.film if not Path(f).is_file()]
    if yok:
        sys.exit("HATA: dosya yok: " + ", ".join(yok))
    with ThreadPoolExecutor(min(6, len(x.film))) as ex:
        S = list(ex.map(olc, x.film))
    kaldi = 0
    for o, yol in zip(S, x.film):
        y = yargi(o, x.yatay)
        c, cy = donuk_olc(yol)
        if c is None:
            y.append(("UYARI", "donuk kare", f"olculemedi ({cy}); python canlilik.py ile ayrica olc"))
            ek = ""
        else:
            o["canlilik"] = {k2: c[k2] for k2 in ("donuk_oran", "canli_oran", "donuk_en_uzun", "donuk_yer", "acilis_donuk", "serit")}
            y += [(("UYARI" if x.duragan and a == "KALDI" else a), b, d) for a, b, d in cy]
            ek = f" · donuk %{c['donuk_oran']:.0f} (en uzun {c['donuk_en_uzun']} sn)"
        y += acilis_olc(yol)
        k = sum(a == "KALDI" for a, *_ in y)
        kaldi += k
        print(f"{'KALDI ' if k else 'GECTI '} {o['film']}  {o['sure']} sn · gozun gordugu cekim {o['cekim']} · farkli kadraj {o['farkli_kadraj']} ({o['farkli_kadraj_dk']}/dk) · en uzun ayni kadraj {o['ayni_kadraj']} sn{ek}")
        for a, b, c in y:
            print(f"   {a:6} {b}: {c}")
        o["yargi"] = [list(t) for t in y]
    if x.sayfa:
        sayfa(x.film[0], x.sayfa, S[0]["boy"] > S[0]["en"])
        print("sayfa:", x.sayfa)
    if x.json:
        Path(x.json).write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding="utf-8")
    sys.exit(1 if kaldi else 0)


if __name__ == "__main__":
    main()
