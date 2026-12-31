function c2(s){return charIDToTypeID(s);}
function maskeYap(){var d=new ActionDescriptor(),r=new ActionReference();d.putClass(c2("Nw  "),c2("Chnl"));r.putEnumerated(c2("Chnl"),c2("Chnl"),c2("Msk "));d.putReference(c2("At  "),r);d.putEnumerated(c2("Usng"),c2("UsrM"),c2("RvlS"));executeAction(c2("Mk  "),d,DialogModes.NO);}
(function(){var t0=new Date(),eb=app.preferences.rulerUnits,b=null,g=null;app.displayDialogs=DialogModes.NO;app.preferences.rulerUnits=Units.PIXELS;
try{b=app.open(new File(IS.kaynak));g=app.open(new File(IS.tif));try{g.colorProfileName="sRGB IEC61966-2.1";}catch(e){}
g.activeLayer.isBackgroundLayer=false;g.activeLayer.duplicate(b,ElementPlacement.PLACEATBEGINNING);app.activeDocument=g;g.channels[3].duplicate(b);g.close(SaveOptions.DONOTSAVECHANGES);g=null;app.activeDocument=b;
b.activeLayer=b.layers[0];b.activeLayer.name="9 \u0130nsanlar (Flux 2, g\u00f6lge dahil)";var k=b.channels[b.channels.length-1];b.selection.load(k,SelectionType.REPLACE);b.activeLayer=b.layers[0];maskeYap();k.remove();b.selection.deselect();
var o=new PhotoshopSaveOptions();o.layers=true;o.embedColorProfile=true;o.maximizeCompatibility=true;b.saveAs(new File(IS.psd),o,true,Extension.LOWERCASE);
var q=b.duplicate("cikti",true);q.bitsPerChannel=BitsPerChannelType.EIGHT;var p=new PNGSaveOptions();p.compression=6;q.saveAs(new File(IS.cikti),p,true,Extension.LOWERCASE);q.close(SaveOptions.DONOTSAVECHANGES);app.activeDocument=b;var n=b.layers.length;b.close(SaveOptions.DONOTSAVECHANGES);return "TAMAM "+IS.ad+" "+n+" grup "+((new Date()-t0)/1000)+" sn";
}catch(e){var m="HATA "+IS.ad+" satir "+e.line+": "+e.message;try{if(g)g.close(SaveOptions.DONOTSAVECHANGES);}catch(x){}try{if(b)b.close(SaveOptions.DONOTSAVECHANGES);}catch(x){}return m;}finally{app.preferences.rulerUnits=eb;}})();
