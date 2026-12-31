# -*- coding: utf-8 -*-
"""yuz_tara.py: bitmis filmde ya da klipte agiz/gaga taramasi icin yuz kirpim seridi (0 kredi).

Kullanim:
  python ~/.claude/tools/yuz_tara.py film.mp4 cikti.jpg "t0,sure,fps,x0,y0,x1,y1" ["..." ...]
    t0, sure : saniye
    fps      : saniyede kac kare (agiz icin 10-24; 0,25 sn adim yarim saniyeden kisa acilmalari kacirir)
    x0,y0,x1,y1 : kirpim kutusu, kare oraniyla 0-1 (piksel degil; kucultulmus seritten piksel okumak kutuyu kaydirir)
  Her tanim bir satir olur, karelerin kosesine saniyesi yazilir; 2560 px'den genis satir alta kirilir.

Kural:
  - Her PLAN icin ve o plandaki HER karakter icin ayri tanim yaz. Yalniz ana karaktere bakilinca ikinci karakterin
    acik agzi kurguya girdi (8a/2: 0,8 sn).
  - Kutulari secmek icin once butun filmi tam kareyle gor:
      ffmpeg -ss T -t 10.4 -i film.mp4 -vf "fps=5:round=up,scale=220:-1,tile=13x4" -frames:v 1 serit.jpg
  - Gorsel 1800 px'den yuksek olmasin (en cok 9 satir): fazlasini ikinci dosyaya bol, yoksa kuculur ve agiz secilmez.
Ornek (iki karakter, ayni plan):
  python yuz_tara.py film.mp4 yuz.jpg "0,1.2,10,0.15,0.22,0.75,0.56" "0,1.2,10,0.55,0.66,1.0,0.96"
"""
import cv2, numpy as np, sys
if len(sys.argv) < 4: print(__doc__); sys.exit(1)
film, out = sys.argv[1], sys.argv[2]; cap = cv2.VideoCapture(film); FPS = cap.get(cv2.CAP_PROP_FPS) or 24.0
H = 190; ROWS = []; MAXW = 2560
for sp in sys.argv[3:]:
    t0, d, fps, x0, y0, x1, y1 = [float(v) for v in sp.split(",")]; n = max(1, int(round(d * fps))); cells = []
    for k in range(n):
        t = t0 + k / fps; cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * FPS))); ok, f = cap.read()
        if not ok: break
        h, w = f.shape[:2]; c = f[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]; c = cv2.resize(c, (max(1, int(round(c.shape[1] * H / c.shape[0]))), H), interpolation=cv2.INTER_AREA)
        if k == 0 or abs((t * 2) % 1) < 1.0 / fps: cv2.putText(c, "%.1f" % t, (3, 16), cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 0, 0), 3); cv2.putText(c, "%.1f" % t, (3, 16), cv2.FONT_HERSHEY_SIMPLEX, .5, (255, 255, 255), 1)
        cells.append(c)
    row = []; wsum = 0
    for c in cells:
        if wsum + c.shape[1] > MAXW and row: ROWS.append(np.hstack(row)); row = []; wsum = 0
        row.append(c); wsum += c.shape[1]
    if row: ROWS.append(np.hstack(row))
W = max(r.shape[1] for r in ROWS); ROWS = [np.hstack([r, np.zeros((H, W - r.shape[1], 3), np.uint8)]) if r.shape[1] < W else r for r in ROWS]
cv2.imwrite(out, np.vstack(ROWS), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(out, np.vstack(ROWS).shape)
if len(ROWS) > 9: print("UYARI: %d satir, gorsel %d px yuksek; 9 satirdan fazlasini ikinci dosyaya bol" % (len(ROWS), H * len(ROWS)))
