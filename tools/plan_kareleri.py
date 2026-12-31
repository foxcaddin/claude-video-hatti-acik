# -*- coding: utf-8 -*-
"""plan_kareleri.py: bitmis filmin HER planindan buyuk kareler, gozle denetim sayfasi (0 kredi, 20 sn'lik film birkac saniye).

Kullanim:
  python ~/.claude/tools/plan_kareleri.py film.mp4 qc/planlar [--timeline timeline.json] [--adim 0.25] [--en 300] [--satir 3]
  --ozet : her planin yalniz ILK ve SON karesi, sirayla (film basina 1-2 sayfa). Kesmede beliren, kaybolan, yer degistiren esya ve
           degisen karakter burada secilir: once bunu cikar, sonra supheli ya da kodla yapilmis planlara tam sayfayla bak.
  Film klasorunde adi tutan timeline.json varsa kendisi bulur; yoksa kesmeleri goruntuden bulur.

Neden var: 8a v2 butun olcum kapilarindan GECTI, ama govdesiz sincap, haliya gomulu papatya ve ayaklarindan kopan baykus
teslimden sonra bulundu. Kucuk kontak sayfasinda secilmiyorlardi; denetim ajani baykus icin "temiz" yazmisti (2026-12-23).
Bu arac hata BULMAZ, bakilacak kareyi hazirlar. Her planda bes soru:
  1 Govde tam mi, ayak yere ya da direge basiyor mu (en cok kalktigi karede de)?   2 Onceki plandaki karakterin aynisi mi?
  3 Esya onceki plandaki yerinde mi, sayisi ayni mi, tutan var mi?                 4 Kilit hareket ekranda mi (alir, koyar, koparir, duser)?
  5 Mekan ters donmus mu, iz ya da golge olaydan once mi duruyor?
"""
import argparse, json, math, pathlib, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

def olcu(f):
    o = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", str(f)],
                                  capture_output=True, text=True, check=True).stdout)["streams"][0]
    a, b = o["r_frame_rate"].split("/"); return int(o["width"]), int(o["height"]), float(a) / float(b)

def kareler(f, en, boy):
    ham = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"scale={en}:{boy}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(ham, np.uint8).reshape(-1, boy, en, 3)

def timeline_planlari(yol, fps, son):
    o = json.load(open(yol, encoding="utf-8")); t, r = 0.0, []
    for c in o["video"]:
        g = c.get("gecis", 0) if r else 0; bas = t - g / 2                       # capraz gecis onceki planin ustune biner: sinir gecisin ortasi
        if g: r[-1] = (r[-1][0], r[-1][1], round(bas * fps))
        t += c["duration"] - g; a, b = round(bas * fps), min(round(t * fps), son)
        if b > a: r.append((c.get("cekim", f"P{len(r) + 1}"), a, b))
    if abs((t + o.get("son_tutus", 0)) * fps - son) > 3:                          # kurgu dosyasi bu filmin degilse sinirlar kayar
        print(f"UYARI: timeline {t + o.get('son_tutus', 0):.2f} sn, film {son / fps:.2f} sn; kesmeler goruntuden bulunuyor."); return None
    if r and r[-1][2] < son: r[-1] = (r[-1][0], r[-1][1], son)                 # sondaki tutus son plana sayilir
    return r

def goruntu_planlari(K, esik=26):
    k = K[:, ::8, ::8].astype(np.int16); fark = np.abs(np.diff(k, axis=0)).mean(axis=(1, 2, 3)); kes = [0]
    for i, d in enumerate(fark):
        komsu = max(fark[max(0, i - 3):i].max(initial=0), fark[i + 1:i + 4].max(initial=0))
        if d > esik and d > 2.2 * komsu and i + 1 - kes[-1] >= 4: kes.append(i + 1)
    kes.append(len(K)); return [(f"P{n + 1}", a, b) for n, (a, b) in enumerate(zip(kes, kes[1:]))]

def main():
    p = argparse.ArgumentParser(); p.add_argument("film"); p.add_argument("cikti"); p.add_argument("--timeline"); p.add_argument("--adim", type=float, default=.25)
    p.add_argument("--en", type=int, default=300); p.add_argument("--satir", type=int, default=3); p.add_argument("--adet", type=int, default=6)
    p.add_argument("--ozet", action="store_true"); a = p.parse_args()
    film, cikti = pathlib.Path(a.film), pathlib.Path(a.cikti); cikti.mkdir(parents=True, exist_ok=True)
    W, H, fps = olcu(film); boy = round(a.en * H / W / 2) * 2; K = kareler(film, a.en, boy); yol = a.timeline
    if not yol:
        aday = film.parent / "timeline.json"
        if aday.exists() and json.load(open(aday, encoding="utf-8")).get("name") == film.stem: yol = aday
    planlar = timeline_planlari(yol, fps, len(K)) if yol else None
    if planlar is None: yol, planlar = None, goruntu_planlari(K)
    yazi = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 19); satirlar = []; listeler = []
    for ad, s, e in planlar:
        n = max(a.adet, math.ceil((e - s) / fps / a.adim)); idx = sorted(set(int(round(x)) for x in np.linspace(s, e - 1, n)))
        if a.ozet: listeler = [(listeler[0] if listeler else []) + [(ad, s), (ad, e - 1)]]          # butun film tek liste
        else: listeler.append([(ad, q) for q in idx])
    for l in listeler:
        for i in range(0, len(l), a.adet):
            im = Image.new("RGB", (a.adet * (a.en + 4), boy + 4), "#202020"); c = ImageDraw.Draw(im)
            for j, (ad, q) in enumerate(l[i:i + a.adet]):
                im.paste(Image.fromarray(K[q]), (j * (a.en + 4) + 2, 2)); et = f"{ad}  {q / fps:.2f}"; g = c.textlength(et, font=yazi)
                c.rectangle((j * (a.en + 4) + 2, 2, j * (a.en + 4) + 12 + g, 27), fill="black"); c.text((j * (a.en + 4) + 7, 4), et, fill="yellow", font=yazi)
            satirlar.append(im)
    ek = "ozet" if a.ozet else "plan"
    for eski in cikti.glob(f"{film.stem}_{ek}*.jpg"): eski.unlink()
    for s in range(0, len(satirlar), a.satir):
        g = satirlar[s:s + a.satir]; sayfa = Image.new("RGB", (g[0].width, sum(x.height for x in g)), "#202020"); y = 0
        for x in g: sayfa.paste(x, (0, y)); y += x.height
        sayfa.save(cikti / f"{film.stem}_{ek}{s // a.satir + 1:02d}.jpg", quality=88)
    print(f"{film.name}: {len(planlar)} plan ({'timeline' if yol else 'goruntuden'}), {len(satirlar)} satir, {math.ceil(len(satirlar) / a.satir)} sayfa -> {cikti}")
    print("Her sayfaya GOZLE bak: govde-ayak, ayni karakter, esyanin yeri ve sayisi, kilit hareket, ters mekan ya da erken iz.")

if __name__ == "__main__":
    main()
