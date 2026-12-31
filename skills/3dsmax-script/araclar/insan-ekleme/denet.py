# denet.py [08 11 ..] [--teslim] : insan_denetim.py'yi butun karelerde calistirir -> INSAN_IS/denet ; olculer ayar.json "denet" bolumunden
# "denet": {"11": {"ayna": ".02,.25,.24,.85", "kamera_h": 122, "boy": "148,192"}}
import sys,os,json,subprocess
from concurrent.futures import ThreadPoolExecutor as TP
from flux import W,T,U,tam
D=json.load(open(W+'/ayar.json')).get('denet',{}); ARAC=os.path.expanduser('~/.claude/tools/insan_denetim.py')
def f(k):
    n=tam(k); a=D.get(k,{}); d=f'{U}/{n}.png' if '--teslim' in sys.argv else f'{W}/cik/{n}_son.png'
    c=[sys.executable,ARAC,T+n+'.png',d,'--ad',k,'--cikti',W+'/denet','--maske',f'{W}/cik/{n}_kisi.png']
    if 'ayna' in a: c+=['--ayna',a['ayna']]
    if 'kamera_h' in a: c+=['--kamera-h',str(a['kamera_h']),'--boy',a.get('boy','148,192')]
    p=subprocess.run(c,capture_output=True,text=True); return (p.stdout+p.stderr[-300:]).strip()
K=[a for a in sys.argv[1:] if a[0]!='-'] or sorted({f[:2] for f in os.listdir(W+'/cik') if f.endswith('_son.png')})
with TP(6) as P: print('\n'.join(P.map(f,K)))
