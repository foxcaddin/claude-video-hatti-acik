using System; using System.IO; using System.Linq; using System.Collections.Generic;
// iki dogrusal goruntuyu blok ortalamalariyla karsilastirir (gurultu tahmini ile)
public static class Esit {
  public static void Calis(string a,string b){ var x=Exr.Oku(a); var y=Exr.Oku(b); int n=x.W*x.H; Y.L("{0}x{1} {2} | {3}",x.W,x.H,Path.GetFileName(a),Path.GetFileName(b)); Func<Goruntu,int,double> L=(g,i)=>0.2126*g.R[i]+0.7152*g.G[i]+0.0722*g.B[i];
    double sx=0,sy=0; for(int i=0;i<n;i++){ sx+=L(x,i); sy+=L(y,i); } Y.L("ortalama {0:0.00000} {1:0.00000} oran {2:0.0000}",sx/n,sy/n,sy/sx);
    foreach(int B in new[]{1,4,16,32}){ var q=new List<double>(); var kotu=new List<string>(); for(int by=0;by+B<=x.H;by+=B) for(int bx=0;bx+B<=x.W;bx+=B){ double p=0,r=0; for(int j=0;j<B;j++) for(int i=0;i<B;i++){ int o=(by+j)*x.W+bx+i; p+=L(x,o); r+=L(y,o); } double m=(p+r)/2; if(m/(B*B)<1e-3) continue; double e=(r-p)/m; q.Add(e); if(B==32&&Math.Abs(e)>0.03) kotu.Add(string.Format("({0},{1}) {2:0.00}",bx,by,e)); } var s=q.OrderBy(v=>v).ToList(); Y.L("blok {0,2}: medyan {1:0.0000} | mutlak medyan {2:0.0000} %95 {3:0.0000} en cok {4:0.0000}",B,s[s.Count/2],Yuz(q,0.5),Yuz(q,0.95),Yuz(q,1)); if(B==32) Y.L("  >%3 bloklar: {0}",string.Join(" ",kotu)); } }
  static double Yuz(List<double> q,double p){ var s=q.Select(Math.Abs).OrderBy(v=>v).ToList(); return s[Math.Min(s.Count-1,(int)(p*s.Count))]; }
}
