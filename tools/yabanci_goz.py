#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""yabanci_goz.py - hikayeyi bilmeyen biri filmi anliyor mu? Kare sayfasi + kesme sayfasi + soru kagidi hazirlar, yaniti denetler.

  python yabanci_goz.py hazirla film.mp4 --cikti qc/yabanci          bitmis film
  python yabanci_goz.py hazirla --kareler kareler/ --cikti qc/yabanci  FILM CIZILMEDEN ONCE: her cekimin bir karesi (ad sirasiyla)
  python yabanci_goz.py denetle qc/yabanci/YANIT.json [--film film.mp4]

Yaniti kim verir: hikayeyi, senaryoyu ve klasoru GORMEMIS yeni bir ajan ya da Gemini. SORU.md aynen verilir, hikaye anlatilmaz.
KALDI: istek 4 sn'den gec belli; anlasilmayan yer, aciklamasiz kesme ya da cizim hatasi var; hikaye bittikten sonra 8 sn'den cok suruyor.
Bilerek yapilan sey icin o maddeye "karar": "bilerek: neden" yazilir, satir BAK olur.  Cikis kodu 1 KALDI, 2 BAK, 0 temiz.
Neden var: ilk alti filmde uc yabanci, bizimkilerde istegi ortalama 14. sn'de, cok izlenen benzerlerinde 2. sn'de anladi; altisinin da son merak
sahnesini "ilgisiz" buldu. 27 cizim kusurunun 11'i kesmede birden degisen esya ya da oyuncuydu. Tek kareye bakan denetim bunu goremez (2026-12-24).
Ne soylemez: "istek erken belli" izlenme sozu degildir. 22 cift gercek filmde (ayni kanal, en az 5 kat izlenme farki) tutani ayirmadi (9'a 11); en iyi
ayiran soru "arkadasina gonderir misin" oldu (16'ya 5). Bu yuzden gonderirim_1_10 de sorulur; o da ipucudur, kanit degil (2026-12-24).
"""
import hashlib, argparse, glob, json, os, subprocess as S, sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np
YZ = lambda n: ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', n)
SABLON = dict(okuyan='', hikayeyi_biliyor=False, kahraman='', istek='', istek_belli_sn=None, ilk_olay_sn=None, birakirim_sn=None, birakma_nedeni='', hikaye='', hikaye_bitti_sn=None, en_iyi_an_sn=None,
              anlasilmayan=[dict(sn=0, ne='')], kesme=[dict(sn=0, ne_degisti='', nedeni_goruluyor=False)], cizim_hatasi=[dict(sn=0, ne='')], arkadasa_tek_cumle='', gonderirim_1_10=None, sonda_ne_sasirtti='', merak_1_10=None)


def kareler(film, w=195, h=347):
    o = json.loads(S.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate:format=duration', '-of', 'json', film], capture_output=True, text=True).stdout); s = o['streams'][0]
    if s['width'] > s['height']: w, h = 384, 216
    a, b = s['r_frame_rate'].split('/'); r = S.run(['ffmpeg', '-v', 'error', '-i', film, '-an', '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, h, w, 3), float(a) / float(b), w, h


def kesme_bul(a, fps):
    k = a[:, ::6, ::6].astype(np.int16); d = np.r_[0, np.abs(k[1:] - k[:-1]).mean((1, 2, 3))]; K = []
    for i in range(1, len(d)):
        kom = np.r_[d[max(1, i - 6):i], d[i + 1:i + 7]]
        if d[i] > 9 and d[i] > 3 * np.median(kom) + 3 and (not K or i - K[-1] > .25 * fps): K.append(i)
    return K


def sayfa(R, sut, y, bosluk=4):
    w, h = R[0][1].size; sat = -(-len(R) // sut); k = Image.new('RGB', (sut * (w + bosluk), sat * (h + 24)), 'white'); d = ImageDraw.Draw(k)
    for i, (ad, im) in enumerate(R): x, u = i % sut * (w + bosluk), i // sut * (h + 24); d.text((x + 2, u + 2), ad, fill='#b00000', font=YZ(17)); k.paste(im, (x, u + 24))
    k.save(y, quality=88); return y


def hazirla(a):
    os.makedirs(a.cikti, exist_ok=True); [os.remove(x) for x in glob.glob(os.path.join(a.cikti, 'yg_*.jpg'))]; Y = []
    if a.kareler:
        F = sorted(x for x in glob.glob(os.path.join(a.kareler, '*')) if x.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))); R = []
        for i, f in enumerate(F): im = Image.open(f).convert('RGB'); im.thumbnail((300, 520)); R.append((f'kare {i + 1}', im))
        for p in range(0, len(R), 10): Y.append(sayfa(R[p:p + 10], 5, os.path.join(a.cikti, f'yg_kareler_{p // 10 + 1}.jpg')))
        bilgi = f'{len(F)} kare var, sirayla. "sn" yazan yerlere kare numarasini yaz.'
    else:
        v, fps, w, h = kareler(a.film); n = len(v); sut = 8 if h > w else 4; R = [(f'{t} sn', Image.fromarray(v[min(n - 1, int(t * fps))])) for t in range(int(n / fps) + 1) if t * fps < n]
        for p in range(0, len(R), sut * 3): Y.append(sayfa(R[p:p + sut * 3], sut, os.path.join(a.cikti, f'yg_kareler_{p // (sut * 3) + 1}.jpg')))
        C = []
        for i in kesme_bul(v, fps): q = Image.new('RGB', (2 * w + 6, h), '#b00000'); q.paste(Image.fromarray(v[max(0, i - 2)]), (0, 0)); q.paste(Image.fromarray(v[min(n - 1, i + 1)]), (w + 6, 0)); C.append((f'{i / fps:.1f} sn: kesmeden once | sonra', q))
        for p in range(0, len(C), 8): Y.append(sayfa(C[p:p + 8], 4 if h > w else 2, os.path.join(a.cikti, f'yg_kesmeler_{p // 8 + 1}.jpg'), 14))
        bilgi = f'Film {n / fps:.0f} saniye, saniyede bir kare var. yg_kesmeler sayfalarinda her kesmenin hemen oncesi ve sonrasi yan yana ({len(C)} kesme).'
    s = f"""Bu kisa filmi ilk kez goruyorsun. Telefonda kaydirarak izleyen, bu diziyi hic duymamis bir yabancisin. Hikayeyi kimseye sorma, klasordeki baska dosyaya ve hafiza notlarina bakma; yalniz su resimlerden anladigini yaz. Kibar olma, bos ovgu yazma.

Resimler (sirayla ac):
""" + '\n'.join(os.path.abspath(x).replace('\\', '/') for x in Y) + f"""

{bilgi}

Yaniti asagidaki JSON bicimiyle ver. Listeler bos kalabilir ama once her kesmeye tek tek bak.
- istek: kahraman ne istiyor ya da derdi ne; istek_belli_sn: bunu ILK anladigin saniye.
- birakirim_sn: parmaginin kaydiracagi ilk saniye (sonuna kadar izlersen null).
- hikaye: ne oldu, neden oldu (3 cumle). hikaye_bitti_sn: hikayenin senin icin bittigi saniye.
- anlasilmayan: nedenini ya da ne oldugunu anlamadigin her yer.
- kesme: kesmede birden beliren, kaybolan, yer, boy, poz ya da isik degistiren oyuncu ve esya. nedeni_goruluyor: filmde gosteriliyor mu?
- cizim_hatasi: havada duran, kayan, bacagi eksik, saydam, yuzu bozuk, cift gorunen her sey.
- arkadasa_tek_cumle: bu filmi arkadasina tek cumleyle anlat. gonderirim_1_10: onu gercekten bir arkadasina gonderir miydin. sonda_ne_sasirtti: sonunda beklemedigin sey neydi (yoksa bos birak). merak_1_10: devamini ne kadar merak ettin.

""" + json.dumps(SABLON, ensure_ascii=False, indent=1) + '\n'
    if a.film: json.dump(dict(film=os.path.abspath(a.film), iz=iz(a.film)), open(os.path.join(a.cikti, 'FILM.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    open(os.path.join(a.cikti, 'SORU.md'), 'w', encoding='utf-8').write(s); print('\n'.join(Y)); print('Soru kagidi:', os.path.join(a.cikti, 'SORU.md'), '\nYanit YANIT.json olarak ayni klasore yazilir, sonra: yabanci_goz.py denetle')


def iz(f):                                                            # filmin parmak izi: tarih degil icerik (YANIT.json'a karar yazinca tarih yenileniyordu, eski yanit yeni filme sayiliyordu; 2026-12-24)
    h = hashlib.sha1(str(os.path.getsize(f)).encode()); g = open(f, 'rb'); h.update(g.read(1 << 22)); g.seek(max(0, os.path.getsize(f) - (1 << 20))); h.update(g.read()); g.close(); return h.hexdigest()[:16]


def denetle(a):
    R = []; o = json.load(open(a.yanit, encoding='utf-8-sig')); o = o if isinstance(o, list) else [o]
    kf = os.path.join(os.path.dirname(os.path.abspath(a.yanit)), 'FILM.json'); k = json.load(open(kf, encoding='utf-8')) if os.path.exists(kf) else {}
    eski = bool(a.film) and (k['iz'] != iz(a.film) if k.get('iz') else os.path.getmtime(a.yanit) < os.path.getmtime(a.film))
    if eski: R.append(('KALDI', 'yanit onceki surume ait: yeni surumu yeniden okut (hazirla, sonra yeni YANIT.json)'))
    sure = float(S.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.film], capture_output=True, text=True).stdout or 0) if a.film else None
    for c in o:
        kim = c.get('okuyan') or '?'; ek = [x for x in ('kahraman', 'istek', 'hikaye', 'arkadasa_tek_cumle') if not str(c.get(x) or '').strip()]
        if ek: R.append(('KALDI', f'{kim}: bos birakilmis: ' + ', '.join(ek)))
        if c.get('hikayeyi_biliyor'): R.append(('KALDI', f'{kim}: hikayeyi biliyormus, yabanci sayilmaz'))
        t = c.get('istek_belli_sn')
        if a.film:
            if t is None or t > 4: R.append(('KALDI', f'{kim}: kahramanin istegi {t if t is not None else "hic"}. sn\'de anlasildi (en gec 4; cok izlenen benzerlerinde 2)'))
            elif t > 2.5: R.append(('BAK', f'{kim}: istek {t}. sn\'de belli oldu, 2 sn hedeflenir'))
            b = c.get('birakirim_sn')
            if b is not None and b < 8: R.append(('BAK', f'{kim}: {b}. sn\'de kaydirirdi: {c.get("birakma_nedeni", "")[:120]}'))
            g = c.get('gonderirim_1_10')
            if g is None: R.append(('BAK', f'{kim}: gonderirim_1_10 bos: "arkadasina gonderir misin" tutan filmi en iyi ayiran soru, yanitlat'))
            elif g < 6: R.append(('BAK', f'{kim}: arkadasina gonderme istegi {g}/10' + ('' if str(c.get('sonda_ne_sasirtti') or '').strip() else ', sonda sasirtan bir sey de yok: tek cumlede anlatilan bir ters kose ara')))
            e = c.get('hikaye_bitti_sn')
            if e and sure and sure - e > 8: R.append(('KALDI', f'{kim}: hikaye {e}. sn\'de bitti, film {sure - e:.0f} sn daha suruyor: kisalt ya da sona gercek bir olay koy'))
        for ad, al in (('anlasilmayan', 'ne'), ('kesme', 'ne_degisti'), ('cizim_hatasi', 'ne')):
            for x in c.get(ad) or []:
                if not str(x.get(al) or '').strip() or (ad == 'kesme' and x.get('nedeni_goruluyor')): continue
                k = str(x.get('karar') or ''); R.append(('BAK' if k.lower().startswith('bilerek') or (eski and k.lower().startswith('gideril')) else 'KALDI', f'{kim}: {ad} {x.get("sn")}. sn: {x[al][:130]}' + (f'  [{k[:70]}]' if k else '')))
    R.sort(key=lambda r: r[0] != 'KALDI'); [print(f'{d:<6} {n}') for d, n in R]
    if not R: print('GECTI  yabanci filmi anladi')
    return 1 if any(r[0] == 'KALDI' for r in R) else 2 if R else 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q = p.add_subparsers(dest='is_', required=True)
    h = q.add_parser('hazirla'); h.add_argument('film', nargs='?'); h.add_argument('--kareler'); h.add_argument('--cikti', required=True); d = q.add_parser('denetle'); d.add_argument('yanit'); d.add_argument('--film')
    a = p.parse_args()
    if a.is_ == 'hazirla' and not (a.film or a.kareler): p.error('film ya da --kareler ver')
    sys.exit(hazirla(a) or 0 if a.is_ == 'hazirla' else denetle(a))
