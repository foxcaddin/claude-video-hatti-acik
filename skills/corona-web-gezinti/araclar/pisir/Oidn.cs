// Open Image Denoise library that Corona installs, loaded by path: its file name carries a version number that changes between Corona releases. C# 5.
using System; using System.IO; using System.Runtime.InteropServices;
public static class Oidn {
  [DllImport("kernel32",CharSet=CharSet.Unicode,SetLastError=true)] static extern bool SetDllDirectory(string p); [DllImport("kernel32",CharSet=CharSet.Unicode,SetLastError=true)] static extern IntPtr LoadLibraryEx(string p,IntPtr h,uint b); [DllImport("kernel32",CharSet=CharSet.Ansi,SetLastError=true)] static extern IntPtr GetProcAddress(IntPtr h,string ad);
  const CallingConvention C=CallingConvention.Cdecl;
  [UnmanagedFunctionPointer(C)] delegate IntPtr dNewDevice(int t); [UnmanagedFunctionPointer(C)] delegate void dPtr(IntPtr d); [UnmanagedFunctionPointer(C,CharSet=CharSet.Ansi)] delegate void dSetInt(IntPtr d,string n,int v); [UnmanagedFunctionPointer(C,CharSet=CharSet.Ansi)] delegate IntPtr dNewFilter(IntPtr d,string t);
  [UnmanagedFunctionPointer(C,CharSet=CharSet.Ansi)] delegate void dImage(IntPtr f,string n,IntPtr p,int fmt,UIntPtr w,UIntPtr h,UIntPtr off,UIntPtr ps,UIntPtr rs); [UnmanagedFunctionPointer(C)] delegate int dError(IntPtr d,out IntPtr m);
  static dNewDevice newDevice; static dPtr commitDevice,commitFilter,executeFilter,releaseFilter; static dSetInt setDeviceInt; static dNewFilter newFilter; static dImage setImage; static dError getError; static string yokNeden="acilmadi";
  static T F<T>(IntPtr h,params string[] ad) where T:class { foreach(string a in ad){ IntPtr p=GetProcAddress(h,a); if(p!=IntPtr.Zero) return (T)(object)Marshal.GetDelegateForFunctionPointer(p,typeof(T)); } throw new Exception("islev yok: "+ad[0]); }
  public static bool Ac(string dll){ if(string.IsNullOrEmpty(dll)||!File.Exists(dll)){ yokNeden="OpenImageDenoise DLL bulunamadi (SG_OIDN)"; return false; } SetDllDirectory(Path.GetDirectoryName(dll)); IntPtr h=LoadLibraryEx(dll,IntPtr.Zero,8); if(h==IntPtr.Zero){ yokNeden="DLL acilamadi, hata "+Marshal.GetLastWin32Error()+": "+dll; return false; }
    newDevice=F<dNewDevice>(h,"oidnNewDevice"); commitDevice=F<dPtr>(h,"oidnCommitDevice"); setDeviceInt=F<dSetInt>(h,"oidnSetDeviceInt","oidnSetDevice1i"); newFilter=F<dNewFilter>(h,"oidnNewFilter"); setImage=F<dImage>(h,"oidnSetSharedFilterImage"); commitFilter=F<dPtr>(h,"oidnCommitFilter"); executeFilter=F<dPtr>(h,"oidnExecuteFilter"); releaseFilter=F<dPtr>(h,"oidnReleaseFilter"); getError=F<dError>(h,"oidnGetDeviceError"); yokNeden=null; return true; }
  public static string Neden{ get{ return yokNeden; } }
  static string Hata(IntPtr d){ IntPtr m; int e=getError(d,out m); return e==0?null:e+" "+Marshal.PtrToStringAnsi(m); }
  // rgb: w*h*3 float, linear HDR light. Returns null or an error text; the filter "RTLightmap" takes HDR by definition
  [ThreadStatic] static IntPtr dev;
  public static string Temizle(float[] rgb,float[] cikti,int w,int h,string tip,int isparcacigi){ if(yokNeden!=null) return yokNeden;
    if(dev==IntPtr.Zero){ dev=newDevice(1); if(dev==IntPtr.Zero) return "aygit "+Hata(IntPtr.Zero); setDeviceInt(dev,"numThreads",isparcacigi); setDeviceInt(dev,"setAffinity",0); commitDevice(dev); string e0=Hata(dev); if(e0!=null) return "aygit "+e0; }
    var a=GCHandle.Alloc(rgb,GCHandleType.Pinned); var b=GCHandle.Alloc(cikti,GCHandleType.Pinned); IntPtr f=IntPtr.Zero;
    try{ f=newFilter(dev,tip); string e=Hata(dev); if(e!=null) return "suzgec "+e; setImage(f,"color",a.AddrOfPinnedObject(),3,(UIntPtr)w,(UIntPtr)h,UIntPtr.Zero,UIntPtr.Zero,UIntPtr.Zero); setImage(f,"output",b.AddrOfPinnedObject(),3,(UIntPtr)w,(UIntPtr)h,UIntPtr.Zero,UIntPtr.Zero,UIntPtr.Zero); commitFilter(f); e=Hata(dev); if(e!=null) return "kur "+e; executeFilter(f); return Hata(dev); }
    finally{ if(f!=IntPtr.Zero) releaseFilter(f); a.Free(); b.Free(); } }
}
