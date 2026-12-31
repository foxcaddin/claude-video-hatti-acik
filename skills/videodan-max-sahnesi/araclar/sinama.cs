// Only for sinama.ps1: a tiny ray caster that draws a room of known size, so that every measuring tool can be checked against the truth.
using System; using System.Collections.Generic; using System.Threading.Tasks;
namespace Sahne3D {
public class SinamaOda {
  class Kutu { public double[] A, B; public int[] Renk; public double Karo; }   // axis-aligned box; Karo > 0: checker of that size on its top
  List<Kutu> K = new List<Kutu>();
  public void Ekle(string ad, double x1, double x2, double y1, double y2, double z1, double z2, int r, int g, int b, double karo) { K.Add(new Kutu { A = new[] { x1, y1, z1 }, B = new[] { x2, y2, z2 }, Renk = new[] { r, g, b }, Karo = karo }); }
  // distance to the nearest box, its number, axis of the hit face
  double Vur(double[] o, double[] d, out int kim, out int yuz) {
    double en = 1e9; kim = -1; yuz = 0;
    for (int i = 0; i < K.Count; i++) {
      double t0 = 1e-6, t1 = en; int e = -1; bool ok = true;
      for (int c = 0; c < 3 && ok; c++) {
        double a = K[i].A[c], b = K[i].B[c];
        if (Math.Abs(d[c]) < 1e-12) { if (o[c] < a || o[c] > b) ok = false; continue; }
        double p = (a - o[c]) / d[c], q = (b - o[c]) / d[c]; if (p > q) { double z = p; p = q; q = z; }
        if (p > t0) { t0 = p; e = c; } if (q < t1) t1 = q; if (t0 > t1) ok = false; }
      if (ok && e >= 0 && t0 < en) { en = t0; kim = i; yuz = e; } }
    return en; }
  public void Ciz(Kam k, int W, int H, string yol) {
    var r = new Resim(W, H); double[] o = { k.X, k.Y, k.Z };
    Parallel.For(0, H, j => { for (int i = 0; i < W; i++) { var s = new double[3];
      for (int a = 0; a < 4; a++) { double[] d = k.Isin(i + 0.25 + 0.5 * (a % 2), j + 0.25 + 0.5 * (a / 2)); int kim, yuz; double t = Vur(o, d, out kim, out yuz); if (kim < 0) { for (int c = 0; c < 3; c++) s[c] += 20; continue; }
        var q = K[kim]; double g = yuz == 0 ? 0.80 : yuz == 1 ? 0.92 : (d[2] < 0 ? 1.0 : 0.70), x = o[0] + t * d[0], y = o[1] + t * d[1]; if (q.Karo > 0 && yuz == 2 && (((int)Math.Floor(x / q.Karo) + (int)Math.Floor(y / q.Karo)) & 1) != 0) g *= 0.75; for (int c = 0; c < 3; c++) s[c] += q.Renk[c] * g; }
      int m = (j * W + i) * 3; for (int c = 0; c < 3; c++) r.P[m + 2 - c] = (byte)Math.Max(0, Math.Min(255, s[c] / 4)); } });
    r.Yaz(yol); }
  // is the point the first thing on its ray (2 cm tolerance)?
  public bool Gorunur(Kam k, double x, double y, double z) { double[] o = { k.X, k.Y, k.Z }, d = { x - k.X, y - k.Y, z - k.Z }; double L = Math.Sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]); for (int c = 0; c < 3; c++) d[c] /= L; int kim, yuz; return Vur(o, d, out kim, out yuz) > L - 2; }
  public static void Karart(string yol, double kat, string cikis) { var r = new Resim(yol); for (int i = 0; i < r.P.Length; i++) r.P[i] = (byte)(255 * Math.Pow(kat * Math.Pow(r.P[i] / 255.0, 2.2), 1 / 2.2) + 0.5); r.Yaz(cikis); }
  public static void Salla(string yol, int en, string cikis) { var r = new Resim(yol); var s = new Resim(r.W, r.H); for (int y = 0; y < r.H; y++) for (int x = 0; x < r.W; x++) for (int c = 0; c < 3; c++) { int t = 0; for (int q = 0; q < en; q++) t += r.P[(y * r.W + Math.Min(r.W - 1, x + q)) * 3 + c]; s.P[(y * r.W + x) * 3 + c] = (byte)(t / en); } s.Yaz(cikis); }
  // checker test of a top view whose upper left corner is x0,y1: {points with the right brightness, points tested}; points near a joint are skipped
  public static int[] KaroSay(string yol, double x0, double y1, double olcek, double karo, int esik) { var r = new Resim(yol); int uyan = 0, say = 0; for (int j = 4; j < r.H; j += 8) for (int i = 4; i < r.W; i += 8) { double x = (x0 + (i + 0.5) / olcek) / karo, y = (y1 - (j + 0.5) / olcek) / karo; if (Math.Abs(x - Math.Round(x)) < 0.08 || Math.Abs(y - Math.Round(y)) < 0.08) continue; say++; bool acik = (((int)Math.Floor(x) + (int)Math.Floor(y)) & 1) == 0; if ((r.P[(j * r.W + i) * 3 + 2] > esik) == acik) uyan++; } return new[] { uyan, say }; }
}
}
