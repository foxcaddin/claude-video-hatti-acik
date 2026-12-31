"""duzlem_bul.py <kok> [en_az_m2] : duz ve parlak yuzeyleri (aynalar, tezgahlar, cam) proje.json duzlem satiri olarak listeler. Puruz dokusu varsa ortalamasi okunur."""
import json,sys,os,numpy as np
from PIL import Image
k=sys.argv[1]; mn=float(sys.argv[2]) if len(sys.argv)>2 else .12; h=k+'/ham/'
j=json.load(open(h+'sahne.json',encoding='utf-8-sig')); mal=j['malzemeler']
K=np.fromfile(h+'konum.f32','<f4').reshape(-1,3).astype(float); T=np.fromfile(h+'ucgen.u32','<u4').reshape(-1,3); M=np.fromfile(h+'ucgen_malzeme.u16','<u2')
a=K[T[:,0]]; n=np.cross(K[T[:,1]]-a,K[T[:,2]]-a); L=np.linalg.norm(n,axis=1); n/=np.maximum(L,1e-9)[:,None]; A=L/2/1e4; c=(a+K[T[:,1]]+K[T[:,2]])/3; d=(n*c).sum(1)
od=[(o['ad'],r) for o in json.load(open(k+'/proje.json',encoding='utf-8'))['odalar'] for r in o['dikdortgenler']]; g={}
def pr(m):
    f=m['puruzDoku']
    if not f: return m['puruz']
    if f not in g: g[f]=float(np.asarray(Image.open(h+'doku/'+f).convert('L').resize((64,64))).mean()/255)
    return g[f]
R=[]
for i,m in enumerate(mal):
    if m['tur']!='pbr' or pr(m)>.36: continue
    s=np.where(M==i)[0]
    if A[s].sum()<mn: continue
    q={}
    for x in s: q.setdefault((*np.round(n[x],2),round(d[x]/.5)*.5),[]).append(x)
    for b,v in q.items():
        ar=A[v].sum()
        if ar<mn: continue
        o=np.average(c[v],0,A[v]); y=o+n[v[0]]*15; oda=[p for p,r in od if r[0]<=y[0]<=r[2] and r[1]<=y[1]<=r[3]]
        if oda and -1<b[2]: R.append((ar,m['ad'],round(pr(m),2),m['kirilma'],m['metal'],[float(t) for t in b],[int(t) for t in o],oda[0]))
for r in sorted(R,key=lambda r:(r[2]>.3,-r[0])): print('%.2f'%r[0],*r[1:])
