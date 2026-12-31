#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""dinlet.py - bitmis filmleri numaralayip tek kucuk dosyada birlestirir: Gemini gibi duyan bir goze tek seferde dinletmek icin.
  python dinlet.py cikti.mp4 film1.mp4 film2.mp4 ... [--mb 9.5]     sol ustte "FILM 3" etiketi, filmler arasinda 1 sn sessiz siyah
Cikti yaninda <cikti>.txt: her filmin numarasi, adi ve birlesik dosyadaki baslangic saniyesi. Tarayici yukleme siniri 10 MB."""
import argparse, os, subprocess as S, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
def sure(f): return float(S.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
def main():
    sys.stdout.reconfigure(encoding='utf-8'); p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('cikti'); p.add_argument('film', nargs='+'); p.add_argument('--mb', type=float, default=9.5); a = p.parse_args()
    t = tempfile.mkdtemp(prefix='dinlet_'); D = [sure(f) for f in a.film]; top = sum(D) + len(D); kb = a.mb * 8e3 / top - 72; W, H = 360, 640
    if kb < 90: print(f'UYARI goruntu {kb:.0f} kbit/sn: cok film var, dosyayi bol')
    y = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 30)
    def par(i):
        e = Image.new('RGBA', (150, 44), (0, 0, 0, 215)); ImageDraw.Draw(e).text((10, 4), f'FILM {i + 1}', font=y, fill='#ffe040'); e.save(f'{t}/{i}.png')
        S.run(['ffmpeg', '-v', 'error', '-y', '-i', a.film[i], '-i', f'{t}/{i}.png', '-filter_complex', f'[0:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=12[v];[v][1:v]overlay=0:0,tpad=stop_duration=1:color=black,format=yuv420p[o];[0:a]aresample=48000,apad=pad_dur=1[s]', '-map', '[o]', '-map', '[s]', '-t', f'{D[i] + 1:.3f}', '-c:v', 'libx264', '-preset', 'veryfast', '-b:v', f'{kb:.0f}k', '-maxrate', f'{kb * 1.4:.0f}k', '-bufsize', f'{kb * 3:.0f}k', '-c:a', 'aac', '-b:a', '64k', '-ac', '1', f'{t}/{i}.mp4'], check=True)
    with ThreadPoolExecutor(4) as ex: list(ex.map(par, range(len(D))))
    open(f'{t}/l.txt', 'w').write(''.join(f"file '{t}/{i}.mp4'\n".replace('\\', '/') for i in range(len(D)))); S.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{t}/l.txt', '-c', 'copy', '-movflags', '+faststart', a.cikti], check=True)
    n, L = 0, []
    for i, f in enumerate(a.film): L.append(f'FILM {i + 1}\t{int(n // 60)}:{n % 60:04.1f}\t{D[i]:.1f} sn\t{os.path.basename(f)}'); n += sure(f'{t}/{i}.mp4')
    open(a.cikti + '.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n'); mb = os.path.getsize(a.cikti) / 1e6; print('\n'.join(L)); print(f'{"GECTI" if mb <= 10 else "KALDI: 10 MB ustu"} {a.cikti} {mb:.1f} MB, {n:.0f} sn')
if __name__ == '__main__': main()
