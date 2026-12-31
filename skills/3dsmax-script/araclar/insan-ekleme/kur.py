# kur.py 01 02 ... : temiz klasordeki PSD/<ad>.psd'nin ustune insan katmani (maskeli) -> INSAN_CIKIS icine PNG + PSD
import sys,json,os,time,shutil,cv2,numpy as np,tifffile
from flux import js,arkada,W,T,U,tam
B=os.path.dirname(os.path.abspath(__file__)); os.makedirs(U+'/PSD',exist_ok=True)
ok=lambda p:cv2.imdecode(np.fromfile(p,np.uint8),1)
for k in sys.argv[1:]:
    while shutil.disk_usage('C:/').free<4e9: print('C diski dar, bekliyor',flush=True); time.sleep(20)
    n=tam(k); s=ok(f'{W}/cik/{n}_son.png'); m=cv2.imread(f'{W}/cik/{n}_mask.png',0); tif=f'{W}/cik/{n}.tif'; tifffile.imwrite(tif,np.dstack([s[...,::-1],m]),photometric='rgb',extrasamples=[0])
    I=dict(ad=n,tif=tif,kaynak=f'{T}PSD/{n}.psd',psd=f'{U}/PSD/{n}.psd',cikti=f'{U}/{n}.png'); arkada(); r=js('var IS='+json.dumps(I)+';\n'+open(B+'/kur.jsx',encoding='ascii').read(),'kur',380); os.remove(tif)
    if r.startswith('TAMAM'): r+=' | fark ort %.3f'%np.abs(ok(I['cikti']).astype(float)-s).mean()
    print(r,flush=True)
