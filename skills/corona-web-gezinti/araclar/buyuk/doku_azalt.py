"""doku_azalt.py <kok> : aktarimdan sonra ham\\sahne.json'daki dokulari ekran karti butcesine indirir.
Renk dokusu yuzeyi 0,03 m2'den, puruz 0,3 m2'den, kabartma/normal 0,3 m2'den kucuk parcada ortalama degere doner; buyuk PNG'ler JPG olur."""
import json,sys,os,shutil,collections,numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
Image.MAX_IMAGE_PIXELS=None
k=sys.argv[1]; h=k+'/ham/'; asil=h+'sahne_tam.json'
if not os.path.exists(asil) or os.path.getmtime(h+'sahne.json')>os.path.getmtime(asil)+2 and '--yeni' in sys.argv: shutil.copy2(h+'sahne.json',asil)
j=json.load(open(asil,encoding='utf-8-sig')); mal=j['malzemeler']
K=np.fromfile(h+'konum.f32','<f4').reshape(-1,3).astype(float); T=np.fromfile(h+'ucgen.u32','<u4').reshape(-1,3); M=np.fromfile(h+'ucgen_malzeme.u16','<u2')
A=np.linalg.norm(np.cross(K[T[:,1]]-K[T[:,0]],K[T[:,2]]-K[T[:,0]]),axis=1)/2/1e4; ma=np.bincount(M,A,len(mal))
al=collections.defaultdict(float)
for m,a in zip(mal,ma):
    for q in('renkDoku','puruzDoku','normalDoku','kabartmaDoku'):
        if m.get(q): al[(q,m[q])]+=a
ES={'renkDoku':.03,'puruzDoku':.3,'normalDoku':.3,'kabartmaDoku':.3}
ort={}
def orta(f):
    i=np.asarray(Image.open(h+'doku/'+f).convert('RGB').resize((64,64),Image.BOX))/255.; return i
at=sorted({(q,m[q]) for m in mal for q in ('renkDoku','puruzDoku') if m.get(q) and al[(q,m[q])]<ES[q]})
with ThreadPoolExecutor(8) as E: R=list(E.map(lambda x:orta(x[1]),at))
for x,i in zip(at,R): ort[x]=i
# cam: eski malzemede yayilim rengi siyahtir, gecen isigi emilim rengi boyar (<kok>\cam.txt: CAM|ad|ince|emilim rengi|ince cam rengi|emilim uzakligi|taban rengi; Max'ten okunur, yoksa atlanir)
import re
cam={}
for s in (open(sys.argv[1]+'/cam.txt',encoding='utf-8',errors='replace') if os.path.exists(sys.argv[1]+'/cam.txt') else []):
    b=s.strip().split('|')
    if b[0].endswith('CAM') and len(b)>5: f=lambda x:[float(v)/255 for v in re.findall(r'[\d.]+',x)]; cam[b[1]]=(b[2]=='true',f(b[3]),f(b[4]))
nc=0
for m in mal:
    k=cam.get(re.sub(r'#\d+$','',m['ad'])) or cam.get(m['ad'])
    if m['tur']!='pbr' or m['kirilma']<.6 or not k: continue
    m['renkLin']=[round(float(v),4) for v in k[2]] if k[0] else [.97,.97,.97]; m['renkDoku']=None; m['kirilma']=1; m['metal']=0; nc+=1
print('cam rengi duzeltilen',nc)
# ince cam panolar kutu: isik iki yuzden gecer, Corona rengi iki kez carpar (olculdu: render/gezinti = 0.73 0.66 0.61 = rengin kendisi)
KUTU=[a[7:] for a in sys.argv if a.startswith('--kutu=')] # kutu olarak modellenmis ince cam malzemeleri: --kutu=Ad
for m in mal:
    if m.get('ince') and m.get('kirilma')==1 and m['ad'] in KUTU: m['renkLin']=[round(v*v,4) for v in m['renkLin']]
say=collections.Counter()
for m in mal:
    for q,e in ES.items():
        f=m.get(q)
        if not f or al[(q,f)]>=e: continue
        if q=='renkDoku': m['renkLin']=[round(float(v),5) for v in (ort[(q,f)]**2.2).mean((0,1))]
        elif q=='puruzDoku': m['puruz']=round(float(ort[(q,f)][...,0].mean()),4)
        elif q=='kabartmaDoku' or q=='normalDoku': m['kabartmaMiktar']=0
        m[q]=None; say[q]+=1
kul=collections.defaultdict(set)
for m in mal:
    for q in('renkDoku','puruzDoku','normalDoku','kabartmaDoku','opaklikDoku','isimaDoku','gecirgenlikDoku'):
        if m.get(q): kul[m[q]].add(q)
def cevir(f):
    p=h+'doku/'+f
    if not f.lower().endswith('.png') or 'opaklikDoku' in kul[f] or os.path.getsize(p)<250000: return f,f
    y=f[:-4]+'_j.jpg'
    if not os.path.exists(h+'doku/'+y):
        i=Image.open(p).convert('RGB'); s=max(i.size)
        if s>2048: i=i.resize([max(1,round(v*2048/s)) for v in i.size],Image.LANCZOS)
        i.save(h+'doku/'+y,quality=94,subsampling=0)
    return f,y
with ThreadPoolExecutor(8) as E: C=dict(E.map(cevir,list(kul)))
for m in mal:
    for q in('renkDoku','puruzDoku','normalDoku','kabartmaDoku','opaklikDoku','isimaDoku','gecirgenlikDoku'):
        if m.get(q): m[q]=C[m[q]]
yk={C[f] for f in kul}; D=[]
for d in j['dokular']:
    if d['dosya'] in kul:
        y=C[d['dosya']]
        if y!=d['dosya']: d['dosya']=y; d['w'],d['h']=Image.open(h+'doku/'+y).size
        D.append(d)
j['dokular']=D; json.dump(j,open(h+'sahne.json','w',encoding='utf-8'),ensure_ascii=False)
r={q:len({m[q] for m in mal if m.get(q)}) for q in ES}; print('ortalamaya inen',dict(say),'| kalan',r,'| dosya',len(D),'toplam MB',round(sum(os.path.getsize(h+'doku/'+d['dosya']) for d in D)/1e6))
