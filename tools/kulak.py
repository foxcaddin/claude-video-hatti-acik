#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""kulak.py - ajanin kulagi: bir sesin NEYE BENZEDIGINI soyler (527 ses adi) ve gizli konusma var mi bakar. Yerel, ucretsiz.

  python kulak.py ses.wav [ses2.mp3 ... | klasor]     her dosya icin en olasi 3 ses adi
  python kulak.py film.mp4 [--adim 1] [--json c.json]  saniye saniye ne duyuluyor
  python kulak.py film.mp4 --konusma                   Whisper: filmde konusma ya da mirildanma var mi
  python kulak.py sina                                 adi bilinen gercek seslerle dogrulugunu olcer
Sinir: sesin GUZEL olup olmadigini soylemez, yalniz neye benzedigini soyler. Son sozu kullanicinin kulagi soyler (ses_dinle.py).
Whisper yalniz konusmayi yaziya cevirir; konusmasiz filmde "konusma var mi" sorusundan baskasina yaramaz.
Yer: D:/calisma/skill_kutuphanesi/kulak (sherpa-onnx + faster-whisper, 2026-12-24).
"""
import argparse, csv, glob, json, os, re, subprocess, sys, time
KOK = 'D:/calisma/skill_kutuphanesi/kulak'; PY = KOK + '/venv/Scripts/python.exe'
if os.path.normcase(os.path.abspath(sys.executable)) != os.path.normcase(os.path.abspath(PY)):
    if not os.path.exists(PY): sys.exit('HATA: kurulum yok: ' + KOK)
    sys.exit(subprocess.call([PY, '-W', 'ignore', '-X', 'utf8', os.path.abspath(__file__), *sys.argv[1:]]))
import numpy as np
SR = 16000; UZ = ('.wav', '.mp3', '.ogg', '.flac', '.m4a', '.aac'); MODEL = os.environ.get('KULAK_MODEL', 'ced_small')
TR = {'Walk, footsteps': 'ayak sesi', 'Run': 'koşma', 'Rustle': 'hışırtı', 'Rustling leaves': 'yaprak hışırtısı', 'Wind': 'rüzgâr', 'Bird': 'kuş', 'Bird vocalization, bird call, bird song': 'kuş ötüşü', 'Chirp, tweet': 'cıvıltı', 'Gull, seagull': 'martı', 'Purr': 'mırıltı', 'Meow': 'miyav', 'Cat': 'kedi', 'Dog': 'köpek', 'Bark': 'havlama', 'Whimper (dog)': 'köpek sızlanması', 'Growling': 'hırlama', 'Animal': 'hayvan', 'Domestic animals, pets': 'evcil hayvan', 'Music': 'müzik', 'Speech': 'konuşma', 'Water': 'su', 'Waves, surf': 'dalga', 'Ocean': 'deniz', 'Rain': 'yağmur', 'Drip': 'damla', 'Splash, splatter': 'su sıçraması', 'Stream': 'dere', 'Trickle, dribble': 'ince su', 'Pour': 'dökülme', 'Thump, thud': 'pat (tok düşme)', 'Tap': 'tıklatma', 'Knock': 'kapı vurma', 'Wood': 'tahta', 'Crack': 'çatlama', 'Crackle': 'çıtırtı', 'Snap': 'çıt', 'Crumpling, crinkling': 'buruşma', 'Crunch': 'kıtır', 'Chewing, mastication': 'çiğneme', 'Biting': 'ısırma', 'Bell': 'çan', 'Jingle bell': 'çıngırak', 'Chime': 'çınlama', 'Wind chime': 'rüzgâr çanı', 'Ding': 'ding', 'Squeak': 'gıcırtı', 'Door': 'kapı', 'Slam': 'kapı çarpma', 'Glass': 'cam', 'Shatter': 'cam kırılması', 'Whoosh, swoosh, swish': 'vuuş', 'Vehicle': 'araç', 'Boat, Water vehicle': 'tekne', 'Gunshot, gunfire': 'silah', 'Explosion': 'patlama', 'Siren': 'siren', 'Silence': 'sessizlik', 'Sound effect': 'efekt', 'Scratch': 'tırmalama', 'Rub': 'sürtme', 'Scrape': 'kazıma', 'Breathing': 'soluma', 'Sigh': 'iç çekme', 'Snoring': 'horlama', 'Pigeon, dove': 'güvercin', 'Coo': 'kumru', 'Duck': 'ördek', 'Goat': 'keçi', 'Sheep': 'koyun', 'Bleat': 'meleme', 'Crow': 'karga', 'Caw': 'karga sesi', 'Insect': 'böcek', 'Cricket': 'cırcır böceği', 'Fire': 'ateş', 'Heart sounds, heartbeat': 'kalp atışı', 'Heartbeat': 'kalp atışı', 'Clip-clop': 'nal sesi', 'Inside, small room': 'oda içi', 'Outside, rural or natural': 'kır', 'Outside, urban or manmade': 'şehir', 'Boing': 'boing', 'Bouncing': 'zıplama', 'Fly, housefly': 'sinek', 'Toot': 'düdük', 'Roar': 'kükreme', 'Tick': 'tik', 'Tick-tock': 'tik tak', 'Clock': 'saat', 'Zipper (clothing)': 'fermuar', 'Camera': 'fotoğraf makinesi', 'Basketball bounce': 'top sekmesi', 'Hands': 'el', 'Clapping': 'alkış', 'Patter': 'pıtırtı', 'Rodents, rats, mice': 'fare', 'Owl': 'baykuş', 'Hoot': 'baykuş ötüşü', 'Creak': 'gıcırtı', 'Burst, pop': 'pat (balon)', 'Ship': 'gemi', 'Wind noise (microphone)': 'rüzgâr uğultusu', 'Train': 'tren', 'Engine': 'motor', 'Hum': 'uğultu', 'Drum': 'davul', 'Bass drum': 'bas davul', 'Percussion': 'vurmalı çalgı', 'Livestock, farm animals, working animals': 'çiftlik hayvanı', 'Wild animals': 'yaban hayvanı', 'Synthesizer': 'sentezleyici', 'Dishes, pots, and pans': 'tabak çanak', 'Shuffling cards': 'kâğıt karma', 'Keys jangling': 'anahtar şıngırtısı', 'Coin (dropping)': 'para düşmesi', 'Chink, clink': 'tıngırtı', 'Tearing': 'yırtılma'}
ad_tr = lambda a: TR.get(a, a)


def oku(yol, bas=None, sure=None):
    r = subprocess.run(['ffmpeg', '-v', 'error', *(['-ss', str(bas)] if bas else []), *(['-t', str(sure)] if sure else []), '-i', yol, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.float32).copy()


def kulak(model=None, n=8):
    import sherpa_onnx as s
    m = model or MODEL; d = glob.glob(f'{KOK}/indirilen/{m}/*/')[0]; o = d + 'model.onnx'; o = o if os.path.exists(o) else d + 'model.int8.onnx'
    k = dict(ced=o) if m.startswith('ced') else dict(zipformer=s.OfflineZipformerAudioTaggingModelConfig(model=o)); t = s.AudioTagging(s.AudioTaggingConfig(model=s.AudioTaggingModelConfig(num_threads=4, provider='cpu', **k), labels=d + 'class_labels_indices.csv', top_k=n))
    def duy(x, en_az=1.):
        p = float(np.abs(x).max()) if len(x) else 0
        if p < 1e-4: return [('Silence', 1.)]
        x = x * (.5 / p); x = np.r_[x, np.zeros(max(0, int(en_az * SR) - len(x)), np.float32)].astype(np.float32); a = t.create_stream(); a.accept_waveform(SR, x); return [(e.name, round(float(e.prob), 3)) for e in t.compute(a)]
    return duy


BILINEN = {  # Kenney'in CC0 gercek kayitlari: dosya adi -> kabul edilen ses adlari
    'footstep_': 'Walk, footsteps|Run|Shuffle|Patter', 'doorOpen': 'Door|Slam|Cupboard open or close|Drawer open or close|Sliding door|Squeak|Creak', 'doorClose': 'Door|Slam|Cupboard open or close|Drawer open or close|Sliding door|Squeak|Creak',
    'impactGlass': 'Glass|Chink, clink|Shatter|Breaking|Ding|Dishes, pots, and pans', 'impactBell': 'Bell|Church bell|Gong|Tubular bells|Chime|Ding|Singing bowl|Cowbell|Clang|Change ringing (campanology)', 'impactPlate': 'Dishes, pots, and pans|Chink, clink|Glass|Cutlery, silverware|Ding|Clang',
    'impactWood': 'Wood|Wood block|Knock|Thump, thud|Tap|Chop|Bang|Thunk|Door|Whack, thwack', 'impactPunch': 'Thump, thud|Whack, thwack|Slap, smack|Smash, crash|Bang|Thunk', 'cloth': 'Rustle|Crumpling, crinkling|Zipper (clothing)|Rub|Tearing|Whoosh, swoosh, swish|Scratch', 'explosionCrunch': 'Explosion|Boom|Eruption|Burst, pop|Artillery fire|Thunder|Crushing',
    'card-shuffle': 'Shuffling cards', 'bookFlip': 'Rustle|Crumpling, crinkling|Tearing|Shuffling cards|Writing', 'handleCoins': 'Coin (dropping)|Keys jangling|Chink, clink|Jingle, tinkle|Tinkle'}


def sina():
    F = [f for f in glob.glob(os.path.expanduser('~/.cinecode/cache/sounds/kenney/**/*'), recursive=True) if f.lower().endswith(UZ)]; L = []
    for on, kabul in BILINEN.items(): L += [(f, on, set(kabul.split('|'))) for f in sorted(x for x in F if os.path.basename(x).startswith(on))[:25]]
    X = [oku(f) for f, *_ in L]; print('bilinen ses', len(L))
    for m in sorted(os.path.basename(os.path.normpath(x)) for x in glob.glob(KOK + '/indirilen/*/')):
        duy = kulak(m); t = time.time(); S = {}
        for (f, on, k), x in zip(L, X): r = [a for a, _ in duy(x)]; q = S.setdefault(on, [0, 0, 0]); q[0] += 1; q[1] += r[0] in k; q[2] += bool(k & set(r[:3]))
        n, b, u = (sum(v[i] for v in S.values()) for i in range(3)); print(f'{m:16} ilk ad doğru %{100 * b / n:.0f} · ilk üçte doğru %{100 * u / n:.0f} · {1000 * (time.time() - t) / n:.0f} ms/ses'); print('    ' + ' · '.join(f'{k} {v[2]}/{v[0]}' for k, v in S.items()))


def konusma(yol):
    os.environ.setdefault('HF_HUB_OFFLINE', '1'); from faster_whisper import WhisperModel
    m = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=8); x = oku(yol); s, b = m.transcribe(x, vad_filter=True, beam_size=1); s = list(s); h, _ = m.transcribe(x, vad_filter=False, beam_size=1, condition_on_previous_text=False)
    return dict(film=os.path.basename(yol), sure=round(len(x) / SR, 1), konusma_sn=round(b.duration_after_vad, 1), metin=[(round(a.start, 1), round(a.end, 1), a.text.strip(), round(a.no_speech_prob, 2)) for a in s], suzgecsiz=[(round(a.start, 1), a.text.strip(), round(a.no_speech_prob, 2)) for a in h])


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1:2] == ['sina']: sina(); sys.exit()
    p = argparse.ArgumentParser(); p.add_argument('yol', nargs='+'); p.add_argument('--adim', type=float, default=1.); p.add_argument('--pencere', type=float, default=2.); p.add_argument('--konusma', action='store_true'); p.add_argument('--json'); x = p.parse_args(); C = []
    Y = [f for y in x.yol for f in (sorted(f for f in glob.glob(y + '/**/*', recursive=True) if f.lower().endswith(UZ)) if os.path.isdir(y) else [y])]
    if x.konusma:
        for y in Y: r = konusma(y); C.append(r); print(f"{r['film']}: {r['konusma_sn']} sn konuşma adayı · süzgeçle: {r['metin'] or 'yok'} · süzgeçsiz uydurduğu: {r['suzgecsiz'][:4]}")
    else:
        duy = kulak()
        for y in Y:
            a = oku(y)
            if y.lower().endswith(UZ): r = duy(a); C.append(dict(ses=os.path.basename(y), yol=y, sure=round(len(a) / SR, 2), duyulan=r)); print(f"{os.path.basename(y)[:38]:40}{len(a) / SR:5.1f} sn  " + ' · '.join(f'{ad_tr(n)} {q:.2f}' for n, q in r[:3])); continue
            S = []; print(os.path.basename(y))
            for i in range(int(len(a) / SR / x.adim)):
                t = i * x.adim; r = duy(a[int(max(0, t + x.adim / 2 - x.pencere / 2) * SR):int((t + x.adim / 2 + x.pencere / 2) * SR)]); S.append((round(t, 2), r)); print(f'  {t:5.1f}  ' + ' · '.join(f'{ad_tr(n)} {q:.2f}' for n, q in r[:4] if q > .08))
            C.append(dict(film=os.path.basename(y), yol=y, saniye=S))
    if x.json: json.dump(C, open(x.json, 'w', encoding='utf8'), ensure_ascii=False, indent=0)
