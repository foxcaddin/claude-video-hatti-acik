"""Goruntu ve ses denetim araci (yalnizca standart kutuphane + ffmpeg/ffprobe).

Kullanim (her yerden; cikti klasoru medya dosyasindan bulunur ya da --cikti ile verilir):
  python klip_denetim.py klip    <mp4> [--fps 5]
  python klip_denetim.py kesme   <A.mp4> <B.mp4> [--a-bitis sn] [--b-baslangic sn]
  python klip_denetim.py titreme <mp4> [--piksel-esik 12] [--esik-gecici 4] [--en-uzun 4]
                                        [--esik-sivri 6] [--izgara 32x18] [--tani x0,x1,y0,y1]
  python klip_denetim.py film    <mp4> --kesmeler t1,t2,...   (saniyeler: capcut_build.py --kuru yazar)
  python klip_denetim.py ses     <dosya...> [--ham]          (LUFS + gercek tepe + sessiz delikler;
                                        --ham = tek efekt dosyalari: bas sessizligi, olay sayisi, kuyruk)

Ciktilar: <proje>/qc/denetim/   (proje koku: medya dosyasindan yukari dogru 00_brief.md / timeline.json /
          cekimler.json bulunan ilk klasor; yoksa klipler|gorseller|ses|kurgu klasorunun ustu; yoksa calisma
          klasoru. 2026-12-07'ye kadar cikti yanlislikla ~/.claude/qc/denetim'e gidiyordu ve projeler karisiyordu.)
  klip    -> <ad>_serit_NN.jpg (5 fps, 480 px kare, 5 sutun, sayfa basina <=20 kare, zaman damgali)
             <ad>_ilk.jpg, <ad>_son.jpg (tam cozunurluk)
  kesme   -> kesme_<A>__<B>.jpg (A'nin kullanilan son 3 karesi | B'nin kullanilan ilk 3 karesi)
  titreme -> <ad>_titreme.json (+ ekrana ozet). Tam cozunurlukte, 32x18 hucre izgarasi:
             kuresel = ffmpeg tblend=difference + signalstats YAVG (butun kare, luma)
             sivri   = hucrede ani degisim (gercek hareketin basinda/sonunda da yukselir)
             gecici  = hucrede beliren/degisen seyin 1-4 kare icinde ESKI HALINE DONMESI
                       (nesne gorunup kayboluyor / kompozit titremesi). Asil olcu bu.
             tekrarlayan_titreme = ayni bolgede 2 sn icinde >= 4 'gecici' olay.
             Ayrintilar titreme() belgesinde. s01_fix'teki baston hatasiyla ayarlandi (piksel_esik 12).
  film    -> <ad>_kesme_NN_<t>.jpg (kesmenin +-0.4 sn cevresinden 6 kare)
"""
import argparse
import json
import os
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

OUTDIR = Path.cwd() / "qc" / "denetim"   # main() icinde medya dosyasina gore yeniden belirlenir


def proje_koku(medya):
    d = Path(medya).resolve().parent
    for k in [d, *list(d.parents)[:4]]:
        if any((k / ad).exists() for ad in ("00_brief.md", "timeline.json", "cekimler.json")):
            return k
    if d.name.lower() in ("klipler", "gorseller", "ses", "kurgu"):
        return d.parent
    return Path.cwd()


# ---------------------------------------------------------------- ortam
def _ffmpeg_yolu():
    if shutil.which("ffmpeg"):
        return
    if os.name == "nt":  # PATH bu oturumda eski olabilir: kayit defterinden tazele
        import winreg
        parcalar = []
        for kok, anahtar in ((winreg.HKEY_CURRENT_USER, r"Environment"),
                             (winreg.HKEY_LOCAL_MACHINE,
                              r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment")):
            try:
                with winreg.OpenKey(kok, anahtar) as k:
                    parcalar.append(os.path.expandvars(winreg.QueryValueEx(k, "Path")[0]))
            except OSError:
                pass
        os.environ["PATH"] = ";".join(parcalar + [os.environ.get("PATH", "")])
    if not shutil.which("ffmpeg"):
        sys.exit("HATA: ffmpeg bulunamadi (PATH).")


def _font():
    f = Path("C:/Windows/Fonts/arial.ttf")
    return "fontfile='C\\:/Windows/Fonts/arial.ttf':" if f.exists() else ""


def _calistir(args):
    r = subprocess.run(args, capture_output=True)
    if r.returncode != 0:
        sys.exit("ffmpeg HATA:\n" + " ".join(map(str, args)) + "\n" + r.stderr.decode("utf-8", "replace")[-2000:])
    return r


def bilgi(mp4):
    r = _calistir(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                   "stream=width,height,r_frame_rate,nb_frames:format=duration", "-of", "json", str(mp4)])
    j = json.loads(r.stdout)
    s = j["streams"][0]
    a, b = s["r_frame_rate"].split("/")
    fps = float(a) / float(b)
    sure = float(j["format"]["duration"])
    nb = int(s.get("nb_frames") or round(sure * fps))
    return dict(w=int(s["width"]), h=int(s["height"]), fps=fps, sure=sure, kare=nb)


def _etiket(metin, boyut=22, x=6, y=6):
    # metin icinde ffmpeg ozel karakterlerini kacir (':' ve '\'' disinda serbest)
    metin = metin.replace("\\", "\\\\").replace(":", "\\:").replace("'", "")
    return (f"drawtext={_font()}text='{metin}':x={x}:y={y}:fontsize={boyut}:fontcolor=white:"
            f"box=1:boxcolor=black@0.65:boxborderw=4")


def _zaman_etiketi(on_ek="", boyut=22):
    on = on_ek.replace(":", "\\:").replace("'", "")
    return (f"drawtext={_font()}text='{on}%{{pts\\:hms}}':x=6:y=6:fontsize={boyut}:fontcolor=white:"
            f"box=1:boxcolor=black@0.65:boxborderw=4")


# ---------------------------------------------------------------- a) klip
def klip(mp4, fps=5.0):
    mp4 = Path(mp4); ad = mp4.stem
    OUTDIR.mkdir(parents=True, exist_ok=True)
    vf = (f"fps={fps}:round=up,scale=480:-2,{_zaman_etiketi()},"
          f"tile=5x4:padding=4:margin=4:color=0x202020")
    _calistir(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-vf", vf, "-fps_mode", "passthrough",
               "-q:v", "3", "-start_number", "1", str(OUTDIR / f"{ad}_serit_%02d.jpg")])
    _calistir(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-frames:v", "1", "-q:v", "2",
               str(OUTDIR / f"{ad}_ilk.jpg")])
    _calistir(["ffmpeg", "-y", "-v", "error", "-sseof", "-0.5", "-i", str(mp4), "-update", "1", "-q:v", "2",
               str(OUTDIR / f"{ad}_son.jpg")])
    cikti = sorted(OUTDIR.glob(f"{ad}_serit_*.jpg")) + [OUTDIR / f"{ad}_ilk.jpg", OUTDIR / f"{ad}_son.jpg"]
    for c in cikti:
        print(c)
    return cikti


# ---------------------------------------------------------------- b) kesme
def _secili_kareler(giris_idx, mp4, kareler, etiketler, sutun, tile_ad):
    """mp4'ten verilen kare indekslerini secip etiketleyip tek satir doseme yapan filtre zinciri."""
    sec = "+".join(f"eq(n\\,{k})" for k in kareler)
    zincir = [f"[{giris_idx}:v]select='{sec}',scale=480:270:force_original_aspect_ratio=decrease,"
              f"pad=480:270:(ow-iw)/2:(oh-ih)/2,split={len(kareler)}" + "".join(f"[{tile_ad}s{i}]" for i in range(len(kareler)))]
    # her kareye farkli etiket: split + trim ile tek tek ayir
    parcalar = []
    for i, et in enumerate(etiketler):
        zincir.append(f"[{tile_ad}s{i}]trim=start_frame={i}:end_frame={i + 1},setpts=PTS-STARTPTS,"
                      f"{_etiket(et, 20)}[{tile_ad}e{i}]")
        parcalar.append(f"[{tile_ad}e{i}]")
    zincir.append("".join(parcalar) + f"hstack=inputs={len(kareler)}[{tile_ad}]")
    return zincir


def kesme(a_mp4, b_mp4, a_bitis=None, b_bas=0.0):
    a_mp4, b_mp4 = Path(a_mp4), Path(b_mp4)
    A, B = bilgi(a_mp4), bilgi(b_mp4)
    if a_bitis is None:
        a_bitis = A["sure"]
    na = min(int(round(a_bitis * A["fps"])), A["kare"])  # kullanilan son kare = na-1
    nb = int(round(b_bas * B["fps"]))
    ka = [max(0, na - 3 + i) for i in range(3)]
    kb = [min(B["kare"] - 1, nb + i) for i in range(3)]
    ea = [f"A {a_mp4.stem} #{k} {k / A['fps']:.3f}s" for k in ka]
    eb = [f"B {b_mp4.stem} #{k} {k / B['fps']:.3f}s" for k in kb]
    fc = _secili_kareler(0, a_mp4, ka, ea, 3, "A") + _secili_kareler(1, b_mp4, kb, eb, 3, "B")
    fc.append("[A]pad=iw+16:ih:0:0:color=red[Ap]")
    fc.append("[Ap][B]hstack=inputs=2[o]")
    OUTDIR.mkdir(parents=True, exist_ok=True)
    out = OUTDIR / f"kesme_{a_mp4.stem}__{b_mp4.stem}.jpg"
    _calistir(["ffmpeg", "-y", "-v", "error", "-i", str(a_mp4), "-i", str(b_mp4), "-filter_complex",
               ";".join(fc), "-map", "[o]", "-frames:v", "1", "-q:v", "2", str(out)])
    print(out)
    return out


# ---------------------------------------------------------------- d) film
def film(mp4, kesmeler):
    mp4 = Path(mp4); I = bilgi(mp4); f = I["fps"]
    OUTDIR.mkdir(parents=True, exist_ok=True)
    cikti = []
    for j, t in enumerate(kesmeler, 1):
        nk = int(round(t * f))  # kesmeden sonraki ilk kare
        kar = [nk + int(round(-0.4 * f)), nk + int(round(-0.2 * f)), nk - 1, nk,
               nk + int(round(0.2 * f)), nk + int(round(0.4 * f))]
        kar = sorted(set(min(max(k, 0), I["kare"] - 1) for k in kar))
        et = [("ONCE " if k < nk else "SONRA ") + f"#{k} {k / f:.3f}s" for k in kar]
        fc = _secili_kareler(0, mp4, kar, et, len(kar), "F")
        out = OUTDIR / f"{mp4.stem}_kesme_{j:02d}_{t:.2f}.jpg"
        _calistir(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-filter_complex", ";".join(fc),
                   "-map", "[F]", "-frames:v", "1", "-q:v", "2", str(out)])
        print(out); cikti.append(out)
    return cikti


# ---------------------------------------------------------------- c) titreme
def _izgara_akisi(mp4, filtre, GX, GY):
    """ffmpeg filtresinin GXxGY gri ciktisini kare kare liste olarak dondurur (0-255 -> 0-100 %)."""
    r = _calistir(["ffmpeg", "-v", "error", "-i", str(mp4), "-filter_complex", filtre, "-map", "[o]",
                   "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "gray", "-"])
    n = GX * GY; v = r.stdout
    return [[b * 100.0 / 255 for b in v[i:i + n]] for i in range(0, len(v) - n + 1, n)]


def _yavg(mp4):
    """Kuresel olcum: ffmpeg tblend=difference + signalstats YAVG (kare basina ortalama mutlak luma farki)."""
    r = _calistir(["ffmpeg", "-v", "error", "-i", str(mp4), "-vf",
                   "format=gray,tblend=all_mode=difference,signalstats,"
                   "metadata=mode=print:key=lavfi.signalstats.YAVG:file=-", "-f", "null", "-"])
    return [float(l.split("=")[1]) for l in r.stdout.decode().splitlines() if "YAVG=" in l]


def _araliklar(isaretli, fps, birlestir=3):
    """ardisik (aralarinda <= birlestir kare bosluk olan) isaretli kareleri araliklara topla."""
    out = []
    for k in sorted(isaretli):
        if out and k - out[-1][1] <= birlestir:
            out[-1][1] = k
        else:
            out.append([k, k])
    return [{"bas_kare": a, "bit_kare": b, "bas_sn": round(a / fps, 3), "bit_sn": round(b / fps, 3),
             "kare_sayisi": sum(1 for k in isaretli if a <= k <= b)} for a, b in out]


def titreme(mp4, carpan=4.0, esik_kuresel=3.0, esik_sivri=6.0, esik_gecici=4.0, piksel_esik=12,
            GX=32, GY=18, pencere=2.0, tekrar=4, tani=None, en_uzun=4, yaygin_esik=12):
    """Tam cozunurlukte calisir; agir is ffmpeg'de.
    D1[t][c]    = hucre c'de |F_t - F_t-1| > piksel_esik olan piksellerin yuzdesi
    DL[L][t][c] = ayni, |F_t+L - F_t| (L kare arayla)
    sivri[t][c]  = D1[t] - medyan(D1[t-3..t+3], t haric)   -> ani degisim. DIKKAT: gercek hareketin
                    baslangic/bitisinde de yukselir (bas cevirme vb.); tek basina hata kaniti degil.
    gecici[t][c] = max_k( min(D1[t], D1[t+k]) - DL[k+1][t-1] ), k=1..en_uzun
                    -> t'de beliren/degisen sey k kare sonra ESKI HALINE DONUYOR (F_t+k ~ F_t-1).
                    Gercek hareket geri donmez; kompozit/nesne titremesi doner. Asil titreme olcusu bu.
    Isaret: sivri > esik_sivri ve D1 > carpan x hucre medyani; gecici > esik_gecici.
    Tekrarlayan titreme: ayni hucre (ya da 3x3 komsulugu) 'pencere' sn icinde >= 'tekrar' kez
    'gecici' isaretli."""
    mp4 = Path(mp4); I = bilgi(mp4); fps = I["fps"]; C = GX * GY
    lut = f"lut=c0='if(gt(val,{piksel_esik}),255,0)'"
    d1 = _izgara_akisi(mp4, f"[0:v]format=gray,tblend=all_mode=difference,{lut},"
                            f"scale={GX}:{GY}:flags=area,format=gray[o]", GX, GY)
    N = len(d1) + 1
    D1 = [[0.0] * C] + d1              # D1[t]: F_t vs F_t-1
    DL = {}
    for L in range(2, en_uzun + 2):    # DL[L][t]: F_t+L vs F_t
        dl = _izgara_akisi(mp4, f"[0:v]format=gray,split[a][b];[b]trim=start_frame={L},setpts=PTS-STARTPTS[b2];"
                                f"[a][b2]blend=all_mode=difference:shortest=1,{lut},"
                                f"scale={GX}:{GY}:flags=area,format=gray[o]", GX, GY)
        DL[L] = dl + [[0.0] * C] * (N - len(dl))
    yavg = _yavg(mp4)
    kuresel = [0.0] + yavg[:N - 1]

    def hucre(c):
        gx, gy = c % GX, c // GX
        return f"x{100 * gx / GX:.0f}-{100 * (gx + 1) / GX:.0f}% y{100 * gy / GY:.0f}-{100 * (gy + 1) / GY:.0f}%"

    med = [statistics.median(D1[t][c] for t in range(1, N)) for c in range(C)]
    sivri_olay, gecici_olay = {}, {}
    G = [[(0.0, 0)] * C for _ in range(N)]
    for t in range(1, N):
        kom = [k for k in range(t - 3, t + 4) if k != t and 1 <= k < N]
        for c in range(C):
            v = D1[t][c]
            if v <= esik_sivri:
                continue
            s = v - statistics.median(D1[k][c] for k in kom)
            if s > esik_sivri and v > carpan * max(med[c], 0.5):
                sivri_olay.setdefault(t, []).append((round(s, 1), round(v, 1), c))
        for c in range(C):
            en, ek = 0.0, 0
            if D1[t][c] > 0:
                for k in range(1, en_uzun + 1):
                    if t + k >= N:
                        break
                    g = min(D1[t][c], D1[t + k][c]) - DL[k + 1][t - 1][c]
                    if g > en:
                        en, ek = g, k
            G[t][c] = (en, ek)
    # gecici: hucre kendi tabanina gore. Taban = hucrenin ust ceyregi (p75): ates, ates isigi, kar gibi
    # SUREKLI titreyen bolgeler kendini bastirir; nadiren titreyen (hata) hucrelerde p75 ~0 kalir.
    gtab = [statistics.quantiles([G[t][c][0] for t in range(1, N)], n=4)[2] for c in range(C)]
    for t in range(1, N):
        for c in range(C):
            en, ek = G[t][c]
            if en > esik_gecici and en > carpan * max(gtab[c], 0.5):
                gecici_olay.setdefault(t, []).append((round(en, 1), ek, c))
    # yaygin: ayni karede cok sayida hucre geri donuyorsa bu nesne titremesi degil, ates isigi /
    # kar / genel parlaklik titremesidir -> ayri listelenir, tekrarlayan hesabina girmez.
    yaygin = {t: len(ls) for t, ls in gecici_olay.items() if len(ls) > yaygin_esik}
    gecici_olay = {t: ls for t, ls in gecici_olay.items() if t not in yaygin}
    kmed = statistics.median(kuresel[1:]) if N > 1 else 0.0
    ksinir = max(carpan * kmed, esik_kuresel)
    kisr = [t for t in range(1, N) if kuresel[t] > ksinir]

    # tekrarlayan titreme: hucre + 8 komsusu birlikte, kayan pencerede olay sayisi
    w = int(round(pencere * fps))
    olay_tc = {}
    for t, ls in gecici_olay.items():
        for _, _, c in ls:
            olay_tc.setdefault(c, set()).add(t)
    tekrar_l = []
    for c in range(C):
        gx, gy = c % GX, c // GX
        ts = set()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if 0 <= gx + dx < GX and 0 <= gy + dy < GY:
                    ts |= olay_tc.get((gy + dy) * GX + gx + dx, set())
        ts = sorted(ts)
        en = max((sum(1 for u in ts if t <= u < t + w) for t in ts), default=0)
        if en >= tekrar and c in olay_tc:
            tekrar_l.append((en, c, ts))
    tekrar_l.sort(key=lambda x: -x[0])
    # ayni bolgeyi bir kez raporla (komsu hucreleri bastir)
    secilen = []
    for en, c, ts in tekrar_l:
        if all(abs(c % GX - s[1] % GX) > 2 or abs(c // GX - s[1] // GX) > 2 for s in secilen):
            secilen.append((en, c, ts))
    tekrarlayan = [dict(merkez_hucre=hucre(c), pencerede_en_cok=en, bas_sn=round(min(ts) / fps, 3),
                        bit_sn=round(max(ts) / fps, 3), zamanlar=[round(t / fps, 3) for t in ts])
                   for en, c, ts in secilen[:10]]

    tum = sorted(set(kisr) | set(sivri_olay) | set(gecici_olay))
    isaretli = []
    for t in tum:
        neden = [ad for ad, ok in (("kuresel", t in kisr), ("sivri", t in sivri_olay),
                                   ("gecici", t in gecici_olay)) if ok]
        k = dict(kare=t, zaman=round(t / fps, 3), neden=neden, kuresel=round(kuresel[t], 2))
        if t in sivri_olay:
            k["sivri"] = [dict(hucre=hucre(c), skor=s, degisen_yuzde=v)
                          for s, v, c in sorted(sivri_olay[t], reverse=True)[:3]]
        if t in gecici_olay:
            k["gecici_hucre_sayisi"] = len(gecici_olay[t])
            k["gecici"] = [dict(hucre=hucre(c), skor=s, geri_donus_kare=kk)
                           for s, kk, c in sorted(gecici_olay[t], reverse=True)[:3]]
        isaretli.append(k)
    olc = dict(
        kuresel=dict(medyan=round(kmed, 3), sinir=round(ksinir, 3), araliklar=_araliklar(kisr, fps)),
        sivri=dict(isaretli_kare=len(sivri_olay), araliklar=_araliklar(list(sivri_olay), fps)),
        gecici=dict(isaretli_kare=len(gecici_olay), araliklar=_araliklar(list(gecici_olay), fps)),
        yaygin=dict(aciklama=f"karede > {yaygin_esik} hucre ayni anda geri donuyor (isik/kar/genel titreme)",
                    isaretli_kare=len(yaygin), araliklar=_araliklar(list(yaygin), fps)),
    )
    en_guclu = sorted(((s, kk, c, t) for t, ls in gecici_olay.items() for s, kk, c in ls), reverse=True)[:15]
    sonuc = dict(
        dosya=str(mp4), fps=fps, kare=N, sure=I["sure"], izgara=f"{GX}x{GY} (tam cozunurluk, hucre "
        f"{I['w'] // GX}x{I['h'] // GY} px)",
        ayar=dict(carpan=carpan, esik_kuresel=esik_kuresel, esik_sivri=esik_sivri, esik_gecici=esik_gecici,
                  piksel_esik=piksel_esik, pencere_sn=pencere, tekrar=tekrar, en_uzun=en_uzun,
                  yaygin_esik=yaygin_esik,
                  birim="sivri/gecici: hucredeki degisen piksel yuzdesi; kuresel: YAVG luma"),
        tekrarlayan_titreme=tekrarlayan,
        en_guclu_gecici=[dict(zaman=round(t / fps, 3), kare=t, hucre=hucre(c), skor=s, geri_donus_kare=kk)
                         for s, kk, c, t in en_guclu],
        olcumler=olc, isaretli=isaretli,
        seri=[dict(kare=t, zaman=round(t / fps, 3), kuresel=round(kuresel[t], 2),
                   d1_max=round(max(D1[t]), 1)) for t in range(N)],
    )
    if tani:
        x0, x1, y0, y1 = tani
        hs = [c for c in range(C) if x0 <= 100 * (c % GX) / GX < x1 and y0 <= 100 * (c // GX) / GY < y1]
        sonuc["tani"] = {hucre(c): dict(medyan=round(med[c], 2), d1=[round(D1[t][c]) for t in range(N)])
                         for c in hs}
    OUTDIR.mkdir(parents=True, exist_ok=True)
    out = OUTDIR / f"{mp4.stem}_titreme.json"
    out.write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{mp4.name}: {N} kare @ {fps:g} fps, izgara {GX}x{GY} -> {out}")
    for ad, o in olc.items():
        ar = ", ".join(f"{a['bas_sn']:.2f}-{a['bit_sn']:.2f}s({a['kare_sayisi']})" for a in o["araliklar"]) or "-"
        print(f"  {ad:8s}: {ar}")
    for e in sonuc["en_guclu_gecici"][:6]:
        print(f"  en guclu gecici {e['zaman']:.3f}s {e['hucre']} skor {e['skor']} ({e['geri_donus_kare']} kare)")
    for s in tekrarlayan:
        print(f"  TEKRARLAYAN {s['merkez_hucre']}: {s['pencerede_en_cok']} olay/{pencere:g}sn, "
              f"{s['bas_sn']:.2f}-{s['bit_sn']:.2f}s")
    return sonuc


# ---------------------------------------------------------------- e) ses
def _ses_suresi(d):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                        "default=nw=1:nk=1", str(d)], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def _sessizlikler(d, esik_db, en_kisa, sure):
    """silencedetect ile [bas, son] sessizlik araliklari (saniye). Yalniz olcum; dinleme degildir."""
    import re
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(d), "-map", "0:a:0", "-af",
                        f"silencedetect=noise={esik_db:.1f}dB:d={en_kisa}", "-f", "null", "-"],
                       capture_output=True)
    m = r.stderr.decode("utf-8", "replace")
    bas = [float(x) for x in re.findall(r"silence_start:\s*(-?[\d.]+)", m)]
    son = [float(x) for x in re.findall(r"silence_end:\s*(-?[\d.]+)", m)]
    araliklar = []
    for i, b0 in enumerate(bas):
        s0 = son[i] if i < len(son) else (sure if sure is not None else b0)
        araliklar.append((max(0.0, b0), s0))
    return araliklar


def _son_dilim_rms(d, dilim=0.05):
    """Dosyanin son 'dilim' saniyesinin RMS duzeyi (dBFS). Yuksekse ses kuyrugu kesik bitmis olabilir."""
    import re
    # -sseof mp3'te bos donuyor; sesi ters cevirip ilk dilimi olcmek her bicimde calisir (dosya bellege alinir).
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(d), "-map", "0:a:0", "-af",
                        f"areverse,atrim=end={dilim},astats=measure_perchannel=none:measure_overall=RMS_level",
                        "-f", "null", "-"], capture_output=True)
    m = re.findall(r"RMS level dB:\s*(-?[\d.]+|-inf)", r.stderr.decode("utf-8", "replace"))
    if not m:
        return None
    return float("-inf") if "inf" in m[-1] else float(m[-1])


def _tepe_sayisi(d):
    """Sinyal kendi tepe duzeyine kac kez degdi (astats 'Abs Peak count'). Kirpilmis kayitta onlarca ya da yuzlerce
    kez (yapay kirpik sinuste 240), yalniz tam duzeye getirilmis temiz kayitta 1-4 kez (Kenney kapi kayitlari)."""
    import re
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(d), "-map", "0:a:0", "-af",
                        "astats=measure_perchannel=none", "-f", "null", "-"], capture_output=True)
    m = re.findall(r"Abs Peak count:\s*([\d.]+)", r.stderr.decode("utf-8", "replace"))
    try:
        return int(float(m[-1]))
    except (IndexError, ValueError):
        return None


def ses(dosyalar, ham=False, hedef_alt=-16.0, hedef_ust=-14.0, tepe_sinir=-1.0):
    """Butunlesik ses yuksekligi (LUFS) ve gercek tepe (dBTP). Ajanlar sesi dinleyemez; bu yalniz olcumdur.
    Film: hedef -16...-14 LUFS, tepe <= -1 dBTP; ayrica istenmeyen sessiz delikler (-60 dB alti, >= 0.1 sn).
    --ham (tek efekt): -45 LUFS alti ya da kirpilmis = ele. 0,5 sn'den kisa ses sessizlikle 1 sn'ye tamamlanarak
    olculur (2026-12-23). Tepesi -0,1 dB ve ustu olan kayit, tepeye 10'dan az kez degmisse kirpilmis sayilmaz:
    "BAK: tam tepede" denir ve kac dB kisilacagi yazilir (esik yazarin secimi). Ek sutunlar (2026-12-07):
      bas_sessizlik = sesin basladigi ana kadar gecen sure (tepenin 40 dB altina gore). Kurguda
                      baslangic = olay karesi - bas_sessizlik.
      olay          = aralarinda >= 0.12 sn sessizlik (tepenin 30 dB alti) olan ses obegi sayisi.
                      Tek atim istenip 2+ geldiyse yeniden uret ya da kurguda kes. Ambiyansta anlamsizdir.
      kuyruk        = son 50 ms'nin RMS duzeyi. -45 dB'den yuksekse tek atimin kuyrugu kesik olabilir
                      (dongulu ambiyansta beklenen durumdur).
    Esikler Leonxlnx/earshot'in 'sfx check' denetiminden uyarlandi; yazarin sezgisel secimi, bu hatta
    gercek ElevenLabs dosyalariyla ayarlanmadi."""
    import re
    sonuc = []
    for d in dosyalar:
        # 0,4 sn'den kisa ses (tek adim, tik) LUFS ile olculemez: ebur128 tam bir 400 ms'lik blok ister, yoksa -70 verir
        # ve "cok kisik" diye yanlis elenir (2026-12-23: tepesi -0,9 dB olan 0,10 sn'lik adim elendi). Boyle dosya
        # sessizlikle 1 sn'ye tamamlanarak olculur; tepe degismez.
        kisa = bool(ham) and 0 < (_ses_suresi(d) or 0) < 0.5
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(d), "-map", "0:a:0", "-af",
                            ("apad=whole_dur=1," if kisa else "") + "ebur128=peak=true", "-f", "null", "-"], capture_output=True)
        m = r.stderr.decode("utf-8", "replace")
        ozet = m[m.rfind("Summary:"):] if "Summary:" in m else ""
        i = re.search(r"I:\s*(-?[\d.]+|-inf)\s*LUFS", ozet)
        t = re.search(r"Peak:\s*(-?[\d.]+|-inf)\s*dBFS", ozet)
        if not i or not t:
            print(f"OLCULEMEDI  {d} (ses kanali yok ya da bozuk)")
            sonuc.append((str(d), None, None, "olculemedi"))
            continue
        I = float("-inf") if "inf" in i.group(1) else float(i.group(1))
        T = float("-inf") if "inf" in t.group(1) else float(t.group(1))
        sure = _ses_suresi(d)
        ek = ""
        if ham:
            tam_tepe = None
            if I < -45:
                karar = "ELE: cok kisik"
            elif T >= -0.1:
                # Tam tepedeki kayit kirpilmis olmayabilir, yalniz tam duzeye getirilmis olabilir (2026-12-23: Kenney kapi
                # kayitlari bu yuzden eleniyordu). Tepeye 10'dan az kez degen kayit elenmez; ne kadar kisilacagi yazilir.
                tam_tepe = _tepe_sayisi(d)
                karar = "BAK: tam tepede" if (tam_tepe is not None and tam_tepe < 10) else "ELE: kirpilmis"
            else:
                karar = "ok"
            if T != float("-inf") and sure:
                bas = 0.0
                for b0, s0 in _sessizlikler(d, T - 40.0, 0.005, sure):
                    if b0 <= 0.002:
                        bas = s0
                    break
                sessiz = _sessizlikler(d, T - 30.0, 0.12, sure)
                obek, imlec = 0, 0.0
                for b0, s0 in sessiz:
                    if b0 - imlec >= 0.03:
                        obek += 1
                    imlec = max(imlec, s0)
                if sure - imlec >= 0.03:
                    obek += 1
                kuyruk = _son_dilim_rms(d)
                ek = f"  sure {sure:5.2f} sn  bas_sessizlik {bas * 1000:4.0f} ms  olay {obek}"
                if kisa:
                    ek += "  (kisa ses: 1 sn'ye tamamlanip olculdu)"
                if kuyruk is not None:
                    ek += f"  kuyruk {kuyruk:6.1f} dB" + (" (kesik?)" if kuyruk > -45.0 else "")
                if obek >= 2 and sure <= 6.0 and karar == "ok":
                    karar = "BAK: 2+ olay"
            if karar == "BAK: tam tepede":
                ek += f"  (kirpilma izi yok, tepeye {tam_tepe} kez degdi: {max(1.0, T + 1.0):.1f} dB kis)"
        else:
            karar = ("KISIK" if I < hedef_alt else "YUKSEK" if I > hedef_ust else "ok")
            if T > tepe_sinir:
                karar += " + TEPE ASIYOR"
        print(f"{karar:22s} {I:7.1f} LUFS  tepe {T:6.1f} dBTP{ek}  {d}")
        if not ham and sure:
            delikler = [(b0, s0) for b0, s0 in _sessizlikler(d, -60.0, 0.1, sure)]
            if delikler:
                print("    sessiz_delik (-60 dB alti): " + ", ".join(f"{b0:.2f}-{s0:.2f} sn" for b0, s0 in delikler[:20])
                      + (" ..." if len(delikler) > 20 else "") + "  -> kasitli degilse altina kisik yatak koy")
            else:
                print("    sessiz_delik: yok")
        sonuc.append((str(d), I, T, karar))
    return sonuc


# ---------------------------------------------------------------- giris
def main():
    _ffmpeg_yolu()
    ap = argparse.ArgumentParser(description="Goruntu ve ses denetimi")
    ap.add_argument("--cikti", help="cikti klasoru (varsayilan: <proje koku>/qc/denetim)")
    alt = ap.add_subparsers(dest="komut", required=True)
    p = alt.add_parser("klip"); p.add_argument("mp4"); p.add_argument("--fps", type=float, default=5.0)
    p = alt.add_parser("kesme"); p.add_argument("a"); p.add_argument("b")
    p.add_argument("--a-bitis", type=float); p.add_argument("--b-baslangic", type=float, default=0.0)
    p = alt.add_parser("titreme"); p.add_argument("mp4")
    p.add_argument("--carpan", type=float, default=4.0)
    p.add_argument("--esik-kuresel", type=float, default=3.0)
    p.add_argument("--esik-sivri", type=float, default=6.0, help="hucrede degisen piksel %%")
    p.add_argument("--esik-gecici", type=float, default=4.0, help="hucrede degisen piksel %%")
    p.add_argument("--piksel-esik", type=int, default=12, help="luma farki bu degerin ustu = degisti")
    p.add_argument("--izgara", default="32x18", help="hucre izgarasi GXxGY")
    p.add_argument("--pencere", type=float, default=2.0)
    p.add_argument("--tekrar", type=int, default=4)
    p.add_argument("--en-uzun", type=int, default=4, help="geri donus icin en uzun kare suresi")
    p.add_argument("--yaygin-esik", type=int, default=12, help="karede bundan cok hucre = yaygin titreme")
    p.add_argument("--tani", help="x0,x1,y0,y1 (yuzde): bu bolgenin hucre serilerini JSON'a ekle")
    p = alt.add_parser("film"); p.add_argument("mp4"); p.add_argument("--kesmeler", required=True)
    p = alt.add_parser("ses"); p.add_argument("dosyalar", nargs="+")
    p.add_argument("--ham", action="store_true", help="tek efekt/ambiyans dosyalari: -45 LUFS alti ya da kirpilmis = ele")
    a = ap.parse_args()
    global OUTDIR
    medya = getattr(a, "mp4", None) or getattr(a, "a", None)
    OUTDIR = Path(a.cikti) if a.cikti else (proje_koku(medya) / "qc" / "denetim" if medya else OUTDIR)
    if a.komut == "ses":
        ses(a.dosyalar, a.ham)
    elif a.komut == "klip":
        klip(a.mp4, a.fps)
    elif a.komut == "kesme":
        kesme(a.a, a.b, a.a_bitis, a.b_baslangic)
    elif a.komut == "titreme":
        gx, gy = (int(v) for v in a.izgara.lower().split("x"))
        tani = [float(v) for v in a.tani.split(",")] if a.tani else None
        titreme(a.mp4, a.carpan, a.esik_kuresel, a.esik_sivri, a.esik_gecici, a.piksel_esik, gx, gy,
                a.pencere, a.tekrar, tani, a.en_uzun, a.yaygin_esik)
    elif a.komut == "film":
        film(a.mp4, [float(x) for x in a.kesmeler.split(",") if x.strip()])


if __name__ == "__main__":
    main()
