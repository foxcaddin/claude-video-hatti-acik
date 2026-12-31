// Arayuz denemesi: sayfanin icinde calisir (dene.ps1 -Is arayuz). Acilis, fare kilidi, tuslar, menu, ayarlar, plan, dokunma, oyun kolu. Oda adlari ve yerleri uygulamadan okunur.
// Sahte fare kilidi kullanir: gorunmeyen tarayici gercek kilidi vermez; gercek kilit gorunen bir pencerede bir kez elle denenmelidir.
(async () => {
  const S = [], bekle = ms => new Promise(r => setTimeout(r, ms)), ic = __gezinti.ic, t = document.getElementById('tuval'), d = () => __gezinti.durum(), ok = (ad, k, x) => S.push([k ? 'GECTI' : 'KALDI', ad, x === undefined ? '' : x]);
  const G = ic.goruntu; if (!G.cagri) { G.cagri = []; for (const n of ['ev', 'kalite']) { const e = G[n].bind(G); G[n] = (...p) => { G.cagri.push(n === 'ev' ? [n, p[0], p[1]] : [n, p[0]]); return e(...p); }; } } // cagri kaydi
  const tus = (code, key, tip, o) => { const e = new KeyboardEvent(tip || 'keydown', Object.assign({ code, key, bubbles: true, cancelable: true }, o)); (document.activeElement || document.body).dispatchEvent(e); return e; };
  // denemenin yeri: bir oda baslangicindan en uzun duz yol (kosu ~2,5 m ister)
  const odalar = ic.odalar, H = ic.harita, tuslu = odalar.filter(o => o.no >= 1 && o.no <= 9), A1 = tuslu[tuslu.length - 1], B1 = tuslu[0]; let uz = null;
  for (const o of odalar) { const [x, y] = H.enYakinBos(o.x, o.y, 8); for (let k = 0; k < 24; k++) { const a = k * 15 * Math.PI / 180; let u = 0; while (u < 1500 && H.oku(x + Math.sin(a) * u, y + Math.cos(a) * u) > 24) u += 4; if (!uz || u > uz.u) uz = { x, y, yaw: k * 15, u }; } }
  const git = () => ic.yuru.git(uz.x, uz.y, uz.yaw, 0); ok('deneme yolu yeterli (>= 300 cm)', uz.u >= 300, uz);
  // sahte fare kilidi
  let kilit = null, istek = [], mod = 'ver'; Object.defineProperty(document, 'pointerLockElement', { configurable: true, get: () => kilit });
  const degis = k => { kilit = k; document.dispatchEvent(new Event('pointerlockchange')); };
  t.requestPointerLock = o => { istek.push(o ? JSON.stringify(o) : 'duz'); if (mod === 'desteksiz' && o) return Promise.reject(new DOMException('x', 'NotSupportedError')); if (mod === 'bekle') return Promise.reject(new DOMException('x', 'SecurityError')); degis(t); return Promise.resolve(); };
  document.exitPointerLock = () => degis(null);

  document.getElementById('bBasla').click(); await bekle(200);
  ok('basla dugmesi: yuruyor, kilitli, ham fare istendi', d().mod === 'yuruyor' && d().kilitli && istek[0] === '{"unadjustedMovement":true}', istek.join(' '));
  ok('kilitliyken bildirim yok, imlec gizli', !document.getElementById('bildirim').classList.contains('gorunur') && document.body.classList.contains('kilitli') && getComputedStyle(t).cursor === 'none');
  ic.yuru.git(uz.x, uz.y, uz.yaw, 0); await bekle(60);
  let y = d().yaw, p = d().pitch; document.dispatchEvent(new MouseEvent('mousemove', { movementX: 100, movementY: 50 })); await bekle(80);
  ok('kilitli fare 100,50 sayac = +7,5, -3,75 derece', Math.abs(d().yaw - y - 7.5) < 0.01 && Math.abs(d().pitch - p + 3.75) < 0.01, [d().yaw - y, d().pitch - p]);
  await bekle(50); document.dispatchEvent(new MouseEvent('mousemove', { movementX: 3 })); document.dispatchEvent(new MouseEvent('mousemove', { movementX: -900 })); await bekle(80); ok('sahte sicrama (-900) atildi', Math.abs(d().yaw - y - 7.725) < 0.01, d().yaw - y);
  degis(null); await bekle(100); ok('Esc kilidi acti: menu geldi', d().mod === 'menu' && !document.getElementById('menu').classList.contains('kapali'));
  mod = 'bekle'; istek = []; const e0 = tus('Escape', 'Escape'); await bekle(100); ok('menude Esc: devam', d().mod === 'yuruyor' && e0.defaultPrevented); await bekle(1500);
  ok('tarayici kilit vermezse ipucu cikar, klavye calisir', document.getElementById('bildirim').classList.contains('gorunur') && !d().kilitli, istek.length + ' deneme');
  mod = 'ver'; t.dispatchEvent(new PointerEvent('pointerdown', { pointerId: 1, pointerType: 'mouse', clientX: 500, clientY: 400, bubbles: true })); await bekle(100); ok('tiklayinca kilitlenir, ipucu kapanir', d().kilitli && !document.getElementById('bildirim').classList.contains('gorunur'));
  degis(null); await bekle(50); mod = 'desteksiz'; istek = []; document.querySelector('#menu .ana').click(); await bekle(150); ok('ham fare desteklenmezse duz kilide duser', d().kilitli && istek.join(' ') === '{"unadjustedMovement":true} duz', istek.join(' ')); mod = 'ver';

  // tuslar
  git(); await bekle(60); tus('KeyW', 'g'); await bekle(300); ok('F klavye: KeyW yerindeki "g" yurutur', d().hiz > 100, d().hiz); tus('KeyW', 'g', 'keyup'); await bekle(900); ok('birakinca durur', d().hiz === 0, d().hiz);
  const cs = tus('KeyS', 's', 'keydown', { ctrlKey: true }), f5 = tus('F5', 'F5'), sp = tus('Space', ' '), tab = tus('Tab', 'Tab'), cr = tus('KeyR', 'r', 'keydown', { ctrlKey: true }), alt = tus('AltLeft', 'Alt', 'keydown', { altKey: true });
  ok('Ctrl+S, bosluk, Tab, Alt engellenir; F5 ve Ctrl+R serbest', cs.defaultPrevented && sp.defaultPrevented && tab.defaultPrevented && alt.defaultPrevented && !f5.defaultPrevented && !cr.defaultPrevented); window.dispatchEvent(new Event('blur')); await bekle(400);
  ok('odak gidince butun tuslar birakilir', d().hiz === 0 && ic.girdi.basili.size === 0, d().hiz);
  tus('Numpad' + A1.no, String(A1.no)); tus('Numpad' + A1.no, String(A1.no), 'keyup'); await bekle(60); ok('sayi takimi ' + A1.no + ' = oda ' + A1.no, d().odaNo === A1.no && d().oda === A1.ad, d().oda); git(); await bekle(60); tus('Numpad8', 'ArrowUp'); await bekle(250); ok('NumLock kapali: sayi takimi 8 = ileri', d().hiz > 90, d().hiz); tus('Numpad8', 'ArrowUp', 'keyup'); await bekle(500);
  tus('KeyW', 'w'); tus('KeyS', 's'); await bekle(300); ok('W+S birlikte durur', d().hiz === 0); tus('KeyW', 'w', 'keyup'); tus('KeyS', 's', 'keyup');
  tus('ShiftLeft', 'Shift', 'keydown', { shiftKey: true }); tus('ShiftRight', 'Shift', 'keydown', { shiftKey: true }); tus('ShiftRight', 'Shift', 'keyup', { shiftKey: false }); ok('cift Shift: biri birakilinca takili kalmaz', ![...ic.girdi.basili.values()].includes('kos'));
  git(); await bekle(60); tus('ShiftLeft', 'Shift', 'keydown', { shiftKey: true }); tus('KeyW', 'W', 'keydown', { shiftKey: true }); let enH = 0; for (let k = 0; k < 14; k++) { await bekle(50); enH = Math.max(enH, d().hiz); } ok('Shift+W kosu ~308', enH > 295 && enH < 312, enH); tus('KeyW', 'W', 'keyup', { shiftKey: true }); tus('ShiftLeft', 'Shift', 'keyup'); await bekle(500);
  tus('Digit' + B1.no, '!', 'keydown', { shiftKey: true }); await bekle(60); ok('Shift basiliyken ' + B1.no + ' = oda ' + B1.no, d().odaNo === B1.no);
  tus('PageDown', 'PageDown', 'keydown', {}); tus('PageDown', 'PageDown', 'keyup'); { const n = d().odaNo; tus('Digit9', '9'); await bekle(60); ok('olmayan oda numarasi yok sayilir', odalar.some(o => o.no === 9) || d().odaNo === n); }
  tus('ControlLeft', 'Control', 'keydown', { ctrlKey: true }); let b = new Event('beforeunload', { cancelable: true }); window.dispatchEvent(b); const b1 = b.defaultPrevented; tus('ControlLeft', 'Control', 'keyup'); b = new Event('beforeunload', { cancelable: true }); window.dispatchEvent(b); ok('yururken Ctrl+W sorar, normal kapatma sormaz', b1 && !b.defaultPrevented);

  // tam ekran gecisinde kilit duserse menu acilmaz, yeniden kilitlenir
  const rf = document.documentElement.requestFullscreen; document.documentElement.requestFullscreen = () => { degis(null); return Promise.resolve(); }; tus('KeyF', 'f'); await bekle(200); ok('tam ekran gecisinde yuruyus surer', d().mod === 'yuruyor' && d().kilitli); document.documentElement.requestFullscreen = rf;
  tus('KeyP', 'p'); await bekle(900); const on = (window.GEZINTI_AYAR || {}).dosyaAdi || 'Gezinti'; ok('P: resim', (window.__indirilen || '').startsWith(on.replace(/[\\/:*?"<>|]/g, '')) && /\.png$/.test(window.__indirilen || ''), window.__indirilen + ' ' + JSON.stringify(__gezinti.sonResim));

  // menu, ayarlar
  tus('Escape', 'Escape'); await bekle(350); ok('klavye kilitliyken Esc menuyu acar, fareyi birakir', d().mod === 'menu' && !d().kilitli);
  const sayfa = document.querySelector('[aria-label="Ayarlar"]'), kay = ad => sayfa.querySelector('input[aria-label="' + ad + '"]'), ver = (ad, v) => { const k = kay(ad); k.value = v; k.dispatchEvent(new Event('input')); };
  ver('Fare hassasiyeti', 2); ver('Yürüme hızı', 200); ver('Göz yüksekliği', 180); ver('Görüş açısı', 70); ver('Parlaklık', 0.5); await bekle(120); const a = d();
  ok('ayarlar hemen uygulanir', Math.abs(ic.yuru.ayar.fare - 0.15) < 1e-9 && ic.yuru.ayar.hiz === 200 && Math.abs(a.konum[1] - 1.8) < 1e-6 && Math.abs(a.fovY - 2 * Math.atan(Math.tan(35 * Math.PI / 180) * 9 / 16) * 180 / Math.PI) < 1e-6 && JSON.stringify(G.cagri.filter(c => c[0] === 'ev').pop()) === '["ev",null,0.5]', [a.konum[1], a.fovY]);
  [...sayfa.querySelectorAll('button')].find(q => q.textContent === 'Elle').click(); ver('Parlaklık (EV)', 1.5); await bekle(100); ok('elle EV', JSON.stringify(G.cagri.filter(c => c[0] === 'ev').pop()) === '["ev",1.5,0]'); [...sayfa.querySelectorAll('button')].find(q => q.textContent === 'Orta').click(); ok('kalite', G.cagri.some(c => c[0] === 'kalite' && c[1] === 'orta'));
  [...sayfa.querySelectorAll('[role=switch]')].forEach(q => q.click()); ok('ters fare ve bas sallanmasi anahtarlari', ic.yuru.ayar.tersY === true && ic.yuru.ayar.sallanma === false);
  await bekle(350); const kayit = Object.keys(localStorage).filter(k => k.startsWith('gezinti_ayar')).map(k => localStorage.getItem(k)).join(''); ok('kayit', /"hiz":200/.test(kayit), kayit);
  const pl = document.getElementById('plan'), r = pl.getBoundingClientRect(), hed = A1, pn = H.enYakinBos(hed.x, hed.y, 8), uv = ic.arayuz.plan.ekrana(pn[0], pn[1]); // planda bir odanin baslangic noktasi
  pl.dispatchEvent(new MouseEvent('click', { clientX: r.left + r.width * uv[0], clientY: r.top + r.height * uv[1], bubbles: true })); await bekle(100); ok('plana tiklayinca oraya gider, menu acik kalir', d().mod === 'menu' && d().odaNo === hed.no && Math.hypot(d().cm[0] - pn[0], d().cm[1] - pn[1]) < 12, d().cm.map(Math.round) + ' ' + d().oda);
  document.querySelectorAll('.odalar button')[odalar.indexOf(B1)].click(); await bekle(150); ok('oda listesi: odaya gider, yuruyuse doner', d().mod === 'yuruyor' && d().odaNo === B1.no && d().kilitli);

  { const b = document.getElementById('bildirim'), A = ic.arayuz; A.bildir('kalici', 0); A.bildir('sureli', 200); A.bildir('kalici', 0); const x = b.textContent; await bekle(300); const y1 = b.textContent, g = b.classList.contains('gorunur'); A.bildirimKapat(); ok('sureli bildirim kalici ipucunun onune gecer, sonra ipucu doner', x === 'sureli' && y1 === 'kalici' && g && !b.classList.contains('gorunur')); }
  // dokunma
  degis(null); await bekle(60); document.querySelector('#menu .ana').click(); degis(null); await bekle(30); tus('Escape', 'Escape'); await bekle(60); if (d().mod !== 'yuruyor') ic.yuruyuseGec(); kilit = null; mod = 'bekle'; ic.girdi.kilitli = false; git(); await bekle(80);
  const P = (tip, id, x, yy) => t.dispatchEvent(new PointerEvent(tip, { pointerId: id, pointerType: 'touch', clientX: x, clientY: yy, bubbles: true, cancelable: true })), gn = innerWidth / 1920, yk = innerHeight / 1080;
  P('pointerdown', 11, 250 * gn, 700 * yk); P('pointermove', 11, 250 * gn, 700 * yk - 60); await bekle(500); const h1 = d().hiz, cubuk = !document.getElementById('parmak').hidden; y = d().yaw; P('pointerdown', 12, 1300 * gn, 500 * yk); P('pointermove', 12, 1300 * gn + 100, 500 * yk); await bekle(80); const dy = d().yaw - y; P('pointerup', 12, 1300 * gn + 100, 500 * yk); P('pointerup', 11, 250 * gn, 700 * yk - 60); await bekle(900);
  ok('dokunma: sol parmak yurutur, sag parmak bakar, menu dugmesi gorunur', h1 > 150 && dy > 5 && cubuk && !document.getElementById('bMenu').hidden && document.getElementById('parmak').hidden && d().hiz === 0, [h1, dy, cubuk, document.getElementById('bMenu').hidden, document.getElementById('parmak').hidden, d().hiz]);
  const bs = G.boyut; let cag = 0; G.boyut = (...q) => { cag++; bs(...q); }; window.dispatchEvent(new Event('resize')); ok('pencere boyu degisince goruntu.boyut', cag === 1);
  // oyun kolu
  navigator.getGamepads = () => [{ connected: true, mapping: 'standard', axes: [0, -1, 0.5, 0], buttons: Array.from({ length: 17 }, () => ({ pressed: false, value: 0 })) }]; git(); await bekle(40); y = d().yaw; await bekle(400); ok('oyun kolu: yurur ve doner', d().hiz > 100 && d().yaw > y + 2, [d().hiz, d().yaw - y]); navigator.getGamepads = () => []; await bekle(500);
  return S;
})()
