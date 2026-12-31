// pisir.exe <Kok> <is> [...]   Compiled and called by pisir_hazirla.ps1 and isle.ps1. C# 5.
//   atlas              layout, geometry, files for the bake scene (refuses to run while baked pictures exist)
//   isle               baked pictures -> isik\ (pages, mips, BC6H, per-vertex light);  yon  light direction map, always after isle
//   kapsama            does every baked picture cover the texels that the layout expects
//   sonkontrol         integrity of the arrays;  siyahtara  dark or missing surfaces seen from many views
//   kiyas [desen]      albedo * E * V against Corona's diffuse passes in ref\
//   nokta <kamera> x,y [x,y ...]   what lies under a pixel of the camera picture (960 wide);  esit <a.exr> <b.exr>  difference of two pictures by block size
// Environment: SG_OIIO = oiiotool.exe, SG_OIDN = the OpenImageDenoise DLL of Corona.
using System; using System.IO; using System.Linq;
public static class Program {
  public static int Main(string[] a){ System.Threading.Thread.CurrentThread.CurrentCulture=Y.IC; System.Diagnostics.Process.GetCurrentProcess().PriorityClass=System.Diagnostics.ProcessPriorityClass.BelowNormal; if(a.Length<2){ Console.WriteLine("pisir.exe <Kok> atlas|isle|yon|kapsama|sonkontrol|siyahtara|kiyas|nokta|esit"); return 2; }
    try { Proje.Oku(a[0]); string is_=a[1]; Y.Gunluk=new StreamWriter(Proje.Ara+"\\"+is_+".log",false); bool iyi=true;
      switch(is_){ case "atlas": if(Directory.GetFiles(Proje.Pisme,"*.exr").Length>0) throw new Exception("pisirilmis resim var; yeni yerlesim hepsini gecersiz kilar. pisir_hazirla.ps1 -Yeniden kullanin"); Atlas.Calis(); EkYuz.Calis(150); Atlas.GeoYaz(Atlas.AraOku()); break;
        case "isle": Isle.Calis(a.Length>2&&a[2]=="eksik"); break; case "yon": Yon.Calis(); break; case "kapsama": iyi=HamIsik.Hepsi(); break; case "sonkontrol": iyi=SonKontrol.Calis(); break; case "siyahtara": iyi=SiyahTara.Calis(); break; case "kiyas": Kiyas.Calis(a.Length>2?a[2]:""); break;
        case "nokta": Nokta.Calis(a[2],a.Skip(3).ToArray()); break; case "esit": Esit.Calis(a[2],a[3]); break; default: Console.WriteLine("is yok: "+is_); return 2; } return iyi?0:3; }
    catch(Exception e){ Y.L("HATA {0}",e.ToString().Replace("{","(").Replace("}",")")); return 1; } finally { if(Y.Gunluk!=null) Y.Gunluk.Close(); } }
}
