"""Poz sayfasi -> saydam, taban hizali, esit tuvalli kareler. Gemini'nin TEK gorselde verdigi pozlar ayni cizim ve ayni isiktir;
ayri ayri uretilen pozlar "baska bir cizime donusuyor" kusurunu verir (6. bolum, kusur 5). Fon yesil olmak zorunda degil: duz gri studyo fonu yeter.

  python sayfa_bol.py bol sayfa.png cikti_klasoru [--ad marti] [--en_az 0.12] [--model isnet-general-use]
  python sayfa_bol.py sina                      kendi sinamasi (yapay sayfa; model istemez)

Cikti: <ad>_00.png, <ad>_01.png ... (RGBA; ayni satirdaki pozlar ayni boyda tuval, ayak cizgisi ayni satirda, agirlik merkezi ortada),
       bilgi.json (kaynak kutusu, taban, boy, satir, uyarilar), kontak.jpg (damali zeminde hepsi; BUNA BAK, sonra kullan).
Sira: satir satir, soldan saga. Kucuk kopuk parca (dusen yaprak, sapka) en yakin poza baglanir, uzaktaysa atilir ve yazilir.
Kesme yontemi adana-kedi-kopek-7/kod/kes.py ile ayni (rembg isnet maskesi + duz fon icin kenar matlama + renk arindirma);
farki: fon rengi yerel kestirilir (Gemini sayfasinda fon yukaridan asagi koyulasir, ayak altinda golge olur) ve fonla ayni
renkteki govde delinmez (gri fonda gri kanat).
Olcu (kukla-film-kalitesi tablosu): oyuncu orta planda kare yuksekliginin en az %18'i, yakin planda en az %30'u
olmali; 1920 px'lik dikey karede 346 ve 576 px. Arac her poza hangi plana yettigini yazar ("plan": yakin / orta / uzak):
kesilen poz cizilecegi boydan kisaysa buyutulur ve bulanir. Baska kare boyu icin --kare-boyu.
Indirilen sayfanin boyutu yola gore degisir (uzun kenar 1344-2720 px goruldu); 1344 px'lik sayfada 4 pozun boyu 269-375 px cikmisti.
"""
import math
import json, math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw

_el = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def kes(im, model="isnet-general-use"):
    """PIL -> RGBA uint8 (kaynakla ayni boy)."""
    from rembg import new_session, remove
    rgb = im.convert("RGB"); C = np.asarray(rgb).astype(np.float32); h, w = C.shape[:2]
    m0 = np.asarray(remove(rgb, session=new_session(model), only_mask=True)).astype(np.float32) / 255.0
    if m0.shape != (h, w): m0 = cv2.resize(m0, (w, h), interpolation=cv2.INTER_LINEAR)
    core = cv2.erode((m0 > 0.5).astype(np.uint8), _el(5)).astype(bool)
    reach = cv2.dilate((m0 > 0.08).astype(np.uint8), _el(7)).astype(bool)
    band = reach & ~core
    # yerel fon rengi: maskeden uzak piksellerin yayilmis ortalamasi
    uzak = (cv2.dilate(reach.astype(np.uint8), _el(15)) == 0).astype(np.float32)
    genel = np.median(C[uzak > 0], axis=0) if uzak.any() else np.median(C.reshape(-1, 3), axis=0)
    s = max(w, h) / 18.0
    pay = cv2.GaussianBlur(C * uzak[..., None], (0, 0), s); payda = cv2.GaussianBlur(uzak, (0, 0), s)[..., None]
    B = np.where(payda > 1e-3, pay / np.maximum(payda, 1e-6), genel).astype(np.float32)
    dist = np.linalg.norm(C - B, axis=2)
    # bantta on plan rengi: cekirdek renklerinin yayilmis ortalamasi
    cm = core.astype(np.float32)
    num = cv2.GaussianBlur(C * cm[..., None], (0, 0), 7); den = cv2.GaussianBlur(cm, (0, 0), 7)[..., None]
    F_est = num / np.maximum(den, 1e-4)
    d = F_est - B; d2 = (d * d).sum(2)
    a_renk = np.clip(((C - B) * d).sum(2) / np.maximum(d2, 400.0), 0, 1)
    guven = np.clip(den[..., 0] * 4, 0, 1) * np.clip(np.sqrt(d2) / 60.0, 0, 1)   # cekirdege yakin VE fondan ayri renk
    a_band = guven * a_renk + (1 - guven) * np.clip(m0, 0, 1)
    alpha = np.where(core, 1.0, np.where(band, a_band, 0.0)).astype(np.float32)
    alpha[band & (dist < 7) & (m0 < 0.5)] = 0.0
    n, lab, st, _ = cv2.connectedComponentsWithStats((alpha > 0.35).astype(np.uint8), 8)
    tut = np.zeros(n, bool); tut[1:] = st[1:, cv2.CC_STAT_AREA] > max(200, int(0.0002 * w * h))
    alpha *= cv2.dilate(tut[lab].astype(np.uint8), _el(3)).astype(np.float32)
    a3 = np.maximum(alpha, 0.12)[..., None]
    F = np.clip(B + (C - B) / a3, 0, 255)
    F = np.where((alpha >= 0.98)[..., None], C, np.where((alpha > 0.12)[..., None], F, F_est))
    return np.dstack([F, alpha * 255]).astype(np.uint8)


def parcala(rgba, en_az=0.12):
    """RGBA -> (pozlar, atilanlar). poz = {maske, kutu(x0,y0,x1,y1), satir}; sira: satir satir, soldan saga."""
    a = rgba[..., 3].astype(np.float32) / 255.0; h, w = a.shape
    ikili = cv2.morphologyEx((a > 0.35).astype(np.uint8), cv2.MORPH_CLOSE, _el(max(3, w // 300)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(ikili, 8)
    if n < 2: return [], []
    alan = st[:, cv2.CC_STAT_AREA].astype(float); alan[0] = 0
    kutu = lambda i: (st[i, 0], st[i, 1], st[i, 0] + st[i, 2] - 1, st[i, 1] + st[i, 3] - 1)
    buyuk = [i for i in range(1, n) if alan[i] >= en_az * alan.max()]
    grup = {i: [i] for i in buyuk}; atilan = []
    for i in range(1, n):
        if i in grup: continue
        x0, y0, x1, y1 = kutu(i); en_yakin, uz = None, 1e9
        for j in buyuk:
            X0, Y0, X1, Y1 = kutu(j)
            u = math.hypot(max(0, X0 - x1, x0 - X1), max(0, Y0 - y1, y0 - Y1))
            if u < uz: en_yakin, uz = j, u
        if uz <= 0.03 * max(w, h): grup[en_yakin].append(i)
        else: atilan.append({"kutu": [int(v) for v in kutu(i)], "alan": int(alan[i])})
    pozlar = []
    for j, uyeler in grup.items():
        m = cv2.dilate(np.isin(lab, uyeler).astype(np.uint8), _el(4)).astype(bool)
        ys, xs = np.nonzero(m & (a > 0.02))
        pozlar.append({"maske": m, "kutu": (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))})
    pozlar.sort(key=lambda p: (p["kutu"][1] + p["kutu"][3]) / 2)
    satirlar = []
    for p in pozlar:
        cy = (p["kutu"][1] + p["kutu"][3]) / 2
        if satirlar and cy <= min(q["kutu"][3] for q in satirlar[-1]): satirlar[-1].append(p)
        else: satirlar.append([p])
    sirali = []
    for si, s in enumerate(satirlar):
        for p in sorted(s, key=lambda p: p["kutu"][0]):
            p["satir"] = si; sirali.append(p)
    return sirali, atilan


def hizala(rgba, pozlar, bosluk=16):
    """Her pozu tuvale koyar: ayni SATIRDAKI pozlar ayni boyda tuval alir, taban (ayak cizgisi) ayni satirda, agirlik merkezi ortada."""
    h, w = rgba.shape[:2]
    for p in pozlar:
        x0, y0, x1, y1 = p["kutu"]
        par = rgba[y0:y1 + 1, x0:x1 + 1].copy(); par[..., 3] = (par[..., 3] * p["maske"][y0:y1 + 1, x0:x1 + 1]).astype(np.uint8)
        a = par[..., 3] > 128; sat = a.sum(1); taban = par.shape[0] - 1
        for y in range(par.shape[0] - 1, -1, -1):
            if sat[y] > 6: taban = y; break
        ust = int(np.argmax(sat > 0)); ag = par[..., 3].astype(np.float64).sum(0)
        cx = float((ag * np.arange(par.shape[1])).sum() / max(ag.sum(), 1))
        p.update(parca=par, taban=taban, cx=cx, boy=taban - ust + 1,
                 kenar=bool(x0 <= 1 or y0 <= 1 or x1 >= w - 2 or y1 >= h - 2))
    for si in sorted({p["satir"] for p in pozlar}):
        sat_p = [p for p in pozlar if p["satir"] == si]
        yari = int(math.ceil(max(max(p["cx"], p["parca"].shape[1] - p["cx"]) for p in sat_p))) + bosluk
        ustu = max(p["taban"] for p in sat_p) + bosluk; alti = max(p["parca"].shape[0] - 1 - p["taban"] for p in sat_p) + bosluk
        for p in sat_p:
            t = np.zeros((ustu + alti + 1, 2 * yari, 4), np.uint8); par = p["parca"]
            ox = yari - int(round(p["cx"])); oy = ustu - p["taban"]
            t[oy:oy + par.shape[0], ox:ox + par.shape[1]] = par
            p["tuval"] = t; p["tuval_taban"] = ustu


def _kontak(pozlar, yol, kaynak=None, yuk=300):
    def dama(wd, hd, k=12):
        yy, xx = np.mgrid[0:hd, 0:wd]; return np.where(((yy // k + xx // k) % 2)[..., None] == 0, 205, 165).astype(np.uint8).repeat(3, 2)
    kareler = []
    for i, p in enumerate(pozlar):
        t = p["tuval"]; o = yuk / t.shape[0]; t = cv2.resize(t, (max(1, int(t.shape[1] * o)), yuk), interpolation=cv2.INTER_AREA)
        zem = dama(t.shape[1], yuk).astype(np.float32); a = t[..., 3:4].astype(np.float32) / 255
        im = Image.fromarray((zem * (1 - a) + t[..., :3] * a).astype(np.uint8)); dr = ImageDraw.Draw(im)
        ty = int(p["tuval_taban"] * o); dr.line([(0, ty), (im.width, ty)], fill=(220, 30, 30), width=1)
        dr.text((4, 4), f"{i:02d}  {p['boy']} px" + ("  KENAR" if p["kenar"] else ""), fill=(0, 0, 0))
        kareler.append(im)
    sut = max(1, min(len(kareler), 6)); sat = math.ceil(len(kareler) / sut); kw = max(k.width for k in kareler)
    ek = None
    if kaynak is not None:
        ek = kaynak.convert("RGB"); ek.thumbnail((sut * (kw + 6), 260))
    S = Image.new("RGB", (sut * (kw + 6) + 6, sat * (yuk + 6) + 6 + (ek.height + 6 if ek else 0)), (35, 35, 35))
    y0 = 6
    if ek: S.paste(ek, (6, 6)); y0 = ek.height + 12
    for i, k in enumerate(kareler): S.paste(k, (6 + (i % sut) * (kw + 6), y0 + (i // sut) * (yuk + 6)))
    S.save(yol, quality=88)


ORTA, YAKIN = 0.18, 0.30


def _plan(boy, kare=1920):
    return "yakin" if boy >= math.ceil(YAKIN * kare) else ("orta" if boy >= math.ceil(ORTA * kare) else "uzak")


def bol(sayfa, klasor, ad=None, en_az=0.12, model="isnet-general-use", rgba=None, kare=1920):
    im = Image.open(sayfa) if rgba is None else None
    if rgba is None: rgba = kes(im, model)
    pozlar, atilan = parcala(rgba, en_az)
    if not pozlar: raise SystemExit("poz bulunamadi: maske bos")
    hizala(rgba, pozlar)
    os.makedirs(klasor, exist_ok=True); ad = ad or os.path.splitext(os.path.basename(str(sayfa)))[0]
    uyari = []; kayit = []; notlar = []
    for i, p in enumerate(pozlar):
        yol = os.path.join(klasor, f"{ad}_{i:02d}.png"); Image.fromarray(p["tuval"]).save(yol)
        kayit.append({"dosya": os.path.basename(yol), "satir": p["satir"], "kaynak_kutu": list(p["kutu"]), "boy": int(p["boy"]),
                      "tuval": [int(p["tuval"].shape[1]), int(p["tuval"].shape[0])], "taban": int(p["tuval_taban"]), "kenara_degiyor": p["kenar"], "plan": _plan(p["boy"], kare)})
        if p["kenar"]: uyari.append(f"{i:02d}: gorselin kenarina degiyor (kesik poz ya da yakin yuz)")
        if kayit[-1]["plan"] == "uzak": uyari.append(f"{i:02d}: boy {p['boy']} px; orta plana da yetmez ({math.ceil(ORTA * kare)} px gerekir), yalniz uzak planda kullan")
        elif kayit[-1]["plan"] == "orta": notlar.append(f"{i:02d}: boy {p['boy']} px; orta plana yeter, yakin plana yetmez ({math.ceil(YAKIN * kare)} px gerekir)")
    for si in sorted({p["satir"] for p in pozlar}):
        b = [p["boy"] for p in pozlar if p["satir"] == si and not p["kenar"]]
        if len(b) > 1 and max(b) / min(b) > 1.15: uyari.append(f"satir {si}: poz boylari %{round((max(b) / min(b) - 1) * 100)} farkli; dongu icin esit boy gerekir")
    if atilan: uyari.append(f"{len(atilan)} kucuk parca hicbir poza yakin degildi, atildi: {[a['kutu'] for a in atilan][:4]}")
    bilgi = {"kaynak": os.path.basename(str(sayfa)), "pozlar": kayit, "atilan": atilan, "uyarilar": uyari, "notlar": notlar}
    json.dump(bilgi, open(os.path.join(klasor, "bilgi.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    _kontak(pozlar, os.path.join(klasor, "kontak.jpg"), im)
    print(f"{len(pozlar)} poz, {len({p['satir'] for p in pozlar})} satir, boylar {[p['boy'] for p in pozlar]} px -> {klasor}")
    for u in uyari: print("  UYARI", u)
    for u in notlar: print("  BILGI", u)
    print("  kontak.jpg'ye bak: kenar temiz mi, ayak altinda golge kalmis mi, poz eksik mi")
    return bilgi


def _sina():
    import tempfile
    h, w = 700, 1400; r = np.zeros((h, w, 4), np.uint8)
    def figur(cx, taban, boy, renk, sapka=True):
        cv2.ellipse(r, (cx, taban - boy // 2), (boy // 4, boy // 2), 0, 0, 360, renk + (255,), -1)
        if sapka: cv2.circle(r, (cx + boy // 4 + 14, taban - boy + 10), 9, (250, 250, 0, 255), -1)      # kopuk kucuk parca: baglanmali
    figur(900, 300, 220, (200, 60, 60)); figur(250, 310, 240, (60, 160, 60)); figur(560, 290, 200, (60, 60, 200))
    figur(980, 650, 250, (150, 80, 160), sapka=False); figur(400, 640, 230, (80, 150, 160), sapka=False)
    cv2.circle(r, (1320, 80), 10, (255, 255, 255, 255), -1)                                              # uzak kirinti: atilmali
    with tempfile.TemporaryDirectory() as k:
        b = bol("yapay.png", k, ad="y", rgba=r)
        assert len(b["pozlar"]) == 5, b["pozlar"]
        assert [_plan(345), _plan(346), _plan(575), _plan(576), _plan(300, 1080)] == ["uzak", "orta", "orta", "yakin", "orta"]
        assert all(q["plan"] == _plan(q["boy"]) for q in b["pozlar"]) and "notlar" in b
        assert [p["satir"] for p in b["pozlar"]] == [0, 0, 0, 1, 1]
        assert [p["kaynak_kutu"][0] < q["kaynak_kutu"][0] for p, q in zip(b["pozlar"][:2], b["pozlar"][1:3])] == [True, True]
        assert len(b["atilan"]) == 1 and b["atilan"][0]["kutu"][0] > 1300
        boyut = set();
        for p in b["pozlar"]:
            t = np.asarray(Image.open(os.path.join(k, p["dosya"]))); boyut.add(t.shape); a = t[..., 3] > 128
            assert [t.shape[1], t.shape[0]] == p["tuval"]
            en_alt = int(np.nonzero(a.sum(1) > 6)[0].max()); assert en_alt == p["taban"], (en_alt, p["taban"])
            ag = t[..., 3].astype(float).sum(0); cx = (ag * np.arange(t.shape[1])).sum() / ag.sum()
            assert abs(cx - t.shape[1] / 2) <= 1.0, cx
            assert t[0, 0, 3] == 0 and t[-1, -1, 3] == 0
        assert len(boyut) == 2, boyut                                  # iki satir: iki tuval boyu
        sari = np.asarray(Image.open(os.path.join(k, "y_00.png")))
        assert ((sari[..., 0] > 240) & (sari[..., 1] > 240) & (sari[..., 2] < 20) & (sari[..., 3] > 200)).sum() > 100, "kopuk parca baglanmadi"
        assert os.path.getsize(os.path.join(k, "kontak.jpg")) > 5000
    print("sinamalar gecti")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["sina"]: _sina()
    elif a[:1] == ["bol"] and len(a) >= 3:
        sec = lambda ad, vars_: a[a.index(ad) + 1] if ad in a else vars_
        bol(a[1], a[2], ad=sec("--ad", None), en_az=float(sec("--en_az", 0.12)), model=sec("--model", "isnet-general-use"),
            kare=int(sec("--kare-boyu", 1920)))
    else: print(__doc__)
