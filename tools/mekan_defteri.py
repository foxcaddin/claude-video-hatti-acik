# -*- coding: utf-8 -*-
"""Yer defteri: gercek yerlerin hangi filmde, hangi gorselle gectigi. Ayni yer her filmde ayni bina olsun diye.

  python mekan_defteri.py liste
  python mekan_defteri.py bul "Buyuk Saat, Adana Gari"        gorseli, gectigi filmler, not
  python mekan_defteri.py sayfa cikti.jpg ["Buyuk Saat, ..."]  gorselleri tek sayfada gosterir (yazmazsan hepsi)
  python mekan_defteri.py ekle --ad "Kapikaya Kanyonu" --film 9a/3 --gorsel plaka.png [--foto gercek.jpg]
                               [--diger "kapikaya, kanyon"] [--not "..."] [--degistir]
      yer varsa yalniz filmi ekler; gorseli ancak --degistir ile degisir

Neden var: 2026-12-23'te ayni gunu anlatan iki filmde iki ayri Buyuk Saat, uc filmde iki ayri Adana Gari cikti.
Istemleri Claude yazmisti ve onceki filmin gorseline bakmamisti. zincir_denetim.py (senaryo) ve hikaye_defteri.py
(denetle) bu defteri kendiliginden okur ve yeni gorsel istenmeden ONCE uyarir.

Sinir: arac iki binanin benzeyip benzemedigini olcmez. "Bu yer su filmde vardi, gorseli burada" der; bakmak ve
referans vermek gorseli isteyenin isidir.
Defter: skills/sessiz-hikaye-senaryo/references/mekan_defteri.json · kucuk gorseller: references/mekanlar/
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent / "skills/sessiz-hikaye-senaryo/references"
DEFTER, RESIM = KOK / "mekan_defteri.json", KOK / "mekanlar"
_TR = str.maketrans("çğıöşüÇĞİÖŞÜâîûÂÎÛ", "cgiosuCGIOSUaiuAIU")


def sade(s):
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", str(s).translate(_TR).lower()).split())


def oku():
    return json.loads(DEFTER.read_text(encoding="utf-8")) if DEFTER.exists() else {"yerler": []}


def adlar(y):
    return [sade(a) for a in [y["ad"], *y.get("diger", [])] if sade(a)]


def bul(metin, d=None):
    """Metinde gecen defterdeki yerler. 'Buyuk Saat'in onu' -> Buyuk Saat. Kisa adlar ('gar') tam sozcuk ister."""
    d, m = d or oku(), f" {sade(metin)} "
    return [y for y in d["yerler"] if any((f" {a} " in m) if len(a) < 6 else (a in m) for a in adlar(y))]


def gorsel_yolu(y):
    """Once buyuk asil dosya, yoksa (obur bilgisayarda) depodaki kucuk kopya."""
    p = y.get("gorsel", "")
    return p if p and Path(p).exists() else str(RESIM / y.get("kucuk", "")) if y.get("kucuk") else ""


def uyari(metinler, kendi=""):
    """zincir_denetim ve hikaye_defteri icin: her bilinen yer icin tek satir, bilinmeyenler icin tek satir."""
    d, gorulen, yeni, r = oku(), set(), [], []
    for m in metinler:
        B = bul(m, d)
        if not B and sade(m) and sade(m) not in map(sade, yeni):
            yeni.append(str(m).strip())
        for y in B:
            if y["ad"] in gorulen:
                continue
            gorulen.add(y["ad"])
            F = [f for f in y.get("filmler", []) if not (sade(kendi) and sade(kendi) in sade(f))]
            if F:
                r.append(f"{y['ad']} daha once {len(F)} filmde gecti ({', '.join(F[-4:])}). Yeni gorsel istemeden once "
                         f"bunu ac ve referans ver: {gorsel_yolu(y)}" + (f" · {y['not']}" if y.get("not") else ""))
    if yeni:
        r.append(f"defterde olmayan yer: {', '.join(yeni[:5])}. Film bitince mekan_defteri.py ekle")
    return r


def kucult(p, ad):
    from PIL import Image
    RESIM.mkdir(parents=True, exist_ok=True)
    im = Image.open(p).convert("RGB")
    im.thumbnail((900, 900))
    k = sade(ad).replace(" ", "_") + ".jpg"
    im.save(RESIM / k, quality=82)
    return k


def yaz(d):
    g = DEFTER.with_suffix(".gecici")
    g.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(g, DEFTER)


def sayfa(cikti, Y):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 20)
    en, boy, w = 300, 400, 6
    z = Image.new("RGB", (w * (en + 6), -(-len(Y) // w) * (boy + 34)), "white")
    for i, y in enumerate(Y):
        x0, y0 = i % w * (en + 6), i // w * (boy + 34)
        ImageDraw.Draw(z).text((x0 + 4, y0 + 5), f"{y['ad']} ({len(y.get('filmler', []))})", font=f, fill=(0, 0, 0))
        p = RESIM / y.get("kucuk", "-")
        if p.is_file():
            im = Image.open(p)
            im.thumbnail((en, boy))
            z.paste(im, (x0, y0 + 32))
    z.save(cikti, quality=88)


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Yer defteri")
    ap.add_argument("is_", metavar="liste|bul|sayfa|ekle", choices=["liste", "bul", "sayfa", "ekle"])
    ap.add_argument("deger", nargs="*")
    for k in ("ad", "film", "gorsel", "foto", "diger", "not"):
        ap.add_argument("--" + k, default="")
    ap.add_argument("--degistir", action="store_true")
    x = ap.parse_args()
    d = oku()
    if x.is_ == "liste":
        for y in d["yerler"]:
            print(f"{y['ad']:<24} {len(y.get('filmler', [])):>2} film  {', '.join(y.get('filmler', []))}")
        return
    if x.is_ == "bul":
        B = bul(" ".join(x.deger), d)
        for y in B:
            print(f"{y['ad']}\n  filmler: {', '.join(y.get('filmler', []))}\n  gorsel : {gorsel_yolu(y)}\n  foto   : {y.get('foto') or '-'}\n  not    : {y.get('not') or '-'}")
        if not B:
            print("Defterde yok:", " ".join(x.deger))
        return
    if x.is_ == "sayfa":
        Y = bul(x.deger[1], d) if len(x.deger) > 1 else d["yerler"]
        sayfa(x.deger[0], Y)
        print(x.deger[0], len(Y), "yer")
        return
    if not (x.ad and x.film):
        sys.exit("HATA: ekle icin --ad ve --film gerekli")
    y = next((y for y in d["yerler"] if sade(x.ad) in adlar(y)), None)
    if y is None:
        if not x.gorsel:
            sys.exit("HATA: yeni yer icin --gorsel gerekli (filmde kullanilan fon)")
        y = {"ad": x.ad, "diger": [], "filmler": []}
        d["yerler"].append(y)
    if x.gorsel and (x.degistir or not y.get("gorsel")):
        if not Path(x.gorsel).is_file():
            sys.exit(f"HATA: gorsel yok: {x.gorsel}")
        y["gorsel"], y["kucuk"] = Path(x.gorsel).resolve().as_posix(), kucult(x.gorsel, y["ad"])
    elif x.gorsel:
        print(f"UYARI  {y['ad']} icin zaten bir gorsel var ({gorsel_yolu(y)}). Yan yana bak: ayni bina mi? Degistirmek icin --degistir")
    if x.film not in y["filmler"]:
        y["filmler"].append(x.film)
    for a in filter(None, (s.strip() for s in x.diger.split(","))):
        if a not in y.setdefault("diger", []):
            y["diger"].append(a)
    if x.foto:
        y["foto"] = Path(x.foto).resolve().as_posix()
    if getattr(x, "not"):
        y["not"] = getattr(x, "not")
    yaz(d)
    print("yazildi:", y["ad"], "·", len(y["filmler"]), "film")


if __name__ == "__main__":
    main()
