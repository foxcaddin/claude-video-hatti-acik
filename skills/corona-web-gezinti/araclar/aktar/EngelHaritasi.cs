// Collision map from <Kok>\ham: everything between 12 and 185 cm above the floor, 4 cm cells. Called by aktar.ps1 (engel haritasi). C# 5.
// File veri\engel_haritasi.bin, little endian: double x0, double y0, double cell (cm), int32 nx, int32 ny, then nx*ny bytes, row by row [y*nx + x], x east, y north; 0 = free, 1 = blocked.
// Only free cells connected with a room's start point (or, without one, with the largest free area of the room) stay 0: the inside of a cupboard is not walkable.
// One floor level: the lowest zAlt of the rooms counts.
using System; using System.Collections.Generic; using System.Drawing; using System.Drawing.Imaging; using System.IO; using System.Linq;
public static class EngelHaritasi {
    static double x0, y0, hucre; static int nx, ny; static byte[] ham;
    static T[] Oku<T>(string p, int b) { byte[] x = File.ReadAllBytes(p); T[] a = new T[x.Length / b]; Buffer.BlockCopy(x, 0, a, 0, a.Length * b); return a; }
    // aralik: first and last+1 triangle of every solid object; oda: x1,y1,x2,y2 lists; bas: start points x,y (NaN = none), one per room
    public static string Kur(string hamDizin, string cikti, string resim, int[] ilk, int[] son, double[][][] oda, double[][] bas, double zAlt, double alt, double ust, double hucreBoy, double pay) {
        hucre = hucreBoy; var R = oda.SelectMany(o => o).ToArray(); x0 = R.Min(r => r[0]) - pay; y0 = R.Min(r => r[1]) - pay; nx = (int)Math.Ceiling((R.Max(r => r[2]) + pay - x0) / hucre); ny = (int)Math.Ceiling((R.Max(r => r[3]) + pay - y0) / hucre); ham = new byte[nx * ny];
        float[] K = Oku<float>(hamDizin + "\\konum.f32", 4); uint[] T = Oku<uint>(hamDizin + "\\ucgen.u32", 4);
        for (int n = 0; n < ilk.Length; n++) for (int t = ilk[n]; t < son[n]; t++) {
            var p = new List<double[]>(); for (int k = 0; k < 3; k++) { int v = (int)T[t * 3 + k] * 3; p.Add(new double[] { K[v], K[v + 1], K[v + 2] }); }
            p = Kes(Kes(p, zAlt + alt, 1), -(zAlt + ust), -1); for (int k = 1; k + 1 < p.Count; k++) Isle(p[0], p[k], p[k + 1]);
        }
        // free areas
        int[] bol = new int[nx * ny]; int say = 0; var boy = new List<int> { 0 }; var yig = new Stack<int>();
        for (int s = 0; s < bol.Length; s++) { if (ham[s] != 0 || bol[s] != 0) continue; say++; int adet = 0; bol[s] = say; yig.Push(s); while (yig.Count > 0) { int c = yig.Pop(); adet++; int x = c % nx, y = c / nx; if (x > 0) Ek(c - 1, bol, say, yig); if (x < nx - 1) Ek(c + 1, bol, say, yig); if (y > 0) Ek(c - nx, bol, say, yig); if (y < ny - 1) Ek(c + nx, bol, say, yig); } boy.Add(adet); }
        var sec = new HashSet<int>(); var sb = new System.Text.StringBuilder();
        for (int o = 0; o < oda.Length; o++) {
            int b = 0; if (!double.IsNaN(bas[o][0])) { int cx = (int)Math.Floor((bas[o][0] - x0) / hucre), cy = (int)Math.Floor((bas[o][1] - y0) / hucre); if (cx >= 0 && cy >= 0 && cx < nx && cy < ny) b = bol[cy * nx + cx]; if (b == 0) sb.AppendLine("UYARI oda " + (o + 1) + ": baslangic noktasi dolu bir hucrede"); }
            var h = new Dictionary<int, int>(); int top = 0; for (int y = 0; y < ny; y++) for (int x = 0; x < nx; x++) { double wx = x0 + (x + 0.5) * hucre, wy = y0 + (y + 0.5) * hucre; if (!oda[o].Any(r => wx >= r[0] && wx <= r[2] && wy >= r[1] && wy <= r[3])) continue; int c = bol[y * nx + x]; if (c == 0) continue; int q; h.TryGetValue(c, out q); h[c] = q + 1; top++; }
            if (b == 0 && h.Count > 0) b = h.OrderByDescending(z => z.Value).First().Key; if (b == 0) { sb.AppendLine("UYARI oda " + (o + 1) + ": bos hucre yok"); continue; } sec.Add(b); int kac; h.TryGetValue(b, out kac); sb.AppendLine("oda " + (o + 1) + ": yurunur alan " + (kac * hucre * hucre / 1e4).ToString("F1") + " m2 (bos " + (top * hucre * hucre / 1e4).ToString("F1") + ")");
        }
        int kapanan = 0; for (int c = 0; c < ham.Length; c++) if (ham[c] == 0 && !sec.Contains(bol[c])) { ham[c] = 1; kapanan++; }
        // does the free area leave the rooms? then a wall or an outer door is missing or open
        int disari = 0; for (int x = 0; x < nx; x++) { if (ham[x] == 0) disari++; if (ham[(ny - 1) * nx + x] == 0) disari++; } if (disari > 0) sb.AppendLine("UYARI yurunur alan odalarin disina aciliyor (" + disari + " kenar hucresi): dis kapi ya da eksik duvar");
        using (BinaryWriter w = new BinaryWriter(File.Create(cikti))) { w.Write(x0); w.Write(y0); w.Write(hucre); w.Write(nx); w.Write(ny); w.Write(ham); }
        using (var bmp = new Bitmap(nx * 2, ny * 2, PixelFormat.Format24bppRgb)) { for (int y = 0; y < ny * 2; y++) for (int x = 0; x < nx * 2; x++) { double wx = x0 + (x / 2 + 0.5) * hucre, wy = y0 + (ny - 1 - y / 2 + 0.5) * hucre; bool ic = oda.Any(o => o.Any(r => wx >= r[0] && wx <= r[2] && wy >= r[1] && wy <= r[3])); bmp.SetPixel(x, y, ham[(ny - 1 - y / 2) * nx + x / 2] != 0 ? Color.FromArgb(40, 40, 44) : ic ? Color.White : Color.FromArgb(255, 170, 120)); } bmp.Save(resim, ImageFormat.Png); }
        return "engel haritasi " + nx + " x " + ny + " hucre, " + hucre + " cm; kapali bosluk " + kapanan + " hucre\r\n" + sb.ToString().TrimEnd();
    }
    static void Ek(int c, int[] bol, int no, Stack<int> yig) { if (ham[c] == 0 && bol[c] == 0) { bol[c] = no; yig.Push(c); } }
    static List<double[]> Kes(List<double[]> p, double sinir, int yon) {
        List<double[]> r = new List<double[]>();
        for (int i = 0; i < p.Count; i++) { double[] a = p[i], b = p[(i + 1) % p.Count]; double da = a[2] * yon - sinir, db = b[2] * yon - sinir; if (da >= 0) r.Add(a); if ((da >= 0) != (db >= 0)) { double t = da / (da - db); r.Add(new double[] { a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), a[2] + t * (b[2] - a[2]) }); } }
        return r;
    }
    static void Isle(double[] a, double[] b, double[] c) {
        double enb = Math.Max(Uz(a, b), Math.Max(Uz(b, c), Uz(c, a))); int n = Math.Max(1, (int)Math.Ceiling(enb / (hucre * 0.5)));
        for (int i = 0; i <= n; i++) for (int j = 0; j <= n - i; j++) { double u = (double)i / n, v = (double)j / n, w = 1 - u - v; int cx = (int)Math.Floor((a[0] * w + b[0] * u + c[0] * v - x0) / hucre), cy = (int)Math.Floor((a[1] * w + b[1] * u + c[1] * v - y0) / hucre); if (cx >= 0 && cy >= 0 && cx < nx && cy < ny) ham[cy * nx + cx] = 1; }
    }
    static double Uz(double[] a, double[] b) { double x = a[0] - b[0], y = a[1] - b[1]; return Math.Sqrt(x * x + y * y); }
}