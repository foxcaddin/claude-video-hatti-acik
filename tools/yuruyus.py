"""Iki ayakli yuruyus ve kosu: basan ayak yerde KAYMAZ. Yalniz sayi uretir; her motorla calisir (motor.py kuklasi, kare_kukla, Blender).

  from yuruyus import Yuruyus                      (sys.path'e ~/.claude/tools eklenir)
  y = Yuruyus("yuru", bacak=460)                   bacak = kalca ekleminden bilege piksel (uyluk + baldir); olcek buradan cikar
  faz += dt / y.periyot;  x += yon * y.hiz * dt    govde TAM y.hiz ile ilerlerse basan ayak dunyada sabit kalir
  p = y.poz(faz)                                   p["kalca"], p["ayak"][0..1] = {"bilek", "diz", "egim", "basiyor"}, p["on"], p["salinim"]
  p = y.poz(faz, git=.4)                           git 1 -> 0: ayaklar yan yana durusa gecer (durup el sallama, egilme)

Koordinat: x kalcaya gore (one dogru +), y zemine gore (YUKARI EKSI, ekran gibi), birim piksel. Sola yuruyen icin x'leri -1 ile carp.
"egim" derece: ayagin parmak ucu asagi donmesi. "on": onde olan ayagin sirasi. "salinim": kalcanin duz durusa gore inisi (+ asagi).
Turler: "yuru" yetiskin, saniyede 2 adim · "surt" uzun etek, terlik, yasli: kisa adim, ayak az kalkar · "kos" hafif kosu: ucus evresi, topuk tekmesi.
Ayar: Yuruyus("yuru", bacak=460, periyot=1.3, adim=20). Uzunluklar TURLER tablosunun biriminde verilir (yuru/surt bacak 46, kos 26 birim).

Dort kural: (1) basan ayak govde hiziyla geri kayar; (2) havadaki ayak en az sarsintili yoldan gider; (3) kalkmadan once topuk kalkar,
ayak parmak ucunda doner; (4) kalca yuksekligi bacagin yetistigi yerden cikar: iki ayak yerdeyken en alcak, bacaklar yan yana gecerken
en yuksek. Sinus salinimi YOK. Ayak kaymasi yalniz git=1 iken sifirdir. Durmak icin git'i 0,4 sn'de 1'den 0'a indir ve o sirada faz ile x artisini da
git ile carp (asil kodun yontemi; gecis sirasinda ayak az kayar, kuklada denenmedi). Jest durduktan sonra yapilir, yururken degil.
Ust govde bu aracin isi degil: omuz kalcaya ters doner, bas ve eller 2-3 kare gecikir (hareket.py: takip, karsi).

Kaynak: JDhruv14/line-art-animation lib/gait.ts (MIT), Python'a cevrildi 2026-12-22. Parca resimli kukla icin ekler: kalkista bilek sicramasi,
basista kalca sicramasi ve kosuda bacagin boyundan uzun cekilmesi giderildi (asil kod cizgi cizdigi icin bunlar orada gorunmuyordu). Kosu 30 kare/sn'ye
gore yavaslatildi (asil ayarda ucus 2 kare suruyor, kalca tek karede 54 px sicriyordu): periyot .5 -> .6, kalca iki yarim sinus yerine tek dalga ("ziplama").
Yalniz cubuk adamla sinandi; gercek kuklada ilk kullanimda kontak sayfasina bak.
Sinama: python yuruyus.py [kontak.png]
"""
import math

TURLER = {  # uzunluklar sekil biriminde; bilek = bilek ekleminin tabandan yuksekligi; topuk = kalkarken ayagin donme acisi (derece)
    "yuru": dict(periyot=1.0, basma=.62, adim=24., kaldir=3.4, topuk=15., tekme=0., ziplama=0., uyluk=23., baldir=23., bilek=1.6, parmak=4.2),
    "surt": dict(periyot=.9, basma=.64, adim=18., kaldir=2.4, topuk=12., tekme=0., ziplama=0., uyluk=23., baldir=23., bilek=4., parmak=4.2),
    "kos": dict(periyot=.6, basma=.34, adim=16., kaldir=12., topuk=10., tekme=3.5, ziplama=2.2, uyluk=13., baldir=13., bilek=2., parmak=3.),
}
_UZUN = ("adim", "kaldir", "tekme", "ziplama", "uyluk", "baldir", "bilek", "parmak")
_k = lambda x: 0. if x <= 0 else 1. if x >= 1 else x


def _yum(a, b, x): t = _k((x - a) / (b - a)); return t * t * (3 - 2 * t)
def _sars(s): return s * s * s * (10 - 15 * s + 6 * s * s)      # en az sarsinti: baslarken ve biterken hiz da ivme de sifir


def _diz(kalca, bilek, l1, l2):
    dx, dy = bilek[0] - kalca[0], bilek[1] - kalca[1]; d = max(min(math.hypot(dx, dy), (l1 + l2) * (1 - 1e-9)), abs(l1 - l2) + 1e-9)
    t = math.atan2(dy, dx); a = math.acos(max(-1., min(1., (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    c1 = (kalca[0] + l1 * math.cos(t - a), kalca[1] + l1 * math.sin(t - a)); c2 = (kalca[0] + l1 * math.cos(t + a), kalca[1] + l1 * math.sin(t + a))
    return c1 if c1[0] > c2[0] else c2                           # diz one bukulur


class Yuruyus:
    def __init__(s, tur="yuru", bacak=None, **degis):
        o = dict(TURLER[tur]); o.update(degis); s.olcek = k = bacak / (o["uyluk"] + o["baldir"]) if bacak else 1.
        for a in _UZUN: o[a] *= k
        s.__dict__.update(o); s.tur = tur
        s.erim = (s.uyluk + s.baldir) * .983                     # basan bacak tam degil, neredeyse duz
        s.kalca0 = -s.bilek - s.erim                             # duz dururken kalca (zemine gore; yukari eksi)
        s.hiz = s.adim / (s.basma * s.periyot)                   # birim/sn; bacak verildiyse piksel/sn
        s._inis = -s.bilek - math.sqrt(max(k * k, s.erim ** 2 - (s.adim / 2) ** 2))      # ayak yere degdigi anda kalcanin olmasi gereken yer

    def _sok(s, derece):                                         # ayak parmak ucunda donunce bilegin yer degistirmesi
        a = math.radians(derece); c, n = math.cos(a), math.sin(a); return s.parmak * (1 - c) + s.bilek * n, -s.parmak * n + s.bilek * (1 - c)

    def _ayak(s, u):                                             # -> [bilek, egim, basiyor, havadaki ilerleme 0..1]
        u %= 1.
        if u < s.basma:
            e = s.topuk * _yum(s.basma - .14, s.basma, u); dx, dy = s._sok(e)
            return [[s.adim / 2 - s.adim * u / s.basma + dx, -s.bilek + dy], e, True, 0.]
        v = (u - s.basma) / (1 - s.basma); e = s.topuk * (1 - _yum(0., .55, v)) ** 1.4; dx, dy = s._sok(e)
        x = -s.adim / 2 + s.adim * _sars(v) - s.tekme * math.sin(math.pi * min(1., v * 1.6))
        y = -s.bilek - s.kaldir * max(0., math.sin(math.pi * v ** (.7 if s.tekme else 1.))) ** 1.2
        return [[x + dx, y + dy], e, False, v]

    def poz(s, faz, git=1.):
        ham = [s._ayak(faz), s._ayak(faz + .5)]; hava = [(not f[2], f[3]) for f in ham]; git = _k(git)
        if git < 1:
            for i, f in enumerate(ham):
                dur = (2. if i == 0 else -2.) * s.olcek; f[0] = [dur + (f[0][0] - dur) * git, -s.bilek + (f[0][1] + s.bilek) * git]; f[1] *= git; f[2] = True
        yk = s.kalca0; e = s._inis - s.kalca0
        if s.tekme and git >= 1:                                 # kosu: tek yumusak dalga; basmanin ortasinda en alcak, ucusun ortasinda en yuksek
            a = s.ziplama / 2; yk += e - a * math.cos(2 * math.pi * s.basma) + a * math.cos(4 * math.pi * (faz % .5 - s.basma / 2))
        else:                                                    # yuruyus: bacagin yetistigi yer
            for b, _, bas, _v in ham:
                if bas: yk = max(yk, b[1] - math.sqrt(max(s.olcek ** 2, s.erim ** 2 - b[0] ** 2)))
            for havada, v in hava:                               # basacak ayak, inisin ikinci yarisinda kalcayi yavasca asagi ceker
                if havada: yk = max(yk, yk + (s._inis - yk) * _yum(.5, 1., v) * git)
        kalca = (0., yk); A = []; azami = (s.uyluk + s.baldir) * .999
        for b, eg, bas, _v in ham:
            d = math.hypot(b[0], b[1] - yk)
            if not bas and d > azami: b = [b[0] * azami / d, yk + (b[1] - yk) * azami / d]      # havadaki ayak bacak boyunu asamaz
            A.append({"bilek": (b[0], b[1]), "diz": _diz(kalca, b, s.uyluk, s.baldir), "egim": eg, "basiyor": bas})
        return {"kalca": kalca, "ayak": A, "on": 0 if A[0]["bilek"][0] >= A[1]["bilek"][0] else 1, "salinim": yk - s.kalca0}


def _olc(tur, N):
    """Bir dongude: basan ayagin dunyadaki kaymasi, parca boyu sapmasi, parmagin yerin altina inmesi, kareler arasi en buyuk yer degistirme."""
    y = Yuruyus(tur, bacak=460.); iz = {}; boy = alt = 0.; once = None; atla = {}
    for i in range(N + 1):
        p = y.poz(i / N); gx = y.hiz * y.periyot * i / N; kx, ky = p["kalca"]; simdi = {"kalca": (kx, ky)}
        for j, a in enumerate(p["ayak"]):
            (bx, by), (dx, dy) = a["bilek"], a["diz"]; r = math.radians(a["egim"])
            boy = max(boy, abs(math.hypot(dx - kx, dy - ky) - y.uyluk), abs(math.hypot(bx - dx, by - dy) - y.baldir))
            px = bx + y.parmak * math.cos(r) - y.bilek * math.sin(r); py = by + y.parmak * math.sin(r) + y.bilek * math.cos(r); alt = max(alt, py)
            if a["basiyor"]: iz.setdefault((j, math.floor(i / N + .5 * j)), []).append(gx + px)
            simdi["bilek%d" % j] = (bx, by); simdi["diz%d" % j] = (dx, dy)
        if once:
            for k, v in simdi.items(): atla[k] = max(atla.get(k, 0.), math.hypot(v[0] - once[k][0], v[1] - once[k][1]))
        once = simdi
    return {"kayma": max(max(v) - min(v) for v in iz.values()), "boy": boy, "alt": alt, "atla": atla, "y": y}


def _kontak(yol):
    from PIL import Image, ImageDraw
    W, H, B = 1760, 370, 150.; im = Image.new("RGB", (W, H * 4), (250, 248, 242)); d = ImageDraw.Draw(im)

    def ciz(y, p, ox, oy, yaz=None):
        kx, ky = ox + p["kalca"][0], oy + p["kalca"][1]
        for j in (1, 0):                                         # uzak bacak gri, yakin bacak siyah
            a = p["ayak"][j]; c = (20, 20, 20) if j == 0 else (150, 150, 150); r = math.radians(a["egim"]); bx, by = ox + a["bilek"][0], oy + a["bilek"][1]
            uc = lambda u, v: (bx + u * math.cos(r) - v * math.sin(r), by + u * math.sin(r) + v * math.cos(r))
            d.line([(kx, ky), (ox + a["diz"][0], oy + a["diz"][1]), (bx, by)], fill=c, width=6); d.line([uc(-.4 * y.parmak, y.bilek), uc(y.parmak, y.bilek)], fill=c, width=6)
        d.line([(kx, ky), (kx + 8, ky - .62 * B)], fill=(20, 20, 20), width=8); d.ellipse((kx - 6, ky - .62 * B - 44, kx + 34, ky - .62 * B - 4), outline=(20, 20, 20), width=5)
        if yaz: d.text((ox - 30, oy + 12), yaz, fill=(90, 90, 90))

    for s_, (tur, baslik) in enumerate((("yuru", "yuru: yerinde, 8 evre"), ("yuru", "yuru: ilerleyerek, 30 kare/sn ardisik kareler; her basista parmak ucu ayni kirmizi cizgide kalmali"), ("surt", "surt: yerinde"), ("kos", "kos: yerinde"))):
        y = Yuruyus(tur, bacak=B); oy = H * s_ + 330; d.line([(0, oy), (W, oy)], fill=(120, 110, 100), width=2); d.text((10, H * s_ + 6), baslik, fill=(60, 60, 60))
        if s_ == 1:
            y = Yuruyus(tur, bacak=B * 1.5); n = round(y.periyot * 30)
            for i in range(0, 2 * n + 1, 3):
                f = i / n; ox = 140 + y.hiz * y.periyot * f * 2.6; p = y.poz(f); kx, ky = ox, oy + p["kalca"][1]
                for j in (1, 0):
                    a = p["ayak"][j]; c = ((20, 20, 20) if j == 0 else (165, 165, 165)); r = math.radians(a["egim"]); bx = ox + a["bilek"][0]; by = oy + a["bilek"][1]
                    d.line([(kx, ky), (ox + a["diz"][0], oy + a["diz"][1]), (bx, by)], fill=c, width=3); d.ellipse((kx - 4, ky - 4, kx + 4, ky + 4), fill=(20, 20, 20))
                    if a["basiyor"]: px = y.hiz * y.periyot * f + a["bilek"][0] + y.parmak * math.cos(r) - y.bilek * math.sin(r); d.line([(140 + px * 2.6, oy + 3), (140 + px * 2.6, oy + 22)], fill=(210, 40, 40), width=1)
            continue
        for n in range(8): ciz(y, y.poz(n / 8), 110 + n * 215, oy, "%.3f" % (n / 8))
    im.save(yol); print("kontak:", yol)


if __name__ == "__main__":
    import sys
    for tur in TURLER:
        a, b = _olc(tur, 2400), _olc(tur, 24000); y = a["y"]; oran = max(b["atla"][k] / a["atla"][k] for k in a["atla"])
        print("%-5s hiz %6.1f px/sn  adim %5.1f px  kayma %.2e px  parca boyu sapmasi %.2e px  parmak yer alti %.2e px  sureklilik orani %.3f (0.1 = surekli)" % (tur, y.hiz, y.adim, a["kayma"], a["boy"], max(0., a["alt"]), oran))
        assert a["kayma"] < 1e-6 and a["boy"] < 1e-6 and a["alt"] < 1e-6, "ayak kayiyor, parca boyu degisiyor ya da parmak yerin altinda: " + tur
        assert oran < .2, "sicrama var (" + tur + "): " + str({k: round(b["atla"][k] / a["atla"][k], 3) for k in a["atla"]})
    y = Yuruyus("yuru", bacak=460.); p0, p1 = y.poz(.3), y.poz(1.3); assert abs(p0["kalca"][1] - p1["kalca"][1]) < 1e-9 and abs(p0["ayak"][0]["bilek"][0] - p1["ayak"][0]["bilek"][0]) < 1e-9, "dongu kapanmiyor"
    assert abs(y.poz(.3)["ayak"][1]["bilek"][0] - y.poz(.8)["ayak"][0]["bilek"][0]) < 1e-9, "iki ayak yarim dongu arayla ayni yolu izlemeli"
    d0 = y.poz(.3, git=0.); assert abs(d0["ayak"][0]["bilek"][0] - 2 * y.olcek) < 1e-9 and d0["ayak"][0]["egim"] == 0 and d0["salinim"] < .01 * y.olcek * 46, "durus"
    assert max(p["salinim"] for p in (y.poz(i / 200) for i in range(200))) < .06 * 460, "kalca cok iniyor"
    print("sinamalar gecti")
    if len(sys.argv) > 1: _kontak(sys.argv[1])
