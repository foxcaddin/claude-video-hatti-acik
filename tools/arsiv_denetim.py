"""Zip/rar/7z arşivinin içindekiler diskte BİREBİR açılmış duruyor mu? Yalnız okur, hiçbir şey silmez.

Kullanım:  python arsiv_denetim.py <klasör ya da arşiv> [...]
Ad ve boyut yetmez: 2026-12-23'te ad+boyutla "açılmış" görünen 384 arşivden 3'ünün içeriği tutmadı. Burada CRC32'ye bakılır.
Arşivi silerken açılmış klasörü de aynı işte silme; ikisi birden giderse içerik kaybolur.
"""
import os, re, subprocess, sys, zipfile, zlib

Z7 = r"C:\Program Files\7-Zip\7z.exe"
UZANTI = (".zip", ".rar", ".7z")
_crc, _dizin = {}, {}
u = lambda p: "\\\\?\\" + os.path.abspath(p)


def liste(p):
    if p.lower().endswith(".zip"):
        r = []
        with zipfile.ZipFile(u(p)) as z:
            for i in z.infolist():
                if i.is_dir():
                    continue
                n = i.filename
                if not i.flag_bits & 0x800:
                    try:
                        n = n.encode("cp437").decode("cp857")
                    except UnicodeError:
                        pass
                r.append((n, i.file_size, f"{i.CRC:08X}"))
        return r
    c = subprocess.run([Z7, "l", "-slt", "-sccUTF-8", "-pX", p], capture_output=True)
    if c.returncode:
        raise RuntimeError(f"7z kodu {c.returncode}")
    r = []
    for b in c.stdout.decode("utf-8", "replace").replace("\r", "").partition("\n----------\n")[2].split("\n\n"):
        d = dict(l.split(" = ", 1) for l in b.splitlines() if " = " in l)
        if "Path" not in d or d.get("Folder") == "+" or d.get("Attributes", "").startswith("D"):
            continue
        s, k = int(d.get("Size") or 0), d.get("CRC", "").strip()
        if s and not k:
            raise RuntimeError("arşivde CRC yok")
        r.append((d["Path"], s, k or "00000000"))
    return r


def dizin(kok):
    if kok not in _dizin:
        x = _dizin[kok] = {}
        for d, _, fs in os.walk(kok):
            for f in fs:
                q = os.path.join(d, f)
                try:
                    x.setdefault((f.lower(), os.path.getsize(u(q))), []).append(q)
                except OSError:
                    pass
    return _dizin[kok]


def crc(p):
    if p not in _crc:
        c = 0
        with open(u(p), "rb") as f:
            while b := f.read(8 << 20):
                c = zlib.crc32(b, c)
        _crc[p] = f"{c:08X}"
    return _crc[p]


def denetle(a):
    x, kotu = dizin(os.path.dirname(os.path.abspath(a))), []
    L = liste(a)
    for n, s, k in L:
        ad = x.get((re.split(r"[\\/]", n)[-1].lower(), s), [])
        if not ad:
            kotu.append("diskte yok: " + n)
        elif not any(crc(q) == k for q in ad):
            kotu.append("içerik farklı: " + n)
    return L, kotu


def main():
    ar = []
    for p in sys.argv[1:]:
        ar += [os.path.join(d, f) for d, _, fs in os.walk(p) for f in fs if f.lower().endswith(UZANTI)] if os.path.isdir(p) else [p]
    for a in sorted(ar):
        try:
            L, kotu = denetle(a)
            print(("BİREBİR " if L and not kotu else "KALSIN  ") + f"{os.path.getsize(u(a)) / 2**30:6.2f} GB  {a}")
            for k in (kotu or ([] if L else ["arşiv boş görünüyor"]))[:5]:
                print("            " + k)
        except Exception as h:
            print(f"BAKILAMADI        {a}  ({h})")


if __name__ == "__main__":
    main()
