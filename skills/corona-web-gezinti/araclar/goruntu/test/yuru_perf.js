// Gercek kare akisi: odadan odaya yuruyen bir iz boyunca requestAnimationFrame araliklari (dene.ps1 -Is yuru). Kart yuku olcumunden ayri: takilma (kacan kare) burada gorunur.
(async () => {
  const G = __gezinti.ic.goruntu, I = G.ic, o = [], bek = ms => new Promise(r => setTimeout(r, ms)), H = __gezinti.ic.harita, Yuruyus = __gezinti.ic.yuru.constructor, odalar = __gezinti.ic.odalar;
  const { nx, ny, h, x0, y0 } = H, hu = (x, y) => [Math.floor((x - x0) / h), Math.floor((y - y0) / h)], yol = (a, b) => { // duvardan uzak durmayi yegleyen Dijkstra
    const U = new Float64Array(nx * ny).fill(Infinity), on = new Int32Array(nx * ny).fill(-1), [ai, aj] = hu(...a), [bi, bj] = hu(...b); const K = [[0, aj * nx + ai]]; U[aj * nx + ai] = 0;
    const it = (v, k) => { let i = K.length; K.push([v, k]); while (i) { const p = (i - 1) >> 1; if (K[p][0] <= K[i][0]) break;[K[p], K[i]] = [K[i], K[p]]; i = p; } }, ce = () => { const r = K[0], l = K.pop(); if (K.length) { K[0] = l; let i = 0; for (;;) { let c = 2 * i + 1; if (c >= K.length) break; if (c + 1 < K.length && K[c + 1][0] < K[c][0]) c++; if (K[i][0] <= K[c][0]) break;[K[c], K[i]] = [K[i], K[c]]; i = c; } } return r; };
    while (K.length) { const [v, k] = ce(); if (v > U[k]) continue; if (k === bj * nx + bi) break; const x = k % nx, y = (k / nx) | 0; for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const X = x + i, Y = y + j, q = Y * nx + X; if ((!i && !j) || X < 0 || Y < 0 || X >= nx || Y >= ny || !H.ulasilir[q]) continue; const m = v + Math.hypot(i, j) * (1 + 12 / Math.max(1, H.alan[q] - H.r + 2)); if (m < U[q]) { U[q] = m; on[q] = k; it(m, q); } } }
    const r = []; let k = bj * nx + bi; if (on[k] < 0) return null; while (k >= 0) { r.push([x0 + (k % nx + 0.5) * h, y0 + (((k / nx) | 0) + 0.5) * h]); k = on[k]; } return r.reverse();
  };
  const od = { ileri: 0, yan: 0, don: 0, bak: 0, kos: false, egil: false, duz: false, fareX: 0, fareY: 0, bakX: 0, bakY: 0 }, iz = [];
  const dur = odalar.map(q => H.enYakinBos(q.x, q.y, 8)); if (dur.length === 1) { let e = null; for (let k = 0; k < 24; k++) { const a = k * Math.PI / 12; let u = 0; while (H.ulasilirMi(dur[0][0] + Math.sin(a) * u, dur[0][1] + Math.cos(a) * u) && u < 1500) u += 4; if (!e || u > e[2]) e = [dur[0][0] + Math.sin(a) * (u - 8), dur[0][1] + Math.cos(a) * (u - 8), u]; } dur.push([e[0], e[1]]); }
  for (let i = 0; i < dur.length; i++) {
    const A = dur[i], B = dur[(i + 1) % dur.length], y = yol(A, B); if (!y) { o.push('yol yok: ' + i); continue; }
    const w = new Yuruyus(H); Object.assign(w.ayar, { sallanma: false }); w.git(A[0], A[1], iz.length ? iz[iz.length - 1][2] : odalar[0].yaw, 0); let k = 0, t = 0;
    while (t < 30 && Math.hypot(w.x - B[0], w.y - B[1]) > 12) { while (k < y.length - 1 && Math.hypot(w.x - y[k][0], w.y - y[k][1]) < 22) k++; const hed = Math.atan2(y[k][0] - w.x, y[k][1] - w.y) * 180 / Math.PI, da = ((hed - w.yaw) % 360 + 540) % 360 - 180, d2 = Math.max(-2.5, Math.min(2.5, da * 0.12)); w.adim(1 / 60, Object.assign({}, od, { ileri: Math.abs(da) < 60 ? 1 : 0.15, fareX: d2 / 0.075 })); t += 1 / 60; iz.push([w.x, w.y, w.yaw, i]); }
  }
  const es = G.ciz; G.ciz = () => { }; I.dinamik(1); G.ev(null, 0); await bek(100); const ar = [];
  await new Promise(r => { let s = 0, i = 0; const f = t => { const p = iz[i]; if (s) ar.push([t - s, i]); s = t; es(1 / 60, { konum: [p[0] / 100, 1.65, -p[1] / 100], yaw: p[2], pitch: 0, roll: 0, fovY: 58.7, kesildi: i === 0 }); if (++i < iz.length) requestAnimationFrame(f); else r(); }; requestAnimationFrame(f); });
  const q = ar.map(x => x[0]).sort((a, b) => a - b); G.ciz = es;
  return { kare: q.length, ortancaMs: +q[q.length >> 1].toFixed(1), p99Ms: +q[Math.floor(q.length * 0.99)].toFixed(1), enCokMs: +q[q.length - 1].toFixed(1), kacan25ms: ar.filter(x => x[0] > 25).length, gpuMs: __gezinti.bilgi().gpuMs, uyari: o };
})()
