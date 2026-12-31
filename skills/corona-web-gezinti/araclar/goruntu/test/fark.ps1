# Iki klasordeki ayni adli resimleri karsilastirir: kod ya da veri degisince goruntu gercekten ayni mi (regresyon)?
#   fark.ps1 -A D:\is\olcum\once -B D:\is\olcum\sonra [-Desen Sunum_0*] [-Resim <klasor>]     -Resim: farkin 8 kat buyutulmus resmi
# Goruntuleyici cikisi 1/255 titretir; titretme piksel yerine bagli oldugundan ayni kod + ayni veri 0 fark verir, sayisal yuvarlama en cok 1-2 basamak.
param([Parameter(Mandatory = $true)][string]$A, [Parameter(Mandatory = $true)][string]$B, [string]$Desen = '*', [string]$Resim = '')
$ErrorActionPreference = 'Stop'; Add-Type -AssemblyName System.Drawing
if (-not ('GezintiFark' -as [type])) { Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System; using System.Drawing; using System.Drawing.Imaging; using System.Runtime.InteropServices;
public static class GezintiFark {
  static byte[] Oku(string f, out int w, out int h) { using (Bitmap b = new Bitmap(f)) { w = b.Width; h = b.Height; BitmapData d = b.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadOnly, PixelFormat.Format24bppRgb); byte[] r = new byte[w * h * 3]; for (int y = 0; y < h; y++) Marshal.Copy(new IntPtr(d.Scan0.ToInt64() + (long)y * d.Stride), r, y * w * 3, w * 3); b.UnlockBits(d); return r; } }
  public static double[] Olc(string a, string b, string cikis) {
    int w, h, w2, h2; byte[] p = Oku(a, out w, out h), q = Oku(b, out w2, out h2); if (w != w2 || h != h2) throw new Exception("boylar farkli: " + a);
    double top = 0, isaret = 0; int en = 0; long c1 = 0, c2 = 0, c8 = 0; byte[] r = cikis == null ? null : new byte[p.Length];
    for (int i = 0; i < p.Length; i += 3) { int m = 0; for (int e = 0; e < 3; e++) { int d = q[i + e] - p[i + e]; isaret += d; int u = Math.Abs(d); top += u; if (u > m) m = u; if (r != null) r[i + e] = (byte)Math.Min(255, u * 8); } if (m > en) en = m; if (m > 1) c1++; if (m > 2) c2++; if (m > 8) c8++; }
    if (r != null) using (Bitmap o = new Bitmap(w, h, PixelFormat.Format24bppRgb)) { BitmapData d = o.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.WriteOnly, PixelFormat.Format24bppRgb); for (int y = 0; y < h; y++) Marshal.Copy(r, y * w * 3, new IntPtr(d.Scan0.ToInt64() + (long)y * d.Stride), w * 3); o.UnlockBits(d); o.Save(cikis, ImageFormat.Png); }
    double n = w * (double)h; return new double[] { top / n / 3, isaret / n / 3, en, 100 * c1 / n, 100 * c2 / n, 100 * c8 / n };
  }
}
'@ }
if ($Resim) { $null = New-Item -ItemType Directory -Force $Resim; $Resim = (Resolve-Path -LiteralPath $Resim).ProviderPath }
$A = (Resolve-Path -LiteralPath $A).ProviderPath; $B = (Resolve-Path -LiteralPath $B).ProviderPath
$satir = foreach ($f in Get-ChildItem -LiteralPath $A -Filter '*.png' | Where-Object { $_.BaseName -like $Desen }) {
  $es = Join-Path $B $f.Name; if (-not (Test-Path -LiteralPath $es)) { Write-Warning "karsiligi yok: $($f.Name)"; continue }
  $s = [GezintiFark]::Olc($f.FullName, $es, $(if ($Resim) { Join-Path $Resim $f.Name } else { [NullString]::Value }))
  [pscustomobject]@{ resim = $f.BaseName; ortFark = [Math]::Round($s[0], 4); isaretli = [Math]::Round($s[1], 4); enBuyuk = $s[2]; 'ustu1_%' = [Math]::Round($s[3], 3); 'ustu2_%' = [Math]::Round($s[4], 3); 'ustu8_%' = [Math]::Round($s[5], 3) }
}
$satir | Format-Table -AutoSize | Out-String -Width 160
