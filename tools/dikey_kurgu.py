#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""dikey_kurgu.py - tek JSON'dan dikey 1080x1920 film: kesim listesi + hareketli kadraj + netlestirme + vurusu hizali ses (0 kredi).

  python dikey_kurgu.py kurgu.json bak [--plan 3,5]   yalniz kare sayfasi: her planin ilk/orta/son karesi (once BU, saniyeler surer)
  python dikey_kurgu.py kurgu.json ciz --hizli        deneme: netlestirmesiz, yarim surede; <ara>/deneme.mp4'e yazar, filme dokunmaz
  python dikey_kurgu.py kurgu.json ciz                planlari cizer (degismeyen plan yeniden cizilmez), sesi kurar, filmi yazar
  python dikey_kurgu.py kurgu.json ses                yalniz sesi yeniden kurar, goruntuye dokunmaz

kurgu.json:
{"film":"5a1","cikti":"D:/.../kuyruk_koprusu_v4.mp4","kok":"D:/.../klipler/","ara":"D:/.../ara/5a1",
 "planlar":[
  {"no":1,"dosya":"s02_flow.mp4","bas":4.25,"bit":5.35,"kirp":[600,0,405,720]},                      klip: kaynak saniyesi, kirp kaynak pikseli [x,y,gen,yuk]
  {"no":2,"dosya":"s06.mp4","bas":1.45,"bit":5.4,"hiz":1.9,"ters":true,"ayna":false,"kirp":[..]},    hiz 1.9 = hizli; ters = geri oynat
  {"no":3,"dosya":"s02.mp4","bas":1.4,"bit":4.3,"anahtar":[[1.4,470,80,332,590],[2.9,245,80,332,590]]}, hareketli kadraj: [kaynak sn,x,y,gen,yuk]
  {"no":4,"dosya":"kare.png","sure":1.0,"kirp":[..],"kirp_son":[..]}                                  resim: en cok 1,2 sn
  istege bagli: "gecis":0.3 (onceki planla capraz gecis), "net":"evet|hayir" (yazilmazsa buyutme 1,7 kati asinca evet),
                "renk":{"parlak":1.05,"kontrast":1.0,"doygun":1.0}, "sarsinti":[[plan ici sn, piksel, sure]] ],
 "ses":{"yatak":[{"dosyalar":["amb1.wav","amb2.wav"],"duzey":-32,"bas":0,"bit":null,"hp":150}],
        "olaylar":[{"dosya":"f_pof1.wav","an":0.65,"duzey":-14},                sesin VURUSU tam 0,65'e duser
                   {"dosya":"f_hisirti.wav","an":2.1,"duzey":-20,"tur":"doku","sure":1.2,"solma":[0.05,0.3]}],   doku: duyulmaya basladigi an 2,1
        "son_solma":0.2}}      toplam duzey kendiliginden -15,3 LUFS'a oturur
Duzey: anlik LUFS (400 ms). Buyuk vurus -13, kucuk vurus -17, adim -19, doku -20, ortam -32 iyi baslangic.
Arac kendisi durdurur: 9:16 olmayan ya da kareden tasan kirp, klibin bitiminden sonrasini isteyen plan, bulunmayan dosya."""
import argparse, hashlib, json, math, os, shutil, subprocess as S, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yuva
cv2.setNumThreads(3)
W, H, SR, SURUM = 1080, 1920, 48000, 4
X = 'D:/calisma/skill_kutuphanesi/waifu2x/indirilen/waifu2x-ncnn-vulkan-20250915-windows'
RESIM = ('.png', '.jpg', '.jpeg', '.webp')

def dur(m): sys.exit('KALDI: ' + m)

def bilgi(f):
    r = json.loads(S.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate,color_space:format=duration', '-of', 'json', f], capture_output=True, text=True).stdout or '{}')
    if not r.get('streams'): dur('okunamadi: ' + f)
    s = r['streams'][0]; a, b = s['r_frame_rate'].split('/'); return s['width'], s['height'], float(a) / float(b or 1), float(r['format'].get('duration') or 0), s.get('color_space')

def coz(f, bas, sn, cs, w, h):
    m = {'smpte170m': 'bt601', 'bt470bg': 'bt601'}.get(cs, 'bt709')
    r = S.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, bas - .002):.4f}', '-i', f, '-t', f'{sn:.4f}', '-vf', f'scale=in_color_matrix={m}:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int,format=bgr24', '-threads', '4', '-f', 'rawvideo', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w, 3)

def yolla(cikti, crf, on=()):
    return S.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', *on, '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-crf', str(crf), '-preset', 'veryfast' if crf == 15 else 'ultrafast', '-bf', '0', '-g', '48', '-threads', '5', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', cikti], stdin=S.PIPE)

def kadraj(p, u, t):
    """u: planin 0-1 yeri, t: kaynak sn"""
    e = (1 - math.cos(math.pi * min(1, max(0, u)))) / 2
    if 'anahtar' in p:
        A = p['anahtar']
        if t <= A[0][0]: return A[0][1:]
        for a, b in zip(A, A[1:]):
            if t <= b[0]:
                q = (t - a[0]) / max(1e-6, b[0] - a[0]); q = (1 - math.cos(math.pi * q)) / 2; return [i + (j - i) * q for i, j in zip(a[1:], b[1:])]
        return A[-1][1:]
    a = p['kirp']; b = p.get('kirp_son', a); return [i + (j - i) * e for i, j in zip(a, b)]

def ara(a, b, q):
    """iki kare arasi (yavaslatma): iki yonlu akis"""
    g, k = (cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (a, b)); D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f, r = D.calc(g, k, None), D.calc(k, g, None); h, w = g.shape
    x, y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    p = cv2.remap(a, x - q * f[..., 0], y - q * f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); s = cv2.remap(b, x - (1 - q) * r[..., 0], y - (1 - q) * r[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(p, 1 - q, s, q, 0)

def hazirla(K):
    for i, p in enumerate(K['planlar'], 1):
        p.setdefault('no', i); f = p['dosya']; f = f if os.path.isabs(f) or ':' in f[:3] else os.path.join(K.get('kok', ''), f)
        if not os.path.exists(f): dur(f"plan {p['no']}: dosya yok: {f}")
        p['_f'] = f; p['_res'] = f.lower().endswith(RESIM)
        if p['_res']:
            im = cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_COLOR); p['_w'], p['_h'], p['_fps'], sure = im.shape[1], im.shape[0], 24., 1e9; p['bas'], p['bit'] = 0., p['sure']
            if p['sure'] > 1.25: print(f"UYARI plan {p['no']}: duran resim {p['sure']} sn (sinir 1,2)")
        else:
            p['_w'], p['_h'], p['_fps'], sure, p['_cs'] = bilgi(f)
        if 'kirp' not in p and 'anahtar' not in p:
            w = min(p['_w'], p['_h'] * 9 / 16); p['kirp'] = [(p['_w'] - w) / 2, (p['_h'] - w * 16 / 9) / 2, w, w * 16 / 9]
        hz = p.get('hiz', 1.); p['_n'] = round((p['bit'] - p['bas']) / hz * 24)
        if p['_n'] < 1: dur(f"plan {p['no']}: suresi yok")
        if p['bit'] > sure + .06: dur(f"plan {p['no']}: klip {sure:.2f} sn, istenen {p['bit']}")
        for k in ([a[1:] for a in p['anahtar']] if 'anahtar' in p else [p['kirp'], p.get('kirp_son', p['kirp'])]):
            x, y, w, h = k
            if abs(w / h - 9 / 16) > .012: dur(f"plan {p['no']}: kirp 9:16 degil {k} (oran {w/h:.3f})")
            if x < -1 or y < -1 or x + w > p['_w'] + 1.5 or y + h > p['_h'] + 1.5: dur(f"plan {p['no']}: kirp kareden tasiyor {k}, kaynak {p['_w']}x{p['_h']}")
    t = 0.
    for i, p in enumerate(K['planlar']):
        g = p.get('gecis', 0) if i else 0; p['_g'] = round(g * 24); t0 = t - p['_g']; p['_t'] = t0 / 24; t = t0 + p['_n']
    K['_sure'] = t / 24; return K

def kareler(p, secili=None):
    """planin 1080x1920 karelerini sirayla uretir; secili: yalniz bu kare numaralari (bak kipi, netlestirmesiz)"""
    n, hz = p['_n'], p.get('hiz', 1.); C = [kadraj(p, i / max(1, n - 1), (p['bit'] - i * hz / 24) if p.get('ters') else (p['bas'] + i * hz / 24)) for i in range(n)]
    if p['_res']: B = [cv2.imdecode(np.fromfile(p['_f'], np.uint8), cv2.IMREAD_COLOR)]
    else:
        B = coz(p['_f'], p['bas'], p['bit'] - p['bas'] + 1.01 / p['_fps'], p['_cs'], p['_w'], p['_h']); gerek = (n - 1) * hz * p['_fps'] / 24
        if len(B) < gerek - .6: dur(f"plan {p['no']}: klipte {len(B)} kare var, {gerek:.0f} gerekiyor")
    enk = min(c[2] for c in C); kat = W / enk; net = p.get('net') or ('evet' if kat > 1.7 else 'hayir'); ox = oy = 0; s = 1.
    if net == 'evet' and secili is None:
        x0, y0 = max(0, math.floor(min(c[0] for c in C)) - 4), max(0, math.floor(min(c[1] for c in C)) - 4); x1, y1 = min(p['_w'], math.ceil(max(c[0] + c[2] for c in C)) + 4), min(p['_h'], math.ceil(max(c[1] + c[3] for c in C)) + 4)
        s = 4. if kat > 3.7 else 2.; d = tempfile.mkdtemp(prefix='dk_')
        try:
            os.makedirs(d + '/g'); os.makedirs(d + '/c')
            for i, b in enumerate(B): cv2.imwrite(f'{d}/g/{i:05d}.png', b[y0:y1, x0:x1], [cv2.IMWRITE_PNG_COMPRESSION, 1])
            with yuva.Yuva('ekran_karti'): r = S.run([X + '/waifu2x-ncnn-vulkan.exe', '-i', d + '/g', '-o', d + '/c', '-n', '1', '-s', str(int(s)), '-m', X + '/models-upconv_7_photo', '-f', 'png'], capture_output=True, text=True, errors='replace')
            if len(os.listdir(d + '/c')) != len(B): dur(f"plan {p['no']}: netlestirme eksik kaldi {r.stderr[-300:]}")
            B = [cv2.imread(f'{d}/c/{i:05d}.png') for i in range(len(B))]; ox, oy = x0, y0
        finally: shutil.rmtree(d, ignore_errors=True)
    R = p.get('renk') or {}
    for i in (range(n) if secili is None else secili):
        q = 0. if p['_res'] else i * hz * p['_fps'] / 24
        if p.get('ters'): q = (len(B) - 1 if len(B) < (p['bit'] - p['bas']) * p['_fps'] + 1 else (p['bit'] - p['bas']) * p['_fps']) - q
        q = min(max(q, 0), len(B) - 1); a = int(q + 1e-6); k = q - a
        if hz < .95 and .08 < k < .92 and a + 1 < len(B): src = ara(B[a], B[a + 1], k)
        else: src = B[int(round(q))]
        x, y, w, h = C[i]; x, y, w, h = (x - ox) * s, (y - oy) * s, w * s, h * s; z = W / w
        for t0, px, sn in p.get('sarsinti', []):
            u = i / 24 - t0
            if 0 <= u < sn: g_ = px * (1 - u / sn) ** 2 / z; x += g_ * math.sin(u * 62); y += g_ * math.cos(u * 47)
        x, y = min(max(x, 0), max(0, src.shape[1] - w)), min(max(y, 0), max(0, src.shape[0] - h))
        if z < .8:
            k2 = z * 1.0; src = cv2.resize(src, None, fx=k2, fy=k2, interpolation=cv2.INTER_AREA); fx, fy = src.shape[1] / (B[0].shape[1]), src.shape[0] / (B[0].shape[0]); x, y, w, h = x * fx, y * fy, w * fx, h * fy; z = W / w
        M = np.float32([[z, 0, -x * z + (z - 1) / 2], [0, H / h, -y * H / h + (H / h - 1) / 2]]); o = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LANCZOS4 if z > 1.02 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        if p.get('ayna'): o = o[:, ::-1]
        if z > 1.15 and net != 'evet': o = cv2.addWeighted(o, 1.45, cv2.GaussianBlur(o, (0, 0), 1.6), -.45, 0)
        elif net == 'evet': o = cv2.addWeighted(o, 1.25, cv2.GaussianBlur(o, (0, 0), 1.3), -.25, 0)
        if R:
            f = o.astype(np.float32) * R.get('parlak', 1.); f = (f - 118) * R.get('kontrast', 1.) + 118
            if 'doygun' in R: m = f.mean(2, keepdims=True); f = m + (f - m) * R['doygun']
            o = np.clip(f, 0, 255).astype(np.uint8)
        yield o

def damga(p):
    d = {k: v for k, v in p.items() if not k.startswith('_') and k not in ('no', 'gecis', 'not', 'neden', 'olay')}; return hashlib.sha1((json.dumps(d, sort_keys=True) + p['_f'] + str(os.path.getmtime(p['_f'])) + str(SURUM)).encode()).hexdigest()[:14]

def bak(K, sec):
    P = [p for p in K['planlar'] if not sec or p['no'] in sec]; from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 17); w, h = 210, 373
    def uc(p): return [cv2.cvtColor(cv2.resize(o, (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB) for o in kareler(p, sorted({0, p['_n'] // 2, p['_n'] - 1}))]
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(uc, P))
    for s in range(0, len(P), 9):
        g = P[s:s + 9]; im = Image.new('RGB', (3 * (3 * w + 14), ((len(g) + 2) // 3) * (h + 26)), 'white'); d = ImageDraw.Draw(im)
        for i, p in enumerate(g):
            x, y = (i % 3) * (3 * w + 14), (i // 3) * (h + 26); d.text((x + 3, y + 3), f"{p['no']}  film {p['_t']:.2f}-{p['_t']+p['_n']/24:.2f}  {os.path.basename(p['_f'])} {p['bas']:.2f}-{p['bit']:.2f}", font=f, fill='black')
            for j, o in enumerate(R[s + i]): im.paste(Image.fromarray(o), (x + j * w, y + 24))
        y = f"{K['ara']}/bak_{s//9+1}.jpg"; im.save(y, quality=88); print('kare sayfasi', y, im.size)

# ---------- ses ----------
def oku(f):
    if not os.path.exists(f): dur('ses dosyasi yok: ' + f)
    x = np.frombuffer(S.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
    if not len(x): dur('ses okunamadi: ' + f)
    return x.astype(np.float64)

def kagir(x):
    from scipy.signal import lfilter
    x = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1., -1.69065929318241, .73248077421585], x, axis=0); return lfilter([1., -2., 1.], [1., -1.99004745483398, .99007225036621], x, axis=0)

def anlik(x):
    p = (kagir(x) ** 2).sum(1); w = int(.4 * SR); p = np.pad(p, (0, max(0, w - len(p)))); c = np.concatenate([[0], np.cumsum(p)]); return -.691 + 10 * np.log10(np.maximum((c[w:] - c[:-w]) / w, 1e-12))

def suz(x, hp, lp):
    from scipy.signal import butter, sosfilt
    if hp: x = sosfilt(butter(2, hp, 'high', fs=SR, output='sos'), x, axis=0)
    if lp: x = sosfilt(butter(2, lp, 'low', fs=SR, output='sos'), x, axis=0)
    return x

def bant(x):
    f = np.abs(np.fft.rfft(x.mean(1) * np.hanning(len(x)))) ** 2; q = np.fft.rfftfreq(len(x), 1 / SR); return np.array([10 * np.log10(f[(q >= a) & (q < a * 2)].sum() + 1e-12) for a in (90, 180, 360, 720, 1440, 2880, 5760)])

def ses(K, cikti_wav):
    s = K.get('ses') or {}; N = round(K['_sure'] * SR); T = np.zeros((N, 2)); kok = s.get('kok', ''); yol = lambda f: f if ':' in f[:3] else os.path.join(kok, f); import yatak_yap
    for i, y in enumerate(s.get('yatak', [])):
        a, b = y.get('bas') or 0, y.get('bit') or K['_sure']; n = round((b - a) * SR); x = np.asarray(yatak_yap.yatak([yol(f) for f in y['dosyalar']], b - a + .1, tohum=i + 1), np.float64)[:n]; x = suz(x, y.get('hp', 150), y.get('lp', 9000)); x *= 10 ** ((y.get('duzey', -32) - np.median(anlik(x))) / 20)
        g = int(.35 * SR); r = np.sin(np.linspace(0, np.pi / 2, g))[:, None]
        if a > .05: x[:g] *= r
        if b < K['_sure'] - .05: x[-g:] *= r[::-1]
        i0 = round(a * SR); m = min(n, N - i0, len(x)); T[i0:i0 + m] += x[:m]
    E, uy = [], []
    for o in s.get('olaylar', []):
        x = oku(yol(o['dosya']))
        if o.get('hiz', 1) != 1: k = np.arange(0, len(x) - 1, o['hiz']); x = np.stack([np.interp(k, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
        x = x[int(o.get('bas', 0) * SR):int(o['bit'] * SR) if o.get('bit') else None]; w = SR // 200; m = len(x) // w; e = np.sqrt((x[:m * w].mean(1).reshape(m, w) ** 2).mean(1)) if m else np.ones(1); t = e.max() or 1; i10, i35 = int(np.argmax(e > .1 * t)), int(np.argmax(e > .35 * t))
        if o.get('tur') == 'doku': b = max(0, i10 * w - int(.01 * SR)); an = 0.
        else: b = max(0, i35 * w - int(.06 * SR)); an = (i35 * w - b) / SR
        x = x[b:]; x = x[:int(o['sure'] * SR)] if o.get('sure') else x; x = suz(x.copy(), o.get('hp', 60 if o.get('tur') == 'doku' else 90), o.get('lp')); gi, gc = o.get('solma', [.005, .06]); a, c = max(1, int(gi * SR)), max(1, min(int(gc * SR), len(x))); x[:a] *= np.linspace(0, 1, a)[:len(x), None]; x[-c:] *= np.linspace(1, 0, c)[:, None]
        hed = o.get('duzey', -17); tp = max(1e-9, np.abs(x).max())
        for it in (0, 1.5, 2.2, 3.2, 4.5, 6.5, 9):                       # tok, bas agirlikli ses telefonda duyulmaz: hedefe yetmezse yumusak doyurma ile dolgunlastir
            z = x / tp if not it else np.tanh(it * x / tp); z *= min(10 ** ((hed - anlik(z).max()) / 20), .6 / np.abs(z).max())
            if anlik(z).max() > hed - 1: break
        x = z; i0 = round((o['an'] - an) * SR)
        if i0 < 0: x = x[-i0:]; i0 = 0
        if i0 >= N: uy.append(f"{o['dosya']} filmin disinda ({o['an']} sn)"); continue
        m = min(len(x), N - i0); T[i0:i0 + m] += x[:m]; E.append((o, i0, x[:m]))
    for o, i0, x in E:                                                # duyuluyor mu: olayin en guclu 0,3 sn'sinde geri kalana gore bant farki
        w = int(.3 * SR); c = np.concatenate([[0], np.cumsum((x ** 2).sum(1))]); k = int(np.argmax(c[w:] - c[:-w])) if len(x) > w else 0; a = x[k:k + w]; b = T[i0 + k:i0 + k + len(a)] - a
        if len(a) > 2000 and (bant(a) - bant(b)).max() < 3: uy.append(f"ALTTA {o['an']:.2f} sn {os.path.basename(o['dosya'])}: baska sesin altinda, duyulmaz")
    g = round(s.get('son_solma', .2) * SR); T[-g:] *= np.linspace(1, 0, g)[:, None] ** .7; ham = cikti_wav + '.ham.wav'
    S.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', ham], input=T.astype(np.float32).tobytes(), check=True)
    def olc(f): r = S.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, errors='replace').stderr; r = r[r.rindex('Integrated'):]; return float(r.split('I:')[1].split('LUFS')[0]), float(r.split('Peak:')[1].split('dBFS')[0])
    I, P = olc(ham); hed, enc = s.get('hedef', -15.3), s.get('en_cok_kazanc', 10); kz = min(hed - I, enc)
    lim, aac = 0.74, cikti_wav + '.m4a'                              # tepe AAC'den SONRA olculur: sikistirma tepeyi 2-3 dB asirabiliyor (3a6 ve 6a4'te +2 dB cikti, 2026-12-24)
    for _ in range(7):                                               # duzey hedefe, gercek tepe -1 dB'nin altina otursun (teslim kapisi -16...-14 ve en cok -1 ister)
        S.run(['ffmpeg', '-v', 'error', '-y', '-i', ham, '-af', f'volume={kz:.2f}dB,alimiter=limit={lim:.3f}:level=false:attack=3:release=80', '-c:a', 'pcm_s16le', cikti_wav], check=True)
        S.run(['ffmpeg', '-v', 'error', '-y', '-i', cikti_wav, '-c:a', 'aac', '-b:a', '192k', aac], check=True); I2, P2 = olc(aac)
        if P2 > -1.05 and lim > .3: lim *= 10 ** (-(P2 + 1.5) / 20); continue
        if abs(I2 - hed) < .35 or (I2 < hed and kz >= enc): break
        kz = min(kz + (hed - I2) * 1.15, enc)
    os.remove(aac)
    if P2 > -1: uy.append(f'TEPE {P2:.1f} dB (en cok -1): en gur kisa sesi kis ya da hp 150 ver')
    os.remove(ham); yt = max([y.get('duzey', -32) for y in s.get('yatak', [])] or [-99]) + kz
    print(f'ses: {len(E)} olay, ham {I:.1f} LUFS, kazanc {kz:+.1f} dB -> {I2:.1f} LUFS, tepe {P2:.1f} dB, ortam yatagi filmde {yt:.0f} LUFS' + ('  UYARI ortam yuksek (en cok -23): ortami kis, olay seslerini ac' if yt > -23 else '') + (f'  UYARI ham tepe {P+kz:.1f}: sinirlayici cok calisiyor, buyuk vuruslari kis' if P + kz > 9 else ''))
    for u in uy: print('  UYARI', u)

def main():
    a = argparse.ArgumentParser(); a.add_argument('kurgu'); a.add_argument('is_', choices=('bak', 'ciz', 'ses')); a.add_argument('--plan'); a.add_argument('--hizli', action='store_true'); a = a.parse_args()
    K = hazirla(json.load(open(a.kurgu, encoding='utf8'))); K.setdefault('ara', os.path.join(os.path.dirname(os.path.abspath(a.kurgu)), 'ara_' + K['film'])); os.makedirs(K['ara'], exist_ok=True); print(f"{K['film']}: {len(K['planlar'])} plan, {K['_sure']:.2f} sn")
    if a.is_ == 'bak': return bak(K, {int(x) for x in a.plan.split(',')} if a.plan else None)
    wav = K['ara'] + '/ses.wav'
    if a.hizli:
        K['cikti'] = K['ara'] + '/deneme.mp4'
        for p in K['planlar']: p['net'] = 'hayir'
    gor = K['ara'] + ('/goruntu_h.mp4' if a.hizli else '/goruntu.mp4')
    if a.is_ == 'ciz':
        Q = K['planlar']; crf = 20 if a.hizli else 15
        def ciz(i):
            p = Q[i]; son = Q[i + 1]['_g'] if i + 1 < len(Q) else 0; g = p['_g']; y = f"{K['ara']}/p_{damga(p)}{'_'+damga(Q[i-1])[:5]+str(g) if g else ''}{'_s'+str(son) if son else ''}_{crf}.mkv"; p['_y'] = y
            if os.path.exists(y): return
            kuy = []
            if g:
                for o in kareler(Q[i - 1]): kuy = (kuy + [o])[-g:]
            t = f'{y}.{os.getpid()}.mkv'; q = yolla(t, crf); say = 0
            for o in kareler(p):
                if say < len(kuy): u = (say + 1) / (g + 1); o = cv2.addWeighted(kuy[say], 1 - u, o, u, 0)
                if say < p['_n'] - son: q.stdin.write(o.tobytes())
                say += 1
            q.stdin.close(); q.wait()
            if say != p['_n']: dur(f"plan {p['no']}: {p['_n']} kare beklenirken {say} geldi")
            os.replace(t, y)
        with yuva.Yuva('cizim', 4), ThreadPoolExecutor(3) as ex: list(ex.map(ciz, range(len(Q))))
        L = K['ara'] + '/liste.txt'; open(L, 'w', encoding='utf8').write(''.join(f"file '{os.path.abspath(p['_y'])}'\n".replace(chr(92), '/') for p in Q)); S.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', L, '-c', 'copy', '-r', '24', gor], check=True)
        n = int(S.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', gor], capture_output=True, text=True).stdout.strip().strip(',')); bek = round(K['_sure'] * 24)
        if n != bek: dur(f'goruntude {n} kare var, {bek} olmali')
    if not os.path.exists(gor): dur('goruntu yok: once "ciz"' + (' --hizli' if a.hizli else '') + ' calistir')
    ses(K, wav); os.makedirs(os.path.dirname(K['cikti']), exist_ok=True)
    S.run(['ffmpeg', '-v', 'error', '-y', '-i', gor, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', K['cikti']], check=True); w, h, f, s, _ = bilgi(K['cikti']); print(f"GECTI {K['cikti']} · {w}x{h} · {f:g} fps · {s:.2f} sn · {os.path.getsize(K['cikti'])/1e6:.1f} MB")
if __name__ == '__main__': main()
