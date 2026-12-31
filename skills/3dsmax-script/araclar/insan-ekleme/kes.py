# kes.py 07_a 02_a ... : uretilen kutuda Photoshop "Ozne Sec" -> cik/<ad>_kes.png (beyaz = kisi)
import sys,json,os
from flux import js,arkada,W,tam
import cv2,numpy as np
# alt kutu (kutunun orani): Ozne Sec bulamazsa kisi cevresi
ALT=json.load(open(W+'/ayar.json')).get('alt',{}) if os.path.exists(W+'/ayar.json') else {}   # {"18_g":[.34,.27,.68,.86]}
for a in sys.argv[1:]:
    k,ek=a[:2],a[2:]; n=tam(k)+ek; x0,y0,x1,y1=json.load(open(f'{W}/cik/{n}.json')); X=(x0,y0,x1,y1); alt=ALT.get(a)
    if alt: w,h=x1-x0,y1-y0; x0,y0,x1,y1=x0+int(alt[0]*w),y0+int(alt[1]*h),x0+int(alt[2]*w),y0+int(alt[3]*h)
    arkada()
    print(n,js("""app.displayDialogs=DialogModes.NO;app.preferences.rulerUnits=Units.PIXELS;var o='';var d=app.open(new File('%s/cik/%s.png'));try{
d.crop([%d,%d,%d,%d]);var s=new ActionDescriptor();s.putBoolean(stringIDToTypeID('sampleAllLayers'),false);executeAction(stringIDToTypeID('autoCutout'),s,DialogModes.NO);
var b=new SolidColor();b.rgb.red=255;b.rgb.green=255;b.rgb.blue=255;var n=new SolidColor();n.rgb.red=0;n.rgb.green=0;n.rgb.blue=0;var l=d.artLayers.add();d.selection.fill(b);d.selection.invert();d.selection.fill(n);d.selection.deselect();
d.saveAs(new File('%s/cik/%s_kes.png'),new PNGSaveOptions(),true);o='TAMAM '+d.width+'x'+d.height;}catch(e){o='HATA '+e;}d.close(SaveOptions.DONOTSAVECHANGES);o"""%(W,n,x0,y0,x1,y1,W,n),'kes',90),flush=True)

    if alt: p=f'{W}/cik/{n}_kes.png'; q=cv2.imread(p,0); m=np.zeros((X[3]-X[1],X[2]-X[0]),np.uint8); m[y0-X[1]:y1-X[1],x0-X[0]:x1-X[0]]=q[:y1-y0,:x1-x0]; cv2.imwrite(p,m)
