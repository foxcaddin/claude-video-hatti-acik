using System; using System.Drawing; using System.Drawing.Imaging; using System.IO; using System.Linq; using System.Collections.Generic; using System.Threading.Tasks;
public static class Resim {
  static double Fit(double v){ return (v*(v+0.0245786)-0.000090537)/(v*(0.983729*v+0.4329510)+0.238081); }
  static byte E(double v){ return (byte)(Math.Pow(v<0?0:v>1?1:v,1/2.2)*255+0.5); }
  // Corona ACES egrisi (araclar\ton\ton.glsl ile ayni)
  public static void Ton(double r,double g,double b,out byte R,out byte G,out byte B){ if(double.IsNaN(r+g+b)){ R=255;G=0;B=255; return; } double X=Fit(0.59719*r+0.35458*g+0.04823*b),Y0=Fit(0.07600*r+0.90834*g+0.01566*b),Z=Fit(0.02840*r+0.13383*g+0.83777*b); R=E(1.60475*X-0.53108*Y0-0.07367*Z); G=E(-0.10208*X+1.10813*Y0-0.00605*Z); B=E(-0.00327*X-0.07276*Y0+1.07602*Z); }
  public static void Yaz(string yol,int w,int h,Func<int,int,int> renk){ using(var b=new Bitmap(w,h,PixelFormat.Format24bppRgb)){ var d=b.LockBits(new Rectangle(0,0,w,h),ImageLockMode.WriteOnly,b.PixelFormat); var s=new byte[d.Stride*h]; Parallel.For(0,h,y=>{ for(int x=0;x<w;x++){ int c=renk(x,y); int p=y*d.Stride+3*x; s[p]=(byte)c; s[p+1]=(byte)(c>>8); s[p+2]=(byte)(c>>16); } }); System.Runtime.InteropServices.Marshal.Copy(s,0,d.Scan0,s.Length); b.UnlockBits(d); b.Save(yol,ImageFormat.Png); } }
  public static int Rgb(byte r,byte g,byte b){ return r<<16|g<<8|b; }
  public static int TonRgb(double r,double g,double b){ byte R,G,B; Ton(r,g,b,out R,out G,out B); return Rgb(R,G,B); }
}
public static class HamIsik {
  // pisen resmin kapsamasi (A) beklenen parca kapsamasiyla ortusuyor mu: ters UV, kaymis satir, bos resim burada gorunur
  public static bool Hepsi(){ var s=Atlas.AraOku(); bool iyi=true; for(int k=0;k<Atlas.TK;k++){ if(!Atlas.Par.Any(q=>q.Kume==k)) continue; var f=Isle.Kosular(k); if(f.Count==0){ Y.L("{0}: henuz pisirilmedi",Atlas.KumeAd[k]); iyi=false; continue; } if(!Kapsama(s,k,f[f.Count-1].Value)) iyi=false; } Y.L(iyi?"KAPSAMA GECTI":"KAPSAMA KALDI"); return iyi; }
  static bool Kapsama(Sahne s,int k,string yol){ string kume=Atlas.KumeAd[k]; var g=Exr.Oku(yol); var bek=new byte[g.W*g.H]; long top=0,uy=0,fazla=0,eksik=0;
    foreach(var p in Atlas.Par.Where(q=>q.Kume==k)){ var z=new Izgara(s,p,0,0.45f); for(int y=0;y<z.H;y++) for(int x=0;x<z.W;x++) if(z.Uc[y*z.W+x]>=0&&p.BY+y<g.H&&p.BX+x<g.W) bek[(p.BY+y)*g.W+p.BX+x]=(byte)(z.Uzk[y*z.W+x]<=0?2:1); }
    for(int i=0;i<bek.Length;i++){ if(bek[i]==2){ top++; if(g.A[i]>0.2) uy++; else eksik++; } else if(bek[i]==0&&g.A[i]>0.3) fazla++; } double or=100.0*uy/Math.Max(1,top); bool iyi=or>98&&fazla<0.02*top+50; Y.L("{0}: {1}x{2} {3}: beklenen dolu {4}, ortusen %{5:0.00}, eksik {6}, beklenmeyen {7}{8}",kume,g.W,g.H,Path.GetFileName(yol),top,or,eksik,fazla,iyi?"":"  <-- BAKIN");
    double ev=Math.Pow(2,Atlas.KumeEv[k]); Resim.Yaz(Proje.Olcum+"\\ham_"+kume+".png",g.W,g.H,(x,y)=>{ int i=y*g.W+x; if(g.A[i]<0.02) return 0x400040; double c=0.6/(0.5*g.A[i]); return Resim.TonRgb(g.R[i]*c,g.G[i]*c,g.B[i]*c); }); return iyi; }
}