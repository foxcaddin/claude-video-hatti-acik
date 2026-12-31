using System; using System.IO; using System.Text; using System.Collections.Generic;
// Reads and writes uncompressed scanline EXR (half, float). 3ds Max and Corona write tiled, zipped files: convert first with
//   oiiotool a.exr --scanline --compression none -d float -o b.exr        (exr_bak.ps1 does it)
// ExrGoruntu g = ExrYardim.Oku(path); float[] r = g.Kanal("R");  pixel (x,y) = r[y*g.W+x], top row first.  ExrYardim.Yaz(path,w,h,R,G,B) writes float RGB. C# 5.
public class ExrGoruntu { public int W, H; public Dictionary<string, float[]> K = new Dictionary<string, float[]>(); 
  public float[] Kanal(string s){ foreach(var k in K) if(k.Key==s || k.Key.EndsWith("."+s)) return k.Value; return null; } }
public static class ExrYardim {
  static float HalfToFloat(ushort h){ int s=(h>>15)&1, e=(h>>10)&31, m=h&1023; double v; if(e==0) v=m*Math.Pow(2,-24); else if(e==31) v=m==0?double.PositiveInfinity:double.NaN; else v=(1+m/1024.0)*Math.Pow(2,e-15); return (float)(s==1?-v:v); }
  static float[] tablo;
  public static ExrGoruntu Oku(string yol){
    if(tablo==null){ var t=new float[65536]; for(int i=0;i<65536;i++) t[i]=HalfToFloat((ushort)i); tablo=t; }
    byte[] b=File.ReadAllBytes(yol); if(BitConverter.ToInt32(b,0)!=20000630) throw new Exception("EXR degil: "+yol);
    int p=8; var ad=new List<string>(); var tip=new List<int>(); int x0=0,y0=0,x1=0,y1=0, sik=-1;
    while(b[p]!=0){ string n=Str(b,ref p), ty=Str(b,ref p); int sz=BitConverter.ToInt32(b,p); p+=4; int q=p;
      if(n=="channels"){ while(b[q]!=0){ string c=Str(b,ref q); ad.Add(c); tip.Add(BitConverter.ToInt32(b,q)); q+=16; } }
      else if(n=="compression") sik=b[q]; else if(n=="dataWindow"){ x0=BitConverter.ToInt32(b,q); y0=BitConverter.ToInt32(b,q+4); x1=BitConverter.ToInt32(b,q+8); y1=BitConverter.ToInt32(b,q+12); }
      p+=sz; }
    p++; if(sik!=0) throw new Exception("sikistirilmis EXR ("+sik+"): "+yol);
    var g=new ExrGoruntu(); g.W=x1-x0+1; g.H=y1-y0+1; var d=new List<float[]>(); foreach(var a in ad){ var f=new float[g.W*g.H]; d.Add(f); g.K[a]=f; }
    for(int y=0;y<g.H;y++){ long of=BitConverter.ToInt64(b,p+8*y); int yy=BitConverter.ToInt32(b,(int)of)-y0; int r=(int)of+8;
      for(int c=0;c<ad.Count;c++){ var f=d[c]; int o=yy*g.W; if(tip[c]==1){ for(int x=0;x<g.W;x++){ f[o+x]=tablo[BitConverter.ToUInt16(b,r)]; r+=2; } } else if(tip[c]==2){ Buffer.BlockCopy(b,r,f,o*4,g.W*4); r+=4*g.W; } else r+=4*g.W; } }
    return g; }
  static string Str(byte[] b, ref int p){ int s=p; while(b[p]!=0) p++; string r=Encoding.ASCII.GetString(b,s,p-s); p++; return r; }
  public static void Yaz(string yol,int w,int h,float[] R,float[] G,float[] B){
    using(var fs=new FileStream(yol,FileMode.Create)) using(var o=new BinaryWriter(fs)){
      o.Write(20000630); o.Write(2);
      Action<string> S=s=>{ o.Write(Encoding.ASCII.GetBytes(s)); o.Write((byte)0); };
      S("channels"); S("chlist"); o.Write(3*18+1); foreach(var c in new[]{"B","G","R"}){ S(c); o.Write(2); o.Write(0); o.Write(1); o.Write(1); } o.Write((byte)0);
      S("compression"); S("compression"); o.Write(1); o.Write((byte)0);
      S("dataWindow"); S("box2i"); o.Write(16); o.Write(0); o.Write(0); o.Write(w-1); o.Write(h-1);
      S("displayWindow"); S("box2i"); o.Write(16); o.Write(0); o.Write(0); o.Write(w-1); o.Write(h-1);
      S("lineOrder"); S("lineOrder"); o.Write(1); o.Write((byte)0);
      S("pixelAspectRatio"); S("float"); o.Write(4); o.Write(1f);
      S("screenWindowCenter"); S("v2f"); o.Write(8); o.Write(0f); o.Write(0f);
      S("screenWindowWidth"); S("float"); o.Write(4); o.Write(1f);
      o.Write((byte)0); long t=fs.Position; int satir=8+12*w; for(int y=0;y<h;y++) o.Write(t+8L*h+(long)y*satir);
      var bb=new byte[4*w]; for(int y=0;y<h;y++){ o.Write(y); o.Write(12*w); foreach(var k in new[]{B,G,R}){ Buffer.BlockCopy(k,y*w*4,bb,0,4*w); o.Write(bb); } } } }
}