# -*- coding: utf-8 -*-
"""Kredisiz yakin plan ve 16:9 -> 9:16 cevirme. Kaynak dosyaya dokunmaz; ses aynen kalir.

  python yeniden_kadraj.py oner   film.mp4 plan.json            kesmeleri bulur, odak onerir (Claude sayfaya bakip duzeltir)
  python yeniden_kadraj.py uygula film.mp4 plan.json cikti.mp4  1080x1920 yazar, yanina <cikti>_sayfa.jpg koyar
  python yeniden_kadraj.py onar   film.mp4 cikti.mp4            kadraja dokunmaz: siyah acilisi atar, uzun kararmayi kisaltir,
                                                                kisik sesi -15 LUFS'a yaklastirir (Adana filmleri -23 idi)

plan.json: {"parcalar": [
   {"t0": 0.5, "t1": 3.5, "odak": [0.5, 0.5], "olcek": 1.0},     genis (9:16 kaynakta tam kadraj)
   {"t0": 3.5, "t1": 6.0, "odak": [0.30, 0.68], "olcek": 1.8},   yakin plan: odak = karakterin yuzu (0-1)
   {"t0": 6.0, "t1": 9.0, "odak": [0.2, 0.5], "odak2": [0.6, 0.5]},  kadraj bir kahramandan oburune kayar (16:9'da ikisi uzaksa)
   {"t0": 9.0, "t1": 11.0, "bulanik": true, "odak": [0.5, 0.5], "oran": 1.0}   son care: 1:1 kesit + bulanik zemin
 ], "ses_kapanis": 0.4}

Neden var: 9_16 klasorundeki 11 film yatay goruntuyu siyah bantla veriyordu (ekranin %32'si dolu). 5a-6a filmlerinde
goz ayni sabit plana 15-52 sn bakiyordu. Yakin plan ayni goruntuden kesildigi icin olcek, isik ve yer hic sicramaz.

Kurallar: yakin planin olcegi 1.5-2.2 (1.5'in alti kesme gibi degil hata gibi gorunur; 2.2'nin ustu bulanik).
Parcalar bitisik olur (t1 = sonraki t0), yoksa ses kayar; arac bunu denetler. Zaman, ilk goruntu karesinden sayilir.
Kesmeye denk gelen sinirlari oner bulur; elle yazarken onun verdigi t0/t1 degerlerini aynen kullan.
"""
import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from izleyici_denetim import bilgi, olc, ses  # noqa: E402

W, H = 1080, 1920


def _kucuk(p, w, h, fps):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-an", "-vf", f"fps={fps},scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, h, w, 3).astype(np.float32)


def _zaman(film):
    """(kare hizi, goruntunun dosya basina gore gecikmesi, goruntu suresi).

    Plan zamani hep ILK GORUNTU KARESINDEN sayilir. CapCut dosyalarinda goruntu sesten 0,083 sn sonra basliyor; bu
    hesaba katilmazsa her kesmede bir kare yanlis kadrajla gorunur (2026-12-22, Bahara Kadar'da 16 kesmenin 14'u)."""
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", film], capture_output=True).stdout)
    v = next(x for x in j["streams"] if x["codec_type"] == "video")
    a, b = map(int, v["r_frame_rate"].split("/"))
    fps = a / b
    if not 10 <= fps <= 61:
        a, b = map(int, v["avg_frame_rate"].split("/"))
        fps = a / b
    return fps, float(v.get("start_time") or 0) - float(j["format"].get("start_time") or 0), float(v.get("duration") or j["format"]["duration"])


def _ara(fps, gecikme, kare):
    """'kare' numarali kareyi ilk kare yapan -ss degeri: iki karenin tam ortasi, yuvarlama hatasi kalmaz."""
    return max(0.0, gecikme + (kare - 0.5) / fps)


def _tam_kare(film, t, fps, gecikme):
    """Yaklasik kesme anini kare kare arar; yeni cekimin ilk karesinin zamanini verir."""
    b = max(0, round((t - 0.25) * fps))
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{_ara(fps, gecikme, b):.5f}", "-t", "0.6", "-i", film, "-an", "-vf", "scale=48:48:flags=area", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, 48 * 48 * 3).astype(np.float32)
    return (b + int(np.abs(np.diff(a, axis=0)).mean(1).argmax()) + 1) / fps if len(a) > 2 else t


def oner(film, plan):
    en, boy, _, _ = bilgi(film)
    kfps, gecikme, sure = _zaman(film)
    yatay = en > boy
    fps, w, h = 8, (128 if yatay else 72), (72 if yatay else 128)
    a = _kucuk(film, w, h, fps)
    L = a.mean((1, 2, 3))
    o = olc(film)
    with ThreadPoolExecutor(8) as ex:
        anlar = sorted(set(ex.map(lambda t: _tam_kare(film, t, kfps, gecikme), o["kesmeler"])))
    ref, bas = np.median(L[fps:3 * fps]), 0
    while bas < 2 * fps and L[bas] < 0.7 * ref:      # karanlik acilisi atla
        bas += 1
    son = sure - max(0.0, o["kapanis_karanlik"] - 0.2)   # karanlik kapanisi atla
    anlar = [bas / fps] + [t for t in anlar if bas / fps + 0.3 < t < son - 0.3] + [son]
    P = []
    for t0, t1 in zip(anlar, anlar[1:]):
        i, j = int(round(t0 * fps)), max(int(round(t1 * fps)), int(round(t0 * fps)) + 2)
        s = a[i:j]
        har = np.abs(np.diff(s, axis=0)).mean((0, 3))
        renk = np.abs(s.mean(0) - np.median(s.mean(0), axis=(0, 1))).mean(-1)
        m = har / (har.max() + 1e-6) + 0.35 * renk / (renk.max() + 1e-6)
        if yatay:
            pw = int(round(h * 9 / 16 * (w / h) * (boy / en)))
            sut = m.sum(0)
            t = np.convolve(sut, np.ones(pw), "valid")
            x = int(t.argmax())
            pay = float(t[x] / sut.sum())
            P.append({"t0": round(t0, 4), "t1": round(t1, 4), "odak": [round((x + pw / 2) / w, 3), 0.5], "olcek": 1.0, "pay": round(pay, 2)})
        else:
            t, yakin = i, False
            while j - t > 0:
                n = int((2.6 if yakin else 3.4) * fps)
                e = j if j - t < n + 1.4 * fps else t + n
                mm = np.abs(np.diff(a[t:e], axis=0)).mean((0, 3)) if e - t > 1 else har
                esik = mm > np.percentile(mm, 92)
                yy, xx = np.nonzero(esik)
                P.append({"t0": round(t0 if t == i else t / fps, 4), "t1": round(t1 if e == j else e / fps, 4), "odak": [round(float(np.median(xx)) / w, 3), round(float(np.median(yy)) / h, 3)] if yakin else [0.5, 0.5], "olcek": 1.8 if yakin else 1.0})
                t, yakin = e, not yakin
    P[-1]["t1"] = round(min(P[-1]["t1"], sure), 4)
    Path(plan).write_text(json.dumps({"parcalar": P, "ses_kapanis": 0.4}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(P)} parca onerildi -> {plan}  (odaklari sayfaya bakarak duzelt)")


def _acilis(L, fps=24):
    """Siyah acilistan sonraki ilk temiz karenin numarasi (karanlik acilis yoksa 0).

    CapCut gecisinde siyahtan sonra 3-4 karelik beyaz bir patlama olabiliyor (parlaklik normalin 1,7-2,5 kati). O kare
    ilk kare olursa film bembeyaz acilir; bu yuzden patlama da atlanir (2026-12-22, 9_16 kopyalarinda goruldu)."""
    ref = float(np.median(L[fps:3 * fps]))
    b = 0
    while b < 2 * fps and L[b] < 0.93 * ref:
        b += 1
    if not 0 < b < 2 * fps:
        return 0
    otur = float(np.median(L[b + 8:b + 24]))
    parlak = [k for k in range(b, min(b + 8, len(L))) if L[k] > 1.15 * otur]
    if parlak:
        b = parlak[-1] + 1
        while b < min(len(L), 2 * fps + 12) and L[b] > 1.03 * otur:
            b += 1
    return b


def _calis(kom):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error"] + kom, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("ffmpeg HATASI: " + r.stderr[-900:])


def _ses_yaz(film, video, goruntu, cikti, bas, sn, k):
    """video: goruntu girdisi (None ise ciktinin kendi goruntusu aynen kalir). Filmin [bas, bas+sn] sesini k dB ile koyar;
    gercek tepe -1 dBTP'yi gecerse siniri indirip yalniz sesi yeniden yazar."""
    sinir = 0.80
    for tur in range(4):
        af = f"volume={k:.2f}dB,alimiter=limit={sinir:.3f}:level=false:attack=3:release=80,afade=t=in:d=0.06,afade=t=out:st={sn - 0.4:.3f}:d=0.4"
        ilk = video is not None and tur == 0
        hedef = cikti if ilk else cikti + ".yeni.mp4"
        _calis((video if ilk else ["-i", cikti]) + ["-ss", f"{bas:.4f}", "-t", f"{sn:.4f}", "-i", film, "-map", "0:v:0", "-map", "1:a:0"]
               + (goruntu if ilk else ["-c:v", "copy"]) + ["-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", hedef])
        if not ilk:
            os.replace(hedef, cikti)
        tepe = ses(cikti)[1]
        if tepe is None or tepe <= -1.0:
            return
        sinir *= 10 ** ((-1.2 - tepe) / 20)


def onar(film, cikti):
    o = olc(film)
    kfps, gecikme, _ = _zaman(film)
    L = _kucuk(film, 32, 32, 24).mean((1, 2, 3))
    n, b = len(L), _acilis(L)
    son = o["sure"] if o["kapanis_karanlik"] <= 0.6 else n / 24 - o["kapanis_karanlik"] + 0.3
    kare = int(np.ceil(b / 24 * kfps - 1e-6))        # kaynakta ilk gosterilecek kare
    sn = min(son, n / 24) - kare / kfps
    video = (["-ss", f"{_ara(kfps, gecikme, kare):.5f}"] if kare else []) + ["-t", f"{sn:.4f}", "-i", film]
    goruntu = ["-vf", "setpts=PTS-STARTPTS", "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p"]
    k = 0.0
    if o["lufs"] is None:
        _calis(video + goruntu + ["-an", "-movflags", "+faststart", cikti])
    else:
        k = -15.0 - o["lufs"]
        if k > 0 and o["tepe"] is not None:          # sinirlayici en cok 6 dB is yapsin, yoksa ses ezilir
            k = max(0.0, min(k, -1.0 - o["tepe"] + 6))
        _ses_yaz(film, video, goruntu, cikti, max(0.0, gecikme + kare / kfps), sn, k)
    print(f"{cikti}: bastan {kare / kfps:.2f} sn, sondan {max(0.0, n / 24 - kare / kfps - sn):.2f} sn atildi; ses {k:+.1f} dB")


def uygula(film, plan, cikti):
    pl = json.loads(Path(plan).read_text(encoding="utf-8"))
    P = pl["parcalar"]
    en, boy, _, sesli = bilgi(film)
    fps, gecikme, sure = _zaman(film)
    for a, b in zip(P, P[1:]):
        if abs(a["t1"] - b["t0"]) > 0.001:
            sys.exit(f"HATA: parcalar bitisik degil ({a['t1']} -> {b['t0']}); ses kayar")
    if P[-1]["t1"] > sure + 0.05:
        sys.exit(f"HATA: plan filmden uzun ({P[-1]['t1']} > {sure:.2f})")
    inp, fc, top = [], [], 0
    for i, p in enumerate(P):
        k0, k1 = round(p["t0"] * fps), round(p["t1"] * fps)
        n = k1 - k0
        top += n
        inp += ["-ss", f"{_ara(fps, gecikme, k0):.5f}", "-t", f"{(n + 3) / fps:.4f}", "-i", film]
        fx, fy = p.get("odak", [0.5, 0.5])
        bas = f"[{i}:v]setpts=PTS-STARTPTS,fps={fps:.5f},"
        if p.get("bulanik"):
            o = p.get("oran", 1.0)
            kw = min(en, int(boy * o)) // 2 * 2
            kx = int(np.clip(fx * en - kw / 2, 0, en - kw))
            hh = int(round(W / kw * boy)) // 2 * 2
            fc.append(f"{bas}crop={kw}:{boy}:{kx}:0,split[a{i}][b{i}];[a{i}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=38,eq=brightness=-0.06[z{i}];"
                      f"[b{i}]scale={W}:{hh}:flags=lanczos[o{i}];[z{i}][o{i}]overlay=0:(H-h)/2,setsar=1,format=yuv420p,trim=end_frame={n},setpts=PTS-STARTPTS[v{i}]")
            continue
        s = max(W / en, H / boy) * p.get("olcek", 1.0)
        sw, sh = int(np.ceil(en * s / 2) * 2), int(np.ceil(boy * s / 2) * 2)
        yer = lambda f: (int(np.clip(f[0] * sw - W / 2, 0, sw - W)), int(np.clip(f[1] * sh - H / 2, 0, sh - H)))
        x, y = yer((fx, fy))
        if "odak2" in p:       # ilk ve son %22'de durur, arada yumusak kayar
            x2, y2 = yer(p["odak2"])
            e = f"(1-cos(PI*clip((n/{n}-0.22)/0.56\\,0\\,1)))/2"
            x, y = f"'{x}+({x2 - x})*{e}'", f"'{y}+({y2 - y})*{e}'"
        kes = ",unsharp=5:5:0.5:5:5:0" if s * min(en / W, boy / H) > 1.3 or s > 1.4 else ""
        fc.append(f"{bas}scale={sw}:{sh}:flags=lanczos,crop={W}:{H}:{x}:{y}{kes},setsar=1,format=yuv420p,trim=end_frame={n},setpts=PTS-STARTPTS[v{i}]")
    fc.append("".join(f"[v{i}]" for i in range(len(P))) + f"concat=n={len(P)}:v=1:a=0[v]")
    sn = top / fps
    kom = ["ffmpeg", "-y", "-v", "error"] + inp
    harita = ["-map", "[v]"]
    if sesli:
        kom += ["-ss", f"{max(0.0, gecikme + round(P[0]['t0'] * fps) / fps):.4f}", "-t", f"{sn:.4f}", "-i", film]
        f = pl.get("ses_kapanis", 0.4)
        fc.append(f"[{len(P)}:a]afade=t=in:d=0.08,afade=t=out:st={sn - f:.3f}:d={f}[s]")
        harita += ["-map", "[s]", "-c:a", "aac", "-b:a", "192k"]
    r = subprocess.run(kom + ["-filter_complex", ";".join(fc)] + harita + ["-c:v", "libx264", "-crf", "18", "-preset", "fast", "-r", f"{fps:.5f}", "-movflags", "+faststart", cikti], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("ffmpeg HATASI: " + r.stderr[-900:])
    # kendi denetimi: parca sinirinda art arda iki buyuk degisim = bir karelik yanlis kadraj
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", cikti, "-an", "-vf", "scale=54:96:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, 96 * 54 * 3).astype(np.float32)
    fark = np.concatenate([[0], np.abs(np.diff(a, axis=0)).mean(1), [0, 0]])
    t, flas = 0, []
    for p in P[:-1]:
        t += round(p["t1"] * fps) - round(p["t0"] * fps)
        if fark[t] > 8 and max(fark[t - 1], fark[t + 1]) > max(8, 0.2 * fark[t]):
            flas.append(round(t / fps, 2))
    if len(a) != top:
        print(f"UYARI: {len(a)} kare yazildi, {top} bekleniyordu")
    if flas:
        print("UYARI: su sinirlarda art arda iki buyuk degisim var (sn):", flas, "- kaynakta orada hizli gecis yoksa bir karelik yanlis kadrajdir, kareye bak")
    # denetim sayfasi: her parcanin orta karesi
    ort, t = [], 0
    for p in P:
        n = round(p["t1"] * fps) - round(p["t0"] * fps)
        ort.append(t + n // 2)
        t += n
    sut = min(10, len(ort))
    sat = -(-len(ort) // sut)
    sayfa = str(Path(cikti).with_suffix("")) + "_sayfa.jpg"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", cikti, "-an", "-vf", "select='" + "+".join(f"eq(n\\,{k})" for k in ort) + f"',scale=192:-2,tile={sut}x{sat}:padding=4", "-frames:v", "1", "-fps_mode", "vfr", "-q:v", "3", sayfa])
    print(f"{cikti}  {sn:.1f} sn, {len(P)} parca · sayfa: {sayfa}")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Kredisiz yakin plan ve dikeye cevirme")
    ap.add_argument("is_", metavar="oner|uygula|onar", choices=["oner", "uygula", "onar"])
    ap.add_argument("film")
    ap.add_argument("plan")
    ap.add_argument("cikti", nargs="?")
    x = ap.parse_args()
    if x.is_ == "onar":
        if Path(x.plan).resolve() == Path(x.film).resolve() or not x.plan.lower().endswith(".mp4"):
            sys.exit("HATA: onar icin kaynaktan farkli bir .mp4 cikti adi ver")
        onar(x.film, x.plan)
    elif x.is_ == "oner":
        oner(x.film, x.plan)
    elif not x.cikti:
        sys.exit("HATA: uygula icin cikti adi gerekli")
    elif Path(x.cikti).resolve() == Path(x.film).resolve():
        sys.exit("HATA: cikti, kaynagin ustune yazilamaz")
    else:
        uygula(x.film, x.plan, x.cikti)


if __name__ == "__main__":
    main()
