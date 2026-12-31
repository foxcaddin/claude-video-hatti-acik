"""Sayfayı Chrome'da açar, bölüm görüntülerini alır, kusur arar.   python bak.py OZET.html cikti_on_eki [genişlik]
Denetler: yana taşma, kırık resim, betik hatası, yerel bağlantının dosyası var mı, yazı zeminde okunuyor mu (kontrast 3'ün altı)."""
import sys, os
from urllib.parse import unquote
from playwright.sync_api import sync_playwright
yol, cik = os.path.abspath(sys.argv[1]), sys.argv[2]; en = int(sys.argv[3]) if len(sys.argv) > 3 else 1280
KONTRAST = """()=>{const L=c=>{c=c.map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*c[0]+.7152*c[1]+.0722*c[2]};
const R=s=>(s.match(/[\\d.]+/g)||[]).map(Number);const o=[];
document.querySelectorAll('h1,h2,h3,p,li,a,span,b,td,th,code,summary').forEach(e=>{const t=[...e.childNodes].filter(n=>n.nodeType==3).map(n=>n.data).join('').trim();if(!t||!e.offsetParent)return;
let z=e,b=[255,255,255];while(z){const q=R(getComputedStyle(z).backgroundColor);if(q.length&&(q.length<4||q[3]>.5)){b=q.slice(0,3);break}z=z.parentElement}
const f=R(getComputedStyle(e).color).slice(0,3),x=L(f),y=L(b),k=(Math.max(x,y)+.05)/(Math.min(x,y)+.05);if(k<3)o.push(k.toFixed(1)+' '+t.slice(0,50))});return o}"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); s = b.new_page(viewport={'width': en, 'height': 1000}); hata = []
    s.on('console', lambda m: hata.append(m.text) if m.type == 'error' else None); s.on('pageerror', lambda x: hata.append(str(x)))
    s.goto('file:///' + yol.replace('\\', '/')); s.wait_for_timeout(600)
    tas = s.evaluate('document.documentElement.scrollWidth-innerWidth'); kir = s.evaluate('[...document.images].filter(i=>!i.naturalWidth).length'); okunmaz = s.evaluate(KONTRAST)
    bag = s.evaluate("[...document.querySelectorAll('a')].map(a=>a.href)"); yok = [x for x in bag if x.startswith('file:') and not os.path.exists(unquote(x[8:].split('#')[0]))]
    bol = s.query_selector_all('.bant')
    for i, k in enumerate(bol): k.screenshot(path=f'{cik}_{i}.png')
    if not bol: s.screenshot(path=cik + '.png', full_page=True)
    b.close()
kotu = bool(tas > 0 or kir or hata or okunmaz or yok)
print(f'{en}px', 'KALDI' if kotu else 'GEÇTİ', '| yana taşma', tas, '| kırık resim', kir, '| hata', hata, '| okunmayan yazı', okunmaz, '| bağlantı', len(bag), 'olmayan', yok); sys.exit(kotu)
