#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Kapanan terminallerde yarım kalmış işleri bulur (yalnız okur).
   python yarim_is.py [gün=3] [--hepsi]          son günlerin terminalleri
   python yarim_is.py kapat <oturum> "neden"     kullanıcı vazgeçtiyse ya da iş bittiyse bir daha gösterme
Neden var: 2026-12-23'te üç iş terminal kapanınca yarım kaldı, notlarda ya hiç yazmıyordu ya "karar bekleniyor" yazıyordu.
İki belirti: (1) tur bitmeden kesilmiş (son hareketten sonra turn_duration yok), (2) arka plan işi sonuç vermeden kapanmış.
Sayılmaz: terminalin TaskStop ile bilerek durdurduğu iş, kullanıcının "dur" yazdığı iş, yardımcısı hâlâ çalışan terminal."""
import sys, os, re, json, glob, time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta
sys.stdout.reconfigure(encoding='utf-8')
EV = os.path.expanduser('~/.claude'); KAPALI = os.path.join(EV, 'tools', 'yarim_is_kapali.json')
kapali = json.load(open(KAPALI, encoding='utf8')) if os.path.exists(KAPALI) else {}
if len(sys.argv) > 2 and sys.argv[1] == 'kapat':
    kapali[sys.argv[2][:8]] = {'neden': ' '.join(sys.argv[3:]), 'tarih': datetime.now().isoformat(timespec='minutes')}
    json.dump(kapali, open(KAPALI, 'w', encoding='utf8'), ensure_ascii=False, indent=1); print('kapatıldı:', sys.argv[2][:8]); sys.exit()
hepsi = '--hepsi' in sys.argv; gun = next((float(x) for x in sys.argv[1:] if re.fullmatch(r'[\d.]+', x)), 3)
SISTEM = ('<task-notification', '<command-', '<local-command', 'This session is being continued', '<system-reminder', '[Request interrupted', '[SYSTEM', 'Caveat:', 'Another Claude session')
DUR = re.compile(r'\s*(dur|durdur|iptal|vazge[cç]\w*|bo[sş]\s?ver\w*|stop)\W*$', re.I); BASLA = re.compile(r'(?:running in background with ID: |Task ID: |agentId: |task_id"?: ?"?)([a-z0-9]{8,20})'); yerel = lambda t: datetime.fromisoformat(t.replace('Z', '+00:00')).replace(tzinfo=None) + (datetime.now() - datetime.utcnow())


def oku(f):
    r = dict(istek='', istek_t=None, soz='', son=None, tur=None, basla={}, bitti={}, dur=False)
    for l in open(f, encoding='utf8', errors='replace'):
        if len(l) > 150000 and '<task-id>' not in l:  # resimli dev satır: yalnız saati gerekir
            z = re.search(r'"timestamp": ?"([^"]+)"', l[-3000:]) or re.search(r'"timestamp": ?"([^"]+)"', l)
            if z and '"isSidechain":true' not in l[:600]: r['son'] = max(r['son'] or '', z.group(1))
            continue
        try: d = json.loads(l)
        except ValueError: continue
        t = d.get('timestamp'); tip = d.get('type')
        if tip == 'queue-operation' and isinstance(d.get('content'), str) and DUR.match(d['content']): r['dur'] = True; continue
        if not t or d.get('isSidechain'): continue
        if tip == 'system' and d.get('subtype') == 'turn_duration': r['tur'] = t; continue
        if '<task-id>' in l:
          for i, s in re.findall(r'<task-id>([a-z0-9]+)</task-id>.*?<status>(\w+)</status>', l.replace('\\n', ' ')): r['bitti'][i] = s
        if tip not in ('user', 'assistant') or d.get('isMeta'): continue
        c = (d.get('message') or {}).get('content'); p = [{'type': 'text', 'text': c}] if isinstance(c, str) else (c or [])
        for x in p:
            if x.get('type') == 'tool_result':
                y = x.get('content'); y = y if isinstance(y, str) else ' '.join(z.get('text', '') for z in y or [] if isinstance(z, dict)); r['son'] = t
                if 'background' in y[:400] or 'Async agent launched' in y[:200]:
                    for i in BASLA.findall(y[:600]): r['basla'][i] = t
            elif x.get('type') == 'tool_use':
                r['son'] = t; r['dur'] = False
                if x['name'] in ('TaskStop', 'KillShell'): r['bitti'][str(x['input'].get('task_id') or x['input'].get('shell_id'))] = 'durduruldu'
            elif x.get('type') == 'text' and x['text'].strip():
                if tip == 'assistant': r['soz'] = x['text']; r['son'] = t
                elif x['text'].startswith('[Request interrupted') or DUR.match(x['text']): r['dur'] = True
                elif not x['text'].lstrip().startswith(SISTEM): r['istek'], r['istek_t'], r['son'], r['dur'] = x['text'], t, t, False
    return r


def ana():
  bul = 0; bak = 0; ben = os.environ.get('CLAUDE_CODE_SESSION_ID', '')[:8]
  L = [f for f in sorted(glob.glob(EV + '/projects/*/*.jsonl'), key=os.path.getmtime) if time.time() - os.path.getmtime(f) <= gun * 86400 and os.path.basename(f)[:8] != ben]
  with ProcessPoolExecutor(min(4, max(1, len(L)))) as havuz: S = list(havuz.map(oku, L))
  for f, r in zip(L, S):
    ad = os.path.basename(f)[:8]
    if not r['istek_t']: continue
    bak += 1; ara = (datetime.now() - yerel(r['son'])).total_seconds() / 60; neden = []
    if not r['tur'] or r['son'] > r['tur']: neden.append('tur bitmeden kesilmiş')
    kopuk = [i for i in r['basla'] if r['bitti'].get(i) in (None, 'stopped')]
    if kopuk: neden.append(f'{len(kopuk)} arka plan işi sonuçsuz')
    alt = max((os.path.getmtime(x) for x in glob.glob(f[:-6] + '/subagents/**/*.jsonl', recursive=True)), default=0); ara = min(ara, (time.time() - alt) / 60)
    if r['dur']: neden = []
    durum = 'KAPALI' if ad in kapali else 'ÇALIŞIYOR' if ara < 20 and neden else 'YARIM' if neden else 'bitti'
    bul += durum == 'YARIM'
    if durum == 'YARIM' or hepsi:
        kisa = lambda s, n: re.sub(r'\s+', ' ', s)[:n]
        print(f"{durum:9} {ad}  {yerel(r['son']):%d.%m %H.%M}  {', '.join(neden)}{' · ' + kapali[ad]['neden'] if ad in kapali else ''}\n          son istek ({yerel(r['istek_t']):%d.%m %H.%M}): {kisa(r['istek'], 150)}\n          son söz: {kisa(r['soz'], 190)}")
  print(f'\n{bak} terminale bakıldı, {bul} yarım iş' + ('' if bul else ' yok')); sys.exit(1 if bul else 0)


if __name__ == '__main__': ana()
