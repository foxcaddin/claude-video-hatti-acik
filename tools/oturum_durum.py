"""Calisan Claude oturumlarina tek bakis: kim ne yapiyor, takildi mi, ne kadar harciyor.

  python oturum_durum.py                      son 30 dk'da yazan oturumlar: son soz, son arac, hata sayisi
  python oturum_durum.py --dk 120             pencereyi genislet
  python oturum_durum.py --kullanim 60 --json veri.json
                                              son 60 dk'nin token dokumu; veri.json kullanim_grafik.py'ye verilir

Neden var: kullanici "diger terminalleri kontrol et" dediginde oturumlara soru sormak onlara token harcatir
ve islerini boler. Kayitlar zaten diskte: ~/.claude/projects/<proje>/<oturum>.jsonl. Bu arac yalniz dosyanin
sonunu okur, hicbir seyi degistirmez.

Okuma notlari:
  - "son yazma" 5 dk'yi gectiyse oturum ya bitti ya arka plan isini bekliyor ya da izin soruyor.
  - Hata sayisi son 400 satirdaki basarisiz arac cagrilaridir; tek tuk hata olagandir, art arda hata takilmadir.
  - Agirlikli token = girdi + onbellek yazma x1,25 + onbellek okuma x0,1 + cikti x5 (yayinlanan fiyat oranlari).
    Model fiyat farki (Opus/Sonnet/Haiku) katilmaz; kota yuzdesi buradan okunamaz, onu /usage gosterir.
Gerekenler: yalniz Python standart kutuphanesi.
"""
import argparse
import collections
import glob
import io
import json
import os
import sys
import time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KOK = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")
MODEL = (("fable", "Fable"), ("mythos", "Fable"), ("opus", "Opus"), ("sonnet", "Sonnet"), ("haiku", "Haiku"))


def kuyruk(yol, bayt):
    """Dosyanin son `bayt` kadarini satir listesi olarak verir (ilk yarim satir atilir)."""
    boy = os.path.getsize(yol)
    with open(yol, "rb") as f:
        f.seek(max(0, boy - bayt))
        satirlar = f.read().decode("utf-8", "replace").split("\n")
    return satirlar[1:] if boy > bayt else satirlar


def baslik(yol):
    """Oturumun adi: en son ai-title / custom-title kaydi."""
    ad = None
    for parca in (kuyruk(yol, 3_000_000), open(yol, "rb").read(400_000).decode("utf-8", "replace").split("\n")):
        for s in parca:
            if '"aiTitle"' in s or '"customTitle"' in s:
                try:
                    m = json.loads(s)
                    ad = m.get("customTitle") or m.get("aiTitle") or ad
                except ValueError:
                    pass
        if ad:
            break
    return ad or os.path.basename(yol)[:8]


def durum(yol, uzunluk):
    son_soz = son_arac = son_hata = None
    hata = arac = 0
    for s in kuyruk(yol, 2_500_000)[-400:]:
        try:
            m = json.loads(s)
        except ValueError:
            continue
        if m.get("isSidechain"):
            continue
        icerik = m.get("message", {}).get("content")
        if not isinstance(icerik, list):
            continue
        for b in icerik:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "text" and m.get("type") == "assistant" and b["text"].strip():
                son_soz = (m.get("timestamp", ""), b["text"].strip())
            elif b.get("type") == "tool_use":
                arac += 1
                g = b.get("input", {})
                son_arac = "%s: %s" % (b.get("name", ""), str(g.get("description") or g.get("file_path") or "")[:90])
            elif b.get("type") == "tool_result" and b.get("is_error"):
                hata += 1
                h = b.get("content")
                if isinstance(h, list):
                    h = " ".join(x.get("text", "") for x in h if isinstance(x, dict))
                son_hata = str(h)[:200].replace("\n", " ")
    yas = int(time.time() - os.path.getmtime(yol))
    print("== %s | son yazma %d sn once | arac %d | hata %d" % (baslik(yol), yas, arac, hata))
    if son_soz:
        saat = time.strftime("%H:%M", time.localtime(utc_saniye(son_soz[0])))
        print("   SOZ (%s): %s" % (saat, son_soz[1][:uzunluk].replace("\n", " ")))
    if son_arac:
        print("   SON ARAC: " + son_arac)
    if son_hata:
        print("   SON HATA: " + son_hata)


def utc_saniye(damga):
    try:
        import calendar
        return calendar.timegm(time.strptime(damga[:19], "%Y-%m-%dT%H:%M:%S"))
    except ValueError:
        return time.time()


def kullanim(yol, esik):
    """Esikten (UTC ISO) sonraki API cagrilarinin token toplami, modele gore. Ayni cevap bir kez sayilir."""
    boy = os.path.getsize(yol)
    bayt = 20_000_000
    while True:
        satirlar = kuyruk(yol, bayt)
        ilk = ""
        for s in satirlar[:200]:
            if '"timestamp"' in s:
                try:
                    ilk = json.loads(s).get("timestamp", "")
                except ValueError:
                    continue
                if ilk:
                    break
        if bayt >= boy or (ilk and ilk < esik):
            break
        bayt *= 2
    cevap = {}
    for s in satirlar:
        if '"usage"' not in s:
            continue
        try:
            m = json.loads(s)
        except ValueError:
            continue
        ileti = m.get("message", {})
        u = ileti.get("usage")
        if not u or m.get("timestamp", "") < esik:
            continue
        eski = cevap.get(ileti.get("id"), (None, 0, 0, 0, 0))
        cevap[ileti.get("id")] = (
            ileti.get("model") or eski[0],
            max(eski[1], u.get("input_tokens", 0)),
            max(eski[2], u.get("cache_creation_input_tokens", 0)),
            max(eski[3], u.get("cache_read_input_tokens", 0)),
            max(eski[4], u.get("output_tokens", 0)),
        )
    toplam = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
    for model, girdi, yazma, okuma, cikti in cevap.values():
        t = toplam[next((ad for iz, ad in MODEL if iz in (model or "")), "?")]
        for i, v in enumerate((girdi, yazma, okuma, cikti, 1)):
            t[i] += v
    return toplam


def agirlik(t):
    return int(t[0] + t[1] * 1.25 + t[2] * 0.1 + t[3] * 5)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--dk", type=int, default=30, help="son kac dakikada yazan oturumlar (varsayilan 30)")
    p.add_argument("--uzunluk", type=int, default=350, help="son sozun kac harfi gosterilsin")
    p.add_argument("--kullanim", type=int, metavar="DK", help="son DK dakikanin token dokumu")
    p.add_argument("--json", help="kullanim dokumunu kullanim_grafik.py bicimiyle bu dosyaya yaz")
    a = p.parse_args()

    pencere = max(a.dk, a.kullanim or 0) * 60
    ana = [y for y in glob.glob(os.path.join(KOK, "*", "*.jsonl")) if time.time() - os.path.getmtime(y) < pencere]
    ana.sort(key=os.path.getmtime, reverse=True)
    print(time.strftime("%H:%M:%S") + "  |  %d oturum son %d dk'da yazdi" % (len(ana), pencere // 60))

    if not a.kullanim:
        for y in ana:
            durum(y, a.uzunluk)
        return

    esik = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time() - a.kullanim * 60))
    satir = []
    for y in ana:
        ad = baslik(y)
        for model, t in kullanim(y, esik).items():
            satir.append((ad + " (şef)", model, t))
        alt = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
        ajanlar = [x for x in glob.glob(os.path.join(y[:-6], "subagents", "*.jsonl")) if time.time() - os.path.getmtime(x) < pencere]
        kac = collections.Counter()
        for x in ajanlar:
            for model, t in kullanim(x, esik).items():
                kac[model] += 1
                for i in range(5):
                    alt[model][i] += t[i]
        for model, t in alt.items():
            satir.append(("%s (%d ajan)" % (ad, kac[model]), model, t))
    satir.sort(key=lambda r: -agirlik(r[2]))
    tum = sum(agirlik(r[2]) for r in satir) or 1
    print("%-52s %-7s %6s %10s %12s %10s %12s %5s" % ("oturum", "model", "cagri", "cikti", "onb.okuma", "onb.yazma", "agirlikli", "pay"))
    for ad, model, t in satir:
        print("%-52s %-7s %6d %10d %12d %10d %12d %4.0f%%" % (ad[:52], model, t[4], t[3], t[2], t[1], agirlik(t), 100 * agirlik(t) / tum))
    if a.json:
        veri = {
            "baslik": "Claude kullanımı: son %d dakika (%s)" % (a.kullanim, time.strftime("%d.%m.%Y %H:%M")),
            "ajanlar": [[ad, model, agirlik(t)] for ad, model, t in satir],
            "not": "Ağırlıklı token = girdi + önbellek yazma x1,25 + önbellek okuma x0,1 + çıktı x5. Model fiyat farkı katılmadı; kota yüzdesi için /usage.",
        }
        json.dump(veri, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("yazildi:", a.json)


if __name__ == "__main__":
    main()
