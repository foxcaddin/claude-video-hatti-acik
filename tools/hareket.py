"""Kukla oyunculugu: gorsel + kod filmlerde karakter robot gibi durmasin diye. Yalniz sayi uretir; her motorla calisir (motor.py, kare_kukla, Blender).
Zaman saniyedir (30 fps motorda t = f / 30).   from hareket import *   (sys.path'e ~/.claude/tools eklenir)

  nod  = akis(t, [(0, 0), (.6, .12), (1.5, .05), (2.2, .2)])     pozlardan DURMADAN gecer; tek tek yumusatma her pozda durdurur (robot)
  nod += .012 * bosta(t, 1)                                        durus sirasinda da yasar; her kanala ayri tohum
  bas  = kendi(t) + karsi(govde, t)                                govde egilince bas 0,11 sn sonra kendini dogrultur
  kol += takip(ust_kol, t)                                         alt parca ust parcadan gec gelir (kulak, el, kuyruk, atki)
  tail = kuyruk(t, 7, .09, periyot=1.3, baba=govde)                uca dogru buyuyen ve geciken dalga
  lid  = kirp(t, kirpmalar(0, 5, tohum=3, don=[1.2]))              hizli kapanir (0,11), yavas acilir (0,19); bas donerken kirpar
  goz, bas = bakis(t, [(0, (0, 0)), (1.2, (.5, -.2))])             once goz atlar, bas arkadan gelir, goz ortaya doner
  hx   = firla(t, 1.2, 0, 160)                                     vurgu: geri cekilir, 3 karede gider, hafif tasar, DURUR (buyuk ve hizli an)
  yuk, sy = inis(t, temas=1.0, yuk=60);  sx, sy = ez(sy)           dusme, ezilme, toparlanma; hacim korunur
  print(denetle(poz, 0, 5))                                        poz(t) -> sozluk; donuk kare ve robot durak sayar. Donuk %0, durak 0 olmali.

Olculer: rossark-motion-skill (MIT), 2026-12-22'de Karabas kuklasinda denendi. firla: 8 iyi cizgi filmin kare kare olcusunden (2026-12-24).
"""
import math

_k = lambda x: 0. if x <= 0 else 1. if x >= 1 else x
yumusak = lambda x: _k(x) ** 2 * (3 - 2 * _k(x))
cikis = lambda x: 1 - (1 - _k(x)) ** 3


def akis(t, K):
    """K = [(sn, deger ya da demet), ...]. Tekduze kubik: hizi kesilmez, hicbir pozu asmaz. Beklemek icin ayni degeri iki kez yaz."""
    if isinstance(K[0][1], (tuple, list)): return tuple(akis(t, [(a, v[i]) for a, v in K]) for i in range(len(K[0][1])))
    if t <= K[0][0]: return float(K[0][1])
    if t >= K[-1][0]: return float(K[-1][1])
    T, V = [a for a, _ in K], [float(v) for _, v in K]; h = [b - a for a, b in zip(T, T[1:])]; d = [(b - a) / c for a, b, c in zip(V, V[1:], h)]; m = [0.] * len(K)
    for i in range(1, len(K) - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    i = max(j for j in range(len(h)) if T[j] <= t); x = (t - T[i]) / h[i]; y = 1 - x
    return V[i] * y * y * (1 + 2 * x) + h[i] * m[i] * x * y * y + V[i + 1] * x * x * (3 - 2 * x) - h[i] * m[i + 1] * x * x * y


def _rast(n): x = math.sin(n * 12.9898 + 4.1414) * 43758.5453; return x - math.floor(x)


def bosta(t, tohum=0, periyot=2.7):
    """-1..1 arasi, kendini belli eden bir ritmi olmayan yavas salinim. Genlik: bas 0,006-0,015 rad, govde 1-3 px, kulak 0,03."""
    a, b = 6.2832 * _rast(tohum + .1), 6.2832 * _rast(tohum + .7); return .62 * math.sin(6.2832 * t / periyot + a) + .38 * math.sin(6.2832 * t / (periyot * 1.618) + b)


def nefes(t, periyot=3.6, faz=0.):
    """0..1; alis kisa (%40), veris uzun. Uyuyanda periyot 4,5-5; korkanda 1,2."""
    x = (t / periyot + faz) % 1; return yumusak(x / .4) if x < .4 else 1 - yumusak((x - .4) / .6)


def kirpmalar(t0, t1, tohum=0, ort=3.4, don=()):
    """Goz kirpma anlari: aralari esit degil, arada cift kirpma var, basin dondugu anlarda (don) mutlaka var."""
    L, t, i = [], t0 + ort * (.25 + .5 * _rast(tohum + 3.3)), 0
    while t < t1 - .3:
        if all(abs(t - d) > 1 for d in don):
            L.append(t)
            if _rast(tohum + 7.7 * i + 2) < .15: L.append(t + .40)
        t += ort * (.6 + .8 * _rast(tohum + 5.1 * i + 1)); i += 1
    return sorted(L + [d for d in don])


def kirp(t, anlar, kapan=.11, tut=.04, ac=.19):
    """0 acik, 1 kapali. Yorgun ya da uykulu karakterde kapan=.2, ac=.4."""
    v = 0.
    for a in anlar:
        x = t - a
        if 0 < x < kapan: v = max(v, yumusak(x / kapan))
        elif kapan <= x <= kapan + tut: v = 1.
        elif 0 < x < kapan + tut + ac: v = max(v, 1 - cikis((x - kapan - tut) / ac))
    return v if v > .03 else 0.


def takip(fn, t, gecikme=.09, k=.45): return k * (fn(t - gecikme) - fn(t))
def karsi(fn, t, gecikme=.11, k=.45): return -k * fn(t - gecikme)


def kuyruk(t, n=7, genlik=.09, periyot=1.3, taban=0., baba=None, gecikme=.055):
    """n bogumun acilari. baba verilirse govde donunce kuyruk uca dogru artan gecikmeyle arkadan gelir."""
    return [taban * .25 + genlik * (.35 + .13 * i) * math.sin(6.2832 * (t - gecikme * i * 1.6) / periyot) + (takip(baba, t, gecikme * (i + 1), .5) if baba else 0.) for i in range(n)]


def _gecis(t, K, sure, gec, e):
    v = K[0][1]
    for a, h in K[1:]: x = e((t - a - gec) / sure); v = tuple(p + (q - p) * x for p, q in zip(v, h))
    return v


def bakis(t, K, bas=.6, gec=.12):
    """K = [(sn, (x, y)), ...] bakilan yer (-1..1). Doner: (goz, bas): goz 0,16 sn'de atlar, bas 0,12 sn sonra yola cikip 0,45 sn'de gelir."""
    h = _gecis(t, K, .16, 0, cikis); b = tuple(bas * x for x in _gecis(t, K, .45, gec, yumusak)); return tuple(p - q for p, q in zip(h, b)), b


def firla(t, t0, a, b, hazir=.17, yol=.10, otur=.20, geri=.16, tasma=.10):
    """a'dan b'ye vurgu: t0'da ters yone geri cekilir (hazir), yol suresinde firlar, tasma kadar asar, otur suresinde yerlesir ve tutar.
    Bakan oyuncu ayni seyi 0,2-0,27 sn sonra yapar: firla(t, t0 + .2, ...). Filmde her sey firlamaz: cekim basina bir, en cok iki vurgu."""
    d = b - a; return akis(t, [(t0, a), (t0 + hazir, a - geri * d), (t0 + hazir + yol, b + tasma * d), (t0 + hazir + yol + otur, b)])


def ez(sy): return sy ** -.6, sy                                                      # genislik, yukseklik: hacim korunur


def inis(t, temas, yuk, sure=.34, ezilme=.82):
    """(yerden yukseklik, dikey olcek). temas anindan once yercekimiyle duser ve uzar, sonra ezilip toparlanir."""
    if t < temas: k = _k((t - temas + sure) / sure); return yuk * (1 - k * k), 1 + .07 * k
    return 0., akis(t - temas, [(0, 1.07), (.06, ezilme), (.21, 1.035), (.38, 1.)])


def zipla(t, t0, yuk, hava=.46):
    """(yukseklik, dikey olcek): 0,2 sn comelir, uzayarak kalkar, tepede bekler gibi olur, inip ezilir."""
    x = t - t0
    if x < 0: return 0., 1.
    if x < .24: return 0., akis(x, [(0, 1.), (.18, .87), (.24, 1.07)])
    x -= .24
    if x < hava: u = 2 * x / hava - 1; return yuk * (1 - u * u), 1 + .07 * abs(u)
    return inis(x, hava, 0.)


def denetle(poz, t0, t1, fps=30):
    """poz(t) -> {kanal: sayi ya da demet}. Donuk: hicbir kanalin kipirdamadigi kare. Durak: hareket ayni yone surerken hizin ortada kisa bir an sifira inmesi (robot hareketi)."""
    N = int((t1 - t0) * fps) + 1; D = {}
    for i in range(N):
        for k, v in poz(t0 + i / fps).items():
            for j, x in enumerate(v if isinstance(v, (tuple, list)) else (v,)): D.setdefault((k, j), []).append(float(x))
    don, durak = [True] * (N - 1), {}
    for k, v in D.items():
        g = max(v) - min(v); h = [b - a for a, b in zip(v, v[1:])]; don = [a and abs(x) < 1e-4 * g + 1e-9 for a, x in zip(don, h)]
        if g < 1e-6: continue
        T = [0] + [i for i in range(1, len(h) - 1) if abs(h[i]) >= abs(h[i - 1]) and abs(h[i]) > abs(h[i + 1]) and abs(h[i]) > .006 * g] + [len(h) - 1]      # hiz tepeleri
        n = sum(1 for a, b in zip(T[1:-1], T[2:-1]) if h[a] * h[b] > 0 and 0 < sum(abs(x) < .12 * min(abs(h[a]), abs(h[b])) for x in h[a:b + 1]) <= .35 * fps and all(x * h[a] >= 0 or abs(x) < .001 * g for x in h[a:b + 1]))
        if n: durak[k[0]] = durak.get(k[0], 0) + n
    return {"donuk_yuzde": round(100 * sum(don) / max(1, N - 1)), "robot_durak": sum(durak.values()), "kanallar": durak}


if __name__ == "__main__":
    K = [(0, 0), (.6, .12), (1.3, .26), (2.2, .4)]; v = [akis(i / 100, K) for i in range(230)]; h = [b - a for a, b in zip(v, v[1:])]
    assert all(abs(akis(a, K) - b) < 1e-9 for a, b in K) and min(h[2:215]) > 0 and max(v) <= .4 + 1e-9, "akis"
    b = [kirp(i / 60, [1.]) for i in range(120)]; assert max(b) == 1 and b[0] == b[-1] == 0 and sum(x > 0 for x in b[60:67]) < sum(x > 0 for x in b[69:84]), "kirp"
    L = kirpmalar(0, 30, 2, don=[9.]); assert 9. in L and 6 <= len(L) <= 14 and all(b - a >= .39 for a, b in zip(L, L[1:])), L
    assert max(abs(bosta(i / 30, 4)) for i in range(3000)) <= 1 and inis(1, 1, 60)[0] == 0 and abs(inis(.66, 1, 60)[0] - 60) < 1e-6 and abs(zipla(.47, 0, 50)[0] - 50) < 1, "inis"
    f = [firla(i / 30, .5, 0, 100) for i in range(60)]; hz = [abs(y - x) for x, y in zip(f, f[1:])]; dz = [100 * yumusak((i / 30 - .5) / .47) for i in range(60)]
    assert f[0] == 0 and abs(f[-1] - 100) < 1e-6 and min(f) < -10 and 105 < max(f) < 112 and max(hz) > 4 * max(abs(y - x) for x, y in zip(dz, dz[1:])), "firla"
    g, bs = bakis(3, [(0, (0, 0)), (1, (.5, -.2))]); assert abs(g[0] + bs[0] - .5) < 1e-9 and abs(bs[0] - .3) < 1e-9, "bakis"
    e = lambda t: {"nod": sum((w - u) * yumusak((t - a) / (c - a)) for (a, u), (c, w) in zip(K, K[1:]))}; n = lambda t: {"nod": akis(t, K) + .01 * bosta(t, 1)}
    a, b = denetle(e, 0, 4), denetle(n, 0, 4); print("tek tek yumusatma:", a); print("akis + bosta     :", b); assert a["robot_durak"] == 2 and b["robot_durak"] == 0 and b["donuk_yuzde"] < 5 < a["donuk_yuzde"]; print("sinamalar gecti")
