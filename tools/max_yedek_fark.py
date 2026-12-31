"""Otomatik Max yedeginde, kayitli sahnede OLMAYAN is var mi? Max acilmadan iki .max dosyasinin nesne adlarini karsilastirir.
Yedek (autoback) silinmeden ya da tasinmadan once calistirilir. 2 GB dosya birkac saniye; kredi harcamaz, dosyalari yalniz okur.

Kullanim:  python max_yedek_fark.py yedek.max kayitli.max
Cikis kodu: 0 = yedekte fazladan nesne yok | 1 = VAR, silme, once sor | 2 = okunamadi
Sinir: yalniz nesne ADI farkini gorur. Yedek daha yeniyse ayni adli nesnenin yeri ya da malzemesi degismis olabilir; o zaman uyarir."""
import mmap, os, re, sys, time
AD = re.compile(rb"\x62\x09(.)(.)\x00\x00((?:[\x20-\xff][\x00-\x05]){1,120})", re.S)   # dugum adi parcasi 0x0962


def adlar(yol):
    n = {}
    with open(yol, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        for b in AD.finditer(m):
            u = b.group(1)[0] + 256 * b.group(2)[0] - 6
            if 2 <= u <= len(b.group(3)) and u % 2 == 0:
                a = b.group(3)[:u].decode("utf-16le", "replace"); n[a] = n.get(a, 0) + 1
    return n


def main():
    if len(sys.argv) != 3: sys.exit(__doc__)
    y, k = sys.argv[1:3]; Y, K = adlar(y), adlar(k)
    if not Y or not K: print("OKUNAMADI: nesne adi bulunamadi (sahne sikistirilmis olabilir), yedegi silme"); return 2
    fazla = sorted(a for a in Y if Y[a] > K.get(a, 0)); eksik = sorted(a for a in K if K[a] > Y.get(a, 0))
    s = lambda p: time.strftime("%Y-%m-%d %H:%M", time.localtime(os.path.getmtime(p)))
    print(f"yedek   {s(y)}  {sum(Y.values())} nesne\nkayitli {s(k)}  {sum(K.values())} nesne")
    print(f"yalniz yedekte {len(fazla)}: {fazla[:30]}\nyalniz kayitli sahnede {len(eksik)}: {eksik[:30]}")
    if os.path.getmtime(y) > os.path.getmtime(k): print("UYARI: yedek kayitli sahneden yeni; ayni adli nesnelerde de kaydedilmemis degisiklik olabilir")
    print("KALDI: yedekte kaydedilmemis is var, silme, once sor" if fazla else "GECTI: yedekte fazladan nesne yok"); return 1 if fazla else 0


if __name__ == "__main__": sys.exit(main())
