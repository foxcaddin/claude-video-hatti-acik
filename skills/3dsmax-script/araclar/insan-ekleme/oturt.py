# oturt.py 07_a ... : Flux kisisini temiz kareye oturtur. Kisi (kenari kendi rengiyle), golgesi ve ayarda yazan esya/yansima alinir; gerisi temiz kare.
# ayar.json olculeri kutunun orani (0-1). ekle: [cokgen..] Flux'tan alinan yer; yalniz: kisi maskesi yalniz bu cokgende; cikar: temiz kalan yer
import sys,json,os,cv2,numpy as np
from scipy import ndimage as nd
from flux import W,T,tam
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def oku(p,f=1): return cv2.imdecode(np.fromfile(p,np.uint8),f)
def cok(L,w,h,yum=0):
    m=np.zeros((h,w),np.float32)
    for p in L: cv2.fillPoly(m,[np.int32(np.array(p,float)*[w,h])],1.)
    return G(m,yum) if yum and m.any() else m
def piramit(A,B,m,n=5):                                                              # A ve B'yi maske ile cok olcekli karistir: dikis gorunmez
    ga,gb,gm=[A],[B],[m]
    for _ in range(n): ga.append(cv2.pyrDown(ga[-1])); gb.append(cv2.pyrDown(gb[-1])); gm.append(cv2.pyrDown(gm[-1]))
    X=ga[n]*(1-gm[n][...,None])+gb[n]*gm[n][...,None]
    for i in range(n-1,-1,-1):
        s=(ga[i].shape[1],ga[i].shape[0]); u=lambda z:cv2.pyrUp(z,dstsize=s); X=u(X)+(ga[i]-u(ga[i+1]))*(1-gm[i][...,None])+(gb[i]-u(gb[i+1]))*gm[i][...,None]
    return np.clip(X,0,1)
def duzlem(A,B,q):                                                                   # B'yi A'nin rengine getiren yumusak carpan; golgeler (A'dan koyu yerler) hesaba katilmaz, yani golge kalir
    h,w=q.shape; yy,xx=np.mgrid[:h,:w]; yy=yy/h-.5; xx=xx/w-.5; r=np.log((G(A,3)+.01)/(G(B,3)+.01)); z=np.where(q.ravel())[0]; z=z[::max(1,len(z)//20000)]; V=np.stack([np.ones(len(z)),xx.ravel()[z],yy.ravel()[z]],1); L=r.mean(2).ravel()[z]; wt=np.ones(len(z))
    for _ in range(12): c=np.linalg.lstsq(V*wt[:,None],L*wt,rcond=None)[0]; e=L-V@c; s=np.median(np.abs(e))+.01; wt=np.where(e>0,1/(1+(e/(.8*s))**2),1/(1+(e/(2*s))**2))
    o=np.zeros((h,w,3),np.float32)
    for i in range(3): c=np.linalg.lstsq(V*wt[:,None],r[...,i].ravel()[z]*wt,rcond=None)[0]; o[...,i]=np.exp(c[0]+c[1]*xx+c[2]*yy)
    return np.clip(o,.4,2.6)
def yap(a):
    k,ek=a[:2],a[2:]; n=tam(k); S=json.load(open(W+'/ayar.json')).get(k,{}) if os.path.exists(W+'/ayar.json') else {}
    t=oku(T+n+'.png').astype(np.float32)/255; f=oku(f'{W}/cik/{n}{ek}.png').astype(np.float32)/255; x0,y0,x1,y1=json.load(open(f'{W}/cik/{n}{ek}.json')); h,w=y1-y0,x1-x0
    A=t[y0:y1,x0:x1]; B=f[y0:y1,x0:x1].copy()
    for p in S.get('sil',[]):                                                         # koyu iz: cokgen icindeki acik renkle doldur
        z=cok([p],w,h)>.5; ys_,xs_=np.where(z); esik=np.percentile(B[z].mean(1),70)*.9; kt_=cv2.dilate((z&(B.mean(2)<esik)).astype(np.uint8),np.ones((3,3)))>0; ac=(cv2.dilate(z.astype(np.uint8),np.ones((5,5)))>0)&~kt_&(B.mean(2)>=esik); q=ac.astype(np.float32)+1e-6
        dol=G(B*q[...,None],4)/G(q,4)[...,None]; y_=G((kt_).astype(np.float32),.8)[...,None]; B=B*(1-y_)+dol*y_
    kes=oku(f'{W}/cik/{n}{ek}_kes.png',0)[:h,:w].astype(np.float32)/255
    if 'yalniz' in S: kes=kes*cok(S['yalniz'],w,h,2)
    ga,gb=[G(cv2.cvtColor((z*255).astype(np.uint8),cv2.COLOR_BGR2GRAY),1.4) for z in (A,B)]
    dis=(cv2.dilate((kes>.3).astype(np.uint8),np.ones((41,41)))==0).astype(np.uint8)*255; M=np.eye(2,3,dtype=np.float32); cc=-1
    try: cc,M=cv2.findTransformECC(ga,gb,M,cv2.MOTION_AFFINE,(3,120,1e-6),dis,5)
    except cv2.error: M=np.eye(2,3,dtype=np.float32)
    ko=lambda M:float(np.abs(M@np.float32([[0,0,1],[w,h,1],[w,0,1]]).T-np.float32([[0,w,w],[0,h,0]])).max())
    if ko(M)>12: M=np.eye(2,3,dtype=np.float32)
    wr=lambda z:np.clip(cv2.warpAffine(z,M,(w,h),flags=cv2.INTER_CUBIC+cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE),0,1); B=wr(B); kes=wr(kes); gec=cv2.warpAffine(np.ones((h,w),np.float32),M,(w,h),flags=cv2.INTER_LINEAR+cv2.WARP_INVERSE_MAP,borderValue=0); gec=np.clip((G(cv2.erode((gec>.99).astype(np.uint8),np.ones((9,9)),borderType=cv2.BORDER_REPLICATE).astype(np.float32),3)-.5)*2,0,1)   # hizalama sonrasi bos kalan kenar (cizgilenme) kullanilmaz
    # renk: kisi disindaki yerlerden genis alanli oran (gama uzayinda)
    ks=cv2.dilate((kes>.2).astype(np.uint8),np.ones((25,25)))
    BK=B.copy()
    for s_ in (160,160,70,70):
        d=np.abs(G(A,2.5)-G(BK,2.5)).max(2); lim=.30 if s_==160 else .12; q=((cv2.dilate((d>lim).astype(np.uint8),np.ones((25,25)))==0)&(ks==0)).astype(np.float32)+1e-4
        BK=np.clip(BK*np.clip((G(A*q[...,None],s_)+1e-5)/(G(BK*q[...,None],s_)+1e-5),.6,1.6),0,1)
    for p,q in S.get('ton',[]):                                                       # renk sapmasi: a,b ornek yerden
        m=cok([p],w,h,5); La,Lb=[cv2.cvtColor(z,cv2.COLOR_BGR2LAB) for z in (A,BK)]; r=cok([q],w,h)>.5; Lb[...,1:]=Lb[...,1:]*(1-m[...,None])+np.median(La[r],0)[1:]*m[...,None]; BK=np.clip(cv2.cvtColor(Lb,cv2.COLOR_LAB2BGR),0,1)
    # kisinin rengi: ayni duzeltmenin genis (yumusak) hali
    o=np.clip((G(BK,60)+.01)/(G(B,60)+.01),.6,1.6)**S.get('renk',.8); K=np.clip(B*o*np.float32(S.get('carp',[1,1,1])),0,1)
    for p,c_,y_ in S.get('isik',[]):                                                  # [cokgen, [b,g,r] carpan, yumusaklik px]: kisinin bir yerini koyulastir/ac
        m=cok([p],w,h,y_)[...,None]; K=K*(1-m)+np.clip(K*np.float32(c_),0,1)*m
    for p in S.get('kizil',[]):                                                       # kizarmis ten: cokgende yalniz a>9 olan pikselin kirmizisini kis
        m=cok([p],w,h,3); Lk=cv2.cvtColor(np.float32(K),cv2.COLOR_BGR2LAB); fz=np.maximum(Lk[...,1]-9,0); Lk[...,1]-=fz*.65*m; Lk[...,2]+=fz*.12*m; K=np.clip(cv2.cvtColor(Lk,cv2.COLOR_LAB2BGR),0,1)
    l,c=nd.label(kes>.5); al=nd.sum(kes>.5,l,range(1,c+1)); ki=np.isin(l,[i+1 for i,v in enumerate(al) if v>max(al)*S.get('parca',.02)]); yk=cv2.distanceTransform((~ki).astype(np.uint8),2,5)
    al_=np.where(yk<6,kes,0); al_=np.clip((al_-.12)/.8,0,1)                                    # kenar biraz iceri: arka plan sizmasin
    ic=cv2.erode((kes>.97).astype(np.uint8),np.ones((5,5))).astype(np.float32)+1e-5; F=np.zeros_like(K); wt=np.zeros((h,w,1),np.float32)+1e-6
    for s_ in (2.5,6,14): g=G(ic,s_)[...,None]; F+=G(K*ic[...,None],s_)*(10.**(-s_)); wt+=g*(10.**(-s_))
    F/=wt; e=(ic>.5).astype(np.float32); e=G(e,1.5)[...,None]; F=np.where(ic[...,None]>.5,K,K*np.clip(al_[...,None],0,1)**2+F*(1-np.clip(al_[...,None],0,1)**2))
    ys=np.where(ki)[0]; alt=np.arange(h)[:,None]>ys.min()+(ys.max()-ys.min())*S.get('alt',.35); GE=S.get('golge',110)
    gA,gB=[G(cv2.cvtColor(z,cv2.COLOR_BGR2GRAY),4) for z in (A,BK)]; R=np.clip((gB+.02)/(gA+.02),.3,1); gol=(1-R)*np.clip((1-R-.03)/.05,0,1)*alt*np.clip((GE-yk)/(GE*.5),0,1)*(al_<.99)
    yer=cv2.dilate((al_>.3).astype(np.uint8),np.ones((9,9)))>0; l,c=nd.label((gol>.04)|yer); u=np.unique(l[ki]); gol=G((gol*np.isin(l,u[u>0])).astype(np.float32),4)*(1-cok(S.get('golgesiz',[]),w,h,6))*S.get('golgeguc',1.)
    e=cok(S.get('ekle',[]),w,h,S.get('yum',5)); c_=1-cok(S.get('cikar',[]),w,h,1.2); e=e*c_*gec; al_=al_*c_*gec
    if 'olcek' in S:                                                                  # [oran, cx, cy]: kisiyi ayagindan sabitleyip gercek boyuna getir (insan_denetim.py --kamera-h olcer)
        so,cx,cy=S['olcek']; b0,b1=S.get('bilek',[cy-.05,cy-.16]); yk_=np.arange(h,dtype=np.float32)   # b0 altinda olcek 1 (ayak ve golgesi yerinde), b1 ustunde so
        u=np.clip((b0*h-yk_)/((b0-b1)*h),0,1); sy_=1+(so-1)*u*u*(3-2*u); hed=np.cumsum(sy_[::-1])[::-1]; hed=(b0*h)-(hed-hed[int(b0*h)]); kay=np.interp(yk_,hed,yk_).astype(np.float32); sx_=np.interp(kay,yk_,sy_).astype(np.float32); my=np.repeat(kay[:,None],w,1); mx=cx*w+(np.arange(w,dtype=np.float32)[None]-cx*w)/sx_[:,None]
        wo=lambda z,f=cv2.INTER_CUBIC:cv2.remap(np.float32(z),np.float32(mx),my,f); al_=np.clip(wo(al_,cv2.INTER_LINEAR),0,1); F=np.clip(wo(F),0,1); gol=np.clip(wo(gol,cv2.INTER_LINEAR),0,1)
    tm=np.zeros((h,w),np.float32)                                                     # temas: [cx,cy,rx,ry,aci,guc] taban altina golge (kutu orani)
    for cx,cy,rx,ry,ac_,g_ in S.get('temas',[]):
        for bu,pay in ((1.,.62),(2.1,.38)):
            m=np.zeros((h,w),np.float32); cv2.ellipse(m,(int(cx*w),int(cy*h)),(max(2,int(rx*w*(.9+.1*bu))),max(2,int(ry*h*bu))),ac_,0,360,1.,-1,16); tm=1-(1-tm)*(1-g_*pay*G(m,max(2.,ry*h*.55*bu)))
    A0=A
    if 'dogal' in S:                                                                  # Flux'un kendi zemini ve golgesi: bolge [cokgen..], yum px, kaynak cokgeni (renk icin)
        D=S['dogal']; Zb=cok(D['bolge'],w,h); kd=cv2.dilate((al_>.1).astype(np.uint8),np.ones((9,9)))>0; q=(cok(D.get('renk',D['bolge']),w,h)>.5)&~kd; BF=np.clip(B*duzlem(A,B,q),0,1)*np.float32(D.get('carp',[1,1,1]))
        nk=(~kd).astype(np.float32)+1e-4; lo=lambda z,s=D.get('lo',9):G(z*nk[...,None],s)/G(nk,s)[...,None]; LA,LB=lo(A),lo(BF); r_=np.minimum((LB.mean(2)+.004)/(LA.mean(2)+.004),D.get('ust',1.03)); BF=np.clip(BF*np.clip((LA*r_[...,None]+.004)/(LB+.004),.2,3),0,1)   # rengi oda, golgeyi Flux verir; Flux'un isik lekesi gecmez
        y_=D.get('yum',30); Zs=np.clip(G(cv2.erode(Zb,np.ones((3,3))),y_),0,1); Zs=np.clip((Zs-.15)/.7,0,1); Zs=Zs*gec*(1-cok(D.get('haric',[]),w,h,D.get('hyum',1.2)))
        if D.get('tur')=='golge':                                                     # zemin dokusu farkliysa yalniz golge orani
            r_=G(cv2.cvtColor(np.float32(BF),cv2.COLOR_BGR2GRAY),D.get('s',5)); taban=np.percentile(r_[q],D.get('p',70)); r_=np.clip(r_/taban,.12,1); r_=np.where(kd,np.minimum(r_,1),r_); A=A*(1-Zs[...,None]*(1-r_[...,None]))
        else: A=piramit(np.float32(A),np.float32(BF),np.float32(Zs),D.get('kat',5))
        gol=gol*(1-np.clip(G(cv2.dilate(Zb,np.ones((41,41))),20)*1.5,0,1)); tm=tm*0
        for dx,dy,bl,gu in D.get('sekil',[]):                                          # tabanin kendi bicimiyle golge: kisinin alt parcasi kaydirilip bulaniklastirilir (px)
            am=al_*(np.arange(h)[:,None]>ys.max()-(ys.max()-ys.min())*D.get('pay',.06)); tm=1-(1-tm)*(1-gu*G(cv2.warpAffine(np.float32(am),np.float32([[1,0,dx],[0,1,dy]]),(w,h)),bl)*Zs)
        if 'kisi' in D: kz=cok(D['kisi'],w,h,D.get('kyum',14)); K2=np.clip(B*duzlem(A0,B,q),0,1)*np.float32(D.get('carp',[1,1,1])); F=F*(1-kz[...,None])+K2*kz[...,None]
    zem=A*(1-gol[...,None])*(1-tm[...,None]*np.float32([1.,.98,.95])); zem=zem*(1-e[...,None])+BK*e[...,None]; X=zem*(1-al_[...,None])+F*al_[...,None]
    yy,xx=np.mgrid[:h,:w]; ke=np.full((h,w),99.,np.float32); H0,W0=t.shape[:2]
    for v,s in ((yy,y0>0),(xx,x0>0),(h-1-yy,y1<H0),(w-1-xx,x1<W0)):
        if s: ke=np.minimum(ke,v)
    kt=np.clip(ke/14,0,1); X=A0*(1-kt[...,None])+X*kt[...,None]
    Y=t.copy(); Y[y0:y1,x0:x1]=X; cv2.imwrite(f'{W}/cik/{n}_son.png',(Y*255).round().astype(np.uint8))
    ks_=np.zeros(t.shape[:2],np.uint8); ks_[y0:y1,x0:x1]=(al_*255).astype(np.uint8); cv2.imwrite(f'{W}/cik/{n}_kisi.png',ks_)
    # Photoshop katmani: sonuc rengi + degisen yerin maskesi
    m=np.clip(np.abs(X-A0).max(2)*255/1.5,0,1); m=np.maximum(cv2.dilate(m,np.ones((3,3))),np.maximum(al_,e)); Mk=np.zeros(t.shape[:2],np.float32); Mk[y0:y1,x0:x1]=np.where(m>.03,1,0); cv2.imwrite(f'{W}/cik/{n}_mask.png',(Mk*255).astype(np.uint8))
    np.savez_compressed(f'{W}/cik/{n}_ara.npz',bk=(BK*255).round().astype(np.uint8)); print(n,ek,'kayma %.1f px'%ko(M),'uyum %.3f'%cc,'kisi %%%.1f'%(ki.mean()*100),'boy px',ys.max()-ys.min(),flush=True)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as P: list(P.map(yap,sys.argv[1:]))
