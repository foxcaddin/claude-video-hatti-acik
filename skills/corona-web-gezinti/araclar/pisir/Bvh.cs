// SAH sinir hacmi agaci + isin sorgulari. C# 5, unsafe.
using System; using System.Collections.Generic; using System.Threading; using System.Threading.Tasks;
public struct Isabet { public float T,U,V; public int Uc; public bool Arka; }
public unsafe class Bvh {
  struct Dugum { public float X0,Y0,Z0,X1,Y1,Z1; public int A,S; } // S>0 yaprak: A ilk ucgen, S sayi; S==0: cocuklar A ve A+1
  Dugum[] D; int dSay; int[] Sira; float[] Uc; int nT; // Uc: v0,e1,e2 (9 float), sira duzeninde
  public bool OnYuz; public byte[] Saydam; // OnYuz: arka yuzleri yok say; ucgen basina: 1 = isin gecer
  float[] mnx,mny,mnz,mxx,mxy,mxz;
  public Bvh(float[] K,int[] T,byte[] saydam){ nT=T.Length/3; Saydam=saydam; Sira=new int[nT]; mnx=new float[nT]; mny=new float[nT]; mnz=new float[nT]; mxx=new float[nT]; mxy=new float[nT]; mxz=new float[nT];
    Parallel.For(0,nT,i=>{ Sira[i]=i; int a=T[i*3]*3,b=T[i*3+1]*3,c=T[i*3+2]*3; mnx[i]=Math.Min(K[a],Math.Min(K[b],K[c])); mxx[i]=Math.Max(K[a],Math.Max(K[b],K[c])); mny[i]=Math.Min(K[a+1],Math.Min(K[b+1],K[c+1])); mxy[i]=Math.Max(K[a+1],Math.Max(K[b+1],K[c+1])); mnz[i]=Math.Min(K[a+2],Math.Min(K[b+2],K[c+2])); mxz[i]=Math.Max(K[a+2],Math.Max(K[b+2],K[c+2])); });
    D=new Dugum[2*nT+2]; dSay=1; Kur(0,0,nT,0); mnx=mny=mnz=mxx=mxy=mxz=null;
    Uc=new float[nT*9]; Parallel.For(0,nT,i=>{ int t=Sira[i]; int a=T[t*3]*3,b=T[t*3+1]*3,c=T[t*3+2]*3; int o=i*9; for(int k=0;k<3;k++){ Uc[o+k]=K[a+k]; Uc[o+3+k]=K[b+k]-K[a+k]; Uc[o+6+k]=K[c+k]-K[a+k]; } }); }
  void Kur(int n,int s,int e,int der){
    float x0=1e30f,y0=1e30f,z0=1e30f,x1=-1e30f,y1=-1e30f,z1=-1e30f,cx0=1e30f,cy0=1e30f,cz0=1e30f,cx1=-1e30f,cy1=-1e30f,cz1=-1e30f;
    for(int i=s;i<e;i++){ int t=Sira[i]; if(mnx[t]<x0)x0=mnx[t]; if(mny[t]<y0)y0=mny[t]; if(mnz[t]<z0)z0=mnz[t]; if(mxx[t]>x1)x1=mxx[t]; if(mxy[t]>y1)y1=mxy[t]; if(mxz[t]>z1)z1=mxz[t]; float cx=mnx[t]+mxx[t],cy=mny[t]+mxy[t],cz=mnz[t]+mxz[t]; if(cx<cx0)cx0=cx; if(cx>cx1)cx1=cx; if(cy<cy0)cy0=cy; if(cy>cy1)cy1=cy; if(cz<cz0)cz0=cz; if(cz>cz1)cz1=cz; }
    D[n].X0=x0; D[n].Y0=y0; D[n].Z0=z0; D[n].X1=x1; D[n].Y1=y1; D[n].Z1=z1; int say=e-s; if(say<=3){ D[n].A=s; D[n].S=say; return; }
    const int B=16; int en=-1,kes=0; float eniyi=1e30f; float* cnt=stackalloc float[B]; float* bb=stackalloc float[B*6]; float* sag=stackalloc float[B];
    for(int ax=0;ax<3;ax++){ float c0=ax==0?cx0:ax==1?cy0:cz0,c1=ax==0?cx1:ax==1?cy1:cz1; if(!(c1-c0>1e-6f)) continue; float k=B*0.9999f/(c1-c0); for(int i=0;i<B;i++){ cnt[i]=0; bb[i*6]=bb[i*6+1]=bb[i*6+2]=1e30f; bb[i*6+3]=bb[i*6+4]=bb[i*6+5]=-1e30f; }
      for(int i=s;i<e;i++){ int t=Sira[i]; float c=ax==0?mnx[t]+mxx[t]:ax==1?mny[t]+mxy[t]:mnz[t]+mxz[t]; int q=(int)((c-c0)*k); if(q<0)q=0; if(q>=B)q=B-1; cnt[q]++; float* o=bb+q*6; if(mnx[t]<o[0])o[0]=mnx[t]; if(mny[t]<o[1])o[1]=mny[t]; if(mnz[t]<o[2])o[2]=mnz[t]; if(mxx[t]>o[3])o[3]=mxx[t]; if(mxy[t]>o[4])o[4]=mxy[t]; if(mxz[t]>o[5])o[5]=mxz[t]; }
      float a0=1e30f,a1=1e30f,a2=1e30f,a3=-1e30f,a4=-1e30f,a5=-1e30f,ns=0; for(int i=B-1;i>0;i--){ float* o=bb+i*6; a0=Math.Min(a0,o[0]);a1=Math.Min(a1,o[1]);a2=Math.Min(a2,o[2]);a3=Math.Max(a3,o[3]);a4=Math.Max(a4,o[4]);a5=Math.Max(a5,o[5]); ns+=cnt[i]; float dx=a3-a0,dy=a4-a1,dz=a5-a2; sag[i]=ns>0?ns*(dx*dy+dy*dz+dz*dx):0; }
      a0=a1=a2=1e30f; a3=a4=a5=-1e30f; ns=0; for(int i=0;i<B-1;i++){ float* o=bb+i*6; a0=Math.Min(a0,o[0]);a1=Math.Min(a1,o[1]);a2=Math.Min(a2,o[2]);a3=Math.Max(a3,o[3]);a4=Math.Max(a4,o[4]);a5=Math.Max(a5,o[5]); ns+=cnt[i]; if(ns==0||ns==say) continue; float dx=a3-a0,dy=a4-a1,dz=a5-a2; float m=ns*(dx*dy+dy*dz+dz*dx)+sag[i+1]; if(m<eniyi){ eniyi=m; en=ax; kes=i; } } }
    int mid; if(en<0) mid=(s+e)/2; else { float c0=en==0?cx0:en==1?cy0:cz0,c1=en==0?cx1:en==1?cy1:cz1,k=B*0.9999f/(c1-c0); int i=s,j=e-1; while(i<=j){ int t=Sira[i]; float c=en==0?mnx[t]+mxx[t]:en==1?mny[t]+mxy[t]:mnz[t]+mxz[t]; int q=(int)((c-c0)*k); if(q<0)q=0; if(q>=B)q=B-1; if(q<=kes) i++; else { Sira[i]=Sira[j]; Sira[j]=t; j--; } } mid=i; if(mid==s||mid==e) mid=(s+e)/2; }
    int ch=Interlocked.Add(ref dSay,2)-2; D[n].A=ch; D[n].S=0; if(say>20000&&der<10) Parallel.Invoke(()=>Kur(ch,s,mid,der+1),()=>Kur(ch+1,mid,e,der+1)); else { Kur(ch,s,mid,der+1); Kur(ch+1,mid,e,der+1); } }
  // en yakin isabet; saydamGec: saydam ucgenleri yok say. harfic: yok sayilacak ucgen (-1 yok)
  public bool EnYakin(V3 o,V3 d,float tmin,float tmax,bool saydamGec,out Isabet h){
    h=new Isabet(); h.T=tmax; h.Uc=-1; float ix=1f/(Math.Abs(d.X)<1e-12f?1e-12f:d.X),iy=1f/(Math.Abs(d.Y)<1e-12f?1e-12f:d.Y),iz=1f/(Math.Abs(d.Z)<1e-12f?1e-12f:d.Z); int* yig=stackalloc int[96]; int sp=0; yig[sp++]=0; float best=tmax;
    fixed(Dugum* dn=D) fixed(float* uc=Uc) while(sp>0){ Dugum* n=dn+yig[--sp]; float tn; if(!Kutu(n,o,ix,iy,iz,tmin,best,out tn)) continue;
      while(true){ if(n->S>0){ for(int i=n->A;i<n->A+n->S;i++){ float* t=uc+i*9; float px=d.Y*t[8]-d.Z*t[7],py=d.Z*t[6]-d.X*t[8],pz=d.X*t[7]-d.Y*t[6]; float det=t[3]*px+t[4]*py+t[5]*pz; if(det>-1e-14f&&det<1e-14f||(OnYuz&&det<0)) continue; float inv=1f/det; float sx=o.X-t[0],sy=o.Y-t[1],sz=o.Z-t[2]; float u=(sx*px+sy*py+sz*pz)*inv; if(u<-1e-6f||u>1.000001f) continue; float qx=sy*t[5]-sz*t[4],qy=sz*t[3]-sx*t[5],qz=sx*t[4]-sy*t[3]; float v=(d.X*qx+d.Y*qy+d.Z*qz)*inv; if(v<-1e-6f||u+v>1.000001f) continue; float w=(t[6]*qx+t[7]*qy+t[8]*qz)*inv; if(w<=tmin||w>=best) continue; if(saydamGec&&Saydam[Sira[i]]!=0) continue; best=w; h.T=w; h.U=u; h.V=v; h.Uc=i; h.Arka=det<0; } break; }
        Dugum* a=dn+n->A; Dugum* b=a+1; float ta,tb; bool va=Kutu(a,o,ix,iy,iz,tmin,best,out ta),vb=Kutu(b,o,ix,iy,iz,tmin,best,out tb); if(va&&vb){ if(ta<=tb){ yig[sp++]=(int)(b-dn); n=a; } else { yig[sp++]=(int)(a-dn); n=b; } } else if(va) n=a; else if(vb) n=b; else break; } }
    if(h.Uc<0) return false; h.Uc=Sira[h.Uc]; return true; }
  public bool Engelli(V3 o,V3 d,float tmin,float tmax){ Isabet h; return Herhangi(o,d,tmin,tmax); }
  public bool Herhangi(V3 o,V3 d,float tmin,float tmax){ // opak herhangi bir sey var mi
    float ix=1f/(Math.Abs(d.X)<1e-12f?1e-12f:d.X),iy=1f/(Math.Abs(d.Y)<1e-12f?1e-12f:d.Y),iz=1f/(Math.Abs(d.Z)<1e-12f?1e-12f:d.Z); int* yig=stackalloc int[96]; int sp=0; yig[sp++]=0;
    fixed(Dugum* dn=D) fixed(float* uc=Uc) while(sp>0){ Dugum* n=dn+yig[--sp]; float tn; if(!Kutu(n,o,ix,iy,iz,tmin,tmax,out tn)) continue; if(n->S==0){ yig[sp++]=n->A; yig[sp++]=n->A+1; continue; }
      for(int i=n->A;i<n->A+n->S;i++){ float* t=uc+i*9; float px=d.Y*t[8]-d.Z*t[7],py=d.Z*t[6]-d.X*t[8],pz=d.X*t[7]-d.Y*t[6]; float det=t[3]*px+t[4]*py+t[5]*pz; if(det>-1e-14f&&det<1e-14f) continue; float inv=1f/det; float sx=o.X-t[0],sy=o.Y-t[1],sz=o.Z-t[2]; float u=(sx*px+sy*py+sz*pz)*inv; if(u<0||u>1) continue; float qx=sy*t[5]-sz*t[4],qy=sz*t[3]-sx*t[5],qz=sx*t[4]-sy*t[3]; float v=(d.X*qx+d.Y*qy+d.Z*qz)*inv; if(v<0||u+v>1) continue; float w=(t[6]*qx+t[7]*qy+t[8]*qz)*inv; if(w>tmin&&w<tmax&&Saydam[Sira[i]]==0) return true; } }
    return false; }
  static bool Kutu(Dugum* n,V3 o,float ix,float iy,float iz,float tmin,float tmax,out float tn){ float a=(n->X0-o.X)*ix,b=(n->X1-o.X)*ix; float lo=a<b?a:b,hi=a<b?b:a; a=(n->Y0-o.Y)*iy; b=(n->Y1-o.Y)*iy; if(a>b){ float q=a;a=b;b=q; } if(a>lo)lo=a; if(b<hi)hi=b; a=(n->Z0-o.Z)*iz; b=(n->Z1-o.Z)*iz; if(a>b){ float q=a;a=b;b=q; } if(a>lo)lo=a; if(b<hi)hi=b; tn=lo; return hi*1.0000004f>=lo&&hi>=tmin&&lo<=tmax; }
}
