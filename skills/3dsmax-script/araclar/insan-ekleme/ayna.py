# ayna.py 11 23 : oturt.py'den SONRA; ayna camini duzeltir -> cik/<ad>_son.png, _mask.png uzerine yazar
import sys,json,cv2,numpy as np
from flux import W,T,tam
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s); ok=lambda p,f=1:cv2.imdecode(np.fromfile(p,np.uint8),f)
def yaz(n,Y,t):
    cv2.imwrite(f'{W}/cik/{n}_son.png',(np.clip(Y,0,1)*255).round().astype(np.uint8)); d=np.abs(Y-t).max(2)*255; cv2.imwrite(f'{W}/cik/{n}_mask.png',((cv2.dilate(d,np.ones((3,3)))>.6)*255).astype(np.uint8))
def yama(k,harf):   # camin ici baska uretimden
    n=tam(k); t=ok(T+n+'.png').astype(np.float32)/255; s=ok(f'{W}/cik/{n}_son.png').astype(np.float32)/255; f=ok(f'{W}/cik/{n}_{harf}.png').astype(np.float32)/255; x0,y0,x1,y1=json.load(open(f'{W}/cik/{n}_{harf}.json')); P=json.load(open(W+'/ayar.json'))['ayna'+k]
    A,B=t[y0:y1,x0:x1],f[y0:y1,x0:x1]; h,w=A.shape[:2]; c=np.zeros((h,w),np.uint8); cv2.fillPoly(c,[np.int32(np.array(P['cam'])*[w,h])],1); R=P.get('cevre',[0,0,1,1]); q=np.zeros((h,w),np.uint8); q[int(R[1]*h):int(R[3]*h),int(R[0]*w):int(R[2]*w)]=255; q[c>0]=0
    f4=lambda q:np.float32(q)*np.float32([w,h]); B=np.clip(cv2.warpPerspective(B,cv2.getPerspectiveTransform(f4(P['ham']),f4(P['cam'])),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,1); cc=1; M=np.eye(2)   # Flux caminin dort kosesi -> temiz camin dort kosesi
    u=np.zeros((h,w),np.uint8); cv2.fillPoly(u,[np.int32(np.array(P['bos'])*[w,h])],1); o=np.median(A[u>0],0)/np.maximum(np.median(B[u>0],0),1e-3); B=np.clip(B*np.clip(o,.6,1.6)*np.float32(P.get('carp',[1,1,1])),0,1)
    if 'oturt' in P:   # yansimadaki kisi hesaplanan yere ve boya (kamera yuksekligi + ayna acisi); arkasi temiz camdan
        O=P['oturt']; cam8=c.copy(); gc=np.where(cam8>0,cv2.GC_PR_BGD,cv2.GC_BGD).astype(np.uint8); bx,by=O['bas']; yy,xx=np.mgrid[:h,:w].astype(np.float32)
        gc[(cam8>0)&(yy>by-10)&(np.abs(xx-bx)<75)]=cv2.GC_PR_FGD; gc[(cam8>0)&(yy>by+190)]=cv2.GC_PR_FGD; gc[(cam8>0)&(yy>by+30)&(yy<by+130)&(np.abs(xx-bx)<35)]=cv2.GC_FGD; gc[(cam8>0)&(yy>by+230)]=cv2.GC_FGD; gc[(cam8>0)&(yy<by-12)]=cv2.GC_BGD
        cv2.grabCut((B*255).astype(np.uint8),gc,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); km=np.isin(gc,(1,3)).astype(np.uint8); nn,l,st,_=cv2.connectedComponentsWithStats(km); km=(l==1+int(st[1:,4].argmax())).astype(np.float32); km=G(cv2.erode(km,np.ones((3,3))),1.)
        hx,hy=O['hedef']; sy_=by+(yy-hy)/O['sy']; r=np.clip((sy_-O['rampa'][0])/(O['rampa'][1]-O['rampa'][0]),0,1); r=r*r*(3-2*r); sxk=O['sx'][0]+(O['sx'][1]-O['sx'][0])*r; sx_=bx+(xx-hx)/sxk
        xs=np.where(cam8.any(0))[0]; sx_=np.clip(sx_,xs.min()+3,xs.max()-3)
        km=np.clip(cv2.remap(km,np.float32(sx_),np.float32(sy_),cv2.INTER_LINEAR),0,1)[...,None]; B=np.clip(cv2.remap(B,np.float32(sx_),np.float32(sy_),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,1)*km+A*(1-km)
    c=G(c.astype(np.float32),.9)
    if 'kisi' in P: kk=np.zeros((h,w),np.float32); cv2.fillPoly(kk,[np.int32(np.array(P['kisi'])*[w,h])],1.); c=c*G(kk,9)                    # camin yalniz kisi cevresi
    c=c[...,None]; Y=s.copy(); z=Y[y0:y1,x0:x1]; Y[y0:y1,x0:x1]=z*(1-c)+B*c; yaz(n,Y,t); print(k,'uyum %.3f'%cc,'oran',o.round(2),M.round(3).tolist())
def renk(k):   # yansimanin giysisi gercek giysinin rengine: [yer cokgeni, ornek cokgeni, parlaklik orani]
    n=tam(k); t=ok(T+n+'.png').astype(np.float32)/255; s=ok(f'{W}/cik/{n}_son.png').astype(np.float32)/255; P=json.load(open(W+'/ayar.json'))['ayna'+k]; x0,y0,x1,y1=json.load(open(f'{W}/cik/{n}_a.json')); w,h=x1-x0,y1-y0
    L=cv2.cvtColor(s[y0:y1,x0:x1],cv2.COLOR_BGR2LAB); ks=ok(f'{W}/cik/{n}_kisi.png',0)[y0:y1,x0:x1].astype(np.float32)/255; O=L.copy()
    for yer,orn,g in P['renk']:
        m,q=[np.zeros((h,w),np.float32) for _ in 'ab']; cv2.fillPoly(m,[np.int32(np.array(yer)*[w,h])],1.); cv2.fillPoly(q,[np.int32(np.array(orn)*[w,h])],1.); m=G(m,2)*ks; z=(m>.5); r=q>.5
        a_=np.median(O[z],0); b_=np.median(O[r],0); print(k,'yansima',a_.round(1),'gercek',b_.round(1)); N=O.copy(); N[...,0]=np.clip(O[...,0]*(b_[0]*g/a_[0]),0,100); N[...,1:]=b_[1:]+(O[...,1:]-a_[1:])*.5; O=O*(1-m[...,None])+N*m[...,None]
    Y=s.copy(); Y[y0:y1,x0:x1]=np.clip(cv2.cvtColor(O,cv2.COLOR_LAB2BGR),0,1); yaz(n,Y,t)
for a in sys.argv[1:]:
    P=json.load(open(W+'/ayar.json'))['ayna'+a]; renk(a) if 'renk' in P else yama(a,P.get('harf','m'))   # renk: yalniz giysi rengi esitlenir; yoksa camin ici baska uretimden
