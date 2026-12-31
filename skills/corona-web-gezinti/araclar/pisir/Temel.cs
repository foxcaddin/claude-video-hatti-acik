// Ortak yardimcilar: sahne okuma (ham), matematik, EXR, kosut dongu. C# 5.
using System; using System.Collections; using System.Collections.Generic; using System.Diagnostics; using System.Globalization; using System.IO; using System.Linq; using System.Text; using System.Threading; using System.Threading.Tasks; using System.Web.Script.Serialization;

public struct V3 {
  public float X,Y,Z; public V3(float x,float y,float z){X=x;Y=y;Z=z;} public V3(double x,double y,double z){X=(float)x;Y=(float)y;Z=(float)z;}
  public static V3 operator +(V3 a,V3 b){ return new V3(a.X+b.X,a.Y+b.Y,a.Z+b.Z); } public static V3 operator -(V3 a,V3 b){ return new V3(a.X-b.X,a.Y-b.Y,a.Z-b.Z); }
  public static V3 operator *(V3 a,float k){ return new V3(a.X*k,a.Y*k,a.Z*k); } public static V3 operator -(V3 a){ return new V3(-a.X,-a.Y,-a.Z); }
  public static float Dot(V3 a,V3 b){ return a.X*b.X+a.Y*b.Y+a.Z*b.Z; }
  public static V3 Cross(V3 a,V3 b){ return new V3(a.Y*b.Z-a.Z*b.Y,a.Z*b.X-a.X*b.Z,a.X*b.Y-a.Y*b.X); }
  public float Uz(){ return (float)Math.Sqrt((double)X*X+(double)Y*Y+(double)Z*Z); }
  public V3 Bir(){ float l=Uz(); return l>1e-20f?new V3(X/l,Y/l,Z/l):new V3(0f,0f,1f); }
  public float this[int i]{ get{ return i==0?X:i==1?Y:Z; } }
}
public class Nesne { public int No; public string Ad,Oda; public int VIlk,VSay,TIlk,TSay; public float[] Mn,Mx; public int Ayri; public bool Disari,Kapali,UvVar; public double Alan; public Dictionary<string,double> Pay=new Dictionary<string,double>(); }
public class Malz { public int No; public string Ad,Tur,RenkDoku,OpaklikDoku,GecDoku,PuruzDoku; public double[] Renk,GecRenk; public double Metal,Ior,Puruz,Opaklik,Kirilma,Gec,Isima; public bool Ince; }
public class Kam { public string Ad; public double[] Konum,Sag,Yuk,Ileri,Kirpma; public double Fpx,Ev; public int W,H; }
public class Oda { public string Ad; public int No; public double ZAlt,ZUst; public List<double[]> R=new List<double[]>(); }

public static class Y {
  public static readonly CultureInfo IC=CultureInfo.InvariantCulture; static readonly Stopwatch S=Stopwatch.StartNew(); public static StreamWriter Gunluk;
  public static void L(string f,params object[] a){ string s=string.Format(IC,"{0,7:0.0}s ",S.Elapsed.TotalSeconds)+(a.Length==0?f:string.Format(IC,f,a)); Console.WriteLine(s); if(Gunluk!=null){ Gunluk.WriteLine(s); Gunluk.Flush(); } }
  public static float[] F32(string p){ byte[] b=File.ReadAllBytes(p); var a=new float[b.Length/4]; Buffer.BlockCopy(b,0,a,0,b.Length); return a; }
  public static int[] I32(string p){ byte[] b=File.ReadAllBytes(p); var a=new int[b.Length/4]; Buffer.BlockCopy(b,0,a,0,b.Length); return a; }
  public static uint[] U32(string p){ byte[] b=File.ReadAllBytes(p); var a=new uint[b.Length/4]; Buffer.BlockCopy(b,0,a,0,b.Length); return a; }
  public static ushort[] U16(string p){ byte[] b=File.ReadAllBytes(p); var a=new ushort[b.Length/2]; Buffer.BlockCopy(b,0,a,0,b.Length); return a; }
  public static void Yaz(string p,Array a,int boy){ // boy: oge baytı
    using(var f=new FileStream(p,FileMode.Create,FileAccess.Write,FileShare.None,1<<20)){ int n=a.Length*boy; var b=new byte[Math.Min(n,1<<24)]; for(int o=0;o<n;){ int k=Math.Min(b.Length,n-o); Buffer.BlockCopy(a,o,b,0,k); f.Write(b,0,k); o+=k; } } }
  public static double D(object o){ return o==null?0:Convert.ToDouble(o,IC); }
  public static double[] Dz(object o){ return o==null?null:((IEnumerable)o).Cast<object>().Select(D).ToArray(); }
  public static Dictionary<string,object> Json(string p){ var s=new JavaScriptSerializer(); s.MaxJsonLength=int.MaxValue; s.RecursionLimit=1000; return (Dictionary<string,object>)s.DeserializeObject(File.ReadAllText(p,Encoding.UTF8)); }
  public static string Jstr(string s){ return "\""+s.Replace("\\","\\\\").Replace("\"","\\\"")+"\""; }
  public static string N(double v){ return v.ToString("0.######",IC); }
  public static string Nd(double[] v){ return "["+string.Join(",",v.Select(N))+"]"; }
  public static void Kosut(int n,int parca,Action<int> f){ int k=-1; int isc=Environment.ProcessorCount; var hata=new List<Exception>(); var th=new Thread[isc]; for(int i=0;i<isc;i++){ th[i]=new Thread(()=>{ try{ while(true){ int j=Interlocked.Increment(ref k); long s=(long)j*parca; if(s>=n) break; int e=(int)Math.Min(n,s+parca); for(int q=(int)s;q<e;q++) f(q); } }catch(Exception ex){ lock(hata) hata.Add(ex); } },64<<20); th[i].Start(); } foreach(var t in th) t.Join(); if(hata.Count>0) throw new Exception(hata[0].ToString()); }
}
public class Ham {
  public string Dir; public float[] K,N,U; public int[] T; public ushort[] M; public List<Nesne> Nes=new List<Nesne>(); public List<Malz> Mal=new List<Malz>(); public List<Kam> Kamlar=new List<Kam>(); public List<Oda> Odalar=new List<Oda>();
  public static Ham Oku(string dir){
    var h=new Ham(); h.Dir=dir; h.K=Y.F32(dir+"\\konum.f32"); h.N=Y.F32(dir+"\\normal.f32"); h.U=Y.F32(dir+"\\uv.f32"); h.T=Y.I32(dir+"\\ucgen.u32"); h.M=Y.U16(dir+"\\ucgen_malzeme.u16"); var j=Y.Json(dir+"\\sahne.json");
    foreach(Dictionary<string,object> o in (object[])j["nesneler"]){ var n=new Nesne{No=h.Nes.Count,Ad=(string)o["ad"],Oda=(string)o["oda"],VIlk=(int)Y.D(o["vIlk"]),VSay=(int)Y.D(o["vSay"]),TIlk=(int)Y.D(o["tIlk"]),TSay=(int)Y.D(o["tSay"]),Ayri=Proje.AyriNo((string)o["grup"]),Disari=(bool)o["disari"],Kapali=(bool)o["kapali"],UvVar=(bool)o["uvVar"],Alan=Y.D(o["alan"])}; n.Mn=Y.Dz(o["min"]).Select(x=>(float)x).ToArray(); n.Mx=Y.Dz(o["max"]).Select(x=>(float)x).ToArray(); foreach(var q in (Dictionary<string,object>)o["odaPay"]) n.Pay[q.Key]=Y.D(q.Value); h.Nes.Add(n); }
    foreach(Dictionary<string,object> o in (object[])j["malzemeler"]) h.Mal.Add(new Malz{No=h.Mal.Count,Ad=(string)o["ad"],Tur=(string)o["tur"],RenkDoku=(string)o["renkDoku"],OpaklikDoku=(string)o["opaklikDoku"],GecDoku=(string)o["gecirgenlikDoku"],PuruzDoku=(string)o["puruzDoku"],Renk=Y.Dz(o["renkLin"]),GecRenk=Y.Dz(o["gecirgenlikRenkLin"]),Metal=Y.D(o["metal"]),Ior=Y.D(o["ior"]),Puruz=Y.D(o["puruz"]),Opaklik=Y.D(o["opaklik"]),Kirilma=Y.D(o["kirilma"]),Gec=Y.D(o["gecirgenlik"]),Isima=Y.D(o["isima"]),Ince=(bool)o["ince"]});
    foreach(Dictionary<string,object> o in (object[])j["kameralar"]) h.Kamlar.Add(new Kam{Ad=(string)o["ad"],Konum=Y.Dz(o["konum"]),Sag=Y.Dz(o["sag"]),Yuk=Y.Dz(o["yukari"]),Ileri=Y.Dz(o["ileri"]),Kirpma=Y.Dz(o["kirpma"]),Fpx=Y.D(o["fpx"]),Ev=Y.D(o["ev"]),W=(int)Y.D(o["w"]),H=(int)Y.D(o["h"])});
    foreach(Dictionary<string,object> o in (object[])j["odalar"]){ var d=new Oda{Ad=(string)o["ad"],No=(int)Y.D(o["no"]),ZAlt=Y.D(o["zAlt"]),ZUst=Y.D(o["zUst"])}; foreach(object r in (object[])o["dikdortgenler"]) d.R.Add(Y.Dz(r)); h.Odalar.Add(d); }
    return h; }
}
// EXR: oiiotool ile sikistirmasiz float'a cevirip okur
public class Goruntu { public int W,H; public float[] R,G,B,A; }
public static class Exr {
  static readonly string OIIO=Environment.GetEnvironmentVariable("SG_OIIO")??"oiiotool.exe";
  public static void Calistir(string arg){ var p=new ProcessStartInfo(OIIO,arg){UseShellExecute=false,CreateNoWindow=true,RedirectStandardError=true,RedirectStandardOutput=true}; using(var q=Process.Start(p)){ string s=q.StandardOutput.ReadToEnd()+q.StandardError.ReadToEnd(); q.WaitForExit(); if(q.ExitCode!=0) throw new Exception("oiiotool "+arg+" : "+s); } }
  public static Goruntu Oku(string yol){ string t=yol+".gecici.exr"; Calistir("\""+yol+"\" --scanline --compression none -d half -o \""+t+"\""); try{ return OkuHam(t); } finally{ File.Delete(t); } }
  static float[] tablo; static float HF(ushort h){ int s=(h>>15)&1,e=(h>>10)&31,m=h&1023; double v; if(e==0) v=m*Math.Pow(2,-24); else if(e==31) v=m==0?65504:0; else v=(1+m/1024.0)*Math.Pow(2,e-15); return (float)(s==1?-v:v); }
  static Goruntu OkuHam(string yol){ if(tablo==null){ var t=new float[65536]; for(int i=0;i<65536;i++) t[i]=HF((ushort)i); tablo=t; }
    byte[] b=File.ReadAllBytes(yol); int p=8; var ad=new List<string>(); var tip=new List<int>(); int x0=0,y0=0,x1=0,y1=0; Func<string> str=()=>{ int s=p; while(b[p]!=0) p++; string r=Encoding.ASCII.GetString(b,s,p-s); p++; return r; };
    while(b[p]!=0){ string n=str(),ty=str(); int sz=BitConverter.ToInt32(b,p); p+=4; int q=p; if(n=="channels"){ int sakla=p; p=q; while(b[p]!=0){ ad.Add(str()); tip.Add(BitConverter.ToInt32(b,p)); p+=16; } p=sakla; } else if(n=="dataWindow"){ x0=BitConverter.ToInt32(b,q); y0=BitConverter.ToInt32(b,q+4); x1=BitConverter.ToInt32(b,q+8); y1=BitConverter.ToInt32(b,q+12); } p=q+sz; }
    p++; var g=new Goruntu{W=x1-x0+1,H=y1-y0+1}; var d=new float[ad.Count][]; for(int c=0;c<ad.Count;c++){ d[c]=new float[g.W*g.H]; if(ad[c]=="R"||ad[c].EndsWith(".R")) g.R=d[c]; else if(ad[c]=="G"||ad[c].EndsWith(".G")) g.G=d[c]; else if(ad[c]=="B"||ad[c].EndsWith(".B")) g.B=d[c]; else if(ad[c]=="A"||ad[c].EndsWith(".A")) g.A=d[c]; } int bas=p;
    Parallel.For(0,g.H,y=>{ long of=BitConverter.ToInt64(b,bas+8*y); int yy=BitConverter.ToInt32(b,(int)of)-y0; int r=(int)of+8; for(int c=0;c<d.Length;c++){ var f=d[c]; int o=yy*g.W; if(tip[c]==1){ for(int x=0;x<g.W;x++){ f[o+x]=tablo[b[r]|(b[r+1]<<8)]; r+=2; } } else { Buffer.BlockCopy(b,r,f,o*4,g.W*4); r+=4*g.W; } } }); return g; }
}
