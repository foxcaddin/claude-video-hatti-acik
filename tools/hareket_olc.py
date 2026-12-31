#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""hareket_olc.py - hareket ne kadar canli? Filmi KARE KARE olcer (her kare, atlamadan), iyi cizgi filmlerle karsilastirir.

  python hareket_olc.py film.mp4 [film2.mp4 ...] [--json cikti.json] [--ham klasor] [--is 10]
  python hareket_olc.py sina

canlilik.py "kipirti var mi" diye sorar; bu arac "kipirti nasil" diye sorar. Kamera hareketi cikarilir.
  hiz       oyuncunun hizi: saniyede kare boyunun yuzde kaci (kare boyu = karenin alaninin karekoku)
  vurgu     hizin tepe yaptigi an (sicrama, donus, vurma). Her vurgu icin:
     cikis    yavastan tepeye kac sn          inis     tepeden durmaya kac sn
     hazirlik vurgudan once ters yone kucuk hareket var mi       tasma  hedefi gecip geri geldi mi
     dagilma  vucudun parcalari tepeye kac milisaniye arayla variyor (0 = hepsi ayni anda = tahta gibi)
  ic        hareketin ne kadari vucudun kendi icinde bukulme (0 = kesik parca kayiyor, 1 = her yeri ayri oynuyor)
  alan      hareket eden yerin kareye orani: kucukse oyuncu karede kucuk kaliyor
  sakin3    icinde hic hizli an olmayan 3 saniyelik dilimlerin orani; agir: hizli an gecmeyen en uzun aralik (bas, son)
UYARI: sinir, 8 iyi cizgi filmin (Blender acik filmleri, 2026-12-24) en zayifinin degeridir. Uyari yoksa hareket guzel demek degildir.
Sinir: iki oyuncu ust uste gelirse tek oyuncu sayilir; kamera cok hizliyken vurgu sureleri kullanilmaz.
"""
import argparse, ctypes, json, math, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool
import numpy as np
import cv2
from scipy.signal import find_peaks

IYI = dict(hizli_an=(10.2, 23.5, 'hizli an az'), hiz_p95=(113, 174, 'en hizli anlar agir'), alan=(12, 19, 'oyuncu karede kucuk'))   # en zayif iyi film, ortanca
ALAN_PX, ESIK, LEKE, DILIM, FS = 57600, 2.5, .0025, 20., 0


def bilgi(yol):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate:format=duration', '-of', 'json', yol], capture_output=True, text=True).stdout
    d = json.loads(o); s = d['streams'][0]; a, b = s['r_frame_rate'].split('/'); return s['width'], s['height'], float(a) / float(b), float(d['format']['duration'])


def bant(yol, w, h, sure):
    """Film boyunca hic aydinlanmayan kenarlar (siyah bant): (x, y, en, boy) oranlari."""
    W, H = 160, max(2, round(160 * h / w / 2) * 2)
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', yol, '-an', '-vf', f'fps={48 / sure:.5f},scale={W}:{H}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    a = np.frombuffer(b, np.uint8).reshape(-1, H, W); y = np.flatnonzero(a.max(axis=(0, 2)) > 40); x = np.flatnonzero(a.max(axis=(0, 1)) > 40)
    if len(x) < W * .4 or len(y) < H * .4: return 0., 0., 1., 1.
    return x[0] / W, y[0] / H, (x[-1] - x[0] + 1) / W, (y[-1] - y[0] + 1) / H


def oku(yol, bas, sure, w, h, fps, K):
    x, y, a, b = K; w2, h2 = w * a, h * b; k = math.sqrt(ALAN_PX / (w2 * h2)); W, H = round(w2 * k / 4) * 4, round(h2 * k / 4) * 4
    vf = f'crop=iw*{a:.4f}:ih*{b:.4f}:iw*{x:.4f}:ih*{y:.4f},scale={W}:{H}:flags=area' + (',fps=30' if fps > 31 else '')
    r = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '2', '-ss', f'{bas:.3f}', '-t', f'{sure:.3f}', '-i', yol, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, H, W), (30. if fps > 31 else fps)


def coz(A, fps):
    cv2.setNumThreads(1); n, H, W = A.shape; olcek = 100 * fps / math.sqrt(H * W); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(FS)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); gy, gx = np.mgrid[4:H:8, 4:W:8]; gy, gx = gy.ravel(), gx.ravel(); P = np.stack([gx, gy], 1).astype(np.float32)
    d = np.zeros(n); kes = np.zeros(n, bool)
    for i in range(1, n): d[i] = cv2.absdiff(A[i], A[i - 1]).mean()
    for i in range(1, n):
        kom = np.r_[d[max(1, i - 5):i], d[i + 1:i + 6]]
        kes[i] = d[i] > 9 and len(kom) and d[i] > 2.6 * np.median(kom) + 2.5 and d[i] > 1.5 * kom.max()
    hiz, guc, alan, kam, ic = np.zeros((5, n)); R, F, M = [None] * n, [None] * n, [None] * n; cek = np.ones((9, 9), np.uint8)
    for i in range(1, n):
        if kes[i]: continue
        f = dis.calc(A[i - 1], A[i], None); T, _ = cv2.estimateAffinePartial2D(P, P + f[gy, gx], method=cv2.RANSAC, ransacReprojThreshold=.4, maxIters=300, confidence=.98)
        if T is None: T = np.float64([[1, 0, 0], [0, 1, 0]])
        cx = np.float32(T[0, 0] - 1) * xx + np.float32(T[0, 1]) * yy + np.float32(T[0, 2]); cy = np.float32(T[1, 0]) * xx + np.float32(T[1, 1] - 1) * yy + np.float32(T[1, 2])
        r = np.stack([f[..., 0] - cx, f[..., 1] - cy], -1); s = np.hypot(r[..., 0], r[..., 1]) * olcek; kam[i] = np.hypot(cx, cy).mean() * olcek
        m = s > ESIK; k, L, ist, _ = cv2.connectedComponentsWithStats(cv2.dilate(m.astype(np.uint8), cek), connectivity=8); L = np.where(m, L, 0)
        say = np.bincount(L.ravel(), minlength=k); en = np.bincount(L.ravel(), weights=s.ravel(), minlength=k); en[0] = 0; en[say < LEKE * H * W] = 0
        F[i] = f[::2, ::2].astype(np.float16); R[i] = r[::2, ::2].astype(np.float16)
        if en.max() <= 0: continue
        alan[i] = 100 * say[en > 0].sum() / (H * W); guc[i] = en.sum() / (H * W); o = L == int(en.argmax()); M[i] = o[::2, ::2]; hiz[i] = np.percentile(s[o], 90)
        idx = np.flatnonzero(o)
        if len(idx) >= .005 * H * W:                                                             # govdeye en iyi uyan kati hareketi cikar, geriye kalan bukulme
            idx = idx[:: max(1, len(idx) // 300)]; X, Y = xx.ravel()[idx], yy.ravel()[idx]; u, v = r[..., 0].ravel()[idx], r[..., 1].ravel()[idx]; X = X - X.mean(); Y = Y - Y.mean(); z, e = np.zeros_like(X), np.ones_like(X)
            Q = np.r_[np.c_[X, -Y, e, z], np.c_[Y, X, z, e]]; b = np.r_[u, v]; c = np.linalg.lstsq(Q, b, rcond=None)[0]; ic[i] = math.sqrt(((b - Q @ c) ** 2).mean() / max(1e-9, (b ** 2).mean()))
    return dict(fps=fps, n=n, hiz=hiz, guc=guc, alan=alan, kam=kam, ic=ic, kes=kes, vurgu=vurgular(hiz, kam, kes, R, F, M, fps, olcek))


def _al(G, p): return G[np.clip(np.rint(p[:, 1]).astype(int), 0, G.shape[0] - 1), np.clip(np.rint(p[:, 0]).astype(int), 0, G.shape[1] - 1)].astype(np.float32)


def izle(F, R, i, P0, geri, ileri):
    """Vurgu karesindeki noktalari vucutla birlikte ileri ve geri tasir; her karede kamerasiz hizlarini verir."""
    S, p, j = {}, P0.copy(), i
    while j < len(F) and j <= i + ileri and R[j] is not None: S[j] = _al(R[j], p); p = p + _al(F[j], p) / 2; j += 1
    p, j = P0.copy(), i - 1
    while j > 0 and j >= i - geri and R[j] is not None:
        q = p.copy()
        for _ in range(3): q = p - _al(F[j], q) / 2
        S[j] = _al(R[j], q); p = q; j -= 1
    return S


def vurgular(hiz, kam, kes, R, F, M, fps, olcek):
    n = len(hiz); s = np.convolve(hiz, [.25, .5, .25], 'same'); T, o = find_peaks(s, prominence=12, distance=max(2, int(.2 * fps))); C = []; ras = np.random.default_rng(3); g7 = int(.7 * fps); p25 = max(3, int(.25 * fps))
    for i, one in zip(T, o['prominences']):
        if one < .35 * s[i] or M[i] is None: continue
        a = b = i
        while a > 1 and R[a - 1] is not None and s[a - 1] > .25 * s[i] and s[a - 1] <= 1.15 * s[a]: a -= 1
        while b < n - 1 and R[b + 1] is not None and s[b + 1] > .25 * s[i] and s[b + 1] <= 1.15 * s[b]: b += 1
        v = dict(k=int(i), tepe=round(float(s[i]), 1), kam=round(float(kam[i]), 1), cikis=None if R[a - 1] is None else round(float(i - a + 1) / fps, 3), inis=None if b >= n - 1 or R[b + 1] is None else round(float(b - i + 1) / fps, 3))
        y, x = np.nonzero(M[i]); px, py = .25 * (x.max() - x.min()) + 4, .25 * (y.max() - y.min()) + 4; ku = (x.min() - px, x.max() + px, y.min() - py, y.max() + py); p15 = max(2, int(.15 * fps)); L = []
        for m in (i, i - p15, i + p15):                                                       # gec ya da erken oynayan parca vurgu karesinde duruyor olabilir: iki komsu andan da nokta al
            if not 0 < m < n or M[m] is None or any(R[j] is None for j in range(min(i, m), max(i, m) + 1)): continue
            y, x = np.nonzero(M[m]); g = np.hypot(*np.moveaxis(R[m][y, x].astype(np.float32), -1, 0)); q = (g >= .3 * g.max()) & (g * olcek >= .2 * s[i]) & (x > ku[0]) & (x < ku[1]) & (y > ku[2]) & (y < ku[3]); y, x = y[q], x[q]
            if len(y) >= 12: c = ras.permutation(len(y))[:60]; L.append((m, izle(F, R, m, np.stack([x[c], y[c]], 1).astype(np.float32), g7 + m - a, g7 + b - m)))
        if not L or L[0][0] != i: C.append(v); continue
        J = np.array(sorted(set.intersection(*(set(S) for _, S in L)))); V = np.stack([np.concatenate([S[j] for _, S in L]) for j in J]) * olcek; w = int(np.flatnonzero(J == i)[0]); ilk = len(L[0][1][i])
        z = np.hypot(V[..., 0], V[..., 1]); z = np.apply_along_axis(lambda q: np.convolve(q, [.25, .5, .25], 'same'), 0, z) if len(J) > 3 else z; l0, l1 = max(0, w - p25), min(len(J), w + p25 + 1); Z = z[l0:l1]
        if len(Z) >= 5:
            t = Z.argmax(0); mx = Z.max(0); tt = t.astype(float); ic = (t > 0) & (t < len(Z) - 1); q = np.arange(Z.shape[1]); l, m_, r = Z[np.clip(t - 1, 0, None), q], mx, Z[np.clip(t + 1, None, len(Z) - 1), q]; pay = l - 2 * m_ + r
            tt = np.where(ic & (np.abs(pay) > 1e-6), t + .5 * (l - r) / np.where(np.abs(pay) > 1e-6, pay, 1), tt); ort = (tt * mx).sum() / mx.sum(); v['dagilma'] = round(1000 / fps * math.sqrt((mx * (tt - ort) ** 2).sum() / mx.sum()), 1)
        V = V[:, :ilk]; yon = V[w].mean(0); uyum = float(np.hypot(*yon) / max(1e-6, np.hypot(V[w][:, 0], V[w][:, 1]).mean())); v['uyum'] = round(uyum, 2)
        if uyum > .4:
            u = (V @ (yon / np.hypot(*yon))).mean(1); u = np.convolve(u, [.25, .5, .25], 'same') if len(u) > 3 else u; ana = u[(J >= a) & (J <= b)].clip(0).sum(); es = max(.06 * u[w], 1.5)
            for ad, q in (('hazirlik', u[J < a]), ('tasma', u[J > b])):
                if len(q) < .3 * fps: v[ad] = None; continue                                       # kesmeye yakin: bilinmiyor
                neg = q < -es; v[ad] = round(float(-q[q < 0].sum() / max(1e-6, ana)), 2) if neg.sum() >= 2 else 0.; v[ad + '_sn'] = round(float(neg.sum() / fps), 2)
        C.append(v)
    return C


def gorev(x):
    try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)       # kullanicinin isi yavaslamasin
    except Exception: pass
    yol, bas, sure, w, h, fps, K = x; A, f = oku(yol, bas, sure, w, h, fps, K); return yol, bas, coz(A, f) if len(A) > 8 else None


def ozet(yol, P):
    P = [p for p in sorted(P, key=lambda p: p[0]) if p[1]]; fps = P[0][1]['fps']; B = {k: np.concatenate([p[k] for _, p in P]) for k in ('hiz', 'guc', 'alan', 'kam', 'ic', 'kes')}
    V = [dict(v, t=round(b + v['k'] / fps, 2)) for b, p in P for v in p['vurgu']]; n = len(B['hiz']); h, e = B['hiz'], B['guc']; hr = B['alan'] > .3; S = [v for v in V if v['kam'] < 12]
    med = lambda k, L=S: round(float(np.median([v[k] for v in L if v.get(k) is not None])), 3) if any(v.get(k) is not None for v in L) else None
    var = lambda k: (lambda q: round(100 * sum(.04 <= x <= .6 for x in q) / len(q)) if len(q) >= 5 else None)([v[k] for v in S if v.get(k) is not None])
    q = (e > 0) & (B['ic'] > 0); u = int(3 * fps); hz = np.r_[-1, np.flatnonzero(h > 60), n]; j = int(np.argmax(np.diff(hz)))
    ek = dict(alan=round(float(np.median(B['alan'][hr])) if hr.any() else 0, 1), sakin3=round(100 * float(np.mean([h[i:i + u].max() < 60 for i in range(0, max(1, n - u), u)]))), agir=[round((hz[j] + 1) / fps, 1), round(hz[j + 1] / fps, 1)])
    return dict(ek, film=os.path.basename(yol), yol=yol, sure=round(n / fps, 1), fps=round(fps, 2), kipirtisiz=round(100 * float((~hr).mean()), 1), hizli_an=round(100 * float((h > 60).mean()), 1), hiz_orta=round(float(np.median(h[hr])) if hr.any() else 0, 1), hiz_p95=round(float(np.percentile(h[hr], 95)) if hr.any() else 0, 1),
                kontrast=round(float(np.percentile(h[hr], 95) / max(1, np.median(h[hr]))) if hr.any() else 0, 2), ic=round(float((B['ic'][q] * e[q]).sum() / e[q].sum()) if q.any() else 0, 3), vurgu_10sn=round(10 * len(V) / (n / fps), 2), vurgu_say=len(V), olculen=len(S),
                tepe=med('tepe'), cikis=med('cikis'), inis=med('inis'), dagilma=med('dagilma'), hazirlik_yuzde=var('hazirlik'), tasma_yuzde=var('tasma'), kesme=int(B['kes'].sum()), cekim_ort=round(n / fps / (int(B['kes'].sum()) + 1), 1), vurgular=V), B


def karar(o):
    U = [f"UYARI {ad}: {o[k]:g} (iyi filmler en az {en:g}, ortanca {ort:g})" for k, (en, ort, ad) in IYI.items() if o[k] < en]; a, b = o['agir']
    if b - a > 8.4: U.append(f"UYARI {a:g}-{b:g}. sn arasi hizli an yok ({b - a:.0f} sn; iyi filmlerde en uzun ara ortanca 8,4 sn): oraya bir vurgu koy ya da kisalt")
    return U


def olc(filmler, isci=10, ham=None):
    G = []
    for f in filmler:
        w, h, fps, sure = bilgi(f); K = bant(f, w, h, sure); k = max(1, round(sure / DILIM)); G += [(f, i * sure / k, sure / k, w, h, fps, K) for i in range(k)]
    D = {f: [] for f in filmler}
    for u in sorted({min(isci, len(G)), min(3, len(G))}, reverse=True):       # bilgisayar doluyken isciler olurse az isciyle yeniden dene
        try:
            with ProcessPoolExecutor(u) as p: S_ = list(p.map(gorev, sorted(G, key=lambda g: -g[2] * g[3] * g[4]), chunksize=1))
            break
        except BrokenProcessPool:
            if u <= 3: raise
    for f, b, r in S_: D[f].append((b, r))
    C = []
    for f in filmler:
        o, B = ozet(f, D[f]); C.append(o)
        if ham: os.makedirs(ham, exist_ok=True); np.savez_compressed(os.path.join(ham, os.path.splitext(o['film'])[0] + '.npz'), fps=o['fps'], **B)
    return C


def sina():
    r = np.random.default_rng(1); H, W, fps = 180, 320, 24.; dok = lambda h, w, s: cv2.GaussianBlur(r.integers(0, 255, (h, w)).astype(np.float32), (0, 0), s); norm = lambda a, lo, hi: ((a - a.min()) / (a.max() - a.min()) * (hi - lo) + lo)
    fon = norm(dok(H, W + 200, 2.2), 60, 150); gov, kol = norm(dok(80, 50, 1.6), 120, 250), norm(dok(18, 60, 1.6), 0, 110); yum = lambda x: (lambda k: k * k * (3 - 2 * k))(min(1, max(0, x)))
    def film(xg, xk, kamera=lambda i: 0):
        A = []
        for i in range(60):
            a = fon[:, 100 + int(round(kamera(i))):][:, :W].copy()
            for d, x, y in ((gov, xg(i), 60), (kol, xk(i) + 42, 85)): T = np.float32([[1, 0, x], [0, 1, y]]); m = cv2.warpAffine(np.ones_like(d), T, (W, H)); a = a * (1 - m) + cv2.warpAffine(d, T, (W, H)) * m
            A.append(np.clip(a, 0, 255).astype(np.uint8))
        return coz(np.stack(A), fps)
    kati = lambda i: 60 + 90 * yum((i - 22) / 10); gec = lambda i: 60 + 90 * yum((i - 27) / 10)
    def oyun(i): return float(np.interp(i, [0, 16, 21, 24, 32, 37, 42, 60], [60, 60, 46, 46, 164, 164, 150, 150]))
    v = lambda o: max(o['vurgu'], key=lambda q: q['tepe']); a, b, c, d = v(film(kati, kati)), v(film(kati, gec)), v(film(oyun, oyun)), film(lambda i: 180 - 2 * i, lambda i: 180 - 2 * i, lambda i: 2 * i - 60)
    print('kati   ', a); print('gec kol', b); print('oyunlu ', c); print('kamera ', round(float(d['alan'].mean()), 2), '% alan, vurgu', len(d['vurgu']))
    assert a['dagilma'] < 25 and b['dagilma'] > 1.6 * a['dagilma'], 'dagilma'; assert a['hazirlik'] == 0 and a['tasma'] == 0 and c['hazirlik'] > .04 and c['tasma'] > .04, 'hazirlik/tasma'; assert d['alan'].mean() < 1 and not d['vurgu'], 'kamera'; print('sinamalar gecti')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1:2] == ['sina']: sina(); sys.exit()
    p = argparse.ArgumentParser(); p.add_argument('film', nargs='+'); p.add_argument('--json'); p.add_argument('--ham'); p.add_argument('--is', dest='isci', type=int, default=10); x = p.parse_args(); t0 = time.time(); C = olc(x.film, x.isci, x.ham)
    print(f"{'film':34}{'sn':>5}{'kipsiz%':>8}{'hizli%':>7}{'orta':>6}{'p95':>6}{'kontr':>6}{'ic':>6}{'vur/10':>7}{'tepe':>6}{'cikis':>7}{'inis':>7}{'dagil':>6}{'haz%':>5}{'tas%':>5}{'cekim':>6}")
    for o in C: print(f"{o['film'][:33]:34}{o['sure']:5.0f}{o['kipirtisiz']:8.0f}{o['hizli_an']:7.0f}{o['hiz_orta']:6.0f}{o['hiz_p95']:6.0f}{o['kontrast']:6.1f}{o['ic']:6.2f}{o['vurgu_10sn']:7.1f}{o['tepe'] or 0:6.0f}{o['cikis'] or 0:7.2f}{o['inis'] or 0:7.2f}{o['dagilma'] or 0:6.0f}{o['hazirlik_yuzde'] if o['hazirlik_yuzde'] is not None else -1:5.0f}{o['tasma_yuzde'] if o['tasma_yuzde'] is not None else -1:5.0f}{o['cekim_ort']:6.1f}")
    for o in C:
        U = karar(o); print(f"\n{o['film']}: karede hareket eden yer %{o['alan']:g}, hizli an gecmeyen 3 sn'lik dilim %{o['sakin3']}"); print('\n'.join('  ' + u for u in U) if U else '  hareket iyi filmlerin araliginda')
    if x.json: json.dump(C, open(x.json, 'w', encoding='utf8'), ensure_ascii=False)
    print(round(time.time() - t0, 1), 'sn')
