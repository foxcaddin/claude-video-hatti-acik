# -*- coding: utf-8 -*-
"""yuva.py - ayni anda en cok n is: bilgisayar bogulmasin. Is cokerse yer kendiliginden bosalir (isletim sistemi kilidi).
   with yuva.Yuva('ekran_karti', 1): ...    with yuva.Yuva('cizim', 4): ..."""
import msvcrt, os, sys, tempfile, time
class Yuva:
    def __init__(s, ad, n=1, bekle=3600): s.ad, s.n, s.bekle, s.f = ad, n, bekle, None
    def __enter__(s):
        t = time.time(); soyle = False
        while True:
            for i in range(s.n):
                f = open(os.path.join(tempfile.gettempdir(), f'yuva_{s.ad}_{i}.kilit'), 'a+')
                try: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); s.f = f; return s
                except OSError: f.close()
            if not soyle and time.time() - t > 20: print(f'sirada bekliyor ({s.ad}: {s.n} yer dolu)', flush=True); soyle = True
            if time.time() - t > s.bekle: sys.exit(f'KALDI: {s.ad} icin yer bosalmadi')
            time.sleep(.7)
    def __exit__(s, *a):
        try: s.f.seek(0); msvcrt.locking(s.f.fileno(), msvcrt.LK_UNLCK, 1)
        except OSError: pass
        s.f.close()
