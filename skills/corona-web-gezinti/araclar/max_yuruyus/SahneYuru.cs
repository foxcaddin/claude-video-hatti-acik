// Sahnede_Yuru.ms icin: tus/fare okuma, carpisma haritasi, proje.json okuma. Arac ilk calistiginda Windows'un csc.exe'si ile derlenir (C# 5, yalniz mscorlib).
// Yalniz 3ds Max'in kendi is parcacigini dinler; arac kapaliyken hicbir sey yapmaz, hicbir sey kaydetmez.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;

public static class SahneYuru
{
    delegate IntPtr Kanca(int kod, IntPtr w, IntPtr l);
    [StructLayout(LayoutKind.Sequential)] struct Nokta { public int X, Y; }
    [StructLayout(LayoutKind.Sequential)] struct FareBilgi { public Nokta P; public IntPtr Pencere; public uint Yer; public IntPtr Ek; }
    [DllImport("user32.dll")] static extern IntPtr SetWindowsHookEx(int tur, Kanca k, IntPtr mod, uint isParcacigi);
    [DllImport("user32.dll")] static extern bool UnhookWindowsHookEx(IntPtr h);
    [DllImport("user32.dll")] static extern IntPtr CallNextHookEx(IntPtr h, int kod, IntPtr w, IntPtr l);
    [DllImport("user32.dll")] static extern short GetAsyncKeyState(int tus);
    [DllImport("user32.dll")] static extern short GetKeyState(int tus);
    [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr p, out uint surec);
    [DllImport("user32.dll")] static extern bool SetCursorPos(int x, int y);
    [DllImport("kernel32.dll")] static extern uint GetCurrentThreadId();
    [DllImport("kernel32.dll")] static extern uint GetCurrentProcessId();

    static readonly Kanca tusK = TusKanca, fareK = FareKanca, kuyrukK = KuyrukKanca;
    static IntPtr hTus = IntPtr.Zero, hFare = IntPtr.Zero, hKuyruk = IntPtr.Zero;
    static bool bakis; static Nokta bas; static int fx, fy;
    static readonly bool[] yut = new bool[256], deneme = new bool[256], vuruldu = new bool[256];

    static SahneYuru()
    {
        foreach (int t in new int[] { 8, 27, 32, 33, 34, 36, 37, 38, 39, 40, 46 }) yut[t] = true;
        for (int t = 48; t <= 57; t++) yut[t] = true; // rakamlar
        for (int t = 65; t <= 90; t++) yut[t] = true; // harfler
    }

    public static void Basla()
    {
        Bitir();
        uint t = GetCurrentThreadId();
        hTus = SetWindowsHookEx(2, tusK, IntPtr.Zero, t);
        hFare = SetWindowsHookEx(7, fareK, IntPtr.Zero, t);
        hKuyruk = SetWindowsHookEx(3, kuyrukK, IntPtr.Zero, t);
    }

    public static void Bitir()
    {
        if (hTus != IntPtr.Zero) { UnhookWindowsHookEx(hTus); hTus = IntPtr.Zero; }
        if (hFare != IntPtr.Zero) { UnhookWindowsHookEx(hFare); hFare = IntPtr.Zero; }
        if (hKuyruk != IntPtr.Zero) { UnhookWindowsHookEx(hKuyruk); hKuyruk = IntPtr.Zero; }
        bakis = false; fx = fy = 0; Array.Clear(deneme, 0, 256); Array.Clear(vuruldu, 0, 256);
    }

    static IntPtr TusKanca(int kod, IntPtr w, IntPtr l)
    {
        int t = (int)((long)w & 0xff);
        // Ctrl ya da Alt basiliysa Max'in kendi kisayollari (Ctrl+S gibi) calismaya devam eder
        if (kod >= 0 && yut[t] && GetKeyState(17) >= 0 && GetKeyState(18) >= 0)
        {
            if (((long)l & 0x80000000L) == 0) Vur(t);
            return (IntPtr)1;
        }
        return CallNextHookEx(hTus, kod, w, l);
    }

    // Esc, Home ve oda rakamlari: cok kisa basislar da kacmasin diye akilda tutulur
    static void Vur(int t) { if (t == 27 || t == 36 || (t >= 48 && t <= 57)) vuruldu[t] = true; }

    // pencere kuyruguna dusen tus iletileri de Max kisayollarina ulasmadan bosaltilir
    static IntPtr KuyrukKanca(int kod, IntPtr w, IntPtr l)
    {
        if (kod >= 0)
        {
            int m = Marshal.ReadInt32(l, IntPtr.Size), t = (int)((long)Marshal.ReadIntPtr(l, 2 * IntPtr.Size) & 0xff);
            if (m == 0x100 && yut[t] && GetKeyState(17) >= 0 && GetKeyState(18) >= 0) { Vur(t); Marshal.WriteInt32(l, IntPtr.Size, 0); }
        }
        return CallNextHookEx(hKuyruk, kod, w, l);
    }

    static IntPtr FareKanca(int kod, IntPtr w, IntPtr l)
    {
        if (kod < 0) return CallNextHookEx(hFare, kod, w, l);
        int m = (int)(long)w;
        if (m == 0x204) // sag tus basildi: bakis baslar, menu acilmaz
        {
            if (kod == 0) { bakis = true; bas = ((FareBilgi)Marshal.PtrToStructure(l, typeof(FareBilgi))).P; }
            return (IntPtr)1;
        }
        if (m == 0x205 && bakis) { if (kod == 0) bakis = false; return (IntPtr)1; }
        if (m == 0x200 && bakis)
        {
            if (kod == 0)
            {
                Nokta p = ((FareBilgi)Marshal.PtrToStructure(l, typeof(FareBilgi))).P;
                int dx = p.X - bas.X, dy = p.Y - bas.Y;
                if (dx != 0 || dy != 0) { fx += dx; fy += dy; SetCursorPos(bas.X, bas.Y); }
            }
            return (IntPtr)1;
        }
        return CallNextHookEx(hFare, kod, w, l);
    }

    public static bool Onde()
    {
        uint s; GetWindowThreadProcessId(GetForegroundWindow(), out s); return s == GetCurrentProcessId();
    }
    public static bool Tus(int t) { t &= 255; if (vuruldu[t]) { vuruldu[t] = false; return true; } return deneme[t] || (hTus != IntPtr.Zero && (GetAsyncKeyState(t) & 0x8000) != 0 && Onde()); }
    public static void Dene(int t, bool basili) { deneme[t & 255] = basili; }
    public static int FareX() { int v = fx; fx = 0; return v; }
    public static int FareY() { int v = fy; fy = 0; return v; }

    // ---- carpisma haritasi: zeminden 12-185 cm arasindaki her sey hucrelere islenir. Dosya bicimi <Kok>\veri\engel_haritasi.bin ile ayni
    static double x0, y0, hucre = 4; static int nx, ny; static byte[] ham, kapali;

    // ucgen dosyasi: 9 float (x y z, x y z, x y z) art arda
    public static int HaritaKur(string ucgenler, string cikti, double ax, double ay, double bx, double by, double zAlt, double zUst, double hucreBoy)
    {
        hucre = hucreBoy; x0 = ax; y0 = ay; nx = (int)Math.Ceiling((bx - ax) / hucre); ny = (int)Math.Ceiling((by - ay) / hucre); ham = new byte[nx * ny];
        byte[] b = File.ReadAllBytes(ucgenler); int n = b.Length / 36; float[] f = new float[n * 9]; Buffer.BlockCopy(b, 0, f, 0, n * 36);
        for (int i = 0; i < n; i++)
        {
            List<double[]> p = new List<double[]>();
            for (int k = 0; k < 3; k++) p.Add(new double[] { f[i * 9 + k * 3], f[i * 9 + k * 3 + 1], f[i * 9 + k * 3 + 2] });
            p = Kes(Kes(p, zAlt, 1), -zUst, -1); // zAlt eksi olabilir (zemin sifirin altinda)
            for (int k = 1; k + 1 < p.Count; k++) Isle(p[0], p[k], p[k + 1]);
        }
        using (BinaryWriter w = new BinaryWriter(File.Create(cikti))) { w.Write(x0); w.Write(y0); w.Write(hucre); w.Write(nx); w.Write(ny); w.Write(ham); }
        return n;
    }

    static List<double[]> Kes(List<double[]> p, double sinir, int yon)
    {
        List<double[]> r = new List<double[]>();
        for (int i = 0; i < p.Count; i++)
        {
            double[] a = p[i], b = p[(i + 1) % p.Count]; double da = a[2] * yon - sinir, db = b[2] * yon - sinir;
            if (da >= 0) r.Add(a);
            if ((da >= 0) != (db >= 0)) { double t = da / (da - db); r.Add(new double[] { a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), a[2] + t * (b[2] - a[2]) }); }
        }
        return r;
    }

    static void Isle(double[] a, double[] b, double[] c)
    {
        double ab = Uz(a, b), bc = Uz(b, c), ca = Uz(c, a), enb = Math.Max(ab, Math.Max(bc, ca));
        int n = Math.Max(1, (int)Math.Ceiling(enb / (hucre * 0.5)));
        for (int i = 0; i <= n; i++) for (int j = 0; j <= n - i; j++)
        {
            double u = (double)i / n, v = (double)j / n, w = 1 - u - v;
            int cx = (int)Math.Floor((a[0] * w + b[0] * u + c[0] * v - x0) / hucre), cy = (int)Math.Floor((a[1] * w + b[1] * u + c[1] * v - y0) / hucre);
            if (cx >= 0 && cy >= 0 && cx < nx && cy < ny) ham[cy * nx + cx] = 1;
        }
    }
    static double Uz(double[] a, double[] b) { double x = a[0] - b[0], y = a[1] - b[1]; return Math.Sqrt(x * x + y * y); }

    // olcek: dosyadaki birimden sahne birimine (cm haritasi, metre sahnesi: 0.01)
    public static bool HaritaYukle(string dosya, double yaricap, double olcek)
    {
        if (!File.Exists(dosya)) return false;
        using (BinaryReader r = new BinaryReader(File.OpenRead(dosya))) { x0 = r.ReadDouble(); y0 = r.ReadDouble(); hucre = r.ReadDouble(); x0 *= olcek; y0 *= olcek; hucre *= olcek; nx = r.ReadInt32(); ny = r.ReadInt32(); ham = r.ReadBytes(nx * ny); }
        kapali = new byte[nx * ny]; int d = (int)Math.Ceiling(yaricap / hucre);
        for (int y = 0; y < ny; y++) for (int x = 0; x < nx; x++) if (ham[y * nx + x] != 0)
            for (int j = -d; j <= d; j++) for (int i = -d; i <= d; i++)
                if ((i * i + j * j) * hucre * hucre <= yaricap * yaricap) { int X = x + i, Y = y + j; if (X >= 0 && Y >= 0 && X < nx && Y < ny) kapali[Y * nx + X] = 1; }
        CepleriKapat(15 * yaricap * yaricap); return true;
    }
    // esyalarin arasindaki kucuk bosluklar (20 cm yaricapta 0,6 m2'den az) kapatilir: dolu bir baslangic noktasi oraya kayip sikismasin
    static void CepleriKapat(double enAz)
    {
        int[] no = new int[kapali.Length]; List<int> boy = new List<int>(); boy.Add(0); Stack<int> s = new Stack<int>(); int enb = 0;
        for (int i = 0; i < no.Length; i++) if (kapali[i] == 0 && no[i] == 0)
        {
            int k = boy.Count, n = 0; no[i] = k; s.Push(i);
            while (s.Count > 0) { int q = s.Pop(), x = q % nx; n++; if (x > 0) Ek(q - 1, k, no, s); if (x < nx - 1) Ek(q + 1, k, no, s); if (q >= nx) Ek(q - nx, k, no, s); if (q < no.Length - nx) Ek(q + nx, k, no, s); }
            boy.Add(n); if (n > enb) enb = n;
        }
        for (int i = 0; i < no.Length; i++) if (no[i] != 0 && boy[no[i]] < enb && boy[no[i]] * hucre * hucre < enAz) kapali[i] = 1;
    }
    static void Ek(int q, int k, int[] no, Stack<int> s) { if (kapali[q] == 0 && no[q] == 0) { no[q] = k; s.Push(q); } }

    public static bool Bos(double x, double y)
    {
        if (kapali == null) return true;
        int cx = (int)Math.Floor((x - x0) / hucre), cy = (int)Math.Floor((y - y0) / hucre);
        return cx >= 0 && cy >= 0 && cx < nx && cy < ny && kapali[cy * nx + cx] == 0;
    }

    // verilen noktaya en yakin bos hucre (SonX, SonY)
    public static void EnYakinBos(double x, double y)
    {
        sonX = x; sonY = y; if (Bos(x, y)) return;
        double enIyi = double.MaxValue;
        for (int cy = 0; cy < ny; cy++) for (int cx = 0; cx < nx; cx++) if (kapali[cy * nx + cx] == 0)
        {
            double hx = x0 + (cx + 0.5) * hucre, hy = y0 + (cy + 0.5) * hucre, d = (hx - x) * (hx - x) + (hy - y) * (hy - y);
            if (d < enIyi) { enIyi = d; sonX = hx; sonY = hy; }
        }
    }

    // kucuk adimlarla ilerler; engele carpinca duvar boyunca kayar. Baslangic engelin icindeyse disari cikisa izin verir.
    static double sonX, sonY;
    public static double SonX() { return sonX; }
    public static double SonY() { return sonY; }
    public static void Ilerle(double x, double y, double dx, double dy)
    {
        double u = Math.Sqrt(dx * dx + dy * dy); int n = Math.Max(1, (int)Math.Ceiling(u / (hucre * 0.5))); double sx = dx / n, sy = dy / n; bool icerde = !Bos(x, y);
        for (int i = 0; i < n; i++)
        {
            if (icerde) { x += sx; y += sy; if (Bos(x, y)) icerde = false; continue; }
            if (Bos(x + sx, y + sy)) { x += sx; y += sy; }
            else if (Math.Abs(sx) >= Math.Abs(sy)) { if (Bos(x + sx, y)) x += sx; else if (Bos(x, y + sy)) y += sy; }
            else { if (Bos(x, y + sy)) y += sy; else if (Bos(x + sx, y)) x += sx; }
        }
        sonX = x; sonY = y;
    }
    // engele en uzak yer: dik = x1,y1,x2,y2 dortluleri (bos: her yer). Donen: x, y, aciklik; yer yoksa bos dizi
    public static double[] EnAcik(double[] dik)
    {
        if (ham == null) return new double[0]; int[] u = new int[nx * ny]; for (int k = 0; k < u.Length; k++) u[k] = ham[k] != 0 ? 0 : 1 << 20;
        for (int y = 0; y < ny; y++) for (int x = 0; x < nx; x++) { int k = y * nx + x; if (x > 0) u[k] = Math.Min(u[k], u[k - 1] + 5); if (y > 0) { u[k] = Math.Min(u[k], u[k - nx] + 5); if (x > 0) u[k] = Math.Min(u[k], u[k - nx - 1] + 7); if (x < nx - 1) u[k] = Math.Min(u[k], u[k - nx + 1] + 7); } }
        for (int y = ny - 1; y >= 0; y--) for (int x = nx - 1; x >= 0; x--) { int k = y * nx + x; if (x < nx - 1) u[k] = Math.Min(u[k], u[k + 1] + 5); if (y < ny - 1) { u[k] = Math.Min(u[k], u[k + nx] + 5); if (x > 0) u[k] = Math.Min(u[k], u[k + nx - 1] + 7); if (x < nx - 1) u[k] = Math.Min(u[k], u[k + nx + 1] + 7); } }
        int en = 0; double sx = 0, sy = 0;
        for (int y = 0; y < ny; y++) for (int x = 0; x < nx; x++) { double wx = x0 + (x + 0.5) * hucre, wy = y0 + (y + 0.5) * hucre; bool ic = dik.Length < 4; for (int d = 0; d + 3 < dik.Length && !ic; d += 4) ic = wx >= dik[d] && wx <= dik[d + 2] && wy >= dik[d + 1] && wy <= dik[d + 3]; if (ic && u[y * nx + x] > en) { en = u[y * nx + x]; sx = wx; sy = wy; } }
        return en == 0 ? new double[0] : new double[] { sx, sy, en * hucre / 5.0 };
    }
    // bakis yonu (derece, 0 kuzey, + dogu): 24 yonden en uzun bos yol
    public static double EnUzunYon(double x, double y)
    {
        double en = -1, yon = 0; for (int i = 0; i < 24; i++) { double a = i * Math.PI / 12, u = 0; while (u < hucre * 500 && Bos(x + Math.Sin(a) * u, y + Math.Cos(a) * u)) u += hucre; if (u > en) { en = u; yon = i * 15; } } return yon;
    }
    // verilen noktadan yuruyerek ulasilan alan (hucre sayisi) ve oteki noktalara varis: 1/0 dizisi. Denetim icin
    public static int[] Ulasim(double[] nokta)
    {
        int[] r = new int[nokta.Length / 2 + 1]; if (kapali == null || nokta.Length < 2) return r; byte[] g = new byte[nx * ny]; Stack<int> s = new Stack<int>(); EnYakinBos(nokta[0], nokta[1]); int k0 = Hu(sonX, sonY); if (k0 < 0) return r; g[k0] = 1; s.Push(k0);
        while (s.Count > 0) { int k = s.Pop(), x = k % nx, y = k / nx; r[0]++; if (x > 0 && g[k - 1] == 0 && kapali[k - 1] == 0) { g[k - 1] = 1; s.Push(k - 1); } if (x < nx - 1 && g[k + 1] == 0 && kapali[k + 1] == 0) { g[k + 1] = 1; s.Push(k + 1); } if (y > 0 && g[k - nx] == 0 && kapali[k - nx] == 0) { g[k - nx] = 1; s.Push(k - nx); } if (y < ny - 1 && g[k + nx] == 0 && kapali[k + nx] == 0) { g[k + nx] = 1; s.Push(k + nx); } }
        for (int i = 0; i + 1 < nokta.Length; i += 2) { EnYakinBos(nokta[i], nokta[i + 1]); int k = Hu(sonX, sonY); r[i / 2 + 1] = k >= 0 && g[k] != 0 ? 1 : 0; } return r;
    }
    static int Hu(double x, double y) { int cx = (int)Math.Floor((x - x0) / hucre), cy = (int)Math.Floor((y - y0) / hucre); return cx >= 0 && cy >= 0 && cx < nx && cy < ny ? cy * nx + cx : -1; }
    public static bool DahaYeni(string a, string b) { return File.Exists(a) && (!File.Exists(b) || File.GetLastWriteTimeUtc(a) > File.GetLastWriteTimeUtc(b)); }

    // ---- proje.json: odalar ve icinden gecilenler
    static object kok;
    public static string ProjeOku(string dosya) { try { mt = File.ReadAllText(dosya); im = 0; kok = Deger(); return kok is Dictionary<string, object> ? "" : "nesne degil"; } catch (Exception e) { kok = null; return e.Message; } }
    static object Al(object o, string ad) { Dictionary<string, object> d = o as Dictionary<string, object>; object v; return d != null && d.TryGetValue(ad, out v) ? v : null; }
    static double Say(object o, double yoksa) { return o is double ? (double)o : yoksa; }
    public static int OdaSay() { List<object> l = Al(kok, "odalar") as List<object>; return l == null ? 0 : l.Count; }
    static object Oda(int i) { return ((List<object>)Al(kok, "odalar"))[i]; }
    public static string OdaAdi(int i) { return (Al(Oda(i), "ad") as string) ?? ("Oda " + (i + 1)); }
    public static double[] OdaSayi(int i) { return new double[] { Say(Al(Oda(i), "no"), i + 1), Say(Al(Oda(i), "zAlt"), 0) }; }
    public static double[] OdaDik(int i) { List<double> r = new List<double>(); List<object> l = Al(Oda(i), "dikdortgenler") as List<object>; if (l != null) foreach (object d in l) { List<object> q = d as List<object>; if (q != null && q.Count == 4) foreach (object v in q) r.Add(Say(v, 0)); } return r.ToArray(); }
    public static double[] OdaBas(int i) { List<object> l = Al(Oda(i), "baslangic") as List<object>; return l == null || l.Count < 2 ? new double[0] : new double[] { Say(l[0], 0), Say(l[1], 0), l.Count > 2 ? Say(l[2], 0) : 0 }; }
    public static string[] Desenler(string ad) { List<string> r = new List<string>(); List<object> l = Al(kok, ad) as List<object>; if (l != null) foreach (object v in l) if (v is string) r.Add((string)v); return r.ToArray(); }
    static string mt; static int im;
    static void Bosluk() { while (im < mt.Length && (char.IsWhiteSpace(mt[im]) || mt[im] == '\uFEFF')) im++; }
    static object Deger()
    {
        Bosluk(); char c = mt[im];
        if (c == '{') { Dictionary<string, object> d = new Dictionary<string, object>(); im++; Bosluk(); if (mt[im] == '}') { im++; return d; } for (;;) { Bosluk(); string ad = Yazi(); Bosluk(); if (mt[im++] != ':') throw new FormatException(": bekleniyordu, yer " + im); d[ad] = Deger(); Bosluk(); char s = mt[im++]; if (s == '}') return d; if (s != ',') throw new FormatException(", bekleniyordu, yer " + im); } }
        if (c == '[') { List<object> l = new List<object>(); im++; Bosluk(); if (mt[im] == ']') { im++; return l; } for (;;) { l.Add(Deger()); Bosluk(); char s = mt[im++]; if (s == ']') return l; if (s != ',') throw new FormatException(", bekleniyordu, yer " + im); } }
        if (c == '"') return Yazi(); int b = im; while (im < mt.Length && ",]} \t\r\n".IndexOf(mt[im]) < 0) im++; string q = mt.Substring(b, im - b);
        if (q == "true") return true; if (q == "false") return false; if (q == "null") return null; return double.Parse(q, NumberStyles.Float, CultureInfo.InvariantCulture);
    }
    static string Yazi()
    {
        if (mt[im] != '"') throw new FormatException("tirnak bekleniyordu, yer " + im); im++; System.Text.StringBuilder s = new System.Text.StringBuilder();
        while (mt[im] != '"') { char c = mt[im++]; if (c != '\\') { s.Append(c); continue; } c = mt[im++]; if (c == 'u') { s.Append((char)int.Parse(mt.Substring(im, 4), NumberStyles.HexNumber)); im += 4; } else s.Append(c == 'n' ? '\n' : c == 't' ? '\t' : c == 'r' ? '\r' : c == 'b' ? '\b' : c == 'f' ? '\f' : c); }
        im++; return s.ToString();
    }
}
