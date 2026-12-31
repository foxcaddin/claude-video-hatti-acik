#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""parca_esitle.py - kopyalanarak birlestirilen parcalarin ayni ayarla kodlanip kodlanmadigina bakar, ayri olani esitler.

  python parca_esitle.py kod/out              parcalari (p_????.mp4) gruplar, ayri olanlari yazar
  python parca_esitle.py kod/out --uygula     ayri olanlari cogunlugun ayariyla yeniden kodlar (asli out/esit_oncesi/ icinde kalir)
  python parca_esitle.py film.mp4             bitmis dosyada kac ayri baslik var?

Neden: "-c copy" ile birlesen mp4 yalniz ilk parcanin basligini tasir. Yamalanan parca baska crf ile yazilirsa (kare_yama 13, erime 15, sahne 17)
bilgisayarda duzgun oynar, bazi telefon ve tarayicilarda goruntu bozulur. Ilk alti filmin ucunde vardi (2026-12-24).
Yeniden kodlama yuv420p'den yuv420p'ye yapilir: renk kaymaz.
"""
import glob, hashlib, os, re, shutil, subprocess as S, sys
from concurrent.futures import ThreadPoolExecutor as T


def basliklar(f):
    """dosyadaki ayri SPS ve PPS'ler: ({sps}, {pps})"""
    b = S.run(['ffmpeg', '-v', 'error', '-i', f, '-map', '0:v:0', '-c:v', 'copy', '-bsf:v', 'h264_mp4toannexb,filter_units=pass_types=7|8', '-f', 'h264', '-'], capture_output=True).stdout
    n = [x.rstrip(b'\0') for x in re.split(b'\0\0\1', b) if x.strip(b'\0')]
    h = lambda t: frozenset(hashlib.md5(x).hexdigest()[:6] for x in n if x[0] & 31 == t)
    return h(7), h(8)


def kare(f):
    r = S.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f], capture_output=True).stdout.decode()
    return int(re.sub(r'\D', '', r) or 0)


def crf(f):
    m = re.search(rb'crf=([\d.]+)', open(f, 'rb').read()); return m[1].decode() if m else '?'


def main():
    sys.stdout.reconfigure(encoding='utf-8'); a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a) != 1: print(__doc__); return 2
    if os.path.isfile(a[0]):
        s, p = basliklar(a[0]); ok = len(s) == 1 and len(p) == 1
        print(f'{"GECTI" if ok else "KALDI"}  {os.path.basename(a[0])}: {len(s)} SPS, {len(p)} PPS' + ('' if ok else ' - parcalar farkli ayarla kodlanmis: parca_esitle.py <parca klasoru> --uygula, sonra yeniden birlestir')); return 0 if ok else 1
    L = sorted(glob.glob(os.path.join(a[0], 'p_????.mp4')))
    if not L: sys.exit('parca yok: ' + a[0])
    with T(6) as t: B = dict(zip(L, t.map(basliklar, L)))
    G = {}
    for f in L: G.setdefault(B[f], []).append(f)
    ana = max(G, key=lambda k: len(G[k])); c = crf(G[ana][0]); ayri = [f for f in L if B[f] != ana]
    print(f'{len(L)} parca, {len(G)} ayri baslik; cogunluk crf {c} ({len(G[ana])} parca)')
    for f in ayri: print(f'  AYRI  {os.path.basename(f)}  crf {crf(f)}')
    if not ayri or '--uygula' not in sys.argv: print('GECTI' if not ayri else 'KALDI: --uygula ile esitle'); return 1 if ayri else 0
    Y = os.path.join(a[0], 'esit_oncesi'); os.makedirs(Y, exist_ok=True); hata = 0

    def esitle(f):
        g = f[:-4] + '.esit.mp4'
        S.run(['ffmpeg', '-y', '-v', 'error', '-i', f, '-map', '0:v:0', '-c:v', 'libx264', '-preset', 'medium', '-crf', c, '-pix_fmt', 'yuv420p', '-threads', '4', g], check=True)
        return g, basliklar(g) == ana and kare(g) == kare(f)
    with T(3) as t: R = list(zip(ayri, t.map(esitle, ayri)))
    for f, (g, ok) in R:
        if ok: shutil.move(f, os.path.join(Y, os.path.basename(f))); os.replace(g, f); print('  esitlendi', os.path.basename(f))
        else: os.remove(g); hata += 1; print('  OLMADI   ', os.path.basename(f), '- baslik ya da kare sayisi tutmadi, elle bak')
    print('KALDI' if hata else 'GECTI: hepsi ayni ayarda, simdi yeniden birlestir'); return 1 if hata else 0


if __name__ == '__main__':
    sys.exit(main())
