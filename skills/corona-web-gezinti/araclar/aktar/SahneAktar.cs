// Scene exporter, runs inside 3ds Max (Autodesk.Max): evaluated render meshes -> world space triangles in <Kok>\ham. Called by aktar.ms. C# 5.
// The RNormal stride of 32 bytes was read from memory in 3ds Max 2024. If another version differs, "grubu bulunamayan kose" in the log becomes large.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using Autodesk.Max;

public static class SahneAktar
{
    // GetRenderMesh bir View ister; gorunume bagli ag ureten nesneler disinda okunmaz, sifirli bir bellek yeterli
    static IView BosGorunum() { IntPtr p = System.Runtime.InteropServices.Marshal.AllocHGlobal(8192); for (int i = 0; i < 8192; i += 8) System.Runtime.InteropServices.Marshal.WriteInt64(p, i, 0); IView v = GlobalInterface.Instance.View.Marshal(p); v.ScreenW = 1600; v.ScreenH = 900; v.PixelSize = 1; v.Fov = 1.2f; return v; }
    static IView GV;
    class Nesne { public string Ad, Katman, Kaynak, Oda, Donus; public int VIlk, VSay, TIlk, TSay, HamYuz, Atlanan, Ters, NSifir, Cekilen; public double[] Mn, Mx; public string Grup; public bool Kapali, UvVar, AcikNormal, Yeniden; public double Alan; public SortedDictionary<int, int> Mal = new SortedDictionary<int, int>(); public double[] Pay; public bool Dis; }
    class Oda { public int No; public string Ad; public double ZAlt, ZUst; public List<double[]> R = new List<double[]>(); }
    struct Kose : IEquatable<Kose>
    {
        public float X, Y, Z, Nx, Ny, Nz, U, V; public int M;
        public bool Equals(Kose o) { return X == o.X && Y == o.Y && Z == o.Z && Nx == o.Nx && Ny == o.Ny && Nz == o.Nz && U == o.U && V == o.V && M == o.M; }
        public override bool Equals(object o) { return o is Kose && Equals((Kose)o); }
        public override int GetHashCode() { unchecked { int h = X.GetHashCode(); h = h * 486187739 + Y.GetHashCode(); h = h * 486187739 + Z.GetHashCode(); h = h * 486187739 + Nx.GetHashCode(); h = h * 486187739 + Ny.GetHashCode(); h = h * 486187739 + Nz.GetHashCode(); h = h * 486187739 + U.GetHashCode(); h = h * 486187739 + V.GetHashCode(); return h * 31 + M; } }
    }

    static List<Nesne> L; static List<Oda> Odalar; static BinaryWriter fK, fN, fU, fT, fM; static int VT, TT; static string Dir;
    static StringBuilder Hata;
    static readonly CultureInfo IC = CultureInfo.InvariantCulture;

    static readonly string[] Dosyalar = { "konum.f32", "normal.f32", "uv.f32", "ucgen.u32", "ucgen_malzeme.u16" };
    // written as *.yeni and renamed at the end: a failed run leaves the old export untouched
    static BinaryWriter Ac(string ad) { Directory.CreateDirectory(Dir); return new BinaryWriter(new BufferedStream(File.Create(Path.Combine(Dir, ad + ".yeni")), 1 << 20)); }

    // odaDosya satiri: no|ad|zAlt|zUst|x1,y1,x2,y2;x1,y1,x2,y2...
    public static string Basla(string dir, string odaDosya)
    {
        Kapat(); Dir = dir; L = new List<Nesne>(); Odalar = new List<Oda>(); Hata = new StringBuilder(); VT = TT = 0; BulunamayanGrup = 0;
        foreach (string s in File.ReadAllLines(odaDosya, Encoding.UTF8))
        {
            if (s.Trim().Length == 0 || s.StartsWith("#")) continue;
            string[] p = s.Split('|'); Oda o = new Oda { No = int.Parse(p[0]), Ad = p[1], ZAlt = double.Parse(p[2], IC), ZUst = double.Parse(p[3], IC) };
            foreach (string q in p[4].Split(';')) { string[] w = q.Split(','); double[] r = new double[4]; for (int i = 0; i < 4; i++) r[i] = double.Parse(w[i], IC); o.R.Add(r); }
            Odalar.Add(o);
        }
        fK = Ac("konum.f32"); fN = Ac("normal.f32"); fU = Ac("uv.f32"); fT = Ac("ucgen.u32"); fM = Ac("ucgen_malzeme.u16");
        return "oda " + Odalar.Count;
    }
    static void Kapat() { foreach (BinaryWriter b in new[] { fK, fN, fU, fT, fM }) if (b != null) b.Close(); fK = fN = fU = fT = fM = null; }

    static double[] P(IPoint3 p) { return new double[] { p.X, p.Y, p.Z }; }
    static double[] Cr(double[] a, double[] b) { return new[] { a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0] }; }
    static double[] Fk(double[] a, double[] b) { return new[] { a[0] - b[0], a[1] - b[1], a[2] - b[2] }; }
    static double Nk(double[] a, double[] b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
    static double Uz(double[] a) { return Math.Sqrt(Nk(a, a)); }

    // malzemeler: alt malzeme sirasina gore genel malzeme numaralari ("5" ya da "3,7,2")
    public static string NesneEkle(uint tutamac, string ad, string katman, string malzemeler, string grup, bool dis)
    {
        try { return NesneEkle2(tutamac, ad, katman, malzemeler, grup, dis); } catch (Exception e) { return "HATA " + e.GetType().Name + " " + e.Message + " " + e.StackTrace.Replace("\r", " ").Replace("\n", " "); }
    }
    // cizim normali: acik (sabit) normal varsa o; yoksa RVertex: yumusatma grubuna gore; grup 0 ise yuz normali (null doner)
    static double[] CizimNormali(IMesh m, IMeshNormalSpec sp, int f, int kose, int v, uint sg)
    {
        if (sp != null) { IPoint3 q = sp.GetNormal(f, kose); return new double[] { q.X, q.Y, q.Z }; }
        if (sg == 0) return null;
        IRVertex rv = m.GetRVertPtr(v); uint fl = rv.RFlags; int k = (int)(fl & 0xff);
        if ((fl & 0x4000) != 0 || k == 1) { IPoint3 q = rv.Rn.Normal; return new double[] { q.X, q.Y, q.Z }; }
        if (k < 1) return null;
        IntPtr e = ((INativeObject)rv.Ern).NativePointer; if (e == IntPtr.Zero) return null; // Max 2024 RNormal dizisi: adim 32 bayt; +0 Point3 normal, +12 DWORD smGroup (bellek dokumuyle dogrulandi)
        for (int i = 0; i < k; i++) { IntPtr r = new IntPtr(e.ToInt64() + 32 * i); if (((uint)System.Runtime.InteropServices.Marshal.ReadInt32(r, 12) & sg) != 0) return new double[] { Fl(r, 0), Fl(r, 4), Fl(r, 8) }; }
        BulunamayanGrup++; return null;
    }
    static int BulunamayanGrup;
    static double Fl(IntPtr p, int o) { return BitConverter.ToSingle(BitConverter.GetBytes(System.Runtime.InteropServices.Marshal.ReadInt32(p, o)), 0); }
    static string NesneEkle2(uint tutamac, string ad, string katman, string malzemeler, string grup, bool dis)
    {
        IGlobal g = GlobalInterface.Instance; IInterface14 ip = g.COREInterface14; int t = ip.Time;
        IINode node = ip.GetINodeByHandle(tutamac);
        if (node == null) return "DUGUM YOK";
        string[] ms = malzemeler.Split(','); int[] mi = new int[ms.Length]; for (int i = 0; i < ms.Length; i++) mi[i] = int.Parse(ms[i]);
        IObjectState os = node.EvalWorldState(t, true); IObject ob = os.Obj; if (ob == null) return "NESNE YOK";
        IGeomObject go = ob as IGeomObject; if (go == null) return "GEOM DEGIL " + ob.GetType().Name;
        int sil = 0; if (GV == null) GV = BosGorunum(); IMesh m = go.GetRenderMesh(t, node, GV, ref sil);
        if (m == null) return "AG YOK";
        Nesne n = new Nesne { Ad = ad, Katman = katman, Grup = grup, Dis = dis, Kaynak = ob.ClassName_(), VIlk = VT, TIlk = TT, Mn = new[] { 1e30, 1e30, 1e30 }, Mx = new[] { -1e30, -1e30, -1e30 }, Pay = new double[Odalar.Count] };
        // donusum (satir vektoru: p' = p * M); normal icin ters devrik = kofaktor / det
        IMatrix3 tm = node.GetObjTMAfterWSM(t, g.Interval.Create(t, t)); double[][] R = new double[4][]; for (int i = 0; i < 4; i++) R[i] = P(tm.GetRow(i));
        double[] c0 = Cr(R[1], R[2]), c1 = Cr(R[2], R[0]), c2 = Cr(R[0], R[1]); double det = Nk(R[0], c0); double sg = det < 0 ? -1 : 1;
        int nv0 = m.NumVerts, nf = m.NumFaces; n.HamYuz = nf; IList<IFace> yuzler = m.Faces; // Max 2023: GetFace yok
        double[][] W = new double[nv0][];
        for (int i = 0; i < nv0; i++) { IPoint3 p = m.GetVert(i); double x = p.X, y = p.Y, z = p.Z; W[i] = new double[] { (float)(x * R[0][0] + y * R[1][0] + z * R[2][0] + R[3][0]), (float)(x * R[0][1] + y * R[1][1] + z * R[2][1] + R[3][1]), (float)(x * R[0][2] + y * R[1][2] + z * R[2][2] + R[3][2]) }; }
        IMeshNormalSpec sp = null; try { sp = m.SpecifiedNormals; } catch { sp = null; } if (sp != null && (sp.NumFaces != nf || sp.NumNormals < 1)) sp = null; n.AcikNormal = sp != null; if (sp == null) m.BuildNormals();
        bool uvv = m.MapSupport(1) && m.Map(1).Fnum == nf && m.GetNumMapVerts(1) > 0; n.UvVar = uvv;
        float[] tu = null, tv = null; IList<ITVFace> tf = null;
        if (uvv) { int k = m.GetNumMapVerts(1); tu = new float[k]; tv = new float[k]; IList<IPoint3> mv = m.MapVerts(1); for (int i = 0; i < k; i++) { IPoint3 p = mv[i]; tu[i] = p.X; tv[i] = p.Y; } tf = m.MapFaces(1); }
        Dictionary<Kose, int> D = new Dictionary<Kose, int>();
        // kapalilik: konuma gore kaynatilmis kenarlar tam iki kez ve ters yonde
        Dictionary<string, int> pid = new Dictionary<string, int>(); int[] wid = new int[nv0];
        for (int i = 0; i < nv0; i++) { string key = Math.Round(W[i][0], 3).ToString("R", IC) + "," + Math.Round(W[i][1], 3).ToString("R", IC) + "," + Math.Round(W[i][2], 3).ToString("R", IC); int q; if (!pid.TryGetValue(key, out q)) { q = pid.Count; pid[key] = q; } wid[i] = q; }
        Dictionary<long, int> E = new Dictionary<long, int>();
        int[] cv = new int[3]; int[] sira = det < 0 ? new[] { 0, 2, 1 } : new[] { 0, 1, 2 };
        // 1. gecis: gecerli ucgenler, yuz normalleri, dunya uzayinda kose normalleri
        List<int> G = new List<int>(nf); double[] FN = new double[nf * 3], CN = new double[nf * 9], ON = new double[nf * 9], FL = new double[nf]; int[] VI = new int[nf * 3]; int uzak = 0;
        for (int f = 0; f < nf; f++)
        {
            IFace fc = yuzler[f]; for (int q = 0; q < 3; q++) VI[f * 3 + q] = (int)fc.GetVert(sira[q]);
            double[] a = W[VI[f * 3]], b = W[VI[f * 3 + 1]], c = W[VI[f * 3 + 2]]; double[] e1 = Fk(b, a), e2 = Fk(c, a), e3 = Fk(c, b); double[] fn = Cr(e1, e2); double fl = Uz(fn), en = Math.Max(Uz(e1), Math.Max(Uz(e2), Uz(e3)));
            // sifir alan: yukseklik (2*alan / en uzun kenar) 1e-5 cm altinda (0.1 mikron) ya da float'a yazinca iki kosesi birlesen
            bool sifir = !(en > 0) || fl / en < 1e-5;
            for (int q = 0; q < 3 && !sifir; q++) { double[] s1 = W[VI[f * 3 + q]], s2 = W[VI[f * 3 + (q + 1) % 3]]; if ((float)s1[0] == (float)s2[0] && (float)s1[1] == (float)s2[1] && (float)s1[2] == (float)s2[2]) sifir = true; }
            if (sifir) { n.Atlanan++; continue; }
            G.Add(f); FL[f] = fl; for (int i = 0; i < 3; i++) FN[f * 3 + i] = fn[i] / fl; uint smg = fc.SmGroup;
            for (int q = 0; q < 3; q++)
            {
                double[] rn = CizimNormali(m, sp, f, sira[q], VI[f * 3 + q], smg); double nx = 0, ny = 0, nz = 0; if (rn != null) { nx = rn[0]; ny = rn[1]; nz = rn[2]; } int oo = (f * 3 + q) * 3; ON[oo] = nx; ON[oo + 1] = ny; ON[oo + 2] = nz;
                double wx = (nx * c0[0] + ny * c1[0] + nz * c2[0]) * sg, wy = (nx * c0[1] + ny * c1[1] + nz * c2[1]) * sg, wz = (nx * c0[2] + ny * c1[2] + nz * c2[2]) * sg; double wl = Math.Sqrt(wx * wx + wy * wy + wz * wz);
                if (!(wl > 1e-9)) { wx = FN[f * 3]; wy = FN[f * 3 + 1]; wz = FN[f * 3 + 2]; wl = 1; if (rn != null) n.NSifir++; }
                int o = (f * 3 + q) * 3; CN[o] = wx / wl; CN[o + 1] = wy / wl; CN[o + 2] = wz / wl; double d = CN[o] * FN[f * 3] + CN[o + 1] * FN[f * 3 + 1] + CN[o + 2] * FN[f * 3 + 2]; if (d <= 0) n.Ters++; if (d < 0.5) uzak++;
            }
        }
        // Kaynaktaki sabit normalleri geometriyle celisen modeller: modelin koseleri sonradan dondurulmus/aynalanmis, sabit normaller eski
        // yonde kalmis. Once 48 eksen donusumunden (isaretli permutasyon) geometriye en iyi uyani normallere uygulanir; yine de tutmayan koseler (60 dereceden cok sapan) geometriden kurulur
        // (aci x alan agirlikli, 45 derece kirik kenar). Corona bu yuzeylerde bakisa gore kendi duzeltmesini yapiyor.
        if (sp != null && G.Count > 0 && uzak > 0.05 * 3 * G.Count)
        {
            int[][] kd = new[] { new[] { 0, 1, 2 }, new[] { 2, 1, 0 }, new[] { 1, 0, 2 }, new[] { 0, 2, 1 } }; // kose sirasi: yuz cevrilirken normal numaralari cevrilmemis olabilir
            int[][] per = new[] { new[] { 0, 1, 2 }, new[] { 0, 2, 1 }, new[] { 1, 0, 2 }, new[] { 1, 2, 0 }, new[] { 2, 0, 1 }, new[] { 2, 1, 0 } }; int eniyi = int.MaxValue; int[] pe = null, ke = null; double[] ise = null, EN = null;
            foreach (int[] kk in kd) foreach (int[] pp in per) for (int s = 0; s < 8; s++)
            {
                double[] iz = new[] { (s & 1) != 0 ? -1.0 : 1, (s & 2) != 0 ? -1.0 : 1, (s & 4) != 0 ? -1.0 : 1 }; int yu = 0; double[] T2 = new double[nf * 9];
                foreach (int f in G) { for (int q = 0; q < 3; q++) { int o = (f * 3 + q) * 3, ok = (f * 3 + kk[q]) * 3; double nx = iz[0] * ON[ok + pp[0]], ny = iz[1] * ON[ok + pp[1]], nz = iz[2] * ON[ok + pp[2]]; double wx = (nx * c0[0] + ny * c1[0] + nz * c2[0]) * sg, wy = (nx * c0[1] + ny * c1[1] + nz * c2[1]) * sg, wz = (nx * c0[2] + ny * c1[2] + nz * c2[2]) * sg, l = Math.Sqrt(wx * wx + wy * wy + wz * wz); if (l > 1e-9) { wx /= l; wy /= l; wz /= l; } T2[o] = wx; T2[o + 1] = wy; T2[o + 2] = wz; if (wx * FN[f * 3] + wy * FN[f * 3 + 1] + wz * FN[f * 3 + 2] < 0.7071) yu++; } if (yu >= eniyi) break; }
                if (yu < eniyi) { eniyi = yu; pe = pp; ke = kk; ise = iz; EN = T2; }
            }
            CN = EN; int kalan = 0; foreach (int f in G) for (int q = 0; q < 3; q++) { int o = (f * 3 + q) * 3; if (CN[o] * FN[f * 3] + CN[o + 1] * FN[f * 3 + 1] + CN[o + 2] * FN[f * 3 + 2] < 0.5) kalan++; }
            n.Donus = (ise[0] < 0 ? "-" : "+") + "xyz"[pe[0]] + (ise[1] < 0 ? "-" : "+") + "xyz"[pe[1]] + (ise[2] < 0 ? "-" : "+") + "xyz"[pe[2]] + " kose" + ke[0] + ke[1] + ke[2] + " " + uzak + ">" + kalan + "/" + 3 * G.Count; uzak = kalan;
        }
        if (sp != null && G.Count > 0 && uzak > 0.05 * 3 * G.Count)
        {
            n.Yeniden = true; List<int>[] kom = new List<int>[pid.Count]; foreach (int f in G) for (int q = 0; q < 3; q++) { int w0 = wid[VI[f * 3 + q]]; if (kom[w0] == null) kom[w0] = new List<int>(); kom[w0].Add(f * 3 + q); }
            foreach (int f in G) for (int q = 0; q < 3; q++)
            {
                { int o1 = (f * 3 + q) * 3; if (CN[o1] * FN[f * 3] + CN[o1 + 1] * FN[f * 3 + 1] + CN[o1 + 2] * FN[f * 3 + 2] >= 0.5) continue; } // tutan koseler kaynaktaki gibi kalir
                double x = 0, y = 0, z = 0; foreach (int k in kom[wid[VI[f * 3 + q]]]) { int h = k / 3, r = k % 3; if (FN[h * 3] * FN[f * 3] + FN[h * 3 + 1] * FN[f * 3 + 1] + FN[h * 3 + 2] * FN[f * 3 + 2] < 0.7071) continue; double[] a = W[VI[k]], b = W[VI[h * 3 + (r + 1) % 3]], c = W[VI[h * 3 + (r + 2) % 3]]; double[] e1 = Fk(b, a), e2 = Fk(c, a); double w = Math.Acos(Math.Max(-1, Math.Min(1, Nk(e1, e2) / (Uz(e1) * Uz(e2))))) * FL[h]; x += FN[h * 3] * w; y += FN[h * 3 + 1] * w; z += FN[h * 3 + 2] * w; }
                double l = Math.Sqrt(x * x + y * y + z * z); int o = (f * 3 + q) * 3; if (l > 1e-9) { CN[o] = x / l; CN[o + 1] = y / l; CN[o + 2] = z / l; } else for (int i = 0; i < 3; i++) CN[o + i] = FN[f * 3 + i];
            }
        }
        // 2. gecis: kalan tek tuk ters koseler yuzun ufkunun biraz ustune cekilir, sonra yazilir
        foreach (int f in G)
        {
            double[] a = W[VI[f * 3]], b = W[VI[f * 3 + 1]], c = W[VI[f * 3 + 2]]; double[] fn = new[] { FN[f * 3], FN[f * 3 + 1], FN[f * 3 + 2] }; double fl = FL[f]; n.Alan += fl * 0.5;
            int gm = mi[(int)(m.GetFaceMtlIndex(f) % mi.Length)]; if (gm < 0) return "MALZEMESIZ ALT " + f; int w0; n.Mal.TryGetValue(gm, out w0); n.Mal[gm] = w0 + 1;
            ITVFace tvf = uvv ? tf[f] : null;
            for (int q = 0; q < 3; q++)
            {
                double[] p = W[VI[f * 3 + q]]; int o = (f * 3 + q) * 3; double wx = CN[o], wy = CN[o + 1], wz = CN[o + 2], d = wx * fn[0] + wy * fn[1] + wz * fn[2];
                if (d < 0.02) { n.Cekilen++; double k0 = 0.05 - d; wx += fn[0] * k0; wy += fn[1] * k0; wz += fn[2] * k0; double l = Math.Sqrt(wx * wx + wy * wy + wz * wz); if (d < -0.95 || l < 0.05) { wx = fn[0]; wy = fn[1]; wz = fn[2]; l = 1; } wx /= l; wy /= l; wz /= l; }
                Kose k = new Kose { X = (float)p[0] + 0f, Y = (float)p[1] + 0f, Z = (float)p[2] + 0f, Nx = (float)wx + 0f, Ny = (float)wy + 0f, Nz = (float)wz + 0f, M = gm };
                if (uvv) { int ti = (int)tvf.GetTVert(sira[q]); k.U = tu[ti] + 0f; k.V = tv[ti] + 0f; }
                int id;
                if (!D.TryGetValue(k, out id))
                {
                    id = VT++; D[k] = id; fK.Write(k.X); fK.Write(k.Y); fK.Write(k.Z); fN.Write(k.Nx); fN.Write(k.Ny); fN.Write(k.Nz); fU.Write(k.U); fU.Write(k.V);
                    if (k.X < n.Mn[0]) n.Mn[0] = k.X; if (k.Y < n.Mn[1]) n.Mn[1] = k.Y; if (k.Z < n.Mn[2]) n.Mn[2] = k.Z; if (k.X > n.Mx[0]) n.Mx[0] = k.X; if (k.Y > n.Mx[1]) n.Mx[1] = k.Y; if (k.Z > n.Mx[2]) n.Mx[2] = k.Z;
                }
                cv[q] = id;
            }
            fT.Write((uint)cv[0]); fT.Write((uint)cv[1]); fT.Write((uint)cv[2]); fM.Write((ushort)gm); TT++;
            for (int q = 0; q < 3; q++) { int s = wid[VI[f * 3 + q]], u = wid[VI[f * 3 + (q + 1) % 3]]; if (s == u) continue; long key = s < u ? ((long)s << 32) | (uint)u : ((long)u << 32) | (uint)s; int ev; E.TryGetValue(key, out ev); E[key] = ev + (s < u ? 0x10001 : 0x10000 - 1); }
            // oda payi: ucgen uzerine ~20 cm aralikla dagitilmis noktalardan normal yonunde 4 cm otedeki oda, alan agirlikli
            int bo = Math.Max(1, Math.Min(64, (int)Math.Ceiling(Math.Max(Uz(Fk(b, a)), Math.Max(Uz(Fk(c, a)), Uz(Fk(c, b)))) / 20)));
            for (int i = 0; i < bo; i++) for (int k = 0; k < bo - i; k++) for (int y2 = 0; y2 < 2; y2++)
            {
                if (y2 == 1 && k == bo - i - 1) continue; double u = (i + (y2 == 0 ? 1 : 2) / 3.0) / bo, v = (k + (y2 == 0 ? 1 : 2) / 3.0) / bo, w1 = 1 - u - v;
                int od = OdaBul(a[0] * w1 + b[0] * u + c[0] * v + fn[0] * 4, a[1] * w1 + b[1] * u + c[1] * v + fn[1] * 4, a[2] * w1 + b[2] * u + c[2] * v + fn[2] * 4); if (od >= 0) n.Pay[od] += fl * 0.5 / (bo * bo);
            }
        }
        // deger: ust 16 bit sayi, alt kisim yon toplami (0 = dengeli)
        n.Kapali = E.Count > 0; foreach (int v in E.Values) if (v != 0x20000) { n.Kapali = false; break; }
        n.VSay = VT - n.VIlk; n.TSay = TT - n.TIlk; if (n.TSay == 0) return "BOS";
        OdaAta(n); L.Add(n); return "OK";
    }
    static string ClassName_(this IObject o) { string s = ""; try { o.GetClassName(ref s, false); } catch { s = o.GetType().Name; } return s; }

    static int OdaBul(double x, double y, double z) { for (int i = 0; i < Odalar.Count; i++) { if (z < Odalar[i].ZAlt - 5 || z > Odalar[i].ZUst + 5) continue; foreach (double[] r in Odalar[i].R) if (x >= r[0] && x <= r[2] && y >= r[1] && y <= r[3]) return i; } return -1; }
    static double OdaUzak(int i, double x, double y) { double d = 1e30; foreach (double[] r in Odalar[i].R) { double dx = Math.Max(Math.Max(r[0] - x, 0), x - r[2]), dy = Math.Max(Math.Max(r[1] - y, 0), y - r[3]); d = Math.Min(d, Math.Sqrt(dx * dx + dy * dy)); } return d; }
    static void OdaAta(Nesne n)
    {
        if (n.Dis) { n.Oda = "genel"; return; }
        double top = 0; int en = -1; for (int i = 0; i < n.Pay.Length; i++) { top += n.Pay[i]; if (en < 0 || n.Pay[i] > n.Pay[en]) en = i; }
        double cx = (n.Mn[0] + n.Mx[0]) / 2, cy = (n.Mn[1] + n.Mx[1]) / 2, cz = (n.Mn[2] + n.Mx[2]) / 2, buyuk = Math.Max(n.Mx[0] - n.Mn[0], n.Mx[1] - n.Mn[1]); int mer = OdaBul(cx, cy, cz);
        // buyuk yapi ogeleri: gorunen yuzey payina gore; tek odada %80 yoksa genel
        if (buyuk > 90 && top > 0) { n.Oda = n.Pay[en] >= 0.8 * top ? Odalar[en].Ad : "genel"; return; }
        if (mer >= 0) { n.Oda = Odalar[mer].Ad; return; }
        if (top > 0) { n.Oda = Odalar[en].Ad; return; }
        int y = 0; for (int i = 1; i < Odalar.Count; i++) if (OdaUzak(i, cx, cy) < OdaUzak(y, cx, cy)) y = i;
        n.Oda = OdaUzak(y, cx, cy) < 80 ? Odalar[y].Ad : "genel";
    }

    static void Tasi(string ad) { string y = Path.Combine(Dir, ad); if (File.Exists(y)) File.Delete(y); File.Move(y + ".yeni", y); }
    static string S(string s) { return "\"" + s.Replace("\\", "\\\\").Replace("\"", "\\\"") + "\""; }
    static string N(double d) { return Math.Round(d, 5).ToString("0.#####", IC); }
    static string V(double[] a) { StringBuilder b = new StringBuilder("["); for (int i = 0; i < a.Length; i++) { if (i > 0) b.Append(','); b.Append(N(a[i])); } return b.Append(']').ToString(); }

    // parcaDosya: MAXScript'in yazdigi "malzemeler", "kameralar", "isiklar", "dokular", "atlananlar" alanlari (JSON metni, bas/son ayracsiz)
    public static string Bitir(string parcaDosya, string kaynak)
    {
        Kapat(); StringBuilder b = new StringBuilder(); int at = 0, ts = 0, ns = 0, kp = 0, ck = 0, yn = 0; foreach (Nesne n in L) { at += n.Atlanan; ck += n.Cekilen; if (n.Yeniden) yn++; ts += n.Ters; ns += n.NSifir; if (n.Kapali) kp++; }
        b.Append("{\n\"bilgi\":{\"kaynak\":").Append(S(kaynak)).Append(",\"tarih\":").Append(S(DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss"))).Append(",\"birim\":\"cm\",\"eksen\":\"x dogu, y kuzey, z yukari\",\"vertex\":" + VT + ",\"ucgen\":" + TT + ",\"nesne\":" + L.Count + ",\"atlananSifirAlan\":" + at + ",\"kaynaktaTersNormalKose\":" + ts + ",\"cekilenKose\":" + ck + ",\"normaliYenidenKurulan\":" + yn + ",\"sifirNormalKose\":" + ns + ",\"kapaliNesne\":" + kp + "},\n");
        b.Append("\"nesneler\":[\n");
        for (int i = 0; i < L.Count; i++)
        {
            Nesne n = L[i]; double top = 0; foreach (double p in n.Pay) top += p; StringBuilder pay = new StringBuilder(); if (top > 0) for (int k = 0; k < n.Pay.Length; k++) if (n.Pay[k] / top >= 0.005) { if (pay.Length > 0) pay.Append(','); pay.Append(S(Odalar[k].Ad)).Append(':').Append(N(Math.Round(n.Pay[k] / top, 3))); }
            StringBuilder mm = new StringBuilder(); foreach (int k in n.Mal.Keys) { if (mm.Length > 0) mm.Append(','); mm.Append(k); }
            b.Append("{\"ad\":" + S(n.Ad) + ",\"oda\":" + S(n.Oda) + ",\"vIlk\":" + n.VIlk + ",\"vSay\":" + n.VSay + ",\"tIlk\":" + n.TIlk + ",\"tSay\":" + n.TSay + ",\"min\":" + V(n.Mn) + ",\"max\":" + V(n.Mx) + ",\"grup\":" + (n.Grup.Length > 0 ? S(n.Grup) : "null") + ",\"disari\":" + (n.Dis ? "true" : "false") + ",\"malzemeler\":[" + mm + "],\"kapali\":" + (n.Kapali ? "true" : "false") + ",\"uvVar\":" + (n.UvVar ? "true" : "false") + ",\"alan\":" + N(Math.Round(n.Alan, 2)) + ",\"katman\":" + S(n.Katman) + ",\"sinif\":" + S(n.Kaynak) + ",\"hamYuz\":" + n.HamYuz + ",\"atlanan\":" + n.Atlanan + ",\"tersKose\":" + n.Ters + ",\"cekilenKose\":" + n.Cekilen + ",\"acikNormal\":" + (n.AcikNormal ? "true" : "false") + ",\"normalYeniden\":" + (n.Yeniden ? "true" : "false") + ",\"normalDonusu\":" + (n.Donus == null ? "null" : S(n.Donus)) + ",\"odaPay\":{" + pay + "}}" + (i < L.Count - 1 ? "," : "") + "\n");
        }
        b.Append("],\n").Append(File.ReadAllText(parcaDosya, Encoding.UTF8).Trim()).Append(",\n\"odalar\":[\n");
        for (int i = 0; i < Odalar.Count; i++) { Oda o = Odalar[i]; b.Append("{\"ad\":" + S(o.Ad) + ",\"no\":" + o.No + ",\"zAlt\":" + N(o.ZAlt) + ",\"zUst\":" + N(o.ZUst) + ",\"dikdortgenler\":["); for (int k = 0; k < o.R.Count; k++) { if (k > 0) b.Append(','); b.Append(V(o.R[k])); } b.Append("]}" + (i < Odalar.Count - 1 ? "," : "") + "\n"); }
        b.Append("]\n}\n"); if (L.Count == 0) return "HATA hic nesne yok";
        File.WriteAllText(Path.Combine(Dir, "sahne.json.yeni"), b.ToString(), new UTF8Encoding(false));
        foreach (string ad in Dosyalar) Tasi(ad); Tasi("sahne.json");
        return "grubu bulunamayan kose " + BulunamayanGrup + " | vertex " + VT + " ucgen " + TT + " nesne " + L.Count + " sifir alan " + at + " ters normalli kose " + ts + " sifir normalli kose " + ns + " | normali yeniden kurulan nesne " + yn + ", cekilen kose " + ck + " kapali " + kp;
    }
}