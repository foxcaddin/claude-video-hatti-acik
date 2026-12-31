// proje.json, the folders of <Kok>, exposure groups and bake sets. C# 5.
using System; using System.Collections.Generic; using System.IO; using System.Linq;
public static class Proje {
  public static string Kok,HamYol,Isik,Ara,Pisme,Olcum,Ref; public static Dictionary<string,object> J;
  public static int SayfaIstek; public static double Yogunluk=1; public static string[] Bitki=new string[0],AyriAd=new string[0];
  public static double[] GrupEv; static readonly Dictionary<string,int> oda=new Dictionary<string,int>();
  // Rooms with the same ev form one exposure group. A bake set holds the surfaces of one group, one light list and one kind, and is one picture per run.
  // set number = kind * NG * (NA + 1) + list * NG + group.  kind: 0 solid, 1 front of a sheet that is seen from both sides or lets light through, 2 its back.  list: 0 none, else 1 + index in ayriGrup.
  public static int NG{ get{ return GrupEv.Length; } } public static int NA{ get{ return AyriAd.Length; } } public static int TK{ get{ return 3*NG*(NA+1); } }
  public static int KumeNo(int tur,int ayri,int grup){ return (tur*(NA+1)+ayri)*NG+grup; }
  public static int KTur(int k){ return k/(NG*(NA+1)); } public static int KAyri(int k){ return k%(NG*(NA+1))/NG; } public static int KGrup(int k){ return k%NG; }
  public static object Al(Dictionary<string,object> d,string ad){ object o; return d!=null&&d.TryGetValue(ad,out o)?o:null; }
  static string[] Ls(object o){ return o is string?new[]{(string)o}:o is object[]?((object[])o).Select(q=>Convert.ToString(q,Y.IC)).ToArray():new string[0]; }
  public static int OdaGrup(string ad){ int g; return ad!=null&&oda.TryGetValue(ad,out g)?g:-1; }
  public static int AyriNo(string ad){ if(string.IsNullOrEmpty(ad)) return 0; int i=Array.IndexOf(AyriAd,ad); if(i<0) throw new Exception("ham\\sahne.json icindeki '"+ad+"' grubu proje.json ayriGrup listesinde yok: aktar.ps1 yeniden calistirilmali"); return i+1; }
  // * and ? as in matchPattern of MAXScript, case ignored
  public static bool Uyar(string ad,string[] desen){ foreach(string d in desen) if(System.Text.RegularExpressions.Regex.IsMatch(ad,"^"+System.Text.RegularExpressions.Regex.Escape(d).Replace("\\*",".*").Replace("\\?",".")+"$",System.Text.RegularExpressions.RegexOptions.IgnoreCase|System.Text.RegularExpressions.RegexOptions.CultureInvariant)) return true; return false; }
  public static void Oku(string kok){
    Kok=Path.GetFullPath(kok).TrimEnd('\\'); HamYol=Kok+"\\ham"; Isik=Kok+"\\isik"; Ara=Kok+"\\veri\\atlas"; Pisme=Kok+"\\veri\\pisme"; Olcum=Kok+"\\olcum\\pisirme"; Ref=Kok+"\\ref"; foreach(string d in new[]{Isik,Ara,Pisme,Olcum}) Directory.CreateDirectory(d);
    J=Y.Json(Kok+"\\proje.json"); var ps=Al(J,"pisirme") as Dictionary<string,object>; Atlas.SN=Al(ps,"sayfa")==null?2048:(int)Y.D(Al(ps,"sayfa")); SayfaIstek=(int)Y.D(Al(ps,"sayfaSay")); Yogunluk=Al(ps,"yogunluk")==null?1:Y.D(Al(ps,"yogunluk")); if(!(Yogunluk>0)) Yogunluk=1;
    Bitki=Ls(Al(J,"bitki")); var ay=Al(J,"ayriGrup") as object[]; AyriAd=ay==null?new string[0]:ay.Cast<Dictionary<string,object>>().Select(q=>(string)Al(q,"ad")).ToArray();
    var ev=new List<double>(); int no=0; foreach(Dictionary<string,object> o in (object[])Al(J,"odalar")){ no++; string n=Al(o,"no")==null?no.ToString():Convert.ToString(Al(o,"no"),Y.IC),ad=(Al(o,"ad") as string)??("Oda "+n); double e=Math.Round(Y.D(Al(o,"ev")),2); int g=ev.IndexOf(e); if(g<0){ g=ev.Count; ev.Add(e); } oda[ad]=g; }
    GrupEv=ev.ToArray(); Atlas.KumeKur(); }
  public static string KumeAd(int k){ int t=KTur(k),a=KAyri(k); return "g"+(KGrup(k)+1)+(a>0?"_"+AyriAd[a-1]:"")+(t==1?"_on":t==2?"_arka":""); }
  // what the layout depends on (exported geometry, page size, exposures, groups, rooms); stored in atlas.bin
  public static string Imza(){ string g; using(var sha=System.Security.Cryptography.SHA1.Create()) g=string.Join("",new[]{"konum.f32","ucgen.u32","ucgen_malzeme.u16"}.Select(a=>{ using(var f=File.OpenRead(HamYol+"\\"+a)) return BitConverter.ToString(sha.ComputeHash(f)).Replace("-","").Substring(0,8); })); return g+"|"+Atlas.SN+"|"+string.Join(",",GrupEv.Select(v=>v.ToString("0.##",Y.IC)))+"|"+string.Join(",",AyriAd)+"|"+string.Join(",",oda.OrderBy(q=>q.Key,StringComparer.Ordinal).Select(q=>q.Key+"="+q.Value)); }
}
