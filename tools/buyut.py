#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""buyut.py - kucuk/yatay klibi kredisiz netlestirerek buyutur (waifu2x-ncnn-vulkan, MIT, ekran karti).
Ne zaman: 1280x720 yatay klipten dikey yakin plan kesilirken buyutme 2 kattan fazlaysa. 24 Aralik 2026 denemesi:
kursak/tuy kenarlari temizleniyor, sikistirma lekesi gidiyor; mucize degil, kucuk ama gorunur kazanc.
Kullanim:
  python buyut.py klip.mp4 cikti.mp4 --bas 2.1 --bit 4.3               # o parcanin 2 kat buyugu (koordinatlar 2 ile carpilir)
  python buyut.py klip.mp4 cikti.mp4 --bas 2.1 --bit 4.3 --kirp 405:720:560:0 --kat 4 --boy 1080:1920   # kirp, buyut, tam olcuye getir
Not: ekran karti tek; ayni anda bir is calisir, oburleri sirada bekler (yuva.py)."""
import argparse, os, shutil, subprocess as S, sys, tempfile, time
X = 'D:/calisma/skill_kutuphanesi/waifu2x/indirilen/waifu2x-ncnn-vulkan-20250915-windows'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yuva

def main():
    p = argparse.ArgumentParser(); p.add_argument('girdi'); p.add_argument('cikti')
    p.add_argument('--bas', type=float, default=0); p.add_argument('--bit', type=float); p.add_argument('--kirp'); p.add_argument('--kat', type=int, default=2, choices=(2, 4)); p.add_argument('--boy'); p.add_argument('--gurultu', type=int, default=1)
    a = p.parse_args(); t0 = time.time(); d = tempfile.mkdtemp(prefix='buyut_')
    try:
        fps = S.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', a.girdi], capture_output=True, text=True, check=True).stdout.strip().rstrip(',')
        os.makedirs(d + '/g'); os.makedirs(d + '/c')
        # renk kayması olmasın: kaynağın matrisiyle aç, aynı matrisle kapat (yazılı değilse bt709)
        M = S.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_space', '-of', 'csv=p=0', a.girdi], capture_output=True, text=True).stdout.strip().rstrip(',')
        M = {'smpte170m': 'bt601', 'bt470bg': 'bt601'}.get(M, 'bt709'); E = {'bt601': 'smpte170m'}.get(M, 'bt709')
        k = ['ffmpeg', '-v', 'error', '-y', '-ss', str(a.bas)] + (['-t', str(round(a.bit - a.bas, 4))] if a.bit else []) + ['-i', a.girdi] + ['-vf', (f'crop={a.kirp},' if a.kirp else '') + f'scale=in_color_matrix={M}:in_range=tv:out_range=pc,format=rgb24'] + ['-threads', '4', d + '/g/%05d.png']
        S.run(k, check=True); n = len(os.listdir(d + '/g'))
        if not n: sys.exit('KALDI: bu araliktan kare cikmadi')
        with yuva.Yuva('ekran_karti'): r = S.run([X + '/waifu2x-ncnn-vulkan.exe', '-i', d + '/g', '-o', d + '/c', '-n', str(a.gurultu), '-s', str(a.kat), '-m', X + '/models-upconv_7_photo', '-f', 'png'], capture_output=True, text=True, errors='replace')
        m = len(os.listdir(d + '/c'))
        if m != n: sys.exit(f'KALDI: {n} kareden {m} tanesi buyudu\n' + r.stderr[-400:])
        vf = f"scale={a.boy + ':' if a.boy else ''}flags=lanczos:out_color_matrix={M}:out_range=tv,format=yuv420p"
        S.run(['ffmpeg', '-v', 'error', '-y', '-framerate', fps, '-i', d + '/c/%05d.png', '-vf', vf, '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-threads', '8', '-colorspace', E, '-color_primaries', E, '-color_trc', E, '-color_range', 'tv', a.cikti], check=True)
        print(f'GECTI {a.cikti} · {n} kare · {fps} fps · {time.time()-t0:.1f} sn')
    finally: shutil.rmtree(d, ignore_errors=True)
if __name__ == '__main__': main()
