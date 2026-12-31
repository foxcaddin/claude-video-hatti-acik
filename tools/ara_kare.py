"""Kredisiz ara kare (bu bilgisayarda, islemciyle, kare basina ~1 sn). Iki isi var:
  1) Blender'i kisaltmak: her ikinci kareyi ciz, arasini bu doldursun; riskli kareleri listeler, yalniz onlari Blender'da ciz.
  2) Klibi yumusak yavaslatmak: 4 sn'lik klip 8 sn olur (kesmelerde ara kare uretmez).

  python ara_kare.py kareler girdi_klasoru cikti_klasoru [--kat 2]     PNG dizisi -> tam dizi. k0000,k0002.. verilirse k0001.. dolar
  python ara_kare.py video   girdi.mp4 cikti.mp4 [--kat 2] [--akici]    varsayilan yavaslatir; --akici sure ayni, kare hizi katlanir (ses tasinmaz)

Olculdu (2026-12-22, Ar-Ge 2a/2 S08, 1080x1920, gercek karelerle): sakin bolumde fark goze gorunmuyor; elin hizli uzandigi bolumde
ara kare hareket bulanikligi gibi cikiyor. Risk olcusu gercek hatayla 0.87 iliskili; 58'in ustu "Blender'da ciz" diye yazilir.
Seffaflik (alfa) tasinmaz: once arka planla birlestir. Yontem: iki yonlu optik akis; tutarsiz yerde yirtmak yerine yumusak gecis.
"""
import argparse, glob, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np

cv2.setNumThreads(2); IZGARA = {}; RISK = 58
F32 = np.float32


def ara(a, b, t=.5):
    """a ile b arasinda t aninin karesi ve risk puani (0 = guvenli)."""
    h, w = a.shape[:2]
    if (h, w) not in IZGARA: IZGARA[(h, w)] = np.dstack(np.meshgrid(np.arange(w, dtype=F32), np.arange(h, dtype=F32)))
    g = IZGARA[(h, w)]; fark = np.abs(a.astype(F32) - b).mean(2)
    if fark.mean() > 45: return (a if t < .5 else b), 0.0                                                    # kesme: ara kare uretilmez
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1); ga, gb = cv2.cvtColor(a, 6), cv2.cvtColor(b, 6)
    f, r = cv2.GaussianBlur(d.calc(ga, gb, None), (0, 0), 1.5), cv2.GaussianBlur(d.calc(gb, ga, None), (0, 0), 1.5)
    R = lambda z, m, k=cv2.INTER_LINEAR: cv2.remap(z, m[..., 0], m[..., 1], k, borderMode=cv2.BORDER_REPLICATE)
    fa, ra = R(f, g - t * f), R(r, g - (1 - t) * r); A, B = R(a, g - t * fa, cv2.INTER_CUBIC).astype(F32), R(b, g - (1 - t) * ra, cv2.INTER_CUBIC).astype(F32)
    ea, eb = np.linalg.norm(fa + R(r, g + (1 - t) * fa), axis=2), np.linalg.norm(ra + R(f, g + t * ra), axis=2)
    wa, wb = (1 - t) * np.exp(-ea) + 1e-3, t * np.exp(-eb) + 1e-3; s = (wa / (wa + wb))[..., None]
    kotu = cv2.GaussianBlur((np.minimum(ea, eb) > 2).astype(F32) + (np.abs(A - B).mean(2) > 38).astype(F32), (0, 0), 7)
    k = cv2.GaussianBlur(np.clip(1.25 - kotu * 3.2, 0, 1), (0, 0), 5)[..., None]
    return np.clip((A * s + B * (1 - s)) * k + (a.astype(F32) * (1 - t) + b.astype(F32) * t) * (1 - k), 0, 255).astype(np.uint8), float(cv2.GaussianBlur((1 - k[..., 0]) * fark, (0, 0), 10).max())


oku = lambda p: cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)
yaz = lambda p, z: cv2.imencode(".png", z, [cv2.IMWRITE_PNG_COMPRESSION, 2])[1].tofile(p)


def aralar(a, b, kat): return [ara(a, b, j / kat) for j in range(1, kat)]


def kareler(gir, cik, kat):
    K = sorted(glob.glob(os.path.join(gir, "*.png")))
    if len(K) < 2: sys.exit("En az 2 PNG gerekli")
    if os.path.abspath(gir) == os.path.abspath(cik): sys.exit("Cikti klasoru girdiyle ayni olamaz")
    m = re.search(r"(\d+)\.png$", K[0]); ilk = int(m.group(1)) if m else 0; os.makedirs(cik, exist_ok=True); yol = lambda n: os.path.join(cik, f"k{ilk + n:04d}.png")

    def is_(i):
        a, b = oku(K[i]), oku(K[i + 1]); yaz(yol(i * kat), a); r = []
        for j, (z, rk) in enumerate(aralar(a, b, kat), 1): yaz(yol(i * kat + j), z); r.append((rk, i * kat + j))
        return r
    with ThreadPoolExecutor(4) as e: S = [x for l in e.map(is_, range(len(K) - 1)) for x in l]
    yaz(yol((len(K) - 1) * kat), oku(K[-1])); kotu = sorted(n for r, n in S if r > RISK); en = sorted(S, reverse=True)[:4]
    cv2.imencode(".jpg", np.hstack([cv2.resize(oku(yol(n)), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) for _, n in en]))[1].tofile(os.path.join(cik, "_en_riskli.jpg"))
    print(f"{len(K)} kare -> {(len(K) - 1) * kat + 1} kare: {cik}"); print("En riskli kareler (_en_riskli.jpg, bak):", ", ".join(f"k{ilk + n:04d} ({r:.0f})" for r, n in en))
    print(f"Blender'da cizilmesi gereken {len(kotu)} kare: " + (" ".join(str(ilk + n) for n in kotu) or "yok"))


def video(gir, cik, kat, akici):
    c = cv2.VideoCapture(gir); fps, w, h = c.get(5), int(c.get(3)), int(c.get(4)); o, a = c.read(); n = 0; kotu = []
    if not o: sys.exit("Video acilmadi")
    q = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(fps * (kat if akici else 1)), "-i", "-", "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", "-movflags", "+faststart", cik], stdin=subprocess.PIPE)
    with ThreadPoolExecutor(4) as e:
        sira = []
        while True:
            o, b = c.read()
            if o: sira.append((a, e.submit(aralar, a, b, kat))); a = b
            while sira and (len(sira) > 8 or not o):
                x, s = sira.pop(0); q.stdin.write(x.tobytes()); n += 1
                for z, r in s.result(): q.stdin.write(z.tobytes()); n += 1; kotu += [n] if r > RISK else []
            if not o: break
    q.stdin.write(a.tobytes()); q.stdin.close(); q.wait(); print(f"{cik}: {n + 1} kare; bulanik cikabilecek {len(kotu)} kare" + (f", ilki {kotu[0] / (fps * (kat if akici else 1)):.1f}. sn'de" if kotu else ""))


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("tur", choices=["kareler", "video"]); a.add_argument("girdi"); a.add_argument("cikti")
    a.add_argument("--kat", type=int, default=2); a.add_argument("--akici", action="store_true"); a = a.parse_args()
    kareler(a.girdi, a.cikti, a.kat) if a.tur == "kareler" else video(a.girdi, a.cikti, a.kat, a.akici)
