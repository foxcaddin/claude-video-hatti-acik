#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""ses_vurus.py - temas sesi, resimdeki temasla ayni anda mi duyuluyor? (kodla yapilan kukla filmleri)

  python ses_vurus.py olc <ses.py> [--hepsi]     betigi calistirir ama DOSYA YAZDIRMAZ; her ef() sesinin vurusunun
                                                 yazildigi kareden kac sn sonra duyuldugunu olcer. 0,10 sn'yi asan
                                                 temas sesi varsa cikis kodu 1.
  python ses_vurus.py uygula <ses.py>            ef() islevini duzeltir (once <ad>_vurus_oncesi.py diye yedekler)

"olc" ayni calistirmada her efektin KARISIMDA DUYULUP DUYULMADIGINI da olcer (ALTTA satirlari): efektin kendi sesi, ayni andaki
muzik ve ortamla sekiz oktav bandinda karsilastirilir; hicbir bantta one cikmiyorsa kulak onu duymaz (Gemini de duymadi, 2026-12-24).

Neden: efekt dosyalari 0,05-0,8 sn sessizlikle basliyor; betik dosyayi 0. saniyeden alinca ses o kadar gec duyuluyor.
24 Aralik 2026'da ilk alti filmin besinde bulundu: simidin "cit"i kirilmadan 0,6 sn sonra (kesmeden bile sonra),
adimlar 0,11-0,17 sn sonra. Olculen filmlerin hicbiri LUFS, tepe ve donukluk denetiminde takilmamisti.
Yavas kabaran sesi bilerek erken yazdiysan betige yorum koy: # vurus:fol_minder_pof@435=441 (435'e yazildi, temas 441'de).
Klipli filmlerde (timeline.json) sesin duyuldugu an ses_pay.py ciktisindaki "saniye" sutunudur.
"""
import contextlib, io, os, re, shutil, sys
import numpy as np

SINIR = .10
# yavas yukselen ortam sesleri: temas degil, yerinde kalir
DALGA = ('s14_yaprak_dalga', 's12_esinti_ot', 'yaprak_savrulma', 'yaz_kuslari', 'martilar_uzak')
# yavas kabaran temas sesleri: sert vurus yerine sesin yari yuksekligi kareye duser
POF = ('fol_minder_pof', 's06_kayis_pof', 'f_kabarma_puf')
# surtunme ve hisirti: hareket boyunca surer, tek vurusu yoktur; 0,25 sn'ye kadar hos gorulur
SURTME = ('hisirti', 'surt', 'silkelenme', 'savrulma', 'kosu', 'gicirti', 'tiktak', 'fener_tin')


def zarf(x, w):
    m = len(x) // w
    return np.sqrt((x[:m * w].reshape(m, w) ** 2).mean(1)) if m else np.zeros(1)


def vurus(ad, x, a, b, SR, hiz=1.):
    """x: butun dosya, a-b: istenen kesit (sn). Doner: (kesit, kac sn once baslasin, kazanc).
    Sesin sert vurusu (%35, 'pof' seslerinde %50) tam kareye duser; yumusak seste vurustan once en cok 0,06 sn duyulur."""
    i, j = int(a * SR), int(b * SR) if b else None
    eski = x[i:j]; w = SR // 200; e = zarf(eski, w)
    if ad in DALGA or len(e) < 4 or e.max() <= 0:
        return eski, 0., 1.
    if j is not None:                                  # kesit vurustan once bitiyor olabilir: devamina da bak
        e = zarf(x[i:min(len(x), j + int(.25 * SR))], w)
    t = e.max(); i10, i35 = int(np.argmax(e > .10 * t)), int(np.argmax(e > (.5 if ad in POF else .35) * t))
    s0 = max(i10 - 1, i35 - int(.06 * 200 * hiz), 0); v = s0 * w
    yeni = x[i + v:None if j is None else j + v].copy(); once = (i35 - s0) / 200 / hiz
    if v:
        k = min(len(yeni) // 8, int(max(.003, once * hiz * .8) * SR))      # ortadan girilen ses yumusak acilir
        yeni[:k] *= np.linspace(0, 1, k)
    n = lambda q: (q ** 2).sum() / max(1e-12, np.abs(q).max() ** 2)
    kaz = min(1., max(.7, np.sqrt(n(eski) / max(1e-9, n(yeni)))))          # ses uzadiysa en cok 3 dB kisilir
    return yeni, once, kaz


def uygula(yol):
    s = open(yol, encoding='utf-8').read()
    if 'vurus(n,' in s:
        return print('zaten uygulanmis:', yol)
    i = s.index('def ef('); j = s.index('\ndef ', i + 5); g = s[i:j]
    A = "x=_e[n]; x=x[int(a*SR):int(b*SR) if b else None];"; B = 'koy(X,x,f/FPS,g,pan)'
    if g.count(A) != 1 or g.count(B) != 1:
        sys.exit('ef() beklenen bicimde degil, elle duzelt: kesiti vurus() ile al, koy() anindan "once" cikar')
    g = g.replace(A, 'x,_o,_g=vurus(n,_e[n],a,b,SR,hiz);').replace(B, 'koy(X,x,f/FPS-_o,g*_g,pan)')
    bas = "import sys as _s; _s.path.insert(0,os.path.expanduser('~/.claude/tools')); from ses_vurus import vurus   # sesin vurusu yazildigi kareye duser\n"
    shutil.copy2(yol, yol[:-3] + '_vurus_oncesi.py')
    open(yol, 'w', encoding='utf-8', newline='\n').write(s[:i] + bas + g + s[j:])
    print('duzeltildi:', yol, '- betigi yeniden calistir, LUFS ve tepeyi yeniden olc')


class _Dur(Exception):
    pass


BANT = [(88 * 2 ** i, 177 * 2 ** i) for i in range(8)]
ESIK_DB = 3.   # en iyi bantta efekt / geri kalan. Simit Hirsizi'nda sinandi (2026-12-24): +1 dB'lik kedi adimlari rastgele andan ayirt edilemedi, +9 dB'lik kopek adimlari edildi


def duyulur(OL, son, SR):
    """OL: [(ad, kare, ornek, ses)], son: bitmis karisim (tek kanal). Doner: {ad: [(kare, dB)]}. Efektin karisimdaki kazanci, butun efektlerin toplamiyla bulunur."""
    from scipy.signal import butter, sosfiltfilt
    X = np.zeros(len(son))
    for _, _, i, x in OL:
        j = min(len(X), i + len(x)); X[max(0, i):j] += x[max(0, -i):max(0, j - i)] if j > max(0, i) else 0
    F = [butter(2, [a, min(b, SR * .48)], 'band', fs=SR, output='sos') for a, b in BANT if a < SR * .4]; w = int(.02 * SR); R = {}
    kz = [float((lambda p, q: (p * q).sum() / max(1e-12, (p * p).sum()))(sosfiltfilt(f, X), sosfiltfilt(f, son))) for f in F[4:7]]; kaz = float(np.median(kz))
    for ad, kare, i, x in OL:
        a, b = max(0, i - w * 4), min(len(son), i + min(len(x), int(.6 * SR)) + w * 4)
        if b - a < w * 10: continue
        o = np.zeros(b - a); u = min(b - i, len(x)); o[max(0, i) - a:i - a + u] = x[max(0, -i):u] * kaz; g = son[a:b] - o; en = -99.
        for f in F:
            e, r = zarf(sosfiltfilt(f, o), w), zarf(sosfiltfilt(f, g), w); k = int(np.argmax(e))
            if e[k] > 10 ** (-62 / 20): en = max(en, 20 * np.log10(e[k] / max(1e-6, np.sqrt((r[max(0, k - 2):k + 3] ** 2).mean()))))
        R.setdefault(ad, []).append((kare, round(en, 1)))
    return R


class _Kayit:
    """wave.open(..., 'w') yerine gecer: dosya yazmaz, bitmis karisimi alir."""
    def __init__(s): s.p = {}; s.v = b''
    def __enter__(s): return s
    def __exit__(s, *a): return False
    def setnchannels(s, n): s.p['kanal'] = n
    def setsampwidth(s, n): s.p['en'] = n
    def setframerate(s, n): s.p['hiz'] = n
    def setparams(s, p): s.p.update(kanal=p[0], en=p[1], hiz=p[2])
    def writeframes(s, b): s.v = bytes(b); raise _Dur
    writeframesraw = writeframes
    def close(s): pass


def olc(yol, hepsi=False):
    import subprocess, wave
    yol = os.path.abspath(yol); s = open(yol, encoding='utf-8').read()
    for ad in re.findall(r'from (\w+) import \*', s):   # yeni motor: ef() ve koy() ayri dosyada (ses_alet.py); metni buraya katilir
        m = os.path.join(os.path.dirname(yol), ad + '.py')
        if 'def ef(' in s or not os.path.exists(m): continue
        k = open(m, encoding='utf-8').read()
        if 'def ef(' in k and 'def koy(' in k: s = re.sub(r'from %s import \*[ \t]*;?' % ad, lambda _: '\n' + k + '\n', s, count=1)
    if 'def ef(' not in s or 'def koy(' not in s:
        sys.exit('bu betikte ef() ve koy() yok; kukla motorunun ses betigini ver')
    i = s.index('def ef('); j = s.index('\ndef ', i + 5); G = {'__file__': yol, '__name__': 'ses'}; T = {}; su = []; OL = []; kayit = []
    HEDEF = {(n, int(f)): int(h) for n, f, h in re.findall(r'vurus:(\w+)@(\d+)=(\d+)', s)}   # yazilan kare -> gercek temas karesi
    asil_ac, asil_kos = wave.open, subprocess.run

    def ac(f, mode=None):
        if mode and 'w' in mode:
            kayit.append(_Kayit()); return kayit[-1]
        return asil_ac(f, mode)

    def kos(k, *a, **q):
        if isinstance(k, (list, tuple)) and str(k[-1]) not in ('-', 'pipe:1') and 'ffmpeg' in str(k[0]):
            raise _Dur
        return asil_kos(k, *a, **q)
    sys.path.insert(0, os.path.dirname(yol)); os.chdir(os.path.dirname(yol)); sys.argv = [yol]; sys.dont_write_bytecode = True
    wave.open, subprocess.run = ac, kos
    try:
        with contextlib.redirect_stdout(io.TextIOWrapper(io.BytesIO(), encoding='utf-8')):   # betik sys.stdout.reconfigure cagirabilir
            exec(compile(s[:j], yol, 'exec'), G)
            ef0, koy0, SR, FPS = G['ef'], G['koy'], G['SR'], G['FPS']

            def koy(B, x, t, *a, **k):
                if su:
                    n, f = su[-1]; f = HEDEF.get((n, f), f); e = zarf(np.asarray(x, float), SR // 200)
                    if e.max() > 0 and a: OL.append((n, f, int(t * SR), np.asarray(x, float) * float(a[0])))
                    if e.max() > 0:
                        T.setdefault(n, []).append((f / FPS, t + int(np.argmax(e > (.5 if n in POF else .35) * e.max())) / 200 - f / FPS))
                return koy0(B, x, t, *a, **k)

            def ef(n, f, *a, **k):
                su.append((n, f))
                try:
                    return ef0(n, f, *a, **k)
                finally:
                    su.pop()
            G['koy'], G['ef'] = koy, ef
            exec(compile('\n' * s[:j].count('\n') + s[j:], yol, 'exec'), G)
    except _Dur:
        pass
    finally:
        wave.open, subprocess.run = asil_ac, asil_kos
    gec = 0; tum = 0; satir = []
    for n, v in T.items():
        tur = 'ortam' if n in DALGA else 'surtme' if any(q in n for q in SURTME) else 'temas'
        g = [z for z in v if z[1] > (9 if tur == 'ortam' else .25 if tur == 'surtme' else SINIR)]; tum += len(v); gec += len(g)
        if g or hepsi:
            satir.append((-max(z[1] for z in v), '  %-5s %-20s %3d kez, %3d gec · %.2f-%.2f sn sonra · sn: %s' % (
                'GEC' if g else 'ok', n, len(v), len(g), min(z[1] for z in v), max(z[1] for z in v), ' '.join('%.1f' % z[0] for z in (g or v)[:8]))))
    print('%s  %s: %d efektin %d\'i resimden gec duyuluyor' % ('KALDI' if gec else 'GECTI', os.path.basename(yol), tum, gec))
    for _, q in sorted(satir):
        print(q)
    if kayit and kayit[-1].v and kayit[-1].p.get('en') == 2 and OL:
        v = np.frombuffer(kayit[-1].v, np.int16).reshape(-1, kayit[-1].p.get('kanal', 1)).mean(1) / 32768; D = duyulur(OL, v, SR); alt = sum(z[1] < ESIK_DB for q in D.values() for z in q)
        print('%s  %d efektin %d\'i muzigin ya da ortamin altinda kaliyor (duyulmaz)' % ('ALTTA' if alt else 'DUYULUYOR', sum(map(len, D.values())), alt))
        for n, q in sorted(D.items(), key=lambda t: -sum(z[1] < ESIK_DB for z in t[1])):
            k = [z for z in q if z[1] < ESIK_DB]
            if (k and n not in DALGA) or hepsi: print('  %-8s %-20s %3d kez, %3d altta · ortanca %+.0f dB · sn: %s' % ('altta' if k else 'duyulur', n, len(q), len(k), float(np.median([z[1] for z in q])), ' '.join('%.1f' % (z[0] / FPS) for z in (k or q)[:10])))
    if gec:
        print('  -> python %s uygula %s' % (os.path.basename(__file__), os.path.basename(yol)))
    return 1 if gec else 0


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a) == 2 and a[0] == 'uygula':
        uygula(os.path.abspath(a[1]))
    elif len(a) == 2 and a[0] == 'olc':
        sys.exit(olc(a[1], '--hepsi' in sys.argv))
    else:
        print(__doc__)
