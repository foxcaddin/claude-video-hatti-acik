# -*- coding: utf-8 -*-
"""Filmin sesinde ugultu ve tislama arar (kulakla dinleyemeyen icin).

    python ~/.claude/tools/ses_bant.py film.mp4 [film2.mp4 ...] [--json cikti.json]
    python ~/.claude/tools/ses_bant.py ses/final_ton_pad.wav --dosya     # tek ses dosyasinin enerjisi hangi frekansta

Yarim saniyelik pencerelerde uc bant olcer: bas (20-120 Hz), orta (120-5000 Hz), tiz (5-12 kHz).
UYARI verir:
  - ugultu : bas, ortadan en cok 1 dB dusuk ya da yuksek ve bu 1,5 sn ya da daha uzun suruyor
             (sicak "pad" tonu 110 Hz'lik duz ugultu cikabilir; izleyen "gerilim filmi gibi" der)
  - tislama: tiz, ortadan en cok 6 dB dusuk ve 1,5 sn ya da daha uzun suruyor
Cikis kodu hep 0'dir: bu bir kapi degil, bakilacak yer listesidir. Su alti, gok gurultusu, dev golgesi gibi
bilerek konan bas icin uyariyi gec; kaynagini timeline.json'dan bul (o saniyede hangi sesler caliyor).
Care: sese hp=150 (yuksek geciren) ver ya da duzeyini dusur. 8a'da (23 Aralik 2026) yedi filmin kapanis tonu boyle bulundu.
"""
import sys, json, subprocess
import numpy as np

SR = 24000


def oku(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)


def bantlar(x, pencere=.5):
    n = int(SR * pencere); R = []
    fr = np.fft.rfftfreq(n, 1 / SR); w = np.hanning(n)
    for i in range(len(x) // n):
        P = np.abs(np.fft.rfft(x[i * n:(i + 1) * n] * w)) ** 2
        d = lambda a, b: float(10 * np.log10(P[(fr >= a) & (fr < b)].sum() / n / n * 16 / 3 + 1e-12))   # 16/3: Hann penceresinin guc duzeltmesi; sonuc bandin gercek RMS dBFS degeri (ffmpeg astats ile sinandi)
        R.append((d(20, 120), d(120, 5000), d(5000, 12000)))
    return np.array(R).reshape(-1, 3)


def araliklar(isaret, pencere=.5, en_az=1.5):
    A = []; b = None
    for i, v in enumerate(list(isaret) + [False]):
        if v and b is None: b = i
        if not v and b is not None:
            if (i - b) * pencere >= en_az: A.append((b * pencere, i * pencere))
            b = None
    return A


def film(f):
    x = oku(f); R = bantlar(x)
    if not len(R): return {"dosya": f, "hata": "ses yok ya da yarim saniyeden kisa"}
    duyulur = R[:, 1] > -45                                   # sessize yakin pencerede oran anlamsiz
    ug = araliklar((R[:, 0] >= R[:, 1] - 1) & duyulur & (R[:, 0] > -30))
    ti = araliklar((R[:, 2] >= R[:, 1] - 6) & duyulur & (R[:, 2] > -32))
    return {"dosya": f, "sure": round(len(x) / SR, 2), "bas_ort": round(float(R[:, 0].mean()), 1), "orta_ort": round(float(R[:, 1].mean()), 1), "tiz_ort": round(float(R[:, 2].mean()), 1),
            "ugultu": [[a, b, round(float((R[int(a * 2):int(b * 2), 0] - R[int(a * 2):int(b * 2), 1]).mean()), 1)] for a, b in ug],
            "tislama": [[a, b, round(float((R[int(a * 2):int(b * 2), 2] - R[int(a * 2):int(b * 2), 1]).mean()), 1)] for a, b in ti],
            "en_bas": [[round(i * .5, 1), round(float(R[i, 0]), 1)] for i in np.argsort(-R[:, 0])[:3]]}


def dosya(f):
    x = oku(f)
    if len(x) < 256: print("%s: ses yok" % f); return
    P = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; fr = np.fft.rfftfreq(len(x), 1 / SR); T = P.sum() + 1e-20
    B = [(20, 60), (60, 120), (120, 250), (250, 500), (500, 1000), (1000, 2500), (2500, 5000), (5000, 12000)]
    print("%s  %.1f sn  en guclu %.0f Hz" % (f.replace("\\", "/").split("/")[-1], len(x) / SR, fr[int(np.argmax(P))]))
    print("   " + "  ".join("%d-%d Hz %%%d" % (a, b, round(100 * P[(fr >= a) & (fr < b)].sum() / T)) for a, b in B))
    if P[(fr >= 20) & (fr < 120)].sum() / T > .4: print("   UYARI enerjinin %%%d'i 120 Hz'in altinda: film sesinde ugultu olur, hp=150 ile kullan" % round(100 * P[(fr >= 20) & (fr < 120)].sum() / T))


def main():
    a = [v for v in sys.argv[1:]]
    if not a or a[0] in ("-h", "--help"): print(__doc__); return
    js = None
    if "--json" in a: i = a.index("--json"); js = a[i + 1]; del a[i:i + 2]
    if "--dosya" in a:
        a.remove("--dosya")
        for f in a: dosya(f)
        return
    S = []
    for f in a:
        r = film(f); S.append(r); ad = f.replace("\\", "/").split("/")[-1]
        if r.get("hata"): print("%-30s %s" % (ad, r["hata"])); continue
        durum = "UYARI" if (r["ugultu"] or r["tislama"]) else "ok   "
        print("%s %-30s bas %.1f  orta %.1f  tiz %.1f dB | en yuksek bas: %s" % (durum, ad[:30], r["bas_ort"], r["orta_ort"], r["tiz_ort"], " ".join("%.1f sn (%.0f)" % (t, d) for t, d in r["en_bas"])))
        for b0, b1, f0 in r["ugultu"]: print("      ugultu  %.1f-%.1f sn (bas ortadan %+.1f dB)" % (b0, b1, f0))
        for b0, b1, f0 in r["tislama"]: print("      tislama %.1f-%.1f sn (tiz ortadan %+.1f dB)" % (b0, b1, f0))
    if js: json.dump(S, open(js, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
