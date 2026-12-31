# Photoshop Uretken Dolgu, ortak model FLUX.2: kutu secer, kisiyi ekletir -> cik/<kare><ek>.png + .psd ; her uretim 20 kredi
import subprocess,sys,json,time,ctypes,os,re,cv2,numpy as np
W=os.environ['INSAN_IS'].replace('\\','/').rstrip('/'); T=os.environ['INSAN_TEMIZ'].replace('\\','/').rstrip('/')+'/'   # is klasoru (isler.py, ayar.json, cik/) ; insansiz bitmis PNG'ler
U=os.environ.get('INSAN_CIKIS','').replace('\\','/').rstrip('/'); sys.path.insert(1,W)
for _d in ('cik','giris'): os.makedirs(f'{W}/{_d}',exist_ok=True)
SRV,VER='fluxkontext','flux_kontext_2'; u=ctypes.windll.user32
JS="""app.displayDialogs=DialogModes.NO;app.preferences.rulerUnits=Units.PIXELS;function s(x){return stringIDToTypeID(x);}
function dolgu(istem,srv,ver){var d=new ActionDescriptor(),r=new ActionReference();r.putEnumerated(s('document'),s('ordinal'),s('targetEnum'));d.putReference(s('null'),r);
d.putInteger(s('documentID'),app.activeDocument.id);d.putInteger(s('layerID'),app.activeDocument.activeLayer.id);d.putString(s('prompt'),istem);d.putString(s('serviceID'),srv);d.putString(s('serviceVersion'),ver);d.putEnumerated(s('workflowType'),s('genWorkflow'),s('in_painting'));
var o=new ActionDescriptor(),c=new ActionDescriptor();c.putString(s('gi_PROMPT'),istem);c.putInteger(s('gi_SEED'),-1);o.putObject(s(srv),s(srv),c);d.putObject(s('serviceOptionsList'),s('serviceOptionsList'),o);executeAction(s('syntheticFill'),d,DialogModes.NO);}
"""
def pencere():
    b=[]; F=ctypes.WINFUNCTYPE(ctypes.c_bool,ctypes.c_void_p,ctypes.c_void_p)
    def g(h,_):
        c=ctypes.create_unicode_buffer(64); u.GetClassNameW(ctypes.c_void_p(h),c,64)
        if c.value=='Photoshop': b.append(h)
        return True
    u.EnumWindows(F(g),0); return b[0]
def arkada():
    h=ctypes.c_void_p(pencere())
    if u.IsIconic(h): u.ShowWindow(h,4); u.SetWindowPos(h,ctypes.c_void_p(1),0,0,0,0,0x13); time.sleep(.8)
def js(k,ad,sn=300):
    p=f'{W}/_{ad}'; open(p+'.jsx','w').write(k); open(p+'.vbs','w').write('Set f=CreateObject("Scripting.FileSystemObject")\nSet a=CreateObject("Photoshop.Application.210")\nWScript.Echo a.DoJavaScript(f.OpenTextFile("%s.jsx").ReadAll)'%p)
    r=subprocess.run(['cscript','//nologo',p+'.vbs'],capture_output=True,timeout=sn); os.remove(p+'.jsx'); os.remove(p+'.vbs'); return (r.stdout+r.stderr).decode('cp857','replace').strip()
def model(p):
    b=open(p,'rb').read().replace(b'\0',b''); s=set(re.sub(rb'[^\x20-\x7e]+',b'|',x).decode() for x in re.findall(rb'service_versionTEXT.{1,24}',b,re.S)); return ('FLUX' if any('flux' in x for x in s) else 'FLUX DEGIL! '+str(s)[:120])
def tam(k): return [f[:-4] for f in os.listdir(T) if f.startswith(k+'_') and f.endswith('.png')][0]
def kos(k,ek='_a',box=None,istem=None,taban=None):
    import isler; n=tam(k); B,I=isler.IS[k]; B=box or B; I=(istem or I)+isler.ORT; g=f'{W}/giris/{taban or n}.png'
    im=cv2.imdecode(np.fromfile(T+n+'.png',np.uint8),1); h,w=im.shape[:2]
    if not os.path.exists(g): cv2.imwrite(g,im)
    x0,y0,x1,y1=[int(round(a*b)) for a,b in zip(B,(w,h,w,h))]; arkada(); t=time.time()
    k_=JS+"var o='';var d=app.open(new File(\"%s\"));try{var n0=d.layers.length;d.selection.select(%s);dolgu(%s,'%s','%s');o='TAMAM '+n0+'->'+d.layers.length;d.saveAs(new File('%s/cik/%s%s.psd'),new PhotoshopSaveOptions(),true);d.saveAs(new File('%s/cik/%s%s.png'),new PNGSaveOptions(),true,Extension.LOWERCASE);}catch(e){o='HATA '+e;}d.close(SaveOptions.DONOTSAVECHANGES);o"%(g,json.dumps([[x0,y0],[x1,y0],[x1,y1],[x0,y1]]),json.dumps(I),SRV,VER,W,n,ek,W,n,ek)
    r=js(k_,'flux'); m=model(f'{W}/cik/{n}{ek}.psd') if 'TAMAM' in r else '-'; json.dump([x0,y0,x1,y1],open(f'{W}/cik/{n}{ek}.json','w'))
    s=f'{n}{ek} {r[:160]} {m} {time.time()-t:.0f} sn'; print(s,flush=True); open(W+'/uretim.txt','a',encoding='utf-8').write(time.strftime('%H:%M ')+s+'\n'); return 'TAMAM' in r and m=='FLUX'
if __name__=='__main__':
    ek=[a for a in sys.argv[1:] if a.startswith('_')] or ['_a']
    for a in sys.argv[1:]:
        if a.startswith('_'): continue
        kos(a,ek[0])
        if 'DEGIL' in open(W+'/uretim.txt',encoding='utf-8').read().split('\n')[-2]: print('DURDU'); break
