#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""teslim_kapisi.py - bitmis filmin butun denetimlerini tek komutla, ayni anda calistirir ve tek sonuc yazar.

  python teslim_kapisi.py film.mp4 --cikti qc/teslim [--cekimler cekimler.json] [--ses kod/ses.py] [--sahne kod/sahne.py]
         [--kay KARE,MIKTAR] [--kutu x0,y0,x1,y1] [--ad onek] [--liste kod/out/l.txt] [--karisim kod/out/ses.wav] [--yabanci qc/yabanci/YANIT.json]

KALDI  film sunulmaz: once duzelt.   BAK  yazilan sayfaya gozle bak, kararini teslim notuna yaz.
COKTU  denetim calismadi, film olculmedi: once onu calistir (GECTI sayilmaz).
GECTI  olculen kusur yok demektir; guzel oldugunu gostermez. Sayfalara her durumda bakilir, _kor.jpg hikayeyi bilmeyen birine sorulur.
--kutu: son sahnede yanlis yer secildiyse (_kapi.jpg'deki sari kutu yeni seyin ustunde degilse) dogru yeri 0-1 orani ile ver.
--ses ve --sahne yalniz kodla cizilen kukla filmde verilir (ses vurusu, hayalet kare ve eski parca denetimi).
Eski parca: kukla duzeldikten sonra yeniden cizilmeyen parca; her parcadan 2-3 ornek kare bugunku kodla cizilip karsilastirilir (1-3 dk).
--liste/--karisim: film kendi parcalariyla ve kendi karisimiyla karsilastirilir; verilmezse kod/birlestir.sh'den kendisi bulur.
--yabanci: hikayeyi bilmeyen birinin yaniti (yabanci_goz.py hazirla / denetle). Yoksa BAK yazar.
Neden tek komut: denetimler ayri ayri dururken hep biri atlaniyordu. Ilk alti filmde siyah ara, gec gelen ses, sicrayan kesme ve
yari saydam kare teslimden sonra bulundu (2026-12-24). Sonuc <cikti>/<ad>_TESLIM.txt dosyasina da yazilir.
"""
import argparse, glob, os, re, subprocess as S, sys
from concurrent.futures import ThreadPoolExecutor as T
A = os.path.dirname(os.path.abspath(__file__)); E = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8', OPENBLAS_NUM_THREADS='2')


def k(*a, s=600):
    try: r = S.run([str(x) for x in a], capture_output=True, env=E, timeout=s)
    except S.TimeoutExpired: return 9, 'ZAMAN ASIMI'
    return r.returncode, (r.stdout + r.stderr).decode('utf-8', 'replace').strip()


def kaynak_bul(a):
    """birlestir.sh hangi parca listesini ve hangi ses karisimini kullaniyorsa onu al (eski karisimlar da ayni klasorde duruyor)"""
    for y in [x for x in (a.ses, a.sahne) if x] + ([os.path.join(os.path.dirname(os.path.abspath(a.cekimler)), 'kod', 'x')] if a.cekimler else []):
        k = os.path.dirname(os.path.abspath(y)); b = os.path.join(k, 'birlestir.sh')
        if not os.path.exists(b): continue
        m = re.search(r'-i\s+(\S+\.txt)\s+-i\s+(\S+\.wav)', open(b, encoding='utf-8', errors='replace').read())
        if not m: continue
        l, w = (os.path.join(k, 'out', q) for q in m.groups())
        if not a.liste and os.path.exists(l): a.liste = l
        if not a.karisim and os.path.exists(w): a.karisim = w
        return


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('film'); ap.add_argument('--cikti', required=True); ap.add_argument('--ad', default='film')
    for x in ('cekimler', 'ses', 'sahne', 'kay', 'kutu', 'liste', 'karisim', 'yabanci'): ap.add_argument('--' + x)
    a = ap.parse_args(); sys.stdout.reconfigure(encoding='utf-8'); os.makedirs(a.cikti, exist_ok=True)
    kaynak_bul(a)
    p = lambda s: os.path.join(a.cikti, f'{a.ad}_{s}'); arac = lambda ad, *q: k(sys.executable, os.path.join(A, ad), *q)
    sure = float(k('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.film)[1])
    yz = "drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='%{pts\\:flt}':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6"
    def serit(ad, bas, son, fps, en, sut):
        n = max(1, round((son - bas) * fps)); sat = -(-n // sut)
        return k('ffmpeg', '-v', 'error', '-y', '-i', a.film, '-vf', f"select='between(t,{bas:.3f},{son:.3f})*(isnan(prev_selected_t)+gte(t-prev_selected_t,{1 / fps - .002:.4f}))',scale={en}:-2,{yz},tile={sut}x{sat}:padding=3", '-frames:v', '1', p(ad))
    I = {'izleyici': lambda: arac('izleyici_denetim.py', a.film), 'ses': lambda: k('ffmpeg', '-hide_banner', '-nostats', '-i', a.film, '-af', 'ebur128=peak=true', '-f', 'null', '-'),
         'kodlama': lambda: arac('parca_esitle.py', a.film), 'ugultu': lambda: arac('ses_bant.py', a.film), 'sicrama': lambda: arac('sicrama_denetim.py', a.film, '--en-cok', '60', '--serit', p('sicrama')),
         'son sahne': lambda: arac('kapi_olc.py', a.film, '--resim', p('kapi.jpg'), '--serit', p('kor.jpg'), *(['--kutu', a.kutu] if a.kutu else [])), 'planlar': lambda: arac('plan_kareleri.py', a.film, p('plan'), '--ozet'),
         'hareket': lambda: arac('hareket_olc.py', a.film, '--is', '6'), 's1': lambda: serit('tum.jpg', 0, sure, 1, 200, 13), 's2': lambda: serit('bas.jpg', 0, 3, 5, 260, 8), 's3': lambda: serit('son.jpg', max(0, sure - 6), sure, 4, 260, 8)}
    I['gizli kusur'] = lambda: arac('gizli_kusur.py', a.film, *sum(([f'--{x}', getattr(a, x)] for x in ('liste', 'karisim', 'cekimler') if getattr(a, x)), []))
    if a.yabanci: I['yabanci goz'] = lambda: arac('yabanci_goz.py', 'denetle', a.yabanci, '--film', a.film)
    if a.cekimler: I['zincir'] = lambda: arac('zincir_denetim.py', 'senaryo', a.cekimler)
    if a.ses: I['ses vurusu'] = lambda: arac('ses_vurus.py', 'olc', a.ses)
    if a.sahne:   # yuklemesi uzun: uc araliga bolunur
        N = int(sure * 30) + 60; kb = ['--kay', a.kay] if a.kay else []
        for i in range(3): I[f'hayalet kare {i + 1}'] = lambda i=i: arac('hayalet_kare.py', a.sahne, '--bas', N * i // 3, '--son', N * (i + 1) // 3, *kb, '--resim', os.path.abspath(a.film), os.path.abspath(p(f'hayalet{i + 1}.jpg')))
        sk = os.path.dirname(os.path.abspath(a.sahne))
        if glob.glob(os.path.join(sk, 'out', 'p_*.mp4')): I['eski parca'] = lambda: k(sys.executable, os.path.join(A, 'parca_taze.py'), sk, os.path.splitext(os.path.basename(a.sahne))[0], '--adim', '45', '--cikti', p('taze'), s=1500)
    with T(6) as t: R = dict(zip(I, t.map(lambda f: f(), I.values())))
    O = []; kaldi = bak = 0; cokt = [x for x, (c, m_) in R.items() if c == 9 or 'Traceback (most recent call last)' in m_ or m_.startswith('HATA:') or re.search(r'^COKTU', m_, re.M)]
    def satir(durum, ad, *not_):
        nonlocal kaldi, bak
        ck = [x for x in cokt if x.startswith(ad)]
        if ck: durum = 'COKTU'; not_ = ('arac calismadi: ' + (R[ck[0]][1].splitlines() or ['bos'])[-1][-200:],)
        kaldi += durum == 'KALDI'; bak += durum == 'BAK'; O.append(f'{durum:<6} {ad:<14} ' + '\n                      '.join(n[:230] for n in not_ if n))
    L = lambda ad: R[ad][1].splitlines(); sec = lambda ad, *an: [s.strip() for s in L(ad) if any(x in s for x in an)]
    kod, m = R['izleyici']; satir('KALDI' if kod else 'BAK' if sec('izleyici', 'UYARI') else 'GECTI', 'izleyici', *(L('izleyici')[:1] + sec('izleyici', 'KALDI  ', 'UYARI')[:8]))
    s = R['ses'][1]; s = s[s.rfind('Summary'):]; g = re.search(r'I:\s+(-?[\d.]+) LUFS', s); t_ = re.search(r'Peak:\s+(-?[\d.]+) dBFS', s)
    if g and t_: lu, te = float(g[1]), float(t_[1]); satir('GECTI' if -16.5 <= lu <= -13.5 and te <= -.95 else 'KALDI', 'ses duzeyi', f'{lu} LUFS (-16...-14 arasi), tepe {te} dB (en cok -1)')
    else: satir('KALDI', 'ses duzeyi', 'ses okunamadi')
    satir('KALDI' if R['kodlama'][0] else 'GECTI', 'kodlama', *L('kodlama')[:2])
    g_ = R['gizli kusur']; satir('COKTU' if 'COKTU' in g_[1] else {0: 'GECTI', 2: 'BAK'}.get(g_[0], 'KALDI'), 'gizli kusur', *([re.sub(r'\s+', ' ', x) for x in L('gizli kusur')][:14] or ['yok']), '' if a.liste and a.karisim else 'parca listesi ya da karisim bulunamadi: film kaynagiyla karsilastirilmadi (--liste, --karisim)')
    if a.yabanci: satir({0: 'GECTI', 2: 'BAK'}.get(R['yabanci goz'][0], 'KALDI'), 'yabanci goz', *L('yabanci goz')[:12])
    else: satir('BAK', 'yabanci goz', 'hikayeyi bilmeyen kimse izlemedi: yabanci_goz.py hazirla film.mp4 --cikti qc/yabanci, yanit gelince --yabanci ile ver')
    satir('BAK' if R['ugultu'][0] or 'UYARI' in R['ugultu'][1] else 'GECTI', 'ugultu', *L('ugultu')[:4])
    ci = [x for x in sec('sicrama', 'SICRAMA', 'BENZER', 'HIZLI')]; satir('BAK' if ci else 'GECTI', 'sicrama', *(ci[:12] or ['yok']), f'serit: {p("sicrama")}*' if ci else '')
    satir('BAK' if 'UYARI' in R['hareket'][1] else 'GECTI', 'hareket', *(sec('hareket', 'UYARI') or L('hareket')[-2:-1])[:5])   # 8 iyi filmin en zayifina gore; karar kisinindir
    satir('BAK' if R['son sahne'][0] else 'GECTI', 'son sahne', *L('son sahne')[:5])
    if a.cekimler: z = sec('zincir', 'HATA'); satir('KALDI' if R['zincir'][0] else 'GECTI', 'zincir', *(z[:8] + L('zincir')[-1:]))
    else: satir('BAK', 'zincir', 'cekimler.json verilmedi: neden-sonuc denetlenmedi')
    if a.ses:
        if 'ef() ve koy() yok' in R['ses vurusu'][1]: satir('BAK', 'ses vurusu', 'bu ses betigi kukla motorununki degil, olculemedi: temas seslerinin aninda duyuldugunu kendin denetle')
        else:
            sv = L('ses vurusu'); al = [x.strip() for x in sv if x.startswith('ALTTA') or x.startswith('  altta')]   # ses var ama muzigin altinda: duyulmuyor
            satir('KALDI' if R['ses vurusu'][0] else 'BAK' if al else 'GECTI', 'ses vurusu', *([x for x in sv if x.strip() not in al][:6] + al[:6]))
    if a.sahne:
        h = [x.strip() for i in (1, 2, 3) for x in L(f'hayalet kare {i}') if x.strip().startswith('kare ')]; hk = max(R[f'hayalet kare {i}'][0] for i in (1, 2, 3))
        h.sort(key=lambda x: 'iki poz' not in x)
        satir('KALDI' if hk == 3 else 'BAK' if hk else 'GECTI', 'hayalet kare',   # 3: iki poz ust uste ciziliyor (cift bas)
              *(h[:10] or ['yok' if not hk else L('hayalet kare 1')[-1]]), f'sayfa: {p("hayalet*.jpg")}' if h else '')
        if 'eski parca' in R: satir('KALDI' if R['eski parca'][0] else 'GECTI', 'eski parca', *(sec('eski parca', 'ESKI  ', 'BAK   ')[:8] + L('eski parca')[-1:]))
        else: satir('BAK', 'eski parca', 'out/p_XXXX.mp4 yok: parcalarin bugunku kodla ayni oldugu denetlenmedi')
    for x, ad in (('s1', 'tum'), ('s2', 'bas'), ('s3', 'son')):
        if R[x][0]: satir('BAK', ad + '.jpg', 'cizilemedi: ' + R[x][1][-160:])
    if 'planlar' in cokt: satir('BAK', 'planlar', '')
    if 'ses' in cokt: satir('BAK', 'ses', '')
    son = 'KALDI: film sunulmaz' if kaldi else 'EKSIK: %d denetim calismadi, once onu calistir' % len(cokt) if cokt else ('GECTI, bakilacak %d baslik var: ' % bak + ', '.join(x[7:21].strip() for x in O if x.startswith('BAK')) if bak else 'GECTI')
    O += ['', f'SONUC  {son}  ({os.path.basename(a.film)}, {sure:.1f} sn)', f'Sirayla bak: {p("tum.jpg")} · {p("bas.jpg")} · {p("son.jpg")} · {p("plan")}', f'Hikayeyi bilmeyen birine sor: {p("kor.jpg")}  "ne oluyor, ilk sorun ne, cizim hatasi var mi, devamini ne kadar merak ettin (1-10)?"']
    m = '\n'.join(O); print(m); open(p('TESLIM.txt'), 'w', encoding='utf-8').write(m + '\n'); return 1 if kaldi else 2 if cokt else 0


if __name__ == '__main__':
    sys.exit(main())
