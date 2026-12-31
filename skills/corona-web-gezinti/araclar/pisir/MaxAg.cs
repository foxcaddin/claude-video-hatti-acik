// Max icinde: ham ikili dosyadan tek seferde ag kurar (konum, sabit normal, UV kanal 1 ve 3, malzeme no). C# 5.
using System; using System.IO; using System.Runtime.InteropServices; using Autodesk.Max;
public static class MaxAg {
  static float[] F(BinaryReader r,int n){ var b=r.ReadBytes(n*4); var a=new float[n]; Buffer.BlockCopy(b,0,a,0,b.Length); return a; }
  static int[] I(BinaryReader r,int n){ var b=r.ReadBytes(n*4); var a=new int[n]; Buffer.BlockCopy(b,0,a,0,b.Length); return a; }
  static readonly System.Collections.Generic.List<object> Tut=new System.Collections.Generic.List<object>(); // .NET sarmalayicilari yasat
  public static string Kur(string yol,string ad,uint tutamac){ try { return Kur2(yol,ad,tutamac); } catch(Exception e){ return "HATA "+e.GetType().Name+" "+e.Message+" "+e.StackTrace.Replace("\r"," ").Replace("\n"," "); } }
  static string Kur2(string yol,string ad,uint tutamac){
    var sw=System.Diagnostics.Stopwatch.StartNew(); int nv,nt; float[] K,N,U,B; int[] T,M; using(var r=new BinaryReader(File.OpenRead(yol))){ nv=r.ReadInt32(); nt=r.ReadInt32(); K=F(r,nv*3); N=F(r,nv*3); U=F(r,nv*2); B=F(r,nv*2); T=I(r,nt*3); M=I(r,nt); }
    IGlobal g=GlobalInterface.Instance; IInterface14 ip=g.COREInterface14; IINode n=ip.GetINodeByHandle(tutamac); if(n==null) return "DUGUM YOK"; IObject ob=n.ObjectRef; ITriObject tri=ob as ITriObject; if(tri==null) return "TRI DEGIL "+ob.GetType().Name; IMesh m=tri.Mesh; Tut.Add(tri); Tut.Add(m); Tut.Add(n); m.SetNumVerts(nv,false,false); m.SetNumFaces(nt,false,false);
    IntPtr vp=((INativeObject)m.GetVertPtr(0)).NativePointer; Marshal.Copy(K,0,vp,nv*3); // Point3 dizisi bitisik
    var yz=m.Faces; for(int i=0;i<nt;i++){ IFace f=yz[i]; f.SetVerts(T[i*3],T[i*3+1],T[i*3+2]); f.SmGroup=1; f.SetEdgeVisFlags(EdgeVisibility.Vis,EdgeVisibility.Vis,EdgeVisibility.Vis); m.SetFaceMtlIndex(i,(ushort)M[i]); }
    m.SetNumMaps(4,false); foreach(int ch in new[]{1,3}){ m.SetMapSupport(ch,true); m.SetNumMapVerts(ch,nv,false); m.SetNumMapFaces(ch,nt,false,0); float[] q=ch==1?U:B; IPoint3 p=g.Point3.Create(0,0,0); for(int i=0;i<nv;i++){ p.X=q[i*2]; p.Y=q[i*2+1]; m.SetMapVert(ch,i,p); } var tf=m.MapFaces(ch); for(int i=0;i<nt;i++) tf[i].SetTVerts(T[i*3],T[i*3+1],T[i*3+2]); }
    m.SpecifyNormals(); IMeshNormalSpec sp=m.SpecifiedNormals; sp.SetParent(m); sp.SetNumFaces(nt); sp.SetNumNormals(nv); { IPoint3 a=sp.Normal(0); IntPtr np=((INativeObject)a).NativePointer; Marshal.Copy(N,0,np,nv*3); } sp.SetAllExplicit(true);
    for(int i=0;i<nt;i++){ IMeshNormalFace f=sp.Face(i); f.SpecifyNormalID(0,T[i*3]); f.SpecifyNormalID(1,T[i*3+1]); f.SpecifyNormalID(2,T[i*3+2]); } sp.SetFlag(0x10,true); sp.SetFlag(0x20,true); sp.SetFlag(0x40,true); sp.CheckNormals();
    Tut.Add(sp); m.InvalidateGeomCache(); m.InvalidateTopologyCache();
    double en=0; var rs=new Random(1); for(int i=0;i<2000;i++){ int f=rs.Next(nt),k=rs.Next(3); IPoint3 p=sp.GetNormal(f,k); int v=T[f*3+k]; en=Math.Max(en,Math.Abs(p.X-N[v*3])+Math.Abs(p.Y-N[v*3+1])+Math.Abs(p.Z-N[v*3+2])); IPoint3 q=m.GetVert(v); en=Math.Max(en,Math.Abs(q.X-K[v*3])+Math.Abs(q.Z-K[v*3+2])); }
    return "OK "+ad+" vertex "+nv+" ucgen "+nt+" normal say "+sp.NumNormals+" fark "+en.ToString("0.000000")+" sure "+sw.Elapsed.TotalSeconds.ToString("0.0"); }
}
