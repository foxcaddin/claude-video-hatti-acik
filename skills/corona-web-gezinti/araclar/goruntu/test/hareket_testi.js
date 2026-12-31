// Yuruyus denemesi: sayfanin icinde calisir (dene.ps1 -Is hareket). Oda baslangiclari, kare hizi bagimsizligi, duvara surunme, hizlar, 40 dakikalik rastgele yuruyus, odadan odaya gercekten yurume.
// Gorunen kare cizilmez: ayni Yuruyus sinifi sanal zamanla adimlanir. Sonuc: [GECTI/KALDI, ad, sayilar]
(() => {
  const { Yuruyus } = GezintiHareket, H = __gezinti.ic.harita, S = [], yv = v => Math.round(v * 1000) / 1000, ok = (ad, k, x) => S.push([k ? 'GECTI' : 'KALDI', ad, x === undefined ? '' : x]);
  const od = { ileri: 0, yan: 0, don: 0, bak: 0, kos: false, egil: false, duz: false, fareX: 0, fareY: 0, bakX: 0, bakY: 0 }, odalar = __gezinti.ic.odalar, R = H.r;
  const yeni = (x, y, yaw, o) => { const w = new Yuruyus(H); Object.assign(w.ayar, { sallanma: false, hiz: 140, goz: 165, fare: 0.075, tersY: false }, o); w.git(x, y, yaw, 0); return w; };
  { let n = 0; for (let k = 0; k < H.ulasilir.length; k++) n += H.ulasilir[k]; ok('yurunebilir alan', n > 0, yv(n * H.h * H.h / 1e4) + ' m2, beden yaricapi ' + R + ' cm'); }
  for (const o of odalar) { const b = H.enYakinBos(o.x, o.y, 8), k = Math.hypot(b[0] - o.x, b[1] - o.y); ok('baslangic: ' + o.ad, H.ulasilirMi(b[0], b[1]) && k < 100, 'kayma ' + yv(k) + ' cm, aciklik ' + yv(H.oku(b[0], b[1])) + ' cm'); }

  // ayni girdi, degisik kare hizlari
  const kos = (fps, sn, bas, girdi) => { const w = yeni(...bas), iz = [], dt = 1 / fps, n = Math.round(sn * fps); let enaz = 1e9; for (let i = 0; i < n; i++) { const t = i * dt, g = Object.assign({}, od, girdi(t, dt)); w.adim(dt, g); enaz = Math.min(enaz, H.oku(w.x, w.y)); iz.push([w.x, w.y]); } return { w, iz, enaz }; };
  const senaryo = {}; for (const o of odalar) { const [x, y] = H.enYakinBos(o.x, o.y, 8), A = o.no + ' '; senaryo[A + 'duz'] = [[x, y, o.yaw], 4, () => ({ ileri: 1 })]; senaryo[A + 'capraz kosu'] = [[x, y, o.yaw + 35], 4, () => ({ ileri: 1, kos: true })]; senaryo[A + 'donerek'] = [[x, y, o.yaw - 60], 4, t => ({ ileri: 0.6, don: t < 2 ? 1 : -1 })]; senaryo[A + 'fareyle'] = [[x, y, o.yaw + 180], 3, (t, dt) => ({ ileri: 1, fareX: 300 * dt })]; }
  let enFark = [0, ''], enaz = 1e9; for (const ad in senaryo) {
    const [bas, sn, g] = senaryo[ad], r = {}; for (const f of [20, 60, 144]) r[f] = kos(f, sn, bas, g); let e = 0; r[20].iz.forEach((p, i) => { const a = r[60].iz[Math.round((i + 1) * 3) - 1]; e = Math.max(e, Math.hypot(p[0] - a[0], p[1] - a[1])); }); if (e > enFark[0]) enFark = [yv(e), ad]; for (const f of [20, 60, 144]) enaz = Math.min(enaz, r[f].enaz);
  }
  ok('20 / 60 / 144 kare: beden esyaya girmez', enaz >= R - 0.05, 'en az aciklik ' + yv(enaz) + ' cm'); ok('20 ile 60 kare arasi iz farki < 15 cm', enFark[0] < 15, enFark);
  { // kosede sarkac gibi sallanma: her odadan 24 yone, yuruyerek ve kosarak 5 sn. Duvar surtunmesi varken en cok 4 yon degisimi (toplam < 2 cm), yokken 5-7 (15 cm'ye kadar)
    let en = [0, ''], kos_ = 0; for (const o of odalar) { const [x, y] = H.enYakinBos(o.x, o.y, 8); for (let k = 0; k < 24; k++) for (const hizli of [false, true]) {
      const w = yeni(x, y, k * 15); let px = w.x, py = w.y, a = [0, 0], n = 0; for (let i = 0; i < 300; i++) { w.adim(1 / 60, Object.assign({}, od, { ileri: 1, kos: hizli })); const b = [w.x - px, w.y - py]; if (a[0] * b[0] + a[1] * b[1] < 0 && Math.max(Math.hypot(a[0], a[1]), Math.hypot(b[0], b[1])) > 0.05) n++; a = b; px = w.x; py = w.y; }
      kos_++; if (n > en[0]) en = [n, o.ad + ' ' + k * 15 + ' derece' + (hizli ? ' kosu' : '')]; } }
    ok('kosede sallanma yok (en cok 4 yon degisimi)', en[0] <= 4, { kosu: kos_, enCok: en });
  }
  { // hizlar: en acik odada
    let uz = null; for (const o of odalar) { const [x, y] = H.enYakinBos(o.x, o.y, 8); for (let k = 0; k < 24; k++) { const a = k * 15 * Math.PI / 180; let u = 0; while (u < 1500 && H.oku(x + Math.sin(a) * u, y + Math.cos(a) * u) > R + 6) u += 4; if (!uz || u > uz.u) uz = { x, y, yaw: k * 15, u }; } }
    const enCok = (g, sn) => { const w = yeni(uz.x, uz.y, uz.yaw); let v = 0; for (let i = 0; i < sn * 60; i++) { w.adim(1 / 60, Object.assign({}, od, g)); v = Math.max(v, Math.hypot(w.vx, w.vy)); } return v; }, a = enCok({ ileri: 1 }, 1), b = enCok({ ileri: 1, kos: true }, 0.8), m = yeni(uz.x, uz.y, 0); m.adim(1 / 60, Object.assign({}, od, { fareX: 100, fareY: 50 })); const d = yeni(uz.x, uz.y, 0); for (let i = 0; i < 180; i++) d.adim(1 / 60, Object.assign({}, od, { don: 1 })); const c = yeni(uz.x, uz.y, 0); for (let i = 0; i < 60; i++) c.adim(1 / 60, Object.assign({}, od, { egil: true }));
    ok('hizlar', Math.abs(a - 140) < 2 && Math.abs(b - 308) < 4 && Math.abs(m.yaw - 7.5) < 0.01 && Math.abs(c.z - 105) < 1, { yuru: yv(a), kos: yv(b), donusDerSn: yv(d.vd), egilmeGoz: yv(c.z), fare100: [yv(m.yaw), yv(m.pitch)], yol: uz.u });
  }
  { // rastgele 40 dk: degisen kare suresi (4-100 ms), kosu, ani donusler; her karede aciklik ve ulasilir bolge denetimi
    let s = 12345; const rs = () => (s = (s * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff, w = yeni(odalar[0].x, odalar[0].y, odalar[0].yaw), gez = new Set(), T0 = performance.now(); let en = 1e9, disari = 0, dar = 0, kare = 0, enUzun = 0, t = 0, g = Object.assign({}, od), degis = 0;
    while (t < 2400) {
      const dt = rs() < 0.5 ? 1 / 60 : 0.004 + rs() * 0.096; if (t > degis) { g = Object.assign({}, od, { ileri: rs() < 0.8 ? 1 : -1, yan: Math.round(rs() * 2 - 1), don: Math.round(rs() * 2 - 1) * rs(), kos: rs() < 0.6 }); degis = t + 0.2 + rs() * 2.5; }
      const ax = w.x, ay = w.y; w.adim(dt, Object.assign({}, g, { fareX: rs() < 0.03 ? (rs() - 0.5) * 2000 : 0 })); enUzun = Math.max(enUzun, Math.hypot(w.x - ax, w.y - ay) / dt); en = Math.min(en, H.oku(w.x, w.y)); if (!H.ulasilirMi(w.x, w.y)) dar++; if (!odalar.some(o => o.bolge.some(b => w.x >= b[0] - 60 && w.x <= b[2] + 60 && w.y >= b[1] - 60 && w.y <= b[3] + 60))) disari++; kare++; t += dt; gez.add(Math.floor(w.x / 20) + ',' + Math.floor(w.y / 20));
    }
    ok('rastgele 40 dakika: esyaya girmez, odalarin disina cikmaz', disari === 0 && en >= R - 0.05, { kare, enAzAciklik: yv(en), odaDisi: disari, darCepte: dar, enYuksekHiz: yv(enUzun), gezilen20cm: gez.size, adimMikroSn: yv((performance.now() - T0) * 1000 / kare) });
  }
  { // odadan odaya gercekten yuruyerek
    const { nx, ny, h, x0, y0 } = H, hu = (x, y) => [Math.floor((x - x0) / h), Math.floor((y - y0) / h)], yol = (a, b) => { // duvardan uzak durmayi yegleyen Dijkstra
      const U = new Float64Array(nx * ny).fill(Infinity), on = new Int32Array(nx * ny).fill(-1), [ai, aj] = hu(...a), [bi, bj] = hu(...b); const K = [[0, aj * nx + ai]]; U[aj * nx + ai] = 0;
      const it = (v, k) => { let i = K.length; K.push([v, k]); while (i) { const p = (i - 1) >> 1; if (K[p][0] <= K[i][0]) break;[K[p], K[i]] = [K[i], K[p]]; i = p; } }, ce = () => { const r = K[0], l = K.pop(); if (K.length) { K[0] = l; let i = 0; for (;;) { let c = 2 * i + 1; if (c >= K.length) break; if (c + 1 < K.length && K[c + 1][0] < K[c][0]) c++; if (K[i][0] <= K[c][0]) break;[K[c], K[i]] = [K[i], K[c]]; i = c; } } return r; };
      while (K.length) { const [v, k] = ce(); if (v > U[k]) continue; if (k === bj * nx + bi) break; const x = k % nx, y = (k / nx) | 0; for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const X = x + i, Y = y + j, q = Y * nx + X; if ((!i && !j) || X < 0 || Y < 0 || X >= nx || Y >= ny || !H.ulasilir[q]) continue; const m = v + Math.hypot(i, j) * (1 + 12 / Math.max(1, H.alan[q] - H.r + 2)); if (m < U[q]) { U[q] = m; on[q] = k; it(m, q); } } }
      const r = []; let k = bj * nx + bi; if (on[k] < 0) return null; while (k >= 0) { r.push([x0 + (k % nx + 0.5) * h, y0 + (((k / nx) | 0) + 0.5) * h]); k = on[k]; } return r.reverse();
    };
    if (odalar.length > 1) for (const f of [20, 60]) for (let i = 0; i < odalar.length; i++) {
      const p = odalar[i], q = odalar[(i + 1) % odalar.length], ad = f + ' kare: ' + p.ad + ' > ' + q.ad, A = H.enYakinBos(p.x, p.y, 8), B = H.enYakinBos(q.x, q.y, 8), y = yol(A, B); if (!y) { ok(ad, false, 'YOL YOK: kapi haritada kapali olabilir'); continue; }
      const w = yeni(A[0], A[1], 0); let k = 0, t = 0; while (t < 90 && Math.hypot(w.x - B[0], w.y - B[1]) > 12) { while (k < y.length - 1 && Math.hypot(w.x - y[k][0], w.y - y[k][1]) < 22) k++; const hed = Math.atan2(y[k][0] - w.x, y[k][1] - w.y) * 180 / Math.PI, da = ((hed - w.yaw) % 360 + 540) % 360 - 180; w.adim(1 / f, Object.assign({}, od, { ileri: Math.abs(da) < 60 ? 1 : 0.15, fareX: da * 0.35 / 0.075 })); t += 1 / f; }
      const var_ = Math.hypot(w.x - B[0], w.y - B[1]) <= 12; ok(ad, var_, var_ ? yv(t) + ' sn' : 'TAKILDI ' + yv(w.x) + ',' + yv(w.y));
    }
  }
  return S;
})()
