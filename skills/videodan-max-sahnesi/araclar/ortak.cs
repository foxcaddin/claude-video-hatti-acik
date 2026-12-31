// Shared C# part of the measuring tools (C# 5, compiled by ortak.ps1 with Add-Type; no libraries).
// Axes: x east, y north, z up, cm. yaw 0 = north, + = east; pitch + = up; roll. Same formulas as coCam in sahne_lib.ms.
// Pixel coordinates are continuous: pixel i covers [i, i+1), so the image centre is W/2, H/2 (that is where 3ds Max puts it).
using System; using System.Collections.Generic; using System.Drawing; using System.Drawing.Imaging; using System.Globalization;
using System.IO; using System.Runtime.InteropServices; using System.Text; using System.Threading.Tasks;
namespace Sahne3D {

public class Kam {
  public string Ad = ""; public double X, Y, Z, Yaw, Pit, Rol, F, Cx, Cy;
  double[] r, u, f;
  public Kam(string ad, double[] poz, double odak, double cx, double cy) { Ad = ad; X = poz[0]; Y = poz[1]; Z = poz[2]; Yaw = poz[3]; Pit = poz[4]; Rol = poz[5]; F = odak; Cx = cx; Cy = cy; r = new double[3]; u = new double[3]; f = new double[3]; Eksen(Yaw, Pit, Rol, r, u, f); }
  public static void Eksen(double yaw, double pit, double rol, double[] r, double[] u, double[] f) {
    double D = Math.PI / 180, cy = Math.Cos(yaw * D), sy = Math.Sin(yaw * D), ct = Math.Cos(pit * D), st = Math.Sin(pit * D), cr = Math.Cos(rol * D), sr = Math.Sin(rol * D);
    double b0 = -st * sy, b1 = -st * cy, b2 = ct; f[0] = ct * sy; f[1] = ct * cy; f[2] = st;
    r[0] = cy * cr + b0 * sr; r[1] = -sy * cr + b1 * sr; r[2] = b2 * sr; u[0] = b0 * cr - cy * sr; u[1] = b1 * cr + sy * sr; u[2] = b2 * cr; }
  // camera coordinates: right, up, depth along the view axis
  public double[] Yerel(double x, double y, double z) { double a = x - X, b = y - Y, c = z - Z; return new[] { a * r[0] + b * r[1] + c * r[2], a * u[0] + b * u[1] + c * u[2], a * f[0] + b * f[1] + c * f[2] }; }
  // {u, v, depth}; only meaningful for depth > 0
  public double[] Piksel(double x, double y, double z) { double[] q = Yerel(x, y, z); return new[] { Cx + F * q[0] / q[2], Cy - F * q[1] / q[2], q[2] }; }
  public double[] Isin(double pu, double pv) { double a = (pu - Cx) / F, b = -(pv - Cy) / F, n = Math.Sqrt(1 + a * a + b * b); return new[] { (f[0] + a * r[0] + b * u[0]) / n, (f[1] + a * r[1] + b * u[1]) / n, (f[2] + a * r[2] + b * u[2]) / n }; }
  // pixel -> point on the plane axis(0 x,1 y,2 z) = value; {x, y, z, distance, cm per pixel}; distance <= 0: plane is behind the camera
  public double[] Duzlem(double pu, double pv, int eksen, double deger) {
    double[] a = Kes(pu, pv, eksen, deger), b = Kes(pu + 1, pv, eksen, deger), c = Kes(pu, pv + 1, eksen, deger); double h = Math.Max(Uz(a, b), Uz(a, c)); return new[] { a[0], a[1], a[2], a[3], h }; }
  double[] Kes(double pu, double pv, int e, double g) { double[] d = Isin(pu, pv); double t = (g - (e == 0 ? X : e == 1 ? Y : Z)) / d[e]; return new[] { X + t * d[0], Y + t * d[1], Z + t * d[2], t }; }
  static double Uz(double[] a, double[] b) { return Math.Sqrt((a[0] - b[0]) * (a[0] - b[0]) + (a[1] - b[1]) * (a[1] - b[1]) + (a[2] - b[2]) * (a[2] - b[2])); }
  // two rays -> {x, y, z, gap between the rays in cm, angle between the rays in degrees}
  public static double[] Ucgen(Kam a, double ua, double va, Kam b, double ub, double vb) {
    double[] d = a.Isin(ua, va), e = b.Isin(ub, vb), w = { a.X - b.X, a.Y - b.Y, a.Z - b.Z }; double B = Nk(d, e), D = Nk(d, w), E = Nk(e, w), n = 1 - B * B, s = (B * E - D) / n, t = (E - B * D) / n;
    double[] p = { a.X + s * d[0], a.Y + s * d[1], a.Z + s * d[2] }, q = { b.X + t * e[0], b.Y + t * e[1], b.Z + t * e[2] };
    return new[] { (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2, Uz(p, q), Math.Acos(Math.Min(1, Math.Abs(B))) * 180 / Math.PI }; }
  static double Nk(double[] a, double[] b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  // segment cut at the near plane; null = completely behind the camera
  public double[] Cizgi(double[] p, double[] q, double yakin) {
    double[] a = Yerel(p[0], p[1], p[2]), b = Yerel(q[0], q[1], q[2]); if (a[2] < yakin && b[2] < yakin) return null;
    if (a[2] < yakin || b[2] < yakin) { double t = (yakin - a[2]) / (b[2] - a[2]); double[] c = { a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), yakin }; if (a[2] < yakin) a = c; else b = c; }
    return new[] { Cx + F * a[0] / a[2], Cy - F * a[1] / a[2], Cx + F * b[0] / b[2], Cy - F * b[1] / b[2] }; }
}

// Bundle adjustment: camera poses and unknown sizes together. Levenberg-Marquardt, numeric derivatives, Huber loss from 5 px on. Input format: see demet.ps1.
public class Demet {
  static CultureInfo ci = CultureInfo.InvariantCulture;
  public double Cx, Cy; public List<string> KamAd = new List<string>(); public List<string> ParAd = new List<string>();
  public Dictionary<string, double[]> KamPoz = new Dictionary<string, double[]>(), KamHata = new Dictionary<string, double[]>(), ParSonuc = new Dictionary<string, double[]>();   // KamHata: median px, count, sx, sy, sz
  public Dictionary<string, double> KamOdak = new Dictionary<string, double>(); public double Odak, OdakHata, Maliyet, Ortanca; public int Gozlem;
  List<string> ad = new List<string>(); List<double> v0 = new List<double>(), sg = new List<double>(); Dictionary<string, int> ix = new Dictionary<string, int>(), cam = new Dictionary<string, int>(), odakIx = new Dictionary<string, int>();
  class Goz { public int tip, c = -1, fi; public double u, v, w = 1; public int[] i; public double[] k; public string s, kam = ""; }
  List<Goz> hep = new List<Goz>();
  int Ekle(string n, double v, double s) { if (ix.ContainsKey(n)) throw new Exception("ayni ad iki kez: " + n); ix[n] = ad.Count; ad.Add(n); v0.Add(v); sg.Add(s); return ad.Count - 1; }
  static double Say(string t, string l) { double d; if (!double.TryParse(t, NumberStyles.Float, ci, out d)) throw new Exception("sayi bekleniyordu: '" + t + "' satir: " + l); return d; }
  // coordinate: number | name | name+number | name-number
  void Koor(string t, Goz o, int j, string l) { double d; if (double.TryParse(t, NumberStyles.Float, ci, out d)) { o.i[j] = -1; o.k[j] = d; return; } int q = t.IndexOfAny(new[] { '+', '-' }, 1); string n = q > 0 ? t.Substring(0, q) : t; if (!ix.ContainsKey(n)) throw new Exception("bilinmeyen ad '" + n + "' satir: " + l); o.i[j] = ix[n]; o.k[j] = q > 0 ? Say(t.Substring(q), l) : 0; }
  static double G(double[] p, Goz o, int j) { return (o.i[j] >= 0 ? p[o.i[j]] : 0) + o.k[j]; }
  void Pr(double[] p, Goz o, int j, out double a, out double b) { var r = new double[3]; var u = new double[3]; var f = new double[3]; int c = o.c; Kam.Eksen(p[c + 3], p[c + 4], p[c + 5], r, u, f); double x = G(p, o, j) - p[c], y = G(p, o, j + 1) - p[c + 1], z = G(p, o, j + 2) - p[c + 2], w = x * f[0] + y * f[1] + z * f[2]; if (w < 1) w = 1; double F = p[o.fi]; a = Cx + F * (x * r[0] + y * r[1] + z * r[2]) / w; b = Cy - F * (x * u[0] + y * u[1] + z * u[2]) / w; }
  void Res(double[] p, List<Goz> ob, double[] r) { int n = 0; foreach (var o in ob) {
      if (o.tip == 0) { double a, b; Pr(p, o, 0, out a, out b); r[n++] = double.IsNaN(o.u) ? 0 : o.w * (a - o.u); r[n++] = double.IsNaN(o.v) ? 0 : o.w * (b - o.v); }
      else if (o.tip == 1) { double a, b, c, e; Pr(p, o, 0, out a, out b); Pr(p, o, 3, out c, out e); double dx = c - a, dy = e - b, L = Math.Sqrt(dx * dx + dy * dy) + 1e-9; r[n++] = o.w * ((o.u - a) * dy - (o.v - b) * dx) / L; r[n++] = 0; }
      else { double s = 0; for (int j = 0; j < 3; j++) { double q = G(p, o, j) - G(p, o, j + 3); s += q * q; } r[n++] = (Math.Sqrt(s) - o.u) / o.v * 2; r[n++] = 0; } }
    for (int j = 0; j < ad.Count; j++) r[n++] = sg[j] > 0 ? 2 * (p[j] - v0[j]) / sg[j] : 0; }
  static double Hub(double e, out double w) { double h = 5; if (e <= h) { w = 1; return e * e; } w = h / e; return 2 * h * e - h * h; }
  static double Cost(double[] r, int no) { double s = 0, w; for (int i = 0; i < no; i++) s += Hub(Math.Sqrt(r[2 * i] * r[2 * i] + r[2 * i + 1] * r[2 * i + 1]), out w); for (int i = 2 * no; i < r.Length; i++) s += r[i] * r[i]; return s; }
  double Lm(ref double[] p, bool[] sabit, List<Goz> ob, int enCok, out double[,] H, out double[] r) {
    int m = ad.Count, no = ob.Count, N = 2 * no + m; r = new double[N]; Res(p, ob, r); double c0 = Cost(r, no), lam = 1e-3; H = new double[m, m]; var serbest = new List<int>(); for (int k = 0; k < m; k++) if (!sabit[k]) serbest.Add(k);
    for (int it = 0; it < enCok; it++) {
      var J = new double[m][]; foreach (int k in serbest) { J[k] = new double[N]; double sv = p[k]; p[k] += 0.001; Res(p, ob, J[k]); p[k] = sv; for (int i = 0; i < N; i++) J[k][i] = (J[k][i] - r[i]) / 0.001; }
      var ag = new double[N]; for (int i = 0; i < N; i++) { ag[i] = 1; if (i < 2 * no) { int o = i / 2 * 2; Hub(Math.Sqrt(r[o] * r[o] + r[o + 1] * r[o + 1]), out ag[i]); } }
      var A = new double[m, m]; var g = new double[m]; double[] rr = r; foreach (int a in serbest) { double s = 0; for (int i = 0; i < N; i++) s -= ag[i] * J[a][i] * rr[i]; g[a] = s; foreach (int b in serbest) { if (b < a) continue; double t = 0; for (int i = 0; i < N; i++) t += ag[i] * J[a][i] * J[b][i]; A[a, b] = t; A[b, a] = t; } }
      H = (double[,])A.Clone(); bool ok = false; double c1 = 0; var r2 = new double[N];
      for (int d = 0; d < 12; d++) { var B = (double[,])A.Clone(); var x = (double[])g.Clone(); for (int a = 0; a < m; a++) B[a, a] = B[a, a] * (1 + lam) + (sabit[a] ? 1 : 1e-9); if (!Coz(B, x)) { lam *= 10; continue; } var pn = (double[])p.Clone(); for (int a = 0; a < m; a++) pn[a] += x[a]; Res(pn, ob, r2); c1 = Cost(r2, no); if (c1 < c0) { p = pn; Array.Copy(r2, r, N); ok = true; lam = Math.Max(1e-10, lam / 6); break; } lam *= 6; }
      if (!ok) break; double fark = c0 - c1; c0 = c1; if (fark < 1e-7 * c0 + 1e-9) break; }
    return c0; }
  static bool Coz(double[,] A, double[] b) { int n = b.Length; for (int a = 0; a < n; a++) { int p = a; for (int i = a + 1; i < n; i++) if (Math.Abs(A[i, a]) > Math.Abs(A[p, a])) p = i; if (Math.Abs(A[p, a]) < 1e-14) return false; if (p != a) { for (int j = a; j < n; j++) { double t = A[a, j]; A[a, j] = A[p, j]; A[p, j] = t; } double q = b[a]; b[a] = b[p]; b[p] = q; } for (int i = a + 1; i < n; i++) { double g = A[i, a] / A[a, a]; if (g == 0) continue; for (int j = a; j < n; j++) A[i, j] -= g * A[a, j]; b[i] -= g * b[a]; } } for (int a = n - 1; a >= 0; a--) { double s = b[a]; for (int j = a + 1; j < n; j++) s -= A[a, j] * b[j]; b[a] = s / A[a, a]; } return true; }
  static double Ort(List<double> l) { if (l.Count == 0) return 0; l.Sort(); return l[l.Count / 2]; }

  public string Calis(string[] satirlar, double F, double SF, double cx, double cy, double esik, bool hepsi, bool tara) {
    Cx = cx; Cy = cy; int fi = Ekle("f", F, SF > 0 ? SF : -1); var goz = new List<string>();
    // names first, observations second: the order of the lines does not matter
    foreach (var l0 in satirlar) { var l = l0; int q = l.IndexOf('#'); if (q >= 0) l = l.Substring(0, q); l = l.Trim(); if (l == "") continue; var a = l.Split(new[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries);
      if (a[0] == "cam") { if (a.Length < 8) throw new Exception("cam <ad> x y z yaw pitch roll [f=deger[:sigma]]  satir: " + l); cam[a[1]] = ad.Count; KamAd.Add(a[1]); string[] e = { "x", "y", "z", "yaw", "pit", "rol" }; for (int i = 0; i < 6; i++) Ekle(a[1] + "." + e[i], Say(a[i + 2], l), 0); odakIx[a[1]] = fi; if (a.Length > 8 && a[8].StartsWith("f=")) { var t = a[8].Substring(2).Split(':'); odakIx[a[1]] = Ekle(a[1] + ".f", Say(t[0], l), t.Length > 1 ? Say(t[1], l) : -1); } }
      else if (a[0] == "par") { if (a.Length < 3) throw new Exception("par <ad> deger [sigma]  satir: " + l); Ekle(a[1], Say(a[2], l), a.Length > 3 ? Say(a[3], l) : 0); ParAd.Add(a[1]); }
      else if (a[0] == "p" || a[0] == "l" || a[0] == "d") goz.Add(l); else throw new Exception("satir cam, par, p, l ya da d ile baslamali: " + l); }
    foreach (var l in goz) { var a = l.Split(new[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries); var o = new Goz(); int s = 4, n = 6; o.s = l; if (a[0] == "p") n = 3; else if (a[0] == "d") s = 3; if (a.Length < s + n) throw new Exception("eksik alan, satir: " + l); o.i = new int[n]; o.k = new double[n];
      if (a[0] == "d") { o.tip = 2; o.u = Say(a[1], l); o.v = Say(a[2], l); } else { o.tip = a[0] == "p" ? 0 : 1; if (!cam.ContainsKey(a[1])) throw new Exception("bilinmeyen kamera '" + a[1] + "' satir: " + l); o.kam = a[1]; o.c = cam[a[1]]; o.fi = odakIx[a[1]]; o.u = a[2] == "-" ? double.NaN : Say(a[2], l); o.v = a[3] == "-" ? double.NaN : Say(a[3], l); if (o.tip == 1 && (double.IsNaN(o.u) || double.IsNaN(o.v))) throw new Exception("l satirinda - olmaz: " + l); if (a.Length > s + n) o.w = Say(a[s + n], l); }
      for (int i = 0; i < n; i++) Koor(a[s + i], o, i, l); hep.Add(o); }
    int m = ad.Count; var p = v0.ToArray(); bool[] sabit = new bool[m]; for (int i = 0; i < m; i++) sabit[i] = sg[i] < 0; double[,] H; double[] r; var sb = new StringBuilder();
    if (tara) foreach (var c in KamAd) { // coarse search: this camera alone, sizes at their start values, 24 yaw x 3 pitch starts
      var alt = hep.FindAll(o => o.kam == c); if (alt.Count < 3) continue; var sbt = new bool[m]; for (int i = 0; i < m; i++) sbt[i] = !(i >= cam[c] && i < cam[c] + 6); double en = 1e99; double[] iyi = null;
      for (int y = 0; y < 24; y++) for (int t = -1; t <= 1; t++) { var q = (double[])p.Clone(); q[cam[c] + 3] = y * 15; q[cam[c] + 4] = v0[cam[c] + 4] + t * 20; double cc = Lm(ref q, sbt, alt, 40, out H, out r); if (Math.Abs(q[cam[c] + 4]) > 89 || Math.Abs(q[cam[c] + 5]) > 60) cc *= 10; if (cc < en) { en = cc; iyi = q; } }
      for (int i = 0; i < 6; i++) p[cam[c] + i] = iyi[cam[c] + i]; double yw = p[cam[c] + 3] % 360; if (yw > 180) yw -= 360; if (yw < -180) yw += 360; p[cam[c] + 3] = yw; sb.AppendFormat(ci, "tarama {0}: maliyet {1:0} poz {2:0} {3:0} {4:0} {5:0} {6:0} {7:0}\n", c, en, p[cam[c]], p[cam[c] + 1], p[cam[c] + 2], p[cam[c] + 3], p[cam[c] + 4], p[cam[c] + 5]); }
    Maliyet = Lm(ref p, sabit, hep, 400, out H, out r); Gozlem = hep.Count;
    // one standard deviation, if a pick is good to 2 px (the residuals of priors and distances are scaled to the same rule)
    var S = new double[m]; for (int a = 0; a < m; a++) H[a, a] += 1e-9 + (sabit[a] ? 1e12 : 0); for (int k = 0; k < m; k++) { if (sabit[k]) continue; var x = new double[m]; x[k] = 1; if (Coz((double[,])H.Clone(), x)) S[k] = Math.Sqrt(Math.Abs(x[k])) * 2; }
    var e0 = new double[hep.Count]; var tum = new List<double>(); for (int i = 0; i < hep.Count; i++) { e0[i] = Math.Sqrt(r[2 * i] * r[2 * i] + r[2 * i + 1] * r[2 * i + 1]); if (hep[i].tip < 2) tum.Add(e0[i]); }
    Odak = p[fi]; OdakHata = S[fi]; Ortanca = Ort(tum); sb.AppendFormat(ci, "maliyet {0:0.0} | gozlem {1} | ortanca artik {2:0.0} px | f {3:0.0}{4}\n", Maliyet, hep.Count, Ortanca, Odak, sabit[fi] ? " (sabit)" : string.Format(ci, " (+-{0:0.0})", S[fi]));
    foreach (var c in KamAd) { int q = cam[c]; var l = new List<double>(); for (int i = 0; i < hep.Count; i++) if (hep[i].kam == c) l.Add(e0[i]); double md = Ort(l), sp = Math.Max(S[q], Math.Max(S[q + 1], S[q + 2])); KamPoz[c] = new[] { p[q], p[q + 1], p[q + 2], p[q + 3], p[q + 4], p[q + 5] }; KamHata[c] = new[] { md, l.Count, S[q], S[q + 1], S[q + 2] }; if (odakIx[c] != fi) KamOdak[c] = p[odakIx[c]];
      sb.AppendFormat(ci, "cam {0} {1:0.00} {2:0.00} {3:0.00} {4:0.00} {5:0.00} {6:0.00}  # +-{7:0.0} {8:0.0} {9:0.0} cm | {10} gozlem, ortanca {11:0.0} px{12}{13}\n", c, p[q], p[q + 1], p[q + 2], p[q + 3], p[q + 4], p[q + 5], S[q], S[q + 1], S[q + 2], l.Count, md, KamOdak.ContainsKey(c) ? string.Format(ci, " | f {0:0.0}", KamOdak[c]) : "", sp > 25 ? "  UYARI: yer belirsiz" : ""); }
    foreach (var n in ParAd) { int i = ix[n]; ParSonuc[n] = new[] { p[i], S[i] }; string im = ""; if (!sabit[i]) { if (S[i] > 25) im = "  UYARI: gozlenmiyor, bu sayi cozum degil"; else if (sg[i] > 0 && Math.Abs(p[i] - v0[i]) > 2 * sg[i]) im = string.Format(ci, "  UYARI: kabulden {0:0.0} sigma uzakta", Math.Abs(p[i] - v0[i]) / sg[i]); } sb.AppendFormat(ci, "par {0,-10} {1,8:0.0}  # {2}{3}\n", n, p[i], sabit[i] ? "sabit" : string.Format(ci, "+-{0:0.0}", S[i]), im); }
    var sira = new int[hep.Count]; for (int i = 0; i < sira.Length; i++) sira[i] = i; Array.Sort(sira, (a, b) => e0[b].CompareTo(e0[a])); int yz = 0; foreach (int i in sira) { if (!hepsi && (e0[i] < esik || yz >= 14)) break; sb.AppendFormat(ci, "  artik {0,6:0.0} ({1:0.0},{2:0.0})  {3}\n", e0[i], r[2 * i], r[2 * i + 1], hep[i].s); yz++; }
    return sb.ToString(); }
}

// 24-bit pixels of a picture, rows packed, BGR
public class Resim { public int W, H; public byte[] P;
  public Resim(int w, int h) { W = w; H = h; P = new byte[w * h * 3]; }
  public Resim(string yol) { using (var b0 = new Bitmap(yol)) using (var b = b0.Clone(new Rectangle(0, 0, b0.Width, b0.Height), PixelFormat.Format24bppRgb)) { W = b.Width; H = b.Height; P = new byte[W * H * 3]; var d = b.LockBits(new Rectangle(0, 0, W, H), ImageLockMode.ReadOnly, PixelFormat.Format24bppRgb); for (int y = 0; y < H; y++) Marshal.Copy(new IntPtr(d.Scan0.ToInt64() + (long)y * d.Stride), P, y * W * 3, W * 3); b.UnlockBits(d); } }
  public Bitmap Bmp() { var b = new Bitmap(W, H, PixelFormat.Format24bppRgb); var d = b.LockBits(new Rectangle(0, 0, W, H), ImageLockMode.WriteOnly, PixelFormat.Format24bppRgb); for (int y = 0; y < H; y++) Marshal.Copy(P, y * W * 3, new IntPtr(d.Scan0.ToInt64() + (long)y * d.Stride), W * 3); b.UnlockBits(d); return b; }
  public void Yaz(string yol) { using (var b = Bmp()) Kaydet(b, yol, 94); }
  public static void Kaydet(Bitmap b, string yol, long kalite) { if (!yol.ToLowerInvariant().EndsWith(".jpg")) { b.Save(yol, ImageFormat.Png); return; } ImageCodecInfo c = null; foreach (var z in ImageCodecInfo.GetImageEncoders()) if (z.MimeType == "image/jpeg") c = z; var e = new EncoderParameters(1); e.Param[0] = new EncoderParameter(System.Drawing.Imaging.Encoder.Quality, kalite); b.Save(yol, c, e); }
  // bilinear sample at continuous coordinates; false = outside
  public bool Al(double u, double v, double[] o) { u -= 0.5; v -= 0.5; if (u < 0 || v < 0 || u > W - 1.001 || v > H - 1.001) return false; int a = (int)u, b = (int)v; double x = u - a, y = v - b; int k = (b * W + a) * 3, q = k + W * 3; for (int c = 0; c < 3; c++) o[c] = (1 - y) * ((1 - x) * P[k + c] + x * P[k + 3 + c]) + y * ((1 - x) * P[q + c] + x * P[q + 3 + c]); return true; }
}

public static class Olc {
  static double[] lin = Tablo(); static double[] Tablo() { var t = new double[256]; for (int i = 0; i < 256; i++) t[i] = Math.Pow(i / 255.0, 2.2); return t; }
  static double Y(double[] s) { return 0.2126 * s[0] + 0.7152 * s[1] + 0.0722 * s[2]; }
  static double Dilim(List<double> l, double q) { if (l.Count == 0) return double.NaN; l.Sort(); return l[(int)Math.Min(l.Count - 1, q * l.Count)]; }
  static double[][] Hucre(Resim a, int cx, int cy) { var r = new double[cx * cy][]; for (int j = 0; j < cy; j++) for (int i = 0; i < cx; i++) { int x0 = i * a.W / cx, x1 = (i + 1) * a.W / cx, y0 = j * a.H / cy, y1 = (j + 1) * a.H / cy; var s = new double[3]; int n = 0; for (int y = y0; y < y1; y++) for (int x = x0; x < x1; x++) { int k = (y * a.W + x) * 3; for (int c = 0; c < 3; c++) s[2 - c] += lin[a.P[k + c]]; n++; } for (int c = 0; c < 3; c++) s[c] /= Math.Max(1, n); r[j * cx + i] = s; } return r; }
  // {EV median, p20, p80, red/green ratio, blue/green ratio, cells used, render p10, p50, p90, frame p10, p50, p90}; EV > 0: the render is too dark
  public static double[] Ev(string cizim, string kare, int kisa) { var a = new Resim(cizim); var b = new Resim(kare); int cx = kisa, cy = kisa; if (b.H >= b.W) cy = (int)Math.Round(kisa * (double)b.H / b.W); else cx = (int)Math.Round(kisa * (double)b.W / b.H); var ca = Hucre(a, cx, cy); var cb = Hucre(b, cx, cy);
    var ev = new List<double>(); var la = new List<double>(); var lb = new List<double>(); var rr = new List<double>(); var bb = new List<double>();
    for (int i = 0; i < ca.Length; i++) { double x = Y(ca[i]), y = Y(cb[i]); la.Add(x); lb.Add(y); if (x > 0.004 && y > 0.004 && x < 0.85 && y < 0.85) { ev.Add(Math.Log(y / x, 2)); if (ca[i][0] * ca[i][1] * ca[i][2] * cb[i][0] * cb[i][1] * cb[i][2] > 0) { rr.Add((cb[i][0] / cb[i][1]) / (ca[i][0] / ca[i][1])); bb.Add((cb[i][2] / cb[i][1]) / (ca[i][2] / ca[i][1])); } } }
    return new[] { Dilim(ev, .5), Dilim(ev, .2), Dilim(ev, .8), Dilim(rr, .5), Dilim(bb, .5), (double)ev.Count / ca.Length, Dilim(la, .1), Dilim(la, .5), Dilim(la, .9), Dilim(lb, .1), Dilim(lb, .5), Dilim(lb, .9) }; }
  // {single bright pixels, per thousand, fine grain = mean |pixel - median of its 8 neighbours| in calm areas, 0..255 scale}
  public static double[] Kum(string yol) { var a = new Resim(yol); int w = a.W, h = a.H; var L = new double[w * h]; for (int i = 0; i < w * h; i++) L[i] = 0.114 * a.P[3 * i] + 0.587 * a.P[3 * i + 1] + 0.299 * a.P[3 * i + 2]; long n = 0, c = 0; double gr = 0; var q = new double[8];
    for (int y = 1; y < h - 1; y++) for (int x = 1; x < w - 1; x++) { int k = 0; for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) if (i != 0 || j != 0) q[k++] = L[(y + j) * w + x + i]; Array.Sort(q); double md = (q[3] + q[4]) / 2, o = L[y * w + x]; if (o - q[6] > 18 && o - md > 26) n++; if (q[7] - q[0] < 40) { gr += Math.Abs(o - md); c++; } }
    return new[] { n, 1000.0 * n / (w * h), c > 0 ? gr / c : 0 }; }
  // mean linear colour and green percentiles of a patch given as fractions of the picture; {R, G, B, p10, p90} linear 0..1
  public static double[] Yama(string yol, double x, double y, double g, double yk) { var a = new Resim(yol); int x0 = (int)(x * a.W), y0 = (int)(y * a.H), x1 = (int)((x + g) * a.W), y1 = (int)((y + yk) * a.H); x0 = Math.Max(0, x0); y0 = Math.Max(0, y0); x1 = Math.Min(a.W, Math.Max(x0 + 1, x1)); y1 = Math.Min(a.H, Math.Max(y0 + 1, y1)); var s = new double[3]; var l = new List<double>(); for (int j = y0; j < y1; j++) for (int i = x0; i < x1; i++) { int k = (j * a.W + i) * 3; for (int c = 0; c < 3; c++) s[2 - c] += lin[a.P[k + c]]; l.Add(lin[a.P[k + 1]]); } return new[] { s[0] / l.Count, s[1] / l.Count, s[2] / l.Count, Dilim(l, .1), Dilim(l, .9) }; }
  // sharpness: mean gradient of the luminance divided by its mean, x100. Only comparable between frames that show nearly the same thing.
  public static double Keskin(string yol) { var a = new Resim(yol); int w = a.W, h = a.H; var L = new double[w * h]; double o = 0; for (int i = 0; i < w * h; i++) { L[i] = 0.114 * a.P[3 * i] + 0.587 * a.P[3 * i + 1] + 0.299 * a.P[3 * i + 2]; o += L[i]; } o /= w * h; double s = 0; for (int y = 0; y < h - 1; y++) for (int x = 0; x < w - 1; x++) { int k = y * w + x; double gx = L[k + 1] - L[k], gy = L[k + w] - L[k]; s += Math.Sqrt(gx * gx + gy * gy); } return 100 * s / ((w - 1.0) * (h - 1.0)) / (o + 8); }
  public static double[] Keskinler(string[] yol) { var r = new double[yol.Length]; Parallel.For(0, yol.Length, i => { r[i] = Keskin(yol[i]); }); return r; }
}

public static class Cevir {
  // (x,y) -> (u,v) from four pairs
  static double[] Homo(double[] x, double[] y, double[] u, double[] v) { var a = new double[8, 9]; for (int i = 0; i < 4; i++) { int r = 2 * i; a[r, 0] = x[i]; a[r, 1] = y[i]; a[r, 2] = 1; a[r, 6] = -u[i] * x[i]; a[r, 7] = -u[i] * y[i]; a[r, 8] = u[i]; r++; a[r, 3] = x[i]; a[r, 4] = y[i]; a[r, 5] = 1; a[r, 6] = -v[i] * x[i]; a[r, 7] = -v[i] * y[i]; a[r, 8] = v[i]; }
    for (int c = 0; c < 8; c++) { int p = c; for (int r = c + 1; r < 8; r++) if (Math.Abs(a[r, c]) > Math.Abs(a[p, c])) p = r; if (Math.Abs(a[p, c]) < 1e-12) throw new Exception("dort kose bir dortgen kurmuyor"); for (int k = 0; k < 9; k++) { double t = a[c, k]; a[c, k] = a[p, k]; a[p, k] = t; } for (int r = 0; r < 8; r++) if (r != c) { double f = a[r, c] / a[c, c]; for (int k = c; k < 9; k++) a[r, k] -= f * a[c, k]; } }
    var h = new double[9]; for (int i = 0; i < 8; i++) h[i] = a[i, 8] / a[i, i]; h[8] = 1; return h; }
  static double[] Bulanik(double[] g, int W, int H, int R) { var yb = new double[g.Length]; var zb = new double[g.Length];
    for (int j = 0; j < H; j++) for (int c = 0; c < 3; c++) { double s = 0; for (int i = -R; i <= R; i++) s += g[(j * W + Math.Max(0, Math.Min(W - 1, i))) * 3 + c]; for (int i = 0; i < W; i++) { yb[(j * W + i) * 3 + c] = s / (2 * R + 1); s += g[(j * W + Math.Min(W - 1, i + R + 1)) * 3 + c] - g[(j * W + Math.Max(0, i - R)) * 3 + c]; } }
    for (int i = 0; i < W; i++) for (int c = 0; c < 3; c++) { double s = 0; for (int j = -R; j <= R; j++) s += yb[(Math.Max(0, Math.Min(H - 1, j)) * W + i) * 3 + c]; for (int j = 0; j < H; j++) { zb[(j * W + i) * 3 + c] = s / (2 * R + 1); s += yb[(Math.Min(H - 1, j + R + 1) * W + i) * 3 + c] - yb[(Math.Max(0, j - R) * W + i) * 3 + c]; } } return zb; }
  // tilted picture -> rectangle; uv: top left, top right, bottom right, bottom left; kz: gain r,g,b; returns mean r,g,b
  public static double[] Dortgen(string kare, double[] uv, int W, int H, double[] kz, double gama, double keskin, bool ayna, string cikis) {
    var a = new Resim(kare); double[] u = new double[4], v = new double[4]; for (int i = 0; i < 4; i++) { u[i] = uv[2 * i]; v[i] = uv[2 * i + 1]; } var m = Homo(new double[] { 0, W, W, 0 }, new double[] { 0, 0, H, H }, u, v); var g = new double[W * H * 3]; var t = new double[3];
    for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) { int o = (j * W + (ayna ? W - 1 - i : i)) * 3; for (int s = 0; s < 9; s++) { double x = i + 0.5 + (s % 3 - 1) * 0.33, y = j + 0.5 + (s / 3 - 1) * 0.33, q = m[6] * x + m[7] * y + 1, uu = (m[0] * x + m[1] * y + m[2]) / q, vv = (m[3] * x + m[4] * y + m[5]) / q; uu = Math.Max(0.5, Math.Min(a.W - 0.51, uu)); vv = Math.Max(0.5, Math.Min(a.H - 0.51, vv)); if (a.Al(uu, vv, t)) for (int c = 0; c < 3; c++) g[o + c] += t[c] / 9; } }
    for (int i = 0; i < g.Length; i++) g[i] = 255 * Math.Pow(Math.Min(1.4, Math.Max(0, g[i] * kz[2 - i % 3] / 255)), gama); var z = keskin > 0 ? Bulanik(g, W, H, 6) : g; var b = new Resim(W, H); var ort = new double[3]; for (int i = 0; i < g.Length; i++) { double q = Math.Max(0, Math.Min(255, g[i] + keskin * (g[i] - z[i]))); b.P[i] = (byte)(q + 0.5); ort[2 - i % 3] += q / (W * H); } b.Yaz(cikis); return ort; }

  static double Uzak(double[] P, double u, double v) { int n = P.Length / 2; bool ic = false; double en = 1e9; for (int i = 0, j = n - 1; i < n; j = i++) { double x1 = P[2 * i], y1 = P[2 * i + 1], x2 = P[2 * j], y2 = P[2 * j + 1]; if ((y1 > v) != (y2 > v) && u < (x2 - x1) * (v - y1) / (y2 - y1) + x1) ic = !ic; double dx = x2 - x1, dy = y2 - y1, t = ((u - x1) * dx + (v - y1) * dy) / (dx * dx + dy * dy + 1e-12); t = Math.Max(0, Math.Min(1, t)); double ex = u - x1 - t * dx, ey = v - y1 - t * dy; en = Math.Min(en, Math.Sqrt(ex * ex + ey * ey)); } return ic ? en : -en; }
  // plane axis = value seen straight on. Picture: plane z: right = +x, up = +y; plane x: right = +y, up = +z; plane y: right = +x, up = +z.
  // Several cameras are blended; later ones are gain-matched to the ones before. maske[i] = polygon in frame pixels or null. Returns covered fraction and log.
  public static string Ustten(Kam[] kam, string[] kare, double[][] maske, int eksen, double deger, double a0, double a1, double b0, double b1, double olcek, double kazanc, double izgara, string cikis) {
    int W = (int)Math.Round((a1 - a0) * olcek), H = (int)Math.Round((b1 - b0) * olcek); if (W < 2 || H < 2 || (long)W * H > 120000000) throw new Exception("resim boyu olmaz: " + W + "x" + H); var top = new double[W * H * 3]; var ag = new double[W * H]; string gunluk = "";
    for (int f = 0; f < kam.Length; f++) { var r = new Resim(kare[f]); double k = r.W / (2 * kam[f].Cx); var g = new double[W * H * 3]; var w = new double[W * H]; var K = kam[f]; var M = maske == null ? null : maske[f];
      Parallel.For(0, H, () => new double[3], (j, st, t) => { for (int i = 0; i < W; i++) { double A = a0 + (i + 0.5) / olcek, B = b1 - (j + 0.5) / olcek; double[] q = eksen == 2 ? K.Piksel(A, B, deger) : eksen == 1 ? K.Piksel(A, deger, B) : K.Piksel(deger, A, B); if (q[2] < 5) continue; double d = Math.Min(Math.Min(q[0], q[1]), Math.Min(2 * K.Cx - q[0], 2 * K.Cy - q[1])); if (M != null) d = Math.Min(d, Uzak(M, q[0], q[1])); if (d <= 0 || !r.Al(q[0] * k, q[1] * k, t)) continue; int o = j * W + i; w[o] = Math.Min(1, d / 22.0); for (int c = 0; c < 3; c++) g[o * 3 + c] = t[c]; } return t; }, t => { });
      double[] kz = { 1, 1, 1 }; if (f > 0) { double[] s1 = new double[3], s2 = new double[3]; int n = 0; for (int o = 0; o < W * H; o++) if (w[o] > 0.2 && ag[o] > 0.2) { n++; for (int c = 0; c < 3; c++) { s1[c] += top[o * 3 + c] / ag[o]; s2[c] += g[o * 3 + c]; } } if (n > 400) for (int c = 0; c < 3; c++) kz[c] = Math.Max(0.4, Math.Min(2.5, s1[c] / Math.Max(1, s2[c]))); gunluk += string.Format(CultureInfo.InvariantCulture, "{0}: ortak {1} piksel, kazanc rgb {2:0.00} {3:0.00} {4:0.00}\n", K.Ad, n, kz[2], kz[1], kz[0]); }
      double pay = f == 0 ? 1.0 : 0.15; for (int o = 0; o < W * H; o++) if (w[o] > 0) { for (int c = 0; c < 3; c++) top[o * 3 + c] += w[o] * pay * g[o * 3 + c] * kz[c]; ag[o] += w[o] * pay; } }
    var b = new Resim(W, H); int dolu = 0; for (int o = 0; o < W * H; o++) if (ag[o] > 0) { dolu++; for (int c = 0; c < 3; c++) b.P[o * 3 + c] = (byte)Math.Max(0, Math.Min(255, kazanc * top[o * 3 + c] / ag[o] + 0.5)); }
    using (var bm = b.Bmp()) { if (izgara > 0) using (var g = Graphics.FromImage(bm)) using (var fn = new Font("Arial", 9)) using (var pn = new Pen(Color.FromArgb(110, 0, 255, 255))) { for (double q = Math.Ceiling(a0 / izgara) * izgara; q <= a1; q += izgara) { float x = (float)((q - a0) * olcek); g.DrawLine(pn, x, 0, x, H); g.DrawString(q.ToString(CultureInfo.InvariantCulture), fn, Brushes.Yellow, x, 0); } for (double q = Math.Ceiling(b0 / izgara) * izgara; q <= b1; q += izgara) { float y = (float)((b1 - q) * olcek); g.DrawLine(pn, 0, y, W, y); g.DrawString(q.ToString(CultureInfo.InvariantCulture), fn, Brushes.Yellow, 0, y); } } Resim.Kaydet(bm, cikis, 94); }
    return gunluk + string.Format(CultureInfo.InvariantCulture, "{0}x{1} piksel, gorulen %{2:0}", W, H, 100.0 * dolu / (W * H)); }
}
}
