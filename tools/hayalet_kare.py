#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""hayalet_kare.py - kukla filmde tek kare yari saydam kalan karakter var mi? (cizmeden, sahne verisinden)

  python hayalet_kare.py <sahne.py> [--bas 0 --son 1900] [--resim film.mp4 cikti.jpg] [--kay KARE,MIKTAR]

Neden: hareket bulanikligi icin bir kare birkac ara andan ortalanir. Karakterin poz kuklasi tam o karede degisirse
(duran -> kosan) ara anlarin yarisinda yoktur ve toplam kare sayisina bolununce o karede hayalet gibi gorunur.
Pamuk Kucak'ta yavru ordek 35,3 ve 39,3. saniyelerde boyleydi; donukluk ve sicrama denetimi gormedi (2026-12-24).
Cozum: katman toplamini ara kare sayisina degil, kuklanin GORUNDUGU ara kare sayisina bol; o parcayi yeniden ciz.
Uzun gecis: kukla bir resimden obur resme (uyanik -> uyur) 6 kareden uzun surede erirse kulagi ve gozu cift gorunur; o da listelenir
(ilk uc filmde bes yerde 7-9 kare surdu). Cozum: gecis en cok 3 kare, gozler kapaliyken.
Cozulme: iki poz ayri kukla olarak ust uste cizilip saydamlikla degistirilirse (op 0-1 arasi) iki bas, iki goz gorunur; 2 kareden uzunu listelenir ve KALIR
(Mavi Boncuk'ta 20 poz degisiminde dorder kareydi, arac gormuyordu). Cozum: eski poz yenisine dogru egilir, tek karede yerini birakir, yenisi oradan dogrulur.
Sinir: ayni kuklanin sekil degistirmesini (ornek: ip, kuyruk) gormez; o karelere gozle bakilir.
--resim: isaretli kareleri komsulariyla yan yana koyar; kucuk ve hizli seyler (yaprak, bocek) goze carpmaz, karar gozle.
--kay 1758,42: filmden kesilen bolum varsa (1758'den sonraki sahne karesi filmde 42 kare erkendedir).
Cikis kodu: 0 yok, 1 bakilacak kare var, 2 okunamadi, 3 cozulme var (duzeltilmeden sunulmaz).
"""
import argparse, importlib.util, os, sys


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('sahne'); ap.add_argument('--bas', type=int, default=0); ap.add_argument('--son', type=int, default=2400); ap.add_argument('--resim', nargs=2); ap.add_argument('--kay')
    a = ap.parse_args()
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    p = os.path.abspath(a.sahne); d = os.path.dirname(p); sys.path.insert(0, d); eski = os.getcwd(); os.chdir(d); sys.argv = [p]
    try:
        sp = importlib.util.spec_from_file_location(os.path.splitext(os.path.basename(p))[0], p); M = importlib.util.module_from_spec(sp); sys.modules[sp.name] = M; sp.loader.exec_module(M); cekim = M.cekim
    except Exception as e:
        print('OKUNAMADI:', type(e).__name__, str(e)[:160]); return 2
    kay_ = open(p, encoding='utf-8').read()
    ara = 'cekim(g' in kay_; UZ = {}   # ara: kare birkac ara andan ortalaniyor mu
    KES = sorted({int(k) for k in getattr(M, 'KES', [])}); yer = "o['psub']" not in kay_   # yer: katmanlar sirayla (indeksle) toplaniyor

    def kim(o):
        s, r = {}, []
        for x in o['L']:
            i = id(x['k']); j = s.get(i, 0); s[i] = j + 1; r.append((i, j, getattr(x['k'], 'ad', None) or type(x['k']).__name__))
        return r
    bul = []; son = 0; onceki = None; SY = {}   # SY: yari saydam cizilen kuklalar (kukla: gozu olan ya da 'kt' katmani)
    def kuklami(x):
        if x.get('t') == 'kt': return True
        try: E = getattr(x['k'], 'EYES', None)
        except Exception: E = None
        return bool(E)
    def bak(f, o, K):   # f karesinin ara anlarinda kukla listesi ayni mi?
        if o.get('psub', 3) < 2: return
        lo = max([k for k in KES if k <= f] + [int(o.get('b', 0))]); hi = min([k for k in KES if k > f] or [a.son]) - .02
        for g in (max(lo, f - .2), min(hi, f + .2)):
            if g == f: continue
            try: G = kim(cekim(g))
            except Exception: continue
            ek = [K[j][2] for j in range(len(K)) if (K[j][:2] != G[j][:2] if yer and j < len(G) else K[j][:2] not in {q[:2] for q in G})]
            if ek: bul.append((f, sorted(set(ek)))); return
    for f in range(a.bas, a.son):
        try: o = cekim(f)
        except Exception: break
        son = f; K = kim(o)   # liste yalniz degistigi karenin iki yaninda sinanir: kare basina tek cagri, hizli
        if ara and onceki and [q[:2] for q in K] != [q[:2] for q in onceki[1]]: bak(f - 1, *onceki); bak(f, o, K)
        onceki = (o, K)
        for x, q in zip(o['L'], K):
            v = x.get('op')
            if isinstance(v, (int, float)) and .08 < v < .92 and kuklami(x): SY.setdefault((q[0], q[1], q[2]), []).append(f)
            for n in ('state', 'st', 'kap'):
                v = (x.get('p') or {}).get(n)
                if isinstance(v, (int, float)) and .10 < v % 1 < .90: UZ.setdefault((q[0], q[1], q[2], n), []).append(f)
    os.chdir(eski); ad = os.path.basename(p)
    uz = []
    for (_, _, kl, n), F in UZ.items():
        b = F[0]; s_ = b
        for x in F[1:] + [10 ** 9]:
            if x > s_ + 1:
                if s_ - b + 1 >= 6: uz.append((b, s_ - b + 1, kl, n))
                b = x
            s_ = x
    F = sorted({f for q in SY.values() for f in q}); COZ = []
    for f in F:
        if COZ and f <= COZ[-1][1] + 2: COZ[-1][1] = f
        else: COZ.append([f, f])
    # tek basina solarak giren ya da cikan sey (yaninda ayni anda degisen ikinci kukla yok) cozulme degildir
    COZ = [(a_, b_) for a_, b_ in COZ if b_ - a_ >= 2 and len({k for k, q in SY.items() if any(a_ <= f <= b_ for f in q)}) >= 2]
    print(f"{'KALDI' if COZ else 'BAK  ' if bul else 'GECTI'}  {ad}: {son + 1 - a.bas} karede {len(bul)} poz degisimi ara karelerin yalniz bir bolumunde")
    kay = tuple(int(v) for v in a.kay.split(',')) if a.kay else (10 ** 9, 0)
    for f, k in bul: print(f'  kare {f:5d}  {(f - (kay[1] if f >= kay[0] else 0)) / 30:6.2f} sn  {", ".join(k)}')
    for f, u, kl, n in sorted(uz): print(f'  kare {f:5d}  {(f - (kay[1] if f >= kay[0] else 0)) / 30:6.2f} sn  {kl}: {n} gecisi {u} kare suruyor, iki resim ust uste kaliyor mu bak (kulak, goz)')
    for a_, b_ in COZ: print(f'  kare {a_:5d}  {(a_ - (kay[1] if a_ >= kay[0] else 0)) / 30:6.2f} sn  iki poz {b_ - a_ + 1} kare ust uste ciziliyor (cift bas, cift goz): cozulme yerine tek karede degistir')
    if bul and a.resim:
        import cv2, numpy as np
        c = cv2.VideoCapture(a.resim[0]); R = []
        for f, _ in bul[:24]:
            s = []
            for g in (f - 1, f, f + 1):
                c.set(1, max(0, g - (kay[1] if f >= kay[0] else 0))); ok, q = c.read()
                q = cv2.resize(q, (200, 356), interpolation=cv2.INTER_AREA) if ok else np.zeros((356, 200, 3), np.uint8); cv2.putText(q, str(g), (5, 20), 0, .6, (0, 0, 0), 4); cv2.putText(q, str(g), (5, 20), 0, .6, (0, 255, 255) if g == f else (255, 255, 255), 2); s.append(q)
            R.append(np.hstack(s + [np.zeros((356, 12, 3), np.uint8)]))
        while len(R) % 3: R.append(np.zeros_like(R[0]))
        cv2.imwrite(a.resim[1], np.vstack([np.hstack(R[i:i + 3]) for i in range(0, len(R), 3)]), [cv2.IMWRITE_JPEG_QUALITY, 86])
    return 3 if COZ else 1 if bul or uz else 0


if __name__ == '__main__':
    sys.exit(main())
