#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""yatak_yap.py - kisa ortam kaydindan basa sarmayan uzun yatak (0 kredi).

  python yatak_yap.py CIKTI.wav SANIYE kayit1.mp3 [kayit2.mp3 ...]     ayni yerin birkac kaydi varsa hepsini ver, daha iyi olur

Kayitlari 2,6-6,5 sn'lik parcalara boler, sirasini ve baslangicini karistirir, esit gucte capraz gecisle ekler, iki kati ust uste koyar.
Neden var: ilk alti filmin altisinda 10 sn'lik tek kayit basa sariyordu; Gemini "bozuk plak" dedi, kimse olcmemisti (2026-12-24).
Bitince kendisi olcer: benzerlik 0,30'u gecerse KALDI. Tek ses (uluma, dal kirilmasi) iceren kayitta ayni ses yine tekrar duyulabilir: kulakla da dinlet.
"""
import subprocess as S, sys, wave
import numpy as np
HZ = 48000


def oku(f):
    return np.frombuffer(S.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(HZ), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)


def yatak(D, sn, kat=2, tohum=1):
    r = np.random.default_rng(tohum); K = [oku(f) for f in D]; K = [k for k in K if len(k) > 3 * HZ]; n = int(sn * HZ); T = np.zeros((n + HZ, 2), np.float32); g = HZ // 2
    if not K: sys.exit('KALDI: 3 saniyeden uzun kayit yok')
    y = np.sin(np.linspace(0, np.pi / 2, g))[:, None].astype(np.float32)
    for q in range(kat):
        t = -int(r.uniform(0, 1.5) * HZ) if q else 0; son = []
        while t < n:
            for _ in range(40):                       # son uc parcaya yakin yerden baslama
                k = int(r.integers(len(K))); a = K[k]; u = int(r.uniform(2.6, min(6.5, len(a) / HZ - .1)) * HZ); b = int(r.integers(0, max(1, len(a) - u)))
                if all(k != kk or abs(b - bb) > .9 * HZ for kk, bb in son[-3:]): break
            son.append((k, b)); p = a[b:b + u].copy(); p[:g] *= y; p[-g:] *= y[::-1]
            i0 = max(0, -t); m = min(len(p), len(T) - t); T[t + i0:t + m] += p[i0:m] * (.8 if q else 1); t += u - g
    return T[:n] / max(1e-6, np.abs(T[:n]).max()) * .7


def benzerlik(x):
    import importlib.util as I, os, re, tempfile
    y = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gizli_kusur.py'); s = I.spec_from_file_location('gizli_kusur', y); m = I.module_from_spec(s); s.loader.exec_module(m); return m.ses_dongu(x)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) < 4: sys.exit(__doc__)
    c, sn, *D = sys.argv[1:]; a = yatak(D, float(sn))
    with wave.open(c, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(HZ); w.writeframes((a * 32767).astype(np.int16).tobytes())
    r = benzerlik(c); print('KALDI ' + r[0][2] if r else f'GECTI {c}: {float(sn):g} sn, basa sarmiyor'); sys.exit(1 if r else 0)
