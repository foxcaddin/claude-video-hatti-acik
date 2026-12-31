"""Kapi olc: filmin son saniyelerine sonradan giren sey ("yarin ne olacak?" hareketi) gorunuyor mu? Yerel, kredisiz.

  python kapi_olc.py film.mp4 [--son 3.5] [--kutu x0,y0,x1,y1] [--resim cikti.jpg] [--serit kor.jpg]

Son cekimin butun karelerini ilk karesiyle karsilastirir (kamera kaymasini hizalayarak cikarir), en uzun ve en belirgin degisen yeri bulur (gelip giden sey de sayilir) ve sunlari olcer.
HER ZAMAN --resim ile bak: sari kutu gercekten yeni seyin ustunde mi? Degilse cikan sayi baska bir seye aittir.
  yer      guvenli alanda mi (x %6-84, y %12-76; gerisini Shorts ve Reels dugmeleri ile yazilari kapatir)
  boy      kadrajin yuzde kaci
  sure     ilk gorundugu andan filmin sonuna (kararma varsa kararmaya) kadar kac sn; 1,0 sn altinda izleyen "bir anda belirdi" ya da hic gormedi
  kontrast eski hali ve cevresiyle renk farki (Lab)
  ses      gorundugu anin 0,35 sn cevresinde belirgin bir ses baslangici var mi
  kararma  sondaki kararma ipucunu yiyor mu
  kopru    son cekimden hemen once ses soluyor mu; 6 dB'den fazla dususte izleyen "bitti" sanip gecer, ipucunu hic gormez
Kapi eklenmemis filmde kahramanin kendi hareketi olculur; bu bir hata degildir.
Arac yeni seyi yanlis secerse (kahramanin kendi hareketi daha buyukse) --kutu ile yerini ver: 0-1 arasi oran, son karedeki kutu.
Olcemedigi: anlam. "Hatayla girmis gibi mi, soru doguruyor mu?" sorusunu filmi bilmeyen birine (ya da ajana) kare seridiyle sor:
--serit son kesmeden 1,5 sn once baslayan 10 kareyi yazisiz, saniyesiz yan yana koyar (dosya adi da hikayeyi ele vermesin).
Kaynak (2026-12-23): Gemini'nin uc hatasi (kosede kalma, kontrastsizlik, neden-sonuc kopuklugu) + 8a/2'de 0,3 sn'lik olayin okunmamasi.
Cikis kodu: 0 gecti, 1 bakilacak sey var, 2 olculemedi.
"""
import argparse
import subprocess
import sys

import cv2
import numpy as np

GX0, GX1, GY0, GY1 = .06, .84, .12, .76
G = 270


def sonda(f):
    o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.split()
    v = next(s.split(",") for s in o if s.startswith("video")); a, b = v[3].split("/")
    return int(v[1]), int(v[2]), float(a) / float(b), float(o[-1].strip(",")), any(s.startswith("audio") for s in o)


def kareler(f, bas, w, h):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{bas:.3f}", "-i", f, "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    n = len(p) // (w * h * 3); return np.frombuffer(p[:n * w * h * 3], np.uint8).reshape(n, h, w, 3)


def ses_zarfi(f, bas, fps, n):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{bas:.3f}", "-i", f, "-ac", "1", "-ar", "24000", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(p, np.float32); s = int(24000 / fps); m = min(n, len(x) // s)
    if m < 4: return None
    return 20 * np.log10(np.sqrt((x[:m * s].reshape(m, s) ** 2).mean(1)) + 1e-6)


def kopru(f, tk):
    """Son cekime gecis: onceki 2 sn'nin ortalama duzeyi ile kesmenin cevresindeki (-1 .. +0,5 sn) en sessiz yarim saniye arasindaki fark, dB."""
    if tk < 3: return None
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{tk - 3:.3f}", "-t", "3.5", "-i", f, "-ac", "1", "-ar", "24000", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(p, np.float32).astype(np.float64) ** 2
    if len(x) < 3.4 * 24000: return None
    dB = lambda t0, t1: 10 * np.log10(x[int(t0 * 24000):int(t1 * 24000)].mean() + 1e-12)
    return dB(0, 2) - min(dB(t, t + .5) for t in np.arange(2, 3.01, .125))


def hizala(ref, kare, on):
    """ref -> kare benzerlik donusumu (kaydirma + yakinlasma). Bulunamazsa onceki."""
    a, b = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), cv2.cvtColor(kare, cv2.COLOR_BGR2GRAY)
    p = cv2.goodFeaturesToTrack(a, 500, .01, 6)
    if p is None or len(p) < 12: return on
    t = cv2.transform(p, on).astype(np.float32); q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, t.copy(), winSize=(21, 21), maxLevel=3, flags=cv2.OPTFLOW_USE_INITIAL_FLOW); k = st[:, 0] == 1
    if k.sum() < 12: return on
    M, i = cv2.estimateAffinePartial2D(p[k], q[k], ransacReprojThreshold=1.5)
    return M if M is not None and i.sum() >= max(12, .3 * k.sum()) else on


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film"); ap.add_argument("--son", type=float, default=3.5); ap.add_argument("--kutu"); ap.add_argument("--resim"); ap.add_argument("--serit"); a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    W, H, fps, D, sesli = sonda(a.film); h = int(round(G * H / W / 2) * 2); bas = max(0, D - a.son); X = kareler(a.film, bas, G, h); n = len(X)
    if n < 8: print("OLCULEMEDI: kare okunamadi"); return 2
    isik = X.reshape(n, -1).mean(1)
    d = np.array([cv2.absdiff(X[i], X[i - 1]).mean() for i in range(1, n)]); kes = [i + 1 for i in range(len(d)) if d[i] > 14 and d[i] > 5 * (np.median(d) + .3)]   # son cekim: penceredeki son kesme
    c = max([k for k in kes if n - k > .5 * fps] or [0]); ort = np.median(isik[c:c + max(4, (n - c) // 2)]); son = n   # isik yalniz son cekimin kendi ilk yarisiyla kiyaslanir
    while son > c + 4 and isik[son - 1] < .82 * ort: son -= 1
    kararma = (n - son) / fps
    if a.serit:
        K = kareler(a.film, max(0, bas + c / fps - 1.5), 300, int(round(150 * H / W) * 2)); s = [K[i] for i in np.linspace(0, len(K) - 1, 10).round().astype(int)]
        cv2.imwrite(a.serit, np.vstack([np.hstack(s[:5]), np.hstack(s[5:])]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    ref = np.median(X[c:c + 3], axis=0).astype(np.uint8); M = np.float32([[1, 0, 0], [0, 1, 0]]); F = np.zeros((son - c, h, G), np.float32); yeni = []
    for j in range(c, son):
        M = hizala(ref, X[j], M); r = cv2.warpAffine(ref, M, (G, h), borderMode=cv2.BORDER_REPLICATE); gec = cv2.warpAffine(np.full((h, G), 255, np.uint8), M, (G, h)) > 250
        A, B = (cv2.cvtColor(cv2.GaussianBlur(q, (5, 5), 0), cv2.COLOR_BGR2LAB).astype(np.float32) for q in (X[j], r)); F[j - c] = np.sqrt(((A - B) ** 2).sum(2)) * gec; yeni.append(r)
    C = np.stack([cv2.morphologyEx((f > 20).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) for f in F]).astype(bool); say = C.sum(0) / fps   # her pikselin kac sn degismis kaldigi: gelip giden sey de sayilir
    P = np.where(C, F, 0).sum(0) / np.maximum(C.sum(0), 1); m = cv2.morphologyEx((say >= .35).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    nb, et, st, me = cv2.connectedComponentsWithStats(m); aday = sorted(((float((P * say)[et == i].sum()), i) for i in range(1, nb) if st[i, 4] >= 30), reverse=True)
    if a.kutu:
        x0, y0, x1, y1 = (float(v) for v in a.kutu.split(",")); x0, x1, y0, y1 = int(x0 * G), int(x1 * G), int(y0 * h), int(y1 * h); ic = np.zeros((h, G), bool); ic[y0:y1, x0:x1] = True; mk = ic & (say >= .2)
        if mk.sum() < 20: print("kutunun icinde degisen bir sey yok; kutuyu --resim ciktisina bakarak ver"); return 1
    elif aday:
        i = aday[0][1]; x0, y0, bw, bh, _ = st[i]; x1, y1 = x0 + bw, y0 + bh; mk = et == i
    else:
        print(f"{a.film.replace(chr(92), '/').split('/')[-1]}  son {a.son:g} sn: YENI BIR SEY YOK (son cekim boyunca kadraj ayni kaliyor)" + (f" · sonda {kararma:.1f} sn kararma" if kararma > .1 else "")); return 1
    z = C[:, mk].mean(1); iy = z > max(.25, .45 * z.max()); t0 = next((j for j in range(len(iy)) if iy[j:j + 3].all()), int(z.argmax())); tson = max(j for j in range(len(iy)) if iy[j]) if iy.any() else t0; ilk = bas + (c + t0) / fps; sure = float(iy.sum()) / fps; or_ = c + (t0 + tson) // 2; gitti = tson < len(iy) - int(.2 * fps)
    al = C.reshape(len(C), -1).sum(1); t1 = next((j for j in range(len(al)) if (al[j:j + 3] >= .4 * mk.sum()).all()), t0); gelis = f"kadrajda ilk degisim {bas + (c + t1) / fps:.1f}. sn'de" if t1 < t0 - .3 * fps else ''   # ucarak ya da yuruyerek gelen sey yerine sonradan varir
    ys, xs = np.nonzero(mk); gx, gy = xs / G, ys / h; guv = float(((gx > GX0) & (gx < GX1) & (gy > GY0) & (gy < GY1)).mean()); boy = 100 * mk.mean(); kon = float(P[mk].mean())
    hal = cv2.dilate(mk.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool) & ~mk; L = cv2.cvtColor(X[or_], cv2.COLOR_BGR2LAB).astype(np.float32); cev = float(np.linalg.norm(L[mk].mean(0) - L[hal].mean(0))) if hal.sum() > 20 else 0
    S = []
    if guv < .8: S.append(f"yeri: %{100 * (1 - guv):.0f}'i dugme ve yazi alaninda kaliyor (x %6-84, y %12-76 icine al)")
    if boy < .6: S.append(f"kucuk: kadrajin %{boy:.1f}'i; kamera ona yaklassin ya da buyut")
    if sure < 1.0: S.append(f"kisa: yerinde yalniz {sure:.1f} sn duruyor; en az 1,0 sn kalsin" + (f" ({gelis}; oradan gelen yeni seyse sure yeterli, --serit ile bak)" if gelis else ""))
    if max(kon, cev) < 16: S.append(f"silik: eski haliyle farki {kon:.0f}, cevresiyle {cev:.0f}; isik ya da renk farki ver")
    if kararma > .1: S.append(f"kararma: son {kararma:.1f} sn karariyor, ipucunun ustune kararma koyma")
    if boy > 60: S = ["butun kadraj degisiyor (isik gecisi, erime ya da kamera): arac yeni seyi ayiramadi, yerini --kutu ile ver"]
    ses = "film sessiz"
    if sesli:
        E = ses_zarfi(a.film, bas, fps, n)
        if E is not None:
            u = c + t0; g = int(.35 * fps); lo, hi = max(1, u - g), min(len(E), u + int(.6 * fps)); on = np.median(E[max(0, lo - int(fps)):lo]) if lo > 2 else np.median(E); at = float(E[lo:hi].max() - on) if hi > lo else 0
            ses = f"{at:+.0f} dB" + (" (belirgin)" if at >= 6 else " (belirgin degil)")
            if at < 6: S.append("ses: gorundugu anda onu destekleyen belirgin bir ses yok")
        dus = kopru(a.film, bas + c / fps) if c else None
        if dus is not None:
            ses += f", kesmede {-dus:+.0f} dB"
            if dus > 6: S.append(f"kopru: son cekimden once ses {dus:.0f} dB dusuyor, izleyen 'bitti' sanip gecer; son cekimin sesini kesmeden 0,8 sn once baslat, muzigin sonusunu onun ustune tasir, hareketsiz uyku planini 1,5 sn'ye indir")
    print(f"{'GECTI' if not S else 'BAK  '}  {a.film.replace(chr(92), '/').split('/')[-1]}  yeni sey {ilk:.1f}. sn'de, {sure:.1f} sn gorunuyor{' (sonra gidiyor)' if gitti else ''}{', ' + gelis if gelis else ''} · yer x %{100 * gx.mean():.0f} y %{100 * gy.mean():.0f} (guvenli alanda %{100 * guv:.0f}) · boy %{boy:.1f} · fark {kon:.0f}, cevreyle {cev:.0f} · ses {ses}")
    for s in S: print("   -", s)
    if not a.kutu and len(aday) > 1:
        print("   oteki degisen yerler (--kutu ile sec):", " | ".join(f"{st[i, 0] / G:.2f},{st[i, 1] / h:.2f},{(st[i, 0] + st[i, 2]) / G:.2f},{(st[i, 1] + st[i, 3]) / h:.2f}" for _, i in aday[1:4]))
    if a.resim:
        w2 = 360; h2 = int(w2 * H / W); K = kareler(a.film, bas, w2, h2); o = w2 / G; T = []
        for j, ad in ((c, "once"), (min(c + t0, son - 1), "ilk an"), (or_, "orta"), (son - 1, "son")):
            q = K[min(j, len(K) - 1)].copy(); cv2.rectangle(q, (int(GX0 * w2), int(GY0 * h2)), (int(GX1 * w2), int(GY1 * h2)), (255, 255, 255), 1)
            if ad != "once": cv2.rectangle(q, (int(x0 * o), int(y0 * o)), (int(x1 * o), int(y1 * o)), (0, 230, 255), 2)
            cv2.rectangle(q, (0, 0), (150, 26), (0, 0, 0), -1); cv2.putText(q, f"{ad} {bas + j / fps:.1f}", (5, 19), cv2.FONT_HERSHEY_SIMPLEX, .55, (0, 255, 255), 1, cv2.LINE_AA); T.append(q)
        cv2.imwrite(a.resim, np.hstack(T), [cv2.IMWRITE_JPEG_QUALITY, 88])
    return 1 if S else 0


if __name__ == "__main__":
    sys.exit(main())
