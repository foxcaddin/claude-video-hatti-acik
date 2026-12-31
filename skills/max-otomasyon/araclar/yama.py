# Exact text patches: every old text must occur exactly once (or the stated number of times), otherwise NOTHING is written.
#   python -I yama.py <file or folder> <patch.txt> [--dene] [--yedek <folder>] [--kod cp1254]
#   --dene: only check.  --yedek: copy the originals to <folder>\001, 002, ... first.  Keeps BOM and line ends of the target.
# Patch file (UTF-8), any number of blocks; "@@@@ name" switches the file (relative to the folder given):
#   @@@@ 02_salon.ms
#   <<<<            or "<<<< 3" when the text must occur 3 times (all are replaced)
#   old text, any number of lines
#   ====
#   new text (may be empty)
#   >>>>
# Exit code 0 = written (or check passed), 1 = nothing written.
import os
import shutil
import sys


def bloklar(metin):
    dosya, durum, eski, yeni, adet, sonuc = None, 0, [], [], 1, []
    for no, s in enumerate(metin.replace("\r\n", "\n").split("\n"), 1):
        if durum == 0:
            if s.startswith("@@@@ "):
                dosya = s[5:].strip()
            elif s.startswith("<<<<"):
                adet, durum, eski, yeni, bas = int(s[4:].strip() or 1), 1, [], [], no
            elif s.strip():
                raise SystemExit("yama satir %d: blok disinda metin: %s" % (no, s[:80]))
        elif durum == 1:
            if s == "====":
                durum = 2
            else:
                eski.append(s)
        elif s == ">>>>":
            sonuc.append((dosya, bas, adet, "\n".join(eski), "\n".join(yeni)))
            durum = 0
        else:
            yeni.append(s)
    if durum:
        raise SystemExit("yama: satir %d'de baslayan blok kapanmamis" % bas)
    return sonuc


def main(a):
    dene = "--dene" in a
    kod, yedek = "utf-8", None
    if "--kod" in a:
        kod = a[a.index("--kod") + 1]
        del a[a.index("--kod"):a.index("--kod") + 2]
    if "--yedek" in a:
        yedek = a[a.index("--yedek") + 1]
        del a[a.index("--yedek"):a.index("--yedek") + 2]
    a = [x for x in a if x != "--dene"]
    if len(a) != 2:
        raise SystemExit("kullanim: yama.py <dosya ya da klasor> <yama.txt> [--dene] [--yedek klasor] [--kod cp1254]")
    kok, metinler, hata = a[0], {}, 0
    liste = bloklar(open(a[1], encoding="utf-8-sig").read())
    if not liste:
        raise SystemExit("yama dosyasinda blok yok")
    for no, (ad, satir, adet, eski, yeni) in enumerate(liste, 1):
        yol = os.path.join(kok, ad) if ad else kok
        if yol not in metinler:
            if not os.path.isfile(yol):
                print("BLOK %d: dosya yok: %s" % (no, yol))
                hata = 1
                continue
            ham = open(yol, "rb").read()
            bom = ham.startswith(b"\xef\xbb\xbf")
            try:
                t = ham[3 if bom else 0:].decode(kod)
            except UnicodeDecodeError:
                raise SystemExit("%s %s degil; --kod ile kod sayfasini verin" % (yol, kod))
            metinler[yol] = [t.replace("\r\n", "\n"), bom, t.count("\r\n") * 2 > t.count("\n")]
        t = metinler[yol][0]
        n = t.count(eski) if eski else 0
        if n != adet:
            print("BLOK %d (yama satir %d): %d kez bulundu, beklenen %d: %s" % (no, satir, n, adet, eski[:110].replace("\n", " / ")))
            hata = 1
        elif eski in yeni and yeni in t:
            print("BLOK %d (yama satir %d): yeni metin dosyada zaten var, ikinci kez uygulanmaz: %s" % (no, satir, yeni[:110].replace("\n", " / ")))
            hata = 1
        else:
            print("blok %d: %s satir %d" % (no, os.path.basename(yol), t[:t.index(eski)].count("\n") + 1))
            metinler[yol][0] = t.replace(eski, yeni)
    if hata:
        print("UYGULANMADI, hicbir dosya degismedi")
        return 1
    if dene:
        print("deneme tamam: %d blok, %d dosya (yazilmadi)" % (len(liste), len(metinler)))
        return 0
    if yedek:
        no = 1
        while os.path.exists(os.path.join(yedek, "%03d" % no)):
            no += 1
        hedef = os.path.join(yedek, "%03d" % no)
        os.makedirs(hedef)
        for yol in metinler:
            shutil.copy2(yol, os.path.join(hedef, os.path.basename(yol)))
        print("yedek: " + hedef)
    for yol, (t, bom, crlf) in metinler.items():
        with open(yol, "wb") as f:
            f.write((b"\xef\xbb\xbf" if bom else b"") + (t.replace("\n", "\r\n") if crlf else t).encode(kod))
    print("tamam: %d blok, %d dosya yazildi" % (len(liste), len(metinler)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
