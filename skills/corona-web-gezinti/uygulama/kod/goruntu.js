/* Gezinti - goruntu. Corona'da pisirilmis yayilan isik + gercek zamanli yansima + Corona'nin ton egrisi. three.js r188 / WebGL2.
   Arayuz ve tasarim: referans/goruntuleyici.md. Olcu: metre, x dogu, y yukari, -z kuzey. Isik degerleri Corona biriminde dogrusal. */
(function () {
'use strict';
const RAD = Math.PI / 180;

/* ================================================================ ayarlar */
const KALITE = {
  dusuk: { olcek: 0.75, msaa: 2, yuvar: 2, yuvaOlcek: 0.4, keskin: 0.6, parilti: false, aniso: 4 },
  orta: { olcek: 1, msaa: 4, yuvar: 3, yuvaOlcek: 0.5, keskin: 0.75, parilti: true, aniso: 8 },
  yuksek: { olcek: 1, msaa: 4, yuvar: 4, yuvaOlcek: 0.5, keskin: 1, parilti: true, aniso: 12 }
};
const SONDA_BOY = 256, SONDA_BULANIK = 128, SONDA_KAT = [0.12, 0.22, 0.36, 0.52, 0.75], SK = SONDA_KAT.length + 1; // bulanik katlar CoronaLight'siz (onlar isikYansi ile hesaplanir); son kat isikli: yerel golge orani icin
/* sondalar, oda pozlamalari, yansima duzlemleri, gok rengi, doku katmanlari ve olcum katsayilari veri/sahne.js icindedir (hazirla.cs proje.json'dan yazar) */

/* ================================================================ golgelendiriciler */
const G_BAS = 'precision highp float;precision highp int;precision highp sampler2D;precision highp sampler2DArray;precision highp usampler2D;precision highp samplerCube;\n';
const G_OKT = `
vec3 oktAc(vec2 e){ vec3 n=vec3(e.x,1.-abs(e.x)-abs(e.y),e.y); if(n.y<0.) n.xz=(1.-abs(n.zx))*vec2(n.x>=0.?1.:-1.,n.z>=0.?1.:-1.); return normalize(n); }
vec2 oktKapa(vec3 n){ n/=abs(n.x)+abs(n.y)+abs(n.z); if(n.y<0.) n.xz=(1.-abs(n.zx))*vec2(n.x>=0.?1.:-1.,n.z>=0.?1.:-1.); return n.xz; }`;
const G_KOSE = G_BAS + `
uniform mat4 viewMatrix,projectionMatrix,modelMatrix;
in vec3 position; in vec2 nrm; in vec2 uv; in vec2 isikUv; in vec4 ek; in vec4 gordik; in uint tepe;
out vec3 vP; out vec3 vN; out vec2 vUv; centroid out vec2 vI; centroid out vec3 vE; centroid out vec4 vEk; centroid out vec4 vGr; invariant gl_Position; // centroid: MSAA kenar piksellerinde isik haritasi adasinin disina tasmaz
vec3 rgb9e5(uint u){ return vec3(uvec3(u,u>>9,u>>18)&511u)*exp2(float(u>>27)-24.); }
void main(){
  vP=position; vUv=uv; vI=isikUv; vEk=ek; vGr=gordik; vE=(int(ek.x+.5)&7)==6?rgb9e5(tepe):vec3(0.); // ek.x: alt 3 bit isik sayfasi (6 tepe isigi, 7 isiksiz), ust 5 bit malzeme numarasinin ust kismi
  vec3 n=vec3(nrm,1.-abs(nrm.x)-abs(nrm.y)); if(n.z<0.) n.xy=(1.-abs(n.yx))*vec2(n.x>=0.?1.:-1.,n.y>=0.?1.:-1.); vN=normalize(n);
  gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.);
}`;
/* derinlik on gecisi: agir golgelendirici yalniz gorunen ornekler icin calisir */
const G_ONK = G_BAS + 'uniform mat4 viewMatrix,projectionMatrix,modelMatrix; in vec3 position; invariant gl_Position; void main(){ gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.); }', G_ONP = G_BAS + 'layout(location=0) out highp vec4 oRenk; void main(){ oRenk=vec4(0.); }';
/* yuzey golgelendiricisi. Tanimlar: KESIK (yaprak, tel), FILM (yari saydam kaplama), CAM_CARP / CAM_EK (cam: once gecen isik carpilir, sonra yansima eklenir),
   HAFIF (yansima gecisleri ve sondalar), SONDALI (HAFIF iken sonda kullan) */
const G_YUZEY = (sondaSay, isikSay) => G_BAS + G_OKT + `
uniform sampler2DArray uR4,uR2,uR1,uMs,uNr,uIsik,uYon,uGor,uLut,uSonA,uSonB; uniform sampler2D uMal;
#ifdef DENEME
uniform int uMod;
#else
const int uMod=0;
#endif
#ifndef HAFIF
uniform sampler2D uAy0,uAy1,uAy2,uAy3; uniform vec4 uAyNo; uniform vec4 uAyAg; uniform vec4 uAyBoy[4]; uniform vec4 uAyPay; uniform mat4 projectionMatrix,viewMatrix;
#endif
uniform vec3 uGoz; uniform float uPoz; uniform vec4 uEkran; uniform vec4 uSonda[${sondaSay}]; uniform vec4 uIzgara; uniform float uKirp; uniform ivec2 uDon; uniform vec4 uAyar; uniform vec3 uIskK[${isikSay * 4}]; uniform vec3 uIskL[${isikSay}]; uniform ivec2 uIskG[8]; uniform float uLtc; uniform float uKod; uniform vec4 uDuz;
in vec3 vP; in vec3 vN; in vec2 vUv; centroid in vec2 vI; centroid in vec3 vE; centroid in vec4 vEk; centroid in vec4 vGr;
layout(location=0) out highp vec4 oRenk;
#define KROM 4
vec2 gDx,gDy;
vec3 renkOku(int k){ vec3 c=vec3(vUv,float(k&255)),r; int d=k>>8; if(d==0) r=textureGrad(uR4,c,gDx,gDy).rgb; else if(d==1) r=textureGrad(uR2,c,gDx,gDy).rgb; else r=textureGrad(uR1,c,gDx,gDy).rgb; return r; }
float opakOku(int k){ vec3 c=vec3(vUv,float(k&255)); return (k>>8)==1 ?textureGrad(uR2,c,gDx,gDy).a:textureGrad(uMs,c,gDx,gDy).r; }
float lum(vec3 c){ return dot(c,vec3(.2126,.7152,.0722)); }
float fresnel(float c,float n){ float g=sqrt(max(0.,n*n-1.+c*c)),A=(g-c)/(g+c),B=(c*(g+c)-1.)/(c*(g-c)+1.); return .5*A*A*(1.+B*B); }
/* Corona: puruzlu yansimada CoronaLight disindaki isik pozlanmis degerde kirpilir (referans/ton.md) */
vec3 kirp(vec3 L,float p){ float s=dot(L,vec3(.2120,.3922,.3958))*p; return s>5.4892?L*(5.4892/s):L; }
/* yansima geciside alfa: 1 + g/16, g = d/(d+2), d = yansima yuzeyinden sonraki yol; bos piksel 0. Boylece bulanik okumada gecerli pay da bilinir */
float uzakKod(float uz){ if(uKod<.5) return uz; float h=max(0.,dot(uDuz.xyz,vP)-uDuz.w),e=uDuz.w-dot(uDuz.xyz,uGoz),d=uz*h/max(h+e,1e-4); return 1.+d/(d+2.)/16.; }
/* CoronaLight dikdortgeninin parlak yansimasi: LTC (Heitz ve digerleri 2016). Sonuc isima; malzeme carpani ve gorunurluk disarida */
vec3 ltcKenar(vec3 a,vec3 b){ float x=dot(a,b),y=abs(x),v=(.8543985+(.4965155+.0145206*y)*y)/(3.4175940+(4.1616724+y)*y); return cross(a,b)*(x>0.?v:.5*inversesqrt(max(1.-x*x,1e-7))-v); }
vec3 isikYansi(int g,vec3 N,vec3 V,float NV,float p,vec3 P,vec4 dk,float eb){ // dk: isigin bu noktadan gorunen parcasi (u0,u1,v0,v1). eb: pisirilmis isik / gorunen pay; isik golgesiz halde bundan fazlasini verecek olsaydi arada golge vardir -> yansimasi da o oranda kisilir
  vec4 t=textureLod(uLut,vec3(vec2(p,sqrt(max(0.,1.-NV)))*(63./64.)+.5/64.,uLtc),0.); vec3 A=normalize(V-N*dot(V,N)+vec3(1e-5,0.,0.)),B=-cross(N,A); mat3 M=mat3(vec3(t.x,0.,t.y),vec3(0.,1.,0.),vec3(t.z,0.,t.w))*transpose(mat3(A,B,N)); vec3 s=vec3(0.); float ed=0.; ivec2 a=uIskG[g];
  for(int i=0;i<a.y;i++){ int k=(a.x+i)*4; vec3 c0=uIskK[k],c1=uIskK[k+1],c2=uIskK[k+2],c3=uIskK[k+3]; if(dot(cross(c1-c0,c3-c0),P-c0)<0.) continue;
    if(a.y==1){ vec3 X=c3-c0,Y=c1-c0,o=c0; float u1=max(dk.y,dk.x+.01),v1=max(dk.w,dk.z+.01); c0=o+X*dk.x+Y*dk.z; c1=o+X*dk.x+Y*v1; c2=o+X*u1+Y*v1; c3=o+X*u1+Y*dk.z; }
    c0-=P; c1-=P; c2-=P; c3-=P; { vec3 d0=normalize(c0),d1=normalize(c1),d2=normalize(c2),d3=normalize(c3),q=ltcKenar(d0,d1)+ltcKenar(d1,d2)+ltcKenar(d2,d3)+ltcKenar(d3,d0); float m=length(q); ed+=lum(uIskL[a.x+i])*max((m*m-dot(q,N))/(m+1.),0.); }
    c0=normalize(M*c0); c1=normalize(M*c1); c2=normalize(M*c2); c3=normalize(M*c3); vec3 f=ltcKenar(c0,c1)+ltcKenar(c1,c2)+ltcKenar(c2,c3)+ltcKenar(c3,c0); float l=length(f); s+=uIskL[a.x+i]*max((l*l+f.z)/(l+1.),0.); }
  return s*min(1.,1.1*eb/max(ed,1e-5)); }
vec2 oktUv(vec3 d,float boy){ return (oktKapa(d)*.5+.5)*((boy-2.)/boy)+1./boy; }
/* en yakin iki sonda; araya esya ya da kolon giren sonda (uzaklik kaydi noktadan kisa) elenir */
void sondaSec(vec3 P,vec3 N,out ivec2 iy,out vec2 ag){
  vec3 Q=P+N*.08; ivec2 h=clamp(ivec2((Q.xz-uIzgara.xy)*uIzgara.z),ivec2(0),textureSize(uMal,0)-ivec2(5,1)); vec4 a=texelFetch(uMal,h+ivec2(4,0),0);
  float w1=0.,w2=0.,w3=0.; int i1=0,i2=0;
  for(int k=0;k<4;k++){ int s=int(a[k]); if(s<0) continue; vec3 d=Q-uSonda[s].xyz; float d2=dot(d,d),l=sqrt(d2),w=1./(d2+.08); w*=.003+smoothstep(-.3,-.06,textureLod(uSonA,vec3(oktUv(d/l,${SONDA_BOY}.),float(s)),0.).a-l); if(w>w1){ w3=w2; w2=w1; i2=i1; w1=w; i1=s; } else if(w>w2){ w3=w2; w2=w; i2=s; } else if(w>w3) w3=w; }
  iy=ivec2(i1,i2); ag=vec2(w1-w3,w2-w3)+vec2(1e-5,0.); ag/=ag.x+ag.y; ag.y=max(0.,ag.y-uAyar.x)*.5/(.5-uAyar.x); ag.x=1.-ag.y; // iki sonda yalniz sinir kusaginda karisir (hiz)
}
/* sondanin uzaklik kaydi: katla birlikte suzulmus; keskin kayit esya kenarlarinda tirtik yapardi */
float sonUz(vec3 d,float kb){ return textureLod(uSonB,vec3(oktUv(d,${SONDA_BULANIK}.),kb),0.).a; }
vec3 sondaTek(int s,vec3 d,float p){
  vec2 u=oktUv(d,${SONDA_BULANIK}.); float b=float(s*${SK}),k; // SONDA_KAT: ${SONDA_KAT.join(' ')}; keskin ile ilk kat arasinda agirlik alfa^2 (GGX kuyrugu boyle buyur): dogrusal karisim parlak metale beyaz perde cekerdi
  k=p<${SONDA_KAT[0]}?pow(p/${SONDA_KAT[0]},4.)-1.:${SONDA_KAT.slice(1).map((v, i) => `p<${v}?${i}.+(p-${SONDA_KAT[i]})/${(v - SONDA_KAT[i]).toFixed(4)}`).join(':')}:${SONDA_KAT.length - 1}.;
  float k0=floor(k),f=k-k0; vec3 c=textureLod(uSonB,vec3(u,b+min(k0+1.,${SONDA_KAT.length - 1}.)),0.).rgb; if(f>.97&&k0<0.) return c;
  if(k0<0.) return mix(textureLod(uSonA,vec3(oktUv(d,${SONDA_BOY}.),float(s)),0.).rgb,c,f); return mix(textureLod(uSonB,vec3(u,b+k0),0.).rgb,c,f);
}
/* sondadan GGX huzmesi. Isinin carptigi nokta uzaklik kaydinda adim adim bulunur (mobilya da dogru yerinde yansir). Egik bakista huzme yansima duzleminde uzun, yanda NV kadar dardir -> duzlem boyunca 4 ornek; her ornek kendi carpma noktasini duzeltir */
vec3 sondaHuzme(int s,vec3 P,vec3 N,vec3 R,float p){
  vec3 o=P-uSonda[s].xyz; float kb=float(s*${SK}+(p<.17?0:p<.29?1:p<.44?2:p<.63?3:4)),a=p*p,a2=a*a,t=max(.05,sonUz(R,kb)-dot(o,R)*.5); int adim=p<.17?uDon.y:2,n=1;
  for(int i=0;i<adim;i++){ vec3 X=o+R*t; float l=length(X); t=max(.02,t+(sonUz(X/l,kb)-l)*.9); }
  vec3 T=vec3(0.),V=T,L=T; float nv=1.,sv=0.,w=0.;
#if (!defined(HAFIF)||defined(SONDALI))&&!defined(KESIK) /* yaprak ve tel: tek ornek */
  nv=clamp(dot(N,R),.03,1.); T=R-N*dot(R,N); float lt=length(T); if(p>=.1&&p<.52&&lt>uAyar.w){ n=uDon.x; T/=lt; V=normalize(N*nv-T*lt); sv=sqrt(max(0.,1.-nv*nv)); }
#endif
  for(int i=0;i<n;i++){
    vec3 Li=R; float g=1.,at=a,ti=t;
#if (!defined(HAFIF)||defined(SONDALI))&&!defined(KESIK) /* yaprak ve tel: tek ornek */
    if(n>1){ float x=a*sv*(float(i)-1.5)*(i==0||i==3?.756:.516),nh=inversesqrt(1.+x*x); vec3 H=(N+T*x)*nh; float vh=dot(V,H),nl; Li=2.*vh*H-V; nl=dot(N,Li); g=nl<=.005||vh<=0.?0.:2.*nl*vh/(nh*(nl*sqrt(nv*nv*(1.-a2)+a2)+nv*sqrt(nl*nl*(1.-a2)+a2))); at=a*max(vh,.15)*sqrt(1.+x*x/a2); vec3 X=o+Li*t; float l=length(X); ti=max(.02,t+(sonUz(X/l,kb)-l)*.9); }
#endif
    if(g>0.){ vec3 X=o+Li*ti; float l=length(X); L+=g*sondaTek(s,X/l,sqrt(min(1.,at*clamp(ti/l,.1,1.6)))); w+=g; } }
  return L/max(w,1e-4);
}
float sondaE(int s,vec3 N){ return lum(textureLod(uSonB,vec3(oktUv(N,${SONDA_BULANIK}.),float(s*${SK}+${SK - 1})),0.).rgb); } // sondanin gordugu ortalama isik (N yonunde)
#ifndef HAFIF
/* aynalanmis sahneden okur; GGX huzmesi yansima duzleminde uzar: parlaklik zemin boyunca dikey yayilir (9 esit agirlikli ornek), yanda NV kadar dar */
vec4 ayOku(int y,vec2 u,float k){ vec4 r; if(y==0) r=textureLod(uAy0,u,k); else if(y==1) r=textureLod(uAy1,u,k); else if(y==2) r=textureLod(uAy2,u,k); else r=textureLod(uAy3,u,k); return r; }
vec4 duzlemsel(int t,vec4 boy,float pay,vec3 N,vec3 Ng,vec3 V,float NV,float a){
  vec2 uv0=(gl_FragCoord.xy*uEkran.zw-.5)*pay+.5; vec2 f=vec2(projectionMatrix[0][0],projectionMatrix[1][1])*.5*pay; float te=length(uGoz-vP); vec3 I=-V; vec3 iv=(viewMatrix*vec4(I,0.)).xyz;
  vec3 dn=N-Ng*dot(N,Ng);
  if(a<.0012){ vec4 c=ayOku(t,uv0*boy.zw,0.); return c.a>.01?vec4(c.a>=1.?c.rgb:c.rgb/c.a*1.02,1.):vec4(0.); }
  float gt=0.,gw=0.; for(int i=0;i<5;i++){ vec2 o=i==0?vec2(0.):vec2(i==1||i==2?3.:-3.,i==1||i==3?3.:-3.)/boy.xy; float q=ayOku(t,clamp(uv0+o,vec2(.001),vec2(.999))*boy.zw,0.).a; if(q>=1.){ gt+=(q-1.)*16.; gw+=1.; } }
  float g0=gw>0.?gt/gw:.08,d=2.*g0/max(.05,1.-g0),kd=d/(d+te);
  vec3 T=normalize(I*dot(Ng,I)-Ng),B=cross(I,T); vec3 tv=(viewMatrix*vec4(T,0.)).xyz,bv=(viewMatrix*vec4(B,0.)).xyz; float iz=1./(iv.z*iv.z);
  vec2 kT=f*(iv.xy*tv.z-tv.xy*iv.z)*iz*kd,kB=f*(iv.xy*bv.z-bv.xy*iv.z)*iz*kd;
  if(dot(dn,dn)>1e-6) uv0+=kT*2.*dot(dn,T)+kB*2.*dot(dn,B)*NV;
  float pT=length(kT*boy.xy),pB=length(kB*boy.xy)*1.7*a*max(NV,.05)*2.,el=asin(clamp(NV,0.,1.)),gs=0.; vec4 s=vec4(0.);
  for(int i=-4;i<=4;i++){ float u=float(i)/4.5,q=1.-u*u,x=a*u/sqrt(q),de=2.*atan(x),e=el+de; float g=smoothstep(0.,.12,sin(e)); if(e<=0.||g<=0.) continue;
    float ara=pT*2.*a/(q*sqrt(q))/(1.+x*x)*.2222; gs+=g; s+=g*ayOku(t,clamp(uv0+kT*tan(clamp(de,-1.2,1.2)),vec2(.001),vec2(.999))*boy.zw,log2(max(1.,max(pB,ara*.8)))); }
  return s.a>1e-3?vec4(s.rgb/s.a*(1.+g0/16.),clamp((s.a/gs-.05)*3.,0.,1.)):vec4(0.); // a: aynada karsiligi olan pay; yoksa sonda devralir
}
#endif
#ifndef HAFIF
int yuvaBul(int dz){ float d=float(dz); return dz==0?-1:uAyNo.x==d?0:uAyNo.y==d?1:uAyNo.z==d?2:uAyNo.w==d?3:-1; }
#endif
void main(){
  int ekx=int(vEk.x+.5),mi=int(vEk.y+.5)+(ekx>>3)*256; vec4 m0=texelFetch(uMal,ivec2(0,mi),0),m1=texelFetch(uMal,ivec2(1,mi),0),m2=texelFetch(uMal,ivec2(2,mi),0);
  gDx=dFdx(vUv); gDy=dFdy(vUv); vec3 Ngl=uGoz-vP; float uzak=length(Ngl); vec3 V=Ngl/uzak;
  if(m0.w>.5){ // kendi isigi olan malzeme (ekran, LED, manzara)
    vec3 c=m2.x>=0.?renkOku(int(m2.x))*m0.r:m0.rgb;
#ifdef HAFIF
    if(uKirp>0.) c=kirp(c,uKirp);
#endif
    oRenk=vec4(uMod==2||uMod==3?vec3(0.):min(c,vec3(40.)/uPoz),0.); if(uMod==7) oRenk.rgb=vec3(float(mi),0.,255.);
#ifdef HAFIF
    oRenk.a=uzakKod(uzak);
#endif
    return; }
  vec4 m3=texelFetch(uMal,ivec2(3,mi),0); vec3 Ng=normalize(vN),N=Ng; float puruz=m1.x,metal=m1.y,ior=m1.w; int dz=int(vEk.z+.5),isk=dz>>5; dz&=31;
#if defined(CAM_CARP)||defined(CAM_EK)
  { float NV=clamp(dot(N,V),.02,1.); float F=fresnel(NV,ior); vec3 T1=m3.w>1.5?m0.rgb*.42*(1.-F):m3.w>.5?m0.rgb*pow(1.-F,1.25):(1.-F)*m0.rgb; // m3.w: 1 ince cam, 2 nervurlu cam (arkasi secilmez: gecen isigin bir bolumu sondadan, kirilan yonde ve bulanik)
#ifdef CAM_CARP
    oRenk=vec4(T1,1.); if(uMod==1||uMod==3||uMod==9) oRenk=vec4(1.); else if(uMod>=7) oRenk=vec4(0.); return;
#else
    vec3 R=reflect(-V,N),L=vec3(0.),s=L; float w=0.; int y=yuvaBul(dz); if(y>=0){ vec4 q=duzlemsel(y,uAyBoy[y],uAyPay[y],N,Ng,V,NV,0.); L=q.rgb; w=uAyAg[y]*q.a; }
    if(w<1.){ ivec2 iy; vec2 ag; sondaSec(vP,N,iy,ag); s=sondaHuzme(iy.x,vP,N,R,max(puruz,.3)); }
    L=mix(s,L,w); vec3 Rt=vec3(F)*(m3.w>.5?1.+(1.-F)*(1.-F):1.); if(m3.w>1.5){ ivec2 iz; vec2 az; sondaSec(vP,N,iz,az); vec3 K=refract(-V,N,.75); L=L*Rt+m0.rgb*.5*(1.-F)*sondaHuzme(iz.x,vP,N,dot(K,K)>.1?K:-V,.3); Rt=vec3(1.); } oRenk=vec4(uMod==1||uMod==3||uMod==9?vec3(0.):min(L*Rt,vec3(40.)/uPoz),dz>0?float(dz)+1.+min(.98,.15*F+1.-exp(-2.5*lum(L*Rt)*uPoz)):0.); if(uMod==7) oRenk.rgb=vec3(float(mi),float(dz),255.); if(uMod==8) oRenk.rgb=Rt; if(uMod==10) oRenk.rgb=vec3(NV); if(uMod==11) oRenk.rgb=vP; if(uMod==12) oRenk.rgb=L; return;
#endif
  }
#endif
  float al=m3.x;
  if(m2.w>=0.){ al*=opakOku(int(m2.w));
#ifdef KESIK
#ifdef HAFIF
    if(al<.45) discard;
#else
    { vec2 b=vec2((int(m2.w)>>8)==1?textureSize(uR2,0).xy:textureSize(uMs,0).xy); float lod=.5*log2(max(dot(gDx*b,gDx*b),dot(gDy*b,gDy*b))); al=mix(clamp((al-.5)/max(fwidth(al),.05)+.5,0.,1.),al,clamp(lod+.6,0.,1.)); if(al<.03) discard; }
#endif
#endif
  }
#ifndef HAFIF
  if(m2.z>=0.){ // kabartma: ekran turevlerinden teget cerceve
    vec2 g=textureGrad(uNr,vec3(vUv,m2.z),gDx,gDy).rg*2.-1.; vec3 h=vec3(g,sqrt(max(0.,1.-dot(g,g)))); h=normalize(mix(vec3(0.,0.,1.),h,m1.z));
    vec3 q0=dFdx(vP),q1=dFdy(vP),S=q0*gDy.y-q1*gDx.y,T=q1*gDx.x-q0*gDy.x; float dt=gDx.x*gDy.y-gDx.y*gDy.x; S=S*sign(dt); T=T*sign(dt); S-=N*dot(N,S); T-=N*dot(N,T); float ls=dot(S,S),lt=dot(T,T);
    if(ls>1e-20&&lt>1e-20) N=normalize(S*inversesqrt(ls)*h.x+T*inversesqrt(lt)*h.y+N*h.z); }
#endif
  if(m2.y>=0.) puruz=textureGrad(uMs,vec3(vUv,m2.y),gDx,gDy).r;
  vec3 renk=m2.x>=0.?renkOku(int(m2.x)):m0.rgb;
  float NVg=clamp(dot(Ng,V),0.,1.); int sayfa=ekx&7; sayfa=sayfa==6?254:sayfa==7?255:sayfa; vec3 E,D=vec3(0.); float gorI=vEk.w/255.; vec4 dk=vGr;
  if(sayfa<6){ E=textureLod(uIsik,vec3(vI,float(sayfa)),0.).rgb; vec4 y=textureLod(uYon,vec3(vI,float(sayfa)),0.); /* mip yok: ince yuzeylerde komsu adalarin isigi karisirdi */ D=y.rgb*2.-1.; gorI=y.a; if(isk>0) dk=textureLod(uGor,vec3(vI,float(sayfa)),0.); } else E=sayfa==254?vE:vec3(.3);
  float q=1.-NVg,g=pow(puruz,1.724),q2=q*q; float dv=dot(D,V),q5=q2*q2*q,sv=g*(.531+.575*q+1.004*q5)*dv,bak=max(.1,(1.-.682*max(0.,1.-g/.322)*pow(q,3.445)+.232*g*q5)*(1.+sv/(1.+.479*max(0.,-sv)))+.102*g*dv*dv);
  if(sayfa<6) bak*=max(.2,1.+1.35*dot(N-Ng,D));
  vec3 dif=renk*E*bak*(1.-metal);
  if(uMod==3){ oRenk=vec4(E,uzak); return; }
#ifdef HAFIF
  float NV=max(NVg,.02);
  vec3 L=E; vec2 ab=texture(uLut,vec3(NV,puruz,ior)).rg; vec3 F=metal>.5?(renk*ab.x+ab.y)*(1.+.5*puruz):vec3(ab.x);
#ifdef SONDALI
  if(puruz<.5){ ivec2 iy; vec2 ag; sondaSec(vP,Ng,iy,ag); float Ep=sondaE(iy.x,Ng); vec3 s=sondaHuzme(iy.x,vP,Ng,reflect(-V,Ng),puruz<.1&&metal>.5?1.:max(puruz,.3)); /* aynadaki ayna: keskin sonda yakin esyayi buyutup lekeler */ L=sayfa==255?s:s*mix(1.,clamp(1.4*lum(E)/max(Ep,1e-4),0.,1.),.8); }
#endif
  if(isk>0&&gorI>.004&&puruz<.6) L+=isikYansi(isk,Ng,V,NV,puruz,vP,dk,sayfa==255?1e9:lum(E)/gorI)*gorI*clamp(puruz/.12,0.,1.);
  vec3 c=dif+L*F+(m3.y>0.?renkOku(int(m2.x))*m3.y:vec3(0.)); if(uKirp>0.) c=kirp(c,uKirp);
#ifdef FILM
  oRenk=vec4(c*al,al*(1.-m3.z*lum(m0.rgb)));
#else
  oRenk=vec4(c,uzakKod(uzak));
#endif
#else
  float NV=clamp(dot(N,V),.015,1.);
  int cok=1; vec3 gn=vec3(0.); // ince parlak metal (sandalye ayagi, tel, kulp): huzmeyi genisletmek GGX kuyruguyla isik sizdirir; onun yerine piksel icindeki normal degisimi boyunca KROM ornek
  { vec3 a=dFdx(N),b=dFdy(N); float aa=dot(a,a),bb=dot(b,b),k=min(.2*(aa+bb),.03); if(metal>.5&&puruz<.25&&dz==0&&aa+bb>.002){ cok=KROM; float f=.5*atan(2.*dot(a,b),aa-bb); gn=a*cos(f)+b*sin(f); k=min(.02*dot(gn,gn),.01); } float a2=puruz*puruz; puruz=min(1.,sqrt(sqrt(a2*a2+k*(m2.z>=0.?.35:1.)))); }
  float alfa=puruz*puruz; vec3 R=reflect(-V,N); vec2 ab=texture(uLut,vec3(NV,puruz,ior)).rg; vec3 F=metal>.5?(renk*ab.x+ab.y)*(1.+.5*m1.x):vec3(ab.x); // metal: Corona'nin cok sekmeli enerji eklemesi (kurelerle olculdu)
  vec3 L=vec3(0.);
  float w=0.; vec3 Ld=vec3(0.);
  int y=yuvaBul(dz); if(y>=0){ w=uAyAg[y]; if(w>0.){ vec4 q=duzlemsel(y,uAyBoy[y],uAyPay[y],N,Ng,V,NV,alfa); Ld=q.rgb; w*=q.a; } }
  if(w<1.){ ivec2 iy; vec2 ag; sondaSec(vP,Ng,iy,ag); int n=cok>1?cok:ag.y>0.?2:1;
#ifdef KESIK
    ag=vec2(1.,0.); n=1; cok=1;
#endif

    for(int i=0;i<n;i++){ vec3 Ni=N,Ri=R,Ns=Ng; float nvi=NV,wi=i==0?ag.x:ag.y; int s=i==0?iy.x:iy.y;
      if(cok>1){ wi=1./float(KROM); s=fract(float(i)*.618034+.3)<ag.y?iy.y:iy.x; Ni=normalize(N+gn*((float(i)+.5)/float(KROM)-.5)); nvi=dot(Ni,V); if(nvi<.02) Ni=normalize(Ni+V*(.02-nvi)); nvi=clamp(dot(Ni,V),.015,1.); Ri=reflect(-V,Ni); Ns=Ni; }
      float k=1.; if(sayfa!=255){ k=lum(E)/max(sondaE(s,Ns),1e-4); k=mix(clamp(k*uAyar.y,0.,1.),clamp(k,0.,2.),smoothstep(.2,.5,puruz)); }
      L+=wi*k*sondaHuzme(s,vP,Ns,Ri,dz>0&&w<=0.?(puruz<.1?1.:max(puruz,.42)):puruz); /* duzlemi o an cizilmeyen ayna / zemin (aynadaki ayna): sonda keskin okunursa tirtikli lekeler cikar */ if(isk>0&&gorI>.004&&(i==0||cok>1)) L+=(cok>1?wi:1.)*isikYansi(isk,Ni,V,nvi,puruz,vP,dk,sayfa==255?1e9:lum(E)/gorI)*gorI*clamp(puruz/.12,0.,1.); } }
  L=mix(L,Ld,w); vec3 yan=L*F; vec3 c=(uMod==2?vec3(0.):dif)+(uMod==1?vec3(0.):yan)+(m3.y>0.&&uMod!=1&&uMod!=2?renkOku(int(m2.x))*m3.y:vec3(0.));
  c=min(c,vec3(14.)/uPoz); // MSAA dogrusal cozuldugu icin cok parlak tek ornek kenari tirtikli yapardi; 14 zaten beyaz
#ifdef FILM
  oRenk=vec4(c*al,al*(1.-m3.z*lum(m0.rgb)));
#elif defined(KESIK)
  oRenk=vec4(c,al);
#else
  oRenk=vec4(c,dz>0?float(dz)+1.+min(.98,.15*lum(F)+1.-exp(-2.5*lum(yan)*uPoz)):0.); // yuva dagitimi: ekranda gorunen yansima parlakligi
#endif
#ifdef DENEME
  if(uMod==4) oRenk.rgb=N*.5+.5; if(uMod==5) oRenk.rgb=L; if(uMod==6) oRenk.rgb=vec3(puruz); if(uMod==7) oRenk.rgb=vec3(float(mi),float(dz),float(sayfa)); if(uMod==8) oRenk.rgb=F; if(uMod==10) oRenk.rgb=vec3(NVg); if(uMod==11) oRenk.rgb=vP; if(uMod==12) oRenk.rgb=L; if(uMod==13) oRenk.rgb=vec3(isk==0?0.:exp2(float(isk)-4.),gorI,isk>0?.2*lum(isikYansi(isk,N,V,NV,puruz,vP,dk,lum(E)/max(gorI,.004))):0.); if(uMod==14) oRenk.rgb=vec3(w,puruz,0.); if(uMod==15) oRenk.rgb=vec3(dot(D,V),dot(D,Ng),g); if(uMod==16) oRenk.rgb=renk*E*(1.-metal); if(uMod==17||uMod==18){ ivec2 iy; vec2 ag; sondaSec(uGoz,V,iy,ag); oRenk.rgb=sondaTek(iy.x,-V,uMod==17?.36:0.); }
  if(uMod==19){ vec3 A=normalize(abs(Ng.y)<.9?cross(vec3(0.,1.,0.),Ng):vec3(1.,0.,0.)),B=cross(Ng,A),tp=vec3(0.); float tw=0.,a2=alfa*alfa; ivec2 iy; vec2 ag; sondaSec(vP,Ng,iy,ag); for(int i=0;i<256;i++){ float u=(float(i)+.5)/256.,f=6.2831853*fract(float(i)*.61803399),c2=(1.-u)/(1.+(a2-1.)*u),c=sqrt(c2),s=sqrt(max(0.,1.-c2)); vec3 H=A*s*cos(f)+B*s*sin(f)+Ng*c,Li=reflect(-V,H); float nl=dot(Ng,Li),vh=dot(V,H); if(nl<=0.||vh<=0.) continue; float gv=nl*sqrt(NV*NV*(1.-a2)+a2),gl=NV*sqrt(nl*nl*(1.-a2)+a2),wg=2.*nl*NV/(gv+gl)*vh/(NV*c); vec3 Lq=sondaHuzme(iy.x,vP,Ng,Li,0.); if(lum(Lq)>40.) continue; tp+=wg*Lq; tw+=wg; } oRenk.rgb=tp/tw; }
  if(uMod==20){ ivec2 iy; vec2 ag; sondaSec(vP,Ng,iy,ag); oRenk.rgb=sondaHuzme(iy.x,vP,Ng,R,puruz); }
#endif
#endif
}`;
const G_ISIKK = G_BAS + 'uniform mat4 viewMatrix,projectionMatrix,modelMatrix; in vec3 position; in vec3 isima; out vec3 vP; out vec3 vL; void main(){ vP=position; vL=isima; gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.); }';
const G_ISIKP = G_BAS + 'uniform vec3 uGoz; uniform float uKod; uniform vec4 uDuz; in vec3 vP; in vec3 vL; layout(location=0) out highp vec4 oRenk; void main(){ float uz=length(uGoz-vP); if(uKod>.5){ float h=max(0.,dot(uDuz.xyz,vP)-uDuz.w),e=uDuz.w-dot(uDuz.xyz,uGoz),d=uz*h/max(h+e,1e-4); uz=1.+d/(d+2.)/16.; } oRenk=vec4(vL,uz); }';
/* yansima gecisinin maskesi: derinlik once 0 (hicbir sey gecmez), yansitan yuzeyin kendi ucgenleri 1 yazar. Boylece duvarin arkasindan, zeminin altindan gorunenler bulanikliga karismaz */
const G_MASKK = G_BAS + 'uniform mat4 viewMatrix,projectionMatrix; uniform vec4 uDuz; in vec3 position; out float vU; void main(){ vU=dot(uDuz.xyz,position)-uDuz.w; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); gl_Position.z=\n#ifdef DUVAR\n-gl_Position.w;\n#else\ngl_Position.w;\n#endif\n}',
  G_GOK = 'uniform sampler2D uGokD; uniform mat4 uGokT; uniform vec4 uGokE,uGok; vec3 gokOku(vec2 p){ if(uGokE.x<=0.) return uGok.rgb; vec2 n=p/uGokE.zw*2.-1.; vec4 a=uGokT*vec4(n,.9,1.),b=uGokT*vec4(n,-1.,1.); vec3 d=normalize(a.xyz/a.w-b.xyz/b.w); return pow(textureLod(uGokD,vec2(atan(d.x,-d.z)/6.2831853+.5,asin(clamp(d.y,-1.,1.))/3.14159265+.5),0.).rgb,vec3(2.2))*uGokE.x; }\n', // pencerenin disi: veri\\gok (es dikdortgen panorama, dogrusal = v^2.2 x olcek); yoksa duz renk
  G_MASKP = G_BAS + G_GOK + 'in float vU; layout(location=0) out highp vec4 oRenk; void main(){\n#ifdef DUVAR\nif(vU<.15) discard; oRenk=vec4(0.);\n#else\noRenk=vec4(gokOku(gl_FragCoord.xy),uGok.a);\n#endif\n}';
const G_TAMK = G_BAS + 'in vec3 position; out vec2 vUv; void main(){ vUv=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }';
const G_TON = `
vec3 coronaTon(vec3 isik,float p){ vec3 v=clamp(isik,0.,60000.)*p;
  v=vec3(.59719*v.r+.35458*v.g+.04823*v.b,.07600*v.r+.90834*v.g+.01566*v.b,.02840*v.r+.13383*v.g+.83777*v.b); v=(v*(v+.0245786)-.000090537)/(v*(.983729*v+.4329510)+.238081);
  v=vec3(1.60475*v.r-.53108*v.g-.07367*v.b,-.10208*v.r+1.10813*v.g-.00605*v.b,-.00327*v.r-.07276*v.g+1.07602*v.b); return pow(clamp(v,0.,1.),vec3(1./2.2)); }
vec3 coronaTonKum(vec3 isik,float ev,vec2 piksel){ vec3 e=coronaTon(isik,ev);
  vec3 p=fract(vec3(piksel.xyx)*vec3(.1031,.1030,.0973)); p+=dot(p,p.yzx+33.33); vec3 q=fract(vec3(piksel.yxy+71.7)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33);
  vec3 n=fract((p.xxy+p.yzz)*p.zyx)-fract((q.xxy+q.yzz)*q.zyx); return clamp(e+n/255.,0.,1.); }`;

function kur({ tuval, THREE: T }) {
  let R, gl, ayarK = Object.assign({}, KALITE.yuksek), kaliteAd = 'yuksek', cssEn = 1, cssBoy = 1, dpr = 1, en = 0, boy = 0, dinamik = 1, sn = null;
  let geo, uzK, kumeN = 0, kMn, kMx, kTur, kIlk, kSay, gorunur = null, gor = null, saydamlar = [], anaSahne, yanSahne, sonSahne, isiklarA = [], opak, on = null, onAcik = true, kesik, opakH, kesikH, rtAna = null, yuvalar = [], rtP = [], rtOlc = null, sondaHazir = false;
  let evElle = null, evFark = 0, evAna = 0, evHedef = 0, kesildi = true, kareNo = 0, gpuMs = 0, tasma = 0; const zamanlar = [], bilgiS = { cagri: 0, ucgen: 0 }, dzKutu = {};
  /* sahneye ozgu ayarlar: veri gelince ayarKur doldurur. SONDA: Max cm [x, y, z, oda, yeri sabit]; DUZLEM: keskin (ayna, cam) tam cozunurluk ister, digerleri puruzle bulanir, a = goze ne kadar carptigi (0: ayna gecisi yok) */
  let SONDA = [], DUZLEM = {}, ODA = {}, GOK = [0.86, 0.91, 0.965], UZAK = 60, ISK = 1; const EVK = { a: -1.146, b: -0.929, en: 8, az: -8 };
  function ayarKur() {
    const a = sn.ayar; SONDA = a.sondalar; GOK = a.gok; UZAK = a.uzak; U.uGok.value.set(GOK[0], GOK[1], GOK[2], 1 + UZAK / 16); /* aynada pencerenin disi da gok rengi */ Object.assign(EVK, a.pozlama); for (const o of sn.odalar) ODA[o.no] = { ev: o.ev, fark: o.olcumFark || 0, acik: [o.no, ...(o.acik || [])] }; for (const d of sn.duzlemler) DUZLEM[d[0]] = { a: d[6], keskin: d[7] };
    ISK = Math.max(1, sn.yansiyan.reduce((t, g) => t + g.length, 0)); U.uSonda.value = SONDA.map(s => new T.Vector4(s[0] / 100, s[2] / 100, -s[1] / 100, 0)); U.uIskK.value = Array.from({ length: ISK * 4 }, () => new T.Vector3()); U.uIskL.value = Array.from({ length: ISK }, () => new T.Vector3());
  }
  const D2 = new T.Vector3(), U = {
    uR4: { value: null }, uR2: { value: null }, uR1: { value: null }, uMs: { value: null }, uNr: { value: null }, uIsik: { value: null }, uYon: { value: null }, uGor: { value: null }, uLut: { value: null }, uSonA: { value: null }, uSonB: { value: null }, uMal: { value: null },
    uAy0: { value: null }, uAy1: { value: null }, uAy2: { value: null }, uAy3: { value: null }, uAyNo: { value: new T.Vector4(-1, -1, -1, -1) }, uAyAg: { value: new T.Vector4() }, uAyBoy: { value: [0, 1, 2, 3].map(() => new T.Vector4(1, 1, 1, 1)) }, uAyPay: { value: new T.Vector4(1, 1, 1, 1) },
    uGoz: { value: new T.Vector3() }, uPoz: { value: 1 }, uEkran: { value: new T.Vector4(1, 1, 1, 1) }, uSonda: { value: [] }, uIzgara: { value: new T.Vector4() }, uMod: { value: 0 }, uDon: { value: new Int32Array([4, 4]) }, uKirp: { value: 0 }, uAyar: { value: new T.Vector4(0.2, 1.4, 1, 0.55) }, uIskK: { value: [] }, uIskL: { value: [] }, uIskG: { value: new Int32Array(16) }, uLtc: { value: 0 }, uKod: { value: 0 }, uDuz: { value: new T.Vector4() }, uGok: { value: new T.Vector4(0, 0, 0, 1.06) }, uGokD: { value: null }, uGokT: { value: new T.Matrix4() }, uGokE: { value: new T.Vector4(0, 1, 1, 1) }
  };
  const kamera = new T.PerspectiveCamera(60, 1, 0.05, 60), kamY = new T.PerspectiveCamera(60, 1, 0.05, 60); kamera.rotation.order = 'YXZ'; kamY.matrixAutoUpdate = false; kamY.matrixWorldAutoUpdate = false;
  const YANSIT = new T.Matrix4(), BIRIM = new T.Matrix4(), VP = new T.Matrix4(), M1 = new T.Matrix4();
  const bekleKare = () => new Promise(r => setTimeout(r, 0));

  /* ------------------------------------------------ yardimcilar */
  const ham = (v, f, tan, ek) => new T.RawShaderMaterial(Object.assign({ glslVersion: T.GLSL3, vertexShader: v, fragmentShader: f, defines: tan || {}, uniforms: U, toneMapped: false }, ek));
  const tamUcgen = (() => { const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); return g; });
  let tamGeo, tamSahne, tamAg; const tamKam = new T.Camera();
  function tamEkran(mat, hedef, kat, mip) { if (!tamAg) { tamGeo = tamUcgen(); tamAg = new T.Mesh(tamGeo, mat); tamAg.frustumCulled = false; tamSahne = new T.Scene(); tamSahne.add(tamAg); tamSahne.matrixWorldAutoUpdate = false; } tamAg.material = mat; R.setRenderTarget(hedef, kat || 0, mip || 0); R.render(tamSahne, tamKam); }
  const tamMat = (f, u) => new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: G_TAMK, fragmentShader: G_BAS + 'in vec2 vUv; layout(location=0) out highp vec4 oRenk;\n' + f, uniforms: u, depthTest: false, depthWrite: false, toneMapped: false });
  let gokMat = null; /* k: kamera, a: alfa kanali, W x H: cizim alani; arkadaki gogu cizer */
  function gokAyar(k, W, H, a) { U.uGokT.value.multiplyMatrices(k.projectionMatrix, k.matrixWorldInverse).invert(); U.uGokE.value.y = a; U.uGokE.value.z = W; U.uGokE.value.w = H; }
  function gokCiz(k, hedef, yuz, W, H, a) { temizle(GOK[0], GOK[1], GOK[2], a); if (U.uGokE.value.x <= 0) return; if (!gokMat) gokMat = tamMat(G_GOK + 'void main(){ oRenk=vec4(gokOku(gl_FragCoord.xy),uGokE.y); }', U); gokAyar(k, W, H, a); tamEkran(gokMat, hedef, yuz); }
  /* bircok indeks araligini tek cagriyla cizen ag (three'nin BatchedMesh cizim yolu) */
  function yigin(mat, enCok) { const m = new T.Mesh(geo, mat); Object.assign(m, { isBatchedMesh: true, _multiDrawStarts: new Int32Array(enCok), _multiDrawCounts: new Int32Array(enCok), _multiDrawCount: 0, _multiDrawInstances: null, _matricesTexture: null, _indirectTexture: null, _colorsTexture: null, frustumCulled: false, matrixAutoUpdate: false, matrixWorldAutoUpdate: false }); return m; }
  function temizle(r, g, b, a, z) { R.state.buffers.color.setMask(true); R.state.buffers.depth.setMask(true); gl.clearBufferfv(gl.COLOR, 0, [r, g, b, a]); gl.clearBufferfv(gl.DEPTH, 0, [z === undefined ? 1 : z]); }

  /* ------------------------------------------------ dokular */
  let malTablo = null; /* malzeme tablosu: x 0..3; x 4'ten sonrasi sonda izgarasi (10 cm'lik hucre -> 4 aday). Tek dokuda: ekran karti golgelendirici basina 16 doku verir */
  let resimBekle = 0; const resim = new Map(); function resimAl(veri, a) { if (!resim.has(a)) { const p = veri.resim('doku_' + a, { imageOrientation: 'flipY' }); p.catch(() => { }); resim.set(a, p); } } // cozme isi arka planda, geometri okunurken baslar
  async function dokular(veri, ilerle) {
    const ml = sn.malzemeler, taban = ad => ad.replace(/\.[^.]+$/, ''), KUCUK = kaliteAd === 'dusuk' ? 0.5 : 1;
    const dizi = { r4: [], r2: [], r1: [], ms: [], nr: [] }, yer = new Map();
    const koy = (d, is) => { const k = is.anahtar; if (yer.has(k)) return yer.get(k); const no = dizi[d].length; if (no > 255) throw new Error('Doku sayısı fazla: ' + d); dizi[d].push(is); const kod = d === 'r4' ? no : d === 'r2' ? 256 + no : d === 'r1' ? 512 + no : d === 'ms' ? 768 + no : no; yer.set(k, kod); return kod; };
    const katman = f => ({ 4096: 'r4', 2048: 'r2' })[sn.ayar.doku[f]] || 'r1';
    const tablo = new Float32Array(ml.length * 4 * 4), iorlar = [];
    ml.forEach((m, i) => {
      const t = i * 16, y = [-1, -1, -1, -1]; let r = m.renkLin || [1, 1, 1], tur = 0, isima = 0;
      if (m.tur === 'isik') { tur = 1; if (m.isimaDoku) { y[0] = koy(katman(m.isimaDoku), { anahtar: 'c' + m.isimaDoku, renk: m.isimaDoku }); r = [m.isima, m.isima, m.isima]; } else r = m.isimaRenkLin.map(v => v * m.isima); }
      else {
        const yaprak = m.renkDoku && m.opaklikDoku && katman(m.renkDoku) === 'r2'; // renk ve opaklik ayni boydaysa tek dokuda (alfa)
        if (m.renkDoku) { y[0] = koy(katman(m.renkDoku), { anahtar: 'c' + m.renkDoku + (yaprak ? '|' + m.opaklikDoku : ''), renk: m.renkDoku, alfa: yaprak ? m.opaklikDoku : null }); }
        if (m.puruzDoku) y[1] = koy('ms', { anahtar: 'p' + m.puruzDoku, tek: m.puruzDoku, gama: 1 }) - 768;
        if (m.normalDoku) y[2] = koy('nr', { anahtar: 'n' + m.normalDoku, normal: m.normalDoku }); else if (m.kabartmaDoku) y[2] = koy('nr', { anahtar: 'h' + m.kabartmaDoku, yukseklik: m.kabartmaDoku, miktar: m.kabartmaMiktar });
        if (m.opaklikDoku) y[3] = yaprak ? y[0] : koy('ms', { anahtar: 'o' + m.opaklikDoku, tek: m.opaklikDoku, gama: 2.2 }) - 768;
        if (m.isima > 0) isima = m.isima;
      }
      const ior = m.metal ? 0 : m.ior || 1.5; let k = iorlar.indexOf(ior); if (k < 0) { k = iorlar.length; iorlar.push(ior); }
      const cam = m.kirilma >= 0.99; m.cam = cam; m.lutKat = k;
      tablo.set([r[0], r[1], r[2], tur, m.puruz === undefined ? 1 : m.puruz, m.metal ? 1 : 0, m.normalDoku ? m.kabartmaMiktar : 1, cam ? ior : k, y[0], y[1], y[2], y[3], m.opaklik === undefined ? 1 : m.opaklik, isima, m.kirilma || 0, cam ? (/nerv[uü]r|flute|reeded|buzlu/i.test(m.ad || '') ? 2 : m.ince ? 1 : 0) : 0], t);
    });
    malTablo = tablo;
    // kaynak resimler bir kez cozulur, hedef katmana karttaki golgelendiriciyle yazilir (gama 2.2 -> dogrusal; sRGB hedef kendisi kodlar)
    const adlar = new Set(); for (const d in dizi) for (const i of dizi[d]) for (const k of ['renk', 'alfa', 'tek', 'normal', 'yukseklik']) if (i[k]) adlar.add(taban(i[k]));
    const say = new Map(); for (const d in dizi) for (const i of dizi[d]) for (const k of ['renk', 'alfa', 'tek', 'normal', 'yukseklik']) if (i[k]) say.set(taban(i[k]), (say.get(taban(i[k])) || 0) + 1);
    for (const a of adlar) resimAl(veri, a);
    const kt = new Map(); async function kaynak(f) { const a = taban(f); let t = kt.get(a); if (!t) { const b = await resim.get(a); t = new T.Texture(b); t.flipY = false; t.premultiplyAlpha = false; t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = 4; t.needsUpdate = true; kt.set(a, t); } return t; }
    const birak = f => { const a = taban(f), n = say.get(a) - 1; say.set(a, n); if (!n) { const t = kt.get(a); if (t) { t.dispose(); if (t.image && t.image.close) t.image.close(); kt.delete(a); } } };
    const u = { uA: { value: null }, uB: { value: null }, uTur: { value: 0 }, uGama: { value: 2.2 }, uMik: { value: 0 } };
    const mat = tamMat(`uniform sampler2D uA,uB; uniform int uTur; uniform float uGama,uMik; float y(vec2 p){ return pow(texture(uA,p).r,2.2); }
      void main(){ if(uTur==0) oRenk=vec4(pow(texture(uA,vUv).rgb,vec3(2.2)),1.); else if(uTur==1) oRenk=vec4(pow(texture(uA,vUv).rgb,vec3(2.2)),pow(texture(uB,vUv).r,2.2)); else if(uTur==2) oRenk=vec4(pow(texture(uA,vUv).r,uGama));
        else if(uTur==3){ vec3 n=texture(uA,vUv).rgb*2.-1.; n.y=-n.y; n=normalize(n); oRenk=vec4(n.xy*.5+.5,0.,1.); }
        else { vec2 h=1./vec2(textureSize(uA,0)); float a=y(vUv+vec2(h.x,0.))-y(vUv-vec2(h.x,0.)),b=y(vUv+vec2(0.,h.y))-y(vUv-vec2(0.,h.y)); vec3 n=normalize(vec3(-uMik*.00254*a/(2.*h.x),-uMik*.00254*b/(2.*h.y),1.)); oRenk=vec4(n.xy*.5+.5,0.,1.); } }`, u);
    const tarif = { r4: [4096, T.RGBAFormat, T.SRGBColorSpace], r2: [2048, T.RGBAFormat, T.SRGBColorSpace], r1: [1024, T.RGBAFormat, T.SRGBColorSpace], ms: [2048, T.RedFormat, T.NoColorSpace], nr: [2048, T.RGFormat, T.NoColorSpace] };
    let is = 0; const toplam = Object.values(dizi).reduce((a, d) => a + d.length, 0); let bayt = 0;
    const isler = []; for (const d in dizi) {
      const [b0, fmt, uzay] = tarif[d], b = Math.round(b0 * KUCUK * (((window.GEZINTI_AYAR || {}).dokuOlcek || {})[d] || 1)), L = dizi[d], rt = new T.WebGLArrayRenderTarget(b, b, Math.max(1, L.length), { format: fmt, type: T.UnsignedByteType, colorSpace: uzay, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, anisotropy: ayarK.aniso, depthBuffer: false });
      rt.texture.mipmapsAutoUpdate = false; rt.kalan = L.length; bayt += b * b * L.length * 4 / 3 * (fmt === T.RedFormat ? 1 : fmt === T.RGFormat ? 2 : 4); U[{ r4: 'uR4', r2: 'uR2', r1: 'uR1', ms: 'uMs', nr: 'uNr' }[d]].value = rt.texture;
      L.forEach((q, i) => { const s = { q, i, rt, f: q.renk || q.tek || q.normal || q.yukseklik, var: false }; s.soz = Promise.all([resim.get(taban(s.f)), q.alfa ? resim.get(taban(q.alfa)) : null]).then(() => { s.var = true; }); s.soz.catch(() => { }); isler.push(s); });
    }
    while (isler.length) { // cozulmesi biten resim siradan once islenir
      let n = isler.findIndex(s => s.var); if (n < 0) { const tb = performance.now(); await Promise.race(isler.map(s => s.soz)); resimBekle += performance.now() - tb; n = Math.max(0, isler.findIndex(s => s.var)); }
      const { q, i, rt, f } = isler.splice(n, 1)[0]; u.uA.value = await kaynak(f); u.uB.value = q.alfa ? await kaynak(q.alfa) : null; u.uTur.value = q.renk ? (q.alfa ? 1 : 0) : q.tek ? 2 : q.normal ? 3 : 4; u.uGama.value = q.gama || 1; u.uMik.value = q.miktar || 0;
      if (!--rt.kalan) rt.texture.mipmapsAutoUpdate = true; mat.uniformsNeedUpdate = true; tamEkran(mat, rt, i); birak(f); if (q.alfa) birak(q.alfa); ilerle(++is / toplam); if (is % 3 === 0) await bekleKare();
    }
    R.setRenderTarget(null); bilgiS.dokuMB = bayt / 1048576; lutKur(iorlar, await veri.dizi('ltc', Uint16Array));
    if (veri.varMi && veri.varMi('gok')) { const g = await veri.resim('gok', { imageOrientation: 'flipY' }), t = new T.Texture(g); t.flipY = false; t.colorSpace = T.NoColorSpace; t.generateMipmaps = false; t.minFilter = t.magFilter = T.LinearFilter; t.wrapS = T.RepeatWrapping; t.needsUpdate = true; U.uGokD.value = t; U.uGokE.value.x = (window.GEZINTI_AYAR && window.GEZINTI_AYAR.gokOlcek) || 16; }
    let is2 = 0; sn.yansiyan.forEach((g, i) => { U.uIskG.value.set([is2, g.length], (i + 1) * 2); for (const q of g) { q.k.forEach((k, e) => U.uIskK.value[is2 * 4 + e].fromArray(k)); U.uIskL.value[is2++].fromArray(q.isima); } });
  }
  /* yansima katsayisi tablosu: x = NV, y = puruz, kat = kirilma indisi (kat 0: metal, r = renk carpani, g = kenar) - Corona ile olculerek dogrulandi: GGX, alfa = puruz^2, bagli Smith */
  function lutKur(iorlar, ltc) {
    const rt = new T.WebGLArrayRenderTarget(64, 64, iorlar.length + 1, { format: T.RGBAFormat, type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false, generateMipmaps: false }), u = { uN: { value: 0 } };
    const m = tamMat(`uniform float uN; float fr(float c,float n){ float g=sqrt(max(0.,n*n-1.+c*c)),A=(g-c)/(g+c),B=(c*(g+c)-1.)/(c*(g-c)+1.); return .5*A*A*(1.+B*B); }
      void main(){ float nv=clamp((gl_FragCoord.x-.5)/63.,.008,1.),p=max((gl_FragCoord.y-.5)/63.,.02),a=p*p,a2=a*a; vec3 V=vec3(sqrt(max(0.,1.-nv*nv)),0.,nv); vec2 s=vec2(0.);
        for(int i=0;i<512;i++){ float x=(float(i)+.5)/512.; uint b=uint(i); b=(b<<16u)|(b>>16u); b=((b&0x55555555u)<<1u)|((b&0xAAAAAAAAu)>>1u); b=((b&0x33333333u)<<2u)|((b&0xCCCCCCCCu)>>2u); b=((b&0x0F0F0F0Fu)<<4u)|((b&0xF0F0F0F0u)>>4u); b=((b&0x00FF00FFu)<<8u)|((b&0xFF00FF00u)>>8u); float y=float(b)*2.3283064365386963e-10;
          float ph=6.2831853*x,ct=sqrt(max(0.,(1.-y)/(1.+(a2-1.)*y))),st=sqrt(max(0.,1.-ct*ct)); vec3 H=vec3(st*cos(ph),st*sin(ph),ct),L=reflect(-V,H); float nl=L.z,vh=max(dot(V,H),1e-4); if(nl<=0.) continue;
          float gv=nl*sqrt(nv*nv*(1.-a2)+a2),gl=nv*sqrt(nl*nl*(1.-a2)+a2),g=2.*nl*nv/(gv+gl)*vh/(ct*nv); if(uN<1.){ float f=pow(1.-vh,5.); s+=vec2(1.-f,f)*g; } else s.x+=fr(vh,uN)*g; }
        oRenk=vec4(s/512.,0.,1.); }`, u);
    iorlar.forEach((n, i) => { u.uN.value = n; m.uniformsNeedUpdate = true; tamEkran(m, rt, i); });
    const t = new T.DataTexture(ltc.slice(0, 64 * 64 * 4), 64, 64, T.RGBAFormat, T.HalfFloatType); t.minFilter = t.magFilter = T.NearestFilter; t.needsUpdate = true; const k = tamMat('uniform sampler2D uA; void main(){ oRenk=texelFetch(uA,ivec2(gl_FragCoord.xy),0); }', { uA: { value: t } }); tamEkran(k, rt, iorlar.length); t.dispose(); k.dispose(); U.uLtc.value = iorlar.length;
    R.setRenderTarget(null); U.uLut.value = rt.texture;
  }

  /* ------------------------------------------------ geometri ve isik */
  function isikDokular(isik, yon, gori, gd) {
    const b = sn.isikSayfa, SS = sn.isikSayfaSay, mip = []; let o = 0;
    for (let m = 0; m < sn.isikMip; m++) { const w = b >> m, uz = w * w * SS; mip.push({ data: isik.subarray(o, o + uz), width: w, height: w }); o += uz; }
    const t = new T.CompressedArrayTexture(mip, b, b, SS, T.RGB_BPTC_UNSIGNED_Format, T.HalfFloatType); t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.wrapS = t.wrapT = T.ClampToEdgeWrapping; t.colorSpace = T.NoColorSpace; t.needsUpdate = true; U.uIsik.value = t;
    const y = b / 2, d = new Uint8Array(y * y * 4 * SS); for (let i = 0, j = 0; j < yon.length; i += 4, j += 3) { d[i] = yon[j]; d[i + 1] = yon[j + 1]; d[i + 2] = yon[j + 2]; d[i + 3] = gori[i >> 2]; }
    const q = new T.DataArrayTexture(d, y, y, SS); q.format = T.RGBAFormat; q.minFilter = q.magFilter = T.LinearFilter; q.generateMipmaps = false; q.needsUpdate = true; U.uYon.value = q; const n4 = gd.length / 4, dd = new Uint8Array(gd.length); for (let e = 0; e < 4; e++) { let on = 0; for (let i = 0, o = e * n4, j = e; i < n4; i++, j += 4) { on = (on + gd[o + i]) & 255; dd[j] = on; } }
    const r = new T.DataArrayTexture(dd, y, y, SS); r.format = T.RGBAFormat; r.minFilter = r.magFilter = T.LinearFilter; r.generateMipmaps = false; r.needsUpdate = true; U.uGor.value = r; bilgiS.dokuMB += dd.length / 1048576; bilgiS.dokuMB += (isik.length + d.length) / 1048576;
  }
  function geometriKur(v) {
    geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(v.konum, 3)); geo.setAttribute('nrm', new T.BufferAttribute(v.normal, 2, true)); geo.setAttribute('uv', new T.BufferAttribute(v.uv, 2)); geo.setAttribute('isikUv', new T.BufferAttribute(v.isikuv, 2, true));
    geo.setAttribute('ek', new T.BufferAttribute(v.ek, 4)); geo.setAttribute('gordik', new T.BufferAttribute(v.gordik, 4, true)); geo.setAttribute('tepe', new T.BufferAttribute(v.tepe, 1)); const u = v.ucgen; let on = 0; for (let i = 0; i < u.length; i++) { const f = u[i]; on = (on + ((f >>> 1) ^ -(f & 1))) | 0; u[i] = on; } geo.setIndex(new T.BufferAttribute(u, 1)); geo.boundingSphere = new T.Sphere(new T.Vector3(), 1e4);
    // duzlemlerin uzandigi kutular (ekranda kapladigi alan icin)
    for (let i = 0; i < u.length; i++) { const p = v.ek[u[i] * 4 + 2] & 31; if (!p) continue; const k = dzKutu[p] || (dzKutu[p] = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]); for (let e = 0; e < 3; e++) { const q = v.konum[u[i] * 3 + e]; if (q < k[e]) k[e] = q; if (q > k[e + 3]) k[e + 3] = q; } }
    kumeN = sn.kumeler.length; uzK = new Float32Array(kumeN); kMn = new Float32Array(kumeN * 3); kMx = new Float32Array(kumeN * 3); kTur = new Uint8Array(kumeN); kIlk = new Int32Array(kumeN); kSay = new Int32Array(kumeN); sn.kumeler.forEach((k, i) => { kTur[i] = k[0]; kIlk[i] = k[2] * 4; kSay[i] = k[3]; kMn.set(k.slice(4, 7), i * 3); kMx.set(k.slice(7, 10), i * 3); }); maskeKur(v);
  }
  function isikAgi(liste, mat) {
    const P = [], C = []; for (const l of liste) { const [x, y, z, o] = l.m, s = Math.sign(1), kose = []; if (l.disk) for (let i = 0; i < 32; i++) { const a = i / 32 * 2 * Math.PI; kose.push([Math.cos(a) * l.en, Math.sin(a) * l.en]); } else kose.push([-l.en / 2, -l.boy / 2], [l.en / 2, -l.boy / 2], [l.en / 2, l.boy / 2], [-l.en / 2, l.boy / 2]);
      const n = kose.map(k => [0, 1, 2].map(e => o[e] + x[e] * k[0] + y[e] * k[1])); for (let i = 1; i + 1 < n.length; i++) { P.push(...n[0], ...n[i + 1], ...n[i]); for (let q = 0; q < 3; q++) C.push(...l.isima); } } // on yuz yerel -Z
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('isima', new T.BufferAttribute(new Float32Array(C), 3)); const m = new T.Mesh(g, mat); m.frustumCulled = false; m.matrixAutoUpdate = false; m.matrixWorldAutoUpdate = false; return m;
  }
  const saydamAyar = { transparent: true, depthWrite: false, blending: T.CustomBlending, blendEquation: T.AddEquation, blendSrcAlpha: T.ZeroFactor, blendDstAlpha: T.OneFactor };
  const matlar = {}; let maske = null; const maskeAra = {};
  function maskeKur(v) { // her duzlemin ucgenleri kendi araliginda
    const u = v.ucgen, L = {}; for (let i = 0; i < u.length; i += 3) { const p = v.ek[u[i] * 4 + 2] & 31; if (p) (L[p] || (L[p] = [])).push(u[i], u[i + 1], u[i + 2]); } const I = []; for (const p in L) { maskeAra[p] = [I.length, L[p].length]; for (const x of L[p]) I.push(x); }
    const dp = []; for (const [x0, z0, x1, z1] of sn.duvar) dp.push(x0, 0, z0, x1, 0, z1, x1, 2.3, z1, x0, 0, z0, x1, 2.3, z1, x0, 2.3, z0); // boydan boya duvarlar: arkalarinda kalan yuzey yansimaya katilmaz
    const g = new T.BufferGeometry(); g.setAttribute('position', geo.attributes.position); g.setIndex(new T.BufferAttribute(new Uint32Array(I), 1)); g.boundingSphere = geo.boundingSphere; const m = ham(G_MASKK, G_MASKP, {}, { depthFunc: T.AlwaysDepth, side: T.DoubleSide }); maske = new T.Mesh(g, m); maske.frustumCulled = false; maske.matrixAutoUpdate = maske.matrixWorldAutoUpdate = false; maske.sahne = new T.Scene(); maske.sahne.matrixWorldAutoUpdate = false; maske.sahne.add(maske); maske.zemin = m; maske.duvar = ham(G_MASKK, G_MASKP, { DUVAR: 1 }, { depthFunc: T.AlwaysDepth, side: T.DoubleSide }); maske.duvarGeo = new T.BufferGeometry(); maske.duvarGeo.setAttribute('position', new T.BufferAttribute(new Float32Array(dp), 3)); maske.duvarGeo.boundingSphere = geo.boundingSphere; maske.duvarVar = dp.length > 0; maske.zeminGeo = g;
  }
  function malzemeleriKur() {
    const yuzey = G_YUZEY(SONDA.length, ISK), y = (tan, ek) => ham(G_KOSE, yuzey, tan, ek), CARP = Object.assign({}, saydamAyar, { blendSrc: T.ZeroFactor, blendDst: T.SrcColorFactor }), EKLE = Object.assign({}, saydamAyar, { blendSrc: T.OneFactor, blendDst: T.OneFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneFactor, blendEquationAlpha: T.MaxEquation }), FILM = Object.assign({}, saydamAyar, { blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor });
    Object.assign(matlar, { opak: y({}), kesik: y({ KESIK: 1 }, { alphaToCoverage: true }), camCarp: y({ CAM_CARP: 1 }, CARP), camEk: y({ CAM_EK: 1 }, EKLE), film: y({ FILM: 1 }, FILM), opakH: y({ HAFIF: 1, SONDALI: 1 }), kesikH: y({ HAFIF: 1, KESIK: 1 }), filmH: y({ HAFIF: 1, FILM: 1 }, FILM), camCarpH: y({ HAFIF: 1, CAM_CARP: 1 }, CARP), opakS: y({ HAFIF: 1 }), on: ham(G_ONK, G_ONP, {}, { colorWrite: false }) });
    matlar.isik = ham(G_ISIKK, G_ISIKP, {}, Object.assign({}, saydamAyar, { blendSrc: T.OneFactor, blendDst: T.OneFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneFactor, blendEquationAlpha: T.MinEquation }));
  }
  function sahneleriKur() {
    malzemeleriKur(); const n = kumeN; anaSahne = new T.Scene(); yanSahne = new T.Scene(); anaSahne.matrixWorldAutoUpdate = yanSahne.matrixWorldAutoUpdate = false;
    opak = yigin(matlar.opak, n); on = yigin(matlar.on, n); on._multiDrawStarts = opak._multiDrawStarts; on._multiDrawCounts = opak._multiDrawCounts; kesik = yigin(matlar.kesik, n); opakH = yigin(matlar.opakH, n); kesikH = yigin(matlar.kesikH, n);
    sn.kumeler.forEach((k, i) => { if (k[0] !== 2) return; const m = sn.malzemeler[k[10]], s = { i, mal: k[10], cam: m.cam, m: [(k[4] + k[7]) / 2, (k[5] + k[8]) / 2, (k[6] + k[9]) / 2], uz: 0 }; const tek = mt => { const a = yigin(mt, 1); a._multiDrawStarts[0] = kIlk[i]; a._multiDrawCounts[0] = kSay[i]; a._multiDrawCount = 1; return a; }; if (s.cam) { s.a = [tek(matlar.camCarp), tek(matlar.camEk)]; s.h = [tek(matlar.camCarpH)]; } else { s.a = [tek(matlar.film)]; s.h = [tek(matlar.filmH)]; } saydamlar.push(s); });
    // her yansiyan isigin yanindaki kumeler: gorunurluk tablosunda onlar yoksa isik da cizilmez (arada kalan duvar o gecis icin cizilmemis olabilir)
    isiklarA = sn.isiklar.filter(l => l.yansir).map(l => { const g = isikAgi([l], matlar.isik); g.gizliD = l.gizliDuzlem; g.gizliO = l.gizliOda; /* dahil / haric listeli isik: bu duzlemlerin yansimasinda ve bu odalarin sondalarinda gorunmez */ const p = g.geometry.attributes.position.array, a = [1e9, 1e9, 1e9], b = [-1e9, -1e9, -1e9]; for (let i = 0; i < p.length; i++) { a[i % 3] = Math.min(a[i % 3], p[i]); b[i % 3] = Math.max(b[i % 3], p[i]); } g.kume = []; for (let i = 0; i < kumeN; i++) { let u = 0; for (let e = 0; e < 3; e++) u = Math.max(u, kMn[i * 3 + e] - b[e], a[e] - kMx[i * 3 + e]); if (u < 0.15) g.kume.push(i); } return g; });
  }

  /* ------------------------------------------------ gorunurluk */
  const DZL = new Float64Array(24);
  function kesitDuzlem(m) { const e = m.elements; for (let i = 0; i < 6; i++) { const r = i >> 1, s = i & 1 ? -1 : 1; for (let k = 0; k < 4; k++) DZL[i * 4 + k] = e[k * 4 + 3] + s * e[k * 4 + r]; } }
  const icinde = k => { const a = k * 3; for (let i = 0; i < 24; i += 4) { const x = DZL[i], y = DZL[i + 1], z = DZL[i + 2]; if (x * (x > 0 ? kMx[a] : kMn[a]) + y * (y > 0 ? kMx[a + 1] : kMn[a + 1]) + z * (z > 0 ? kMx[a + 2] : kMn[a + 2]) + DZL[i + 3] < 0) return false; } return true; };
  function hucre(x, z) { if (!gor) return -1; const g = sn.gorunur, i = Math.floor((x * 100 - g.x0) / g.h), j = Math.floor((-z * 100 - g.y0) / g.h); if (i < 0 || j < 0 || i >= g.nx || j >= g.ny) return -1; const h = j * g.nx + i; return gor[h] ? h : -1; }
  const gorBit = (h, p, k) => { const g = sn.gorunur; return gor[g.nx * g.ny + (h * g.duzlem + p) * g.bayt + (k >> 3)] >> (k & 7) & 1; };
  function duzlemGorunur(h, p) { if (h < 0) return true; const g = sn.gorunur, a = g.nx * g.ny + (h * g.duzlem + p) * g.bayt; for (let i = 0; i < g.bayt; i++) if (gor[a + i]) return true; return false; }
  const sirK = [];
  /* kesit + onceden hesaplanmis gorunurluk -> cizim araliklari, yakindan uzaga */
  function sec(h, p, m, goz, o, k, sahne, saydamAd, ek, dz) {
    kesitDuzlem(m); sirK.length = 0; const S = [];
    for (let i = 0; i < kumeN; i++) {
      if (h >= 0 && !gorBit(h, p, i)) continue; if (!icinde(i)) continue; const a = i * 3;
      if (dz && dz[0] * (dz[0] > 0 ? kMx[a] : kMn[a]) + dz[1] * (dz[1] > 0 ? kMx[a + 1] : kMn[a + 1]) + dz[2] * (dz[2] > 0 ? kMx[a + 2] : kMn[a + 2]) < dz[3]) continue;
      if (kTur[i] === 2) { S.push(i); continue; } const x = Math.max(kMn[a] - goz.x, 0, goz.x - kMx[a]), y = Math.max(kMn[a + 1] - goz.y, 0, goz.y - kMx[a + 1]), z = Math.max(kMn[a + 2] - goz.z, 0, goz.z - kMx[a + 2]); uzK[i] = x * x + y * y + z * z; sirK.push(i);
    }
    sirK.sort((a, b) => uzK[a] - uzK[b]); let no = 0, nk = 0; for (const i of sirK) { if (kTur[i]) { k._multiDrawStarts[nk] = kIlk[i]; k._multiDrawCounts[nk++] = kSay[i]; } else { o._multiDrawStarts[no] = kIlk[i]; o._multiDrawCounts[no++] = kSay[i]; } bilgiS.ucgen += kSay[i] / 3; }
    o._multiDrawCount = no; k._multiDrawCount = nk; const c = sahne.children; c.length = 0; if (no && o === opak && onAcik) { on._multiDrawCount = no; c.push(on); } if (no) c.push(o); if (nk) c.push(k);
    const L = saydamlar.filter(s => S.includes(s.i)); for (const s of L) s.uz = (s.m[0] - goz.x) ** 2 + (s.m[1] - goz.y) ** 2 + (s.m[2] - goz.z) ** 2; L.sort((a, b) => b.uz - a.uz); for (const s of L) { for (const q of s[saydamAd]) c.push(q); bilgiS.ucgen += kSay[s.i] / 3; } if (ek) for (const g of isiklarA) if (!g.gizliD.includes(ek) && (h < 0 || g.kume.some(i => gorBit(h, p, i)))) c.push(g);
  }
  function matrisYaz(sahne, m) { for (const c of sahne.children) c.matrixWorld.copy(m); }

  /* ------------------------------------------------ sondalar */
  function sondaYerleri() {
    let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9; for (const o of sn.odalar) for (const d of o.d) { x0 = Math.min(x0, d[0]); z0 = Math.min(z0, d[1]); x1 = Math.max(x1, d[2]); z1 = Math.max(z1, d[3]); } x0 -= 0.4; z0 -= 0.4; x1 += 0.4; z1 += 0.4;
    const D = sn.duvar || [], kapali = (ax, az, bx, bz) => { const ux = bx - ax, uz = bz - az; for (const d of D) { const vx = d[2] - d[0], vz = d[3] - d[1], p = ux * vz - uz * vx; if (Math.abs(p) < 1e-9) continue; const wx = d[0] - ax, wz = d[1] - az, s = (wx * vz - wz * vx) / p, r = (wx * uz - wz * ux) / p; if (s > 0 && s < 1 && r > 0 && r < 1) return true; } return false; }; // araya duvar ya da kolon giren sonda sona atilir
    const k = 10, nx = Math.ceil((x1 - x0) * k), nz = Math.ceil((z1 - z0) * k), ms = sn.malzemeler.length, gx = nx + 4, gz = Math.max(nz, ms), t = new Float32Array(gx * gz * 4).fill(-1); for (let i = 0; i < ms; i++) t.set(malTablo.subarray(i * 16, i * 16 + 16), i * gx * 4);
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
      const x = x0 + (i + 0.5) / k, z = z0 + (j + 0.5) / k; let en = 1e9, oda = 0; for (const o of sn.odalar) for (const d of o.d) { const u = Math.hypot(Math.max(d[0] - x, 0, x - d[2]), Math.max(d[1] - z, 0, z - d[3])); if (u < en) { en = u; oda = o.no; } }
      const acik = ODA[oda].acik, hep = U.uSonda.value.map((s, n) => ({ n, o: SONDA[n][3], a: s.y < 0.9, u: Math.hypot(s.x - x, s.z - z), s })), kendi = hep.filter(s => acik.includes(s.o)), S = (kendi.length ? kendi : hep).map(q => { if (kapali(x, z, q.s.x, q.s.z)) q.u += 100; return q; }).sort((a, b) => a.u - b.u), al = S.filter(s => s.a).slice(0, 2), L = S.filter(s => !s.a).slice(0, 4 - al.length).concat(al); L.forEach((s, q) => { t[(j * gx + i + 4) * 4 + q] = s.n; });
    }
    const d = new T.DataTexture(t, gx, gz, T.RGBAFormat, T.FloatType); d.needsUpdate = true; U.uMal.value = d; U.uIzgara.value.set(x0, z0, k, 0);
  }
  async function sondalariKur(ilerle, harita) {
    if (harita) SONDA.forEach((s, i) => { if (s[4] || harita.oku(s[0], s[1]) >= 24) return; const [x, y] = harita.enYakinBos(s[0], s[1], 8); U.uSonda.value[i].set(x / 100, s[2] / 100, -y / 100, 0); }); // esyanin icine dusen sonda en yakin bosluga kayar
    sondaYerleri(); const B = SONDA_BOY, KN = SONDA_KAT.length, SI = new T.Scene(); SI.matrixWorldAutoUpdate = false; const dz = { type: T.HalfFloatType, format: T.RGBAFormat, depthBuffer: false, generateMipmaps: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter };
    const A = new T.WebGLArrayRenderTarget(B, B, SONDA.length, dz), Bl = new T.WebGLArrayRenderTarget(SONDA_BULANIK, SONDA_BULANIK, SONDA.length * SK, dz); bilgiS.dokuMB += (B * B * 8 + SONDA_BULANIK ** 2 * 8 * SK) * SONDA.length / 1048576;
    const kup = new T.WebGLCubeRenderTarget(B, { type: T.HalfFloatType, format: T.RGBAFormat, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, depthBuffer: true }), u = { uK: { value: kup.texture }, uP: { value: 0 }, uB: { value: 1 }, uOn: { value: 1 } };
    const m = tamMat(G_OKT + `uniform samplerCube uK; uniform float uP,uB,uOn;
      void main(){ vec2 e=((gl_FragCoord.xy-1.)/(uB-2.))*2.-1.; if(abs(e.x)>1.){ e.x=sign(e.x)*(2.-abs(e.x)); e.y=-e.y; } if(abs(e.y)>1.){ e.y=sign(e.y)*(2.-abs(e.y)); e.x=-e.x; } vec3 N=oktAc(e);
        if(uP<=0.){ oRenk=textureLod(uK,N,0.); return; } float uz=0.; vec3 T=normalize(cross(abs(N.y)<.9?vec3(0.,1.,0.):vec3(1.,0.,0.),N)),B=cross(N,T); float a=uP*uP,a2=a*a; vec3 s=vec3(0.); float w=0.;
        for(int i=0;i<96;i++){ float x=(float(i)+.5)/96.; uint b=uint(i); b=(b<<16u)|(b>>16u); b=((b&0x55555555u)<<1u)|((b&0xAAAAAAAAu)>>1u); b=((b&0x33333333u)<<2u)|((b&0xCCCCCCCCu)>>2u); b=((b&0x0F0F0F0Fu)<<4u)|((b&0xF0F0F0F0u)>>4u); b=((b&0x00FF00FFu)<<8u)|((b&0xFF00FF00u)>>8u); float y=float(b)*2.3283064365386963e-10;
          float ph=6.2831853*x,ct=sqrt(max(0.,(1.-y)/(1.+(a2-1.)*y))),st=sqrt(max(0.,1.-ct*ct)); vec3 H=T*(st*cos(ph))+B*(st*sin(ph))+N*ct,L=reflect(-N,H); float nl=dot(N,L); if(nl<=0.) continue; float t=ct*ct*(a2-1.)+1.,pdf=a2/(3.14159265*t*t)*.25; float lod=max(0.,.5*log2(4.*3.14159265/(96.*pdf)/(4.*3.14159265/(6.*${B}.*${B}.)))+1.); vec4 q=textureLod(uK,L,lod); s+=q.rgb*nl; uz+=q.a*nl; w+=nl; }
        oRenk=vec4(s,uz)/max(w,1e-4); }`, u);
    const YZ = [[[0, 0, -1], [0, -1, 0]], [[0, 0, 1], [0, -1, 0]], [[1, 0, 0], [0, 0, 1]], [[1, 0, 0], [0, 0, -1]], [[1, 0, 0], [0, -1, 0]], [[-1, 0, 0], [0, -1, 0]]], sag = new T.Vector3(), yuk = new T.Vector3(), ark = new T.Vector3();
    kamY.projectionMatrix.makePerspective(-0.05, 0.05, 0.05, -0.05, 0.05, UZAK, T.WebGLCoordinateSystem); kamY.projectionMatrixInverse.copy(kamY.projectionMatrix).invert(); U.uSonA.value = null; U.uSonB.value = null;
    for (let tur = 0; tur < 2; tur++) for (let s = 0; s < SONDA.length; s++) { // ikinci turda metaller ve camlar birinci turu yansitir
      const c = U.uSonda.value[s], oda = SONDA[s][3], ev = (ODA[oda] || {}).ev || 0; U.uKirp.value = Math.pow(2, ev); U.uPoz.value = 1; U.uGoz.value.set(c.x, c.y, c.z); opakH.material = tur ? matlar.opakH : matlar.opakS; kup.texture.mipmapsAutoUpdate = false; U.uKod.value = 0;
      const yuz = (y, isikli) => {
        sag.fromArray(YZ[y][0]); yuk.fromArray(YZ[y][1]); ark.crossVectors(sag, yuk); kamY.matrixWorld.makeBasis(sag, yuk, ark).setPosition(c.x, c.y, c.z); kamY.matrixWorldInverse.copy(kamY.matrixWorld).invert(); kup.texture.mipmapsAutoUpdate = y === 5; R.setRenderTarget(kup, y);
        if (isikli) { SI.children.length = 0; for (const l of isiklarA) if (!l.gizliO.includes(oda)) { l.matrixWorld.copy(BIRIM); SI.children.push(l); } R.render(SI, kamY); return; }
        VP.multiplyMatrices(kamY.projectionMatrix, kamY.matrixWorldInverse); sec(-1, 0, VP, U.uGoz.value, opakH, kesikH, yanSahne, 'h', null, null); matrisYaz(yanSahne, BIRIM); gokCiz(kamY, kup, y, kup.width, kup.height, UZAK / 1.2); R.render(yanSahne, kamY);
      };
      for (let y = 0; y < 6; y++) yuz(y, false);
      const hA = tur ? A : sondalariKur.a || (sondalariKur.a = A.clone()), hB = tur ? Bl : sondalariKur.b || (sondalariKur.b = Bl.clone());
      u.uB.value = SONDA_BULANIK; for (let k = 0; k < KN; k++) { u.uP.value = SONDA_KAT[k]; m.uniformsNeedUpdate = true; tamEkran(m, hB, s * SK + k); }
      for (let y = 0; y < 6; y++) yuz(y, true); u.uP.value = SONDA_KAT[KN - 1]; m.uniformsNeedUpdate = true; tamEkran(m, hB, s * SK + KN); u.uP.value = 0; u.uB.value = B; m.uniformsNeedUpdate = true; tamEkran(m, hA, s);
      if (s === SONDA.length - 1) { U.uSonA.value = hA.texture; U.uSonB.value = hB.texture; } if (s % 2) { gl.flush(); ilerle((tur * SONDA.length + s + 1) / (2 * SONDA.length)); await bekleKare(); }
    }
    sondalariKur.a.dispose(); sondalariKur.b.dispose(); sondalariKur.a = sondalariKur.b = null; kup.dispose(); opakH.material = matlar.opakH; U.uKirp.value = 0; sondaHazir = true; R.setRenderTarget(null);
  }

  /* ------------------------------------------------ hedefler */
  const yuvarla = (v, k) => Math.max(k, Math.ceil(v / k) * k);
  function hedefKur() {
    const e = Math.max(16, Math.round(cssEn * dpr)), b = Math.max(16, Math.round(cssBoy * dpr)), sinir = Math.min(1, Math.sqrt(2560 * 1440 / (e * b))), W = Math.round(e * ayarK.olcek * sinir), H = Math.round(b * ayarK.olcek * sinir);
    if (tuval.width !== e || tuval.height !== b) { R.setSize(e, b, false); } if (rtAna && en === W && boy === H && rtAna.samples === ayarK.msaa) return; en = W; boy = H;
    for (const r of [rtAna, ...yuvalar.map(y => y.rt), ...rtP]) if (r) r.dispose(); const HF = { type: T.HalfFloatType, format: T.RGBAFormat, minFilter: T.LinearFilter, magFilter: T.LinearFilter, generateMipmaps: false };
    rtAna = new T.WebGLRenderTarget(W, H, Object.assign({}, HF, { samples: ayarK.msaa, depthBuffer: true })); rtAna.resolveDepthBuffer = false;
    yuvalar = []; for (let i = 0; i < ayarK.yuvar; i++) { const kes = i === 0, k = kes ? ayarK.keskin : ayarK.yuvaOlcek, w = Math.round(W * k), h = Math.round(H * k); const rt = new T.WebGLRenderTarget(w, h, Object.assign({}, HF, { depthBuffer: true, samples: Math.min(4, ayarK.msaa), generateMipmaps: !kes, minFilter: kes ? T.LinearFilter : T.LinearMipmapLinearFilter })); rt.resolveDepthBuffer = false; yuvalar.push({ rt, w, h, keskin: kes, dz: 0, ag: 0 }); }
    rtP = []; let w = W, h = H; for (let i = 0; i < 6; i++) { w = Math.max(2, w >> 1); h = Math.max(2, h >> 1); rtP.push(new T.WebGLRenderTarget(w, h, Object.assign({}, HF, { depthBuffer: false }))); }
    if (!rtOlc) rtOlc = new T.WebGLRenderTarget(OE, OB, { type: T.FloatType, format: T.RGBAFormat, minFilter: T.NearestFilter, magFilter: T.NearestFilter, depthBuffer: false });
    bilgiS.hedefMB = (W * H * (8 * ayarK.msaa + 4 * ayarK.msaa + 8) + yuvalar.reduce((a, y) => a + y.w * y.h * (8 * (y.keskin ? 1 : 4 / 3) + 12 * Math.min(4, ayarK.msaa)), 0)) / 1048576; kesildi = true;
  }

  /* ------------------------------------------------ yansima duzlemleri: yuvalar, ekranda gercekten gorunen yansima payina gore dagitilir */
  const OE = 64, OB = 36, kaps = new Float32Array(32), kapsY = new Float32Array(32);
  function kapsHesap(hemen) { kapsY.fill(0); for (let i = 3; i < olcVeri.length; i += 4) { const a = olcVeri[i], p = Math.floor(a) - 1; if (p > 0 && p < 32) kapsY[p] += a - p - 1; } for (let p = 1; p < 32; p++) { const v = kapsY[p] / (OE * OB); kaps[p] = hemen ? v : Math.max(v, kaps[p] * 0.8); } }
  const P4 = new T.Vector4();
  function ekranKutusu(k, vp) { // kutunun ekrandaki sinirlari (0..1); yakin duzlemi keserse butun ekran
    let a = 1e9, b = 1e9, c = -1e9, d = -1e9, arka = 0; for (let i = 0; i < 8; i++) { P4.set(k[i & 1 ? 3 : 0], k[i & 2 ? 4 : 1], k[i & 4 ? 5 : 2], 1).applyMatrix4(vp); if (P4.w < 0.03) { arka++; continue; } const x = P4.x / P4.w * 0.5 + 0.5, y = P4.y / P4.w * 0.5 + 0.5; a = Math.min(a, x); b = Math.min(b, y); c = Math.max(c, x); d = Math.max(d, y); }
    if (arka === 8) return null; if (arka) { a = b = 0; c = d = 1; } a = Math.max(0, a); b = Math.max(0, b); c = Math.min(1, c); d = Math.min(1, d); return c > a && d > b ? [a, b, c, d] : null;
  }
  function duzlemSec(h, goz, vp, dt) {
    kesitDuzlem(vp); const aday = [];
    for (const d of sn.duzlemler) { const no = d[0], b = DUZLEM[no], k = dzKutu[no]; if (!b || !k) continue; const uz = d[2] * goz.x + d[3] * goz.y + d[4] * goz.z - d[5]; if (uz < 0.02 || !duzlemGorunur(h, no)) continue; const e = ekranKutusu(k, vp); if (!e) continue; const alan = (e[2] - e[0]) * (e[3] - e[1]); if (alan < 0.0015) continue;
      const puan = b.a * kaps[no]; if (puan > 1e-5) aday.push({ no, b, d, e, puan }); }
    const kes = yuvalar.filter(y => y.keskin), bul = yuvalar.filter(y => !y.keskin); for (const a of aday) if (yuvalar.some(y => y.dz === a.no)) a.puan *= 1.35; aday.sort((p, q) => q.puan - p.puan);
    const ist = new Map(); let nk = kes.length, nb = bul.length; for (const a of aday) { if (a.b.keskin) { if (nk) { nk--; ist.set(a.no, a); } else if (nb) { nb--; ist.set(a.no, a); } } else if (nb) { nb--; ist.set(a.no, a); } }
    const adim = kesildi ? 1 : Math.min(1, dt * 4.5);
    for (const y of yuvalar) { const a = ist.get(y.dz); if (a) { y.a = a; y.ag = Math.min(1, y.ag + adim); ist.delete(y.dz); } else { const s = aday.find(q => q.no === y.dz); y.ag = kesildi || !s ? 0 : y.ag - adim; if (s) y.a = s; if (y.ag <= 0) { y.dz = 0; y.ag = 0; } } }
    for (const a of ist.values()) { const y = (a.b.keskin ? yuvalar.find(q => q.keskin && !q.dz) : null) || yuvalar.find(q => !q.keskin && !q.dz) || null; if (y) { y.dz = a.no; y.a = a; y.ag = kesildi ? 1 : adim; } }
  }
  const PAY = 1.12, cl = new T.Vector4(), qv = new T.Vector4();
  function yansimaCiz(y, h, goz, ev2) {
    const d = y.a.d, n = [d[2], d[3], d[4]], w = d[5], pay = y.keskin ? 1.02 : PAY; YANSIT.set(1 - 2 * n[0] * n[0], -2 * n[0] * n[1], -2 * n[0] * n[2], 2 * w * n[0], -2 * n[1] * n[0], 1 - 2 * n[1] * n[1], -2 * n[1] * n[2], 2 * w * n[1], -2 * n[2] * n[0], -2 * n[2] * n[1], 1 - 2 * n[2] * n[2], 2 * w * n[2], 0, 0, 0, 1);
    kamY.matrixWorld.copy(kamera.matrixWorld); kamY.matrixWorldInverse.copy(kamera.matrixWorldInverse); const p = kamY.projectionMatrix.copy(kamera.projectionMatrix); p.elements[0] /= pay; p.elements[5] /= pay; VP.multiplyMatrices(p, kamY.matrixWorldInverse).multiply(YANSIT);
    sec(h, h >= 0 ? y.dz : 0, VP, U.uGoz.value.set(goz.x, goz.y, goz.z).applyMatrix4(YANSIT), opakH, kesikH, yanSahne, 'h', y.dz, [n[0], n[1], n[2], w + 0.001]); matrisYaz(yanSahne, YANSIT);
    // egik yakin duzlem (Lengyel): aynanin arkasi kesilir. Kamera uzayinda, aynanin gercek yuzunden bakan duzlem
    const uz = n[0] * goz.x + n[1] * goz.y + n[2] * goz.z - w; cl.set(-n[0], -n[1], -n[2], 0); const vm = kamera.matrixWorldInverse.elements, cx = vm[0] * cl.x + vm[4] * cl.y + vm[8] * cl.z, cy = vm[1] * cl.x + vm[5] * cl.y + vm[9] * cl.z, cz = vm[2] * cl.x + vm[6] * cl.y + vm[10] * cl.z; cl.set(cx, cy, cz, -(uz + 0.002));
    const e = p.elements; qv.set((Math.sign(cl.x) + e[8]) / e[0], (Math.sign(cl.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); const s = 2 / cl.dot(qv); e[2] = cl.x * s; e[6] = cl.y * s; e[10] = cl.z * s + 1; e[14] = cl.w * s; kamY.projectionMatrixInverse.copy(p).invert(); U.uKod.value = 1; U.uDuz.value.set(n[0], n[1], n[2], w);
    const W = Math.max(8, Math.round(y.w * dinamik)), H = Math.max(8, Math.round(y.h * dinamik)), rt = y.rt; rt.viewport.set(0, 0, W, H); U.uKirp.value = y.keskin ? 0 : ev2; U.uPoz.value = ev2; y.gw = W; y.gh = H;
    if (y.keskin) { const k = y.a.e, m = 0.004, x0 = Math.floor(((k[0] - m - 0.5) / pay + 0.5) * W), y0 = Math.floor(((k[1] - m - 0.5) / pay + 0.5) * H), x1 = Math.ceil(((k[2] + m - 0.5) / pay + 0.5) * W), y1 = Math.ceil(((k[3] + m - 0.5) / pay + 0.5) * H); rt.scissorTest = true; rt.scissor.set(Math.max(0, x0), Math.max(0, y0), Math.min(W, x1) - Math.max(0, x0), Math.min(H, y1) - Math.max(0, y0)); }
    const eg = [e[2], e[6], e[10], e[14]]; R.setRenderTarget(rt); temizle(0, 0, 0, 0, 0); maske.material = maske.zemin; maske.geometry = maske.zeminGeo; maske.geometry.setDrawRange(maskeAra[y.dz][0], maskeAra[y.dz][1]); e[2] = 0; e[6] = 0; e[10] = -1; e[14] = -0.02; gokAyar(kamY, W, H, 0); R.render(maske.sahne, kamY); if (!y.keskin && maske.duvarVar) { maske.material = maske.duvar; maske.geometry = maske.duvarGeo; R.render(maske.sahne, kamY); } e[2] = eg[0]; e[6] = eg[1]; e[10] = eg[2]; e[14] = eg[3]; R.render(yanSahne, kamY); U.uKirp.value = 0; U.uKod.value = 0; bilgiS.yansima++;
  }

  /* ------------------------------------------------ son islem: parilti, olcum, ton */
  const uKuc = { uK: { value: null }, uH: { value: new T.Vector2() }, uE: { value: 0 }, uS: { value: new T.Vector2(1, 1) } }, uBuy = { uK: { value: null }, uH: { value: new T.Vector2() }, uS: { value: new T.Vector2(1, 1) } }, uSon = { uK: { value: null }, uP: { value: null }, uPoz: { value: 1 }, uPar: { value: 0 }, uS: { value: new T.Vector2(1, 1) }, uH: { value: new T.Vector2() }, uKes: { value: 0 }, uHam: { value: 0 } }, uOlcU = { uK: { value: null }, uS: { value: new T.Vector2(1, 1) } };
  let mKuc, mBuy, mSon, mOlc;
  function sonKur() {
    mKuc = tamMat(`uniform sampler2D uK; uniform vec2 uH,uS; uniform float uE; vec3 o(vec2 d){ return texture(uK,min((vUv+d*uH),vec2(1.)-uH)*uS).rgb; }
      void main(){ vec3 c=o(vec2(-.5,-.5))+o(vec2(.5,-.5))+o(vec2(-.5,.5))+o(vec2(.5,.5)); vec3 e=(o(vec2(-1.5,0.))+o(vec2(1.5,0.))+o(vec2(0.,-1.5))+o(vec2(0.,1.5))); c=c*.175+e*.075; if(uE>0.){ float m=max(c.r,max(c.g,c.b))*uE; c=min(c,vec3(60./uE)); c*=smoothstep(2.5,9.,m); } oRenk=vec4(c,1.); }`, uKuc);
    mBuy = tamMat(`uniform sampler2D uK; uniform vec2 uH,uS; vec3 o(vec2 d){ return texture(uK,(vUv+d*uH)*uS).rgb; } void main(){ oRenk=vec4((o(vec2(-1.,-1.))+o(vec2(1.,-1.))+o(vec2(-1.,1.))+o(vec2(1.,1.)))*.0625+(o(vec2(-1.,0.))+o(vec2(1.,0.))+o(vec2(0.,1.))+o(vec2(0.,-1.)))*.125+o(vec2(0.))*.25,1.); }`, uBuy); mBuy.blending = T.CustomBlending; mBuy.blendSrc = T.OneFactor; mBuy.blendDst = T.OneFactor; mBuy.transparent = true;
    mOlc = tamMat(`uniform sampler2D uK; uniform vec2 uS; void main(){ vec3 t=vec3(0.); float s=0.,m=0.; vec2 b=1./vec2(64.,36.),a=(gl_FragCoord.xy-.5)*b; for(int i=0;i<4;i++) for(int j=0;j<4;j++){ vec3 c=texture(uK,(a+(vec2(i,j)+.5)*b/4.)*uS).rgb; float l=dot(c,vec3(.2126,.7152,.0722)); s+=log2(max(l,1e-4)); m=max(m,l); t+=c; } oRenk=vec4(s/16.,m,t.g/16.,texelFetch(uK,ivec2((a+.5*b)*uS*vec2(textureSize(uK,0))),0).a); }`, uOlcU);
    mSon = tamMat(G_TON + `uniform sampler2D uK,uP; uniform float uPoz,uPar,uKes; uniform vec2 uS,uH; uniform int uHam;
      void main(){ vec2 p=min(vUv*uS,uS-uH*.5); vec3 c=texture(uK,p).rgb; if(uKes>0.){ vec3 a=texture(uK,min(p+vec2(uH.x,0.),uS-uH*.5)).rgb,b=texture(uK,p-vec2(uH.x,0.)).rgb,d=texture(uK,min(p+vec2(0.,uH.y),uS-uH*.5)).rgb,e=texture(uK,p-vec2(0.,uH.y)).rgb; vec3 mn=min(c,min(min(a,b),min(d,e))),mx=max(c,max(max(a,b),max(d,e))); c=clamp(c+(c*4.-a-b-d-e)*uKes,mn,mx); }
        if(uHam==1){ oRenk=vec4(c,1.); return; } if(uPar>0.) c+=texture(uP,vUv*uS).rgb*uPar; oRenk=vec4(coronaTonKum(c,uPoz,gl_FragCoord.xy),1.); }`, uSon); mSon.blending = T.NoBlending;
  }
  let olcPbo = null, olcBekle = null, olcAtla = false; const olcVeri = new Float32Array(OE * OB * 4), olcCop = new Float32Array(OE * OB * 4);
  function olcumCiz() { uOlcU.uK.value = rtAna.texture; uOlcU.uS.value.set(dinamik, dinamik); mOlc.uniformsNeedUpdate = true; tamEkran(mOlc, rtOlc); }
  function olcumOku(hemen) {
    const fb = R.properties.get(rtOlc).__webglFramebuffer; if (!olcPbo) { olcPbo = gl.createBuffer(); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, olcPbo); gl.bufferData(gl.PIXEL_PACK_BUFFER, olcVeri.byteLength, gl.DYNAMIC_COPY /* STREAM_READ: Chrome her okumada bos yere uyari yazar */); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); }
    if (hemen) { R.state.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.readPixels(0, 0, OE, OB, gl.RGBA, gl.FLOAT, olcVeri); R.setRenderTarget(null); if (olcBekle) olcAtla = true; evHesap(); kapsHesap(true); return; }
    if (olcBekle) { const s = gl.clientWaitSync(olcBekle, 0, 0); if (s === gl.TIMEOUT_EXPIRED) return; gl.deleteSync(olcBekle); olcBekle = null; gl.bindBuffer(gl.PIXEL_PACK_BUFFER, olcPbo); gl.getBufferSubData(gl.PIXEL_PACK_BUFFER, 0, olcAtla ? olcCop : olcVeri); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); if (olcAtla) { olcAtla = false; return; } evHesap(); kapsHesap(false); return; }
    R.state.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, olcPbo); gl.readPixels(0, 0, OE, OB, gl.RGBA, gl.FLOAT, 0); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); olcBekle = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); R.setRenderTarget(null);
  }
  /* pozlama: odanin Corona renderindaki ev degeri (odalar[].ev) esas; olcum yalniz buyuk sapmada devreye girer. Olcum: ekranin ortaya agirlikli ortalamasi. EVK.a ve b bir sahnenin 48 elle pozlanmis kamerasina uyduruldu; odalar[].olcumFark o odanin sapmasi (referans/goruntuleyici.md) */
  let odaEv = 0, odaTab = 0, evL = 0;
  function olcumOzet() { let s = 0, w = 0; for (let j = 0; j < OB; j++) for (let i = 0; i < OE; i++) { const x = (i - OE / 2 + 0.5) / OE * 2, y = (j - OB / 2 + 0.5) / OB * 2, g = Math.exp(-2 * (x * x + y * y)); s += olcVeri[(j * OE + i) * 4 + 2] * g; w += g; } return Math.log2(Math.max(1e-5, s / w)); }
  function evHesap() { const l = olcumOzet(); if (Number.isFinite(l)) evL = l; }
  function odaBul() { let en = 1e9, no = 0; for (const o of sn.odalar) for (const d of o.d) { const x = Math.max(d[0] - goz.x, 0, goz.x - d[2]), z = Math.max(d[1] - goz.z, 0, goz.z - d[3]), u = x * x + z * z; if (u < en) { en = u; no = o.no; } } return no; }
  function evHedefle(dt) { const q = ODA[odaBul()] || {}, o = q.fark || 0; odaEv += (o - odaEv) * (dt < 0 ? 1 : 1 - Math.exp(-dt * 2.5)); const b = q.ev; odaTab += ((b === undefined || b === null ? 0 : b) - odaTab) * (dt < 0 ? 1 : 1 - Math.exp(-dt * 2.5)); const d = EVK.a + EVK.b * evL + odaEv - odaTab; evHedef = Math.min(EVK.en, Math.max(EVK.az, odaTab + (d > 0 ? 0.5 * d : d * d * d / (d * d + 3)))); }

  /* pozlamasi bilinmeyen oda: baslangic noktasindan dort yone bakilir, olcumlerin ortalamasi odanin pozlamasi olur */
  function odaEvOlc(odalar) {
    for (const o of odalar) { const q = ODA[o.no]; if (!q || q.ev !== null && q.ev !== undefined) continue; let e = 0;
      for (let tur = 0; tur < 2; tur++) { let t = 0; for (const yw of [0, 90, 180, 270]) { gorusKur({ konum: [o.x / 100, 1.6, -o.y / 100], yaw: yw, pitch: -6, roll: 0, fovY: 58.7 }); kesildi = true; sahneCiz(e, 0); olcumCiz(); olcumOku(true); t += EVK.a + EVK.b * evL + q.fark; } e = Math.min(EVK.en, Math.max(EVK.az, t / 4)); }
      q.ev = Math.round(e * 100) / 100; (bilgiS.olculenEv || (bilgiS.olculenEv = {}))[o.no] = q.ev; }
  }

  /* ------------------------------------------------ kare */
  let gosterY = -1; const goz = new T.Vector3(); let zt = null, ztBekle = [];
  function gorusKur(k) {
    kamera.position.set(k.konum[0], k.konum[1], k.konum[2]); kamera.rotation.set(k.pitch * RAD, -k.yaw * RAD, k.roll * RAD); kamera.fov = k.fovY; kamera.aspect = cssEn / cssBoy; kamera.near = k.yakin || 0.05; kamera.far = k.uzak || UZAK; kamera.updateProjectionMatrix(); kamera.updateMatrixWorld(true); kamera.matrixWorldInverse.copy(kamera.matrixWorld).invert(); goz.copy(kamera.position);
  }
  function sahneCiz(ev, dt, yansimasiz) {
    const p2 = Math.pow(2, ev), h = goz.y < 2.15 && goz.y > 0.9 ? hucre(goz.x, goz.z) : -1; bilgiS.ucgen = 0; bilgiS.yansima = 0; bilgiS.hucre = h; VP.multiplyMatrices(kamera.projectionMatrix, kamera.matrixWorldInverse); M1.copy(VP);
    if (yansimasiz) for (const y of yuvalar) { y.dz = 0; y.ag = 0; } else duzlemSec(h, goz, M1, dt); const no = U.uAyNo.value, ag = U.uAyAg.value; no.set(-1, -1, -1, -1); ag.set(0, 0, 0, 0);
    yuvalar.forEach((y, i) => { if (!y.dz) return; yansimaCiz(y, h, goz, p2); }); /* once hepsi cizilir, sonra baglanir: yoksa ikinci ayna birincinin goruntusunu yanlis acidan okur */ yuvalar.forEach((y, i) => { if (!y.dz) return; no.setComponent(i, y.dz); ag.setComponent(i, y.ag); U.uAyBoy.value[i].set(y.w, y.h, y.gw / y.w, y.gh / y.h); U['uAy' + i].value = y.rt.texture; U.uAyPay.value.setComponent(i, 1 / (y.keskin ? 1.02 : PAY)); });
    for (let i = 0; i < 4; i++) if (i >= yuvalar.length || !U['uAy' + i].value) U['uAy' + i].value = yuvalar[0].rt.texture;
    const W = Math.max(8, Math.round(en * dinamik)), H = Math.max(8, Math.round(boy * dinamik)); U.uGoz.value.copy(goz); U.uPoz.value = p2; U.uEkran.value.set(W, H, 1 / W, 1 / H); VP.copy(M1); sec(h, 0, VP, goz, opak, kesik, anaSahne, 'a', null, null); matrisYaz(anaSahne, BIRIM);
    rtAna.viewport.set(0, 0, W, H); R.setRenderTarget(rtAna); gokCiz(kamera, rtAna, 0, W, H, 1); R.render(anaSahne, kamera);
  }
  function sonCiz(ev, hedef) {
    const p2 = Math.pow(2, ev), s = dinamik; let par = 0;
    if (ayarK.parilti && !U.uMod.value) {
      let k = rtAna, kw = en, kh = boy; for (let i = 0; i < 5; i++) { uKuc.uK.value = k.texture; uKuc.uH.value.set(1 / (kw * s), 1 / (kh * s)); uKuc.uE.value = i === 0 ? p2 : 0; uKuc.uS.value.set(s, s); rtP[i].viewport.set(0, 0, Math.max(1, Math.round(rtP[i].width * s)), Math.max(1, Math.round(rtP[i].height * s))); mKuc.uniformsNeedUpdate = true; tamEkran(mKuc, rtP[i]); k = rtP[i]; kw = k.width; kh = k.height; }
      for (let i = 4; i > 0; i--) { uBuy.uK.value = rtP[i].texture; uBuy.uH.value.set(1 / (rtP[i].width * s), 1 / (rtP[i].height * s)); uBuy.uS.value.set(s, s); mBuy.uniformsNeedUpdate = true; tamEkran(mBuy, rtP[i - 1]); } par = 0.006; uSon.uP.value = rtP[0].texture;
    }
    uSon.uK.value = gosterY >= 0 ? yuvalar[gosterY].rt.texture : rtAna.texture; uSon.uPoz.value = p2; uSon.uPar.value = par; uSon.uS.value.set(s, s); uSon.uH.value.set(1 / en, 1 / boy); uSon.uKes.value = s < 0.99 || ayarK.olcek < 0.99 ? 0.08 : 0; mSon.uniformsNeedUpdate = true; tamEkran(mSon, hedef || null);
  }
  function denemeAc(v) { if (v && !matlar.opak.defines.DENEME) for (const k in matlar) if (k !== 'isik' && k !== 'on') { matlar[k].defines.DENEME = 1; matlar[k].needsUpdate = true; } } // olcum kipleri ayri derlenir, asil golgelendiriciyi agirlastirmaz
  const G = {
    kaliteler: [{ ad: 'dusuk', metin: 'Düşük' }, { ad: 'orta', metin: 'Orta' }, { ad: 'yuksek', metin: 'Yüksek' }], kaliteVarsayilan: (window.GEZINTI_AYAR || {}).kalite || 'yuksek',
    veriler: ({ liste }) => { const once = ['sahne', 'g_konum', 'g_normal', 'g_uv', 'g_isikuv', 'g_ek', 'g_gordik', 'g_tepe', 'g_ucgen', 'gorunur', 'isik', 'yon', 'gorisik', 'gordik', 'ltc'], hep = liste.map(l => l.ad); return once.filter(a => hep.includes(a)).concat(hep.filter(a => a.startsWith('doku_'))); },
    async yukle({ veri, kalite, boyut, harita, odalar, ilerleme }) {
      kaliteAd = KALITE[kalite] ? kalite : 'yuksek'; ayarK = Object.assign({}, KALITE[kaliteAd]); const t0 = performance.now(), sure = {};
      setTimeout(() => { for (const a of veri.adlar('doku_')) resimAl(veri, a.slice(5)); }, 0);
      const [s, konum, normal, uv, isikuv, ek, gordik, tepe, ucgen, isik, yon, gori, gd, g] = await Promise.all([veri.json('sahne'), veri.dizi('g_konum', Float32Array), veri.dizi('g_normal', Int16Array), veri.dizi('g_uv', Float32Array), veri.dizi('g_isikuv', Uint16Array), veri.bayt('g_ek'), veri.bayt('g_gordik'), veri.dizi('g_tepe', Uint32Array), veri.dizi('g_ucgen', Uint32Array), veri.bayt('isik'), veri.bayt('yon'), veri.bayt('gorisik'), veri.bayt('gordik'), veri.bayt('gorunur')]);
      sn = s; gor = g; ayarKur(); sure.veri = performance.now() - t0; ilerleme(0.05, 'Ekran kartı hazırlanıyor');
      R = new T.WebGLRenderer({ canvas: tuval, antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: false }); gl = R.getContext(); R.autoClear = false; R.sortObjects = false; R.info.autoReset = false; R.toneMapping = T.NoToneMapping; R.outputColorSpace = T.LinearSRGBColorSpace; R.setPixelRatio(1);
      if (!R.extensions.get('EXT_color_buffer_float') && !R.extensions.get('EXT_color_buffer_half_float')) throw new Error('Ekran kartı yüksek aralıklı resim (HDR) desteklemiyor'); R.extensions.get('OES_texture_float_linear'); if (!R.extensions.get('EXT_texture_compression_bptc')) throw new Error('Ekran kartı BC6H doku biçimini desteklemiyor'); R.extensions.get('WEBGL_multi_draw'); zt = gl.getExtension('EXT_disjoint_timer_query_webgl2');
      geometriKur({ konum, normal, uv, isikuv, ek, gordik, tepe, ucgen }); for (const m of sn.malzemeler) m.cam = m.kirilma >= 0.99;
      sahneleriKur(); sonKur(); [cssEn, cssBoy, dpr] = boyut; hedefKur(); R.debug.checkShaderErrors = false; // durum sorusu derlemeyi bekletirdi; hata asagida ayrica denetlenir
      // golgelendiriciler dokular cozulurken arka planda kosut derlenir: once hepsi gonderilir, durum sonra sorulur
      const der = new T.Scene(); for (const k in matlar) if (k !== 'isik') der.add(yigin(matlar[k], 1)); else if (isiklarA[0]) der.add(isiklarA[0]); for (const m of [mKuc, mBuy, mOlc, mSon]) { const g = new T.Mesh(tamUcgen(), m); g.frustumCulled = false; der.add(g); } R.setRenderTarget(rtAna); const derleme = R.compileAsync(der, kamera).then(() => { sure.derle = performance.now() - t0; }); derleme.catch(() => { }); R.setRenderTarget(null); sure.gonder = performance.now() - t0;
      ilerleme(0.12, 'Dokular yükleniyor'); await dokular(veri, o => ilerleme(0.12 + 0.48 * o, 'Dokular yükleniyor')); isikDokular(isik, yon, gori, gd); sure.doku = performance.now() - t0;
      ilerleme(0.62, 'Işık hazırlanıyor'); await derleme; for (const p of R.info.programs) if (!gl.getProgramParameter(p.program, gl.LINK_STATUS)) throw new Error('Gölgelendirici derlenemedi: ' + (gl.getProgramInfoLog(p.program) || '').slice(0, 300)); der.clear(); sure.bekle = performance.now() - t0; bilgiS.program = R.info.programs.length; ilerleme(0.7, 'Yansımalar hazırlanıyor'); await bekleKare();
      await sondalariKur(o => ilerleme(0.7 + 0.22 * o, 'Yansımalar hazırlanıyor'), harita); sure.sonda = performance.now() - t0;
      // isinma: her odadan bir kare, butun dokular ve geometri karta iner
      const od = sn.odalar; for (let i = 0; i < od.length; i++) { const d = od[i].d[0]; for (const yw of [0, 180]) { gorusKur({ konum: [(d[0] + d[2]) / 2, 1.6, (d[1] + d[3]) / 2], yaw: yw, pitch: -10, roll: 0, fovY: 60 }); kesildi = true; sahneCiz(0, 0); sonCiz(0, null); } ilerleme(0.92 + 0.08 * (i + 1) / od.length, 'Son hazırlıklar'); G.bekle(); await bekleKare(); }
      odaEvOlc(odalar || []); olcumCiz(); olcumOku(true); kesildi = true; sure.isinma = performance.now() - t0; resim.clear(); sure.resim = resimBekle; bilgiS.sure = sure; bilgiS.program2 = R.info.programs.length; ilerleme(1, 'Hazır');
    },
    boyut(w, h, o) { cssEn = w; cssBoy = h; dpr = o || 1; if (R) hedefKur(); },
    ciz(dt, k) {
      if (!R || !rtAna) return; if (k.kesildi) kesildi = true; gorusKur(k); R.info.reset(); let sorgu = null; if (kesildi) kartL.length = 0; else if (zt && ztBekle.length < 4) { sorgu = gl.createQuery(); gl.beginQuery(zt.TIME_ELAPSED_EXT, sorgu); }
      if (kesildi) { sahneCiz(evElle !== null ? evElle : evAna, dt, true); olcumCiz(); olcumOku(true); evHedefle(-1); if (evElle === null) evAna = evHedef; } if (evElle !== null) evAna = evElle;
      const ev = evElle !== null ? evElle : evAna + evFark; sahneCiz(ev, dt); olcumCiz(); olcumOku(false); if (evElle === null) { evHedefle(dt); const f = evHedef - evAna; evAna += f * (1 - Math.exp(-dt * (f < 0 ? 2.6 : 1.7))); }
      if (sorgu) { gl.endQuery(zt.TIME_ELAPSED_EXT); ztBekle.push(sorgu); } sonCiz(ev, null); /* tuvale yazma sayacin disinda: orada ekranin yenilenmesi beklenir, sayac 16 ms'ye siserdi */ sureOku(); olcekAyar(dt, k.sabit); kesildi = false; kareNo++; bilgiS.cagri = R.info.render.calls;
    },
    ev(v, f) { evElle = v === null || v === undefined ? null : v; evFark = f || 0; }, evSimdi: () => evElle !== null ? evElle : evAna + evFark,
    kalite(ad) { if (!KALITE[ad]) return; kaliteAd = ad; ayarK = Object.assign({}, KALITE[ad]); dinamik = 1; if (R) { en = 0; hedefKur(); } },
    async resim(k) { G.ciz(0, Object.assign({}, k, { kesildi: false })); return new Promise(r => tuval.toBlob(r, 'image/png')); },
    bekle() { const f = gl.getParameter(gl.READ_FRAMEBUFFER_BINDING); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, f); },
    bilgi: () => Object.assign({ gpuMs: Math.round(gpuMs * 100) / 100, olcek: dinamik, kalite: kaliteAd, cizimEn: en, cizimBoy: boy, yuva: yuvalar.map(y => [y.dz, Math.round(y.ag * 100) / 100]) }, bilgiS, { dokuMB: Math.round(bilgiS.dokuMB) }),
    /* gelistirme: mod 0 tam, 1 yayilan, 2 yansiyan, 3 isik (E), 4 normal, 5 yansimada gorulen, 6 puruz */
    ic: { goster(i) { gosterY = i; }, oku(m, k) { denemeAc(m); const o = U.uMod.value; U.uMod.value = m; gorusKur(k); const e = evElle !== null ? evElle : evAna; sahneCiz(e, 0); const p = new Float32Array(en * boy * 4); R.state.bindFramebuffer(gl.FRAMEBUFFER, R.properties.get(rtAna).__webglFramebuffer); gl.readPixels(0, 0, en, boy, gl.RGBA, gl.FLOAT, p); R.setRenderTarget(null); U.uMod.value = o; const q = new Uint8Array(new Float32Array(p.filter((v, i) => i % 4 < 3)).buffer); let s = ''; for (let i = 0; i < q.length; i += 32768) s += String.fromCharCode.apply(null, q.subarray(i, i + 32768)); return 'data:x;base64,' + btoa(s); }, sifirla() { kartL.length = 0; }, kart: () => kartL.slice().sort((a, b) => a - b)[kartL.length >> 1] || 0, mod(v) { denemeAc(v); U.uMod.value = v; }, U, get R() { return R; }, olcum: () => ({ ozet: olcumOzet(), veri: Array.from(olcVeri) }), olcumAl() { olcumCiz(); olcumOku(true); }, EVK: v => Object.assign(EVK, v), hedef(v) { HEDEF_MS = v; }, kacir(v) { zorla = v; }, dinamik(v) { olcAcik = v === null; dinamik = v === null ? 1 : v; }, pozlama: () => ({ evL, odaEv, evHedef, evAna, oda: odaBul() }), ayarK: v => Object.assign(ayarK, v), on(v) { onAcik = v; }, get sondalar() { return SONDA; }, DUZLEM, ODA, kaps: () => Array.from(kaps).map((v, i) => [i, Math.round(v * 1e5) / 100]).filter(v => v[1]), hedefKur() { en = 0; hedefKur(); }, matlar, maskeAra }
  };
  /* gercek kart suresi; hedef asilirsa cozunurluk kademeli duser, bosluk olunca geri cikar */
  function sureOku() {
    while (ztBekle.length) { const q = ztBekle[0]; if (!gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE)) break; if (!gl.getParameter(zt.GPU_DISJOINT_EXT)) { const ms = gl.getQueryParameter(q, gl.QUERY_RESULT) / 1e6; kartL.push(ms); if (kartL.length > 90) kartL.shift(); gpuMs = gpuMs ? gpuMs * 0.92 + ms * 0.08 : ms; } gl.deleteQuery(q); ztBekle.shift(); }
  }
  const kartL = []; let olcSure = 0, olcAcik = true; let HEDEF_MS = 13.5;
  /* Cozunurluk emniyeti: ancak kareler gercekten kaciyorsa (son 45 karenin 8'i 22,5 ms'den uzun) VE ekran karti hedefi asiyorsa duser. Kareler yetisiyorsa basamak basamak geri cikar; cikis yine kacirtirsa bir sonraki deneme gecikir. */
  const araL = []; let cikisBekle = 2.5, cikti = false, zorla = 0;
  function olcekAyar(dt, sabit) {
    if (!olcAcik) return; if (sabit) { dinamik = 1; olcSure = 0; araL.length = 0; return; } if (kesildi) { araL.length = 0; olcSure = 0; return; }
    olcSure += dt; araL.push(zorla || dt * 1000); if (araL.length > 45) araL.shift(); if (araL.length < 45 || olcSure < 0.75) return; let kacan = 0; for (const v of araL) if (v > 22.5) kacan++; let y = dinamik;
    const q = kartL.slice(-24).sort((a, b) => a - b), ms = q.length > 11 ? q[q.length >> 1] : 0;
    if (kacan >= 8 && ms > HEDEF_MS) { y = dinamik * Math.max(0.8, Math.sqrt(HEDEF_MS * 0.9 / ms)); if (cikti) cikisBekle = Math.min(40, cikisBekle * 2); cikti = false; }
    else if (dinamik < 1 && kacan < 3 && olcSure > cikisBekle) { y = dinamik + 0.05; cikti = true; } else return;
    y = Math.min(1, Math.max(0.6, Math.round(y * 20) / 20)); if (y !== dinamik) { dinamik = y; kartL.length = 0; araL.length = 0; } olcSure = 0;
  }
  return G;
}
window.GezintiGoruntu = { kur, kaynak: { G_KOSE, G_YUZEY } };
})();
