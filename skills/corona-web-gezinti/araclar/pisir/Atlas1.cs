// Isik haritasi yerlesimi: oda sinirlarindan kesme, gorunurluk, parcalama, izdusum, paketleme. C# 5.
using System; using System.Collections.Generic; using System.IO; using System.Linq; using System.Text; using System.Threading; using System.Threading.Tasks;

// Bir isik haritasi parcasi (chart). Yerel koordinat: a=dot(p,U)-A0 (0..W cm), b=dot(p,V)-B0 (0..H cm)
public class Parca {
  public int No,Nes,Mal,Grup,Kume,Es=-1; public bool Tepe,Arka,Ciz=true; public int[] T; public V3 Eks,U,V; public float A0,B0,W,H,S; public int NX,NY,PX,PY,BX,BY; public float Alan,EnKenar,Yakin; public int Nv; public int BlokW,BlokH,Bosluk; public ulong[] Maske; public bool MaskeVar;
  // doku parcasi: kenar piksel merkezinde. Tepe parcasi: kenar piksel sinirinda.
  public float Fx(float a){ return NX<2?0.5f:0.5f+a/W*(NX-1); } public float Fy(float b){ return NY<2?0.5f:0.5f+b/H*(NY-1); }
  public float Bfx(float a){ return Tepe||NX<2?a/W*NX:0.5f+a/W*(NX-1); } public float Bfy(float b){ return Tepe||NY<2?b/H*NY:0.5f+b/H*(NY-1); }
}
public class Sahne {
  public Ham H; public float[] K,N,U; public int[] T; public ushort[] M; public int[] TN; public byte[] TG; public bool[] Kesik; // nesne, grup; Kesik: nesne kesildi
  public V3 P(int v){ return new V3(K[v*3],K[v*3+1],K[v*3+2]); } public V3 Nr(int v){ return new V3(N[v*3],N[v*3+1],N[v*3+2]); }
  public V3 Yn(int t){ return V3.Cross(P(T[t*3+1])-P(T[t*3]),P(T[t*3+2])-P(T[t*3])).Bir(); } public float Alan(int t){ return V3.Cross(P(T[t*3+1])-P(T[t*3]),P(T[t*3+2])-P(T[t*3])).Uz()*0.5f; }
}
public static partial class Atlas {
  public static int SN=2048; // sayfa kenari (proje.json pisirme.sayfa)
  // kumeler: Proje.cs; her kume kendi odasinin kamera pozlamasiyla pisirilir (GI kirpmasi pozlamaya baglidir, referans\ton.md)
  public static int TK; public static string[] KumeAd; public static double[] KumeEv;
  public static void KumeKur(){ TK=Proje.TK; KumeAd=Enumerable.Range(0,TK).Select(k=>Proje.KumeAd(k)).ToArray(); KumeEv=Enumerable.Range(0,TK).Select(k=>Proje.GrupEv[Proje.KGrup(k)]).ToArray(); KumeY0=new int[TK]; KumeY1=new int[TK]; KumeTepeH=new int[TK]; }
  static int GrupNo(string oda){ return Proje.OdaGrup(oda); }
  static int OdaGrup(Ham h,double x,double y,double z){ foreach(var o in h.Odalar){ if(z<o.ZAlt-5||z>o.ZUst+5) continue; foreach(var r in o.R) if(x>=r[0]&&x<=r[2]&&y>=r[1]&&y<=r[3]) return GrupNo(o.Ad); } return -1; }
  // en yakin oda (icindeyse o oda); yukseklik de sayilir: ust uste katlarda dogru kat
  public static Oda YakinOda(Ham h,double x,double y,double z){ double en=1e30; Oda b=null; double dz; foreach(var o in h.Odalar) foreach(var r in o.R){ double dx=Math.Max(Math.Max(r[0]-x,0),x-r[2]),dy=Math.Max(Math.Max(r[1]-y,0),y-r[3]); dz=Math.Max(Math.Max(o.ZAlt-z,0),z-o.ZUst); double d=dx*dx+dy*dy+dz*dz; if(d<en){ en=d; b=o; } } return b; }
  static int YakinGrup(Ham h,double x,double y,double z){ return GrupNo(YakinOda(h,x,y,z).Ad); }

  // 1) Birden cok odaya uzanan nesneleri oda dikdortgenlerinin kenarlarindan keser (kesim tum nesneye uygulanir: T birlesimi olusmaz)
  public static Sahne Kes(Ham h){
    var s=new Sahne{H=h}; var K=new List<float>(h.K); var N=new List<float>(h.N); var U=new List<float>(h.U); var T=new List<int>(h.T.Length+60000); var M=new List<ushort>(); var TN=new List<int>(); var TG=new List<byte>(); int kes=0,ek=0; s.Kesik=new bool[h.Nes.Count];
    foreach(var n in h.Nes){ int yer=T.Count/3; bool dis=n.Disari; int gr=GrupNo(n.Oda); bool bol=!dis&&(gr<0||n.Pay.Count(q=>q.Value>=0.01&&GrupNo(q.Key)!=gr)>0)&&n.TSay<4000&&Math.Max(n.Mx[0]-n.Mn[0],n.Mx[1]-n.Mn[1])>60; bool izg=!dis&&n.TSay<600&&n.Alan>12000&&Enumerable.Range(0,3).Max(q=>n.Mx[q]-n.Mn[q])>100;
      var L=new List<int>(); for(int t=n.TIlk;t<n.TIlk+n.TSay;t++){ L.Add(h.T[t*3]); L.Add(h.T[t*3+1]); L.Add(h.T[t*3+2]); L.Add(h.M[t]); }
      if(bol||izg){ kes++; s.Kesik[n.No]=true; var dz=new List<double[]>(); if(bol) foreach(var o in h.Odalar) if(n.Pay.ContainsKey(o.Ad)||gr<0) foreach(var r in o.R){ if(r[0]>n.Mx[0]+60||r[2]<n.Mn[0]-60||r[1]>n.Mx[1]+60||r[3]<n.Mn[1]-60) continue; foreach(var q in new[]{new[]{0,r[0]},new[]{0,r[2]},new[]{1,r[1]},new[]{1,r[3]}}) if(q[1]>n.Mn[(int)q[0]]+0.5&&q[1]<n.Mx[(int)q[0]]-0.5&&!dz.Any(w=>w[0]==q[0]&&Math.Abs(w[1]-q[1])<0.3)) dz.Add(q); }
        if(izg) for(int e=0;e<3;e++){ double boy=n.Mx[e]-n.Mn[e]; int say=(int)Math.Round(boy/40); if(boy<60) continue; for(int i=1;i<say;i++){ double c=n.Mn[e]+boy*i/say; if(!dz.Any(w=>w[0]==e&&Math.Abs(w[1]-c)<12)) dz.Add(new double[]{e,c}); } }
        foreach(var q in dz) L=Bol(L,K,N,U,(int)q[0],(float)q[1]); ek+=L.Count/4-n.TSay; }
      for(int i=0;i<L.Count;i+=4){ T.Add(L[i]); T.Add(L[i+1]); T.Add(L[i+2]); M.Add((ushort)L[i+3]); TN.Add(n.No); int g=gr;
        if(bol){ V3 a=Pt(K,L[i]),b=Pt(K,L[i+1]),c=Pt(K,L[i+2]); V3 f=V3.Cross(b-a,c-a).Bir(); V3 m=(a+b+c)*(1f/3f); g=OdaGrup(h,m.X+f.X*4,m.Y+f.Y*4,m.Z+f.Z*4); if(g<0) g=YakinGrup(h,m.X+f.X*4,m.Y+f.Y*4,m.Z+f.Z*4); } else if(g<0) g=YakinGrup(h,(n.Mn[0]+n.Mx[0])/2,(n.Mn[1]+n.Mx[1])/2,(n.Mn[2]+n.Mx[2])/2); TG.Add((byte)g); } }
    s.K=K.ToArray(); s.N=N.ToArray(); s.U=U.ToArray(); s.T=T.ToArray(); s.M=M.ToArray(); s.TN=TN.ToArray(); s.TG=TG.ToArray(); Y.L("kesme: {0} nesne, +{1} ucgen, toplam {2} ucgen {3} vertex",kes,ek,s.M.Length,s.K.Length/3); return s; }
  static V3 Pt(List<float> K,int v){ return new V3(K[v*3],K[v*3+1],K[v*3+2]); }
  static List<int> Bol(List<int> L,List<float> K,List<float> N,List<float> U,int ax,float c){
    var o=new List<int>(L.Count+64); var ara=new Dictionary<long,int>(); const float e=0.02f; int[] v=new int[3]; float[] d=new float[3];
    Func<int,int,int> kesis=(p,q)=>{ V3 a=Pt(K,p),b=Pt(K,q); bool ters=a.X>b.X||(a.X==b.X&&(a.Y>b.Y||(a.Y==b.Y&&a.Z>b.Z))); if(ters){ int w=p;p=q;q=w; V3 y=a;a=b;b=y; } long key=((long)p<<32)|(uint)q; int id; if(ara.TryGetValue(key,out id)) return id; double t=(c-(double)a[ax])/((double)b[ax]-a[ax]); id=K.Count/3; for(int i=0;i<3;i++) K.Add(i==ax?c:(float)(a[i]+t*((double)b[i]-a[i]))); V3 n=(new V3(N[p*3],N[p*3+1],N[p*3+2])*(float)(1-t)+new V3(N[q*3],N[q*3+1],N[q*3+2])*(float)t).Bir(); N.Add(n.X); N.Add(n.Y); N.Add(n.Z); for(int i=0;i<2;i++) U.Add((float)(U[p*2+i]+t*((double)U[q*2+i]-U[p*2+i]))); ara[key]=id; return id; };
    for(int i=0;i<L.Count;i+=4){ int m=L[i+3]; for(int k=0;k<3;k++){ v[k]=L[i+k]; d[k]=K[v[k]*3+ax]-c; if(Math.Abs(d[k])<e) d[k]=0; } bool ar=d[0]>0||d[1]>0||d[2]>0, ek=d[0]<0||d[1]<0||d[2]<0; if(!(ar&&ek)){ for(int k=0;k<4;k++) o.Add(L[i+k]); continue; }
      var A=new List<int>(); var B=new List<int>(); for(int k=0;k<3;k++){ int j=(k+1)%3; if(d[k]>=0) A.Add(v[k]); if(d[k]<=0) B.Add(v[k]); if((d[k]>0&&d[j]<0)||(d[k]<0&&d[j]>0)){ int x=kesis(v[k],v[j]); A.Add(x); B.Add(x); } }
      foreach(var q in new[]{A,B}) for(int k=1;k+1<q.Count;k++){ V3 a=Pt(K,q[0]),b=Pt(K,q[k]),g=Pt(K,q[k+1]); if(V3.Cross(b-a,g-a).Uz()<1e-5f) continue; o.Add(q[0]); o.Add(q[k]); o.Add(q[k+1]); o.Add(m); } }
    return o; }

  // 2) Gorunurluk: yurunebilir her yerden (goz 60-200 cm) ve sahne kameralarindan isinlar; carpan yuz + bir yansima
  public static int[] On,Ark; public static float[] Yakin;
  static ulong Kar(ref ulong s){ s+=0x9E3779B97F4A7C15UL; ulong z=s; z=(z^(z>>30))*0xBF58476D1CE4E5B9UL; z=(z^(z>>27))*0x94D049BB133111EBUL; return z^(z>>31); }
  static double Rs(ref ulong s){ return (Kar(ref s)>>11)*(1.0/9007199254740992.0); }
  public static byte[] SaydamYap(Sahne s){ var h=s.H; var b=new byte[s.M.Length]; for(int t=0;t<b.Length;t++){ var m=h.Mal[s.M[t]]; if(m.Kirilma>0.05||m.OpaklikDoku!=null||m.Opaklik<0.99) b[t]=1; } return b; }
  public static void Gorunurluk(Sahne s,Bvh bvh,string harita){
    int nt=s.M.Length; On=new int[nt]; Ark=new int[nt]; Yakin=new float[nt]; for(int i=0;i<nt;i++) Yakin[i]=1e9f; var pt=new List<V3>();
    using(var r=new BinaryReader(File.OpenRead(harita))){ double x0=r.ReadDouble(),y0=r.ReadDouble(),hc=r.ReadDouble(); int nx=r.ReadInt32(),ny=r.ReadInt32(); byte[] g=r.ReadBytes(nx*ny); int ad=Math.Max(1,(int)Math.Round(24/hc)),yr=(int)Math.Floor(13/hc); Y.L("carpisma haritasi {0}x{1} hucre {2} cm",nx,ny,hc);
      for(int j=ad/2;j<ny;j+=ad) for(int i=ad/2;i<nx;i+=ad){ bool dolu=false; for(int b=-yr;b<=yr&&!dolu;b++) for(int a=-yr;a<=yr;a++){ int p=i+a,q=j+b; if(p<0||q<0||p>=nx||q>=ny||g[q*nx+p]!=0){ dolu=true; break; } } if(dolu) continue; double x=x0+(i+0.5)*hc,y=y0+(j+0.5)*hc; foreach(var o in s.H.Odalar){ if(!o.R.Any(q=>x>=q[0]&&x<=q[2]&&y>=q[1]&&y<=q[3])) continue; foreach(double z in new[]{60.0,105,135,165,195}) if(o.ZAlt+z<o.ZUst-8) pt.Add(new V3(x+(z%7-3),y+(z%5-2),o.ZAlt+z)); break; } } }
    if(pt.Count==0) throw new Exception("yurunebilir alanda hic goz noktasi yok: carpisma haritasi ya da odalar yanlis (aktar.ps1 -YalnizHarita)");
    int hp=pt.Count; foreach(var k in s.H.Kamlar) if(k.Kirpma==null) pt.Add(new V3(k.Konum[0],k.Konum[1],k.Konum[2])); int gecersiz=0; long isin=0; const int NR=24000; var ok=new byte[pt.Count];
    Y.Kosut(pt.Count,1,pi=>{ V3 o=pt[pi]; ulong sd=(ulong)pi*7919+13; Isabet h; int arka=0; for(int i=0;i<64;i++){ V3 d=Yon(i,64,0.3); if(bvh.EnYakin(o,d,0.01f,1e5f,true,out h)&&h.Arka&&s.H.Nes[s.TN[h.Uc]].Kapali) arka++; } if(arka>20&&pi<hp){ Interlocked.Increment(ref gecersiz); return; } ok[pi]=1;
      double fz=Rs(ref sd)*6.2831853; int nr=pi>=hp?NR*4:NR; for(int i=0;i<nr;i++){ V3 d=Yon(i,nr,fz); V3 p=o; float t0=0.01f; for(int sek=0;sek<2;sek++){ bool v=false; float yol=0; for(int g=0;g<12;g++){ if(!bvh.EnYakin(p,d,t0,1e5f,false,out h)) break; int t=h.Uc; if(h.Arka) Ark[t]++; else { On[t]++; if(sek==0&&h.T<Yakin[t]) Yakin[t]=h.T; } if(bvh.Saydam[t]!=0){ t0=h.T+0.003f; continue; } v=true; V3 q=p+d*h.T; V3 n=s.Yn(t); if(h.Arka) n=-n; d=(d-n*(2*V3.Dot(d,n))).Bir(); p=q+n*0.02f; t0=1e-5f; break; } if(!v) break; } } Interlocked.Add(ref isin,nr*2); });
    int g1=0; for(int i=0;i<nt;i++) if(On[i]>0) g1++; Y.L("gorunurluk 1: {0} nokta ({1} gecersiz), ~{2} M isin, onden gorunen ucgen {3}",pt.Count,gecersiz,isin/1000000,g1);
    var gp=new List<V3>(); for(int i=0;i<pt.Count;i++) if(ok[i]!=0) gp.Add(pt[i]); var GP=gp.ToArray();
    // hala gorunmeyenler: ucgenden rastgele goz noktalarina; en uzak bakis = odalari saran kutunun kosegeni, en az 9 m
    double kx0=1e30,ky0=1e30,kx1=-1e30,ky1=-1e30; foreach(var o in s.H.Odalar) foreach(var r in o.R){ kx0=Math.Min(kx0,r[0]); ky0=Math.Min(ky0,r[1]); kx1=Math.Max(kx1,r[2]); ky1=Math.Max(ky1,r[3]); } float uzak=(float)Math.Max(900,Math.Min(2500,Math.Sqrt((kx1-kx0)*(kx1-kx0)+(ky1-ky0)*(ky1-ky0))));
    var kal=new List<int>(); for(int i=0;i<nt;i++) if(On[i]==0) kal.Add(i); int ek=0; Y.Kosut(kal.Count,256,ki=>{ int t=kal[ki]; ulong sd=(ulong)t*104729+5; V3 n=s.Yn(t); V3 a=s.P(s.T[t*3]),b=s.P(s.T[t*3+1]),c=s.P(s.T[t*3+2]); for(int i=0;i<140;i++){ V3 g=GP[(int)(Rs(ref sd)*GP.Length)]; float u=(float)Rs(ref sd),v=(float)Rs(ref sd); if(u+v>1){ u=1-u; v=1-v; } u=u*0.94f+0.02f; v=v*0.94f+0.02f; V3 p=a*(1-u-v)+b*u+c*v; V3 d=g-p; float l=d.Uz(); if(V3.Dot(d,n)<=0.001f*l) continue; if(l>uzak) continue; d=d*(1f/l); if(!bvh.Herhangi(p+n*0.01f,d,0.002f,l)){ On[t]=1; if(l<Yakin[t]) Yakin[t]=l; Interlocked.Increment(ref ek); break; } } });
    Y.L("gorunurluk 2: +{0} ucgen, gorunmeyen {1}",ek,kal.Count-ek); }
  static V3 Yon(int i,int n,double faz){ double z=1-(2*i+1.0)/n,r=Math.Sqrt(Math.Max(0,1-z*z)),f=i*2.399963229728653+faz; return new V3(r*Math.Cos(f),r*Math.Sin(f),z); }
}
