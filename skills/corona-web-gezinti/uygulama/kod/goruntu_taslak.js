/* TASLAK goruntu (Gezinti.html?taslak=1): isik pisirilmeden once yuruyusu ve arayuzu denemek icin carpisma haritasini kutulara cevirir. Yalniz carpisma.js ve yerler.js ister.
   Asil modul goruntu.js ayni arayuzu saglar (referans/goruntuleyici.md). */
(function () {
'use strict';
/* odalarin sinirlari (2 cm pay ile) icindeki dolu hucre esya, disindaki duvar sayilir */
function kur({ tuval, THREE }) {
  let r, sahne, kamera, en = 1, boy = 1, oran = 1, elle = null, fark = 0, ev = 0, kalite = 'yuksek';
  const G = {
    kaliteler: [{ ad: 'dusuk', metin: 'Düşük' }, { ad: 'orta', metin: 'Orta' }, { ad: 'yuksek', metin: 'Yüksek' }], kaliteVarsayilan: 'yuksek', cagri: [], sonKam: null,
    veriler: () => ['deneme_a', 'deneme_b', 'deneme_resim'].filter(a => window.__gezinti.ic.veri.varMi(a)),
    async yukle({ veri, harita, odalar, ilerleme }) {
      for (const a of G.veriler()) if (a.endsWith('resim')) G.resimBoy = (await veri.resim(a)).width; else G['toplam_' + a] = (await veri.bayt(a)).reduce((x, y) => (x * 31 + y) >>> 0, 7);
      ilerleme(0.2, 'Işıklar kuruluyor');
      r = new THREE.WebGLRenderer({ canvas: tuval, antialias: true, powerPreference: 'high-performance' }); r.toneMapping = THREE.ACESFilmicToneMapping;
      sahne = new THREE.Scene(); sahne.background = new THREE.Color(0xcfd9e4); kamera = new THREE.PerspectiveCamera(60, 1, 0.05, 200);
      const { nx, ny, h, x0, y0, ham } = harita, kul = new Uint8Array(ham), kutu = [];
      const tur = (x, y) => odalar.some(o => o.bolge.some(d => x >= d[0] + 2 && x <= d[2] - 2 && y >= d[1] + 2 && y <= d[3] - 2)) ? 0 : 1;
      const T = new Uint8Array(nx * ny); for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) T[j * nx + i] = tur(x0 + (i + 0.5) * h, y0 + (j + 0.5) * h);
      for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) if (kul[j * nx + i]) { // dolu hucreleri buyuk dikdortgenlere topla
        const t = T[j * nx + i]; let a = i, b = j; while (a + 1 < nx && kul[j * nx + a + 1] && T[j * nx + a + 1] === t) a++;
        for (let s = true; s && b + 1 < ny;) { for (let q = i; q <= a; q++) if (!kul[(b + 1) * nx + q] || T[(b + 1) * nx + q] !== t) { s = false; break; } if (s) b++; }
        for (let q = j; q <= b; q++) kul.fill(0, q * nx + i, q * nx + a + 1); kutu.push([x0 + i * h, y0 + j * h, x0 + (a + 1) * h, y0 + (b + 1) * h, t]);
      }
      const g = new THREE.BoxGeometry(1, 1, 1), m = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ roughness: 0.8 }), kutu.length), M = new THREE.Matrix4(), c = new THREE.Color();
      kutu.forEach((k, i) => { const z = k[4] ? 260 : 76; M.makeScale((k[2] - k[0]) / 100, z / 100, (k[3] - k[1]) / 100).setPosition((k[0] + k[2]) / 200, z / 200, -(k[1] + k[3]) / 200); m.setMatrixAt(i, M); m.setColorAt(i, c.set(k[4] ? 0xe8e6e0 : 0x8a8d90)); }); sahne.add(m);
      const duz = (z, renk, ust) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(nx * h / 100, ny * h / 100), new THREE.MeshStandardMaterial({ color: renk, roughness: 0.6 })); p.rotation.x = ust ? Math.PI / 2 : -Math.PI / 2; p.position.set((x0 + nx * h / 2) / 100, z, -(y0 + ny * h / 2) / 100); sahne.add(p); }; duz(0, 0x3d464b, false); duz(2.6, 0xf0efec, true);
      sahne.add(new THREE.HemisphereLight(0xffffff, 0x5d6066, 2.2)); const d = new THREE.DirectionalLight(0xfff4e0, 1.6); d.position.set(2, 5, -6); sahne.add(d);
      ilerleme(0.7, 'Görüntü hazırlanıyor'); await new Promise(q => setTimeout(q, 30)); ilerleme(1);
    },
    boyut(w, h, o) { en = w; boy = h; oran = o; const k = { dusuk: 0.67, orta: 0.85, yuksek: 1 }[kalite]; r.setPixelRatio(oran * k); r.setSize(w, h, false); },
    ciz(dt, k) {
      if (k.kesildi) G.cagri.push(['kesildi', k.ad]); G.sonKam = Object.assign({}, k);
      const h = elle !== null ? elle : fark; ev = k.kesildi ? h : ev + (h - ev) * (1 - Math.exp(-3 * dt)); r.toneMappingExposure = Math.pow(2, ev) * 0.75;
      kamera.rotation.order = 'YXZ'; kamera.position.set(...k.konum); kamera.rotation.set(k.pitch * Math.PI / 180, -k.yaw * Math.PI / 180, k.roll * Math.PI / 180);
      kamera.fov = k.fovY; kamera.aspect = en / boy; kamera.near = k.yakin || 0.05; kamera.far = k.uzak || 200; kamera.updateProjectionMatrix(); r.render(sahne, kamera);
    },
    ev(v, f) { elle = v; fark = f || 0; G.cagri.push(['ev', v, f]); }, evSimdi: () => ev, kalite(k) { kalite = k; G.cagri.push(['kalite', k]); G.boyut(en, boy, oran); },
    bilgi: () => ({ cagri: r.info.render.calls, ucgen: r.info.render.triangles, dokuMB: 0 })
  };
  return G;
}
window.GezintiGoruntu = { kur };
})();
