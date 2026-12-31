// Goruntu verisi hazirlayici: <Kok>\proje.json + <Kok>\ham + isik klasoru + engel haritasi  ->  uygulamanin okuyacagi ikili dosyalar.
//   hazirla.exe <Kok> <isikKlasoru> <cikis> <engel_haritasi.bin> [gorunurluk=1] [isin=1200000]
// Cikis dosyalari: g_konum.f32 g_normal.i16 g_uv.f32 g_isikuv.u16 g_ek.u8 g_gordik.u8 g_tepe.u32 g_ucgen.d32 gorunur.bin gorisik.r8 gordik.d8 yon.rgb8 sahne.json doku_boy.txt
// Sahneye ozgu her sey proje.json'dan gelir (alanlar: referans\proje-json.md). Derleme ve cagirma: veri_hazirla.ps1. Anlatim: referans\goruntuleyici.md
using System; using System.IO; using System.Text; using System.Linq; using System.Collections.Generic; using System.Threading; using System.Threading.Tasks; using System.Globalization; using System.Web.Script.Serialization;

class Duzlem { public int no; public string ad; public double nx, ny, nz, d, tol, agirlik; public bool keskin; public int[] mz; public double[] kutu; }
class Oda { public int no; public string ad; public double zAlt, zUst; public double[][] d; public object ev; public double olcumFark; public int[] acik; }
class Kume { public int gecis, oda, hx, hy; public List<int> uc = new List<int>(); public float[] mn = { 1e9f, 1e9f, 1e9f }, mx = { -1e9f, -1e9f, -1e9f }; public int ilk, say, mal = -1; public string ad = ""; }

static class Hazirla
{
    static T[] Oku<T>(string f, int bs) where T : struct { byte[] b = File.ReadAllBytes(f); T[] r = new T[b.Length / bs]; Buffer.BlockCopy(b, 0, r, 0, b.Length); return r; }
    static void Yaz<T>(string f, T[] a, int bs) where T : struct { byte[] b = new byte[a.Length * bs]; Buffer.BlockCopy(a, 0, b, 0, b.Length); File.WriteAllBytes(f, b); }
    static Dictionary<string, object> S(object o) { return (Dictionary<string, object>)o; }
    static double D(object o) { return o == null ? 0 : Convert.ToDouble(o, CultureInfo.InvariantCulture); }
    static double[] Dz(object o) { return ((object[])o).Select(D).ToArray(); }
    static object Oz(Dictionary<string, object> s, string k) { object o; return s != null && s.TryGetValue(k, out o) ? o : null; }
    static double Sy(Dictionary<string, object> s, string k, double yoksa) { object o = Oz(s, k); return o == null ? yoksa : D(o); }
    static string[] Mt(object o) { return o == null ? new string[0] : o is string ? new[] { (string)o } : ((object[])o).Select(z => (string)z).ToArray(); }
    /* ad deseni: * ve ? ; buyuk kucuk harf ayrimi yok */
    static bool Uyar(string ad, IEnumerable<string> desen) { foreach (string q in desen) if (System.Text.RegularExpressions.Regex.IsMatch(ad, "^" + System.Text.RegularExpressions.Regex.Escape(q).Replace("\\*", ".*").Replace("\\?", ".") + "$", System.Text.RegularExpressions.RegexOptions.IgnoreCase | System.Text.RegularExpressions.RegexOptions.CultureInvariant)) return true; return false; }
    /* paket ve veri adi yalniz A-Z a-z 0-9 _ - icerir */
    static string Guvenli(string dosya) { return System.Text.RegularExpressions.Regex.Replace(Path.GetFileNameWithoutExtension(dosya), "[^A-Za-z0-9_\\-]", "_") + Path.GetExtension(dosya).ToLowerInvariant(); }
    static void Uyari(string s) { Console.WriteLine("UYARI: " + s); }

    static float[] P, N, UV; static uint[] T; static ushort[] M; static int nt;

    // yansima duzlemleri (Max cm), proje.json "duzlemler". no: tepe bilgisindeki numara (1-31). Duzlem, tol icinde kalan ve malzemesi tutan ucgenlerdir.
    static Duzlem[] DZ = new Duzlem[0]; static readonly Duzlem[] DN = new Duzlem[32];
    static void DuzlemOku(object liste, string[] mzAd)
    {
        if (liste == null) return; var L = new List<Duzlem>();
        foreach (var q in ((object[])liste).Select(S))
        {
            var n = Dz(q["normal"]); double l = Math.Sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]); int no = (int)D(q["no"]); if (no < 1 || no > 31) throw new Exception("duzlem no 1-31 olmali: " + no); if (DN[no] != null) throw new Exception("duzlem no iki kez verilmis: " + no);
            string ad = (string)Oz(q, "ad") ?? "duzlem" + no; var desen = Mt(q["malzeme"]); var mz = Enumerable.Range(0, mzAd.Length).Where(i => Uyar(mzAd[i], desen)).ToArray(); if (mz.Length == 0) Uyari("duzlem " + no + " (" + ad + ") icin malzeme bulunamadi: " + string.Join(", ", desen));
            var kutu = Oz(q, "kutu"); var d = new Duzlem { no = no, ad = ad, nx = n[0] / l, ny = n[1] / l, nz = n[2] / l, d = D(q["d"]) / l, tol = Sy(q, "tol", 0.3), agirlik = Sy(q, "agirlik", 1), keskin = Oz(q, "keskin") is bool && (bool)Oz(q, "keskin"), kutu = kutu == null ? null : Dz(kutu), mz = mz }; DN[no] = d; L.Add(d);
        }
        DZ = L.OrderBy(q => q.no).ToArray();
    }

    static int DuzlemBul(int m, double nx, double ny, double nz, int a, int b, int c)
    {
        foreach (Duzlem q in DZ)
        {
            if (Array.IndexOf(q.mz, m) < 0 || nx * q.nx + ny * q.ny + nz * q.nz < 0.9995) continue; bool tamam = true;
            foreach (int v in new[] { a, b, c }) { double x = P[v * 3], y = P[v * 3 + 1], z = P[v * 3 + 2]; if (Math.Abs(x * q.nx + y * q.ny + z * q.nz - q.d) > q.tol) tamam = false; if (q.kutu != null && (x < q.kutu[0] || y < q.kutu[1] || z < q.kutu[2] || x > q.kutu[3] || y > q.kutu[4] || z > q.kutu[5])) tamam = false; }
            if (tamam) return q.no;
        }
        return 0;
    }

    /* Duzlemi verilmemis puruzsuz, duz, buyuk yuzeyler (tezgah, dolap kapagi, cam, parlak zemin): sonda bunlarda bulanik ve tirtikli kalir. Yalniz oneridir; kaburgali yuzeyler (doluluk < 0.6) onerilmez */
    static void DuzlemOner(Dictionary<string, object>[] mz, string[] mzAd, int[] gecisM, byte[] dzT, Func<double, double, int> odaBul, string W)
    {
        var pur = new double[mz.Length];
        for (int m = 0; m < mz.Length; m++)
        {
            var q = mz[m]; pur[m] = 9; if ((string)q["tur"] == "isik" || gecisM[m] == 1) continue; pur[m] = Sy(q, "puruz", 9); string pd = (string)Oz(q, "puruzDoku");
            if (!string.IsNullOrEmpty(pd) && File.Exists(W + "\\ham\\doku\\" + pd)) using (var bm = new System.Drawing.Bitmap(W + "\\ham\\doku\\" + pd)) { double s = 0; int k = 0; for (int y = 0; y < 24; y++) for (int x = 0; x < 24; x++) { s += bm.GetPixel(x * bm.Width / 24, y * bm.Height / 24).G / 255.0; k++; } pur[m] = s / k; }
        }
        var gr = new Dictionary<string, double[]>(); // alan, nx ny nz, d*alan, t1 az/en, t2 az/en, malzeme, orta x y z (alan agirlikli)
        for (int t = 0; t < nt; t++)
        {
            int m = M[t]; if (dzT[t] != 0 || pur[m] > 0.45) continue; int a = (int)T[t * 3] * 3, b = (int)T[t * 3 + 1] * 3, c = (int)T[t * 3 + 2] * 3;
            double ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], wx = P[c] - P[a], wy = P[c + 1] - P[a + 1], wz = P[c + 2] - P[a + 2], nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx, l = Math.Sqrt(nx * nx + ny * ny + nz * nz); if (l < 1e-6) continue; nx /= l; ny /= l; nz /= l; if (nz < -0.5) continue;
            double d = nx * P[a] + ny * P[a + 1] + nz * P[a + 2], al = l / 2; string key = m + "|" + Math.Round(nx, 2) + "|" + Math.Round(ny, 2) + "|" + Math.Round(nz, 2) + "|" + Math.Round(d / 0.5); double[] g; if (!gr.TryGetValue(key, out g)) gr[key] = g = new double[] { 0, 0, 0, 0, 0, 1e9, -1e9, 1e9, -1e9, m, 0, 0, 0 };
            g[0] += al; g[1] += nx * al; g[2] += ny * al; g[3] += nz * al; g[4] += d * al; bool yatik = Math.Abs(nz) > 0.7; double hl = yatik ? 1 : Math.Sqrt(nx * nx + ny * ny);
            foreach (int v in new[] { a, b, c }) { double p = yatik ? P[v] : (-ny * P[v] + nx * P[v + 1]) / hl, r = yatik ? P[v + 1] : P[v + 2]; g[5] = Math.Min(g[5], p); g[6] = Math.Max(g[6], p); g[7] = Math.Min(g[7], r); g[8] = Math.Max(g[8], r); g[10] += P[v] * al / 3; g[11] += P[v + 1] * al / 3; g[12] += P[v + 2] * al / 3; }
        }
        var L = gr.Values.Where(g => g[0] >= 4000 && g[0] / Math.Max(1, (g[6] - g[5]) * (g[8] - g[7])) >= 0.6 && Math.Min(g[6] - g[5], g[8] - g[7]) >= 20 && (pur[(int)g[9]] <= 0.3 || g[0] > 3e4 && g[3] > 0.9 * g[0]) && !(g[3] > 0.9 * g[0] && g[12] / g[0] > 160) && odaBul(g[10] / g[0] + g[1] / g[0] * 12, g[11] / g[0] + g[2] / g[0] * 12) != 0).OrderByDescending(g => g[0] * (0.5 - pur[(int)g[9]])).Take(8).ToArray(); if (L.Length == 0) return;
        Console.WriteLine("duzlem onerisi: puruzsuz ve duz, ama duzlemi yok (yalniz bulanik sonda yansimasi gorur). Gerekiyorsa proje.json duzlemler'e ekleyin:"); int no = 1;
        foreach (var g in L) { while (no < 31 && DN[no] != null) no++; int m = (int)g[9]; Func<double, string> Y = v => Math.Round(v, 3).ToString(CultureInfo.InvariantCulture); double nl = Math.Sqrt(g[1] * g[1] + g[2] * g[2] + g[3] * g[3]);
            Console.WriteLine("  {0:F1} m2 puruz {1:F2} orta ({2:F0}, {3:F0}, {4:F0})  {{ \"no\": {5}, \"ad\": \"{6}\", \"normal\": [{7}, {8}, {9}], \"d\": {10}, \"tol\": 0.3, \"malzeme\": [\"{6}\"], \"agirlik\": 1.0{11} }}", g[0] / 1e4, pur[m], g[10] / g[0], g[11] / g[0], g[12] / g[0], no, mzAd[m], Y(g[1] / nl), Y(g[2] / nl), Y(g[3] / nl), Y(g[4] / g[0]), pur[m] < 0.02 ? ", \"keskin\": true" : ""); if (no < 31) no++; }
    }
    // ---------------------------------------------------------------- BVH
    static float[] nk; static int[] nA, nB; static int[] sira; static int dugum;
    static void BvhKur()
    {
        var mrk = new float[nt * 3]; var kt = new float[nt * 6];
        Parallel.For(0, nt, t => { for (int e = 0; e < 3; e++) { float a = P[T[t * 3] * 3 + e], b = P[T[t * 3 + 1] * 3 + e], c = P[T[t * 3 + 2] * 3 + e]; float mn = Math.Min(a, Math.Min(b, c)), mx = Math.Max(a, Math.Max(b, c)); kt[t * 6 + e] = mn; kt[t * 6 + 3 + e] = mx; mrk[t * 3 + e] = (mn + mx) / 2; } });
        sira = Enumerable.Range(0, nt).ToArray(); nk = new float[nt * 2 * 6]; nA = new int[nt * 2]; nB = new int[nt * 2]; dugum = 1; Bol(0, 0, nt, mrk, kt, 0);
    }
    static void Bol(int d, int a, int b, float[] mrk, float[] kt, int der)
    {
        var k = new float[] { 1e9f, 1e9f, 1e9f, -1e9f, -1e9f, -1e9f }; var m = new float[] { 1e9f, 1e9f, 1e9f, -1e9f, -1e9f, -1e9f };
        for (int i = a; i < b; i++) { int t = sira[i]; for (int e = 0; e < 3; e++) { k[e] = Math.Min(k[e], kt[t * 6 + e]); k[e + 3] = Math.Max(k[e + 3], kt[t * 6 + 3 + e]); m[e] = Math.Min(m[e], mrk[t * 3 + e]); m[e + 3] = Math.Max(m[e + 3], mrk[t * 3 + e]); } }
        Array.Copy(k, 0, nk, d * 6, 6); int n = b - a; if (n <= 4) { nA[d] = a; nB[d] = -n; return; }
        const int G = 16; double eniyi = 1e30; int ee = -1, eg = 0;
        for (int e = 0; e < 3; e++)
        {
            float u = m[e + 3] - m[e]; if (u < 1e-5f) continue; var say = new int[G]; var gk = new float[G * 6]; for (int g = 0; g < G; g++) for (int q = 0; q < 6; q++) gk[g * 6 + q] = q < 3 ? 1e9f : -1e9f;
            for (int i = a; i < b; i++) { int t = sira[i]; int g = Math.Min(G - 1, (int)((mrk[t * 3 + e] - m[e]) / u * G)); say[g]++; for (int q = 0; q < 3; q++) { gk[g * 6 + q] = Math.Min(gk[g * 6 + q], kt[t * 6 + q]); gk[g * 6 + 3 + q] = Math.Max(gk[g * 6 + 3 + q], kt[t * 6 + 3 + q]); } }
            var sag = new double[G]; var r = new float[] { 1e9f, 1e9f, 1e9f, -1e9f, -1e9f, -1e9f }; int sn = 0;
            for (int g = G - 1; g > 0; g--) { for (int q = 0; q < 3; q++) { r[q] = Math.Min(r[q], gk[g * 6 + q]); r[q + 3] = Math.Max(r[q + 3], gk[g * 6 + 3 + q]); } sn += say[g]; sag[g] = sn == 0 ? 0 : sn * Al(r); }
            r = new float[] { 1e9f, 1e9f, 1e9f, -1e9f, -1e9f, -1e9f }; sn = 0;
            for (int g = 0; g < G - 1; g++) { for (int q = 0; q < 3; q++) { r[q] = Math.Min(r[q], gk[g * 6 + q]); r[q + 3] = Math.Max(r[q + 3], gk[g * 6 + 3 + q]); } sn += say[g]; double c = (sn == 0 ? 0 : sn * Al(r)) + sag[g + 1]; if (sn > 0 && sn < n && c < eniyi) { eniyi = c; ee = e; eg = g + 1; } }
        }
        int orta;
        if (ee < 0) orta = (a + b) / 2;
        else { float u = m[ee + 3] - m[ee]; int i = a, j = b - 1; while (i <= j) { int g = Math.Min(G - 1, (int)((mrk[sira[i] * 3 + ee] - m[ee]) / u * G)); if (g < eg) i++; else { int z = sira[i]; sira[i] = sira[j]; sira[j] = z; j--; } } orta = i; if (orta == a || orta == b) orta = (a + b) / 2; }
        int s1 = Interlocked.Add(ref dugum, 2) - 2, s2 = s1 + 1; nA[d] = s1; nB[d] = s2;
        if (der < 6) Parallel.Invoke(() => Bol(s1, a, orta, mrk, kt, der + 1), () => Bol(s2, orta, b, mrk, kt, der + 1)); else { Bol(s1, a, orta, mrk, kt, der + 1); Bol(s2, orta, b, mrk, kt, der + 1); }
    }
    static double Al(float[] r) { double x = r[3] - r[0], y = r[4] - r[1], z = r[5] - r[2]; return x * y + y * z + z * x; }
    static int Isin(double ox, double oy, double oz, double dx, double dy, double dz, double tmin, int[] yig, out double tt)
    {
        double ix = 1 / (Math.Abs(dx) < 1e-9 ? 1e-9 : dx), iy = 1 / (Math.Abs(dy) < 1e-9 ? 1e-9 : dy), iz = 1 / (Math.Abs(dz) < 1e-9 ? 1e-9 : dz); double en = 1e9; int bul = -1, s = 0; yig[s++] = 0;
        while (s > 0)
        {
            int d = yig[--s]; int q = d * 6; double a = (nk[q] - ox) * ix, b = (nk[q + 3] - ox) * ix, t0 = Math.Min(a, b), t1 = Math.Max(a, b); a = (nk[q + 1] - oy) * iy; b = (nk[q + 4] - oy) * iy; t0 = Math.Max(t0, Math.Min(a, b)); t1 = Math.Min(t1, Math.Max(a, b)); a = (nk[q + 2] - oz) * iz; b = (nk[q + 5] - oz) * iz; t0 = Math.Max(t0, Math.Min(a, b)); t1 = Math.Min(t1, Math.Max(a, b));
            if (t1 < Math.Max(t0, tmin) || t0 > en) continue;
            if (nB[d] >= 0) { int c = nA[d], e = nB[d]; double u = 0; int c6 = c * 6, e6 = e * 6; u = (nk[c6] + nk[c6 + 3] - nk[e6] - nk[e6 + 3]) * dx + (nk[c6 + 1] + nk[c6 + 4] - nk[e6 + 1] - nk[e6 + 4]) * dy + (nk[c6 + 2] + nk[c6 + 5] - nk[e6 + 2] - nk[e6 + 5]) * dz; if (u < 0) { yig[s++] = e; yig[s++] = c; } else { yig[s++] = c; yig[s++] = e; } continue; }
            for (int i = nA[d], n = i - nB[d]; i < n; i++)
            {
                int t = sira[i]; int v0 = (int)T[t * 3] * 3, v1 = (int)T[t * 3 + 1] * 3, v2 = (int)T[t * 3 + 2] * 3; double e1x = P[v1] - P[v0], e1y = P[v1 + 1] - P[v0 + 1], e1z = P[v1 + 2] - P[v0 + 2], e2x = P[v2] - P[v0], e2y = P[v2 + 1] - P[v0 + 1], e2z = P[v2 + 2] - P[v0 + 2];
                double px = dy * e2z - dz * e2y, py = dz * e2x - dx * e2z, pz = dx * e2y - dy * e2x, det = e1x * px + e1y * py + e1z * pz; if (det < 1e-12) continue; // yalniz on yuz
                double iv = 1 / det, tx = ox - P[v0], ty = oy - P[v0 + 1], tz = oz - P[v0 + 2], u = (tx * px + ty * py + tz * pz) * iv; if (u < 0 || u > 1) continue; double qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x, v = (dx * qx + dy * qy + dz * qz) * iv; if (v < 0 || u + v > 1) continue; double tc = (e2x * qx + e2y * qy + e2z * qz) * iv; if (tc > tmin && tc < en) { en = tc; bul = t; }
            }
        }
        tt = en; return bul;
    }

    // ---------------------------------------------------------------- yansiyan isiklar (CoronaLight duzlemleri): hangi yuzey hangisini, ne kadar gorur
    class Ik { public string ad, liste; public double[] o = new double[3], x = new double[3], y = new double[3], n = new double[3]; public double L, alan; public double[][] kose; public double[] isima; public HashSet<string> haric, dahil; public bool Izin(string nesne) { return !(haric != null && haric.Contains(nesne)) && !(dahil != null && !dahil.Contains(nesne)); } }
    const int GRUP = 7, GRUPTA = 12; // tepe bilgisinde 3 bit: en cok 7 isik grubu; bir grubun butun isiklari her pikselde hesaplanir -> kalabalik grup yavastir
    static byte[] vGorDik; static List<Ik[]> IG = new List<Ik[]>(); static byte[][] opD; static int[] opW, opH; static int[] gecisT;
    static void IsikKur(object[] isiklar, object gruplar)
    {
        var L = new List<List<Ik>>(); var gd = gruplar == null ? new string[0][] : ((object[])gruplar).Select(Mt).ToArray(); var gl = gd.Select(z => new List<Ik>()).ToArray();
        foreach (var q in isiklar.Select(S)) { if (!(bool)q["acik"] || !(bool)q["gorYansima"]) continue; var m = ((object[])q["matris"]).Select(Dz).ToArray(); bool disk = (string)q["sekil"] != "dikdortgen"; double k = disk ? 0.8862 : 0.5, a = D(q["en"]) * k, b = (disk ? D(q["en"]) : D(q["boy"])) * k; var r = new Ik { ad = (string)q["ad"], isima = Dz(q["renkLin"]).Select(v => v * D(q["guc"])).ToArray() };
            for (int e = 0; e < 3; e++) { r.x[e] = m[0][e] * a; r.y[e] = m[1][e] * b; r.n[e] = -m[2][e]; r.o[e] = m[3][e]; } r.L = r.isima[1]; r.alan = 4 * a * b;
            r.kose = new[] { new[] { -1, -1 }, new[] { -1, 1 }, new[] { 1, 1 }, new[] { 1, -1 } }.Select(c => new[] { r.o[0] + r.x[0] * c[0] + r.y[0] * c[1], r.o[1] + r.x[1] * c[0] + r.y[1] * c[1], r.o[2] + r.x[2] * c[0] + r.y[2] * c[1] }).ToArray();
            var adlar = q.ContainsKey("haricAdlar") && q["haricAdlar"] != null ? new HashSet<string>(((object[])q["haricAdlar"]).Select(z => (string)z)) : new HashSet<string>(); if ((string)q["haricTip"] == "haric") r.haric = adlar; if ((string)q["haricTip"] == "dahil") r.dahil = adlar;
            r.liste = r.haric == null && r.dahil == null ? "" : (r.haric != null ? "h" : "d") + string.Join("|", adlar.OrderBy(z => z, StringComparer.Ordinal)); int gi = Array.FindIndex(gd, z => Uyar(r.ad, z)); if (gi >= 0) gl[gi].Add(r); else L.Add(new List<Ik> { r }); }
        L.AddRange(gl.Where(z => z.Count > 0));
        // cok isik: ayni dahil/haric listesindeki en yakin iki grup birlesir; sigmayanlardan en zayifi gercek zamanli yansimadan cikar (pisirilmis isikta ve sondalarda kalir)
        Func<List<Ik>, double[]> orta = z => Enumerable.Range(0, 3).Select(e => z.Average(k => k.o[e])).ToArray(); int once = L.Count;
        while (L.Count > GRUP)
        {
            double en = 1e30; int ia = -1, ib = -1; for (int a = 0; a < L.Count; a++) for (int b = a + 1; b < L.Count; b++) { if (L[a][0].liste != L[b][0].liste || L[a].Count + L[b].Count > GRUPTA) continue; var u = orta(L[a]); var v = orta(L[b]); double d = Math.Pow(u[0] - v[0], 2) + Math.Pow(u[1] - v[1], 2) + Math.Pow(u[2] - v[2], 2); if (d < en) { en = d; ia = a; ib = b; } }
            if (ia >= 0) { L[ia].AddRange(L[ib]); L.RemoveAt(ib); } else { var z = L.OrderBy(k => k.Sum(w => w.L * w.alan)).First(); Uyari("yansimada gosterilmeyecek isik: " + string.Join(", ", z.Select(k => k.ad))); L.Remove(z); }
        }
        if (once > GRUP) Uyari(once + " yansiyan isik grubu 7'ye indirildi; gruplari elle secmek icin proje.json gezinti.isikGrup"); foreach (var z in L) IG.Add(z.ToArray());
        Console.WriteLine("yansiyan isik gruplari: " + (IG.Count == 0 ? "yok" : string.Join("  ", IG.Select((z, i) => (i + 1) + ":" + string.Join("+", z.Select(k => k.ad))))));
    }
    /* a noktasindan b noktasina gecen isik payi: cam 0.88, film ve yaprak kendi opaklik dokusuyla */
    static double Gecis(double x, double y, double z, double bx, double by, double bz, int[] yig)
    {
        double dx = bx - x, dy = by - y, dz = bz - z, l = Math.Sqrt(dx * dx + dy * dy + dz * dz), g = 1, tmin = 0.01; dx /= l; dy /= l; dz /= l;
        for (int ad = 0; ad < 20; ad++)
        {
            double tt; int t = Isin(x, y, z, dx, dy, dz, tmin, yig, out tt); if (t < 0 || tt > l - 0.05) return g; int c = gecisT[M[t]]; if (c == 0) return 0; int m = M[t];
            if (opD[m] != null)
            {
                int a = (int)T[t * 3], b = (int)T[t * 3 + 1], d = (int)T[t * 3 + 2]; double hx = x + dx * tt, hy = y + dy * tt, hz = z + dz * tt; double e1x = P[b * 3] - P[a * 3], e1y = P[b * 3 + 1] - P[a * 3 + 1], e1z = P[b * 3 + 2] - P[a * 3 + 2], e2x = P[d * 3] - P[a * 3], e2y = P[d * 3 + 1] - P[a * 3 + 1], e2z = P[d * 3 + 2] - P[a * 3 + 2], wx = hx - P[a * 3], wy = hy - P[a * 3 + 1], wz = hz - P[a * 3 + 2];
                double d00 = e1x * e1x + e1y * e1y + e1z * e1z, d01 = e1x * e2x + e1y * e2y + e1z * e2z, d11 = e2x * e2x + e2y * e2y + e2z * e2z, d20 = wx * e1x + wy * e1y + wz * e1z, d21 = wx * e2x + wy * e2y + wz * e2z, pd = d00 * d11 - d01 * d01, v = (d11 * d20 - d01 * d21) / pd, w = (d00 * d21 - d01 * d20) / pd;
                double u0 = UV[a * 2] + v * (UV[b * 2] - UV[a * 2]) + w * (UV[d * 2] - UV[a * 2]), v0 = UV[a * 2 + 1] + v * (UV[b * 2 + 1] - UV[a * 2 + 1]) + w * (UV[d * 2 + 1] - UV[a * 2 + 1]); u0 -= Math.Floor(u0); v0 -= Math.Floor(v0);
                int px = Math.Min(opW[m] - 1, (int)(u0 * opW[m])), py = Math.Min(opH[m] - 1, (int)((1 - v0) * opH[m])); g *= 1 - opD[m][py * opW[m] + px] / 255.0;
            }
            else g *= c == 2 ? 0.88 : 0.5;
            if (g < 0.01) return 0; tmin = tt + 0.01;
        }
        return g;
    }
    /* isigin gorunen (ufkun ustundeki) payi; genel = kati aci x isima x pay (isik secimi icin) */
    static double IsikGor(Ik[] G, double x, double y, double z, double nx, double ny, double nz, int say, uint toh, int[] yig, out double genel)
    {
        double top = 0, ust = 0; genel = 0; double r0 = (toh * 0.754877666246693) % 1, r1 = (toh * 0.569840290998053) % 1;
        for (int i = 0; i < say; i++)
        {
            Ik q = G[i % G.Length]; double a = 2 * ((r0 + (i + 1) * 0.754877666246693) % 1) - 1, b = 2 * ((r1 + (i + 1) * 0.569840290998053) % 1) - 1, bx = q.o[0] + q.x[0] * a + q.y[0] * b, by = q.o[1] + q.x[1] * a + q.y[1] * b, bz = q.o[2] + q.x[2] * a + q.y[2] * b, dx = bx - x, dy = by - y, dz = bz - z;
            if (dx * nx + dy * ny + dz * nz <= 0) continue; double u2 = dx * dx + dy * dy + dz * dz, ck = -(dx * q.n[0] + dy * q.n[1] + dz * q.n[2]) / Math.Sqrt(u2); if (ck <= 0) continue; ust++; double g = Gecis(x, y, z, bx, by, bz, yig); top += g; genel += g * ck / u2 * q.alan * q.L;
        }
        genel /= say; return ust == 0 ? 0 : top / ust;
    }
    static int GB = 1024, SS = 4; const int GI = 8; // GB: gorus sayfasinin kenari (isik sayfasinin yarisi), SS: isik sayfasi sayisi, GI x GI katmanli ornek
    /* gorunen isik parcasinin toplamlari: m[0] pay, m[1..2] u ve u kare, m[3..4] v ve v kare, m[5] ornek sayisi. Ufkun altinda kalan ornek gorunur sayilir (LTC onu zaten keser) */
    static void IsikParca(Ik[] G, double x, double y, double z, double nx, double ny, double nz, uint toh, int[] yig, double[] m)
    {
        double r0 = (toh * 0.754877666246693) % 1, r1 = (toh * 0.569840290998053) % 1; int say = GI * GI, ust = 0;
        for (int i = 0; i < say; i++)
        {
            Ik q = G[i % G.Length]; int gi = i / GI, gj = i % GI; double u = (gi + (r0 + (i + 1) * 0.754877666246693) % 1) / GI, v = (gj + (r1 + (i + 1) * 0.569840290998053) % 1) / GI, a = 2 * u - 1, b = 2 * v - 1, bx = q.o[0] + q.x[0] * a + q.y[0] * b, by = q.o[1] + q.x[1] * a + q.y[1] * b, bz = q.o[2] + q.x[2] * a + q.y[2] * b, dx = bx - x, dy = by - y, dz = bz - z, g = 1;
            if ((dx * q.n[0] + dy * q.n[1] + dz * q.n[2]) >= 0) g = 0; else if (dx * nx + dy * ny + dz * nz > 0) { ust++; g = Gecis(x, y, z, bx, by, bz, yig); }
            m[0] += g; m[1] += g * u; m[2] += g * u * u; m[3] += g * v; m[4] += g * v * v;
        }
        m[5] += say; if (ust == 0) for (int e = 0; e < 5; e++) m[e] = 0;
    }
    /* toplamlardan dikdortgen (u0,u1,v0,v1) ve doluluk; bos ise false */
    static bool Dikdortgen(double[] m, bool tek, byte[] r, int ri, out byte dol)
    {
        r[ri] = 0; r[ri + 1] = 255; r[ri + 2] = 0; r[ri + 3] = 255; dol = 0; double pay = m[5] > 0 ? m[0] / m[5] : 0; if (pay < 0.004) return false; if (!tek || pay > 0.985) { dol = (byte)Math.Round(255 * Math.Min(1, pay)); return true; }
        double alan = 1; for (int e = 0; e < 2; e++) { double o = m[1 + 2 * e] / m[0], h = Math.Max(0.02, Math.Sqrt(3 * Math.Max(0, m[2 + 2 * e] / m[0] - o * o))), a = Math.Max(0, o - h), b = Math.Min(1, o + h); r[ri + 2 * e] = (byte)Math.Round(255 * a); r[ri + 2 * e + 1] = (byte)Math.Round(255 * b); alan *= b - a; }
        dol = (byte)Math.Round(255 * Math.Min(1, pay / Math.Max(1e-3, alan))); return true;
    }
    static void GorIsik(string C, ushort[] uv2, byte[] sayfa, List<Dictionary<string, object>> nes, out byte[] tIsik, out byte[] vGor, System.Diagnostics.Stopwatch sw)
    {
        var tI = new byte[nt]; int nv = P.Length / 3; var yigL = new ThreadLocal<int[]>(() => new int[128]); var tN = new int[nt]; for (int o = 0; o < nes.Count; o++) { int a = (int)D(nes[o]["tIlk"]), s = (int)D(nes[o]["tSay"]); for (int t = a; t < a + s; t++) tN[t] = o; }
        var izin = nes.Select(o => IG.Select(g => g[0].Izin((string)o["ad"])).ToArray()).ToArray();
        Parallel.For(0, nt, t =>
        {
            int a = (int)T[t * 3], b = (int)T[t * 3 + 1], c = (int)T[t * 3 + 2]; if (sayfa[a] == 255) return; double ux = P[b * 3] - P[a * 3], uy = P[b * 3 + 1] - P[a * 3 + 1], uz = P[b * 3 + 2] - P[a * 3 + 2], wx = P[c * 3] - P[a * 3], wy = P[c * 3 + 1] - P[a * 3 + 1], wz = P[c * 3 + 2] - P[a * 3 + 2], nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx, l = Math.Sqrt(nx * nx + ny * ny + nz * nz); if (l < 1e-9) return; nx /= l; ny /= l; nz /= l;
            int n = Math.Max(sayfa[a] == 254 ? 2 : 4, Math.Min(64, (int)(l / 2 / 300))); double en = 1e-4; int ei = 0;
            for (int g = 0; g < IG.Count; g++) { if (!izin[tN[t]][g]) continue; double top = 0; for (int i = 0; i < n; i++) { double r = (0.5 + (i + 1) * 0.754877666246693) % 1, s = (0.5 + (i + 1) * 0.569840290998053) % 1; if (r + s > 1) { r = 1 - r; s = 1 - s; } double gn; IsikGor(IG[g], P[a * 3] + ux * r + wx * s + nx * 0.3, P[a * 3 + 1] + uy * r + wy * s + ny * 0.3, P[a * 3 + 2] + uz * r + wz * s + nz * 0.3, nx, ny, nz, 6, (uint)(i * 7 + 1), yigL.Value, out gn); top += gn; } top /= n; if (top > en) { en = top; ei = g + 1; } }
            tI[t] = (byte)ei;
        });
        Console.WriteLine("isik secimi: " + string.Join(" ", Enumerable.Range(0, IG.Count + 1).Select(g => g + "=" + tI.Count(z => z == g))) + "  {0:F1} sn", sw.Elapsed.TotalSeconds);
        var vI = new byte[nv]; for (int t = 0; t < nt; t++) for (int e = 0; e < 3; e++) if (tI[t] > 0) vI[T[t * 3 + e]] = tI[t]; var vG = new byte[nv]; var vR = new byte[nv * 4]; var cikR = new byte[4 * SS * GB * GB];
        Parallel.For(0, nv, v => { vR[v * 4 + 1] = vR[v * 4 + 3] = 255; if (sayfa[v] != 254 || vI[v] == 0) return; double nx = N[v * 3], ny = N[v * 3 + 1], nz = N[v * 3 + 2]; var m = new double[6]; var g = IG[vI[v] - 1]; IsikParca(g, P[v * 3] + nx * 0.3, P[v * 3 + 1] + ny * 0.3, P[v * 3 + 2] + nz * 0.3, nx, ny, nz, (uint)v, yigL.Value, m); byte d; Dikdortgen(m, g.Length == 1, vR, v * 4, out d); vG[v] = d; });
        Console.WriteLine("tepe gorusu {0:F1} sn", sw.Elapsed.TotalSeconds);
        var sayfaT = new List<int>[SS]; for (int s = 0; s < SS; s++) sayfaT[s] = new List<int>(); for (int t = 0; t < nt; t++) if (sayfa[T[t * 3]] < SS) sayfaT[sayfa[T[t * 3]]].Add(t); var cik = new byte[SS * GB * GB];
        for (int s = 0; s < SS; s++)
        {
            var kim = new int[GB * GB]; var ke = new float[GB * GB]; for (int i = 0; i < kim.Length; i++) { kim[i] = -1; ke[i] = -1e9f; } var B1 = new float[GB * GB]; var B2 = new float[GB * GB];
            foreach (int t in sayfaT[s]) // en icteki ucgen kazanir; 1.5 texel disari tasar
            {
                var px = new double[3]; var py = new double[3]; for (int e = 0; e < 3; e++) { px[e] = uv2[T[t * 3 + e] * 2] / 65535.0 * GB - 0.5; py[e] = uv2[T[t * 3 + e] * 2 + 1] / 65535.0 * GB - 0.5; } double al = (px[1] - px[0]) * (py[2] - py[0]) - (px[2] - px[0]) * (py[1] - py[0]); if (Math.Abs(al) < 1e-9) continue;
                var L = new double[3]; for (int e = 0; e < 3; e++) { int e1 = (e + 1) % 3, e2 = (e + 2) % 3; L[e] = Math.Sqrt((px[e2] - px[e1]) * (px[e2] - px[e1]) + (py[e2] - py[e1]) * (py[e2] - py[e1])); }
                int x0 = Math.Max(0, (int)Math.Floor(px.Min() - 1.5)), x1 = Math.Min(GB - 1, (int)Math.Ceiling(px.Max() + 1.5)), y0 = Math.Max(0, (int)Math.Floor(py.Min() - 1.5)), y1 = Math.Min(GB - 1, (int)Math.Ceiling(py.Max() + 1.5));
                for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) { double w1 = ((x - px[0]) * (py[2] - py[0]) - (px[2] - px[0]) * (y - py[0])) / al, w2 = ((px[1] - px[0]) * (y - py[0]) - (x - px[0]) * (py[1] - py[0])) / al, w0 = 1 - w1 - w2, aa = Math.Abs(al); double d = Math.Min(w0 * aa / Math.Max(1e-6, L[0]), Math.Min(w1 * aa / Math.Max(1e-6, L[1]), w2 * aa / Math.Max(1e-6, L[2]))); if (d < -1.5) continue; int i = y * GB + x; if (d > ke[i]) { ke[i] = (float)d; kim[i] = t; double c0 = Math.Max(0, w0), c1 = Math.Max(0, w1), c2 = Math.Max(0, w2), ct = c0 + c1 + c2; B1[i] = (float)(c1 / ct); B2[i] = (float)(c2 / ct); } }
            }
            var poz = new float[GB * GB * 3]; var gy = new float[GB * GB * 6]; var nrm = new float[GB * GB * 3]; var dolu = new bool[GB * GB]; int s0 = s;
            Parallel.For(0, GB, y => { for (int x = 0; x < GB; x++) { int i = y * GB + x, t = kim[i]; if (t < 0) continue; int a = (int)T[t * 3], b = (int)T[t * 3 + 1], c = (int)T[t * 3 + 2]; double w1 = B1[i], w2 = B2[i], w0 = 1 - w1 - w2; var p = new double[3]; var n = new double[3]; for (int e = 0; e < 3; e++) { p[e] = P[a * 3 + e] * w0 + P[b * 3 + e] * w1 + P[c * 3 + e] * w2; n[e] = N[a * 3 + e] * w0 + N[b * 3 + e] * w1 + N[c * 3 + e] * w2; } double l = Math.Sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]); for (int e = 0; e < 3; e++) { n[e] /= l; poz[i * 3 + e] = (float)p[e]; nrm[i * 3 + e] = (float)n[e]; } if (tI[t] == 0) continue; var m = new double[6]; IsikParca(IG[tI[t] - 1], p[0] + n[0] * 0.4, p[1] + n[1] * 0.4, p[2] + n[2] * 0.4, n[0], n[1], n[2], (uint)(x * 1619 + y * 31337), yigL.Value, m); for (int e = 0; e < 6; e++) gy[i * 6 + e] = (float)m[e]; } });
            Parallel.For(0, GB, y => { for (int x = 0; x < GB; x++) { int i = y * GB + x; cikR[(s0 * GB * GB + i) * 4 + 1] = cikR[(s0 * GB * GB + i) * 4 + 3] = 255; if (kim[i] < 0 || tI[kim[i]] == 0) continue; var m = new double[6]; for (int j = -1; j <= 1; j++) for (int k = -1; k <= 1; k++) { int X = x + k, Y = y + j; if (X < 0 || Y < 0 || X >= GB || Y >= GB) continue; int q = Y * GB + X; if (kim[q] < 0 || tI[kim[q]] != tI[kim[i]]) continue; double dx = poz[q * 3] - poz[i * 3], dy = poz[q * 3 + 1] - poz[i * 3 + 1], dz = poz[q * 3 + 2] - poz[i * 3 + 2]; if (dx * dx + dy * dy + dz * dz > 36 || nrm[q * 3] * nrm[i * 3] + nrm[q * 3 + 1] * nrm[i * 3 + 1] + nrm[q * 3 + 2] * nrm[i * 3 + 2] < 0.7) continue; double ag = (j == 0 ? 2 : 1) * (k == 0 ? 2 : 1); for (int e = 0; e < 6; e++) m[e] += gy[q * 6 + e] * ag; } byte d; dolu[i] = Dikdortgen(m, IG[tI[kim[i]] - 1].Length == 1, cikR, (s0 * GB * GB + i) * 4, out d); cik[s0 * GB * GB + i] = d; } });
            for (int y = 2; y < GB - 2; y++) for (int x = 2; x < GB - 2; x++) { int i = y * GB + x; if (dolu[i]) continue; int nn = 0; var tp = new int[4]; for (int j = -2; j <= 2; j++) for (int k = -2; k <= 2; k++) { int q = i + j * GB + k; if (!dolu[q]) continue; nn++; for (int e = 0; e < 4; e++) tp[e] += cikR[(s0 * GB * GB + q) * 4 + e]; } if (nn > 0) for (int e = 0; e < 4; e++) cikR[(s0 * GB * GB + i) * 4 + e] = (byte)(tp[e] / nn); }
            Console.WriteLine("sayfa {0} gorusu {1:F1} sn", s, sw.Elapsed.TotalSeconds);
        }
        tIsik = tI; vGor = vG; File.WriteAllBytes(C + "\\t_isik.u8", tI); File.WriteAllBytes(C + "\\v_gor.u8", vG); File.WriteAllBytes(C + "\\v_gordik.u8", vR); vGorDik = vR; { var ay = new byte[cikR.Length]; int n4 = cikR.Length / 4; for (int e = 0; e < 4; e++) { int o = e * n4; byte on = 0; for (int i = 0; i < n4; i++) { byte q = cikR[i * 4 + e]; ay[o + i] = (byte)(q - on); on = q; } } File.WriteAllBytes(C + "\\gordik.d8", ay); } File.WriteAllBytes(C + "\\gorisik.r8", cik);
    }

    /* proje.json'da sonda verilmemisse: her odanin bos zeminine, birbirinden uzaga (en uzak nokta yontemi). Goz hizasi 135 cm + daha seyrek alcak sondalar 48 cm (masa alti, oturma yuzeyi) */
    static List<object[]> SondaYerlestir(List<Oda> odalar, byte[] h, double x0, double y0, double hh, int nx, int ny, List<double[]> duvar)
    {
        var uz = new float[nx * ny]; for (int i = 0; i < uz.Length; i++) uz[i] = h[i] == 0 ? 1e6f : 0; Action<int, int, float> bak = (i, j, w) => { if (j >= 0 && j < uz.Length && uz[j] + w < uz[i]) uz[i] = uz[j] + w; }; float bir = (float)hh, cap = (float)(hh * 1.4142);
        for (int y = 1; y < ny - 1; y++) for (int x = 1; x < nx - 1; x++) { int i = y * nx + x; bak(i, i - 1, bir); bak(i, i - nx, bir); bak(i, i - nx - 1, cap); bak(i, i - nx + 1, cap); }
        for (int y = ny - 2; y > 0; y--) for (int x = nx - 2; x > 0; x--) { int i = y * nx + x; bak(i, i + 1, bir); bak(i, i + nx, bir); bak(i, i + nx + 1, cap); bak(i, i + nx - 1, cap); }
        Func<double, double, double, double, bool> kapali = (ax, ay, bx, by) => { double ux = bx - ax, uy = by - ay; foreach (var q in duvar) { double wx0 = q[2] * q[4] - q[3] * q[0], wy0 = q[3] * q[4] + q[2] * q[0], vx = -q[3] * (q[1] - q[0]), vy = q[2] * (q[1] - q[0]), p = ux * vy - uy * vx; if (Math.Abs(p) < 1e-9) continue; double a = wx0 - ax, b = wy0 - ay, s = (a * vy - b * vx) / p, r = (a * uy - b * ux) / p; if (s > 0 && s < 1 && r > 0 && r < 1) return true; } return false; };
        for (double ara = 170; ; ara *= 1.2)
        {
            var L = new List<object[]>();
            foreach (var o in odalar)
            {
                var N = new List<double[]>(); foreach (float en in new[] { 45f, 25f, 1f }) { for (int y = 1; y < ny - 1; y += 2) for (int x = 1; x < nx - 1; x += 2) { double px = x0 + (x + .5) * hh, py = y0 + (y + .5) * hh; if (uz[y * nx + x] >= en && o.d.Any(k => px >= k[0] && px <= k[2] && py >= k[1] && py <= k[3])) N.Add(new[] { px, py, uz[y * nx + x] }); } if (N.Count > 0) break; }
                if (N.Count == 0) foreach (var k in o.d) N.Add(new[] { (k[0] + k[2]) / 2, (k[1] + k[3]) / 2, 0 });
                foreach (bool alcak in new[] { false, true }) { double A = alcak ? ara * 1.6 : ara; var yk = N.Select(z => 1e9).ToArray(); int i = 0; for (int k = 1; k < N.Count; k++) if (N[k][2] > N[i][2]) i = k; for (int say = 0; say < 40; say++) { L.Add(new object[] { Math.Round(N[i][0]), Math.Round(N[i][1]), alcak ? 48.0 : Math.Min(135.0, (o.zAlt + o.zUst) / 2), o.no, false }); double[] c = N[i]; Parallel.For(0, N.Count, k => { double d = Math.Sqrt((N[k][0] - c[0]) * (N[k][0] - c[0]) + (N[k][1] - c[1]) * (N[k][1] - c[1])); if (d < yk[k] && d > 60 && kapali(N[k][0], N[k][1], c[0], c[1])) d += 150; if (d < yk[k]) yk[k] = d; }); i = 0; for (int k = 1; k < N.Count; k++) if (yk[k] > yk[i]) i = k; if (yk[i] < A) break; } }
            }
            if (L.Count <= Math.Max(64, odalar.Count * 2)) return L.OrderBy(q => (double)q[2] < 90).ToList();
        }
    }

    static short Sn(double v) { return (short)Math.Round(Math.Max(-1, Math.Min(1, v)) * 32767); }

    static int Main(string[] arg)
    {
        var sw = System.Diagnostics.Stopwatch.StartNew(); Thread.CurrentThread.CurrentCulture = CultureInfo.InvariantCulture; CultureInfo.DefaultThreadCurrentCulture = CultureInfo.InvariantCulture;
        try { System.Diagnostics.Process.GetCurrentProcess().PriorityClass = System.Diagnostics.ProcessPriorityClass.BelowNormal; } catch { }
        if (arg.Length < 4) { Console.WriteLine("hazirla.exe <Kok> <isikKlasoru> <cikis> <engel_haritasi.bin> [gorunurluk=1] [isin=1200000]"); return 2; }
        string W = arg[0], I = arg[1], C = arg[2], HB = arg[3]; bool gor = arg.Length < 5 || arg[4] != "0"; long isin = arg.Length > 5 ? long.Parse(arg[5]) : 1200000; Directory.CreateDirectory(C);
        var js = new JavaScriptSerializer { MaxJsonLength = int.MaxValue, RecursionLimit = 100 };
        P = Oku<float>(I + "\\konum.f32", 4); N = Oku<float>(I + "\\normal.f32", 4); UV = Oku<float>(I + "\\uv.f32", 4); T = Oku<uint>(I + "\\ucgen.u32", 4); M = Oku<ushort>(I + "\\ucgen_malzeme.u16", 2);
        var uv2 = Oku<ushort>(I + "\\uv2.u16", 2); var sayfa = File.ReadAllBytes(I + "\\sayfa.u8"); var tepe = Oku<uint>(I + "\\tepe_isik.rgb9e5", 4); nt = M.Length; int nv = P.Length / 3;
        var isik = S(js.DeserializeObject(File.ReadAllText(I + "\\isik.json"))); var ham = S(js.DeserializeObject(File.ReadAllText(W + "\\ham\\sahne.json")));
        var proje = File.Exists(W + "\\proje.json") ? S(js.DeserializeObject(File.ReadAllText(W + "\\proje.json"))) : new Dictionary<string, object>(); var gez = S(Oz(proje, "gezinti") ?? new Dictionary<string, object>());
        var mz = ((object[])ham["malzemeler"]).Select(S).ToArray(); var mzAd = mz.Select(q => (string)q["ad"]).ToArray(); if (mz.Length > 8192) throw new Exception("malzeme sayisi 8192'yi asti");
        // doseme: kose uv'si malzemenin kendi doku donusumuyle carpilir (Max: uv' = ((uv - kaydirma - 0.5) * doseme) dondurulmus + 0.5). Ayni koseyi farkli donusumlu iki malzeme kullaniyorsa kose cogaltilir
        {
            var dn = new double[mz.Length][]; int farkli = 0; foreach (int mi in Enumerable.Range(0, mz.Length))
            {
                var ds = Oz(mz[mi], "doseme") == null ? null : S(Oz(mz[mi], "doseme")); if (ds == null) continue; double[] ilk = null;
                foreach (string y in new[] { "renkDoku", "normalDoku", "kabartmaDoku", "puruzDoku", "opaklikDoku", "isimaDoku" })
                {
                    if (Oz(mz[mi], y) == null || Oz(ds, y) == null) continue; var d = S(Oz(ds, y)); double[] k;
                    if (Oz(d, "m") != null) k = Dz(Oz(d, "m")); else { double u = Sy(d, "u", 1), v = Sy(d, "v", 1), r = Sy(d, "aci", 0) * Math.PI / 180, co = Math.Cos(r), si = Math.Sin(r), cu = -(Sy(d, "uo", 0) + .5) * u, cv = -(Sy(d, "vo", 0) + .5) * v; k = new[] { u * co, u * si, -v * si, v * co, cu * co - cv * si + .5, cu * si + cv * co + .5 }; }
                    if (ilk == null) ilk = k; else if (Enumerable.Range(0, 4).Any(e => Math.Abs(ilk[e] - k[e]) > 1e-3)) farkli++;
                }
                if (ilk != null && (Math.Abs(ilk[0] - 1) > 1e-6 || Math.Abs(ilk[1]) > 1e-6 || Math.Abs(ilk[2]) > 1e-6 || Math.Abs(ilk[3] - 1) > 1e-6 || Math.Abs(ilk[4]) > 1e-6 || Math.Abs(ilk[5]) > 1e-6)) dn[mi] = ilk;
            }
            var sahip = Enumerable.Repeat(-1, nv).ToArray(); var ekK = new List<int>(); var ekM = new List<int>(); var es = new Dictionary<long, int>();
            for (int i = 0; i < T.Length; i++) { int v = (int)T[i], mi = M[i / 3]; if (sahip[v] < 0) sahip[v] = mi; else if (sahip[v] != mi && !ReferenceEquals(dn[sahip[v]], dn[mi])) { long an = (long)v * 65536 + mi; int y; if (!es.TryGetValue(an, out y)) { y = nv + ekK.Count; ekK.Add(v); ekM.Add(mi); es[an] = y; } T[i] = (uint)y; } }
            if (ekK.Count > 0) { int nvY = nv + ekK.Count; Array.Resize(ref P, nvY * 3); Array.Resize(ref N, nvY * 3); Array.Resize(ref UV, nvY * 2); Array.Resize(ref uv2, nvY * 2); Array.Resize(ref sayfa, nvY); int tk = tepe.Length / nv; if (tk > 0) Array.Resize(ref tepe, nvY * tk); Array.Resize(ref sahip, nvY);
                for (int e = 0; e < ekK.Count; e++) { int h = nv + e, v = ekK[e]; for (int c = 0; c < 3; c++) { P[h * 3 + c] = P[v * 3 + c]; N[h * 3 + c] = N[v * 3 + c]; } for (int c = 0; c < 2; c++) { UV[h * 2 + c] = UV[v * 2 + c]; uv2[h * 2 + c] = uv2[v * 2 + c]; } sayfa[h] = sayfa[v]; for (int c = 0; c < tk; c++) tepe[h * tk + c] = tepe[v * tk + c]; sahip[h] = ekM[e]; } nv = nvY; }
            int say = 0; for (int v = 0; v < nv; v++) { if (sahip[v] < 0 || dn[sahip[v]] == null) continue; var k = dn[sahip[v]]; double x = UV[v * 2], y = UV[v * 2 + 1]; UV[v * 2] = (float)(x * k[0] + y * k[2] + k[4]); UV[v * 2 + 1] = (float)(x * k[1] + y * k[3] + k[5]); say++; }
            Console.WriteLine("doseme: " + dn.Count(q => q != null) + " malzeme, " + say + " kose, cogaltilan kose " + ekK.Count + ", yuvalari farkli doseme isteyen " + farkli);
        }
        var ib = S(isik["bilgi"]); SS = (int)Sy(ib, "sayfaSay", 4); GB = (int)Sy(ib, "sayfaBoy", 2048) / 2; if (SS < 1 || SS > 6) throw new Exception("isik sayfasi sayisi 1-6 olmali: " + SS);
        var hamOda = Oz(proje, "odalar") ?? Oz(ham, "odalar"); if (hamOda == null || ((object[])hamOda).Length == 0) throw new Exception("proje.json icinde odalar yok");
        var odalar = ((object[])hamOda).Select(S).Select((q, i) => new Oda { no = (int)Sy(q, "no", i + 1), ad = (string)Oz(q, "ad") ?? "Oda " + (i + 1), zAlt = Sy(q, "zAlt", 0), zUst = Sy(q, "zUst", 270), d = ((object[])q["dikdortgenler"]).Select(Dz).ToArray(), ev = Oz(q, "ev"), olcumFark = Sy(q, "olcumFark", 0), acik = Oz(q, "acik") == null ? new int[0] : Dz(Oz(q, "acik")).Select(v => (int)v).ToArray() }).ToList();
        if (odalar.Select(o => o.no).Distinct().Count() != odalar.Count) throw new Exception("oda no iki kez verilmis"); if (odalar.Any(o => o.no < 1 || o.no > 9)) Uyari("1-9 disindaki oda numaralarina klavyeden gidilemez");
        Func<double, double, int> odaBul = (x, y) => { foreach (var o in odalar) foreach (var k in o.d) if (x >= k[0] && x <= k[2] && y >= k[1] && y <= k[3]) return o.no; return 0; };
        // odanin pozlamasi verilmemisse o odadaki sunum kameralarinin ortancasi; kamera da yoksa bos kalir, goruntuleyici acilista olcer
        var kamDesen = Mt(Oz(proje, "kameralar") ?? "Sunum_*"); foreach (var o in odalar.Where(q => q.ev == null)) { var ev = ((object[])(Oz(ham, "kameralar") ?? new object[0])).Select(S).Where(k => Oz(k, "ev") != null && (Oz(k, "evVar") == null || (bool)k["evVar"]) && Uyar((string)k["ad"], kamDesen) && odaBul(Dz(k["konum"])[0], Dz(k["konum"])[1]) == o.no).Select(k => D(k["ev"])).OrderBy(v => v).ToArray(); if (ev.Length > 0) { o.ev = ev[ev.Length / 2]; Console.WriteLine("oda " + o.no + " pozlamasi " + ev.Length + " kameradan: " + D(o.ev)); } else Console.WriteLine("oda " + o.no + " pozlamasi yok: goruntuleyici acilista olcecek"); }
        DuzlemOku(Oz(proje, "duzlemler"), mzAd);
        // yuruyus haritasi (yoksa odalarin tamami bos sayilir)
        byte[] hb; double hx0, hy0, hh; int hnx, hny;
        if (File.Exists(HB)) { var b = File.ReadAllBytes(HB); hx0 = BitConverter.ToDouble(b, 0); hy0 = BitConverter.ToDouble(b, 8); hh = BitConverter.ToDouble(b, 16); hnx = BitConverter.ToInt32(b, 24); hny = BitConverter.ToInt32(b, 28); hb = new byte[hnx * hny]; Array.Copy(b, 32, hb, 0, hb.Length); }
        else { Uyari("engel haritasi yok (" + HB + "): odalarin tamami bos sayiliyor"); hh = 8; hx0 = odalar.Min(o => o.d.Min(k => k[0])) - 40; hy0 = odalar.Min(o => o.d.Min(k => k[1])) - 40; hnx = (int)((odalar.Max(o => o.d.Max(k => k[2])) + 40 - hx0) / hh); hny = (int)((odalar.Max(o => o.d.Max(k => k[3])) + 40 - hy0) / hh); hb = new byte[hnx * hny]; for (int i = 0; i < hb.Length; i++) hb[i] = (byte)(odaBul(hx0 + (i % hnx + .5) * hh, hy0 + (i / hnx + .5) * hh) == 0 ? 1 : 0); }
        // opaklik dokulari ve gecis turu: 0 dolu, 1 kesikli (yaprak, tel), 2 saydam (cam, film)
        opD = new byte[mz.Length][]; opW = new int[mz.Length]; opH = new int[mz.Length]; var gecisM = new int[mz.Length]; var filmD = Mt(Oz(gez, "film")); var kesikD = Mt(Oz(gez, "kesik"));
        for (int m = 0; m < mz.Length; m++)
        {
            var q = mz[m]; if ((string)q["tur"] == "isik") continue; string od = (string)Oz(q, "opaklikDoku"), ad = mzAd[m]; double ara = 0;
            if (!string.IsNullOrEmpty(od)) using (var bm = new System.Drawing.Bitmap(W + "\\ham\\doku\\" + od)) { int k = Math.Max(1, Math.Max(bm.Width, bm.Height) / 1024), ow = bm.Width / k, oh = bm.Height / k; var kb = new byte[ow * oh]; var bd = bm.LockBits(new System.Drawing.Rectangle(0, 0, bm.Width, bm.Height), System.Drawing.Imaging.ImageLockMode.ReadOnly, System.Drawing.Imaging.PixelFormat.Format24bppRgb); unsafe { byte* p0 = (byte*)bd.Scan0; for (int y = 0; y < oh; y++) for (int x = 0; x < ow; x++) kb[y * ow + x] = (byte)Math.Round(255 * Math.Pow(p0[y * k * bd.Stride + x * k * 3 + 1] / 255.0, 2.2)); } bm.UnlockBits(bd); opD[m] = kb; opW[m] = ow; opH[m] = oh; ara = kb.Count(v => v > 25 && v < 230) / (double)kb.Length; }
            // opaklik dokusunun cogu ara degerse (buzlu film, folyo) harmanlanir; siyah beyazsa (yaprak, tel) kesilir. proje.json gezinti.film / gezinti.kesik elle belirler
            if (D(Oz(q, "kirilma")) > 0 || Sy(q, "opaklik", 1) < 1 || opD[m] != null && (Uyar(ad, filmD) || ara > 0.25 && !Uyar(ad, kesikD))) gecisM[m] = 2; else if (opD[m] != null) gecisM[m] = 1; if (opD[m] != null) Console.WriteLine("opaklik dokulu malzeme: {0}  ara deger payi {1:F2} -> {2}", ad, ara, gecisM[m] == 1 ? "kesik" : "saydam");
        }
        var uvsuz = new HashSet<string>(((object[])ham["nesneler"]).Select(S).Where(o => Oz(o, "uvVar") is bool && !(bool)o["uvVar"]).Select(o => (string)o["ad"])); // doku koordinati olmayan nesnede opaklik dokusu okunamaz: dolu cizilir
        // ucgen -> duzlem
        var dzT = new byte[nt]; Parallel.For(0, nt, t => { int a = (int)T[t * 3], b = (int)T[t * 3 + 1], c = (int)T[t * 3 + 2]; double ux = P[b * 3] - P[a * 3], uy = P[b * 3 + 1] - P[a * 3 + 1], uz = P[b * 3 + 2] - P[a * 3 + 2], wx = P[c * 3] - P[a * 3], wy = P[c * 3 + 1] - P[a * 3 + 1], wz = P[c * 3 + 2] - P[a * 3 + 2]; double nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx, l = Math.Sqrt(nx * nx + ny * ny + nz * nz); if (l > 1e-9) dzT[t] = (byte)DuzlemBul(M[t], nx / l, ny / l, nz / l, a, b, c); });
        // yansiyan isiklar ve gorunurlukleri (geometri ayniysa eskisi okunur)
        gecisT = gecisM; IsikKur((object[])(Oz(ham, "isiklar") ?? new object[0]), Oz(gez, "isikGrup"));
        byte[] tIsik, vGor; var nesL = ((object[])isik["nesneler"]).Select(S).ToList(); bool bvhVar = false;
        if (gor || !File.Exists(C + "\\gordik.d8")) { BvhKur(); bvhVar = true; Console.WriteLine("bvh {0} dugum  {1:F1} sn", dugum, sw.Elapsed.TotalSeconds); GorIsik(C, uv2, sayfa, nesL, out tIsik, out vGor, sw); } else { tIsik = File.ReadAllBytes(C + "\\t_isik.u8"); vGor = File.ReadAllBytes(C + "\\v_gor.u8"); vGorDik = File.ReadAllBytes(C + "\\v_gordik.u8"); }
        // kumeler
        var kumeler = new Dictionary<string, Kume>(); var kumeT = new int[nt]; var liste = new List<Kume>(); const double H = 150;
        foreach (var o in ((object[])isik["nesneler"]).Select(S))
        {
            int ti = (int)D(o["tIlk"]), ts = (int)D(o["tSay"]); var mn = Dz(o["min"]); var mx = Dz(o["max"]); bool kucuk = mx[0] - mn[0] < 260 && mx[1] - mn[1] < 260 && (ts > 3000 || mx[0] - mn[0] < 160 && mx[1] - mn[1] < 160); string nad = (string)o["ad"]; double cx = (mn[0] + mx[0]) / 2, cy = (mn[1] + mx[1]) / 2;
            for (int t = ti; t < ti + ts; t++)
            {
                int g = gecisM[M[t]]; if (g == 1 && uvsuz.Contains(nad)) g = 0; string k; int oda, hx, hy;
                double x = cx, y = cy; if (!kucuk && g != 2) { x = 0; y = 0; for (int e = 0; e < 3; e++) { x += P[T[t * 3 + e] * 3] / 3; y += P[T[t * 3 + e] * 3 + 1] / 3; } }
                oda = odaBul(x, y); hx = (int)Math.Floor(x / H); hy = (int)Math.Floor(y / H); k = g == 2 ? "S|" + nad + "|" + M[t] : g + "|" + oda + "|" + hx + "|" + hy + (g == 1 || ts > 3000 && kucuk ? "|" + nad : "");
                Kume q; if (!kumeler.TryGetValue(k, out q)) { q = new Kume { gecis = g, oda = oda, hx = hx, hy = hy, ad = g == 0 ? "" : nad, mal = g == 2 ? M[t] : -1 }; kumeler[k] = q; liste.Add(q); }
                q.uc.Add(t); for (int e = 0; e < 3; e++) { int v = (int)T[t * 3 + e]; for (int z = 0; z < 3; z++) { q.mn[z] = Math.Min(q.mn[z], P[v * 3 + z]); q.mx[z] = Math.Max(q.mx[z], P[v * 3 + z]); } }
            }
        }
        liste = liste.OrderBy(q => q.gecis).ThenBy(q => q.oda).ThenBy(q => q.hy).ThenBy(q => q.hx).ToList();
        // zemine oturan boylu dolu cisimlerin (duvar, kolon, dolap) plandaki kenarlari: yansima gecisinde arkalarindaki zemini maskeler
        var hat = new Dictionary<string, List<double[]>>();
        foreach (var o in ((object[])isik["nesneler"]).Select(S))
        {
            var mn = Dz(o["min"]); var mx = Dz(o["max"]); if (mx[2] - mn[2] < 170 || mn[2] > 25) continue; int ti = (int)D(o["tIlk"]), ts = (int)D(o["tSay"]);
            for (int t = ti; t < ti + ts; t++)
            {
                if (gecisM[M[t]] != 0) continue; var k = new double[3][]; for (int e = 0; e < 3; e++) { int v = (int)T[t * 3 + e]; k[e] = new double[] { P[v * 3], P[v * 3 + 1], P[v * 3 + 2] }; } if (Math.Min(k[0][2], Math.Min(k[1][2], k[2][2])) >= 100 || Math.Max(k[0][2], Math.Max(k[1][2], k[2][2])) <= 100) continue;
                double[] u = { k[1][0] - k[0][0], k[1][1] - k[0][1], k[1][2] - k[0][2] }, w = { k[2][0] - k[0][0], k[2][1] - k[0][1], k[2][2] - k[0][2] }; double nx = u[1] * w[2] - u[2] * w[1], ny = u[2] * w[0] - u[0] * w[2], nz = u[0] * w[1] - u[1] * w[0], l = Math.Sqrt(nx * nx + ny * ny); if (l < 1e-6 || Math.Abs(nz) > 0.02 * l) continue; nx /= l; ny /= l; if (nx < -1e-6 || Math.Abs(nx) <= 1e-6 && ny < 0) { nx = -nx; ny = -ny; }
                double d = nx * k[0][0] + ny * k[0][1]; double s0 = 1e9, s1 = -1e9; for (int e = 0; e < 3; e++) { var q = k[e]; var r = k[(e + 1) % 3]; if ((q[2] - 100) * (r[2] - 100) > 0 || q[2] == r[2]) continue; double f = (100 - q[2]) / (r[2] - q[2]), s = -ny * (q[0] + f * (r[0] - q[0])) + nx * (q[1] + f * (r[1] - q[1])); s0 = Math.Min(s0, s); s1 = Math.Max(s1, s); } if (s1 - s0 < 0.05) continue; /* z = 100 cm kesiti */ string key = Math.Round(Math.Atan2(ny, nx) * 57.2958) + "|" + Math.Round(d); List<double[]> L; if (!hat.TryGetValue(key, out L)) hat[key] = L = new List<double[]>(); L.Add(new[] { s0, s1, nx, ny, d });
            }
        }
        var duvar = new List<double[]>();
        foreach (var L in hat.Values) { double[] c = null; foreach (var q in L.OrderBy(z => z[0])) { if (c != null && q[0] < c[1] + 1) { c[1] = Math.Max(c[1], q[1]); continue; } if (c != null && c[1] - c[0] > 12) duvar.Add(c); c = (double[])q.Clone(); } if (c != null && c[1] - c[0] > 12) duvar.Add(c); }
        Console.WriteLine("duvar cizgisi: " + duvar.Count + "  toplam " + Math.Round(duvar.Sum(q => q[1] - q[0]) / 100) + " m");
        // tepe yeniden numaralama: (eski tepe, duzlem) -> yeni
        var yeni = new Dictionary<long, int>(nv * 2); var esk = new List<int>(nv * 2); var dzV = new List<byte>(nv * 2); var U = new uint[nt * 3]; int yaz = 0;
        for (int c = 0; c < liste.Count; c++)
        {
            var q = liste[c]; q.ilk = yaz;
            foreach (int t in q.uc) { kumeT[t] = c; for (int e = 0; e < 3; e++) { int v = (int)T[t * 3 + e]; long key = ((long)v << 8) | (uint)(dzT[t] | tIsik[t] << 5); int y; if (!yeni.TryGetValue(key, out y)) { y = esk.Count; yeni[key] = y; esk.Add(v); dzV.Add((byte)(dzT[t] | tIsik[t] << 5)); } U[yaz++] = (uint)y; } }
            q.say = yaz - q.ilk;
        }
        int n = esk.Count; var oP = new float[n * 3]; var oN = new short[n * 2]; var oU = new float[n * 2]; var oI = new ushort[n * 2]; var oE = new byte[n * 4]; var oR = new byte[n * 4]; var oT = new uint[n]; var mV = new ushort[nv]; for (int t = 0; t < nt; t++) for (int e = 0; e < 3; e++) mV[T[t * 3 + e]] = M[t];
        Parallel.For(0, n, i =>
        {
            int v = esk[i]; oP[i * 3] = P[v * 3] / 100; oP[i * 3 + 1] = P[v * 3 + 2] / 100; oP[i * 3 + 2] = -P[v * 3 + 1] / 100;
            double x = N[v * 3], y = N[v * 3 + 2], z = -N[v * 3 + 1], l = Math.Abs(x) + Math.Abs(y) + Math.Abs(z); x /= l; y /= l; z /= l; if (z < 0) { double a = (1 - Math.Abs(y)) * (x >= 0 ? 1 : -1), b = (1 - Math.Abs(x)) * (y >= 0 ? 1 : -1); x = a; y = b; } oN[i * 2] = Sn(x); oN[i * 2 + 1] = Sn(y);
            oU[i * 2] = UV[v * 2]; oU[i * 2 + 1] = UV[v * 2 + 1]; oI[i * 2] = uv2[v * 2]; oI[i * 2 + 1] = uv2[v * 2 + 1]; oE[i * 4] = (byte)((sayfa[v] == 254 ? 6 : sayfa[v] == 255 ? 7 : sayfa[v]) | mV[v] >> 8 << 3); /* alt 3 bit: isik sayfasi (6 tepe isigi, 7 isiksiz), ust 5 bit: malzeme numarasinin ust kismi */ oE[i * 4 + 1] = (byte)mV[v]; oE[i * 4 + 2] = dzV[i]; oE[i * 4 + 3] = vGor[v]; for (int e = 0; e < 4; e++) oR[i * 4 + e] = vGorDik[v * 4 + e]; oT[i] = sayfa[v] == 254 ? tepe[v] : 0;
        });
        var dU = new uint[U.Length]; uint on = 0; for (int i = 0; i < U.Length; i++) { int f = (int)(U[i] - on); dU[i] = (uint)((f << 1) ^ (f >> 31)); on = U[i]; }
        Yaz(C + "\\g_konum.f32", oP, 4); Yaz(C + "\\g_normal.i16", oN, 2); Yaz(C + "\\g_uv.f32", oU, 4); Yaz(C + "\\g_isikuv.u16", oI, 2); File.WriteAllBytes(C + "\\g_ek.u8", oE); File.WriteAllBytes(C + "\\g_gordik.u8", oR); Yaz(C + "\\g_tepe.u32", oT, 4); Yaz(C + "\\g_ucgen.d32", dU, 4);
        Console.WriteLine("tepe {0} -> {1}, ucgen {2}, kume {3} (dolu {4}, kesikli {5}, saydam {6})  {7:F1} sn", nv, n, nt, liste.Count, liste.Count(q => q.gecis == 0), liste.Count(q => q.gecis == 1), liste.Count(q => q.gecis == 2), sw.Elapsed.TotalSeconds);
        var dzAlan = new int[32]; foreach (byte b in dzT) dzAlan[b]++; Console.WriteLine("duzlem ucgenleri: " + string.Join(" ", DZ.Select(q => q.no + ":" + q.ad + "=" + dzAlan[q.no])));
        DuzlemOner(mz, mzAd, gecisM, dzT, odaBul, W);

        // gorunurluk: 50 cm'lik kamera hucreleri; [hucre][0] dogrudan, [hucre][p] p duzleminin yansimasinda
        string gorDosya = C + "\\gorunur.bin"; var gb = new Dictionary<string, object>();
        if (gor)
        {
            if (!bvhVar) BvhKur();
            const double KH = 50; int gx = (int)Math.Ceiling(hnx * hh / KH), gy = (int)Math.Ceiling(hny * hh / KH); int kb = (liste.Count + 7) / 8, pn = DZ.Length == 0 ? 1 : DZ.Max(q => q.no) + 1; var bit = new byte[gx * gy * pn * kb]; var gecerli = new byte[gx * gy]; long topl = 0;
            var bos = new List<int>[gx * gy]; for (int j = 0; j < hny; j++) for (int i = 0; i < hnx; i++) if (hb[j * hnx + i] == 0) { double x = hx0 + (i + .5) * hh, y = hy0 + (j + .5) * hh; if (odaBul(x, y) == 0) continue; int c = Math.Min(gy - 1, (int)((y - hy0) / KH)) * gx + Math.Min(gx - 1, (int)((x - hx0) / KH)); if (bos[c] == null) bos[c] = new List<int>(); bos[c].Add(j * hnx + i); }
            var isler = Enumerable.Range(0, gx * gy).Where(c => bos[c] != null && bos[c].Count >= 3).ToArray();
            Parallel.ForEach(isler, c =>
            {
                gecerli[c] = 1; var rnd = new Random(1000 + c); var yig = new int[128]; int tabanB = c * pn * kb; var yerel = new int[pn * liste.Count]; long is1 = 0;
                for (long r = 0; r < isin; r++)
                {
                    int h = bos[c][rnd.Next(bos[c].Count)]; double x = hx0 + (h % hnx + rnd.NextDouble()) * hh, y = hy0 + (h / hnx + rnd.NextDouble()) * hh, z = 100 + rnd.NextDouble() * 105, cz = 2 * rnd.NextDouble() - 1, f = 2 * Math.PI * rnd.NextDouble(), sz = Math.Sqrt(1 - cz * cz), dx = sz * Math.Cos(f), dy = sz * Math.Sin(f), dz = cz;
                    int p = 0; double tmin = 1e-3; double yx = 0, yy = 0, yz = 0, ydx = 0, ydy = 0, ydz = 0; int yp = 0; // yansiyan isin bir kez
                    for (int tur = 0; tur < 2; tur++)
                    {
                        if (tur == 1) { if (yp == 0) break; x = yx; y = yy; z = yz; dx = ydx; dy = ydy; dz = ydz; p = yp; tmin = 1e-3; }
                        for (int ad = 0; ad < 24; ad++)
                        {
                            double tt; int t = Isin(x, y, z, dx, dy, dz, tmin, yig, out tt); is1++; if (t < 0) break; yerel[p * liste.Count + kumeT[t]]++; int g = liste[kumeT[t]].gecis;
                            if (p == 0 && dzT[t] > 0 && (yp == 0 || rnd.Next(2) == 0)) { var q = DN[dzT[t]]; double dn = dx * q.nx + dy * q.ny + dz * q.nz; yx = x + dx * tt; yy = y + dy * tt; yz = z + dz * tt; ydx = dx - 2 * dn * q.nx; ydy = dy - 2 * dn * q.ny; ydz = dz - 2 * dn * q.nz; yp = q.no; }
                            if (g == 0) break; tmin = tt + 1e-3;
                        }
                    }
                }
                for (int p = 0; p < pn; p++) for (int k = 0; k < liste.Count; k++) if (yerel[p * liste.Count + k] > 0) bit[tabanB + p * kb + (k >> 3)] |= (byte)(1 << (k & 7)); Interlocked.Add(ref topl, is1);
            });
            using (var fs = new BinaryWriter(File.Create(gorDosya))) { fs.Write(gecerli); fs.Write(bit); }
            if (isler.Length == 0) throw new Exception("odalarin icinde bos zemin yok: engel haritasi ile oda dikdortgenleri ortusmuyor"); var ort = isler.Average(c => { int s = 0; for (int k = 0; k < liste.Count; k++) if ((bit[c * pn * kb + (k >> 3)] >> (k & 7) & 1) != 0) s += liste[k].say / 3; return (double)s; });
            Console.WriteLine("gorunurluk: {0} hucre, {1:F0} M isin, ortalama gorunen ucgen {2:F0} / {3}  {4:F1} sn", isler.Length, topl / 1e6, ort, nt, sw.Elapsed.TotalSeconds);
            File.WriteAllText(C + "\\gorunur.json", js.Serialize(new { x0 = hx0, y0 = hy0, h = KH, nx = gx, ny = gy, duzlem = pn, bayt = kb, kume = liste.Count }));
        }
        var gbilgi = File.Exists(C + "\\gorunur.json") ? js.DeserializeObject(File.ReadAllText(C + "\\gorunur.json")) : null;
        // sahne.json
        Func<object, string> doku = o => { string s = (string)o; return string.IsNullOrEmpty(s) ? null : s; }; Func<double, double> Y = v => Math.Round(v, 5);
        var sj = new Dictionary<string, object>();
        sj["malzemeler"] = mz.Select(q => { var r = new Dictionary<string, object>(); r["ad"] = q["ad"]; r["tur"] = q["tur"]; foreach (string k in new[] { "renkLin", "metal", "ior", "puruz", "kabartmaMiktar", "opaklik", "kirilma", "ince", "gecirgenlik", "gecirgenlikRenkLin", "isima", "isimaRenkLin" }) if (q.ContainsKey(k) && q[k] != null) r[k] = q[k] is object[] ? (object)Dz(q[k]).Select(Y).ToArray() : q[k]; foreach (string k in new[] { "renkDoku", "puruzDoku", "normalDoku", "kabartmaDoku", "opaklikDoku", "isimaDoku" }) if (q.ContainsKey(k) && doku(q[k]) != null) r[k] = Guvenli((string)q[k]); return r; }).ToArray();
        sj["kumeler"] = liste.Select(q => (object)new object[] { q.gecis, q.oda, q.ilk, q.say, Y(q.mn[0] / 100), Y(q.mn[2] / 100), Y(-q.mx[1] / 100), Y(q.mx[0] / 100), Y(q.mx[2] / 100), Y(-q.mn[1] / 100), q.mal, q.ad }).ToArray();
        sj["duzlemler"] = DZ.Select(q => (object)new object[] { q.no, q.ad, q.nx, q.nz, -q.ny, Y(q.d / 100), q.agirlik, q.keskin ? 1 : 0 }).ToArray();
        // dahil/haric listeli isiklar hangi duzlemin yansimasinda ve hangi odanin sondalarinda gorunmez. Duzlem: yuzey alaninin cogunlugu listeye uyuyor mu. Oda: listedeki nesnelerin alaninin en az %30'u o odadaysa oda listenin odasi sayilir
        var alanM = new double[mz.Length]; var dzOy = new Dictionary<string, double>(); var isikH = ((object[])(Oz(ham, "isiklar") ?? new object[0])).Select(S).Where(q => (bool)q["acik"]).ToArray(); var listeli = isikH.Where(q => (string)Oz(q, "haricTip") == "haric" || (string)Oz(q, "haricTip") == "dahil").Select(q => new { ad = (string)q["ad"], k = new HashSet<string>(((object[])(Oz(q, "haricAdlar") ?? new object[0])).Select(z => (string)z)), dahil = (string)q["haricTip"] == "dahil" }).ToArray();
        foreach (var o in nesL) { int ti = (int)D(o["tIlk"]), ts = (int)D(o["tSay"]); var mn = Dz(o["min"]); var mx = Dz(o["max"]); string nad = (string)o["ad"]; int od = odaBul((mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2); var dzA = new double[32]; double top = 0; for (int t = ti; t < ti + ts; t++) { int a = (int)T[t * 3] * 3, b = (int)T[t * 3 + 1] * 3, c = (int)T[t * 3 + 2] * 3; double ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], wx = P[c] - P[a], wy = P[c + 1] - P[a + 1], wz = P[c + 2] - P[a + 2], x = uy * wz - uz * wy, y = uz * wx - ux * wz, z = ux * wy - uy * wx, al = Math.Sqrt(x * x + y * y + z * z) / 2; alanM[M[t]] += al; dzA[dzT[t]] += al; top += al; }
            foreach (var l in listeli) { double isaret = l.k.Contains(nad) == l.dahil ? 1 : -1; Action<string, double> oy = (k, v) => { double e; dzOy.TryGetValue(k, out e); dzOy[k] = e + v * isaret; }; for (int p = 1; p < 32; p++) if (dzA[p] > 0) oy(l.ad + "|d" + p, dzA[p]); if (od > 0 && l.k.Contains(nad)) { double e; string k = l.ad + "|o" + od; dzOy.TryGetValue(k, out e); dzOy[k] = e + top; } } }
        foreach (var l in listeli) { double top = odalar.Sum(o => { double e; dzOy.TryGetValue(l.ad + "|o" + o.no, out e); return e; }); foreach (var o in odalar) { string k = l.ad + "|o" + o.no; double e; dzOy.TryGetValue(k, out e); dzOy[k] = (top > 0 && e >= 0.3 * top) == l.dahil ? 1 : -1; } }
        Func<string, string, int[]> gizli = (ad, tur) => dzOy.Where(q => q.Value < 0 && q.Key.StartsWith(ad + "|" + tur)).Select(q => int.Parse(q.Key.Substring(ad.Length + 2))).OrderBy(v => v).ToArray();
        foreach (var l in listeli) Console.WriteLine("listeli isik " + l.ad + ": gorunmedigi duzlemler [" + string.Join(",", gizli(l.ad, "d")) + "] odalar [" + string.Join(",", gizli(l.ad, "o")) + "]");
        sj["isiklar"] = isikH.Select(q => { var m = ((object[])q["matris"]).Select(Dz).ToArray(); var r = new Dictionary<string, object>(); r["ad"] = q["ad"]; r["disk"] = (string)q["sekil"] != "dikdortgen"; r["en"] = D(q["en"]) / 100; r["boy"] = D(q["boy"]) / 100; r["isima"] = Dz(q["renkLin"]).Select(v => Y(v * D(q["guc"]))).ToArray(); r["yansir"] = q["gorYansima"]; r["gizliDuzlem"] = gizli((string)q["ad"], "d"); r["gizliOda"] = gizli((string)q["ad"], "o"); r["m"] = m.Select((v, i) => new double[] { Y(v[0] / (i == 3 ? 100 : 1)), Y(v[2] / (i == 3 ? 100 : 1)), Y(-v[1] / (i == 3 ? 100 : 1)) }).ToArray(); return r; }).ToArray();
        sj["odalar"] = odalar.Select(o => new { ad = o.ad, no = o.no, zAlt = o.zAlt / 100, zUst = o.zUst / 100, ev = o.ev, olcumFark = o.olcumFark, acik = o.acik, d = o.d.Select(k => new[] { k[0] / 100, -k[3] / 100, k[2] / 100, -k[1] / 100 }).ToArray() }).ToArray();
        // sondalar: proje.json ya da kendiliginden [x, y, z (Max cm), oda, yeri sabit]
        var sn = Oz(proje, "sondalar") as object[]; var sonda = sn != null && sn.Length > 0 ? sn.Select(S).Select(q => { var k = Dz(q["konum"]); return new object[] { k[0], k[1], k[2], Oz(q, "oda") == null ? odaBul(k[0], k[1]) : (int)D(q["oda"]), Oz(q, "sabit") is bool && (bool)q["sabit"] }; }).ToList() : SondaYerlestir(odalar, hb, hx0, hy0, hh, hnx, hny, duvar);
        if (sonda.Count > 128) throw new Exception("sonda sayisi 128'i asti: " + sonda.Count); Console.WriteLine("sonda: " + sonda.Count + (sn != null && sn.Length > 0 ? " (proje.json)" : " (kendiliginden) " + string.Join(" ", sonda.Select(q => q[0] + "," + q[1] + "," + q[2] + ":" + q[3])))); foreach (var o in odalar) if (!sonda.Any(q => (int)q[3] == o.no)) Uyari("oda " + o.no + " icin sonda yok, en yakin sondalar kullanilir");
        // dokularin ekran kartindaki katmani: 4096 / 2048 / 1024. Oneri proje.json gezinti.doku { "ad deseni": { "katman": 4096, "boy": [en, boy] } }; yoksa kaynagin boyuna gore, en cok 3 tane 4096 ve 24 tane 2048 (yuzey alani buyuk olan once)
        var dokuA = new Dictionary<string, double>(); var ekD = new HashSet<string>(); for (int m = 0; m < mz.Length; m++) { foreach (string k in new[] { "renkDoku", "isimaDoku" }) { string a = (string)Oz(mz[m], k); if (string.IsNullOrEmpty(a) || k == "renkDoku" && (string)mz[m]["tur"] == "isik") continue; double e; dokuA.TryGetValue(a, out e); dokuA[a] = e + alanM[m]; } foreach (string k in new[] { "puruzDoku", "normalDoku", "kabartmaDoku", "opaklikDoku" }) { string a = (string)Oz(mz[m], k); if (!string.IsNullOrEmpty(a) && (string)mz[m]["tur"] != "isik") ekD.Add(a); } }
        var hepD = dokuA.Keys.Concat(ekD).Distinct().OrderBy(z => z, StringComparer.Ordinal).ToArray(); foreach (var z in hepD.GroupBy(z => Path.GetFileNameWithoutExtension(Guvenli(z)).ToLowerInvariant())) if (z.Count() > 1) throw new Exception("adlari cakisan dokular (uzantiyi ve ozel harfleri saymadan): " + string.Join(", ", z));
        var boyut = new Dictionary<string, int[]>(); foreach (string a in hepD) try { using (var fs = File.OpenRead(W + "\\ham\\doku\\" + a)) using (var im = System.Drawing.Image.FromStream(fs, false, false)) boyut[a] = new[] { im.Width, im.Height }; } catch (Exception e) { throw new Exception("doku okunamadi (yalniz jpg ve png): " + a + "  " + e.Message); }
        var dokuJ = Oz(gez, "doku") == null ? new Dictionary<string, object>() : S(Oz(gez, "doku")); Func<string, Dictionary<string, object>> oneri = a => dokuJ.Where(q => Uyar(Path.GetFileNameWithoutExtension(a), new[] { q.Key })).Select(q => S(q.Value)).FirstOrDefault(); var katman = new Dictionary<string, int>(); int n4 = 0, n2 = 0;
        foreach (string a in dokuA.OrderByDescending(q => q.Value).Select(q => q.Key)) { double el = Sy(oneri(a), "katman", 0); int b = boyut[a].Max(), k = el > 0 ? (int)el : b >= 3000 && n4 < 3 ? 4096 : b >= 1400 && n2 < 24 ? 2048 : 1024; if (k == 4096) n4++; if (k == 2048) n2++; katman[Guvenli(a)] = k; }
        var satir = new List<string>(); foreach (string a in hepD) { int hedef = Math.Max(katman.ContainsKey(Guvenli(a)) ? katman[Guvenli(a)] : 0, ekD.Contains(a) ? 2048 : 0), w = boyut[a][0], h = boyut[a][1]; var o = oneri(a); object el = Oz(o, "boy"); if (el is object[]) { w = (int)Dz(el)[0]; h = (int)Dz(el)[1]; } else if (el == null && Math.Max(w, h) > hedef) { double k = hedef / (double)Math.Max(w, h); w = Math.Max(1, (int)Math.Round(w * k)); h = Math.Max(1, (int)Math.Round(h * k)); } satir.Add(a + "|" + Guvenli(a) + "|" + w + "x" + h + "|" + (w == boyut[a][0] && h == boyut[a][1] ? 0 : 1) + "|" + (katman.ContainsKey(Guvenli(a)) || mz.Any(q => (string)Oz(q, "opaklikDoku") == a || (string)Oz(q, "kabartmaDoku") == a) ? 1 : 0)); }
        File.WriteAllLines(C + "\\doku_boy.txt", satir, new UTF8Encoding(false)); Console.WriteLine("doku: {0} dosya; renk katmanlari 4096:{1} 2048:{2} 1024:{3}; ekran kartinda yaklasik {4:F0} MB", hepD.Length, n4, n2, katman.Values.Count(v => v == 1024), (n4 * 64 + n2 * 16 + katman.Values.Count(v => v == 1024) * 4) * 4 / 3.0 + ekD.Count * 4 * 4 / 3.0 * 1.6);
        // goruntuleyici ayarlari
        var evs = odalar.Where(o => o.ev != null).Select(o => D(o.ev)).OrderBy(v => v).ToArray(); double evO = evs.Length > 0 ? evs[evs.Length / 2] : 1; double dgn = Math.Sqrt(Math.Pow(P.Where((v, i) => i % 3 == 0).Max() - P.Where((v, i) => i % 3 == 0).Min(), 2) + Math.Pow(P.Where((v, i) => i % 3 == 1).Max() - P.Where((v, i) => i % 3 == 1).Min(), 2)) / 100;
        var pz = Oz(gez, "pozlama") == null ? null : S(Oz(gez, "pozlama")); bool evTam = evs.Length == odalar.Count; var gok = Oz(gez, "gok") == null ? new[] { 0.86, 0.91, 0.965 }.Select(v => v * Math.Pow(2, 1 - evO)).ToArray() : Dz(Oz(gez, "gok"));
        sj["ayar"] = new { sondalar = sonda, doku = katman, gok = gok, uzak = Math.Max(60, Math.Ceiling(dgn * 1.1)), pozlama = new { a = Sy(pz, "a", -1.146), b = Sy(pz, "b", -0.929), en = Sy(pz, "en", evTam ? evs.Last() + 1.5 : 8), az = Sy(pz, "az", evTam ? evs.First() - 1.5 : -8) } };
        sj["duvar"] = duvar.Select(q => new[] { Y((q[2] * q[4] - q[3] * q[0]) / 100), Y(-(q[3] * q[4] + q[2] * q[0]) / 100), Y((q[2] * q[4] - q[3] * q[1]) / 100), Y(-(q[3] * q[4] + q[2] * q[1]) / 100) }).ToArray(); sj["yansiyan"] = IG.Select(g => g.Select(q => new { k = q.kose.Select(c => new[] { Y(c[0] / 100), Y(c[2] / 100), Y(-c[1] / 100) }).ToArray(), isima = q.isima.Select(Y).ToArray() }).ToArray()).ToArray(); sj["gorunur"] = gbilgi; sj["tepeSay"] = n; sj["ucgenSay"] = nt; sj["isikSayfa"] = GB * 2; sj["isikSayfaSay"] = SS; sj["isikMip"] = (int)Sy(ib, "mip", 3);
        File.WriteAllText(C + "\\sahne.json", js.Serialize(sj), new UTF8Encoding(false)); File.Copy(I + "\\yon.rgb8", C + "\\yon.rgb8", true);
        Console.WriteLine("bitti {0:F1} sn", sw.Elapsed.TotalSeconds); return 0;
    }
}
