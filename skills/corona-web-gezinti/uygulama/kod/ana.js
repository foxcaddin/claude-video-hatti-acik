/* Gezinti - baslatma, veri yukleyici, ayarlar, kare dongusu, deneme kancalari (window.__gezinti).
   Goruntu modulu window.GezintiGoruntu.kur(...) ile gelir; arayuzu referans/goruntuleyici.md anlatir. Sahneye ozgu her sey veri/ klasorundedir. */
(function () {
'use strict';
const { Harita, Yuruyus, Girdi, tusAdlari, ucKonum } = window.GezintiHareket, UZERI = new URLSearchParams(location.search);
const $ = id => document.getElementById(id), RAD = Math.PI / 180, SAHNE = window.GEZINTI_AYAR || {};

/* ================================================================ veri
   veri/liste.js : GEZINTI_LISTE([{ad, tur:'gz'|'ham', suz, mime, boy, parca:[[dosya, diskBayti, hamBayt], ...]}])
   veri/<dosya>.js : GEZINTI_VERI("<dosya>", "<base64>")   her parca kendi basina bir gzip */
class Veri {
  constructor() {
    this.depo = new Map(); this.paketler = new Map(); // internet surumu: k.paket = birden cok veriyi tasiyan dosya
    this.liste = new Map(); this.bekleyen = new Map(); this.hazir = new Map(); this.biten = 0; this.toplam = 0; this.hedef = new Set(); this.degisti = null; this.sira = []; this.acik = 0; this.enCok = 4;
    window.GEZINTI_VERI = (ad, b64) => { const b = this.bekleyen.get(ad); if (b) b.veri = b64; else this.depo.set(ad, b64); };
    window.GEZINTI_LISTE = l => { for (const k of l) this.liste.set(k.ad, k); };
  }
  betik(yol) {
    return new Promise((ok, no) => { const s = document.createElement('script'); s.src = yol; s.async = true; s.onload = () => { s.remove(); ok(); }; s.onerror = () => { s.remove(); no(new EksikDosya(yol)); }; document.head.append(s); });
  }
  async baslat() { await this.betik('veri/liste.js'); }
  /* gosterge icin: bu veriler yuklenecek */
  hedefle(adlar) { for (const a of adlar) { const k = this.liste.get(a); if (k && !this.hedef.has(a)) { this.hedef.add(a); for (const p of k.parca) this.toplam += p[1]; } } }
  onceden(adlar) { this.hedefle(adlar); for (const a of adlar) this.getir(a).catch(() => { }); }
  getir(ad) { let s = this.hazir.get(ad); if (!s) { this.hedefle([ad]); s = this.oku(ad); this.hazir.set(ad, s); } return s; }
  async oku(ad) {
    const k = this.liste.get(ad) || { ad, tur: '', suz: 0, mime: '', boy: 0, parca: [[ad, 0, 0]] };
    if (k.parca.length === 1) return this.parca(k, k.parca[0]);
    const hepsi = new Uint8Array(k.boy); let yer = 0;
    await Promise.all(k.parca.map(p => { const y = yer; yer += p[2]; return this.parca(k, p).then(b => { if (b.length !== p[2]) throw new Error('Veri bozuk: ' + p[0]); hepsi.set(b, y); }); }));
    return hepsi;
  }
  async parca(k, p) {
    if (this.acik >= this.enCok) await new Promise(r => this.sira.push(r)); this.acik++;
    try {
      const b = { veri: null };
      if (k.paket) { let s = this.paketler.get(k.paket); if (!s) this.paketler.set(k.paket, s = this.betik('veri/' + k.paket + '.js')); await s; b.veri = this.depo.get(p[0]); this.depo.delete(p[0]); }
      else { this.bekleyen.set(p[0], b); await this.betik('veri/' + p[0] + '.js'); this.bekleyen.delete(p[0]); }
      if (typeof b.veri !== 'string') throw new Error('Veri dosyası bozuk: veri/' + p[0] + '.js');
      let d = await cozB64(b.veri); b.veri = null;
      if (k.tur === 'gz' || (!k.tur && d[0] === 0x1f && d[1] === 0x8b)) { try { d = await ac(d, p[2]); } catch (e) { throw new Error('Veri dosyası bozuk: veri/' + p[0] + '.js'); } }
      if (k.suz > 1) d = suzgecAc(d, k.suz);
      if (this.hedef.has(k.ad)) { this.biten += p[1]; if (this.degisti) this.degisti(); }
      return d;
    } finally { this.acik--; const s = this.sira.shift(); if (s) s(); }
  }
  varMi(ad) { return this.liste.has(ad); }
  adlar(on) { return [...this.liste.keys()].filter(a => !on || a.startsWith(on)); }
  /* veriyi verir ve bellekten birakir (tut = true: elde tutar) */
  async bayt(ad, tut) { const b = await this.getir(ad); if (!tut) this.hazir.delete(ad); return b; }
  async json(ad, tut) { return JSON.parse(new TextDecoder().decode(await this.bayt(ad, tut))); }
  async dizi(ad, Tip, tut) { const b = await this.bayt(ad, tut); if (b.byteLength % Tip.BYTES_PER_ELEMENT) throw new Error('Veri boyu uyumsuz: ' + ad); return b.byteOffset % Tip.BYTES_PER_ELEMENT ? new Tip(b.slice().buffer) : new Tip(b.buffer, b.byteOffset, b.byteLength / Tip.BYTES_PER_ELEMENT); }
  async resim(ad, secenek) {
    const k = this.liste.get(ad), b = await this.bayt(ad), m = (k && k.mime) || (b[0] === 0x89 ? 'image/png' : b[0] === 0xff ? 'image/jpeg' : b[0] === 0x52 ? 'image/webp' : '');
    try { return await createImageBitmap(new Blob([b], { type: m }), Object.assign({ premultiplyAlpha: 'none', colorSpaceConversion: 'none' }, secenek)); } catch (e) { throw new Error('Resim açılamadı: ' + ad); }
  }
}
class EksikDosya extends Error { constructor(yol) { super('Eksik dosya: ' + yol); this.yol = yol; } }
async function cozB64(s) {
  if (Uint8Array.fromBase64) return Uint8Array.fromBase64(s);
  const n = s.length, b = new Uint8Array(Math.floor(n / 4) * 3 - (s.endsWith('==') ? 2 : s.endsWith('=') ? 1 : 0)), D = 1 << 20; let y = 0;
  for (let i = 0; i < n; i += D) { const t = atob(s.slice(i, i + D)); for (let k = 0; k < t.length; k++) b[y + k] = t.charCodeAt(k); y += t.length; if (i % (D * 4) === 0) await null; }
  return b;
}
async function ac(d, boy) {
  const o = new Blob([d]).stream().pipeThrough(new DecompressionStream('gzip'));
  if (!boy) return new Uint8Array(await new Response(o).arrayBuffer());
  const c = new Uint8Array(boy), r = o.getReader(); let y = 0;
  for (;;) { const { done, value } = await r.read(); if (done) break; c.set(value, y); y += value.length; }
  if (y !== boy) throw new Error('boy'); return c;
}
function suzgecAc(d, n) { const m = Math.floor(d.length / n), c = new Uint8Array(d.length); for (let s = 0; s < n; s++) { const t = s * m; for (let k = 0, y = s; k < m; k++, y += n) c[y] = d[t + k]; } c.set(d.subarray(m * n), m * n); return c; }

/* ================================================================ ayarlar */
const VARSAYILAN = { fare: 1, hiz: 140, goz: 165, gorus: 90, kalite: null, isik: 'oto', evFark: 0, evElle: 0, tersY: false, sallanma: true };
const SINIR = { fare: [0.2, 3], hiz: [60, 300], goz: [110, 200], gorus: [60, 110], evFark: [-2, 2], evElle: [-5, 5] }, ANAHTAR = 'gezinti_ayar' + (SAHNE.anahtar ? '_' + SAHNE.anahtar : ''); // file:// sayfalari ayni kaydi paylasir: her sahne kendi adiyla
const ayar = Object.assign({}, VARSAYILAN);
function ayarOku() {
  try {
    const k = JSON.parse(localStorage.getItem(ANAHTAR) || '{}');
    for (const a in VARSAYILAN) { if (!(a in k)) continue; if (SINIR[a]) { if (Number.isFinite(k[a])) ayar[a] = Math.min(SINIR[a][1], Math.max(SINIR[a][0], k[a])); } else if (a === 'isik') ayar.isik = k.isik === 'elle' ? 'elle' : 'oto'; else if (a === 'kalite') ayar.kalite = typeof k.kalite === 'string' ? k.kalite : null; else ayar[a] = !!k[a]; }
  } catch (e) { /* file:// ya da gizli pencerede kayit kapali olabilir: varsayilanlarla surer */ }
}
let kayitZ = 0; function ayarKaydet() { clearTimeout(kayitZ); kayitZ = setTimeout(kaydetHemen, 250); }
function kaydetHemen() { try { localStorage.setItem(ANAHTAR, JSON.stringify(ayar)); } catch (e) { /* kaydedilemezse bu oturumda gecerli */ } }

/* ================================================================ durum */
const veri = new Veri(), tuval = $('tuval'), URLKALITE = UZERI.get('kalite'), GIZLI = UZERI.get('arayuz') === '0';
let arayuz, goruntu, harita, yuru, girdi, odalar = [], kameralar = [], mod = 'yukleniyor', sonTs = 0, odaNo = 0, adayOda = 0, adayT = 0, sabit = null, sabitEv = null, evOnceki, menuT = 0, tamT = -9999, kilitDeneme = 0, olcuyor = false, cizilen = 0, salinim = 0, menuKare = 0, degisti = 0;
const kam = { konum: [0, 1.65, 0], yaw: 0, pitch: 0, roll: 0, fovY: 58.7, yakin: 0, uzak: 0, kesildi: true, sabit: false, ad: null };

const yatayDikey = (g, o) => 2 * Math.atan(Math.tan(g * RAD / 2) / o) / RAD;
function fovHesapla() { // ayar 16:9 ekrandaki yatay acidir; dar pencerede fazla daralmaz, cok genis ekranda esnemez
  const o = innerWidth / Math.max(1, innerHeight); let v = yatayDikey(ayar.gorus, 16 / 9);
  if (o < 1.2) v = Math.min(95, Math.max(v, yatayDikey(Math.min(ayar.gorus, 66), o))); return Math.min(v, yatayDikey(118, o));
}
function kamDoldur() {
  if (sabit) { Object.assign(kam, sabit); kam.sabit = true; return; }
  const k = yuru.k; kam.konum = ucKonum(k.x, k.y, k.z); kam.yaw = k.yaw + salinim; kam.pitch = k.pitch; kam.roll = k.roll; kam.fovY = fovHesapla(); kam.yakin = kam.uzak = 0; kam.sabit = false; kam.ad = null;
  if (yuru.kesildi) { kam.kesildi = true; yuru.kesildi = false; }
}
function evUygula() {
  const v = sabit ? sabitEv : ayar.isik === 'elle' ? [ayar.evElle, 0] : [null, ayar.evFark], a = String(v); if (a === evOnceki) return;
  evOnceki = a; goruntu.ev(v[0], v[1]);
}
function boyutla() { const w = Math.max(1, innerWidth), h = Math.max(1, innerHeight); goruntu.boyut(w, h, devicePixelRatio || 1); degisti = performance.now(); }
function odaBul(x, y) {
  const icinde = o => o.bolge.some(b => x >= b[0] && x <= b[2] && y >= b[1] && y <= b[3]);
  const s = odalar.find(o => o.no === odaNo); if (s && icinde(s)) return odaNo; const o = odalar.find(icinde); return o ? o.no : odaNo;
}
const odaYeri = no => Math.max(0, odalar.findIndex(o => o.no === no)), odaAdi = () => { const o = odalar.find(k => k.no === odaNo); return o ? o.ad : ''; };
const konumDurum = () => ({ x: yuru.x, y: yuru.y, yaw: yuru.yaw, oda: odaNo });

/* ================================================================ dongu */
function kare(ts) {
  requestAnimationFrame(kare); if (olcuyor || window.GEZINTI_HATALI) return;
  const dt = sonTs ? Math.min(0.25, Math.max(0, (ts - sonTs) / 1000)) : 1 / 60; sonTs = ts;
  if (mod === 'yuruyor') {
    const g = girdi.al(Math.min(dt, 0.1));
    if (sabit) { if (g.ileri || g.yan || g.don || g.bak || g.fareX || g.fareY || g.bakX || g.bakY) serbestBirak(); }
    if (!sabit) {
      if (salinim) { yuru.yaw += salinim; salinim = 0; }
      yuru.adim(dt, g); const o = odaBul(yuru.x, yuru.y);
      if (o !== odaNo) { if (o !== adayOda) { adayOda = o; adayT = 0; } adayT += dt; if (adayT > 0.3) { odaNo = o; adayOda = 0; arayuz.odaGoster(odaAdi()); } } else adayOda = 0;
    }
  } else if (mod === 'baslangic') { menuT += dt; salinim = Math.sin(menuT * 0.16) * 7; girdi.al(dt); }
  else if (mod === 'menu') {
    girdi.al(dt); // yalniz oyun kolunun Start tusu
    if (ts - degisti > 1500 && ++menuKare % 4) return; // menude resim duruyor: kart bosuna yorulmaz
  }
  ciz(dt);
}
function ciz(dt) { kamDoldur(); evUygula(); goruntu.ciz(dt, kam); kam.kesildi = false; cizilen++; }
const kareBekle = n => new Promise(r => { const h = cizilen + n, t = () => cizilen >= h || window.GEZINTI_HATALI ? r() : requestAnimationFrame(t); t(); });

/* ================================================================ gecisler */
function yuruyuseGec() {
  if (mod === 'yukleniyor') return; mod = 'yuruyor'; window.GEZINTI_YURUYOR = true; girdi.birak(); girdi.etkin = true; arayuz.yuruyus(); arayuz.bildirimKapat(); degisti = performance.now();
  kilitIste(0);
}
/* Esc'den hemen sonra tarayici fareyi 1-2 saniye vermez: birkac kez yeniden denenir */
async function kilitIste(n) {
  if (arayuz.dokunma) return; const no = ++kilitDeneme, k = await girdi.kilitle(); if (k || no !== kilitDeneme || mod !== 'yuruyor') return;
  if (n < 3 && navigator.userActivation && navigator.userActivation.isActive) return void setTimeout(() => { if (no === kilitDeneme && mod === 'yuruyor' && !girdi.kilitli) kilitIste(n + 1); }, 450);
  if (!girdi.surukle) arayuz.bildir('Bakmak için ekrana tıklayın ya da basılı tutup sürükleyin', 0);
}
function menuAc() {
  if (mod !== 'yuruyor') return; mod = 'menu'; kilitDeneme++; girdi.birak(); girdi.etkin = false; yuru.dur(); girdi.coz(); arayuz.kilit(false); arayuz.bildirimKapat(); arayuz.menuAc(konumDurum()); degisti = performance.now(); menuKare = 0;
}
function odayaGit(i, sessiz) {
  const o = odalar[i]; if (!o) return; serbestBirak(true); salinim = 0; yuru.git(o.x, o.y, o.yaw, 0, 8); odaNo = o.no; adayOda = 0; if (!sessiz) arayuz.odaGoster(o.ad);
}
function yereGit(x, y) { serbestBirak(true); const yw = yuru.yaw; yuru.git(x, y, yw, 0); odaNo = odaBul(yuru.x, yuru.y); arayuz.konumYaz(konumDurum()); arayuz.odaGoster(odaAdi()); degisti = performance.now(); }
function serbestBirak(yerinde) { // sahne kamerasindan yuruyuse: bulundugu yere yakin bos noktadan surer
  if (!sabit) return; const s = sabit; sabit = null; sabitEv = null; kam.kesildi = true; if (!yerinde) { yuru.git(s.konum[0] * 100, -s.konum[2] * 100, s.yaw, Math.max(-85, Math.min(85, s.pitch))); odaNo = odaBul(yuru.x, yuru.y); }
}
async function tamEkran() {
  tamT = performance.now();
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else { await document.documentElement.requestFullscreen({ navigationUI: 'hide' }); try { await navigator.keyboard.lock(['Escape']); } catch (e) { /* Esc o zaman tam ekrandan da cikarir */ } }
  } catch (e) { arayuz.bildir('Tarayıcı tam ekrana izin vermedi, F11 tuşunu deneyin'); }
}
const iki = n => String(n).padStart(2, '0');
async function resimKaydet() {
  if (mod === 'yukleniyor' || SAHNE.resimYok) return;
  try {
    let b; if (goruntu.resim) b = await goruntu.resim(kam); else { ciz(0); b = await new Promise(r => tuval.toBlob(r, 'image/png')); }
    if (!b) throw new Error('bos'); const t = new Date(), ad = `${[SAHNE.dosyaAdi || 'Gezinti', odaAdi()].join(' ').replace(/[\\/:*?"<>|]/g, '').trim()} ${t.getFullYear()}-${iki(t.getMonth() + 1)}-${iki(t.getDate())} ${iki(t.getHours())}.${iki(t.getMinutes())}.${iki(t.getSeconds())}.png`;
    const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = ad; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 20000);
    window.__gezinti.sonResim = { ad, boy: b.size }; arayuz.bildir('Resim İndirilenler klasörüne kaydedildi');
  } catch (e) { arayuz.bildir('Resim kaydedilemedi'); }
}
function ayarDegis(k, v) {
  ayar[k] = v; degisti = performance.now(); ayarUygula(); if (k === 'kalite') goruntu.kalite(v); if (k === 'goz') { yuru.z = yuru.ayar.goz; yuru.cikti(); } ayarKaydet();
}
function ayarUygula() { const a = yuru.ayar; a.fare = 0.075 * ayar.fare; /* derece / sayac: 1000 dpi farede tam tur ~12 cm */ a.hiz = ayar.hiz; a.goz = ayar.goz; a.tersY = ayar.tersY; a.sallanma = ayar.sallanma; }

const olay = {
  basla: () => { yuruyuseGec(); arayuz.odaGoster(odaAdi()); }, devam: yuruyuseGec, menu: menuAc, ayar: ayarDegis, tamEkran, resim: resimKaydet,
  oda: i => { odayaGit(i); if (mod === 'menu' || mod === 'baslangic') { yuruyuseGec(); arayuz.odaGoster(odaAdi()); } },
  yer: (x, y) => yereGit(x, y),
  sifirla: () => { const k = goruntu.kaliteVarsayilan || (goruntu.kaliteler && goruntu.kaliteler[goruntu.kaliteler.length - 1].ad) || 'yuksek', eski = ayar.kalite; Object.assign(ayar, VARSAYILAN); if (eski && eski !== k) goruntu.kalite(k); ayar.kalite = null; ayarUygula(); yuru.z = ayar.goz; yuru.cikti(); arayuz.ayarYaz(Object.assign({}, ayar, { kalite: k })); ayarKaydet(); degisti = performance.now(); }
};
const girdiOlay = {
  anlik: a => {
    if (a === 'menu') { if (mod === 'yuruyor') menuAc(); else if (mod === 'menu' || mod === 'baslangic') { yuruyuseGec(); } }
    else if (a === 'tamekran') tamEkran(); else if (a === 'resim') resimKaydet();
    else if (a === 'onceki' || a === 'sonraki') odayaGit((odaYeri(odaNo) + (a === 'sonraki' ? 1 : odalar.length - 1)) % odalar.length); else if (a >= 1 && a <= 9) odayaGit(odalar.findIndex(o => o.no === a));
  },
  kilit: k => {
    arayuz.kilit(k); if (k) { kilitDeneme++; arayuz.bildirimKapat(); if (mod !== 'yuruyor') girdi.coz(); return; }
    if (mod !== 'yuruyor') return; if (performance.now() - tamT < 1200) kilitIste(0); else menuAc(); // Esc kilidi actiysa menu gelir
  },
  hareket: tur => { if (tur === 'touch') arayuz.dokunmatik(true); else { if (arayuz.dokunma) arayuz.dokunmatik(false); arayuz.bildirimKapat(); kilitIste(3); } },
  cubuk: s => arayuz.cubuk(s)
};

/* ================================================================ baslangic */
function kartDenetle() {
  const t = document.createElement('canvas'), gl = t.getContext('webgl2');
  if (!gl) throw new Anlasilir('Ekran kartı kullanılamıyor', 'Tarayıcı WebGL2 açamadı. Tarayıcı ayarlarında "Donanım hızlandırma"yı açın, ekran kartı sürücüsünü güncelleyin ve sayfayı güncel bir Edge ya da Chrome ile yeniden açın.');
  const e = gl.getExtension('WEBGL_debug_renderer_info'), ad = String(e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : ''); const k = gl.getExtension('WEBGL_lose_context'); if (k) k.loseContext();
  return { ad, yazilim: /swiftshader|basic render|llvmpipe|software/i.test(ad) };
}
class Anlasilir extends Error { constructor(b, a, x) { super(b); this.baslik = b; this.aciklama = a; this.ayrinti = x; } }
const MB = b => (b / 1048576).toFixed(b < 9.95 * 1048576 ? 1 : 0).replace('.', ',');

async function basla() {
  const t0 = performance.now(); let hazirlik = -1, hazirYazi = ''; ayarOku();
  arayuz = window.GezintiArayuz.kur(olay); if (GIZLI) arayuz.gizle(true); tusAdlari(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'KeyQ', 'KeyE', 'KeyC', 'KeyF', 'KeyP']).then(a => arayuz.tusAdlari(a));
  const kart = kartDenetle();
  if (typeof DecompressionStream === 'undefined' || typeof createImageBitmap === 'undefined') throw new Anlasilir('Tarayıcı eski', 'Gezinti için güncel bir Edge, Chrome ya da Firefox gerekiyor. Tarayıcıyı güncelleyip yeniden açın.');
  if (!window.GezintiGoruntu) throw new Error('goruntu.js çalışmadı');
  if (kart.yazilim) arayuz.uyari('Donanım hızlandırma kapalı görünüyor; gezinti çok yavaş olabilir. Tarayıcı ayarlarından açabilirsiniz.');
  // gosterge: okunan bayt %0-80, ekran kartina hazirlik %80-100
  const goster = () => {
    const o = veri.toplam ? Math.min(1, veri.biten / veri.toplam) : 0;
    if (o < 1 || hazirlik < 0) arayuz.ilerleme(o * 0.8 + Math.max(0, hazirlik) * 0.2, 'Yükleniyor', veri.toplam ? MB(veri.biten) + ' / ' + MB(veri.toplam) + ' MB' : ''); else arayuz.ilerleme(0.8 + hazirlik * 0.2, hazirYazi || 'Görüntü hazırlanıyor', '%' + Math.round(80 + hazirlik * 20));
  };
  veri.degisti = goster; await veri.baslat();
  goruntu = window.GezintiGoruntu.kur({ tuval, THREE: window.THREE });
  const kaliteler = goruntu.kaliteler || [{ ad: 'dusuk', metin: 'Düşük' }, { ad: 'orta', metin: 'Orta' }, { ad: 'yuksek', metin: 'Yüksek' }], varMi = a => kaliteler.some(k => k.ad === a);
  if (!varMi(ayar.kalite)) ayar.kalite = null; const kalite = varMi(URLKALITE) ? URLKALITE : ayar.kalite || goruntu.kaliteVarsayilan || kaliteler[kaliteler.length - 1].ad;
  const kendi = ['carpisma', 'yerler'], istek = goruntu.veriler ? goruntu.veriler({ kalite, liste: [...veri.liste.values()] }) : veri.adlar().filter(a => !kendi.includes(a));
  veri.onceden([...kendi, ...istek]); goster();
  tuval.addEventListener('webglcontextlost', e => { e.preventDefault(); window.GEZINTI_HATA('Görüntü kesildi', 'Ekran kartı bağlantısı koptu. Başka ağır bir programı kapatıp sayfayı yenileyin.'); });
  const [hb, yer] = await Promise.all([veri.bayt('carpisma'), veri.json('yerler')]);
  harita = new Harita(hb); odalar = yer.odalar; kameralar = yer.kameralar; yuru = new Yuruyus(harita); harita.ulasimKur(odalar.map(o => [o.x, o.y])); girdi = new Girdi(tuval, girdiOlay); ayarUygula();
  if (!odalar.length) throw new Error('yerler.js içinde oda yok'); { const i = odaYeri(yer.ilk); odayaGit(i, true); odaNo = odalar[i].no; } arayuz.planKur(harita, odalar); arayuz.ayarKur(kaliteler); arayuz.ayarYaz(Object.assign({}, ayar, { kalite }));
  kamDoldur();
  await goruntu.yukle({ veri, kalite, kamera: kam, boyut: [Math.max(1, innerWidth), Math.max(1, innerHeight), devicePixelRatio || 1], harita, odalar, kameralar, THREE: window.THREE, ilerleme: (o, yazi) => { hazirlik = Math.max(0, Math.min(1, o)); if (yazi) hazirYazi = yazi; goster(); } });
  addEventListener('resize', boyutla); boyutla(); document.addEventListener('fullscreenchange', () => { arayuz.tamEkranYaz(!!document.fullscreenElement); boyutla(); });
  addEventListener('beforeunload', e => { kaydetHemen(); if (mod === 'yuruyor' && girdi.kilitli && girdi.ctrl) { e.preventDefault(); e.returnValue = ''; } }); // yururken yanlislikla Ctrl+W
  arayuz.ilerleme(1, hazirYazi, '%100'); mod = 'baslangic'; kam.kesildi = true; requestAnimationFrame(kare); await kareBekle(2);
  const istenen = UZERI.get('kam'); if (istenen) { if (!await H.kamera(istenen)) console.warn('Kamera yok: ' + istenen); } else if (GIZLI) { mod = 'yuruyor'; girdi.etkin = true; }
  if (!istenen && !GIZLI) arayuz.baslangic(); else arayuz.sahneGoster(); H.sure = Math.round(performance.now() - t0); H.kart = kart.ad; H.hazir = true;
}

/* ================================================================ deneme kancalari */
const H = window.__gezinti = {
  hazir: false,
  /* sahne kamerasina gecer: kendi EV'si, tam gorus acisi, otomatik pozlama ve yazi yok; n kare cizilince biter */
  async kamera(ad, n) {
    const k = kameralar.find(q => q.ad === ad) || kameralar.find(q => q.ad.startsWith(ad)); if (!k) return false;
    arayuz.gizle(true); arayuz.sahneGoster(); sabit = { ad: k.ad, konum: ucKonum(...k.konum), yaw: k.yaw, pitch: k.pitch, roll: k.roll, fovY: 2 * Math.atan(k.h / 2 / k.fpx) / RAD, yakin: (k.yakin || 0) / 100, uzak: (k.uzak || 0) / 100 }; sabitEv = [k.ev, 0];
    kam.kesildi = true; if (mod !== 'yuruyor') { mod = 'yuruyor'; girdi.etkin = true; window.GEZINTI_YURUYOR = true; } await kareBekle(n || 3); return true;
  },
  async serbest(o, n) { // {konum:[m], yaw, pitch, roll, fovY, ev}; ev verilmezse kullanicinin isik ayari; null: yuruyuse doner
    if (!o) { serbestBirak(); return true; }
    sabit = { ad: null, konum: o.konum.slice(), yaw: o.yaw || 0, pitch: o.pitch || 0, roll: o.roll || 0, fovY: o.fovY || fovHesapla(), yakin: 0, uzak: 0 }; sabitEv = Number.isFinite(o.ev) ? [o.ev, 0] : ayar.isik === 'elle' ? [ayar.evElle, 0] : [null, ayar.evFark];
    kam.kesildi = true; if (mod !== 'yuruyor') { mod = 'yuruyor'; girdi.etkin = true; window.GEZINTI_YURUYOR = true; } await kareBekle(n || 3); return true;
  },
  ev(v) { const d = v === null || v === undefined; if (sabit) sabitEv = d ? [null, 0] : [v, 0]; else { ayar.isik = d ? 'oto' : 'elle'; if (!d) ayar.evElle = v; arayuz.ayarYaz(ayar.kalite ? ayar : Object.assign({}, ayar, { kalite: undefined })); } evUygula(); return goruntu.evSimdi ? goruntu.evSimdi() : v; },
  /* n kare boyunca tam tur doner; her karenin sonunda ekran karti beklenir (gercek cizim suresi) */
  async olc(n) {
    n = n || 120; olcuyor = true; const gl = tuval.getContext('webgl2'), px = new Uint8Array(4), s = [], y0 = kam.yaw; kamDoldur(); evUygula(); const y1 = kam.yaw;
    const bekle = goruntu.bekle ? () => goruntu.bekle() : () => { const f = gl.getParameter(gl.READ_FRAMEBUFFER_BINDING); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, f); };
    try {
      await new Promise(r => setTimeout(r, 50)); for (let i = 0; i < 5; i++) { goruntu.ciz(1 / 60, kam); bekle(); }
      for (let i = 0; i < n; i++) { kam.yaw = y1 + 360 * i / n; const t = performance.now(); goruntu.ciz(1 / 60, kam); bekle(); s.push(performance.now() - t); if (i % 30 === 29) await new Promise(r => setTimeout(r, 0)); }
    } finally { kam.yaw = y0; kam.kesildi = true; olcuyor = false; sonTs = 0; }
    const q = s.slice().sort((a, b) => a - b), o = v => Math.round(v * 1000) / 1000; return { ms: o(s.reduce((a, b) => a + b, 0) / n), kareler: n, ortanca: o(q[n >> 1]), p95: o(q[Math.min(n - 1, Math.floor(n * 0.95))]), enCok: o(q[n - 1]), en: tuval.width, boy: tuval.height };
  },
  bilgi: () => Object.assign({ kart: H.kart, yuklemeMs: H.sure, en: tuval.width, boy: tuval.height }, goruntu && goruntu.bilgi ? goruntu.bilgi() : {}),
  durum: () => ({ mod, konum: kam.konum.slice(), yaw: kam.yaw, pitch: kam.pitch, fovY: kam.fovY, oda: odaAdi(), odaNo, sabit: sabit ? sabit.ad || true : false, kilitli: girdi ? girdi.kilitli : false, cm: yuru ? [yuru.x, yuru.y, yuru.z] : null, hiz: yuru ? Math.hypot(yuru.vx, yuru.vy) : 0, ayar: Object.assign({}, ayar), ev: goruntu && goruntu.evSimdi ? goruntu.evSimdi() : null }),
  kameralar: () => kameralar.map(k => k.ad),
  ic: { veri, get harita() { return harita; }, get yuru() { return yuru; }, get girdi() { return girdi; }, get arayuz() { return arayuz; }, get goruntu() { return goruntu; }, get odalar() { return odalar; }, odayaGit, menuAc, yuruyuseGec, Veri, yatayDikey }
};

basla().catch(e => {
  console.error(e);
  if (e instanceof EksikDosya) window.GEZINTI_EKSIK(e.yol); else if (e instanceof Anlasilir) window.GEZINTI_HATA(e.baslik, e.aciklama, e.ayrinti);
  else window.GEZINTI_HATA('Gezinti açılamadı', 'Yükleme yarıda kaldı. Sayfayı yenileyin; düzelmezse klasörü yeniden kopyalayın.', e && e.message || String(e));
});
})();
