/* Gezinti - carpisma, yuruyus fizigi, klavye / fare / dokunma / oyun kolu girdisi.
   Birimler: santimetre ve derece, Max eksenleri (x = dogu, y = kuzey, z = yukari, yaw 0 = kuzey, + doguya).
   window.GezintiHareket = { Harita, Yuruyus, Girdi, ucKonum } */
(function () {
'use strict';
const RAD = Math.PI / 180;
const sinirla = (v, a, b) => v < a ? a : v > b ? b : v;

/* Max cm -> three metre */
function ucKonum(x, y, z) { return [x / 100, z / 100, -y / 100]; }

/* ---------------------------------------------------------------- carpisma haritasi
   engel_haritasi.bin: f64 x0, y0, hucre; i32 nx, ny; nx*ny bayt (1 = zeminden 12-185 cm arasinda esya var).
   Hucrelerden isaretli uzaklik alani kurulur (engele uzaklik, + bos, - dolu). Alan ikinci derece B-spline ile
   okunur: duvarlarda tam dogru, yonu surekli, bu yuzden egri ve capraz esyalarin cevresinde titremeden kayilir. */
class Harita {
  constructor(bayt, yaricap) {
    const d = new DataView(bayt.buffer, bayt.byteOffset, bayt.byteLength);
    this.x0 = d.getFloat64(0, true); this.y0 = d.getFloat64(8, true); this.h = d.getFloat64(16, true);
    this.nx = d.getInt32(24, true); this.ny = d.getInt32(28, true);
    if (!(this.nx > 0 && this.ny > 0) || bayt.byteLength < 32 + this.nx * this.ny) throw new Error('Engel haritası bozuk');
    this.ham = bayt.subarray(32, 32 + this.nx * this.ny);
    // harita hucreleri esyadan ortalama 2 cm tasar: 18 cm, masaustu aracindaki 20 cm yaricapla ayni bosluklari verir
    this.r = yaricap || 18;
    this.n = [0, 0]; this.g = 1; this.ulasilir = null; this.alanKur();
  }
  alanKur() {
    const { nx, ny, h, ham } = this, W = 12, ust = W * h, u = new Float32Array(nx * ny);
    const kare = new Float32Array((W + 1) * (W + 1));
    for (let j = 0; j <= W; j++) for (let i = 0; i <= W; i++) { const a = Math.max(i - 0.5, 0), b = Math.max(j - 0.5, 0); kare[j * (W + 1) + i] = Math.min(ust, h * Math.sqrt(a * a + b * b)); }
    u.fill(ust);
    for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) {
      const c = ham[y * nx + x] !== 0; let sinir = false; // yalniz sinir hucreleri yayilir
      for (let j = -1; j <= 1 && !sinir; j++) for (let i = -1; i <= 1; i++) { const X = x + i, Y = y + j; if (X >= 0 && Y >= 0 && X < nx && Y < ny && (ham[Y * nx + X] !== 0) !== c) { sinir = true; break; } }
      if (!sinir) continue;
      const xa = Math.max(0, x - W), xb = Math.min(nx - 1, x + W), ya = Math.max(0, y - W), yb = Math.min(ny - 1, y + W);
      for (let Y = ya; Y <= yb; Y++) { const s = Math.abs(Y - y) * (W + 1), t = Y * nx; for (let X = xa; X <= xb; X++) if ((ham[t + X] !== 0) !== c) { const q = kare[s + Math.abs(X - x)]; if (q < u[t + X]) u[t + X] = q; } }
    }
    for (let k = 0; k < u.length; k++) if (ham[k]) u[k] = -u[k];
    this.alan = u;
  }
  /* engele uzaklik (cm); this.n = uzaga bakan birim yon */
  oku(x, y) {
    const { nx, ny, h, alan } = this, u = (x - this.x0) / h - 0.5, v = (y - this.y0) / h - 0.5, i = Math.round(u), j = Math.round(v), a = u - i, b = v - j;
    const w0 = 0.5 * (0.5 - a) * (0.5 - a), w1 = 0.75 - a * a, w2 = 0.5 * (0.5 + a) * (0.5 + a), g0 = a - 0.5, g1 = -2 * a, g2 = a + 0.5;
    const q = [0.5 * (0.5 - b) * (0.5 - b), 0.75 - b * b, 0.5 * (0.5 + b) * (0.5 + b)], t = [b - 0.5, -2 * b, b + 0.5];
    let d = 0, dx = 0, dy = 0;
    for (let k = 0; k < 3; k++) {
      const Y = j + k - 1; let f0 = -48, f1 = -48, f2 = -48;
      if (Y >= 0 && Y < ny) { const s = Y * nx; if (i >= 1 && i <= nx) f0 = alan[s + i - 1]; if (i >= 0 && i < nx) f1 = alan[s + i]; if (i >= -1 && i < nx - 1) f2 = alan[s + i + 1]; }
      const m = w0 * f0 + w1 * f1 + w2 * f2;
      d += q[k] * m; dx += q[k] * (g0 * f0 + g1 * f1 + g2 * f2); dy += t[k] * m;
    }
    const l = Math.hypot(dx, dy); this.g = l / h; this.n[0] = l > 1e-6 ? dx / l : 0; this.n[1] = l > 1e-6 ? dy / l : 0;
    return d;
  }
  bos(x, y) { return this.oku(x, y) >= this.r - 0.02; }
  /* yurunebilir bolge: her oda baslangicindan yayilir, en cok odaya ulasan secilir. Kapisi kapali oda icin ayri bolge de kalir: en az 0,6 m2 ve harita kenarina degmiyorsa (esya arasi cepler ve bina disi elenir) */
  ulasimKur(noktalar) {
    const { nx, ny, h, x0, y0 } = this, no = new Int32Array(nx * ny); this.ulasilir = null; let eniyi = null;
    noktalar.forEach((p, s) => {
      const a = this.enYakinBos(p[0], p[1], 0, true), k0 = Math.floor((a[1] - y0) / h) * nx + Math.floor((a[0] - x0) / h); if (no[k0]) return;
      const yig = [k0], id = s + 1; no[k0] = id;
      while (yig.length) { const k = yig.pop(), i = k % nx, j = (k / nx) | 0; for (const [X, Y] of [[i + 1, j], [i - 1, j], [i, j + 1], [i, j - 1]]) { const q = Y * nx + X; if (X >= 0 && Y >= 0 && X < nx && Y < ny && !no[q] && this.bos(x0 + (X + 0.5) * h, y0 + (Y + 0.5) * h)) { no[q] = id; yig.push(q); } } }
    });
    const say = {}; for (const p of noktalar) { const a = this.enYakinBos(p[0], p[1], 0, true), id = no[Math.floor((a[1] - y0) / h) * nx + Math.floor((a[0] - x0) / h)]; say[id] = (say[id] || 0) + 1; if (!eniyi || say[id] > say[eniyi]) eniyi = id; }
    const top = {}, kenar = {}; for (let k = 0; k < no.length; k++) if (no[k]) { top[no[k]] = (top[no[k]] || 0) + 1; const i = k % nx, j = (k / nx) | 0; if (!i || !j || i === nx - 1 || j === ny - 1) kenar[no[k]] = true; }
    const al = Object.keys(top).map(Number).filter(q => q === eniyi || (top[q] * h * h >= 6000 && !kenar[q]));
    const u = new Uint8Array(nx * ny); let n = 0; for (let k = 0; k < u.length; k++) if (no[k] && al.includes(no[k])) { u[k] = 1; n++; }
    this.ulasilir = u; return { hucre: n, oda: say[eniyi], bolge: al.length };
  }
  ulasilirMi(x, y) { // nokta ya da komsu hucre ulasilir bolgede mi
    if (!this.ulasilir) return true;
    const i = Math.floor((x - this.x0) / this.h), j = Math.floor((y - this.y0) / this.h);
    for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const X = i + a, Y = j + b; if (X >= 0 && Y >= 0 && X < this.nx && Y < this.ny && this.ulasilir[Y * this.nx + X]) return true; }
    return false;
  }
  /* istenen yer doluysa en yakin bos (ve odalara bagli) hucre; pay: esyaya bu kadar cm daha uzak yer yeglenir */
  enYakinBos(x, y, pay, hucre) {
    pay = pay || 0; if (!hucre && this.ulasilirMi(x, y) && this.oku(x, y) >= this.r + pay - 0.02) return [x, y];
    let eniyi = Infinity, sx = x, sy = y;
    for (let j = 0; j < this.ny; j++) for (let i = 0; i < this.nx; i++) {
      const hx = this.x0 + (i + 0.5) * this.h, hy = this.y0 + (j + 0.5) * this.h; let d = Math.hypot(hx - x, hy - y); if (d >= eniyi) continue;
      if (this.ulasilir ? !this.ulasilir[j * this.nx + i] : !this.bos(hx, hy)) continue;
      if (pay) d += 3 * Math.max(0, this.r + pay - this.alan[j * this.nx + i]); if (d < eniyi) { eniyi = d; sx = hx; sy = hy; }
    }
    return [sx, sy];
  }
}

/* ---------------------------------------------------------------- yuruyus
   Hizlanma ve yavaslama ustel; her ara adim denklemin tam cozumu oldugundan sonuc kare hizina bagli degildir.
   Ara adim en cok 1/240 sn: kosarken bile 1,3 cm, yani dusuk kare hizinda duvardan gecilmez. */
class Yuruyus {
  constructor(harita) {
    this.harita = harita || null;
    this.ayar = { hiz: 140, kosu: 2.2, goz: 165, egik: 105, donus: 85, egim: 51, fare: 0.075, tersY: false, sallanma: true, carpisma: true };
    this.x = 0; this.y = 0; this.yaw = 0; this.pitch = 0; this.kesildi = true;
    this.vx = this.vy = this.vd = this.ve = 0; this.z = 165; this.vz = 0; this.zemin = 0;
    this.duzelt = false; this.vp = 0; this.adimFaz = 0; this.sal = 0; this.zeminYuksekligi = null;
    this.k = { x: 0, y: 0, z: 165, yaw: 0, pitch: 0, roll: 0 };
  }
  git(x, y, yaw, pitch, pay) {
    if (this.harita) { const b = this.harita.enYakinBos(x, y, pay); x = b[0]; y = b[1]; }
    this.x = x; this.y = y; this.yaw = yaw || 0; this.pitch = pitch || 0; this.dur(); this.kesildi = true;
    this.z = (this.zeminYuksekligi ? this.zeminYuksekligi(x, y) : 0) + this.ayar.goz; this.cikti();
  }
  dur() { this.vx = this.vy = this.vd = this.ve = this.vz = this.vp = 0; this.sal = 0; this.duzelt = false; }
  /* g: {ileri, yan, don, bak (-1..1), kos, egil, duz, fareX, fareY (sayac), bakX, bakY (derece, dokunma/kol)} */
  adim(dt, g) {
    const a = this.ayar; dt = sinirla(dt, 0, 0.1); if (!(dt > 0)) return this.cikti();
    const n = Math.max(1, Math.ceil(dt * 240 - 1e-6)), h = dt / n;
    let ileri = g.ileri || 0, yan = g.yan || 0; const b = Math.hypot(ileri, yan); if (b > 1) { ileri /= b; yan /= b; }
    const hiz = a.hiz * (g.kos ? a.kosu : 1), don = (g.don || 0) * a.donus, bak = (g.bak || 0) * a.egim;
    const fy = ((g.fareX || 0) * a.fare + (g.bakX || 0)) / n, fp = ((g.fareY || 0) * a.fare + (g.bakY || 0)) * (a.tersY ? 1 : -1) / n;
    const e9 = Math.exp(-9 * h), i9 = (1 - e9) / 9, e12 = Math.exp(-12 * h), i12 = (1 - e12) / 12;
    if (g.duz) this.duzelt = true; if (fp || bak) this.duzelt = false;
    for (let i = 0; i < n; i++) {
      // donus ve egim
      const y0 = this.yaw; this.yaw += fy + don * h + (this.vd - don) * i12; this.vd = don + (this.vd - don) * e12;
      this.pitch += fp + bak * h + (this.ve - bak) * i12; this.ve = bak + (this.ve - bak) * e12;
      if (this.duzelt) { [this.pitch, this.vp] = yay(this.pitch, this.vp, 0, 16, h); if (Math.abs(this.pitch) < 0.01 && Math.abs(this.vp) < 0.1) { this.pitch = 0; this.vp = 0; this.duzelt = false; } } else this.vp = 0;
      if (this.pitch > 85) { this.pitch = 85; if (this.ve > 0) this.ve = 0; } else if (this.pitch < -85) { this.pitch = -85; if (this.ve < 0) this.ve = 0; }
      // yurume: istenen hiz, ara adimin ortasindaki yone gore
      const o = (y0 + this.yaw) * 0.5 * RAD, s = Math.sin(o), c = Math.cos(o), wx = (ileri * s + yan * c) * hiz, wy = (ileri * c - yan * s) * hiz;
      const dx = wx * h + (this.vx - wx) * i9, dy = wy * h + (this.vy - wy) * i9; this.vx = wx + (this.vx - wx) * e9; this.vy = wy + (this.vy - wy) * e9;
      if (!b && Math.abs(this.vx) < 0.5 && Math.abs(this.vy) < 0.5) { this.vx = 0; this.vy = 0; }
      const ox = this.x, oy = this.y; if (dx || dy) this.ilerle(dx, dy, wx, wy, h);
      // goz yuksekligi: cokme ve zemin farki yumusak
      const zm = this.zeminYuksekligi ? this.zeminYuksekligi(this.x, this.y) : 0;
      [this.z, this.vz] = yay(this.z, this.vz, zm + (g.egil ? Math.min(a.egik, a.goz) : a.goz), 11, h);
      if (Math.abs(this.vz) < 0.01 && Math.abs(this.z - zm - (g.egil ? Math.min(a.egik, a.goz) : a.goz)) < 0.005) { this.z = zm + (g.egil ? Math.min(a.egik, a.goz) : a.goz); this.vz = 0; }
      // bas sallanmasi: gercekte alinan yola bagli, duvara dayaninca durur
      const yol = Math.hypot(this.x - ox, this.y - oy), v = yol / h, hed = a.sallanma ? Math.min(1.5, v / 140) : 0;
      this.sal += (hed - this.sal) * (1 - Math.exp(-5 * h)); if (this.sal < 1e-4 && !hed) this.sal = 0; this.adimFaz = (this.adimFaz + yol / (62 + 0.12 * v)) % 2;
    }
    if (this.yaw > 360) this.yaw -= 360; else if (this.yaw < -360) this.yaw += 360;
    return this.cikti();
  }
  ilerle(dx, dy, wx, wy, h) {
    const H = this.harita, px = this.x, py = this.y; let x = px + dx, y = py + dy;
    if (!H || !this.ayar.carpisma) { this.x = x; this.y = y; return; }
    const r = H.r, once = H.oku(px, py);
    if (once < r - 1) { // engelin icinde baslandiysa disari cikisa izin var, daha iceri girise yok
      if (H.oku(x, y) >= once) { this.x = x; this.y = y; } else { this.vx = this.vy = 0; } return;
    }
    let degdi = false;
    for (let i = 0; i < 6; i++) { // engelden disari it, hizin duvara giren payini sil: duvar boyunca kayar
      const d = H.oku(x, y); if (d >= r - 0.001) break;
      const nx = H.n[0], ny = H.n[1], it = (r - d) / Math.max(0.5, H.g); x += nx * it; y += ny * it; degdi = true;
      const v = this.vx * nx + this.vy * ny; if (v < 0) { this.vx -= v * nx; this.vy -= v * ny; }
    }
    if (degdi) { // surtunme: duvar boyunca hiz istenen yonun duvara dusen payini asamaz, ic kosede sarkac gibi sallanmaz
      const nx = H.n[0], ny = H.n[1], v = this.vy * nx - this.vx * ny, w = wy * nx - wx * ny;
      if (v * w <= 0 || Math.abs(v) > Math.abs(w)) { const f = (w - v) * (1 - Math.exp(-45 * h)); this.vx -= ny * f; this.vy += nx * f; }
    }
    // iki yandan sikistiysa gidebildigi kadar gider; hic gidemiyorsa oldugu yerde kalir
    for (let s = 1; s > 0.1; s *= 0.5) { const X = px + (x - px) * s, Y = py + (y - py) * s; if (H.oku(X, Y) >= Math.min(once, r) - 0.02) { this.x = X; this.y = Y; return; } }
    this.vx *= 0.5; this.vy *= 0.5;
  }
  cikti() {
    const k = this.k, f = this.adimFaz * Math.PI, w = this.yaw * RAD, y = Math.sin(f) * 0.45 * this.sal, d = Math.cos(2 * f) * 0.7 * this.sal;
    k.x = this.x + Math.cos(w) * y; k.y = this.y - Math.sin(w) * y; k.z = this.z + d; k.yaw = this.yaw; k.pitch = this.pitch; k.roll = 0;
    return k;
  }
  get hareketli() { return !!(this.vx || this.vy || this.vd || this.ve || this.vz || this.sal > 0.001 || this.duzelt); }
}
/* kritik sonumlu yay: adim boyundan bagimsiz tam cozum */
function yay(x, v, hedef, w, h) { const e = Math.exp(-w * h), a = x - hedef, b = v + w * a; return [hedef + (a + b * h) * e, (v - w * b * h) * e]; }

/* ---------------------------------------------------------------- girdi
   Tuslar yerlerine gore okunur (event.code): WASD her klavye diliyle ayni parmaklarin altindadir, rakamlar ust karakter
   istemez. Ekrandaki tus adlari klavyenin kendi harfleriyle yazilir (tusAdlari). */
const SUREKLI = { KeyW: 'ileri', ArrowUp: 'ileri', KeyS: 'geri', ArrowDown: 'geri', KeyA: 'sol', KeyD: 'sag', ArrowLeft: 'donSol', KeyQ: 'donSol', ArrowRight: 'donSag', KeyE: 'donSag', PageUp: 'yukari', PageDown: 'asagi', ShiftLeft: 'kos', ShiftRight: 'kos', KeyC: 'egil' };
const ANLIK = { Home: 'duz', KeyF: 'tamekran', KeyP: 'resim', Escape: 'menu', Digit1: 1, Digit2: 2, Digit3: 3, Digit4: 4, Digit5: 5, Digit6: 6, Digit7: 7, Digit8: 8, Digit9: 9 };
const TARAYICI = /^(F\d+|PrintScreen|MetaLeft|MetaRight|OSLeft|OSRight|AudioVolume.*|Media.*|BrowserBack)$/;
function eylem(e) {
  if (/^Numpad/.test(e.code)) { // NumLock kapaliyken sayi takimi ok tuslaridir, acikken oda numarasi
    if (/^[1-9]$/.test(e.key)) return +e.key;
    return SUREKLI[e.key] || (e.key === 'Home' ? 'duz' : null);
  }
  return ANLIK[e.code] || SUREKLI[e.code] || null;
}

class Girdi {
  /* olay: {anlik(ad), kilit(bool), hareket()} ; etkin = false iken hicbir tusa dokunmaz */
  constructor(tuval, olay) {
    this.tuval = tuval; this.olay = olay || {}; this.etkin = false; this.kilitli = false; this.kilitVar = !!tuval.requestPointerLock;
    this.basili = new Map(); this.vurus = new Set(); this.fx = this.fy = 0; this.bx = this.by = 0; this.sonX = this.sonY = 0; this.duz = false; this.ctrl = false;
    this.surukle = null; this.solParmak = null; this.sagParmak = null; this.cubuk = null; this.kolSon = 0; this.kolOnce = {}; this.gorevler = [];
    const d = (h, t, f, o) => { h.addEventListener(t, f, o); this.gorevler.push(() => h.removeEventListener(t, f, o)); };
    d(window, 'keydown', e => this.tusBas(e), true); d(window, 'keyup', e => this.tusBirak(e), true);
    d(window, 'blur', () => this.birak()); d(document, 'visibilitychange', () => { if (document.hidden) this.birak(); });
    d(document, 'mousemove', e => { if (this.kilitli) this.fareOynat(e.movementX, e.movementY); });
    d(document, 'pointerlockchange', () => this.kilitDegisti()); d(document, 'pointerlockerror', () => { this.kilitHata = true; });
    d(tuval, 'pointerdown', e => this.isaretBas(e)); d(tuval, 'pointermove', e => this.isaretOynat(e));
    for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) d(tuval, t, e => this.isaretBirak(e));
    d(tuval, 'contextmenu', e => e.preventDefault()); d(tuval, 'wheel', e => e.preventDefault(), { passive: false }); d(tuval, 'dragstart', e => e.preventDefault());
  }
  kapat() { this.gorevler.forEach(f => f()); this.gorevler = []; }

  tusBas(e) {
    if (e.code === 'ControlLeft' || e.code === 'ControlRight') this.ctrl = true;
    if (!this.etkin || TARAYICI.test(e.code)) return;
    // Ctrl/Alt'li kisayollar yururken yanlislikla calismasin; yenileme ve gelistirici araclari serbest
    if ((e.ctrlKey || e.metaKey) && (e.code === 'KeyR' || (e.shiftKey && /^Key[IJC]$/.test(e.code)))) return;
    if (e.altKey && (e.code === 'F4' || e.code === 'Tab')) return;
    const a = eylem(e); e.preventDefault();
    if (a === null || e.isComposing) return;
    const surekli = SUREKLI[e.code] === a || SUREKLI[e.key] === a;
    if (surekli) { this.basili.set(e.code, a); if (!e.repeat) this.vurus.add(a); }
    else if (!e.repeat && !((e.ctrlKey || e.altKey || e.metaKey) && a !== 'menu')) { if (a === 'duz') this.duz = true; else if (this.olay.anlik) this.olay.anlik(a); }
    this.shiftDenetle(e);
  }
  tusBirak(e) {
    if (e.code === 'ControlLeft' || e.code === 'ControlRight') this.ctrl = false;
    this.basili.delete(e.code); this.shiftDenetle(e);
  }
  // iki Shift birden basiliysa Windows birinin birakildigini bildirmez
  shiftDenetle(e) { if (!e.shiftKey && !/^Shift/.test(e.code)) { this.basili.delete('ShiftLeft'); this.basili.delete('ShiftRight'); } else if (!e.shiftKey && e.type === 'keyup') { this.basili.delete('ShiftLeft'); this.basili.delete('ShiftRight'); } }
  birak() { this.basili.clear(); this.vurus.clear(); this.fx = this.fy = this.bx = this.by = 0; this.duz = false; this.ctrl = false; this.surukle = this.solParmak = this.sagParmak = null; this.cubukGoster(null); }

  /* fare: kilitliyken ham sayaclar. Bazi suruculerde tek olayda gelen sahte buyuk sicramalar atilir. */
  fareOynat(dx, dy) {
    if (!this.etkin) return; dx = dx || 0; dy = dy || 0;
    const sahte = (Math.abs(dx) > 500 && Math.abs(dx) > 10 * (this.sonX + 20)) || (Math.abs(dy) > 500 && Math.abs(dy) > 10 * (this.sonY + 20));
    this.sonX = Math.abs(dx); this.sonY = Math.abs(dy); if (sahte) return;
    this.fx += dx; this.fy += dy;
  }
  /* true: kilitlendi. Esc'den hemen sonra tarayici 1-2 sn kilit vermez; cagiran yeniden dener. */
  async kilitle() {
    if (!this.kilitVar) return false; if (document.pointerLockElement === this.tuval) return true;
    this.kilitHata = false;
    const dene = async (o) => {
      const s = o ? this.tuval.requestPointerLock(o) : this.tuval.requestPointerLock();
      if (s && s.then) await s; else await new Promise(r => { let n = 0; const t = setInterval(() => { if (document.pointerLockElement || this.kilitHata || ++n > 25) { clearInterval(t); r(); } }, 20); });
      return document.pointerLockElement === this.tuval;
    };
    try { return await dene({ unadjustedMovement: true }); }
    catch (e) { if (e && e.name === 'NotSupportedError') { try { return await dene(null); } catch (e2) { return false; } } return false; }
  }
  coz() { if (document.pointerLockElement) document.exitPointerLock(); }
  kilitDegisti() {
    const k = document.pointerLockElement === this.tuval; if (k === this.kilitli) return;
    this.kilitli = k; this.sonX = this.sonY = 0; this.surukle = null; if (!k) this.birak(); if (this.olay.kilit) this.olay.kilit(k);
  }

  /* fare kilidi yokken basili tutup surukleyerek, dokunmatikte sol yari yurume / sag yari bakis */
  isaretBas(e) {
    if (!this.etkin || this.kilitli) return;
    if (this.olay.hareket) this.olay.hareket(e.pointerType);
    try { this.tuval.setPointerCapture(e.pointerId); } catch (x) { /* yapay olaylarda yakalanamaz */ }
    if (e.pointerType === 'touch') {
      e.preventDefault();
      if (e.clientX < innerWidth * 0.45 && !this.solParmak) { this.solParmak = { id: e.pointerId, x: e.clientX, y: e.clientY, dx: 0, dy: 0 }; this.cubukGoster(this.solParmak); }
      else if (!this.sagParmak) this.sagParmak = { id: e.pointerId, x: e.clientX, y: e.clientY };
    } else this.surukle = { id: e.pointerId, x: e.clientX, y: e.clientY };
  }
  isaretOynat(e) {
    if (!this.etkin || this.kilitli) return; const s = this.solParmak, r = this.sagParmak, f = this.surukle;
    if (s && s.id === e.pointerId) { s.dx = e.clientX - s.x; s.dy = e.clientY - s.y; this.cubukGoster(s); }
    else if (r && r.id === e.pointerId) { const o = 260 / Math.max(480, Math.min(innerWidth, 1400)); this.bx += (e.clientX - r.x) * o; this.by += (e.clientY - r.y) * o; r.x = e.clientX; r.y = e.clientY; }
    else if (f && f.id === e.pointerId) { this.fx += (e.clientX - f.x) * 2; this.fy += (e.clientY - f.y) * 2; f.x = e.clientX; f.y = e.clientY; }
  }
  isaretBirak(e) {
    if (this.solParmak && this.solParmak.id === e.pointerId) { this.solParmak = null; this.cubukGoster(null); }
    if (this.sagParmak && this.sagParmak.id === e.pointerId) this.sagParmak = null;
    if (this.surukle && this.surukle.id === e.pointerId) this.surukle = null;
  }
  cubukGoster(s) { if (this.olay.cubuk) this.olay.cubuk(s ? { x: s.x, y: s.y, dx: s.dx, dy: s.dy } : null); }

  /* oyun kolu (standart yerlesim): sol cubuk yurur, sag cubuk bakar, RT/A kosar, B/LT egilir, Start menu, LB/RB oda degistirir */
  kol(dt, g) {
    let p = null; try { p = navigator.getGamepads ? [...navigator.getGamepads()].find(k => k && k.connected && k.mapping === 'standard') : null; } catch (e) { p = null; }
    if (!p) return; const olu = (x, y) => { const u = Math.hypot(x, y); if (u < 0.16) return [0, 0]; const k = Math.min(1, (u - 0.16) / 0.8) / u; return [x * k, y * k]; };
    const b = i => !!(p.buttons[i] && (p.buttons[i].pressed || p.buttons[i].value > 0.4)), ilk = i => { const v = b(i), o = this.kolOnce[i]; this.kolOnce[i] = v; return v && !o; };
    const menu = ilk(9), onceki = ilk(4), sonraki = ilk(5), devam = ilk(0);
    if (menu || (!this.etkin && devam)) { if (this.olay.anlik) this.olay.anlik('menu'); return; }
    if (!this.etkin) return;
    if (onceki && this.olay.anlik) this.olay.anlik('onceki'); if (sonraki && this.olay.anlik) this.olay.anlik('sonraki');
    const [lx, ly] = olu(p.axes[0], p.axes[1]), [rx, ry] = olu(p.axes[2], p.axes[3]), u = Math.hypot(rx, ry);
    g.yan += lx; g.ileri -= ly; g.bakX += rx * u * 150 * dt; g.bakY += ry * u * 100 * dt;
    if (b(7) || b(0)) g.kos = true; if (b(1) || b(6)) g.egil = true;
  }

  /* karenin girdisi; sayaclar sifirlanir */
  al(dt) {
    const v = new Set(this.basili.values()); for (const a of this.vurus) v.add(a); this.vurus.clear();
    const i = (a, b) => (v.has(a) ? 1 : 0) - (v.has(b) ? 1 : 0);
    const g = { ileri: i('ileri', 'geri'), yan: i('sag', 'sol'), don: i('donSag', 'donSol'), bak: i('yukari', 'asagi'), kos: v.has('kos'), egil: v.has('egil'), duz: this.duz, fareX: this.fx, fareY: this.fy, bakX: this.bx, bakY: this.by };
    this.fx = this.fy = this.bx = this.by = 0; this.duz = false;
    const s = this.solParmak;
    if (s) { const R = 56, u = Math.hypot(s.dx, s.dy); if (u > 6) { const k = Math.min(1, (u - 6) / (R - 6)) / u; g.yan += s.dx * k; g.ileri -= s.dy * k; if (u > R * 1.7) g.kos = true; } }
    this.kol(dt, g);
    return g;
  }
}
/* klavyedeki harfler: fiziksel tus kodu -> kullanicinin gordugu harf (F klavyede de dogru yazilir) */
async function tusAdlari(kodlar) {
  const ad = {}; for (const k of kodlar) ad[k] = k.replace(/^Key|^Digit/, '');
  try { const m = await navigator.keyboard.getLayoutMap(); for (const k of kodlar) if (m.get(k)) ad[k] = m.get(k).toLocaleUpperCase('tr'); } catch (e) { /* yoksa Q klavye adlari kalir */ }
  return ad;
}

window.GezintiHareket = { Harita, Yuruyus, Girdi, tusAdlari, ucKonum, yay };
})();
