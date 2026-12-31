"""Kare kukla: ayni kameradan iki kareden (ilk + son) Veo'suz hareketli cekim. Kredisiz, yerel, ekran karti istemez.

  python kare_kukla.py bak ilk.png son.png [--cikti bak.jpg]    ne degismis: parcalari numaralar, kutularini yazar
  python kare_kukla.py nokta ilk.png son.png --kutu x0,y0,x1,y1  iki karenin ayni yerini izgarali buyutur (goz, Morf noktasi okumak icin)
  python kare_kukla.py ornek                                    calisan iki ornek cekim betiginin yeri (kopyala, sayilari degistir)

Nasil: ikinci kare birinciye hizalanir ve rengi esitlenir; ikisi arasinda degisen cisim golgesiyle kesilir, arkasi oburunden dolar.
Boylece karakter yuzde yuz ayni kalir; Veo'daki bicim bozulmasi, kopya karakter ve iceri giren yagmur olmaz.
Uygun: ziplama, kayma, dusme, devrilme, yaslanma, goz acma/kapama, bakis, yaprak/kar/isik, zaman gecisi (coz), kucuk poz degisimi (Morf).
Uygun degil: uzun yuruyus, sarilma, giysi/kumas, su. Onlar icin ya cekimi "once / sonra" diye ikiye bol ya da Veo.
Butun konumlar ILK karenin kendi pikselidir. Yaninda ad_2x.png varsa (2 kat buyutulmus) goruntu ondan okunur, sayilar degismez.
"""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

W, H, FPS = 1080, 1920, 24


# ---------- zaman egrileri ----------
def yum(t, a=0.0, b=1.0):
    """a'dan b'ye yumusak 0..1"""
    t = np.clip((t - a) / max(b - a, 1e-6), 0, 1)
    return float(t * t * (3 - 2 * t))


def asip(t, a=0.0, b=1.0, s=1.7):
    """hedefi biraz asip oturan 0..1 (canli duran varis)"""
    t = np.clip((t - a) / max(b - a, 1e-6), 0, 1) - 1
    return float(t * t * ((s + 1) * t + s) + 1)


def dus(t, a, b, sek=0.05):
    """kendi agirligiyla dusen 0..1: yavas baslar, hizlanir, konunca hafif sallanip durur (uyuklayan bas, devrilen cisim)"""
    if t <= a:
        return 0.0
    u = (t - a) / (b - a)
    return float(u ** 2.4) if u < 1 else float(1 + sek * np.exp(-4.5 * (t - b)) * np.sin(2 * np.pi * 1.7 * (t - b)))


def yay(t, a, f=3.2, son=5.0):
    """a aninda vurulan yay: 1'den baslar, sallanarak 0'a iner (konma, carpma sonrasi titreme)"""
    return float(np.exp(-son * (t - a)) * np.cos(2 * np.pi * f * (t - a))) if t >= a else 0.0


def hoplar(t, t0, noktalar, ucus=0.30, temas=0.10, h=40):
    """noktalar: [(x, y), ...] basamak basamak ziplar. Doner: dict(x, y, yuk, sx, sy). Cikista esner, konunca ezilir."""
    P = [np.array(p, float) for p in noktalar]
    if t <= t0:
        return dict(x=P[0][0], y=P[0][1], yuk=0, sx=1, sy=1)
    u = t - t0
    for i in range(len(P) - 1):
        if u < temas:                                          # comelme
            e = np.sin(np.pi * u / temas) * (0.14 if i == 0 else 0.10)
            return dict(x=P[i][0], y=P[i][1], yuk=0, sx=1 + e * .8, sy=1 - e)
        u -= temas
        if u < ucus:
            k = u / ucus
            p = P[i] + (P[i + 1] - P[i]) * k
            e = 0.09 * abs(np.cos(np.pi * k)) * min(1, 9 * min(k, 1 - k))        # yere degerken bicim surekli kalir
            return dict(x=p[0], y=p[1], yuk=4 * h * k * (1 - k), sx=1 - e * .7, sy=1 + e)
        u -= ucus
    e = 0.15 * yay(u, 0, 3.4, 9)                               # son konus: ezil, sallan, dur
    return dict(x=P[-1][0], y=P[-1][1], yuk=0, sx=1 + e * .8, sy=1 - e)


def kirp(t, *anlar, sure=0.22):
    """goz kirpma: verilen anlarda 0 -> 1 -> 0"""
    return max([float(np.clip(1.35 * np.sin(np.pi * np.clip((t - a) / sure, 0, 1)), 0, 1)) for a in anlar] or [0.0])


def don(t, t0, sure=0.20):
    """yon degistirme: 1 -> -1 (kart gibi degil, hizli; ziplamayla birlikte kullan)"""
    return float(np.cos(np.pi * yum(t, t0, t0 + sure)))


# ---------- goruntu ----------
def oku(yol):
    k = os.path.splitext(yol)[0] + "_2x.png"
    im = cv2.imdecode(np.fromfile(yol, np.uint8), 1)
    if im is None:
        sys.exit(f"kare okunamadi: {yol}")
    if os.path.exists(k):
        return cv2.imdecode(np.fromfile(k, np.uint8), 1).astype(np.float32), im.shape[1], im.shape[0]
    return im.astype(np.float32), im.shape[1], im.shape[0]


class Kam:
    """Kamera penceresi: cx, cy ILK kare pikseli; z=1 butun genislik, z=2 yarisi. Kenardan tasmaz."""

    def __init__(s, S, cx=None, cy=None, z=1.0):
        w = min(S.w, S.h * W / H) / z
        h = w * H / W
        cx, cy = S.w / 2 if cx is None else cx, S.h / 2 if cy is None else cy
        s.x, s.y = float(np.clip(cx - w / 2, 0, S.w - w)), float(np.clip(cy - h / 2, 0, S.h - h))
        s.k = W / w

    def M(s):
        return np.array([[s.k, 0, -s.x * s.k], [0, s.k, -s.y * s.k], [0, 0, 1]], np.float64)

    def n(s, x, y):
        return (x - s.x) * s.k, (y - s.y) * s.k


def kam_yolu(S, t, duraklar):
    """duraklar: [(t, cx, cy, z), ...] arasinda yumusak gecer"""
    D = duraklar
    if t <= D[0][0]:
        return Kam(S, *D[0][1:])
    for a, b in zip(D, D[1:]):
        if t < b[0]:
            k = yum(t, a[0], b[0])
            return Kam(S, *[p + (q - p) * k for p, q in zip(a[1:], b[1:])])
    return Kam(S, *D[-1][1:])


class Sahne:
    def __init__(s, ilk, son=None):
        s.a, s.w, s.h = oku(ilk)
        s.q = s.a.shape[1] / s.w
        s.b = None
        if son:
            b = oku(son)[0]
            if b.shape != s.a.shape:
                b = cv2.resize(b, s.a.shape[1::-1], interpolation=cv2.INTER_AREA if b.shape[1] > s.a.shape[1] else cv2.INTER_CUBIC)
            s.b = s._hizala(b)
        s.P = s.a.copy()                                      # temiz arka plan; parca() cagrildikca bosalir
        s.iz = {"ilk": np.zeros(s.a.shape[:2], np.float32), "son": np.zeros(s.a.shape[:2], np.float32)}
        s.ortulu = np.zeros(s.a.shape[:2], np.float32)

    def _hizala(s, b):
        """Duzenleme modeli kareyi birkac piksel kaydirir ve rengini oynatir: yalniz degismeyen yerlere bakip geri alir."""
        o = 480 / s.a.shape[1]
        g = lambda im: cv2.GaussianBlur(cv2.cvtColor(cv2.resize(im, None, fx=o, fy=o, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY), (0, 0), 1)
        ga, gb = g(s.a), g(b)
        d = cv2.GaussianBlur(np.abs(ga - gb), (0, 0), 4)
        m = (d <= np.percentile(d, 70)).astype(np.uint8)
        T = np.eye(2, 3, dtype=np.float32)
        try:
            _, T = cv2.findTransformECC(ga, gb, T, cv2.MOTION_AFFINE, (3, 80, 1e-6), m, 3)
        except cv2.error:
            T = np.eye(2, 3, dtype=np.float32)
        s.ayri = np.abs(T[:, :2] - np.eye(2)).max() > .03 or np.abs(T[:, 2]).max() > 19 or not np.isfinite(T).all()
        if s.ayri:                                            # hizalama sapitti: sahne cok degismis ya da kamera ayni degil
            T = np.eye(2, 3, dtype=np.float32)
        T[:, 2] /= o
        s.kayma = float(np.abs(T - np.eye(2, 3)).max())
        b = cv2.warpAffine(b, T, s.a.shape[1::-1], flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        M = cv2.resize(m, s.a.shape[1::-1], interpolation=cv2.INTER_NEAREST) > 0
        for c in range(3):
            x, y = b[..., c][M][::37], s.a[..., c][M][::37]
            k = np.clip(np.std(y) / (np.std(x) + 1e-3), .85, 1.18)
            b[..., c] = (b[..., c] - x.mean()) * k + y.mean()
        return b

    def degisen(s, esik=22, enaz=0.00015):
        """Iki kare arasinda degisen parcalar: [(x0, y0, x1, y1, alan)] ilk kare pikseliyle, buyukten kucuge"""
        d = np.abs(cv2.GaussianBlur(s.a, (0, 0), 1.6 * s.q) - cv2.GaussianBlur(s.b, (0, 0), 1.6 * s.q)).max(2)
        k = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(r * s.q) | 1,) * 2)
        m = cv2.morphologyEx(cv2.morphologyEx((d > esik).astype(np.uint8), cv2.MORPH_OPEN, k(3)), cv2.MORPH_CLOSE, k(7))
        n, _, st, _ = cv2.connectedComponentsWithStats(m)
        R = [tuple(int(v / s.q) for v in (x, y, x + w, y + h)) + (a / m.size,) for x, y, w, h, a in st[1:] if a > enaz * m.size]
        return sorted(R, key=lambda r: -r[4])

    def parca(s, kutu, kare="ilk", pivot=None, esik=6, golge=True, dilim=None, tam=False):
        """kutu icindeki cismi keser. kare: cismin durdugu kare ('ilk' ya da 'son'); arkasi obur kareden bilinir.
        pivot: donme/ezilme merkezi (varsayilan: ayak alti). esik: kucult = daha cok sey cisim sayilir.
        dilim: kesimi sinirlayan cokgen [(x, y), ...] (iki cisim ayni kutudaysa, ya da yalniz bas/kol kesilecekse: dis kenari kaba,
        govdeye birlestigi yeri dikkatli ciz). tam=True: kutudaki karakterin degismeyen yerleri de dahil butunu (Morf icin)."""
        im, bos = (s.a, s.b) if kare == "ilk" else (s.b, s.a)
        q, n = s.q, 3
        x0, y0, x1, y1 = [int(round(v * q)) for v in kutu]
        I, B = im[y0:y1, x0:x1], bos[y0:y1, x0:x1]
        buyut = lambda z: cv2.resize(z, None, fx=n, fy=n, interpolation=cv2.INTER_CUBIC)
        lab = lambda z: cv2.cvtColor(np.clip(cv2.GaussianBlur(buyut(z), (0, 0), .55 * n * q), 0, 255).astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
        i, b = lab(I), lab(B)
        k = (i[..., :1] + 16) / (b[..., :1] + 16)                                               # golge uc kanali birlikte kisar: rengi degismez
        renk, dL = np.hypot(*np.moveaxis(i[..., 1:] - b[..., 1:] * k, 2, 0)), i[..., 0] - b[..., 0]
        kanit = np.maximum.reduce([renk / esik, dL / esik, (-dL - 5 * esik) / 10])              # farkli renk | daha parlak | golgeden koyu
        e = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(r * n * q) | 1,) * 2)
        m = np.ones(kanit.shape, np.uint8) if tam else (kanit > 1).astype(np.uint8)
        if dilim is not None:
            D = np.zeros_like(m)
            cv2.fillPoly(D, [np.int32([((px * q - x0) * n, (py * q - y0) * n) for px, py in dilim])], 1)
            m &= D
        m = _govde(cv2.morphologyEx(m, cv2.MORPH_CLOSE, e(3)), int(5 * n * q))
        m = _delik(m, np.hypot(renk, dL), (6 * n * q) ** 2)
        ayni = cv2.morphologyEx((np.hypot(renk, dL) < 1.2).astype(np.uint8), cv2.MORPH_OPEN, e(5))  # hic degismemis genis yer: arka plan
        if tam:
            ayni = np.hypot(renk, dL) if dilim is not None else None
        N = _model(buyut(I), m, ayni, tam, 12 * n * q)                                                           # kenari kesim modeli cizer, hangi cisim oldugunu fark secer
        m = m.astype(np.float32) if N is None else N
        if dilim is not None:
            m = m * cv2.GaussianBlur(D.astype(np.float32), (0, 0), 1.6 * n * q)                    # govdeyle birlesme yeri yumusak
        w, h = I.shape[1], I.shape[0]
        A = np.clip(cv2.resize(cv2.GaussianBlur(m, (0, 0), .85 * n * q), (w, h), interpolation=cv2.INTER_AREA) * 1.2 - .15, 0, 1)
        m1 = A > .5
        C = I.copy() if tam else (I - (1 - A[..., None]) * B) / np.maximum(A[..., None], .3)    # kenara karisan arka plani cikar (tam: arkasi bilinmez)
        ic = cv2.erode((A > .95).astype(np.float32), np.ones((3, 3)))
        komsu = cv2.GaussianBlur(I * ic[..., None], (0, 0), 2.2 * q) / np.maximum(cv2.GaussianBlur(ic, (0, 0), 2.2 * q), .02)[..., None]
        C = np.where(A[..., None] > .55, np.clip(C, 0, 255), np.clip(komsu, 0, 255))
        ck = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(r * q) | 1,) * 2)
        yakin = cv2.dilate((A > .02).astype(np.uint8), ck(5))
        oran = np.clip((cv2.GaussianBlur(I.mean(2), (0, 0), 1.5 * q) + 6) / (cv2.GaussianBlur(B.mean(2), (0, 0), 1.5 * q) + 6), .2, 1)
        oran = cv2.inpaint((oran * 255).astype(np.uint8), yakin, 4, cv2.INPAINT_TELEA).astype(np.float32) / 255
        g = _bagli((oran < .93).astype(np.uint8), cv2.dilate(yakin, ck(5)))                      # yalniz cisme degen golge
        g = cv2.GaussianBlur(cv2.dilate(g, ck(7)).astype(np.float32), (0, 0), 3 * q)
        ys, xs = np.nonzero(m1)
        if not len(ys):
            sys.exit("bu kutuda cisim bulunamadi: kutuyu, dilim cokgenini ya da esigi degistir")
        alt, boy = np.percentile(ys, 99.5), np.ptp(ys)                                          # golge ayak hizasinda kalir (havalaninca govde izi cikmasin)
        yer = np.clip((np.arange(h) - (alt - .30 * boy)) / (.18 * boy), 0, 1).astype(np.float32)[:, None]
        G = 1 - (1 - oran) * _kutu_yumusa(g, int(6 * q)) * yer
        pivot = pivot or (float(x0 + xs.mean()) / q, float(y0 + np.percentile(ys, 99.5)) / q)
        iz = np.zeros(s.a.shape[:2], np.float32)
        iz[y0:y1, x0:x1] = np.maximum(yakin, (G < .985) if golge else 0)
        s.iz[kare] = np.maximum(s.iz[kare], iz)
        if tam:
            s.ortulu = np.maximum(s.ortulu, iz)                                                 # Morf hep orter: burayi doldurmaya gerek yok
        s._bosalt()
        ys, xs = np.nonzero((A > .004) | ((G < .995) if golge else False))
        a, b, c, e_ = max(0, ys.min() - 2), ys.max() + 3, max(0, xs.min() - 2), xs.max() + 3
        return Parca(C[a:b, c:e_], A[a:b, c:e_], G[a:b, c:e_].astype(np.float32) if golge else None, (x0 + int(c), y0 + int(a)), q, pivot)

    def _bosalt(s):
        """temiz arka plan: ilk karedeki cisimlerin yeri son kareden, son karedekilerin yeri ilk kareden; ikisi ustusteyse icten doldur"""
        q = s.q
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(5 * q) | 1,) * 2)
        A, B = cv2.dilate(s.iz["ilk"], k), s.iz["son"]
        w = cv2.GaussianBlur(np.where(B > 0, 0, A), (0, 0), 1.2 * q)[..., None]
        s.P = s.a * (1 - w) + s.b * w
        iki = ((s.iz["ilk"] > 0) & (B > 0) & (s.ortulu == 0)).astype(np.uint8)
        if iki.any():
            s.P = cv2.inpaint(np.clip(s.P, 0, 255).astype(np.uint8), cv2.dilate(iki, k), int(4 * q), cv2.INPAINT_TELEA).astype(np.float32)

    def bolge(s, kutu, yumusak=8):
        """Iki karede baska duran kucuk yer (goz, kas, agiz): ciz(F, kam, oran) ile ilk halinden son haline gecer"""
        return Bolge(s, kutu, yumusak)

    def zemin(s, kam, im=None):
        im = s.P if im is None else im
        A = (kam.M() @ np.diag([1 / s.q, 1 / s.q, 1]))[:2]
        return cv2.warpAffine(im, A, (W, H), flags=cv2.INTER_AREA if kam.k < s.q else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

    def coz(s, kam, oran):
        """butun kare ilk -> son (zaman gecisi, isik degisimi)"""
        return s.zemin(kam, s.P * (1 - oran) + s.b * oran)


_SES = []


def _model(I, fark, ayni, tam=False, kenar=36):
    """rembg (isnet) maskesi, yalniz farkin oldugu yerde. Kurulu degilse ya da farkla uyusmuyorsa None."""
    try:
        from rembg import new_session, remove
        if not _SES:
            _SES.append(new_session("isnet-general-use", providers=["CPUExecutionProvider"]))
        N = remove(np.clip(I, 0, 255).astype(np.uint8)[..., ::-1].copy(), session=_SES[0], only_mask=True).astype(np.float32) / 255
    except Exception as h:
        print("kesim modeli yok, fark maskesi kullanildi:", str(h)[:80])
        return None
    N = np.clip((N - .22) / .45, 0, 1)
    if tam and ayni is not None:                                                                 # bas/kol: disariya bagli, degismemis yer arka plandir
        dis = N < .1
        esik = np.clip(1.5 * np.percentile(ayni[dis], 90), 1.6, 9) if dis.any() else 1.6         # iki karenin arka plani ne kadar oynuyorsa o kadar
        z = cv2.morphologyEx((ayni < esik).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        z = cv2.morphologyEx(z, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
        z &= (cv2.distanceTransform(1 - dis.astype(np.uint8), cv2.DIST_L2, 3) < kenar).astype(np.uint8)  # yalniz dis kenarda ara; govdenin ici kimildamasa da cisimdir
        ayni = _bagli(z | dis.astype(np.uint8), dis.astype(np.uint8)) & z
    if ayni is not None:
        N = N * (1 - cv2.GaussianBlur(ayni.astype(np.float32), (0, 0), 1.5))
    n, L = cv2.connectedComponents((N > .3).astype(np.uint8), connectivity=8)
    if n > 2 and not tam:                                                                       # farkla en cok ortusen govde + ona ait kucukler
        pay = [(fark[L == i] > 0).mean() if i else 0 for i in range(n)]
        N = N * cv2.dilate(np.isin(L, [i for i in range(1, n) if pay[i] > .3]).astype(np.uint8), np.ones((5, 5), np.uint8))
    if tam:                                                                                     # cisme yapisan arka plan kirintisini at
        r = max(3, I.shape[1] // 200) | 1
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r))
        m = cv2.morphologyEx((N > .5).astype(np.uint8), cv2.MORPH_OPEN, k)
        if not m.any():
            return N
        m = _govde(m, 2)
        g = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (6 * r + 1, 6 * r + 1))                 # arkasiyla ayni renkte diye oyulan yeri geri koy
        oyuk = cv2.morphologyEx(m, cv2.MORPH_CLOSE, g) & (1 - cv2.dilate(m, k)) & fark
        oyuk = cv2.dilate(cv2.morphologyEx(oyuk, cv2.MORPH_OPEN, k), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
        return np.maximum(N * cv2.dilate(m, k), cv2.GaussianBlur(oyuk.astype(np.float32), (0, 0), 1))
    M = N > .5
    ort = (M & (fark > 0)).sum() / max(1, (M | (fark > 0)).sum())
    if ort < .6:
        print(f"kesim modeli farkla uyusmadi (%{ort * 100:.0f}), fark maskesi kullanildi")
        return None
    return N


def _govde(m, yakin):
    """en buyuk parca + ona cok yakin kucukler (ince bacak, tuy ucu)"""
    n, L, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    if n < 2:
        sys.exit("bu kutuda cisim bulunamadi: kutuyu ya da esigi degistir (once 'bak' komutu)")
    b = 1 + int(np.argmax(st[1:, 4]))
    u = cv2.distanceTransform((L != b).astype(np.uint8), cv2.DIST_L2, 3)
    T = (L == b).astype(np.uint8)
    for i in range(1, n):
        if i != b and 12 < st[i, 4] and u[L == i].min() < yakin and u[L == i].max() < yakin * 4:
            T[L == i] = 1
    return T


def _delik(m, fark, buyuk):
    """icteki delikleri doldurur; arkasi gercekten gorunen buyuk delik (bacak arasi, kulp) acik kalir"""
    n, L, st, _ = cv2.connectedComponentsWithStats(1 - m, connectivity=4)
    h, w = m.shape
    for i in range(1, n):
        x, y, bw, bh, a = st[i]
        if x > 0 and y > 0 and x + bw < w and y + bh < h and not (a > buyuk and np.median(fark[L == i]) < 4):
            m[L == i] = 1
    return m


def _bagli(m, tohum):
    n, L = cv2.connectedComponents(m, connectivity=8)
    return np.isin(L, np.setdiff1d(np.unique(L[tohum > 0]), [0])).astype(np.uint8)


def _kutu_yumusa(m, p):
    e = np.ones(m.shape, np.float32)
    e[:p] *= np.linspace(0, 1, p)[:, None]; e[-p:] *= np.linspace(1, 0, p)[:, None]
    e[:, :p] *= np.linspace(0, 1, p)[None]; e[:, -p:] *= np.linspace(1, 0, p)[None]
    return m * e


class Parca:
    def __init__(s, C, A, G, o, q, pivot):
        s.a, s.c, s.g, s.o, s.q, s.p, s.gz = A, (C * A[..., None]).astype(np.float32), G, o, q, pivot, []

    def goz(s, x, y, rx, ry, kirpik=(30, 36, 48)):
        """goz kapagi: sonra ciz(..., kapak=0..1). (x, y) goz ortasi, cismin kesildigi karedeki yeri; kapak rengi gozun ustundeki tuyden alinir"""
        s.gz.append((x * s.q - s.o[0], y * s.q - s.o[1], rx * s.q, ry * s.q, np.array(kirpik, np.float32)))
        return s

    def _kapakli(s, kapak):
        C = s.c.copy()
        for X, Y, RX, RY, kir in s.gz:
            x0, x1, y0, y1 = int(max(0, X - RX - 3)), int(min(C.shape[1], X + RX + 4)), int(max(0, Y - RY - 3)), int(min(C.shape[0], Y + RY + 4))
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
            u, v = (xx - X) / RX, (yy - Y) / RY
            ic = np.clip((1.06 - np.sqrt(u * u + v * v)) * RX / 1.3, 0, 1)
            sinir = -1.1 + 2.0 * kapak - .30 * kapak * u * u
            lid = np.clip((sinir - v) * RY / 1.3 + .5, 0, 1) * ic
            tex = cv2.remap(s.c, xx, (Y - RY * (1.10 + .40 * (1 - (v + 1) / 2))).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            tex = tex * (1 - .20 * np.exp(-((v - sinir) / .35) ** 2))[..., None]
            K = C[y0:y1, x0:x1] * (1 - lid[..., None]) + tex * lid[..., None]
            cz = (np.exp(-((v - sinir) * RY / 1.1) ** 2) * ic * min(1, kapak * 3) * .8)[..., None]
            C[y0:y1, x0:x1] = K * (1 - cz) + kir * cz
        return C

    def _X(s, kam, x, y, aci, sx, sy, ayna):
        c, n = np.cos(np.radians(aci)), np.sin(np.radians(aci))
        px, py = s.p
        T = lambda a, b: np.array([[1, 0, a], [0, 1, b], [0, 0, 1.0]])
        R = np.array([[c, -n, 0], [n, c, 0], [0, 0, 1]]) @ np.diag([sx * ayna, sy, 1])
        return kam.M() @ T(x, y) @ R @ T(-px, -py) @ np.diag([1 / s.q, 1 / s.q, 1]) @ T(*s.o)

    def ciz(s, F, kam, x=None, y=None, yuk=0, aci=0, sx=1, sy=1, ayna=1, op=1, golge=1, kapak=0):
        """Cismi, pivotu (x, y) noktasina gelecek bicimde cizer; yuk: yerden yukseklik (golge yerde kalir, solar)."""
        x, y = s.p[0] if x is None else x, s.p[1] if y is None else y
        if s.g is not None and golge > 0:
            g = golge * op * max(.0, 1 - yuk / 130)
            X = s._X(kam, x, y, 0, 1 + yuk / 400, 1, 1 if ayna > 0 else -1)
            r = _roi(X, s.a.shape)
            if r:
                x0, y0, x1, y1 = r
                Y = X.copy(); Y[0, 2] -= x0; Y[1, 2] -= y0
                L = cv2.warpAffine(s.g, Y[:2], (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderValue=1)
                F[y0:y1, x0:x1] *= (1 - (1 - L) * g)[..., None]
        X = s._X(kam, x, y - yuk, aci, sx, sy, ayna)
        r = _roi(X, s.a.shape)
        if r:
            x0, y0, x1, y1 = r
            X[0, 2] -= x0; X[1, 2] -= y0
            f = cv2.INTER_AREA if kam.k < s.q else cv2.INTER_CUBIC
            A = np.clip(cv2.warpAffine(s.a, X[:2], (x1 - x0, y1 - y0), flags=f), 0, 1)[..., None] * op
            C = cv2.warpAffine(s._kapakli(kapak) if kapak > .02 and s.gz else s.c, X[:2], (x1 - x0, y1 - y0), flags=f) * op
            F[y0:y1, x0:x1] = F[y0:y1, x0:x1] * (1 - A) + np.clip(C, 0, 255)
        return F


def _roi(X, sekil, pay=3):
    h, w = sekil[:2]
    k = (X @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1.0]]))[:2]
    x0, y0 = np.floor(k.min(1)).astype(int) - pay
    x1, y1 = np.ceil(k.max(1)).astype(int) + pay
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    return (x0, y0, x1, y1) if x1 - x0 > 1 and y1 - y0 > 1 else None


def oynat(F, kam, t, poz, n=5, obtur=.4):
    """poz(t) -> dict(parca=..., x=, y=, yuk=, aci=, sx=, sy=, ayna=). Hizli harekette hareket bulanikligi verir."""
    P = [poz(t - obtur / FPS * i / (n - 1)) for i in range(n)]
    a, b = P[0], P[-1]
    hiz = max(abs(a.get("x", 0) - b.get("x", 0)), abs((a.get("y", 0) - a.get("yuk", 0)) - (b.get("y", 0) - b.get("yuk", 0)))) * kam.k + 3 * abs(a.get("aci", 0) - b.get("aci", 0))
    if hiz < 2.5:
        d = dict(a); p = d.pop("parca")
        return p.ciz(F, kam, **d)
    R = []
    for d in P:
        p = d["parca"]
        for yuk in (0, d.get("yuk", 0)):
            r = _roi(p._X(kam, d.get("x", p.p[0]), d.get("y", p.p[1]) - yuk, d.get("aci", 0) if yuk else 0, d.get("sx", 1) * 1.1, d.get("sy", 1), d.get("ayna", 1)), p.a.shape, 12)
            R += [r] if r else []
    if not R:
        return F
    x0, y0, x1, y1 = min(r[0] for r in R), min(r[1] for r in R), max(r[2] for r in R), max(r[3] for r in R)
    asil = F[y0:y1, x0:x1].copy()
    T = np.zeros_like(asil)
    for d in P:
        d = dict(d)
        F[y0:y1, x0:x1] = asil
        d.pop("parca").ciz(F, kam, **d)
        T += F[y0:y1, x0:x1]
    F[y0:y1, x0:x1] = T / n
    return F


class Bolge:
    def __init__(s, S, kutu, yum_):
        q = S.q
        x0, y0, x1, y1 = [int(v * q) for v in kutu]
        s.b, s.o, s.q = S.b[y0:y1, x0:x1], (x0, y0), q
        s.m = _kutu_yumusa(np.ones((y1 - y0, x1 - x0), np.float32), max(2, int(yum_ * q)))

    def ciz(s, F, kam, oran, kapak=None):
        """kapak: goz kapagi gibi ortadan acilir; deger = goz ortasinin kutudaki yeri (0 ust, 1 alt)"""
        if oran <= 0:
            return F
        m = s.m
        if kapak is not None and oran < 1:
            v = np.abs(np.linspace(0, 1, m.shape[0]) - kapak) / max(kapak, 1 - kapak)
            m = m * np.clip((oran * 1.25 - v) / .22 + .5, 0, 1)[:, None].astype(np.float32)
        else:
            m = m * oran
        X = kam.M() @ np.diag([1 / s.q, 1 / s.q, 1]) @ np.array([[1, 0, s.o[0]], [0, 1, s.o[1]], [0, 0, 1.0]])
        r = _roi(X, m.shape)
        if r:
            x0, y0, x1, y1 = r
            X[0, 2] -= x0; X[1, 2] -= y0
            A = cv2.warpAffine(m, X[:2], (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)[..., None]
            C = cv2.warpAffine(s.b, X[:2], (x1 - x0, y1 - y0), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            F[y0:y1, x0:x1] = F[y0:y1, x0:x1] * (1 - A) + C * A
        return F


def bur(F, kam, L):
    """Yerel buruma: nefes, bas egme, titreme. L = [(x, y, rx, ry, dx, dy, buyut)]; buyut .02 = %2 sisme, kenarda sonumlu"""
    for x, y, rx, ry, dx, dy, bu in L:
        if abs(dx) + abs(dy) < .02 and abs(bu) < .001:
            continue
        X, Y = kam.n(x, y)
        RX, RY = rx * kam.k, ry * kam.k
        x0, x1, y0, y1 = int(max(0, X - RX)), int(min(W, X + RX)), int(max(0, Y - RY)), int(min(H, Y + RY))
        if x1 - x0 < 4 or y1 - y0 < 4:
            continue
        w, h, n = x1 - x0, y1 - y0, 4
        yy, xx = np.mgrid[y0 + (n - 1) / 2:y1 + n - 1:n, x0 + (n - 1) / 2:x1 + n - 1:n].astype(np.float32)
        g = np.clip(1 - np.sqrt(((xx - X) / RX) ** 2 + ((yy - Y) / RY) ** 2), 0, 1)
        g = g * g * (3 - 2 * g)
        D = np.dstack([dx * kam.k * g + (xx - X) * bu * g, dy * kam.k * g + (yy - Y) * bu * g]).astype(np.float32)
        D = cv2.resize(D, (D.shape[1] * n, D.shape[0] * n), interpolation=cv2.INTER_LINEAR)[:h, :w]
        F[y0:y1, x0:x1] = cv2.remap(F, np.arange(x0, x1, dtype=np.float32)[None] - D[..., 0], np.arange(y0, y1, dtype=np.float32)[:, None] - D[..., 1],
                                    cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return F


# ---------- ortam ----------
class CamYagmuru:
    """Yalniz pencere camininda kayan damlalar (iceri yagmaz). elips: (x, y, rx, ry)"""

    def __init__(s, elips, adet=34, seed=3):
        r = np.random.default_rng(seed)
        s.e = elips
        s.D = [(r.uniform(-1, 1), r.uniform(0, 1), r.uniform(.5, 1.5), r.uniform(9, 26), r.uniform(.35, 1)) for _ in range(adet)]

    def ciz(s, F, kam, t):
        x, y, rx, ry = s.e
        X, Y = kam.n(x, y)
        RX, RY = rx * kam.k, ry * kam.k
        x0, x1, y0, y1 = int(max(0, X - RX)), int(min(W, X + RX)), int(max(0, Y - RY)), int(min(H, Y + RY))
        if x1 - x0 < 4 or y1 - y0 < 4:
            return F
        K = np.zeros((y1 - y0, x1 - x0), np.float32)
        for u, f, v, boy, a in s.D:
            yy = (f + t * v) % 1.25 - .12
            px, py = X + u * RX - x0, Y - RY + yy * 2 * RY - y0
            cv2.line(K, (int(px * 8), int(py * 8)), (int(px * 8), int((py + boy * kam.k) * 8)), a, max(1, int(.9 * kam.k)), cv2.LINE_AA, 3)
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        m = np.clip((1 - np.sqrt(((xx - X) / RX) ** 2 + ((yy - Y) / RY) ** 2)) * 9, 0, 1)
        A = (cv2.GaussianBlur(K, (0, 0), .5 * kam.k) * m * .55)[..., None]
        F[y0:y1, x0:x1] = F[y0:y1, x0:x1] * (1 - A) + np.array([250, 235, 215], np.float32) * A
        return F


def ates_isigi(F, kam, t, x, y, r=420, guc=.06, renk=(.55, .85, 1.1)):
    """Ocak/fener isigi: (x, y) cevresinde duzensiz sicak titreme"""
    k = .5 * np.sin(7.1 * t) + .3 * np.sin(12.7 * t + 1.3) + .35 * np.sin(3.3 * t + .4) + .2 * np.sin(21 * t + 2)
    X, Y = kam.n(x, y)
    yy, xx = np.mgrid[4:H:8, 4:W:8].astype(np.float32)
    g = 1 + guc * k * np.exp(-((xx - X) ** 2 + (yy - Y) ** 2) / (r * kam.k) ** 2)[..., None] * np.array(renk, np.float32)
    return cv2.multiply(F, cv2.resize(g.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR))


def keskin(F, guc=.45, r=1.7):
    """buyutulen karenin yumusakligini alir; son adimda kullan"""
    return cv2.addWeighted(F, 1 + guc, cv2.GaussianBlur(F, (0, 0), r), -guc, 0)


class Ucusan:
    """Havada suzulen yaprak, kar, toz. bicim: 'kar' | 'yaprak'; renk BGR"""

    def __init__(s, S, adet=26, bicim="kar", renk=(255, 250, 244), boy=(2.0, 5.0), hiz=(10, 60), seed=5):
        r = np.random.default_rng(seed)
        s.S, s.b, s.r, s.v = S, bicim, renk, hiz
        s.D = [(r.uniform(0, S.w), r.uniform(0, S.h), r.uniform(*boy), r.uniform(.6, 1.4), r.uniform(0, 6.3)) for _ in range(adet)]

    def ciz(s, F, kam, t):
        for x, y, b, v, f in s.D:
            X = (x + s.v[0] * v * t + 14 * np.sin(1.1 * t * v + f)) % s.S.w
            Y = (y + s.v[1] * v * t) % s.S.h
            px, py = kam.n(X, Y)
            R = b * kam.k
            if not (-R < px < W + R and -R < py < H + R):
                continue
            n = int(R * 2) + 3
            x0, y0, x1, y1 = max(0, int(px) - n), max(0, int(py) - n), min(W, int(px) + n), min(H, int(py) + n)
            if x1 <= x0 or y1 <= y0:
                continue
            K = np.zeros((y1 - y0, x1 - x0), np.float32)
            m = (int((px - x0) * 8), int((py - y0) * 8))
            if s.b == "kar":
                cv2.circle(K, m, int(R * 8), .85, -1, cv2.LINE_AA, 3)
            else:
                cv2.ellipse(K, m, (int(R * 8), int(R * 8 * (.25 + .3 * abs(np.cos(2.3 * t * v + f))))), float(np.degrees(f + 1.7 * t * v)), 0, 360, .95, -1, cv2.LINE_AA, 3)
            K = cv2.GaussianBlur(K, (0, 0), max(.6, R * .16))[..., None]
            F[y0:y1, x0:x1] = F[y0:y1, x0:x1] * (1 - K) + np.array(s.r, np.float32) * K
        return F


# ---------- poz degisimi ----------
class Morf:
    """Ayni karakterin iki pozu arasinda bukulerek gecis. noktalar: [((xa, ya), (xb, yb)), ...] ilk karede ve son karede AYNI yer
    (burun ucu, goz, kulak dibi, agiz kosesi, alin, cene; govdeye birlestigi yerde de iki uc). 8-20 nokta yeter, 'nokta' komutuyla okunur.
    Kalan kucuk kaymayi optik akis kendisi kapatir; bu yuzden gecis ortasinda cift goruntu olmaz."""

    def __init__(s, S, parca_a, parca_b, noktalar, izgara=12, en_cok=9):
        s.S, s.pa, s.pb = S, parca_a, parca_b
        s.A = np.array([p[0] for p in noktalar], np.float32)
        s.B = np.array([p[1] for p in noktalar], np.float32)
        k = [(p.o[0] / p.q, p.o[1] / p.q, (p.o[0] + p.a.shape[1]) / p.q, (p.o[1] + p.a.shape[0]) / p.q) for p in (parca_a, parca_b)]
        s.k = (min(k[0][0], k[1][0]), min(k[0][1], k[1][1]), max(k[0][2], k[1][2]), max(k[0][3], k[1][3]))
        s.iz, q = izgara, S.q
        w, h = int((s.k[2] - s.k[0]) * q), int((s.k[3] - s.k[1]) * q)
        G = []
        for p, hedef in ((s.pa, s.A), (s.pb, s.B)):
            M = s._harita((s.A + s.B) / 2, hedef, s.k[0], s.k[1], 1 / q, w, h) * p.q - np.array(p.o, np.float32)
            a = cv2.remap(p.a, M, None, cv2.INTER_LINEAR)[..., None]
            G.append(cv2.cvtColor(np.clip(cv2.remap(p.c, M, None, cv2.INTER_LINEAR) + 90 * (1 - a), 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY))
        f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(*G, None)
        f = cv2.GaussianBlur(cv2.medianBlur(f, 5), (0, 0), 3 * q) / q
        s.f = f * np.minimum(1, en_cok / np.maximum(np.hypot(f[..., 0], f[..., 1]), 1e-3))[..., None]
        s.kalan = float(np.percentile(np.hypot(f[..., 0], f[..., 1]), 95))

    @staticmethod
    def _tps(P, V, Q):
        """P noktalarinda V degerlerini alan ince plaka yuzeyinin Q'daki degeri"""
        n = len(P)
        U = lambda d2: np.where(d2 > 0, .5 * d2 * np.log(np.maximum(d2, 1e-9)), 0)
        K = U(((P[:, None] - P[None]) ** 2).sum(2)) + np.eye(n) * 40
        L = np.block([[K, np.ones((n, 1)), P], [np.ones((1, n)), np.zeros((1, 3))], [P.T, np.zeros((2, 3))]])
        w = np.linalg.solve(L, np.vstack([V, np.zeros((3, V.shape[1]))]))
        return U(((Q[:, None] - P[None]) ** 2).sum(2)) @ w[:n] + np.hstack([np.ones((len(Q), 1)), Q]) @ w[n:]

    def _harita(s, P, V, x0, y0, adim, w, h):
        """(x0, y0)'dan adim adim giden w x h resmin her noktasi icin V uzayindaki yer (kaba izgarada hesaplar, buyutur)"""
        iz = s.iz
        gx, gy = x0 + np.arange(0, w + iz, iz) * adim, y0 + np.arange(0, h + iz, iz) * adim
        M = s._tps(P, V, np.stack(np.meshgrid(gx, gy), 2).reshape(-1, 2)).reshape(len(gy), len(gx), 2).astype(np.float32)
        yx = np.mgrid[0:h, 0:w].astype(np.float32) / iz
        return cv2.remap(M, yx[1], yx[0], cv2.INTER_LINEAR)

    def ciz(s, F, kam, oran, karis=None, ek=None):
        """oran 0..1: bicim (biraz asabilir); karis 0..1: doku karisimi (varsayilan: ortada hizli gecer). ek: noktalara kayma (n, 2)"""
        karis = yum(oran, .30, .70) if karis is None else karis
        T = s.A + (s.B - s.A) * oran + (0 if ek is None else np.asarray(ek, np.float32))
        x0, y0 = kam.n(s.k[0], s.k[1]); x1, y1 = kam.n(s.k[2], s.k[3])
        x0, y0, x1, y1 = max(0, int(x0) - 20), max(0, int(y0) - 20), min(W, int(x1) + 20), min(H, int(y1) + 20)
        w, h = x1 - x0, y1 - y0
        if w < 4 or h < 4:
            return F
        har = lambda hedef: s._harita(T, hedef, kam.x + x0 / kam.k, kam.y + y0 / kam.k, 1 / kam.k, w, h)
        f = 0
        if 0 < karis < 1:
            f = cv2.remap(s.f, ((har((s.A + s.B) / 2) - np.array(s.k[:2], np.float32)) * s.S.q).astype(np.float32), None, cv2.INTER_LINEAR)
        AA, CC = np.zeros((h, w), np.float32), np.zeros((h, w, 3), np.float32)
        for p, hedef, g, kay in ((s.pa, s.A, 1 - karis, -karis), (s.pb, s.B, karis, 1 - karis)):
            if g <= 0:
                continue
            M = ((har(hedef) + kay * f) * p.q - np.array(p.o, np.float32)).astype(np.float32)
            AA += cv2.remap(p.a, M, None, cv2.INTER_LINEAR) * g
            CC += cv2.remap(p.c, M, None, cv2.INTER_CUBIC) * g
        AA = np.clip(AA, 0, 1)[..., None]
        F[y0:y1, x0:x1] = F[y0:y1, x0:x1] * (1 - AA) + np.clip(CC, 0, 255)
        return F


    def goster(s, cikti):
        """denetim resmi: iki kesim (mor fonda) + gecisin bes ani, buyutulmus. Tam cizimden once buna bak."""
        x0, y0, x1, y1 = s.k
        z = max(1.0, min(s.S.w / max((x1 - x0) * 1.25, (y1 - y0) * 1.25 * W / H), 6))
        kam = Kam(s.S, (x0 + x1) / 2, (y0 + y1) / 2, z)
        mor = np.full((H, W, 3), (200, 60, 200), np.float32)
        L = [s.pa.ciz(mor.copy(), kam), s.pb.ciz(mor.copy(), kam)] + [s.ciz(s.S.zemin(kam), kam, o) for o in (0, .35, .5, .65, 1)]
        a, b = max(0, int(kam.n(0, y0)[1]) - 40), min(H, int(kam.n(0, y1)[1]) + 40)
        im = np.hstack([cv2.convertScaleAbs(cv2.max(f[a:b], 0)) for f in L])
        cv2.imencode(".jpg", cv2.resize(im, None, fx=2300 / im.shape[1], fy=2300 / im.shape[1], interpolation=cv2.INTER_AREA))[1].tofile(cikti)
        print("denetim resmi:", cikti)


# ---------- cikti ----------
def cek(cikti, sn, kare, isci=4, crf=16):
    """kare(t) -> 1080x1920 BGR; mp4 yazar, yanina hareket seridi koyar"""
    n = round(sn * FPS)
    os.makedirs(os.path.dirname(os.path.abspath(cikti)), exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", str(crf), "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", cikti], stdin=subprocess.PIPE)
    K = []
    with ThreadPoolExecutor(isci) as h:
        for i in range(0, n, isci * 4):
            for j, F in enumerate(h.map(lambda k: cv2.convertScaleAbs(cv2.max(kare(k / FPS), 0)), range(i, min(n, i + isci * 4)))):
                p.stdin.write(F.tobytes())
                if (i + j) % max(1, n // 12) == 0:
                    K.append(cv2.resize(F, (225, 400), interpolation=cv2.INTER_AREA))
    p.stdin.close()
    if p.wait():
        sys.exit("ffmpeg yazamadi")
    K = K[:12]
    K += [np.zeros_like(K[0])] * (-len(K) % 6)
    cv2.imencode(".jpg", np.vstack([np.hstack(K[i:i + 6]) for i in range(0, len(K), 6)]))[1].tofile(os.path.splitext(cikti)[0] + "_serit.jpg")
    print(cikti, n, "kare")


def bak(ilk, son, cikti):
    S = Sahne(ilk, son)
    R = S.degisen()
    im = np.clip(np.hstack([S.a, S.b]), 0, 255).astype(np.uint8)
    print(f"kare {S.w}x{S.h} | iki kare arasi kayma {S.kayma:.2f} px (duzeltildi) | degisen {len(R)} parca")
    for i, (x0, y0, x1, y1, a) in enumerate(R, 1):
        print(f"  {i}: ({x0}, {y0}, {x1}, {y1})  alan %{a * 100:.1f}")
        for o in (0, S.a.shape[1]):
            cv2.rectangle(im, (int(x0 * S.q) + o, int(y0 * S.q)), (int(x1 * S.q) + o, int(y1 * S.q)), (60, 60, 255), 3)
            cv2.putText(im, str(i), (int(x0 * S.q) + o + 6, int(y0 * S.q) + 34), 0, 1.2, (60, 255, 255), 3, cv2.LINE_AA)
    im = cv2.resize(im, None, fx=1500 / im.shape[1], fy=1500 / im.shape[1], interpolation=cv2.INTER_AREA)
    cv2.imencode(".jpg", im)[1].tofile(cikti)
    print("resim:", cikti)
    a = 100 * sum(r[4] for r in R)
    print(f"toplam degisen alan %{a:.1f} ->", "hizalama tutmadi: kameralar ayni mi, bak" if S.ayri else "KODLA: yer degistiren cisme parca, bas/kol degisimine Morf" if a <= 6 else
          "once kodla dene (Morf, ya da cekimi once/sonra diye bol); tutmazsa Veo" if a <= 12 else "yalniz isik/kar/yaprak degistiyse coz + Ucusan ile kodla; karakter butunuyle yer degistirdiyse Veo")


def nokta(ilk, son, kutu, cikti):
    """iki karenin ayni yerini izgarali buyutur: Morf noktalari, goz yeri, bolge kutusu buradan okunur"""
    S = Sahne(ilk, son)
    x0, y0, x1, y1 = [int(v) for v in kutu.split(",")]
    k = 760 / max(x1 - x0, (y1 - y0) * .8)
    G = []
    for im in (S.a, S.b):
        c = im[int(y0 * S.q):int(y1 * S.q), int(x0 * S.q):int(x1 * S.q)]
        c = np.clip(cv2.resize(c, (int((x1 - x0) * k), int((y1 - y0) * k)), interpolation=cv2.INTER_CUBIC), 0, 255).astype(np.uint8)
        a = 10 if x1 - x0 < 130 else 20 if x1 - x0 < 330 else 50
        for v in range((x0 // a + 1) * a, x1, a):
            X = int((v - x0) * k)
            c[:, X] = c[:, X] // 2 + np.array([100, 110, 0], np.uint8)
            cv2.putText(c, str(v), (X + 2, 12), 0, .42, (80, 255, 255), 1, cv2.LINE_AA)
        for v in range((y0 // a + 1) * a, y1, a):
            Y = int((v - y0) * k)
            c[Y] = c[Y] // 2 + np.array([100, 110, 0], np.uint8)
            cv2.putText(c, str(v), (2, Y - 3), 0, .42, (80, 255, 255), 1, cv2.LINE_AA)
        G.append(c)
    cv2.imencode(".jpg", np.hstack([G[0], np.full((G[0].shape[0], 8, 3), 255, np.uint8), G[1]]))[1].tofile(cikti)
    print("resim (sol ilk, sag son; sayilar kare pikseli):", cikti)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("is_", choices=("bak", "nokta", "ornek"), metavar="bak|nokta|ornek")
    ap.add_argument("kareler", nargs="*")
    ap.add_argument("--kutu", help="nokta icin: x0,y0,x1,y1")
    ap.add_argument("--cikti", default="bak.jpg")
    x = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if x.is_ == "ornek":
        k = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ornek")
        for ad, ne in (("kare_kukla_zipla.py", "cisim yer degistirir: donus, hoplama, goz kirpma, konunca yaylanma"), ("kare_kukla_poz.py", "bas duser, goz kapanir: iki poz arasi Morf")):
            print(os.path.join(k, ad), "-", ne)
    elif len(x.kareler) != 2:
        sys.exit("iki kare ver: ilk.png son.png")
    elif x.is_ == "nokta":
        nokta(*x.kareler, x.kutu or sys.exit("--kutu x0,y0,x1,y1 gerekli"), x.cikti)
    else:
        bak(*x.kareler, x.cikti)


if __name__ == "__main__":
    main()
