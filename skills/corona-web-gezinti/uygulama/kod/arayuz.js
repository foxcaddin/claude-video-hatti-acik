/* Gezinti - acilis, Esc menusu, yururken gorunen yazilar. Karar vermez: olaylari ana.js'e bildirir.
   window.GezintiArayuz.kur(olay) -> arayuz nesnesi */
(function () {
'use strict';
const $ = id => document.getElementById(id);
/* el('div.sinif#kimlik', {ozellik}, cocuk...) */
function el(tanim, oz, ...cocuk) {
  const m = tanim.match(/^[a-z0-9]+/i)[0], e = document.createElement(m);
  for (const p of tanim.slice(m.length).match(/[.#][^.#]+/g) || []) if (p[0] === '#') e.id = p.slice(1); else e.classList.add(p.slice(1));
  for (const k in oz || {}) if (k.startsWith('on')) e.addEventListener(k.slice(2), oz[k]); else if (k in e && k !== 'role') e[k] = oz[k]; else e.setAttribute(k, oz[k]);
  for (const c of cocuk) if (c != null) e.append(c); return e;
}
const SAHNE = window.GEZINTI_AYAR || {};
const tr = (v, n) => v.toFixed(n).replace('.', ',').replace('-', '−');

function kur(olay) {
  const A = { ad: { KeyW: 'W', KeyA: 'A', KeyS: 'S', KeyD: 'D', KeyQ: 'Q', KeyE: 'E', KeyC: 'C', KeyF: 'F', KeyP: 'P' }, dokunma: false, odalar: [], plan: null };
  const giris = $('giris'), tuval = $('tuval');

  /* ---- tus rehberi (acilista ve menude ayni) */
  const kb = (...a) => a.map(x => el('kbd', null, x));
  function rehber(hedef) {
    const t = A.ad, satir = A.dokunma
      ? [[['Sol parmak'], 'yürü'], [['Sağ parmak'], 'etrafa bak'], [['Uzağa çek'], 'koş'], [['Menü'], 'odalar ve ayarlar']]
      : [[[t.KeyW, t.KeyA, t.KeyS, t.KeyD], 'yürü'], [['Fare'], 'etrafa bak'], [['↑', '↓', '←', '→'], 'yürü, sağa sola dön'], [[t.KeyQ, t.KeyE], 'sağa sola dön'], [['Shift'], 'koş'], [[t.KeyC], 'eğil'],
        [SAHNE.odaSay === 1 ? ['1'] : ['1', '–', String(Math.min(9, SAHNE.odaSay || 9))], 'odalara git'], [['Page Up', 'Page Down'], 'yukarı, aşağı bak'], [['Home'], 'düz bak'], [[t.KeyF], 'tam ekran'], ...(SAHNE.resimYok ? [] : [[[t.KeyP], 'resim kaydet']]), [['Esc'], 'menü']];
    // acilista kisa hali yeter
    const kisa = hedef.id === 'rehber' && !A.dokunma ? satir.filter(s => !/Page|Home/.test(s[0][0]) && s[0][0] !== t.KeyQ) : satir;
    hedef.replaceChildren(el('dl.tuslar', null, ...kisa.flatMap(s => [el('dt', null, ...s[0].map(x => x === '–' ? '–' : kb(x)[0])), el('dd', null, s[1])])));
  }

  /* ---- yururken: oda adi, ipucu, bildirim */
  const odaAdi = el('div#odaAdi', { 'aria-live': 'polite' }), ipucu = el('div#ipucu', null, 'Esc: menü'), bildirim = el('div#bildirim', { role: 'status' });
  const hud = el('div.hud', null, odaAdi, ipucu, bildirim), bMenu = el('button.dugme#bMenu', { type: 'button', hidden: true, onclick: () => olay.menu() }, 'Menü');
  const topuz = el('i'), parmak = el('div#parmak', { hidden: true }, topuz);
  let tOda = 0, tIpucu = 0, tBil = 0;
  const goster = (e, sure, eski) => { clearTimeout(eski); e.classList.add('gorunur'); return sure ? setTimeout(() => e.classList.remove('gorunur'), sure) : 0; };

  /* ---- menu */
  const bDevam = el('button.dugme.ana', { type: 'button', onclick: () => olay.devam() }, 'Devam et');
  const plan = el('canvas#plan', { role: 'img', 'aria-label': 'Plan. Tıklanan yere gidilir.' });
  const liste = el('ul.odalar'), sOda = el('section', { role: 'tabpanel', 'aria-label': 'Odalar' }, plan, liste);
  const sAyar = el('section', { role: 'tabpanel', 'aria-label': 'Ayarlar', hidden: true }), sTus = el('section', { role: 'tabpanel', 'aria-label': 'Tuşlar', hidden: true });
  const sekme = [['Odalar', sOda], ['Ayarlar', sAyar], ['Tuşlar', sTus]].map(([ad, s], i, h) => el('button', { type: 'button', role: 'tab', 'aria-selected': String(i === 0), onclick: () => sekmeAc(i) }, ad));
  function sekmeAc(i) { [sOda, sAyar, sTus].forEach((s, k) => { s.hidden = k !== i; sekme[k].setAttribute('aria-selected', String(k === i)); }); sayfalar.scrollTop = 0; }
  const sayfalar = el('div.sayfalar', null, sOda, sAyar, sTus);
  const bTam = el('button.dugme', { type: 'button', onclick: () => olay.tamEkran() }), bResim = el('button.dugme', { type: 'button', onclick: () => olay.resim(), hidden: !!SAHNE.resimYok });
  const menu = el('aside#menu.kapali', { role: 'dialog', 'aria-label': 'Menü', oncontextmenu: e => e.preventDefault() },
    el('div.menu-bas', null, el('h2', null, SAHNE.baslik || 'Gezinti'), bDevam), el('div.sekmeler', { role: 'tablist' }, ...sekme), sayfalar, el('div.menu-alt', null, bTam, bResim));
  const altYaz = tam => { bTam.replaceChildren(tam ? 'Tam ekrandan çık' : 'Tam ekran', kb(A.ad.KeyF)[0]); bResim.replaceChildren('Resim kaydet', kb(A.ad.KeyP)[0]); };

  /* ---- ayarlar */
  const bagla = {}; // anahtar -> deger yazici
  function kaydirici(k, ad, enaz, encok, adim, yazi) {
    const o = el('output'), r = el('input', { type: 'range', min: enaz, max: encok, step: adim, 'aria-label': ad });
    const yaz = v => { r.value = v; r.style.setProperty('--dolu', (100 * (v - enaz) / (encok - enaz)).toFixed(1) + '%'); o.textContent = yazi(+v); r.setAttribute('aria-valuetext', o.textContent); };
    r.addEventListener('input', () => { yaz(+r.value); olay.ayar(k, +r.value); }); bagla[k] = yaz;
    return el('div.ayar', null, el('div.ust', null, el('span', null, ad), o), r);
  }
  function secim(k, secenek, ad) {
    const b = secenek.map(s => el('button', { type: 'button', onclick: () => { bagla[k](s.ad); olay.ayar(k, s.ad); } }, s.metin));
    bagla[k] = v => b.forEach((x, i) => x.setAttribute('aria-pressed', String(secenek[i].ad === v)));
    return el('div.secim', { role: 'group', 'aria-label': ad }, ...b);
  }
  function anahtar(k, ad) {
    const b = el('button.anahtar', { type: 'button', role: 'switch', onclick: () => { const v = b.getAttribute('aria-checked') !== 'true'; bagla[k](v); olay.ayar(k, v); } }, ad, el('i'));
    bagla[k] = v => b.setAttribute('aria-checked', String(!!v)); return b;
  }
  A.ayarKur = kaliteler => {
    const oto = kaydirici('evFark', 'Parlaklık', -2, 2, 0.1, v => (v > 0 ? '+' : '') + tr(v, 1)), elle = kaydirici('evElle', 'Parlaklık (EV)', -5, 5, 0.1, v => (v > 0 ? '+' : '') + tr(v, 1));
    const isik = secim('isik', [{ ad: 'oto', metin: 'Otomatik' }, { ad: 'elle', metin: 'Elle' }], 'Parlaklık ayarı'), isikYaz = bagla.isik;
    bagla.isik = v => { isikYaz(v); oto.hidden = v !== 'oto'; elle.hidden = v === 'oto'; };
    sAyar.replaceChildren(
      kaydirici('fare', 'Fare hassasiyeti', 0.2, 3, 0.05, v => tr(v, 2) + ' ×'), kaydirici('hiz', 'Yürüme hızı', 60, 300, 5, v => v + ' cm/sn'),
      kaydirici('goz', 'Göz yüksekliği', 110, 200, 1, v => v + ' cm'), kaydirici('gorus', 'Görüş açısı', 60, 110, 1, v => v + '°'),
      el('div.ayar', null, el('div.ust', null, el('span', null, 'Işık ayarı'), isik)), oto, elle,
      kaliteler && kaliteler.length > 1 ? el('div.ayar.kalite', null, el('div.ust', null, el('span', null, 'Görüntü kalitesi')), secim('kalite', kaliteler, 'Görüntü kalitesi')) : '',
      anahtar('tersY', 'Ters fare (yukarı aşağı)'), anahtar('sallanma', 'Yürürken baş sallanması'),
      el('button.sifirla', { type: 'button', onclick: () => olay.sifirla() }, 'Varsayılan ayarlara dön'));
  };
  A.ayarYaz = a => { for (const k in bagla) if (a[k] !== undefined && a[k] !== null) bagla[k](a[k]); };

  /* ---- kucuk plan: carpisma haritasindan. Menu dar oldugu icin uzun kenar yatay durur: kuzey-guney boyu uzun sahnede kuzey sagda, digerlerinde yukarida */
  A.planKur = (harita, odalar) => {
    A.odalar = odalar;
    liste.replaceChildren(...odalar.map((o, i) => el('li', null, el('button', { type: 'button', onclick: () => olay.oda(i) }, kb(String(o.no))[0], el('span', null, o.ad), el('span.burada')))));
    const { nx, ny, ham, h, x0, y0 } = harita, N = nx * ny, ic = new Uint8Array(N), dis = new Uint8Array(N);
    const komsu = k => { const x = k % nx; return [x > 0 ? k - 1 : -1, x < nx - 1 ? k + 1 : -1, k - nx, k + nx].filter(q => q >= 0 && q < N); };
    // zemin: yurunebilen yer ve esyaya kadar kalan 6 hucre; dis: bina disi; kalan her sey duvar ya da esya
    let sinir = []; for (let k = 0; k < N; k++) if (harita.ulasilir[k]) { ic[k] = 1; sinir.push(k); }
    for (let n = 0; n < 6; n++) { const y = []; for (const k of sinir) for (const q of komsu(k)) if (!ic[q] && !ham[q]) { ic[q] = 1; y.push(q); } sinir = y; }
    const yig = []; for (let k = 0; k < N; k++) { const x = k % nx, y = (k / nx) | 0; if ((!x || !y || x === nx - 1 || y === ny - 1) && !ham[k] && !ic[k]) { dis[k] = 1; yig.push(k); } }
    while (yig.length) for (const q of komsu(yig.pop())) if (!dis[q] && !ham[q] && !ic[q]) { dis[q] = 1; yig.push(q); }
    let xa = nx, xb = 0, ya = ny, yb = 0; for (let k = 0; k < ic.length; k++) if (ic[k]) { const x = k % nx, y = (k / nx) | 0; xa = Math.min(xa, x); xb = Math.max(xb, x); ya = Math.min(ya, y); yb = Math.max(yb, y); }
    xa = Math.max(0, xa - 22); xb = Math.min(nx - 1, xb + 22); ya = Math.max(0, ya - 10); yb = Math.min(ny - 1, yb + 12);
    const yatik = yb - ya > xb - xa, g = yatik ? yb - ya + 1 : xb - xa + 1, yk = yatik ? xb - xa + 1 : yb - ya + 1, r = document.createElement('canvas'); r.width = g; r.height = yk; const c = r.getContext('2d'), im = c.createImageData(g, yk);
    for (let Y = 0; Y < yk; Y++) for (let X = 0; X < g; X++) { // yatik: ekran sagi = kuzey (y), ekran ustu = bati (x kucuk)
      const k = yatik ? (ya + X) * nx + xa + Y : (yb - Y) * nx + xa + X, p = (Y * g + X) * 4, t = ic[k] ? [82, 85, 89, 255] : dis[k] ? [0, 0, 0, 0] : [40, 42, 45, 255]; im.data.set(t, p);
    }
    c.putImageData(im, 0, 0);
    A.plan = yatik ? { r, g, yk, aci: 0, ekrana: (x, y) => [((y - y0) / h - ya) / g, ((x - x0) / h - xa) / yk], dunyaya: (u, v) => [x0 + (xa + v * yk) * h, y0 + (ya + u * g) * h] }
      : { r, g, yk, aci: -90, ekrana: (x, y) => [((x - x0) / h - xa) / g, (yb + 1 - (y - y0) / h) / yk], dunyaya: (u, v) => [x0 + (xa + u * g) * h, y0 + (yb + 1 - v * yk) * h] };
  };
  A.planCiz = (d) => {
    if (!A.plan || !plan.clientWidth) return; const P = A.plan, o = Math.min(3, devicePixelRatio || 1), W = Math.round(plan.clientWidth * o), H = Math.round(W * P.yk / P.g);
    if (plan.width !== W || plan.height !== H) { plan.width = W; plan.height = H; plan.style.aspectRatio = P.g + '/' + P.yk; }
    const c = plan.getContext('2d'); c.clearRect(0, 0, W, H); c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high'; c.drawImage(P.r, 0, 0, W, H);
    const b = W / 400; c.font = `600 ${11.5 * b}px "Segoe UI", sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#d6d4cd';
    for (const q of A.odalar) { const [u, v] = P.ekrana(...(q.yazi || [q.x, q.y])); c.fillText(q.no, u * W, v * H); }
    const [u, v] = P.ekrana(d.x, d.y), a = (d.yaw + P.aci) * Math.PI / 180, px = u * W, py = v * H; // yaw 0 = kuzey, + doguya
    const g = c.createRadialGradient(px, py, 0, px, py, 30 * b); g.addColorStop(0, 'rgba(227,165,28,.75)'); g.addColorStop(1, 'rgba(227,165,28,0)');
    c.fillStyle = g; c.beginPath(); c.moveTo(px, py); c.arc(px, py, 30 * b, a - 0.7, a + 0.7); c.fill();
    c.fillStyle = '#e3a51c'; c.beginPath(); c.arc(px, py, 4.6 * b, 0, 7); c.fill(); c.lineWidth = 1.5 * b; c.strokeStyle = '#141517'; c.stroke();
  };
  plan.addEventListener('click', e => { if (!A.plan) return; const k = plan.getBoundingClientRect(), q = A.plan.dunyaya((e.clientX - k.left) / k.width, (e.clientY - k.top) / k.height); olay.yer(q[0], q[1]); });

  /* ---- acilis */
  A.ilerleme = (oran, yazi, sayi) => {
    const y = $('yukleme'); if (!y) return; $('cubukDolu').style.transform = 'scaleX(' + Math.max(0, Math.min(1, oran)).toFixed(4) + ')'; y.setAttribute('aria-valuenow', Math.round(oran * 100));
    if (yazi) $('yukYazi').textContent = yazi; $('yukSayi').textContent = sayi || '';
  };
  A.uyari = t => { const d = $('durum'); if (d) d.after(el('p.uyari', null, t)); };
  A.baslangic = () => {
    const b = el('button.dugme.ana#bBasla', { type: 'button', onclick: () => olay.basla() }, 'Gezmeye başla');
    $('durum').replaceChildren(b, A.dokunma ? '' : el('span.yan', null, 'ya da Enter')); tuval.classList.add('gorunur'); b.focus({ preventScroll: true, focusVisible: false });
  };
  A.sahneGoster = () => tuval.classList.add('gorunur');

  /* ---- durum gecisleri */
  A.yuruyus = () => { giris.classList.add('kapali'); menu.classList.add('kapali'); menu.inert = true; giris.inert = true; document.body.classList.add('yuruyor'); hud.hidden = false; bMenu.hidden = !A.dokunma; A.ipucuGoster(); if (document.activeElement && document.activeElement !== tuval) document.activeElement.blur(); tuval.focus({ preventScroll: true }); };
  A.menuAc = d => { document.body.classList.remove('yuruyor'); bMenu.hidden = true; ipucu.classList.remove('gorunur'); odaAdi.classList.remove('gorunur'); menu.inert = false; menu.classList.remove('kapali'); A.konumYaz(d); requestAnimationFrame(() => { A.planCiz(d); bDevam.focus({ preventScroll: true, focusVisible: false }); }); };
  A.konumYaz = d => { [...liste.children].forEach((li, i) => { li.querySelector('.burada').textContent = A.odalar[i].no === d.oda ? 'buradasınız' : ''; }); if (!menu.classList.contains('kapali')) A.planCiz(d); };
  A.kilit = k => document.body.classList.toggle('kilitli', k);
  A.odaGoster = ad => { odaAdi.textContent = ad; tOda = goster(odaAdi, 2600, tOda); };
  A.ipucuGoster = () => { if (!A.dokunma) tIpucu = goster(ipucu, 7000, tIpucu); };
  // sure 0: kalici ipucu. Sureli bildirim onu ortmez, yalniz sirasi bitene kadar one gecer
  let kalici = '';
  const kaliciYaz = () => { tBil = 0; if (kalici) { bildirim.textContent = kalici; bildirim.classList.add('gorunur'); } else bildirim.classList.remove('gorunur'); };
  A.bildir = (t, sure) => { if (sure === 0) { kalici = t; if (!tBil) kaliciYaz(); return; } clearTimeout(tBil); bildirim.textContent = t; bildirim.classList.add('gorunur'); tBil = setTimeout(kaliciYaz, sure || 2600); };
  A.bildirimKapat = () => { clearTimeout(tBil); tBil = 0; kalici = ''; bildirim.classList.remove('gorunur'); };
  A.cubuk = s => { parmak.hidden = !s; if (s) { const u = Math.hypot(s.dx, s.dy), k = u > 56 ? 56 / u : 1; parmak.style.left = s.x + 'px'; parmak.style.top = s.y + 'px'; topuz.style.transform = `translate(${s.dx * k}px,${s.dy * k}px)`; } };
  A.gizle = v => { for (const e of [giris, menu, hud, bMenu]) e.style.display = v ? 'none' : ''; };
  A.tamEkranYaz = altYaz;
  A.tusAdlari = ad => { Object.assign(A.ad, ad); rehber($('rehber')); rehber(sTus); altYaz(!!document.fullscreenElement); };
  A.dokunmatik = v => { if (A.dokunma === v) return; A.dokunma = v; A.tusAdlari({}); const s = document.querySelector('#durum .yan'); if (s) s.hidden = v; if (document.body.classList.contains('yuruyor')) bMenu.hidden = !v; };
  A.sekmeAc = sekmeAc;

  // menu acikken Esc ve rakamlar; sayfa kaydirma ve yakinlastirma kapali
  window.addEventListener('keydown', e => {
    const acilis = $('bBasla') && !giris.classList.contains('kapali'), menude = !menu.classList.contains('kapali');
    if (e.defaultPrevented || e.repeat || e.ctrlKey || e.altKey || e.metaKey || !(acilis || menude)) return;
    let is = null;
    if (acilis && /^(Enter|NumpadEnter|Space)$/.test(e.code)) is = olay.basla; // odak dugmede olmasa da baslatir
    else if (menude && e.code === 'Escape') is = olay.devam;
    else if (e.code === 'KeyF') is = olay.tamEkran; else if (e.code === 'KeyP') is = olay.resim;
    else if (/^(Digit|Numpad)[1-9]$/.test(e.code) && (/^Digit/.test(e.code) || /^\d$/.test(e.key))) { const i = A.odalar.findIndex(o => o.no === +e.code.slice(-1)); if (i >= 0) is = () => olay.oda(i); }
    if (is) { e.preventDefault(); is(); }
  });
  window.addEventListener('wheel', e => { if (e.ctrlKey) e.preventDefault(); }, { passive: false });
  document.body.append(hud, bMenu, parmak, menu); hud.hidden = true; menu.inert = true;
  A.dokunma = !!(window.matchMedia && matchMedia('(pointer: coarse)').matches && !matchMedia('(any-pointer: fine)').matches);
  A.tusAdlari({});
  return A;
}
window.GezintiArayuz = { kur };
})();
