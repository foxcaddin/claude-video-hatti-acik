# Uygulamanin oda ve kamera listesini yazar: <Kok>\proje.json + <Kok>\ham\sahne.json (+ engel haritasi) -> yerler.json, ayar.js
#   python -I yerler_uret.py <Kok> <engel_haritasi.bin> <cikti yerler.json> <cikti ayar.js>
# Cagiran: veri_hazirla.ps1. Verilmeyen baslangic noktasi, yon ve plan yazisi yeri kendiliginden secilir. Olculer cm, yaw 0 = kuzey, + doguya.
import json, math, os, re, struct, sys

kok, harita, cikti, ayar_yolu = sys.argv[1:5]
oku = lambda f: json.load(open(f, encoding="utf-8-sig"))
ham = oku(os.path.join(kok, "ham", "sahne.json"))
proje = oku(os.path.join(kok, "proje.json")) if os.path.exists(os.path.join(kok, "proje.json")) else {}
gez = proje.get("gezinti") or {}
odalar = proje.get("odalar") or ham.get("odalar") or []
if not odalar: sys.exit("proje.json icinde odalar yok")

H = None
if os.path.exists(harita):
    b = open(harita, "rb").read(); x0, y0, h, nx, ny = struct.unpack("<dddii", b[:32]); H = b[32:32 + nx * ny]
def bos(x, y, pay=0):  # pay cm cevresiyle bos mu
    if H is None: return True
    n = int(pay / h); i, j = int((x - x0) // h), int((y - y0) // h)
    return all(0 <= i + a < nx and 0 <= j + c < ny and H[(j + c) * nx + i + a] == 0 for a in range(-n, n + 1) for c in range(-n, n + 1) if a * a + c * c <= n * n)
def icinde(d, x, y): return any(r[0] <= x <= r[2] and r[1] <= y <= r[3] for r in d)
def merkez(d):
    a = [(r[2] - r[0]) * (r[3] - r[1]) for r in d]; t = sum(a) or 1
    return sum((r[0] + r[2]) / 2 * k for r, k in zip(d, a)) / t, sum((r[1] + r[3]) / 2 * k for r, k in zip(d, a)) / t
def nokta(d):  # odanin ortasina en yakin, cevresi acik nokta
    cx, cy = merkez(d); aday = [(cx, cy)] if icinde(d, cx, cy) else []
    for r in d:
        x = r[0] + 5
        while x < r[2]:
            y = r[1] + 5
            while y < r[3]: aday.append((x, y)); y += 10
            x += 10
    aday.sort(key=lambda p: math.hypot(p[0] - cx, p[1] - cy))
    for pay in (40, 25, 0):
        for p in aday:
            if bos(p[0], p[1], pay): return p
    return aday[0]
def yon(d, x, y):  # odanin en uzun gorundugu yon
    en, yaw = -1, 0
    for k in range(24):
        a = math.radians(k * 15); u = 0
        while u < 3000 and icinde(d, x + math.sin(a) * u, y + math.cos(a) * u): u += 10
        if u > en: en, yaw = u, k * 15
    return yaw

oc = []
for i, o in enumerate(odalar):
    d = o["dikdortgenler"]; no = o.get("no", i + 1); s = o.get("baslangic")
    if s: x, y = s[0], s[1]; yaw = s[2] if len(s) > 2 else yon(d, x, y)
    else: x, y = nokta(d); yaw = yon(d, x, y); print("oda", no, "baslangici kendiliginden:", round(x), round(y), yaw)
    if not icinde(o.get("bolge") or d, x, y): print("UYARI: oda", no, "baslangic noktasi odanin disinda")
    elif not bos(x, y): print("UYARI: oda", no, "baslangic noktasi dolu, uygulama en yakin bosluga kaydirir")
    b = max(d, key=lambda r: (r[2] - r[0]) * (r[3] - r[1]))
    oc.append(dict(no=no, ad=o.get("ad") or "Oda %d" % no, x=round(x, 1), y=round(y, 1), yaw=yaw, bolge=o.get("bolge") or d, yazi=o.get("yazi") or [round((b[0] + b[2]) / 2), round((b[1] + b[3]) / 2)]))
oda_ev = {o.get("no", i + 1): o.get("ev") for i, o in enumerate(odalar)}
kam = []
for k in ham.get("kameralar") or []:
    ev = k.get("ev")
    if ev is None or k.get("evVar") is False: ev = next((oda_ev[q["no"]] for q in oc if icinde(q["bolge"], *k["konum"][:2])), None) or 0
    c = dict(ad=k["ad"], konum=k["konum"], yaw=k["yaw"], pitch=k["pitch"], roll=k["roll"], fpx=k["fpx"], w=k["w"], h=k["h"], ev=ev)
    if k.get("kirpma"): c["yakin"], c["uzak"] = k["kirpma"][:2]
    kam.append(c)
kam.sort(key=lambda k: k["ad"])
ilk = gez.get("ilk") or oc[0]["no"]
if ilk not in [o["no"] for o in oc]: sys.exit("gezinti.ilk odalar arasinda yok: %s" % ilk)
open(cikti, "w", encoding="utf-8").write(json.dumps(dict(ilk=ilk, odalar=oc, kameralar=kam), ensure_ascii=False, separators=(",", ":")))
baslik = proje.get("baslik") or "Gezinti"
a = dict(baslik=baslik, dosyaAdi=gez.get("dosyaAdi") or baslik, anahtar=re.sub(r"[^A-Za-z0-9]+", "_", baslik)[:40], odaSay=max(o["no"] for o in oc) if len(oc) > 1 else 1)
if gez.get("metin"): a["metin"] = gez["metin"]
open(ayar_yolu, "w", encoding="utf-8").write("window.GEZINTI_AYAR=" + json.dumps(a, ensure_ascii=False).replace("<", "\\u003c") + ";\n")
print("kamera", len(kam), " oda", len(oc), " baslangic odasi", ilk)
