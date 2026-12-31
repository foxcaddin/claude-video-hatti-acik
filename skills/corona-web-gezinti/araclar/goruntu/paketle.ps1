# Dosyalari <Kok>\uygulama\veri\*.js bicimine cevirir (file:// ile acilan sayfa baska turlu yerel dosya okuyamaz) ve veri\liste.js dizinini yeniler.
# Hedef: -Hedef <veri klasoru>, yoksa -Kok (ya da SAHNE3D_KOK) altinda uygulama\veri. Ad yalniz A-Z a-z 0-9 _ - icerir.
#   paketle.ps1 -Girdi D:\...\konum.f32 -Ad konum                 gzip (varsayilan: uzantiya gore; png/jpg/webp/avif/gz ham kalir)
#   paketle.ps1 -Girdi a.f16 -Ad isik_a -Suz 2                    bayt ayirma suzgeci: 2/4/8 baytlik sayi dizilerini daha iyi sikistirir
#   paketle.ps1 -Girdi D:\...\doku\*.webp -Onek doku_             bircok dosya: ad = onek + dosya adi (uzantisiz)
#   paketle.ps1 -Sil konum,isik_*                                 paketi siler
#   paketle.ps1 -Liste                                            yalniz liste.js yenilenir ve ozet yazilir
param([string[]]$Girdi, [string]$Ad, [string]$Onek = '', [ValidateSet('', 'gz', 'ham')][string]$Tur = '', [int]$Suz = 0, [double]$ParcaMB = 6,
      [string[]]$Sil, [switch]$Liste, [string]$Hedef = '', [string]$Kok = $env:SAHNE3D_KOK, [switch]$Sessiz)
$ErrorActionPreference = 'Stop'
if (-not $Hedef) { if (-not $Kok) { throw '-Hedef ya da -Kok verin' }; $Hedef = Join-Path $Kok 'uygulama\veri' }
if (-not (Test-Path $Hedef)) { New-Item -ItemType Directory -Force $Hedef | Out-Null }
$Hedef = (Resolve-Path $Hedef).ProviderPath
if (-not ('GezintiPaket' -as [type])) {
Add-Type -Language CSharp -TypeDefinition @'
using System; using System.IO; using System.IO.Compression; using System.Text; using System.Collections.Generic; using System.Threading.Tasks; using System.Globalization;
public static class GezintiPaket {
  static string K(string s) { return s.Replace("\\", "\\\\").Replace("\"", "\\\""); }
  // her parca kendi basina bir gzip: tarayicida kosut acilir, boylari onceden bilindigi icin dogrudan yerine yazilir
  public static string Yaz(string girdi, string hedef, string ad, bool gz, int suz, string mime, int parca) {
    byte[] b = File.ReadAllBytes(girdi);
    if (suz > 1) parca = Math.Max(suz, parca / suz * suz);
    int n = gz ? Math.Max(1, (int)(((long)b.Length + parca - 1) / parca)) : 1;
    foreach (string e in Eski(hedef, ad)) File.Delete(e);
    long[] boy = new long[n];
    Parallel.For(0, n, i => {
      int bas = gz ? i * parca : 0, u = gz ? Math.Min(parca, b.Length - bas) : b.Length; byte[] c;
      if (gz) {
        byte[] ham = new byte[u];
        if (suz > 1) { int m = u / suz; for (int s = 0; s < suz; s++) for (int k = 0; k < m; k++) ham[s * m + k] = b[bas + k * suz + s]; for (int k = m * suz; k < u; k++) ham[k] = b[bas + k]; }
        else Buffer.BlockCopy(b, bas, ham, 0, u);
        using (MemoryStream ms = new MemoryStream()) { using (GZipStream g = new GZipStream(ms, CompressionLevel.Optimal, true)) g.Write(ham, 0, u); c = ms.ToArray(); }
      } else c = b;
      string dn = n == 1 ? ad : ad + "." + i.ToString("000");
      StringBuilder t = new StringBuilder(c.Length / 3 * 4 + 400);
      // ilk satir dizin icindir: liste.js bu satirlardan kurulur
      t.AppendFormat(CultureInfo.InvariantCulture, "//GEZINTI {{\"ad\":\"{0}\",\"i\":{1},\"n\":{2},\"tur\":\"{3}\",\"suz\":{4},\"mime\":\"{5}\",\"boy\":{6},\"h\":{7}}}\n", K(ad), i, n, gz ? "gz" : "ham", suz, mime, b.Length, u);
      t.Append("GEZINTI_VERI(\"").Append(K(dn)).Append("\",\"").Append(Convert.ToBase64String(c)).Append("\");\n");
      File.WriteAllText(Path.Combine(hedef, dn + ".js"), t.ToString(), new UTF8Encoding(false)); boy[i] = t.Length;
    });
    long top = 0; foreach (long q in boy) top += q;
    return string.Format(CultureInfo.InvariantCulture, "{0,-28} {1,10:F2} MB -> {2,9:F2} MB  {3} parca", ad, b.Length / 1048576.0, top / 1048576.0, n);
  }
  public static List<string> Eski(string hedef, string ad) {
    List<string> r = new List<string>();
    foreach (string f in Directory.GetFiles(hedef, ad + "*.js")) { string k = Path.GetFileNameWithoutExtension(f); if (k == ad || (k.Length == ad.Length + 4 && k.StartsWith(ad + ".") && char.IsDigit(k[k.Length - 1]) && char.IsDigit(k[k.Length - 2]) && char.IsDigit(k[k.Length - 3]))) r.Add(f); }
    return r;
  }
  static string Al(string s, string k) { int i = s.IndexOf("\"" + k + "\":"); if (i < 0) return ""; i += k.Length + 3; if (s[i] == '"') { int j = s.IndexOf('"', i + 1); return s.Substring(i + 1, j - i - 1); } int e = i; while (e < s.Length && (char.IsDigit(s[e]) || s[e] == '-')) e++; return s.Substring(i, e - i); }
  public static string Dizin(string hedef) {
    SortedDictionary<string, SortedDictionary<int, string[]>> g = new SortedDictionary<string, SortedDictionary<int, string[]>>(StringComparer.Ordinal); long top = 0;
    foreach (string f in Directory.GetFiles(hedef, "*.js")) {
      string dn = Path.GetFileNameWithoutExtension(f); if (dn == "liste" || dn == "ayar") continue; // ayar.js veri degil, sayfanin kendi ayari
      string bas; using (StreamReader r = new StreamReader(f, Encoding.UTF8)) { char[] c = new char[600]; int u = r.ReadBlock(c, 0, 600); bas = new string(c, 0, u); }
      long b = new FileInfo(f).Length; top += b; string ad = dn, i = "0", tur = "", suz = "0", mime = "", boy = "0", h = "0", n = "1";
      if (bas.StartsWith("//GEZINTI ")) { bas = bas.Substring(0, bas.IndexOf('\n')); ad = Al(bas, "ad"); i = Al(bas, "i"); n = Al(bas, "n"); tur = Al(bas, "tur"); suz = Al(bas, "suz"); mime = Al(bas, "mime"); boy = Al(bas, "boy"); h = Al(bas, "h"); }
      if (!g.ContainsKey(ad)) g[ad] = new SortedDictionary<int, string[]>(); g[ad][int.Parse(i)] = new string[] { dn, b.ToString(), h, tur, suz, mime, boy, n };
    }
    StringBuilder t = new StringBuilder("GEZINTI_LISTE([\n"); int say = 0;
    foreach (KeyValuePair<string, SortedDictionary<int, string[]>> k in g) {
      string[] q = null; StringBuilder p = new StringBuilder(); foreach (string[] x in k.Value.Values) { q = x; if (p.Length > 0) p.Append(","); p.Append("[\"" + K(x[0]) + "\"," + x[1] + "," + x[2] + "]"); }
      if (int.Parse(q[7]) != k.Value.Count) throw new Exception("Eksik parca: " + k.Key + " (" + k.Value.Count + "/" + q[7] + ")");
      if (say++ > 0) t.Append(",\n"); t.Append("{\"ad\":\"" + K(k.Key) + "\",\"tur\":\"" + q[3] + "\",\"suz\":" + q[4] + ",\"mime\":\"" + q[5] + "\",\"boy\":" + q[6] + ",\"parca\":[" + p + "]}");
    }
    t.Append("\n]);\n"); File.WriteAllText(Path.Combine(hedef, "liste.js"), t.ToString(), new UTF8Encoding(false));
    return string.Format(CultureInfo.InvariantCulture, "liste.js: {0} veri, toplam {1:F2} MB", say, top / 1048576.0);
  }
}
'@
}
$mime = @{ '.png' = 'image/png'; '.jpg' = 'image/jpeg'; '.jpeg' = 'image/jpeg'; '.webp' = 'image/webp'; '.avif' = 'image/avif' }
$kilit = New-Object Threading.Mutex($false, 'Gezinti_Paketle')   # ayni anda iki kisi paketlerse dizin bozulmaz
[void]$kilit.WaitOne()
try {
  foreach ($s in $Sil) { Get-ChildItem $Hedef -Filter *.js | Where-Object { $k = $_.BaseName -replace '\.\d{3}$', ''; $k -like $s -and $_.Name -notin 'liste.js', 'ayar.js' } | Remove-Item -Force }
  if ($Girdi) {
    $dosya = @($Girdi | ForEach-Object { Get-Item -Path $_ } | Where-Object { -not $_.PSIsContainer })
    if (-not $dosya.Count) { throw "Girdi bulunamadi: $Girdi" }
    if ($Ad -and $dosya.Count -gt 1) { throw '-Ad yalniz tek dosyayla kullanilir; cok dosyada -Onek kullanin' }
    foreach ($f in $dosya) {
      $ext = $f.Extension.ToLowerInvariant(); $isim = $(if ($Ad) { $Ad } else { $Onek + $f.BaseName })
      if ($isim -cnotmatch '^[A-Za-z0-9_\-]+$') { throw "Ad yalniz A-Z a-z 0-9 _ - icerebilir: $isim" }
      $m = $(if ($mime.ContainsKey($ext)) { $mime[$ext] } else { '' }); $gz = $(if ($Tur) { $Tur -eq 'gz' } else { -not $m })
      $o = [GezintiPaket]::Yaz($f.FullName, $Hedef, $isim, $gz, $(if ($gz) { $Suz } else { 0 }), $m, [int]($ParcaMB * 1MB)); if (-not $Sessiz) { $o }
    }
  }
  [GezintiPaket]::Dizin($Hedef)
} finally { $kilit.ReleaseMutex() }
