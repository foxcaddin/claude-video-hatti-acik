# -*- coding: utf-8 -*-
"""Canlilik olcumu: filmin kac saniyesi DONUK KARE (kamera kaydirmasi ve yakinlasmasi hareket sayilmaz).

  python canlilik.py film.mp4 [film2.mp4 ...] [--json cikti.json] [--serit qc/canlilik.png]

Neden var: 8a serisinde (2026-12-22) yedi filmin yarisi duragan kareydi. izleyici_denetim yalniz kadraj
cesitliligine baktigi icin hepsi GECTI aldi; kullanici "hic begenmedim" dedi, Gemini 3-4/10 verdi
("slayt gosterisi", "donuk fotograf"). Duragan kareye kamera hareketi, toz ya da kabarcik eklemek filmi
canli yapmaz. Bu arac kamerayi cikarir, toz gibi kucuk parcaciklari saymaz, geriye kalan hareketi olcer.

Yontem: 8 fps, 216x384 gri kare. Ardisik iki karede kose noktalari izlenir, butun kareye uyan tek "kamera"
donusumu (olcek + donme + kayma) bulunur, onceki kare ona gore kaydirilir. Kalan farkin 150 pikselden buyuk
lekeleri yerel harekettir (kucuk lekeler: toz, kabarcik, ucusan yaprak; sayilmaz).
Yarim saniyelik pencerede yerel hareket alani ortalama %0,30'un altindaysa pencere DONUK.

izleyici_denetim.py bu olcumu kapi olarak cagirir (2026-12-22); tek basina da calisir.

Bilinen sinir: kesik parcanin (sticker) kaydirilmasi da hareket sayilir. O kusuru bu arac yakalamaz, goz yakalar.
Gerekenler: numpy, opencv-python, ffmpeg.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

W, H, FPS = 216, 384, 8
DONUK, CANLI = 0.30, 1.00          # % ekran alani (pencere ortalamasi)
LEKE = 150                          # piksel; bundan kucuk leke parcacik sayilir
ESIK = {                            # 2026-12-22: 8a v1 (kotu), ham Veo klipleri ve begenilen filmlerle ayarlandi
    "oran_uyari": 12.0, "oran_kaldi": 25.0,      # filmin yuzde kaci donuk
    "uzun_uyari": 1.5, "uzun_kaldi": 2.5,        # en uzun kesintisiz donuk sure (sn)
    "acilis_uyari": 1.0,                           # film bu kadar sn donuk aciliyorsa
}


def _kareler(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-an", "-vf", f"fps={FPS},scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, H, W)


def olc(p):
    import cv2
    a = _kareler(p)
    n = len(a)
    alan = np.zeros(n)                # i: kare i-1 -> i arasindaki yerel hareket alani (%)
    kesme = np.zeros(n, bool)
    fark = np.zeros(n)
    kenar = 6
    for i in range(1, n):
        o, s = a[i - 1], a[i]
        fark[i] = float(np.abs(s.astype(np.int16) - o).mean())
        M = None
        pts = cv2.goodFeaturesToTrack(o, 300, 0.01, 6)
        if pts is not None and len(pts) >= 12:
            q, st, _ = cv2.calcOpticalFlowPyrLK(o, s, pts, None, winSize=(21, 21), maxLevel=2)
            iyi = st.ravel() == 1
            if iyi.sum() >= 12:
                M, _ = cv2.estimateAffinePartial2D(pts[iyi], q[iyi], method=cv2.RANSAC, ransacReprojThreshold=0.6)
        if M is None:
            M = np.float32([[1, 0, 0], [0, 1, 0]])
        ow = cv2.warpAffine(o, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        sf = s.astype(np.float32)
        ow *= (sf.mean() + 1) / (ow.mean() + 1)                      # kararma/aydinlanma hareket sayilmasin
        d = cv2.GaussianBlur(np.abs(sf - ow), (5, 5), 0)[kenar:-kenar, kenar:-kenar]
        m = (d > 11).astype(np.uint8)
        k, _, ist, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
        buyuk = sum(int(ist[j, cv2.CC_STAT_AREA]) for j in range(1, k) if ist[j, cv2.CC_STAT_AREA] >= LEKE)
        alan[i] = 100.0 * buyuk / m.size
    for i in range(1, n):                                            # kesme: fark hem buyuk hem komsularindan cok buyuk
        kom = np.concatenate([fark[max(1, i - 4):i], fark[i + 1:i + 5]])
        if fark[i] > 12 and (len(kom) == 0 or fark[i] > 3 * np.median(kom) + 3):
            kesme[i] = True
    adim = FPS // 2
    pen = []
    for b in range(1, n, adim):
        idx = [i for i in range(b, min(b + adim, n)) if not kesme[i]]
        pen.append(float(np.mean(alan[idx])) if idx else None)
    son = len(pen)                                                   # sondaki kararma: goruntu karanliksa sayma
    L = a.reshape(n, -1).mean(1)
    ref = float(np.median(L)) if n else 0
    while son > 1 and L[min(n - 1, son * adim)] < 0.45 * ref:
        son -= 1
    pen = pen[:son]
    durum = ["?" if v is None else ("D" if v < DONUK else ("C" if v >= CANLI else "a")) for v in pen]
    say = [d for d in durum if d != "?"]
    oran = 100.0 * sum(d == "D" for d in say) / max(len(say), 1)
    canli = 100.0 * sum(d == "C" for d in say) / max(len(say), 1)
    en, bas, cur, cb = 0, 0, 0, 0
    for i, d in enumerate(durum + ["x"]):
        if d == "D":
            if cur == 0:
                cb = i
            cur += 1
        elif d == "?":
            continue
        else:
            if cur > en:
                en, bas = cur, cb
            cur = 0
    acilis = 0
    for d in durum:
        if d == "D":
            acilis += 1
        elif d != "?":
            break
    return dict(film=Path(p).name, yol=str(p), sure=round(n / FPS, 1), donuk_oran=round(oran, 1), canli_oran=round(canli, 1),
                donuk_en_uzun=round(en / 2, 1), donuk_yer=[round(bas / 2, 1), round((bas + en) / 2, 1)], acilis_donuk=round(acilis / 2, 1),
                serit="".join(durum), pencere=[None if v is None else round(v, 2) for v in pen])


def yargi(o):
    E, r = ESIK, []
    if o["donuk_oran"] > E["oran_uyari"]:
        r.append(("KALDI" if o["donuk_oran"] > E["oran_kaldi"] else "UYARI", "donuk kare", f"filmin %{o['donuk_oran']:.0f}'i donuk kare; duragan plani kisalt ya da gercek hareketli klip koy (kamera hareketi sayilmaz)"))
    if o["donuk_en_uzun"] > E["uzun_uyari"]:
        y = o["donuk_yer"]
        r.append(("KALDI" if o["donuk_en_uzun"] > E["uzun_kaldi"] else "UYARI", "donuk aralik", f"{o['donuk_en_uzun']} sn kesintisiz donuk ({y[0]}-{y[1]}. sn); en cok 1,5 sn"))
    if o["acilis_donuk"] >= E["acilis_uyari"]:
        r.append(("UYARI", "donuk acilis", f"ilk {o['acilis_donuk']} sn'de kimse kipirdamiyor; film hareketle acilsin"))
    return r


def serit_ciz(S, cikti):
    """Her film bir satir: yesil canli, sari az, kirmizi donuk. Yarim saniye = bir kutu."""
    import cv2
    k, sat = 14, 34
    en = max(len(o["serit"]) for o in S) * k + 330
    im = np.full((sat * len(S) + 30, en, 3), 255, np.uint8)
    renk = {"C": (120, 180, 60), "a": (90, 200, 235), "D": (70, 70, 215), "?": (200, 200, 200)}
    for j, o in enumerate(S):
        y = 8 + j * sat
        cv2.putText(im, f"{o['film'][:26]}", (6, y + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (40, 40, 40), 1, cv2.LINE_AA)
        for i, d in enumerate(o["serit"]):
            cv2.rectangle(im, (250 + i * k, y), (250 + i * k + k - 2, y + 22), renk[d], -1)
        cv2.putText(im, f"donuk %{o['donuk_oran']:.0f}", (250 + len(o["serit"]) * k + 6, y + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (40, 40, 40), 1, cv2.LINE_AA)
    Path(cikti).parent.mkdir(parents=True, exist_ok=True)
    cv2.imencode(Path(cikti).suffix or ".png", im)[1].tofile(str(cikti))


def main():
    ap = argparse.ArgumentParser(description="Donuk kare olcumu")
    ap.add_argument("film", nargs="+")
    ap.add_argument("--json")
    ap.add_argument("--serit")
    x = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    S, kaldi = [], 0
    for f in x.film:
        if not Path(f).is_file():
            sys.exit("HATA: dosya yok: " + f)
        o = olc(f)
        y = yargi(o)
        o["yargi"] = [list(t) for t in y]
        k = sum(t[0] == "KALDI" for t in y)
        kaldi += k
        print(f"{'KALDI ' if k else 'GECTI '} {o['film']}  {o['sure']} sn · donuk %{o['donuk_oran']:.0f} · canli %{o['canli_oran']:.0f} · en uzun donuk {o['donuk_en_uzun']} sn ({o['donuk_yer'][0]}-{o['donuk_yer'][1]}) · acilis {o['acilis_donuk']} sn")
        print("       " + o["serit"])
        for a, b, c in y:
            print(f"   {a:6} {b}: {c}")
        S.append(o)
    if x.serit:
        serit_ciz(S, x.serit)
        print("serit:", x.serit)
    if x.json:
        Path(x.json).write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding="utf-8")
    sys.exit(1 if kaldi else 0)


if __name__ == "__main__":
    main()
