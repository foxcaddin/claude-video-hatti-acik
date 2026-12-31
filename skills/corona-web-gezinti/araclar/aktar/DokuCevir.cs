// Texture copy with another gamma: out = (in ^ from) ^ (1 / to), 8 bit PNG without a gamma chunk, alpha unchanged. Called by aktar.ps1 for bitmaps whose gamma in 3ds Max is not
// the one that the readers of ham\doku assume (2.2 colour, 1.0 data). Formats that .NET cannot open (exr, tga, psd ...) come through oiiotool first; values above 1 are cut there. C# 5.
using System; using System.Drawing; using System.Drawing.Imaging; using System.Runtime.InteropServices;
public static class DokuCevir {
    public static void Cevir(string girdi, string cikti, double kaynakGama, double hedefGama) {
        byte[] lut = new byte[256]; for (int i = 0; i < 256; i++) lut[i] = (byte)Math.Round(255 * Math.Pow(Math.Pow(i / 255.0, kaynakGama), 1 / hedefGama));
        using (Bitmap b = new Bitmap(girdi)) using (Bitmap c = new Bitmap(b.Width, b.Height, PixelFormat.Format32bppArgb)) {
            Rectangle r = new Rectangle(0, 0, b.Width, b.Height); BitmapData d = b.LockBits(r, ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb), e = c.LockBits(r, ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb); byte[] s = new byte[b.Width * 4];
            for (int y = 0; y < b.Height; y++) { Marshal.Copy(new IntPtr(d.Scan0.ToInt64() + (long)y * d.Stride), s, 0, s.Length); for (int x = 0; x < s.Length; x++) if ((x & 3) != 3) s[x] = lut[s[x]]; Marshal.Copy(s, 0, new IntPtr(e.Scan0.ToInt64() + (long)y * e.Stride), s.Length); }
            b.UnlockBits(d); c.UnlockBits(e); c.Save(cikti, ImageFormat.Png);
        }
    }
}
