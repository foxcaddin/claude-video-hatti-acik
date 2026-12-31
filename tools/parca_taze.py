# Bitmis parcalar bugunku kodla ayni mi? Kukla ya da motor sonradan duzelirse, once cizilmis parca filmde ESKI hâliyle kalir; bu arac onu bulur.
#   python parca_taze.py <film kod klasoru> <sahne modulu> [--adim 14] [--is 3] [--kareler hazir_kare_klasoru] [--cikti klasor]
# Her parcadan ~14 karede bir ornek cizilir (en az 2), parcadaki kareyle karsilastirilir. 20x20 kutuda parlaklik farki 7'yi gecen kutu sayilir.
# ESKI: parcanin orneklerinin en az ucte biri 8 kutudan cok farkli. BAK: tek tuk kare farkli (sonradan yamalanmis olabilir). Cikis kodu: ESKI varsa 1.
# Cizimden SONRA bilerek degistirilen parca (isik acildi, sonradan nesne eklendi) <kod>/out/_sonradan.txt dosyasina yazilir, satir basina "1800 sebep": BILEREK diye gosterilir, kusur sayilmaz.
# Cizim karti yorar: cok surecli filmde --is 3'u gecme, once oteki cizimlerin bitmesini bekle. taze_*.jpg'ye bak: yeni daha iyiyse o plani BASTAN cizdir.
import sys,os,glob,shutil,subprocess,argparse,numpy as np
CIZ='''import sys,os,importlib,numpy as np,cv2
k,mod,D=sys.argv[1:4]; L=list(map(int,sys.argv[4].split(','))); os.chdir(k); sys.path.insert(0,k); sys.argv=['x']; S=importlib.import_module(mod)
if hasattr(S,'kendi'): S.kendi=None
ciz=S.film if hasattr(S,'film') else (lambda f:S.kare(f,5 if S.KM-14<=f<S.KM+45 else 3)) if hasattr(S,'KM') and 'sub' in S.kare.__code__.co_varnames[:2] else S.kare
for f in L:
    y=f'{D}/y_{f:04d}.png'
    if not os.path.exists(y): cv2.imwrite(y+'.tmp.png',(np.clip(ciz(f),0,1)*255+.5).astype(np.uint8)[...,::-1]); os.replace(y+'.tmp.png',y)
'''
def sayi(p): return int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip().strip(','))
def main():
    import cv2
    a=argparse.ArgumentParser(); a.add_argument('kod'); a.add_argument('modul'); a.add_argument('--adim',type=int,default=14); a.add_argument('--is',dest='n',type=int,default=3); a.add_argument('--kareler'); a.add_argument('--cikti'); o=a.parse_args()
    k=os.path.abspath(o.kod).replace('\\','/'); C=os.path.abspath(o.cikti or k+'/../qc/taze').replace('\\','/'); D=os.path.abspath(o.kareler or C+'/kareler').replace('\\','/'); os.makedirs(C,exist_ok=True); os.makedirs(D,exist_ok=True)
    P=[(p,int(os.path.basename(p)[2:-4]),sayi(p)) for p in sorted(glob.glob(k+'/out/p_*.mp4')) if os.path.basename(p)[2:-4].isdigit()]
    if not P: sys.exit('HATA: '+k+'/out icinde p_XXXX.mp4 yok')
    if o.kareler: L=sorted(int(os.path.basename(p)[2:-4]) for p in glob.glob(D+'/y_*.png') if os.path.basename(p)[2:-4].isdigit() and os.path.getsize(p))
    else:
        L=[]
        for _,b,n in P: q=max(2,round(n/o.adim)); L+=[b+int((i+.5)*n/q) for i in range(q)]
        L=sorted(set(L)); open(C+'/_ciz.py','w',encoding='utf8').write(CIZ); I=[subprocess.Popen([sys.executable,C+'/_ciz.py',k,o.modul,D,','.join(map(str,L[i::o.n]))]) for i in range(min(o.n,len(L)))]
        if any([p.wait() for p in I]): sys.exit('HATA: ornek kareler cizilemedi, denetim YAPILMADI')
    eski=[]; bak=[]; toplam=0; sayfa=[]; q=k+'/out/_sonradan.txt'; bil=dict((int(x.split(None,1)[0]),x.split(None,1)[1].strip()) for x in open(q,encoding='utf-8') if x.strip()) if os.path.exists(q) else {}
    for p,b,n in P:
        F=[f for f in L if b<=f<b+n]; R=[]; v=cv2.VideoCapture(p)
        for f in F:
            v.set(1,f-b); ok,x=v.read(); y=cv2.imread(f'{D}/y_{f:04d}.png')
            if not ok or y is None or x.shape!=y.shape: sys.exit(f'HATA: {f}. kare okunamadi ya da boyu farkli, denetim YAPILMADI')
            h,w=x.shape[0]//20*20,x.shape[1]//20*20; m=np.abs(cv2.cvtColor(x,6).astype(int)-cv2.cvtColor(y,6).astype(int))[:h,:w].reshape(h//20,20,w//20,20).mean((1,3))>7; R.append((int(m.sum()),f,x,y,m))
        toplam+=len(R)
        if not R: print(f'BAK    {os.path.basename(p)}: ornek kare yok'); bak.append(b); continue
        c=[r for r in R if r[0]>8]
        if not c: continue
        e=max(R,key=lambda r:r[0]); yy,xx=np.nonzero(e[4]); yer=(int(xx.min()*20),int(yy.min()*20),int(xx.max()*20+20),int(yy.max()*20+20)); T='ESKI' if len(c)*3>=len(R) else 'BAK '
        if b in bil: print(f'BILEREK {os.path.basename(p)}: {bil[b]}'); continue
        (eski if T=='ESKI' else bak).append(b)
        print(f'{T}   {os.path.basename(p)} ({b}-{b+n-1}, {b/30:.1f}. sn): {len(R)} ornegin {len(c)} tanesi farkli, en cok {e[0]} kutu, kare {e[1]}, yer {yer}')
        g=int(min(w,max(300,max(yer[2]-yer[0],yer[3]-yer[1])*1.25))); X=int(min(max((yer[0]+yer[2])/2-g/2,0),w-g)); Y=int(min(max((yer[1]+yer[3])/2-g/2,0),h-g)); q=[]
        for im,t in ((e[2],f'{e[1]} filmde'),(e[3],f'{e[1]} bugunku kod')): z=cv2.resize(im[Y:Y+g,X:X+g],(340,340),interpolation=cv2.INTER_AREA if g>340 else cv2.INTER_CUBIC); cv2.putText(z,t,(6,26),0,.7,(0,0,0),4); cv2.putText(z,t,(6,26),0,.7,(255,255,255),2); q.append(z)
        sayfa.append(np.vstack(q))
    if not o.kareler: os.remove(C+'/_ciz.py'); shutil.rmtree(D,ignore_errors=True)   # ornek kareler buyuk (kare basina 3 MB); sayfa yeter
    for i in range(0,len(sayfa),6): cv2.imwrite(f'{C}/taze_{i//6+1}.jpg',np.hstack(sayfa[i:i+6]),[1,90])
    print(f'{"KALDI" if eski else "GECTI"}  {len(P)} parca, {toplam} ornek kare: {len(eski)} eski, {len(bak)} bakilacak'+(f' · bak: {C}/taze_*.jpg' if sayfa else '')); sys.exit(1 if eski else 0)
if __name__=='__main__': main()
