#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""sicrama_denetim.py film.mp4 [--serit KLASOR] [--kat 3.5] [--en-cok 24]

Bitmis filmde TEK KARELIK SICRAMALARI arar: duruslar arasi gecissiz poz degisimi,
bir karede yer degistiren ya da 2-4 karede kaybolan nesne.
Yarim saniyelik kontak sayfasi bunlari gostermez (Karga ile Keci 2: 4 kusur kacti).

Nasil: kareler kucultulur, ardisik kare farkindan "degisen alan" yuzdesi cikar.
  kesme   = karenin yarisindan cogu degisir (sayilmaz)
  SICRAMA = tek karede, cevresindeki karelerin en az 3,5 kati alan degisir (poz ya da nesne atlamasi)
  HIZLI   = 3-10 kare boyunca karenin %15'inden cogu degisir (dusus, firlama, carpma: okunuyor mu?)
  BENZER  = kesmenin iki yani ayni yer, yalniz kadraj biraz kaymis (olcek 0,8-1,25 kat): izleyen takilma sanir.
            Ya kamerayi kaydir ya kadraji belirgin degistir (en az 1,35 kat yakin/uzak, baska aci). 2026-12-23'te eklendi:
            Pamuk Kucak'ta 32. sn'de kamera ayni yigina bakarken ucte bir kadraj ziplamisti, kimse fark etmemisti.
Cikti bir BAKILACAKLAR listesidir; GECTI/KALDI demez. --serit verilirse her an icin
1 kare arayla 13 karelik serit yazar; her serite gozle bakilir.
Cikis kodu: 0 (liste bos), 1 (bakilacak an var).
"""
import sys, subprocess, argparse, os
import numpy as np

W, H = 135, 240


def kareler(film):
    p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', film, '-vf', 'scale=%d:%d,format=gray' % (W, H),
                        '-f', 'rawvideo', '-'], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8)
    return a[:len(a) // (W * H) * W * H].reshape(-1, H, W).astype(np.int16)


def fps_oku(film):
    p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate',
                        '-of', 'csv=p=0', film], capture_output=True, text=True)
    a, b = (p.stdout.strip().split('/') + ['1'])[:2]
    return float(a) / float(b)


def bul(film, kat=3.5):
    """Iki tur an dondurur: 'sicrama' (1-2 karelik ani degisim) ve 'hizli' (3-10 karede cok buyuk degisim)."""
    f = kareler(film)
    alan = np.zeros(len(f))
    for n in range(1, len(f)):
        alan[n] = (np.abs(f[n] - f[n - 1]) > 24).mean()
    kesme = alan > 0.45
    olay = []
    for n in range(2, len(f) - 2):
        if kesme[n] or alan[n] < 0.04:
            continue
        once = [alan[k] for k in range(max(1, n - 8), n - 1) if not kesme[k]]
        sonra = [alan[k] for k in range(n + 2, min(len(f), n + 9)) if not kesme[k]]
        if len(once) < 4 or len(sonra) < 4:      # kesmenin hemen yani: sahne girisi, sayma
            continue
        taban = max(np.median(once), np.median(sonra), 0.004)
        yan = max(alan[n - 1] if not kesme[n - 1] else 0, alan[n + 1] if not kesme[n + 1] else 0)
        if alan[n] >= kat * taban and yan < 0.6 * alan[n]:
            olay.append({'tur': 'sicrama', 'ilk': n, 'son': n, 'alan': alan[n], 'kat': alan[n] / taban})
    n = 1
    while n < len(f):                             # hizli olay: 3-10 kare boyunca karenin %15'inden cogu degisir
        if alan[n] >= 0.15 and not kesme[n]:
            m = n
            while m + 1 < len(f) and alan[m + 1] >= 0.15 and not kesme[m + 1]:
                m += 1
            if 3 <= m - n + 1 <= 10:
                olay.append({'tur': 'hizli', 'ilk': n, 'son': m, 'alan': alan[n:m + 1].max(), 'kat': 0})
            n = m + 1
        else:
            n += 1
    olay += benzer_kesme(film, [n for n in range(2, len(f) - 1) if (kesme[n] or alan[n] > 0.12) and max(alan[n - 1], alan[n + 1]) < 0.6 * alan[n]])   # yan kareler sakin: hizli kaydirma degil, kesme
    return olay, len(f)


def benzer_kesme(film, anlar, w=270, h=480):
    """anlar: kesme ya da sicrama kareleri. Iki yanindaki kareyi ust uste oturtur; ayni arka plan biraz kaymissa dondurur."""
    try:
        import cv2
    except ImportError:
        return []
    if not anlar:
        return []
    no = sorted({k for n in anlar for k in (n - 1, n)})
    sec = '+'.join('eq(n\\,%d)' % k for k in no)
    ham = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', film, '-vf', "select='%s',scale=%d:%d,format=gray" % (sec.replace('\\\\', '\\'), w, h),
                          '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], capture_output=True).stdout
    a = np.frombuffer(ham, np.uint8)
    a = a[:len(a) // (w * h) * w * h].reshape(-1, h, w)
    if len(a) != len(no):
        return []
    K = dict(zip(no, a))
    orb, es = cv2.ORB_create(1200, fastThreshold=7), cv2.BFMatcher(cv2.NORM_HAMMING)
    cik = []
    for n in anlar:
        (k1, d1), (k2, d2) = orb.detectAndCompute(K[n - 1], None), orb.detectAndCompute(K[n], None)
        if d1 is None or d2 is None or len(k1) < 40 or len(k2) < 40:
            continue
        c = [m[0] for m in es.knnMatch(d1, d2, k=2) if len(m) == 2 and m[0].distance < 0.75 * m[1].distance]
        if len(c) < 25:
            continue
        M, i = cv2.estimateAffinePartial2D(np.float32([k1[m.queryIdx].pt for m in c]), np.float32([k2[m.trainIdx].pt for m in c]), ransacReprojThreshold=3)
        if M is None:
            continue
        olc = float(np.hypot(M[0, 0], M[1, 0]))
        kay = np.float32([w / 2, h / 2])
        kay = M[:, :2] @ kay + M[:, 2] - kay
        yol = float(np.hypot(*kay) / w)
        if i.sum() >= 25 and i.mean() >= 0.4 and 0.8 <= olc <= 1.25 and 0.03 < yol <= 0.45:   # 0,45'ten cok kayan zaten baska kadraj
            cik.append({'tur': 'benzer', 'ilk': n, 'son': n, 'olcek': olc, 'kay': yol, 'tutan': int(i.sum())})
    return cik


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('film'); ap.add_argument('--serit'); ap.add_argument('--kat', type=float, default=3.5)
    ap.add_argument('--en-cok', type=int, default=24)
    a = ap.parse_args()
    fps = fps_oku(a.film)
    olay, n = bul(a.film, a.kat)
    gos = sorted(olay, key=lambda o: o['ilk'])[:a.en_cok]
    ns, nb = (sum(o['tur'] == t for o in gos) for t in ('sicrama', 'benzer'))
    print('%s  %d kare  %.0f fps  bakilacak an: %d (tek karelik sicrama %d, cok hizli olay %d, benzer kadraja kesme %d)'
          % (os.path.basename(a.film), n, fps, len(gos), ns, len(gos) - ns - nb, nb))
    for o in gos:
        if o['tur'] == 'sicrama':
            print('  SICRAMA %6.2f sn  kare %4d       alan %%%4.1f  cevresinin %.0f kati' % (o['ilk'] / fps, o['ilk'], 100 * o['alan'], o['kat']))
        elif o['tur'] == 'benzer':
            print('  BENZER  %6.2f sn  kare %4d       ayni yer, kadraj %%%.0f kaymis, olcek %.2f kat (%d nokta tuttu)' % (o['ilk'] / fps, o['ilk'], 100 * o['kay'], o['olcek'], o['tutan']))
            print('                   poz ayniysa kesme yerine 20-24 karelik kaydirma; poz degistiyse ikinci plan 1,5 kat yakindan girip acilsin. "Eskiden de vardi" gerekce degil.')
        else:
            print('  HIZLI   %6.2f sn  kare %4d-%-4d  %d karede  alan %%%4.1f  (okunuyor mu?)'
                  % (o['ilk'] / fps, o['ilk'], o['son'], o['son'] - o['ilk'] + 1, 100 * o['alan']))
    if a.serit and gos:
        os.makedirs(a.serit, exist_ok=True)
        for o in gos:
            s = max(0, o['ilk'] - 5)
            cik = os.path.join(a.serit, '%s_%04d.jpg' % (o['tur'], o['ilk']))
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', '%.4f' % (s / fps), '-t', '%.4f' % (13 / fps + .01),
                            '-i', a.film, '-vf', 'scale=120:-1,tile=13x1', '-frames:v', '1', '-q:v', '3', cik])
        print('seritler:', a.serit, '(her biri 13 kare, 1 kare arayla; ortadaki sicrama ani)')
    sys.exit(1 if gos else 0)


if __name__ == '__main__':
    main()
