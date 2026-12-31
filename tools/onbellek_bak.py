# -*- coding: utf-8 -*-
"""Chrome'da bir sitenin önbelleğini SİLMEDEN ÖNCE içine bakar; hiçbir şey silmez.
  python -I -X utf8 onbellek_bak.py firefly.adobe.com --kopya D:/ C:/Users/X/Downloads [--cikar KLASOR]
Video ve görselleri sayar, aynı görüntünün kopyası verilen klasörlerde duruyor mu arar
(C2PA gibi ek bilgi eklenmiş kopyalar da tanınır). --cikar: kopyası olmayanları klasöre yazar.
Çıkış: 0 = medya yok ya da hepsinin kopyası var; 1 = kopyasız medya var, silme, kullanıcıya sor; 2 = okunamadı ya da arama yarım kaldı."""
import os,sys,io,glob,time,struct,queue,hashlib,argparse,threading
CH=os.path.expandvars(r'%LOCALAPPDATA%\Google\Chrome\User Data'); TUR={'mp4':'video','png':'görsel','jpg':'görsel','webp':'görsel'}
MED=('.mp4','.mov','.png','.jpg','.jpeg','.webp'); ATLA={'node_modules','$recycle.bin','system volume information','.git'}
oz=lambda b:hashlib.sha1(b).hexdigest()

def klasorler(site):
    for d in (r'\*\Service Worker\CacheStorage\*\index.txt',r'\*\WebStorage\*\CacheStorage\index.txt',r'\*\WebStorage\*\CacheStorage\*\index.txt'):
        for i in glob.glob(glob.escape(CH)+d):
            if ('//'+site).encode() in open(i,'rb').read(): yield os.path.dirname(i)

def govde(b):
    """Chrome 'simple cache' kaydı: başlık 24 + anahtar + gövde + son 24 + üstbilgi + (özet 32) + son 24"""
    if len(b)<72 or b[:8]!=bytes.fromhex('305c72a71b6dfbfc'): return None
    kl=struct.unpack_from('<I',b,12)[0]; fl,_,s0=struct.unpack_from('<III',b,len(b)-16); son=len(b)-48-(32 if fl&2 else 0)-s0
    return b[24+kl:son] if son>=24+kl and b[son:son+8]==bytes.fromhex('d8410d97456ffaf4') else None

def kayitlar(k):
    for a,_,x in os.walk(k):
        for f in x:
            if f.endswith('_0'):
                p=a+'\\'+f
                try: b=open(p,'rb').read(); s=os.stat(p)
                except OSError: continue
                yield min(s.st_mtime,s.st_ctime),p,govde(b)

def kimlik(f,n):
    """görüntü verisinin özeti; dosyaya eklenen bilgi sonucu değiştirmez"""
    f.seek(0); h=f.read(16)
    if h[4:8]==b'ftyp':
        p=0
        while p+16<=n:
            f.seek(p); s,t=struct.unpack('>I4s',f.read(8)); u=8
            if s==1: s=struct.unpack('>Q',f.read(8))[0]; u=16
            if s==0: s=n-p
            if s<8: return None
            if t==b'mdat' and s-u>1000:
                m=min(65536,s-u); f.seek(p+u); a=f.read(m); f.seek(p+s-m); return ('mp4',s-u,oz(a+f.read(m)))
            p+=s
    elif h[:8]==b'\x89PNG\r\n\x1a\n':
        p=8; d=b''
        while p+12<=n:
            f.seek(p); s,t=struct.unpack('>I4s',f.read(8))
            if t==b'IHDR': d=f.read(8)
            elif t==b'IDAT': return ('png',d.hex(),s,oz(f.read(min(s,16384))))
            p+=s+12
    elif h[:3]==b'\xff\xd8\xff':
        p=2
        while p+4<=n:
            f.seek(p); m=f.read(4)
            if m[0]!=255: return None
            if m[1]==0xda: f.seek(p); return ('jpg',oz(f.read(16384)))
            p+=struct.unpack('>H',m[2:])[0]+2
    elif h[:4]==b'RIFF' and h[8:12]==b'WEBP': f.seek(12); return ('webp',oz(f.read(65536)))

def ara(kokler,M,eski,sure):
    q=queue.LifoQueue(); [q.put(k) for k in kokler]; son=time.time()+sure; B={}; say=[0,0]
    def isle(p):
        for e in os.scandir(p):
            try:
                s=e.stat(follow_symlinks=False)
                if s.st_file_attributes&0x401400: continue      # bağlantı ya da yalnız bulutta duran dosya
                if e.is_dir(follow_symlinks=False):
                    if e.name.lower() not in ATLA: q.put(e.path)
                elif e.name.lower().endswith(MED) and s.st_mtime>=eski and s.st_size>1000:
                    say[0]+=1
                    with open(e.path,'rb') as f: i=kimlik(f,s.st_size)
                    if i in M: B.setdefault(i,e.path)
            except (OSError,struct.error): pass
    def isci():
        while True:
            p=q.get()
            try:
                if time.time()<son: isle(p)
                else: say[1]+=1
            except OSError: pass
            finally: q.task_done()
    [threading.Thread(target=isci,daemon=True).start() for _ in range(6)]; q.join(); return B,say

def main():
    a=argparse.ArgumentParser(); a.add_argument('site'); a.add_argument('--kopya',nargs='*',default=[]); a.add_argument('--cikar'); a.add_argument('--sure',type=int,default=45); a=a.parse_args()
    M={}; n=bozuk=boy=0; g8=lambda t:time.strftime('%Y-%m-%d',time.localtime(t))
    for k in klasorler(a.site):
        for t,p,g in kayitlar(k):
            n+=1
            if g is None: bozuk+=1; continue
            boy+=len(g); i=kimlik(io.BytesIO(g),len(g))
            if i and (i not in M or t<M[i][0]): M[i]=(t,len(g),p)
    if not n: print(a.site,': önbellek bulunamadı'); return 2
    print(f'{a.site}: {n} kayıt, {boy/2**30:.2f} GB, okunamayan {bozuk}')
    B,say=ara(a.kopya,M,min(v[0] for v in M.values())-86400,a.sure) if a.kopya and M else ({},[0,0])
    if a.kopya: print(f'karşılaştırılan dosya {say[0]}, süre yetmeyip bakılmayan klasör {say[1]}')
    for tur in ('video','görsel'):
        K=[i for i in M if TUR[i[0]]==tur]
        if K: print(f'{tur}: {len(K)} farklı, {sum(M[i][1] for i in K)/2**30:.2f} GB, {g8(min(M[i][0] for i in K))} - {g8(max(M[i][0] for i in K))} | kopyası var {sum(i in B for i in K)}, yok {sum(i not in B for i in K)} ({sum(M[i][1] for i in K if i not in B)/2**30:.2f} GB)')
    Y=sorted((i for i in M if i not in B),key=lambda i:M[i][0])
    if a.cikar and Y:
        os.makedirs(a.cikar,exist_ok=True)
        for s,i in enumerate(Y): open(f'{a.cikar}/{g8(M[i][0])}_{s:04d}.{i[0]}','wb').write(govde(open(M[i][2],'rb').read()))
    if Y: print('SİLME: kopyası olmayan medya var, önce kullanıcıya sor'); return 2 if say[1] else 1
    if bozuk: return 2
    print('GEÇTİ: medya yok ya da hepsinin kopyası var'); return 0
if __name__=='__main__': sys.exit(main())
