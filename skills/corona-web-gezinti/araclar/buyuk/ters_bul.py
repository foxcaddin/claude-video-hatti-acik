"""ters_bul.py <kok> : her nesnenin bagli parcalarinda yuz yonunu isaretli hacimle sinar; ice donuk parcalari listeler (is\\ters.json)"""
import json,sys,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
h=sys.argv[1]+'/ham/'; j=json.load(open(h+'sahne.json',encoding='utf-8-sig')); ns=j['nesneler']
K=np.fromfile(h+'konum.f32','<f4').reshape(-1,3).astype(float); T=np.fromfile(h+'ucgen.u32','<u4').reshape(-1,3)
_,w=np.unique(np.round(K,3),axis=0,return_inverse=True); w=w.ravel(); W=w[T]; n=w.max()+1
no=np.zeros(len(T),int)
for i,o in enumerate(ns):
    a=o['tIlk']; c=o['tSay']; no[a:a+c]=i
# parca = ayni nesnede ortak koseli ucgenler
key=np.unique(np.c_[np.repeat(no,3),W.ravel()],axis=0,return_inverse=True)[1].ravel().reshape(-1,3); m=key.max()+1
g=coo_matrix((np.ones(len(T)*2),(np.r_[key[:,0],key[:,1]],np.r_[key[:,1],key[:,2]])),(m,m)); _,l=connected_components(g,False); p=l[key[:,0]]; P=p.max()+1
a,b,c=K[T[:,0]],K[T[:,1]],K[T[:,2]]; cr=np.cross(b-a,c-a); A=np.linalg.norm(cr,axis=1)/2; me=(a+b+c)/3
sA=np.bincount(p,A,P); M=np.stack([np.bincount(p,A*me[:,k],P) for k in range(3)],1)/np.maximum(sA,1e-12)[:,None]
vol=np.bincount(p,np.einsum('ij,ij->i',a-M[p],cr)/6,P); r=vol/np.maximum(sA,1e-9)**1.5; obj=np.zeros(P,int); obj[p]=no; cnt=np.bincount(p,minlength=P)
R=[(float(sA[q]),float(r[q]),ns[obj[q]]['ad'],int(cnt[q]),M[q].round().tolist()) for q in np.where((r<-.004)&(sA>150))[0]]; R.sort(reverse=True)
print(len(R),'ice donuk parca'); 
for x in R[:60]: print('%.0f cm2 oran %.3f'%x[:2],*x[2:])
json.dump(R,open(sys.argv[1]+'/ters.json','w'))
