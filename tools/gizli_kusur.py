#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""gizli_kusur.py - teslim kapisinin goremedigi kusurlari bitmis filmin kendisinden olcer (24 bozuk kopyayla sinandi, 2026-12-24).

  python gizli_kusur.py film.mp4 [--liste out/l.txt | --parcalar out] [--karisim out/ses.wav] [--cekimler cekimler.json]

FILMDEN: tek kanal ses, uzun kisik bolum, donup duran ortam sesi, yabanci kare, ayni parcanin iki kez gelmesi, karanlik ya da rengi kacmis
cekim, ani kararma, ters (ayna) cekim, bulanik oyuncu, ekranin kenarinda kalan olay, sure.
KAYNAKTAN (--liste, --karisim verilince): film kendi parcalariyla ve kendi karisimiyla kare kare, dilim dilim ayni mi (kaymis, kisilmis, eksik ses; yanlis parca).
KALDI: film bozuk, sunulmaz.  BAK: yazilan saniyeye gozle bak; bilerek yapildiysa teslim notuna yaz.  Cikis kodu: 1 KALDI, 2 BAK, 0 temiz.
Neden var: teslim kapisi 24 bozuk kopyanin 19'una GECTI dedi. Sesi 5. saniyede kesilen, sesi yalniz sol kanalda olan, cekimleri yer degistiren
film geciyordu. Ilk alti filmin altisinda da 10 sn'lik gol sesi 9 sn'de bir basa donuyordu; bunu once Gemini duydu.
"""
import sys; sys.dont_write_bytecode = True
import argparse, glob, json, os, re, subprocess as S
os.environ.setdefault('OPENBLAS_NUM_THREADS', '2')
import numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor as T
A = os.path.dirname(os.path.abspath(__file__)); cv2.setNumThreads(2)


def ham(f, vf, w, h, kanal):
    r = S.run(['ffmpeg', '-v', 'error', '-i', f, '-an', '-vf', vf + f'scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'bgr24' if kanal == 3 else 'gray', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape((-1, h, w, 3) if kanal == 3 else (-1, h, w))


def bilgi(f):
    o = S.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate:format=duration', '-of', 'json', f], capture_output=True, text=True).stdout; o = json.loads(o); s = o['streams'][0]
    a, b = s['r_frame_rate'].split('/'); return int(s['width']), int(s['height']), float(a) / float(b), float(o['format']['duration'])


def pcm(f, sr, ac):
    r = S.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', str(ac), '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout; return np.frombuffer(r, np.float32).reshape(-1, ac).astype(np.float64)


# ---------------------------------------------------------------- ses
def ses_denge(f):
    x = pcm(f, 16000, 2); R = []
    if len(x) < 16000: return [('KALDI', 'ses', 'filmde ses yok')]
    d = 10 * np.log10((x ** 2).mean(0) + 1e-12); 
    if abs(d[0] - d[1]) > 6: R.append(('KALDI', 'tek kanal', f'ses yalniz {"sol" if d[0] > d[1] else "sag"} yanda: sol {d[0]:.0f} dB, sag {d[1]:.0f} dB'))
    return R


def ses_kisik(f):
    r = S.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-vn', '-af', 'ebur128=metadata=1,ametadata=print:key=lavfi.r128.S:file=-', '-f', 'null', '-'], capture_output=True).stdout.decode('utf8', 'replace')
    s = np.array([float(x.split('=')[1]) for x in r.splitlines() if x.startswith('lavfi.r128.S')])[30:]
    if len(s) < 40: return []
    e = np.percentile(s, 95) - 15; pay = 100 * float((s < e).mean())
    if pay <= 20: return []
    k = np.flatnonzero(s < e); return [('KALDI' if pay > 60 else 'BAK', 'kisik ses', f'filmin %{pay:.0f}\'i, yuksek yerinden 15 birimden cok daha kisik (ilk yer {(k[0] + 30) / 10:.0f}. sn): ses kesilmis ya da kisilmis olabilir')]


def ses_dongu(f):
    """Ayni ortam sesi kisa araliklarla basa donuyor mu: 1-3 kHz tayfinin kendisiyle kaydirmali benzerligi. Kendi alti filmimizde 0,41-0,68; dongusuz filmlerde en cok 0,21."""
    a = pcm(f, 16000, 1)[:, 0]; n, h = 1024, 512; w = np.hanning(n); t = (len(a) - n) // h
    if t < 700: return []
    M = np.abs(np.fft.rfft(np.stack([a[i * h:i * h + n] * w for i in range(t)]), axis=1)); fr = np.fft.rfftfreq(n, 1 / 16000); fps = 16000 / h
    E = np.log(M[:, (fr >= 1000) & (fr < 3000)] + 1e-5); E = np.stack([q.mean(1) for q in np.array_split(E, 12, axis=1)], 1); k = int(fps)
    E = E - np.stack([np.convolve(E[:, j], np.ones(k) / k, 'same') for j in range(12)], 1); E = (E - E.mean(0)) / (E.std(0) + 1e-6)
    r = [(float((E[:-g] * E[g:]).mean()), g / fps) for g in range(int(1.5 * fps), min(int(20 * fps), t // 2))]; c, s = max(r)
    return [('BAK', 'donen ses', f'ortam sesi {s:.1f} sn\'de bir basa donuyor (benzerlik {c:.2f}; dongusuz filmde en cok 0,21): dinleyen "bozuk plak" diyor. Uzun ya da parcalari karistirilmis yatak kullan')] if c > .30 else []


# ---------------------------------------------------------------- goruntu (her kare, kucuk boy)
def kesmeler(d, fps):
    K = [0]
    for i in range(1, len(d)):
        kom = np.r_[d[max(1, i - 6):i], d[i + 1:i + 7]]
        if d[i] > 9 and d[i] > 3 * np.median(kom) + 3: K.append(i)
    return K + [len(d)]


def goruntu(f, yatay, fps, sure):
    w, h = (160, 90) if yatay else (90, 160); a = ham(f, '', w, h, 3); b = a.astype(np.int16); n = len(a); d = np.r_[0, np.abs(b[1:] - b[:-1]).mean((1, 2, 3))]; K = kesmeler(d, fps); R = []
    y = []   # yabanci kare: 1-3 kare gorunup giden, iki yani birbirine benzeyen
    for i in range(2, n - 4):
        if d[i] < 12: continue
        for u in (1, 2, 3):
            if d[i + u] > 12 and np.abs(b[i + u] - b[i - 1]).mean() < .25 * min(d[i], d[i + u]): y.append(f'{i / fps:.2f}'); break
    if y: R.append(('KALDI' if len(y) <= 3 and not yatay and sure < 120 else 'BAK', 'yabanci kare', f'{len(y)} yerde 1-3 kare gorunup giden goruntu: ' + ', '.join(y[:6]) + ' sn'))
    s = max(1, int(round(fps / 10))); q = b[::s].reshape(len(b[::s]), -1)[:, ::7].astype(np.float32); m = len(q); u = int(fps / s); en = (0, 0, 0)   # ayni parca iki kez
    for g in range(u, min(m - u, int(12 * fps / s))):
        ayni = np.abs(q[g:] - q[:-g]).mean(1) < 2.; c = 0
        for i, t in enumerate(ayni):
            c = c + 1 if t else 0
            if c >= u and c > en[0]:
                k0 = i - c + 1
                if max(np.abs(q[k0 + j] - q[k0]).mean() for j in range(0, c, 2)) > 4.: en = (c, k0, g)
    if en[0]: R.append(('KALDI', 'iki kez', f'{en[1] * s / fps:.1f}. sn\'deki {en[0] * s / fps:.1f} sn\'lik goruntu {(en[1] + en[2]) * s / fps:.1f}. sn\'de aynen yeniden geliyor'))
    L = []
    for i, j in zip(K, K[1:]):
        if j - i < .7 * fps: continue
        lab = cv2.cvtColor(np.median(a[i:j:max(1, (j - i) // 9)], axis=0).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); L.append((i / fps, lab[..., 0].mean() / 2.55, lab[..., 1].mean() - 128, lab[..., 2].mean() - 128))
    for p, v, o in zip(L, L[1:], L[2:]):
        oran = v[1] / max(1, (p[1] + o[1]) / 2); yakin = max(p[1], o[1]) / max(1, min(p[1], o[1])) < 1.35; r = float(np.hypot(v[2] - (p[2] + o[2]) / 2, v[3] - (p[3] + o[3]) / 2)); kom = float(np.hypot(p[2] - o[2], p[3] - o[3]))
        if oran < .55 and yakin: R.append(('BAK', 'karanlik cekim', f'{v[0]:.1f}. sn\'deki cekim iki komsusunun %{100 * oran:.0f}\'i kadar aydinlik'))
        if r > 25 and kom < 10: R.append(('BAK', 'renk', f'{v[0]:.1f}. sn\'deki cekimin rengi iki komsusundan cok ayri ({r:.0f})'))
    g = b.mean((1, 2, 3)); z = []
    for i in range(2, n - 2):
        if g[i - 1] > 25 and not .72 < g[i] / g[i - 1] < 1.39:
            x0, x1 = ((b[j] - g[j]).ravel().astype(np.float32) for j in (i - 1, i))
            if float((x0 * x1).sum() / np.sqrt((x0 ** 2).sum() * (x1 ** 2).sum() + 1e-6)) > .8: z.append(f'{i / fps:.2f}')
    if z: R.append(('BAK', 'ani isik', 'resim ayni kalirken isik tek karede atliyor: ' + ', '.join(z[:6]) + ' sn'))
    if not yatay and sure > 75: R.append(('BAK', 'sure', f'{sure:.0f} sn: 75 sn\'yi asiyor. Olcumde kisa filmin daha cok izlendigi cikmadi; hikaye bu sureyi istiyorsa birak, istemiyorsa kes'))
    return R


# ---------------------------------------------------------------- oyuncu (10 kare/sn, orta boy)
def oyuncu(f, yatay):
    w, h = (384, 216) if yatay else (216, 384); a = ham(f, 'fps=10,', w, h, 1); n = len(a); d = np.r_[0, [cv2.absdiff(a[i], a[i - 1]).mean() for i in range(1, n)]]; K = [0]; R = []
    for i in range(1, n):
        kom = np.r_[d[max(1, i - 4):i], d[i + 1:i + 5]]
        if d[i] > 12 and d[i] > 2.2 * np.median(kom) + 3: K.append(i)
    K.append(n); lap = lambda g: np.abs(cv2.Laplacian(g.astype(np.float32), cv2.CV_32F, ksize=3)); ic = np.full(n, np.nan); net = np.full(n, np.nan); gx0, gx1, gy0, gy1 = int(.06 * w), int(.84 * w), int(.12 * h), int(.76 * h); kes = set(K)
    for i in range(1, n):
        if i in kes: continue
        p = cv2.goodFeaturesToTrack(a[i - 1], 300, .01, 6); M = None
        if p is not None and len(p) >= 12:
            q, s, _ = cv2.calcOpticalFlowPyrLK(a[i - 1], a[i], p, None, winSize=(21, 21), maxLevel=2); s = s.ravel() == 1
            if s.sum() >= 12: M, _ = cv2.estimateAffinePartial2D(p[s], q[s], ransacReprojThreshold=.6)
        if M is None: M = np.float32([[1, 0, 0], [0, 1, 0]])
        g = cv2.warpAffine(a[i - 1], M, (w, h), borderMode=cv2.BORDER_REPLICATE); m = (cv2.GaussianBlur(cv2.absdiff(a[i], g), (5, 5), 0) > 9).astype(np.uint8); m[:5] = m[-5:] = 0; m[:, :5] = m[:, -5:] = 0
        k, L, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))); b = [j for j in range(1, k) if st[j, 4] >= 120]
        if not b: continue
        mk = np.isin(L, b); ic[i] = mk[gy0:gy1, gx0:gx1].sum() / mk.sum(); B = L == max(b, key=lambda j: st[j, 4]); La = lap(a[i]); net[i] = La[B].mean() / max(1., La.mean())
    ken, bul = [], []
    for i, j in zip(K, K[1:]):
        if j - i < 8: continue
        v, t = ic[i:j], net[i:j]
        if not yatay and np.isfinite(v).sum() > 4 and np.nanmedian(v) < .35: ken.append(f'{i / 10:.1f}-{j / 10:.1f} (%{100 * np.nanmedian(v):.0f})')
        if np.isfinite(t).sum() > 4 and np.nanmedian(t) < .35: bul.append(f'{i / 10:.1f}-{j / 10:.1f}')
    if ken: R.append(('BAK', 'kenarda', 'oynayan sey telefonda dugme ve yazilarin altinda kaliyor (guvenli alandaki payi): ' + ', '.join(ken[:5]) + ' sn'))
    if bul: R.append(('BAK', 'bulanik', 'oynayan bolge karenin kalanindan cok daha bulanik: ' + ', '.join(bul[:5]) + ' sn'))
    orb, bf = cv2.ORB_create(900, fastThreshold=8), cv2.BFMatcher(cv2.NORM_HAMMING); Z = [(i / 10, [a[int(i + (j - i) * u)] for u in (.08, .5, .92)]) for i, j in zip(K, K[1:]) if j - i >= 8]
    N = [(t, [orb.detectAndCompute(g, None) for g in G], [orb.detectAndCompute(g[:, ::-1].copy(), None) for g in G]) for t, G in Z]
    def tut(P, Q):
        en = 0
        for k1, d1 in P:
            for k2, d2 in Q:
                if d1 is None or d2 is None or len(k1) < 30 or len(k2) < 30: continue
                c = [m[0] for m in bf.knnMatch(d1, d2, k=2) if len(m) == 2 and m[0].distance < .75 * m[1].distance]
                if len(c) < 12: continue
                M, i = cv2.estimateAffinePartial2D(np.float32([k1[m.queryIdx].pt for m in c]), np.float32([k2[m.trainIdx].pt for m in c]), ransacReprojThreshold=3)
                if M is not None: en = max(en, int(i.sum()))
        return en
    for i in range(len(N)):
        for j in range(i + 1, min(len(N), i + 9)):
            te = tut(N[i][1], N[j][2])
            if te >= 60 and te > 3 * tut(N[i][1], N[j][1]): R.append(('BAK', 'ayna', f'{N[i][0]:.1f} ve {N[j][0]:.1f}. sn\'deki cekimler ayni yerin ters cevrilmisi ({te} nokta)'))
    return R[:8]


# ---------------------------------------------------------------- kaynakla karsilastirma
def parca_ayni(f, P, fps):
    oku = lambda y: ham(y, '', 54, 96, 3).astype(np.int16)
    with T(4) as t: b = np.concatenate(list(t.map(oku, P)))
    a = oku(f); n = min(len(a), len(b)); R = []; f_ = np.abs(a[:n] - b[:n]); d = f_.mean((1, 2, 3)); kk = f_.max(-1).reshape(n, 12, 8, 9, 6).mean((2, 4)).max((1, 2)); k = np.flatnonzero((d > 4) | (kk > 14)); ar = []
    if abs(len(a) - len(b)) > 2: R.append(('KALDI', 'parca', f'film {len(a)} kare, parcalari {len(b)} kare: eksik ya da fazla bolum var'))
    for i in k:
        if ar and i - ar[-1][1] <= 3: ar[-1][1] = i
        else: ar.append([i, i])
    if ar: R.append(('KALDI', 'parca', 'film kendi parcalarindan farkli: ' + ', '.join(f'{x / fps:.1f}-{(y + 1) / fps:.1f}' for x, y in ar[:6]) + ' sn'))
    return R


def karisim_ayni(f, wav, sr=8000):
    a, b = pcm(f, sr, 2), pcm(wav, sr, 2); n = min(len(a), len(b)); w = 5 * sr; mx = sr; Q = []
    for i in range(0, n - w + 1, w):
        q = b[i:i + w].mean(1); lo, hi = max(0, i - mx), min(len(a), i + w + mx); p = a[lo:hi].mean(1); N = 1 << int(np.ceil(np.log2(len(p) + len(q)))); c = np.fft.irfft(np.fft.rfft(p, N) * np.conj(np.fft.rfft(q, N)), N)[:len(p) - len(q) + 1]
        cs = np.r_[0, np.cumsum(p ** 2)]; e = np.sqrt((cs[len(q):] - cs[:-len(q)])[:len(c)] * (q ** 2).sum() + 1e-12); k = int(np.argmax(c / e)); Q.append((i / sr, (lo + k - i) / sr, float(c[k] / e[k]), 20 * np.log10(np.sqrt((p[k:k + len(q)] ** 2).mean() + 1e-12) / np.sqrt((q ** 2).mean() + 1e-12))))
    Q = np.array(Q); R = []; L = lambda x: 10 * np.log10((x[:n] ** 2).mean(0) + 1e-12); la, lb = L(a), L(b); duz = Q[:, 3] - np.median(Q[:, 3])
    if abs(np.median(Q[:, 1])) > .04: R.append(('KALDI', 'karisim', f'ses goruntuden {abs(np.median(Q[:, 1])):.2f} sn {"gec" if np.median(Q[:, 1]) > 0 else "erken"}'))
    if Q[:, 2].min() < .95: i = int(Q[:, 2].argmin()); R.append(('KALDI', 'karisim', f'{Q[i, 0]:.0f}-{Q[i, 0] + 5:.0f} sn: filmdeki ses hazirlanan karisim degil (benzerlik {Q[i, 2]:.2f}): efekt eksik ya da eski karisim'))
    if np.abs(duz).max() > 1.5: i = int(np.abs(duz).argmax()); R.append(('KALDI', 'karisim', f'{Q[i, 0]:.0f}-{Q[i, 0] + 5:.0f} sn: ses karisima gore {duz[i]:+.0f} dB'))
    if abs((la[0] - la[1]) - (lb[0] - lb[1])) > 3: R.append(('KALDI', 'karisim', 'sol-sag dengesi karisimdan farkli'))
    return R


def cekim_yeri(f, js):
    sys.path.insert(0, A); import izleyici_denetim as z
    k = z.olc(f)['kesmeler']; t = 0; yok = []
    for c in json.load(open(js, encoding='utf-8'))['cekimler']:
        if t > 0 and k and min(abs(t - x) for x in k) > .2 and not (c.get('gecis') or c.get('atlama')): yok.append(f"{c['id']} ({t:.1f} sn)")
        t += c['sure']
    return [('BAK', 'cekim yeri', 'cekimler.json\'daki su cekim baslari filmde kesmeye denk gelmiyor (yer degistirmis cekim ya da kamerayla baglanan gecis): ' + ', '.join(yok[:6]))] if yok else []


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('film')
    for x in ('liste', 'parcalar', 'karisim', 'cekimler'): ap.add_argument('--' + x)
    a = ap.parse_args(); sys.stdout.reconfigure(encoding='utf-8'); f = a.film; w, h, fps, sure = bilgi(f); I = [lambda: ses_denge(f), lambda: ses_kisik(f), lambda: ses_dongu(f), lambda: goruntu(f, w > h, fps, sure), lambda: oyuncu(f, w > h)]; P = []
    if a.liste: k = os.path.dirname(os.path.abspath(a.liste)); P = [x if os.path.isabs(x) else os.path.join(k, x) for x in re.findall(r"^file '?([^'\n]+)'?", open(a.liste, encoding='utf-8').read(), re.M)]
    elif a.parcalar: P = sorted(glob.glob(os.path.join(a.parcalar, 'p_????.mp4')))
    if P: I.append(lambda: parca_ayni(f, P, fps))
    if a.karisim: I.append(lambda: karisim_ayni(f, a.karisim))
    if a.cekimler: I.append(lambda: cekim_yeri(f, a.cekimler))
    def dene(g):
        try: return g()
        except Exception as e: return [('COKTU', 'arac', f'{type(e).__name__}: {str(e)[:160]}')]
    with T(4) as t: R = [x for r in t.map(dene, I) for x in r]
    R.sort(key=lambda r: ('KALDI', 'COKTU', 'BAK').index(r[0])); [print(f'{d:<6} {ad:<15} {n}') for d, ad, n in R]
    if not R: print('GECTI  gizli kusur yok' + ('' if P and a.karisim else ' (parca ve karisim verilmedi: kaynakla karsilastirilmadi)'))
    return 1 if any(r[0] in ('KALDI', 'COKTU') for r in R) else 2 if R else 0


if __name__ == '__main__':
    sys.exit(main())
