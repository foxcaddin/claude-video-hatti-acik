# -*- coding: utf-8 -*-
"""Hikaye defteri: yapilan butun hikayeler ve yeni fikrin tekrar olup olmadiginin denetimi.

  python hikaye_defteri.py liste [--cift Ugi]
  python hikaye_defteri.py bos                      az kullanilan sorun / cozum / final turleri (yeni fikir icin)
  python hikaye_defteri.py denetle --ad "..." --cift "Ugi & Handi" --sorun usume --cozum bedenini-verme
                                   --yon kucuk-buyuge --nesne "sunger, isik" --final yan-yana-uyku [--surpriz "..."]
                                   --oz "filmin tek cumlelik ozu" --mekan "Buyuk Saat, Adana Gari, Varda Koprusu"
                                   --acilis "kopek yatiyor, kedi simit caliyor"     ilk karede kim ne yapiyor
  python hikaye_defteri.py ekle    (ayni secenekler + --kimlik 8a/1 --film film.mp4 [--soru "Kabuk nereye gitti?"])
                                   film onaylaninca deftere yazar, ilk karesini arsive koyar
  python hikaye_defteri.py acilislar --cift Sarman --cikti x.jpg          dizinin ilk kareleri yan yana (telefonda akis)

Etiketi ada ya da kareye bakarak degil, 02_senaryo.md'deki oz cumlesinden cikar ve o cumleyi --oz ile yaz.
(2026-12-22: "Bir Gaga Su" filmi okunmadan etiketlendi, kullaniciya yanlis tekrar sayisi soylendi.)

Neden var: 6 filmde ayni 'degnegini yakip dostunu isitan yasli hayvan' hikayesi, 3 filmde ayni 'yetisemedigi
yeri kucuk dostu getirir' hikayesi yapilmis; 7a serisinin 7 filminden 5'i yan yana uyuyarak bitiyor. YouTube
'ayni durum, ayni sonuc' tekrarini kanal duzeyinde para kazanmaya engel sayiyor (yardim sayfasi 1311392).

Acilis (2026-12-23): Sarman & Karabas'in 9 filminden 8'i yatan kopekle aciliyordu, ilk ucunun ilk karesi neredeyse ayni
resimdi; arka arkaya yayinlaninca ayni video saniliyor. Yazili eylem 'denetle'de, resim izleyici_denetim.py'de denetlenir.

Cikis kodu: KALDI = 1. Defter: skills/sessiz-hikaye-senaryo/references/hikaye_defteri.json
"""
import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEFTER = Path(__file__).resolve().parent.parent / "skills/sessiz-hikaye-senaryo/references/hikaye_defteri.json"
ILK = DEFTER.parent / "ilk_kareler"                       # 432x768 ilk kareler; iki bilgisayar arasinda esitlenir
ALAN = ("kimlik", "ad", "cift", "sorun", "cozum", "yon", "nesne", "final", "surpriz", "oz", "mekan", "acilis", "soru")
HAL = {s: g for g, S in {"yatiyor": "yatiyor uyuyor uzaniyor dinleniyor", "duruyor": "duruyor oturuyor bekliyor bakiyor izliyor",
                         "gidiyor": "gidiyor geliyor yuruyor kosuyor kaciyor geciyor yaklasiyor"}.items() for s in S.split()}
AYNI_CIZIM = 165                                         # ortak nokta (27 filmin 351 cifti): ayni resimle acilanlar 180-531, oburleri en cok 85; ayni bankta baska kadraj 149 (7a/3 ile 8a/3, 2026-12-24)
PUAN = {"sorun": 3, "cozum": 3, "nesne": 2, "yon": 1, "final": 1}
AYNI, BENZER, SON = 8, 6, 5


def sade(s):
    s = s.replace("I", "ı").replace("İ", "i").lower()
    return s.translate(str.maketrans("çğıöşüâîû", "cgiosuaiu"))


def kok(s):
    """'kırmızı elma, baston' -> {'elma', 'basto'}: nesne adinin son sozcugunun ilk 5 harfi."""
    return {sade(x).split()[-1][:5] for x in re.split(r"[,;/]", s or "") if x.strip()}


def oku():
    return json.loads(DEFTER.read_text(encoding="utf-8"))


def benzerlik(a, b):
    p, neden = 0, []
    for k in ("sorun", "cozum", "yon", "final"):
        if a.get(k) and a[k] == b.get(k):
            p += PUAN[k]
            neden.append(f"{k}={a[k]}")
    o = kok(a.get("nesne")) & kok(b.get("nesne"))
    if o:
        p += PUAN["nesne"]
        neden.append("nesne ortak: " + ", ".join(sorted(o)))
    return p, neden


def mekan(H, y):
    """Kullanici 2026-12-22: "film guzel ancak hep ayni yerde geciyor" (Sarman & Karabas'in 6 bolumu ayni rihtimda)."""
    M = kok(y.get("mekan"))
    if not M:
        return [("UYARI", "--mekan yazilmamis: filmin gectigi yerleri virgulle yaz (dizi hep ayni yerde gecmesin)")]
    es = [h for h in H if sade(h["cift"]) == sade(y["cift"]) and h.get("mekan") and h["kimlik"] != y.get("kimlik")][-2:]
    ortak = [h for h in es if M <= kok(h["mekan"])]
    if len(ortak) == 2:
        return [("KALDI", f"bu ikilinin son 2 filmi de ayni yerde gecti ({es[-1]['mekan']}); en az bir yeni yer ekle")]
    return [("UYARI", f"onceki filmle ({es[-1]['ad']}) ayni yer: {es[-1]['mekan']}")] if ortak and ortak[-1] is es[-1] else []


def acilis_oku(s, ad=None):
    """'Karabas yatiyor, kedi simit tasiyor' -> {('kopek','yatiyor'), ('kedi','tasiyor')}: ilk sozcuk kim, son sozcuk ne yapiyor."""
    r = set()
    for x in re.split(r"[,;]", s or ""):
        w = sade(x).split()
        if len(w) > 1:
            r.add((sade((ad or {}).get(w[0], w[0]))[:5], HAL.get(w[-1], w[-1])))
    return r


def acilis(d, y):
    """Ayni kahraman ayni isi yaparak ust uste acmasin; ilk karede bir olay olsun."""
    ad, H = {sade(k): v for k, v in d.get("kahramanlar", {}).items()}, d["hikayeler"]
    A = acilis_oku(y.get("acilis"), ad)
    if not A:
        return [("KALDI", '--acilis yazilmamis: ilk karede kim ne yapiyor? Tur adiyla yaz: --acilis "kopek yatiyor, kedi simit caliyor"')]
    H = H[:next((i for i, h in enumerate(H) if h["kimlik"] == y.get("kimlik")), len(H))]
    es, r = [h for h in H if sade(h["cift"]) == sade(y["cift"]) and h.get("acilis")], []
    for kim, ne in sorted(A):
        ayni = [h for h in es if (kim, ne) in acilis_oku(h["acilis"], ad)]
        if (len(es) > 1 and es[-1] in ayni and es[-2] in ayni) or (len(ayni) > 2 and len(ayni) * 2 >= len(es)):
            r.append(("KALDI", f"'{kim} {ne}' ile acilis bu ikilinin {len(es)} filminin {len(ayni)} tanesinde var "
                               f"({', '.join(h['kimlik'] for h in ayni[-5:])}); ilk kareyi baska bir isle ve kadrajla baslat"))
        elif es and es[-1] in ayni:
            r.append(("UYARI", f"onceki film ({es[-1]['ad']}) de '{kim} {ne}' ile aciliyor"))
    if all(ne in ("yatiyor", "duruyor") for _, ne in A):
        r.append(("UYARI", "ilk karede olay yok: herkes yatiyor ya da duruyor. Bir sey dusuyor, calinir, kaciyor olsun"))
    return r


def kare_yolu(kimlik):
    return ILK / (re.sub(r"[^A-Za-z0-9]+", "_", kimlik).strip("_") + ".jpg")


def ilk_kare(film, cikti):
    Path(cikti).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(film), "-frames:v", "1", "-vf",
                    "scale=432:768:force_original_aspect_ratio=increase,crop=432:768", "-q:v", "4", str(cikti)], check=True)


def ayni_cizim(film):
    """Filmin ilk karesi, defterde kendinden ONCEKI filmlerin ilk kareleriyle ayni resim mi? [(ortak nokta, hikaye)] doner.
    SIFT + benzerlik donusumu: ayni fon ya da ayni kukla olcek ve yer degistirse de bulunur; ayni konunun yeni cizimi bulunmaz."""
    import tempfile
    import cv2
    import numpy as np
    H, iz = oku()["hikayeler"], " ".join(re.sub(r"[^a-z0-9]+", " ", sade(x)) for x in Path(film).resolve().parts[-3:])
    H = [h for h in H[:next((i for i, h in enumerate(H) if f" {sade(re.sub(chr(39), '', h['ad']))} " in f" {iz} "), len(H))] if kare_yolu(h["kimlik"]).is_file()]
    with tempfile.TemporaryDirectory() as t:
        ilk_kare(film, Path(t) / "k.jpg")
        yeni = cv2.imdecode(np.fromfile(str(Path(t) / "k.jpg"), np.uint8), 0)

    def nokta(g):
        return cv2.SIFT_create(2500).detectAndCompute(cv2.resize(g, None, fx=1.5, fy=1.5), None)
    kb, db = nokta(yeni)

    def esle(h):
        ka, da = nokta(cv2.imdecode(np.fromfile(str(kare_yolu(h["kimlik"])), np.uint8), 0))
        if da is None or db is None or len(da) < 6 or len(db) < 6:
            return 0, h
        g = [m[0] for m in cv2.BFMatcher().knnMatch(db, da, k=2) if len(m) == 2 and m[0].distance < .75 * m[1].distance]
        if len(g) < 6:
            return 0, h
        M, i = cv2.estimateAffinePartial2D(np.float32([kb[m.queryIdx].pt for m in g]), np.float32([ka[m.trainIdx].pt for m in g]), ransacReprojThreshold=5)
        return (0 if M is None else int(i.sum())), h
    with ThreadPoolExecutor(6) as ex:
        return sorted(ex.map(esle, H), key=lambda x: -x[0])


def acilis_sayfasi(H, cikti):
    from PIL import Image, ImageDraw, ImageFont
    H = [h for h in H if kare_yolu(h["kimlik"]).is_file()]
    if not H:
        sys.exit("HATA: bu ikilinin arsivde ilk karesi yok")
    f, w = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 17), min(8, len(H))
    z = Image.new("RGB", (w * 222, -(-len(H) // w) * 420), "white")
    for i, h in enumerate(H):
        x, y = i % w * 222, i // w * 420
        z.paste(Image.open(kare_yolu(h["kimlik"])).resize((216, 384)), (x, y + 30))
        ImageDraw.Draw(z).text((x + 2, y + 5), f"{h['kimlik']} {h['ad']}"[:25], font=f, fill=(0, 0, 0))
    z.save(cikti, quality=88)
    print(cikti, len(H), "film")


def yer_uyarisi(y):
    try:
        import mekan_defteri
        return [("UYARI", "yer: " + m) for m in mekan_defteri.uyari(re.split(r"[,;]", y.get("mekan") or ""), y.get("ad", ""))]
    except Exception as e:                               # yer defteri yoksa hikaye denetimi yine calisir
        return [("UYARI", f"yer defteri okunamadi ({type(e).__name__}: {e})")]


def denetle(d, y):
    H = d["hikayeler"]
    r = mekan(H, y) + acilis(d, y) + yer_uyarisi(y)
    for k in ("sorun", "cozum", "yon", "final"):
        if y[k] not in d["etiketler"][k]:
            sys.exit(f"HATA: {k}='{y[k]}' defterde yok. Var olanlar: {', '.join(d['etiketler'][k])}\n(gercekten yeniyse --yeni-etiket ekle)")
    s = sorted(((*benzerlik(y, h), h) for h in H), key=lambda x: -x[0])
    for p, n, h in s[:6]:
        if p >= AYNI:
            r.append(("KALDI", f"{h['kimlik']} \"{h['ad']}\" ile ayni hikaye ({p}/10): {'; '.join(n)}"))
        elif p >= BENZER:
            r.append(("UYARI", f"{h['kimlik']} \"{h['ad']}\" ile benzer ({p}/10): {'; '.join(n)}"))
    son = H[-SON:]
    f = sum(h["final"] == y["final"] for h in son)
    if f >= 2:
        r.append(("KALDI", f"son {SON} filmin {f} tanesi de '{y['final']}' ile bitiyor; baska bir final sec"))
    # 2026-12-23: 73 hikayenin 24'u yan yana bakarak, 10'u yan yana uyuyarak bitti; son 5 filme bakan kural bunu gormedi.
    c = Counter(h["final"] for h in H)
    if c[y["final"]] >= 9:
        az = ", ".join(t for t, _ in sorted(((t, c[t]) for t in d["etiketler"]["final"]), key=lambda z: z[1])[:4])
        r.append(("UYARI", f"defterde {c[y['final']]} film '{y['final']}' ile bitiyor; az kullanilanlar: {az}"))
    if sum(h["cozum"] == y["cozum"] for h in son) >= 2:
        r.append(("UYARI", f"son {SON} filmde '{y['cozum']}' cozumu en az 2 kez kullanildi"))
    if sum(h["sorun"] == y["sorun"] for h in son) >= 2:
        r.append(("UYARI", f"son {SON} filmde '{y['sorun']}' sorunu en az 2 kez kullanildi"))
    if not y.get("oz"):
        r.append(("UYARI", "--oz yazilmamis: etiketleri filmin kendi ozet cumlesinden cikar, sonra o cumleyi ekle"))
    if not y.get("surpriz"):
        r.append(("UYARI", "surpriz yazilmamis: seyircinin beklemedigi donus nedir? (--surpriz)"))
    return r


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Hikaye defteri ve tekrar denetimi")
    ap.add_argument("is_", metavar="liste|bos|denetle|ekle|acilislar", choices=["liste", "bos", "denetle", "ekle", "acilislar"])
    for k in ALAN + ("film", "cikti"):
        ap.add_argument("--" + k, default="")
    ap.add_argument("--yeni-etiket", action="store_true")
    x = ap.parse_args()
    d = oku()
    H, E = d["hikayeler"], d["etiketler"]
    if x.is_ == "liste":
        for h in H:
            if sade(x.cift) in sade(h["cift"]):
                print(f"{h['kimlik']:<10} {h['ad'][:24]:<24} {h['cift'][:18]:<18} {h['sorun']:<14} {h['cozum']:<16} {h['yon']:<13} {h['final']:<16} {h['nesne'][:34]}{'  *surpriz' if h.get('surpriz') else ''}")
        return
    if x.is_ == "bos":
        for k in ("sorun", "cozum", "final"):
            c = Counter(h[k] for h in H)
            print(f"\n{k.upper()} (az kullanilandan coga):")
            for t, a in sorted(E[k].items(), key=lambda z: c[z[0]]):
                print(f"  {c[t]:>2} kez  {t:<16} {a}")
        print("\nYON secenekleri:", " · ".join(f"{t} ({a})" for t, a in E["yon"].items()))
        print("\nSon", SON, "filmin finali:", ", ".join(h["final"] for h in H[-SON:]))
        return
    if x.is_ == "acilislar":
        return acilis_sayfasi([h for h in H if sade(x.cift) in sade(h["cift"])], x.cikti or "acilislar.jpg")
    y = {k: getattr(x, k).strip() for k in ALAN}
    if x.yeni_etiket:
        for k in ("sorun", "cozum", "yon", "final"):
            E[k].setdefault(y[k], "")
    if x.is_ == "denetle":
        r = denetle(d, y)
        for a, b in r:
            print(f"{a}  {b}")
        yakin = sorted((h for h in H if h.get("oz") and h["kimlik"] != y["kimlik"]), key=lambda h: -benzerlik(y, h)[0])[:3]
        print("En yakin uc film (etiket tutmasa da ozu ayni mi, oku):")
        for h in yakin:
            print(f"  {h['kimlik']} {h['ad']}: {h['oz'][:200]}")
        s = [h for h in H if sade(h["cift"]) == sade(y["cift"]) and h.get("soru") and h["kimlik"] != y["kimlik"]][-1:]
        for h in s:
            print(f"Bu ikilinin son filmi ({h['ad']}) su soruyla bitti: {h['soru']} Yeni film onu yanitliyor ya da izini suruyor mu?")
        k = any(a == "KALDI" for a, _ in r)
        print("SONUC:", "KALDI - hikayeyi degistir" if k else "GECTI")
        sys.exit(1 if k else 0)
    if not (y["kimlik"] and y["ad"]):
        sys.exit("HATA: ekle icin --kimlik ve --ad gerekli")
    for k in ("sorun", "cozum", "yon", "final"):
        if y[k] not in E[k]:
            sys.exit(f"HATA: {k}='{y[k]}' defterde yok (--yeni-etiket ile eklenebilir)")
    yer = next((i for i, h in enumerate(H) if h["kimlik"] == y["kimlik"]), None)
    if yer is None:
        H.append(y)
    else:                                                # guncellemede sira ve eski oz korunur
        for k in ("oz", "mekan", "acilis", "soru"):
            y[k] = y[k] or H[yer].get(k, "")
        H[yer] = y
    if x.film:
        ilk_kare(x.film, kare_yolu(y["kimlik"]))
    if not kare_yolu(y["kimlik"]).is_file():
        print("UYARI  --film verilmedi: ilk kare arsive girmedi, sonraki filmin acilisi bununla karsilastirilamaz")
    if not y["acilis"]:
        print("UYARI  --acilis bos: sonraki filmin acilisi bununla karsilastirilamaz")
    if not y["oz"]:
        print("UYARI  --oz bos: etiketler filmin kendi ozet cumlesinden mi cikti?")
    gecici = DEFTER.with_suffix(".gecici")               # ayni anda okuyan oturum yarim dosya gormesin
    gecici.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(gecici, DEFTER)
    print("eklendi:", y["kimlik"], y["ad"], "· toplam", len(d["hikayeler"]))


if __name__ == "__main__":
    main()
