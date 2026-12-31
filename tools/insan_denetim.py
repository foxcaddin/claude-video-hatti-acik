# -*- coding: utf-8 -*-
"""insan_denetim.py - render'a sonradan eklenen insanin teslim denetimi.

  python insan_denetim.py temiz.png insanli.png --ad 11 --cikti klasor [--temas x0,y0,x1,y1 ...] [--ayna x0,y0,x1,y1 ...] [--maske kisi.png] [--kamera-h 122 --boy 148,192]
  python insan_denetim.py --kapi klasor

Birinci komut klasore yazar:
  <ad>_levha.jpg  butun kisi + ayak + ust beden + ayna yakin planlari (gozle bakmak icin)
  <ad>.json       olculen temas golgesi + bos SORULAR
Sorular levhaya bakilarak "evet: ..." / "hayir: ..." / "yok" diye doldurulur. --kapi, bos ya da "hayir" yanit
ya da KALDI olcum varsa 1 doner. Oranlar 0-1, tam kareye gore. --temas: tabanin degdigi yer; verilmezse kisinin alt %6'si.
--kamera-h: ayakta duran kisinin gercek boyu olculur (yatay bakan, dikey kaydirmasiz kamera: ufuk = karenin ortasi; ayaklar gorunmeli). Birim cm.
UYARI: temas olcumu yalniz koyuluk olcer; elle cizilmis bulanik leke de GECTI alir (30.12.2026'da aldi, kullanici 'tam oturmamis' dedi). Ayak yakin planini ham uretimle yan yana koyup bak.
Gozle fark edilmeyen olcek hatasini bu yakalar: 235 cm'lik kisi iki kez 'dogal' sayilmisti (30.12.2026).
"""
import sys, os, json, glob, argparse
import cv2, numpy as np
SORU = {
 'ayna_yon': 'Aynadaki kisi dogru yuzunu mu gosteriyor (aynaya donukse yuzu, arkasi donukse sirti)?',
 'ayna_es': 'Yansimanin giysi rengi, sac, durus, adim ve elindeki esya gercek kisiyle ayni mi?',
 'cam': 'El, kol ya da esya kapali camin, kapagin, mobilyanin icinden gecmiyor mu?',
 'temas': 'Ayak ya da govde basiyor mu: golge tabanin bicimini izliyor mu (bulanik leke degil), taban ile zemin arasinda bosluk yok mu, kumas cokuyor mu?',
 'cift': 'Iki ayakkabi / corap ayni renk ve bicimde mi, marka izi yok mu?',
 'isik': 'Kisinin parlakligi ve rengi bulundugu yerin isigiyla ayni mi (pencere onunde sirt golgede)?',
 'beden': 'El, parmak, yuz ve bacaklar dogal mi, elin yaptigi is belli mi?',
 'cakisma': 'Bas ya da el, arkadaki / ondeki lamba ve cizgilerle kotu cakismiyor mu?',
 'kenar': 'Kenarda hale, artik parca, siyah leke, ton cizgisi yok mu?',
}
oku = lambda p, f=1: cv2.imdecode(np.fromfile(p, np.uint8), f)
def yaz(p, i): cv2.imencode('.jpg', i, [1, 92])[1].tofile(p)
def kutu(s): return [float(x) for x in s.split(',')]
def kes(i, b, H, ad):
    h, w = i.shape[:2]; x0, y0, x1, y1 = [min(max(v, 0), 1) for v in b]
    c = i[int(y0*h):max(int(y1*h), int(y0*h)+2), int(x0*w):max(int(x1*w), int(x0*w)+2)]; o = H/c.shape[0]
    c = cv2.resize(c, None, fx=o, fy=o, interpolation=cv2.INTER_AREA if o < 1 else cv2.INTER_CUBIC)
    return cv2.putText(c, ad, (6, 24), 0, .7, (0, 255, 255), 2, 16)
def olc(a):
    A, B = oku(a.temiz), oku(a.insanli); assert A.shape == B.shape, 'kareler ayni boyda degil'
    h, w = A.shape[:2]; os.makedirs(a.cikti, exist_ok=True)
    if a.maske: m = oku(a.maske, 0) > 127
    else:
        print('UYARI: --maske yok, golge kisi sanilabilir; olcum guvenilmez')
        d = cv2.GaussianBlur(np.abs(A.astype(np.float32)-B).max(2), (0, 0), 2) > 16
        n, l, s, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(d.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9)))); m = l == 1+int(s[1:, 4].argmax())
    ys, xs = np.where(m); b = [xs.min()/w, ys.min()/h, (xs.max()+1)/w, (ys.max()+1)/h]; bw, bh = b[2]-b[0], b[3]-b[1]
    gA, gB = [cv2.GaussianBlur(cv2.cvtColor(z, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 2) for z in (A, B)]
    T = [kutu(t) for t in a.temas] or [[b[0], b[3]-bh*.06, b[2], b[3]+bh*.012]]; R = []; H_ = (ys.max()-ys.min())
    for t in T:                                    # tabanin hemen alti: kisi maskesinin dibinden asagi ince serit
        x0, y0, x1, y1 = int(t[0]*w), int(t[1]*h), int(t[2]*w), int(t[3]*h); v = []; k = max(3, int(H_*.008))
        for x in range(max(x0, 0), min(x1, w), 2):
            c = np.where(m[max(y0, 0):min(y1, h), x])[0]
            if len(c):
                y = max(y0, 0)+c.max()+3
                if y+k < h: v.append(gB[y:y+k, x].mean()/(gA[y:y+k, x].mean()+1))
        koyu = 1-float(np.percentile(v, 35)) if len(v) > 5 else None; R.append(dict(yer=t, koyulasma=None if koyu is None else round(koyu, 3), sonuc='BAKILAMADI' if koyu is None else 'GECTI' if koyu >= a.esik else 'KALDI'))
    s = [kes(B, [b[0]-bw*.15, b[1]-bh*.04, b[2]+bw*.15, b[3]+bh*.05], 900, a.ad+' butun'), kes(B, [b[0]-bw*.05, b[1]-bh*.02, b[2]+bw*.05, b[1]+bh*.45], 900, 'ust beden')]
    s += [kes(B, [t[0]-.03, t[1]-.05, t[2]+.03, t[3]+.03], 900, 'temas') for t in T]+[kes(B, kutu(t), 900, 'ayna') for t in a.ayna]
    s = [c if c.shape[1] <= 1300 else cv2.resize(c, (1300, int(c.shape[0]*1300/c.shape[1]))) for c in s]
    yaz(f'{a.cikti}/{a.ad}_levha.jpg', np.hstack([cv2.copyMakeBorder(c, 0, 900-c.shape[0], 0, 4, 0) for c in s]))
    boy = None
    if a.kamera_h and ys.max() > h/2+5:            # boy = kamera yuksekligi * (ayak - bas) / (ayak - ufuk)
        cm = a.kamera_h*(ys.max()-ys.min())/(ys.max()-h/2); lo, hi = kutu(a.boy); boy = dict(cm=round(float(cm)), aralik=[lo, hi], sonuc='GECTI' if lo <= cm <= hi else 'KALDI')
    p = f'{a.cikti}/{a.ad}.json'; y = {k: '' for k in SORU}
    if not a.ayna: y['ayna_yon'] = y['ayna_es'] = 'yok'
    json.dump(dict(kare=a.ad, dosya=a.insanli, zaman=os.path.getmtime(a.insanli), temas=R, boy=boy, sorular=SORU, yanit=y), open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(a.ad, 'temas', [(r['koyulasma'], r['sonuc']) for r in R], *(['boy', boy['cm'], boy['sonuc']] if boy else []), '-> levhaya bak, yanitlari doldur')
def kapi(k):
    kotu = 0; L = [p for p in sorted(glob.glob(k+'/*.json'))]
    for p in L:
        j = json.load(open(p, encoding='utf-8')); h = []
        if not os.path.exists(j['dosya']) or abs(os.path.getmtime(j['dosya'])-j['zaman']) > 1: h.append('kare denetimden sonra degismis')
        h += [f"temas golgesi {r['koyulasma']}" for r in j['temas'] if r['sonuc'] == 'KALDI' and not j['yanit']['temas'].startswith('evet: ')]
        if (j.get('boy') or {}).get('sonuc') == 'KALDI': h.append(f"boy {j['boy']['cm']} cm, beklenen {j['boy']['aralik']}")
        h += [f"{q}: {'YANIT YOK' if not v.strip() else v}" for q, v in j['yanit'].items() if not v.strip().lower().startswith(('evet', 'yok'))]
        print(j['kare'], 'GECTI' if not h else 'KALDI  '+' | '.join(h)); kotu += bool(h)
    print(f'{len(L)} kare, {kotu} KALDI'); return 1 if kotu or not L else 0
if __name__ == '__main__':
    P = argparse.ArgumentParser(); P.add_argument('temiz', nargs='?'); P.add_argument('insanli', nargs='?'); P.add_argument('--ad', default='kare'); P.add_argument('--cikti', default='.')
    P.add_argument('--temas', nargs='*', default=[]); P.add_argument('--ayna', nargs='*', default=[]); P.add_argument('--maske'); P.add_argument('--esik', type=float, default=.12); P.add_argument('--kamera-h', type=float); P.add_argument('--boy', default='148,192'); P.add_argument('--kapi'); a = P.parse_args()
    sys.exit(kapi(a.kapi)) if a.kapi else olc(a)
