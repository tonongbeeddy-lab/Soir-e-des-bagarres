// Outils de dessin 2D (style illustration plate) + personnages : le garçon, la grand-mère, la maman, la dame blanche.
const W = 1080, H = 1920, INK = '#1d1a24';
const cv = document.getElementById('c'); cv.width = W; cv.height = H;
const g = cv.getContext('2d');
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, k) => a + (b - a) * k;
const sm = k => { k = cl(k); return k * k * (3 - 2 * k); };
const P = (t, a, d) => cl((t - a) / d);
const E = (t, a, d) => sm(P(t, a, d));
const nz = (t, f = 1, s = 0) => Math.sin(t * f * 1.7 + s * 3.1) * .5 + Math.sin(t * f * 2.9 + s * 1.3 + 1) * .3 + Math.sin(t * f * 5.3 + s * 7) * .2;
function rnd(seed) { let x = seed * 9301 + 49297; return () => { x = (x * 9301 + 49297) % 233280; return x / 233280; }; }
function mix(c1, c2, k) { const a = hex(c1), b = hex(c2); return `rgb(${a.map((v, i) => Math.round(lerp(v, b[i], k))).join(',')})`; }
function hex(c) { if (c.startsWith('rgb')) return c.match(/\d+/g).slice(0, 3).map(Number); c = c.replace('#', ''); return [0, 2, 4].map(i => parseInt(c.substr(i, 2), 16)); }

// ---------- primitives
function sh(path, fill, lw = 5, ink = INK) { g.beginPath(); path(); if (fill) { g.fillStyle = fill; g.fill(); } if (lw) { g.lineWidth = lw; g.strokeStyle = ink; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); } }
const rr = (x, y, w, h, r) => () => g.roundRect(x, y, w, h, r);
const el = (x, y, rx, ry, a = 0) => () => g.ellipse(x, y, Math.abs(rx), Math.abs(ry), a, 0, Math.PI * 2);
const poly = pts => () => { g.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]); g.closePath(); };
function lg(x0, y0, x1, y1, st) { const q = g.createLinearGradient(x0, y0, x1, y1); st.forEach((c, i) => q.addColorStop(Array.isArray(c) ? c[0] : i / (st.length - 1), Array.isArray(c) ? c[1] : c)); return q; }
function rg(x, y, r0, r1, st) { const q = g.createRadialGradient(x, y, r0, x, y, r1); st.forEach((c, i) => q.addColorStop(Array.isArray(c) ? c[0] : i / (st.length - 1), Array.isArray(c) ? c[1] : c)); return q; }
function line(pts, w, col, lw = 5) {   // membre épais avec contour
  g.lineCap = 'round'; g.lineJoin = 'round';
  for (const [ww, cc] of [[w + lw * 2, INK], [w, col]]) { g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]); g.lineWidth = ww; g.strokeStyle = cc; g.stroke(); }
}
const arm = (x, y, k, a1, a2, l1, l2) => { const ex = x + k * Math.sin(a1) * l1, ey = y + Math.cos(a1) * l1, hx = ex + k * Math.sin(a1 + a2) * l2, hy = ey + Math.cos(a1 + a2) * l2; return [[x, y], [ex, ey], [hx, hy]]; };
function fullRect(c) { g.fillStyle = c; g.fillRect(-4000, -4000, 9000, 9000); }

// ---------- textures pré-calculées (feuillage, herbe)
function offscreen(w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return c; }
const LEAF = offscreen(512, 512, (q, w, h) => { const r = rnd(3); q.fillStyle = '#2f6b33'; q.fillRect(0, 0, w, h);
  for (let i = 0; i < 1400; i++) { const x = r() * w, y = r() * h, s = 10 + r() * 16, a = r() * 6.28; q.fillStyle = ['#255a2a', '#3a7d3c', '#2c6630', '#478f45', '#1f4f25'][i % 5];
    for (const dx of [-w, 0, w]) for (const dy of [-h, 0, h]) { q.beginPath(); q.ellipse(x + dx, y + dy, s, s * .55, a, 0, 7); q.fill(); } } });
const LEAF_N = offscreen(512, 512, (q, w, h) => { q.drawImage(LEAF, 0, 0); q.fillStyle = 'rgba(10,20,40,.62)'; q.fillRect(0, 0, w, h); });
const GRASS = offscreen(512, 512, (q, w, h) => { const r = rnd(7); q.fillStyle = '#5aa04a'; q.fillRect(0, 0, w, h);
  for (let i = 0; i < 2200; i++) { const x = r() * w, y = r() * h; q.strokeStyle = ['#4a8f3e', '#6bb556', '#3f8036'][i % 3]; q.lineWidth = 3; q.beginPath(); q.moveTo(x, y); q.lineTo(x + (r() - .5) * 8, y - 10 - r() * 10); q.stroke(); } });
const PAT = {};
function pat(img, key) { return PAT[key] || (PAT[key] = g.createPattern(img, 'repeat')); }
function hedge(x, y, w, h, night = 0, top = true) {
  g.save(); sh(() => { g.moveTo(x, y + h); g.lineTo(x, y + 30); for (let i = 0; i <= 20; i++) { const xx = x + w * i / 20; g.quadraticCurveTo(xx - w / 40, y - 16 + (i % 2) * 14, xx, y + (i % 3) * 6); } g.lineTo(x + w, y + h); g.closePath(); }, pat(night ? LEAF_N : LEAF, night ? 'ln' : 'l'), 0);
  g.fillStyle = 'rgba(0,0,0,.18)'; g.fillRect(x, y + h * .75, w, h * .25); g.restore();
}
function sky(top, bot, y0 = 0, y1 = H) { g.fillStyle = lg(0, y0, 0, y1, [top, bot]); g.fillRect(-2000, -2000, 5000, 6000); }
function cloud(x, y, s, c = '#ffffff') { g.fillStyle = c; for (const [dx, dy, r] of [[0, 0, 60], [55, -25, 55], [110, 0, 50], [-50, 10, 40], [160, 15, 35]]) { g.beginPath(); g.arc(x + dx * s, y + dy * s, r * s, 0, 7); g.fill(); } g.fillRect(x - 50 * s, y, 245 * s, 40 * s); }
function poles(x, y, h, n = 3, gap = 520) {
  for (let i = 0; i < n; i++) { const px = x + i * gap; sh(rr(px - 9, y - h, 18, h, 4), '#5a4434', 4); sh(rr(px - 60, y - h + 40, 120, 12, 3), '#5a4434', 4); }
  g.strokeStyle = '#2a2a30'; g.lineWidth = 3; for (const dy of [44, 80]) { g.beginPath(); g.moveTo(x - 600, y - h + dy + 40); for (let i = 0; i <= n; i++) g.quadraticCurveTo(x + i * gap - gap / 2, y - h + dy + 90, x + i * gap, y - h + dy); g.stroke(); }
}

// ---------- le garçon (moi : cheveux châtains en bataille, t-shirt jaune, short bleu)
const SKIN = '#f3c9a6', SKIN_D = '#e2ad86';
function kid(x, y, s, o = {}) {
  g.save(); g.translate(x, y); g.scale(s * (o.flip ? -1 : 1), s);
  const ph = o.run || 0, ra = o.runA || 0, back = o.view === 'back';
  g.translate(0, -Math.abs(Math.sin(ph)) * 14 * ra - (o.bob || 0));
  // jambes
  for (const k of [-1, 1]) { const sw = Math.sin(ph + (k > 0 ? 0 : Math.PI)) * ra, len = 185 * (1 - .32 * Math.max(0, sw));
    line([[k * 28, -205], [k * 30 + sw * 10 * k, -205 + len]], 34, SKIN); sh(rr(k * 30 - 22 + sw * 10 * k, -205 + len - 30, 44, 18, 6), '#ffffff', 4);
    sh(el(k * 34 + sw * 10 * k, -205 + len + 6, 32, 17), '#e94e3c', 5); }
  sh(rr(-64, -245, 128, o.pants ? 150 : 72, 22), o.pants || '#2f5d9e', 5);
  sh(() => { g.moveTo(0, -190); g.lineTo(0, -240); }, null, 4);
  // bras (derrière si de dos)
  const A = o.arms || [[.15, .15], [.15, .15]];
  const drawArm = (i) => { const k = i ? -1 : 1, sw = ra * Math.sin(ph + (i ? 0 : Math.PI)) * .8; const a = A[i];
    const pts = arm(k * 68, -360, k, a[0] + sw, a[1] + ra * .9, 85, 80); line(pts.slice(0, 2), 40, o.shirt || '#f6c533'); line(pts.slice(1), 30, SKIN);
    sh(el(pts[2][0], pts[2][1], 20, 20), SKIN, 4); };
  if (back) { drawArm(0); drawArm(1); }
  // tronc
  sh(rr(-72, -398, 144, 178, 44), o.shirt || '#f6c533', 5);
  g.fillStyle = o.stripe || '#e9a92a'; g.fillRect(-70, -330, 140, 16);
  if (o.bag && back) { sh(rr(-58, -390, 116, 140, 30), '#3f9b8f', 5); sh(rr(-36, -330, 72, 50, 14), '#348276', 4); }
  if (o.bag && !back) { g.fillStyle = '#3f9b8f'; g.fillRect(-60, -398, 18, 120); g.fillRect(42, -398, 18, 120); }
  if (!back) { drawArm(0); drawArm(1); }
  // tête
  const hx = (o.turn || 0) * 30, hy = -478, hr = 100;
  sh(rr(-20, -415, 40, 30, 8), SKIN_D, 0);
  for (const k of [-1, 1]) sh(el(k * 98, hy + 8, 18, 24), SKIN, 5);
  sh(el(0, hy, hr, hr * .97), o.pale ? mix(SKIN, '#dfe6ee', o.pale) : SKIN, 6);
  const HAIR = '#6b3e22';
  if (back) { sh(el(0, hy - 2, hr + 5, hr + 3), HAIR, 6);
    sh(() => { g.moveTo(-60, hy + hr - 30); for (let i = 0; i <= 6; i++) g.lineTo(-60 + i * 20, hy + hr - 30 - (i % 2) * 22); g.lineTo(60, hy + hr + 4); g.quadraticCurveTo(0, hy + hr + 14, -60, hy + hr + 4); g.closePath(); }, SKIN, 0);
    sh(() => { g.moveTo(-10, hy - hr + 4); g.quadraticCurveTo(10, hy - hr - 46, 34, hy - hr - 30); g.quadraticCurveTo(14, hy - hr - 20, 14, hy - hr + 6); }, HAIR, 5); }
  else {
    sh(() => { g.arc(0, hy, hr + 4, Math.PI * 1.0, Math.PI * 2.0); const sp = [[92, -18], [60, -50], [30, -26], [0, -58], [-30, -30], [-62, -52], [-94, -16]];
      for (const [px, py] of sp) g.lineTo(px + hx * .5, hy + py); g.closePath(); }, HAIR, 6);
    sh(() => { g.moveTo(-6 + hx * .3, hy - hr + 2); g.quadraticCurveTo(12, hy - hr - 50, 40, hy - hr - 34); g.quadraticCurveTo(18, hy - hr - 22, 16, hy - hr + 6); }, HAIR, 5);
    face(hx, hy + 18, o);
  }
  if (o.blanket) sh(() => { g.moveTo(-210, 10); g.quadraticCurveTo(-200, -420, 0, -440); g.quadraticCurveTo(200, -420, 210, 10); g.closePath(); }, '#4f6fa8', 6);
  g.restore();
}
function face(x, y, o) {
  const e = o.eyes || 'open', m = o.mouth || 'smile', lx = (o.look || [0, 0])[0] * 6, ly = (o.look || [0, 0])[1] * 5;
  g.fillStyle = 'rgba(240,120,120,.45)'; for (const k of [-1, 1]) { g.beginPath(); g.ellipse(x + k * 56, y + 28, 18, 10, 0, 0, 7); g.fill(); }
  for (const k of [-1, 1]) { const ex = x + k * 36, ey = y - 10;
    const ee = (e === 'wink' && k > 0) ? 'closed' : e;
    if (ee === 'closed') sh(() => { g.moveTo(ex - 13, ey); g.quadraticCurveTo(ex, ey + 9, ex + 13, ey); }, null, 6);
    else if (ee === 'wide') { sh(el(ex, ey, 17, 21), '#fff', 5); sh(el(ex + lx, ey + ly, 6, 7), INK, 0); }
    else { sh(el(ex + lx, ey + ly, 10, 14), INK, 0); sh(el(ex + lx + 3, ey + ly - 5, 3.5, 4), '#fff', 0); }
    sh(() => { g.moveTo(ex - 14 * k * -1 - 2 * k, ey - 30 - (o.worry ? k * -6 : 0) + (o.worry ? 4 : 0)); g.lineTo(ex + 14 * k, ey - 30 + (o.worry ? 6 : 0)); }, null, 6);
  }
  const my = y + 36;
  if (m === 'smile') sh(() => { g.moveTo(x - 16, my); g.quadraticCurveTo(x, my + 14, x + 16, my); }, null, 5);
  else if (m === 'o') sh(el(x, my + 4, 9, 12), '#7a2a2a', 4);
  else if (m === 'scared') sh(() => { g.moveTo(x - 18, my + 6); for (let i = 1; i <= 6; i++) g.lineTo(x - 18 + i * 6, my + (i % 2 ? 0 : 6)); }, null, 4);
  else sh(() => { g.moveTo(x - 12, my + 4); g.lineTo(x + 12, my + 4); }, null, 5);
}

// ---------- la grand-mère (chignon gris, kimono violet, ceinture prune)
function granny(x, y, s, o = {}) {
  g.save(); g.translate(x, y); g.scale(s * (o.flip ? -1 : 1), s);
  const skin = o.pale ? mix('#efc6a4', '#e8ecef', o.pale) : '#efc6a4', KIM = o.kim || '#7d63a8';
  for (const k of [-1, 1]) sh(el(k * 26, -8, 28, 14), '#3a2a2a', 4);
  sh(poly([[-78, -12], [78, -12], [64, -330], [-64, -330]]), KIM, 5);
  if (o.apron) sh(rr(-58, -250, 116, 220, 14), o.apron, 5); else { sh(rr(-70, -250, 140, 46, 8), '#4b2f5e', 5); sh(rr(-30, -246, 60, 38, 8), '#c9a04a', 4); }
  if (!o.apron) sh(poly([[-22, -330], [0, -270], [22, -330]]), '#f1e6d6', 4);
  const A = o.arms || [[.2, .3], [.2, .3]];
  for (const i of [0, 1]) { const k = i ? -1 : 1, a = A[i], pts = arm(k * 62, -315, k, a[0], a[1], 80, 75);
    line(pts.slice(0, 2), 50, KIM); line(pts.slice(1), 26, skin); sh(el(pts[2][0], pts[2][1], 17, 17), skin, 4);
    if (o.finger === i) { const fx = pts[2][0], fy = pts[2][1]; line([[fx, fy], [fx + k * 4, fy - 42]], 11, skin, 4); } }
  const hy = -420, hr = 86;
  sh(el(0, hy - hr - 6, 44, 34), '#b9b5c4', 5); if (!o.apron) line([[-46, hy - hr - 14], [50, hy - hr - 2]], 5, '#c9343a', 3);
  sh(el(0, hy, hr, hr * .98), skin, 6);
  sh(() => { g.arc(0, hy, hr + 3, Math.PI * 1.03, Math.PI * 1.97); g.quadraticCurveTo(40, hy - 50, 0, hy - 62); g.quadraticCurveTo(-40, hy - 50, -hr - 2, hy - 18); g.closePath(); }, '#b9b5c4', 6);
  for (const k of [-1, 1]) sh(el(k * 86, hy + 6, 14, 20), skin, 5);
  const fy = hy + 14;
  g.strokeStyle = 'rgba(150,90,70,.7)'; g.lineWidth = 3; for (const k of [-1, 1]) { g.beginPath(); g.moveTo(x * 0 + k * 52, fy - 4); g.lineTo(k * 64, fy - 12); g.stroke(); g.beginPath(); g.arc(k * 30, fy + 6, 14, .2, 1.2); g.stroke(); }
  const e = o.eyes || 'open';
  for (const k of [-1, 1]) { const ex = k * 30, ey = fy - 10;
    if (e === 'wide') { sh(el(ex, ey, 13, 16), '#fff', 4); sh(el(ex, ey, 4, 5), INK, 0); }
    else if (e === 'closed') sh(() => { g.moveTo(ex - 11, ey); g.quadraticCurveTo(ex, ey + 7, ex + 11, ey); }, null, 5);
    else { sh(el(ex, ey, 7, 9), INK, 0); }
    sh(() => { g.moveTo(ex - 13 * k * -1, ey - 22 + (o.stern ? 0 : 0)); g.lineTo(ex + 13 * k, ey - 22 + (o.stern ? -7 : o.worry ? 6 : 0)); }, null, 5);
  }
  const my = fy + 34, mo = o.mo || 0;
  if (mo > .06) sh(el(0, my + 4, 12 + mo * 4, 3 + mo * 13), '#6a2424', 4);
  else sh(() => { g.moveTo(-14, my + (o.stern ? 4 : 0)); g.quadraticCurveTo(0, my + (o.stern ? -2 : 8), 14, my + (o.stern ? 4 : 0)); }, null, 5);
  g.restore();
}

// ---------- la maman (carré brun, pull beige)
function mom(x, y, s, o = {}) {
  g.save(); g.translate(x, y); g.scale(s, s);
  const sit = o.sit;
  if (sit) { for (const k of [-1, 1]) { line([[k * 30, -230], [k * 30, -230 + 0], [k * 34 + 100, -230]], 40, '#3d5a86'); line([[k * 34 + 100, -230], [k * 34 + 104, -60]], 36, '#3d5a86'); sh(el(k * 34 + 118, -50, 34, 16), '#2a2a2a', 4); } }
  else for (const k of [-1, 1]) { line([[k * 30, -250], [k * 32, -20]], 38, '#3d5a86'); sh(el(k * 34, -10, 34, 16), '#2a2a2a', 4); }
  const top = sit ? -470 : -520;
  sh(rr(-80, top, 160, 250, 50), '#d9c2a0', 5);
  const A = o.arms || [[.12, .2], [.12, .2]];
  for (const i of [0, 1]) { const k = i ? -1 : 1, pts = arm(k * 74, top + 30, k, A[i][0], A[i][1], 95, 90); line(pts.slice(0, 2), 40, '#d9c2a0'); line(pts.slice(1), 26, '#f0c6a6'); sh(el(pts[2][0], pts[2][1], 17, 17), '#f0c6a6', 4); }
  const hy = top - 96, hr = 92, HAIR = '#4a2c1e';
  sh(() => { g.arc(0, hy, hr + 18, Math.PI * .85, Math.PI * 2.15); g.lineTo(hr + 22, hy + 80); g.lineTo(-hr - 22, hy + 80); g.closePath(); }, HAIR, 6);
  sh(el(0, hy, hr, hr * .98), '#f0c6a6', 6);
  sh(() => { g.arc(0, hy, hr + 6, Math.PI * 1.02, Math.PI * 1.98); g.quadraticCurveTo(30, hy - 40, -10, hy - 70); g.quadraticCurveTo(-60, hy - 40, -hr - 6, hy); g.closePath(); }, HAIR, 6);
  const fy = hy + 16, lx = (o.look || 0) * 8;
  for (const k of [-1, 1]) { const ex = k * 32, ey = fy - 10;
    if (o.eyes === 'wide') { sh(el(ex, ey, 15, 18), '#fff', 4); sh(el(ex + lx, ey, 5, 6), INK, 0); } else { sh(el(ex + lx, ey, 9, 12), INK, 0); sh(el(ex + lx + 3, ey - 4, 3, 3), '#fff', 0); }
    sh(() => { g.moveTo(ex - 13 * -k, ey - 26 + (o.worry ? -4 : 0)); g.lineTo(ex + 13 * k, ey - 26 + (o.worry ? 6 : 0)); }, null, 5); }
  g.fillStyle = 'rgba(240,120,120,.35)'; for (const k of [-1, 1]) { g.beginPath(); g.ellipse(k * 52, fy + 24, 16, 9, 0, 0, 7); g.fill(); }
  sh(() => { g.moveTo(-14, fy + 36); g.quadraticCurveTo(0, fy + (o.smile ? 46 : 38), 14, fy + 36); }, null, 5);
  g.restore();
}

// ---------- la dame blanche (très grande : chapeau blanc, robe blanche, longs cheveux noirs)
const HAT = '#f4f3ef', DRESS = '#f2f1ec', DRESS_S = '#cfd2d6', LADY_SKIN = '#e8e6e3';
function lady(x, y, s, o = {}) {      // pieds en (x,y), taille ~1150 px * s
  g.save(); g.translate(x, y); g.scale(s, s); g.rotate(o.lean || 0);
  const ph = o.run || 0, ra = o.runA || 0;
  // robe
  sh(() => { g.moveTo(-150 - ra * 20 * Math.sin(ph), 0); g.quadraticCurveTo(-120, -420, -80, -760); g.lineTo(80, -760); g.quadraticCurveTo(120, -420, 150 + ra * 20 * Math.sin(ph), 0); g.closePath(); }, lg(-150, 0, 150, 0, [DRESS_S, DRESS, DRESS, DRESS_S]), 6);
  g.strokeStyle = 'rgba(150,160,170,.5)'; g.lineWidth = 4; for (const dx of [-60, 0, 60]) { g.beginPath(); g.moveTo(dx * .5, -700); g.quadraticCurveTo(dx, -350, dx * 1.6, -10); g.stroke(); }
  // bras très longs
  const A = o.arms || [[.12, .05], [.12, .05]];
  for (const i of [0, 1]) { const k = i ? -1 : 1, sw = ra * Math.sin(ph + (i ? 0 : Math.PI)) * .5, pts = arm(k * 78, -740, k, A[i][0] + sw, A[i][1], 230, 220);
    line(pts, 30, LADY_SKIN); for (let f = -1; f <= 1; f++) line([pts[2], [pts[2][0] + k * f * 10, pts[2][1] + 46]], 8, LADY_SKIN, 3); }
  // tête, cheveux, chapeau
  g.translate(0, -760); g.rotate(o.headTilt || 0);
  ladyHead(0, -150, 1, o);
  g.restore();
}
function ladyHead(x, y, s, o = {}) {   // centre du visage en (x,y) ; rayon de visage ~ 78*s
  g.save(); g.translate(x, y); g.scale(s, s);
  const hair = '#0d0b10';
  sh(() => { g.moveTo(-100, -70); g.quadraticCurveTo(-122, 120, -104, 300); g.quadraticCurveTo(-60, 318, -30, 290); g.lineTo(30, 290); g.quadraticCurveTo(60, 318, 104, 300); g.quadraticCurveTo(122, 120, 100, -70); g.closePath(); }, hair, 5);
  sh(el(0, 0, 80, 100), LADY_SKIN, 5);
  g.fillStyle = rg(0, 10, 20, 105, [[0, 'rgba(0,0,0,0)'], [1, 'rgba(90,95,110,.35)']]); g.beginPath(); g.ellipse(0, 0, 80, 100, 0, 0, 7); g.fill();
  ladyFace(0, 10, 1, o);
  // mèches devant le visage
  sh(() => { g.moveTo(-82, -60); g.quadraticCurveTo(-70, 40, -92, 160); g.lineTo(-112, 160); g.quadraticCurveTo(-100, 20, -108, -60); g.closePath(); }, hair, 0);
  sh(() => { g.moveTo(82, -60); g.quadraticCurveTo(70, 40, 92, 160); g.lineTo(112, 160); g.quadraticCurveTo(100, 20, 108, -60); g.closePath(); }, hair, 0);
  sh(() => { g.moveTo(-84, -40); g.quadraticCurveTo(0, -95, 84, -40); g.lineTo(84, -78); g.lineTo(-84, -78); g.closePath(); }, hair, 0);
  // chapeau à large bord
  sh(el(0, -84, 230, 46), HAT, 6);
  g.fillStyle = 'rgba(160,165,175,.45)'; g.beginPath(); g.ellipse(0, -76, 225, 30, 0, 0, Math.PI); g.fill();
  sh(() => { g.moveTo(-95, -88); g.quadraticCurveTo(-98, -190, 0, -196); g.quadraticCurveTo(98, -190, 95, -88); g.closePath(); }, HAT, 6);
  sh(() => { g.moveTo(-96, -100); g.quadraticCurveTo(0, -84, 96, -100); g.lineTo(95, -128); g.quadraticCurveTo(0, -112, -95, -128); g.closePath(); }, '#141216', 0);
  g.restore();
}
function ladyFace(x, y, s, o = {}) {  // yeux creusés + grand sourire plein de dents
  const grin = o.grin || 0, st = o.stare ?? 1;
  g.save(); g.translate(x, y); g.scale(s, s);
  for (const k of [-1, 1]) { const ex = k * 32, ey = -14;
    g.fillStyle = rg(ex, ey + 4, 4, 40, [[0, 'rgba(10,8,14,1)'], [.55, 'rgba(25,22,32,.95)'], [1, 'rgba(80,80,95,0)']]); g.beginPath(); g.ellipse(ex, ey + 4, 36, 32, 0, 0, 7); g.fill();
    g.fillStyle = 'rgba(40,40,55,.45)'; g.beginPath(); g.ellipse(ex, ey + 30, 26, 12, 0, 0, 7); g.fill();
    g.fillStyle = '#f4f4f4'; g.beginPath(); g.arc(ex + (o.lx || 0) * 6, ey + 2, 5.5 * st + 1, 0, 7); g.fill();
    g.strokeStyle = INK; g.lineWidth = 3; g.beginPath(); g.moveTo(ex - k * 6, ey - 34); g.lineTo(ex + k * 26, ey - 28 + grin * 6); g.stroke(); }
  g.strokeStyle = 'rgba(60,60,70,.6)'; g.lineWidth = 3; g.beginPath(); g.moveTo(-4, 14); g.quadraticCurveTo(0, 26, 6, 24); g.stroke();
  if (grin < .05) { sh(() => { g.moveTo(-18, 52); g.lineTo(18, 52); }, null, 4); }
  else { const w = lerp(24, 70, grin), h = lerp(4, 36, grin), my = 46;
    sh(() => { g.moveTo(-w, my - grin * 10); g.quadraticCurveTo(0, my + h * 2.1, w, my - grin * 10); g.quadraticCurveTo(0, my + h * .2, -w, my - grin * 10); g.closePath(); }, '#2a1416', 4);
    g.save(); g.beginPath(); g.moveTo(-w, my - grin * 10); g.quadraticCurveTo(0, my + h * 2.1, w, my - grin * 10); g.quadraticCurveTo(0, my + h * .2, -w, my - grin * 10); g.closePath(); g.clip();
    g.fillStyle = '#f6f3ea'; g.beginPath(); g.moveTo(-w, my - grin * 10); g.quadraticCurveTo(0, my + h * 1.0, w, my - grin * 10); g.quadraticCurveTo(0, my + h * .2, -w, my - grin * 10); g.fill();
    g.beginPath(); g.moveTo(-w, my - grin * 10 + h * .9); g.quadraticCurveTo(0, my + h * 2.3, w, my - grin * 10 + h * .9); g.lineTo(w, my + h * 3); g.lineTo(-w, my + h * 3); g.fill();
    g.strokeStyle = '#3a2a2a'; g.lineWidth = 2.5; const n = Math.round(lerp(4, 14, grin));
    for (let i = 1; i < n; i++) { const xx = -w + 2 * w * i / n; g.beginPath(); g.moveTo(xx, my - 20); g.lineTo(xx, my + h * 2.4); g.stroke(); }
    g.beginPath(); g.moveTo(-w, my - grin * 10 + h * .55); g.quadraticCurveTo(0, my + h * 1.6, w, my - grin * 10 + h * .55); g.stroke();
    g.restore(); g.lineWidth = 3; g.strokeStyle = 'rgba(60,60,70,.5)';
    for (const k of [-1, 1]) { g.beginPath(); g.moveTo(k * (w + 4), my - grin * 12); g.quadraticCurveTo(k * (w + 10), my - grin * 30, k * (w - 4), my - grin * 40); g.stroke(); } }
  g.restore();
}
// anneaux sonores « po po po »
function rings(x, y, t, col = 'rgba(255,255,255,') {
  for (let i = 0; i < 3; i++) { const k = ((t * 1.2 + i / 3) % 1); g.strokeStyle = col + (1 - k) * .85 + ')'; g.lineWidth = 10 * (1 - k) + 2; g.beginPath(); g.arc(x, y, 30 + k * 220, 0, 7); g.stroke(); }
}
