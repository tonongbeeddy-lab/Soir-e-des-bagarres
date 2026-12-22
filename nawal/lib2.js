// Personnages et décors du Nawal : l'oncle, le voisin, la bête, le village mexicain.
const SK2 = '#d9a27a', SK2_D = '#c48a62';
// ---------- l'oncle (moustache, cheveux noirs plaqués, chemise blanche, pantalon marron)
function uncle(x, y, s, o = {}) {
  g.save(); g.translate(x, y); g.scale(s * (o.flip ? -1 : 1), s);
  const skin = SK2, shirt = o.shirt || '#f4f1e8', short = o.short;
  for (const k of [-1, 1]) { line([[k * 32, -300], [k * 34, -30]], 44, '#6a4a32'); sh(el(k * 38, -14, 38, 16), '#4a3020', 4); }
  sh(rr(-84, -320, 168, 34, 8), '#3a2a20', 5); sh(rr(-16, -318, 32, 30, 4), '#c9a04a', 3);
  sh(rr(-88, -600, 176, 300, 46), shirt, 5);
  g.strokeStyle = 'rgba(0,0,0,.25)'; g.lineWidth = 3; g.beginPath(); g.moveTo(0, -585); g.lineTo(0, -320); g.stroke();
  for (let i = 0; i < 5; i++) { g.fillStyle = '#8a8a80'; g.beginPath(); g.arc(8, -560 + i * 52, 4, 0, 7); g.fill(); }
  sh(poly([[-30, -600], [0, -560], [30, -600]]), skin, 4);
  if (o.blood) { g.fillStyle = `rgba(170,20,24,${.85 * o.blood})`; g.beginPath(); g.ellipse(-70, -560, 30 * o.blood + 8, 38 * o.blood + 8, .3, 0, 7); g.fill(); }
  const A = o.arms || [[.12, .12], [.12, .12]];
  for (const i of [0, 1]) { const k = i ? -1 : 1, pts = arm(k * 82, -585, k, A[i][0], A[i][1], 120, 110);
    line(pts.slice(0, 2), 46, shirt); if (short) { line(pts.slice(1), 30, skin); } else { line(pts.slice(1), 42, shirt); }
    sh(el(pts[2][0], pts[2][1], 22, 22), skin, 4); }
  const hy = -700, hr = 92;
  sh(rr(-22, -620, 44, 30, 8), SK2_D, 0);
  for (const k of [-1, 1]) sh(el(k * 90, hy + 10, 15, 22), skin, 5);
  sh(el(0, hy, hr * .95, hr), o.pale ? mix(skin, '#c8ccd0', o.pale) : skin, 6);
  sh(() => { g.arc(0, hy, hr + 4, Math.PI * 1.05, Math.PI * 1.95); g.quadraticCurveTo(40, hy - 70, -20, hy - 64); g.quadraticCurveTo(-60, hy - 60, -hr, hy - 20); g.closePath(); }, '#15110e', 6);
  const fy = hy + 10, ge = o.glow;
  for (const k of [-1, 1]) { const ex = k * 32, ey = fy - 12;
    if (ge) { g.fillStyle = '#6dff6a'; g.shadowColor = '#6dff6a'; g.shadowBlur = 30; g.beginPath(); g.ellipse(ex, ey, 11, 9, 0, 0, 7); g.fill(); g.shadowBlur = 0; }
    else if (o.eyes === 'closed') sh(() => { g.moveTo(ex - 11, ey); g.quadraticCurveTo(ex, ey + 7, ex + 11, ey); }, null, 5);
    else { sh(el(ex, ey, 8, 10), INK, 0); sh(el(ex + 2, ey - 3, 2.5, 3), '#fff', 0); }
    const br = o.grimace ? 8 : o.mean ? -8 : 0;
    sh(() => { g.moveTo(ex - 16 * -k, ey - 26 + (o.grimace ? -2 : 0)); g.lineTo(ex + 16 * k, ey - 26 + br); }, null, 7); }
  sh(() => { g.moveTo(-4, fy + 2); g.quadraticCurveTo(4, fy + 22, -6, fy + 22); }, null, 4);
  const my = fy + 44, mo = o.mo || 0;
  if (o.grin) { sh(() => { g.moveTo(-38, my - 6); g.quadraticCurveTo(0, my + 34, 38, my - 6); g.quadraticCurveTo(0, my + 8, -38, my - 6); }, '#f6f3ea', 4);
    g.strokeStyle = '#555'; g.lineWidth = 2; for (let i = -3; i <= 3; i++) { g.beginPath(); g.moveTo(i * 9, my); g.lineTo(i * 9, my + 18); g.stroke(); } }
  else if (o.grimace) sh(() => { g.moveTo(-24, my + 6); for (let i = 1; i <= 8; i++) g.lineTo(-24 + i * 6, my + (i % 2 ? 0 : 6)); }, '#fff', 4);
  else if (mo > .06) sh(el(0, my + 4, 14 + mo * 4, 3 + mo * 14), '#6a2424', 4);
  else sh(() => { g.moveTo(-20, my); g.quadraticCurveTo(0, my + (o.smile ? 16 : 4), 20, my); }, null, 5);
  // moustache
  sh(() => { g.moveTo(-40, my - 2); g.quadraticCurveTo(-30, my - 26, 0, my - 18); g.quadraticCurveTo(30, my - 26, 40, my - 2); g.quadraticCurveTo(20, my - 10, 0, my - 8); g.quadraticCurveTo(-20, my - 10, -40, my - 2); }, '#15110e', 3);
  g.restore();
}
// ---------- le voisin (vieux, chauve, débardeur blanc, cheveux gris sur les côtés)
function neighbour(x, y, s, o = {}) {
  g.save(); g.translate(x, y); g.scale(s * (o.flip ? -1 : 1), s);
  const skin = '#c98e64';
  for (const k of [-1, 1]) { line([[k * 30, -280], [k * 32, -30]], 40, '#7a6a52'); sh(el(k * 36, -14, 34, 15), '#3a2a20', 4); }
  sh(rr(-80, -560, 160, 290, 40), '#f2efe6', 5); g.fillStyle = skin; g.beginPath(); g.ellipse(0, -560, 46, 30, 0, 0, Math.PI); g.fill();
  const A = o.arms || [[.12, .15], [.12, .15]];
  for (const i of [0, 1]) { const k = i ? -1 : 1, pts = arm(k * 76, -540, k, A[i][0], A[i][1], 110, 100); line(pts, 30, skin); sh(el(pts[2][0], pts[2][1], 20, 20), skin, 4);
    if (o.point === i) line([pts[2], [pts[2][0] + k * Math.sin(A[i][0] + A[i][1]) * 40, pts[2][1] + Math.cos(A[i][0] + A[i][1]) * 40]], 10, skin, 4); }
  if (o.rifle) { g.save(); g.translate(-60, -420); g.rotate(-.5); sh(rr(-20, -260, 22, 360, 6), '#3a2a20', 4); sh(rr(-14, -280, 10, 120, 3), '#555', 3); g.restore(); }
  const hy = -650, hr = 84;
  sh(el(0, hy, hr * .95, hr), skin, 6);
  for (const k of [-1, 1]) { sh(el(k * 82, hy + 8, 14, 20), skin, 5); sh(el(k * 74, hy - 10, 18, 34), '#d8d8d8', 4); }
  g.strokeStyle = 'rgba(120,70,50,.6)'; g.lineWidth = 3; for (const yy of [-58, -48]) { g.beginPath(); g.moveTo(-30, hy + yy); g.quadraticCurveTo(0, hy + yy - 6, 30, hy + yy); g.stroke(); }
  for (const k of [-1, 1]) { const ex = k * 30, ey = hy - 4; sh(el(ex, ey, 7, 9), INK, 0); sh(() => { g.moveTo(ex - 14 * -k, ey - 24); g.lineTo(ex + 14 * k, ey - 20 + (o.angry ? -8 : 0)); }, '#d8d8d8', 7); }
  sh(() => { g.moveTo(-34, hy + 36); g.quadraticCurveTo(0, hy + 18, 34, hy + 36); g.quadraticCurveTo(0, hy + 30, -34, hy + 36); }, '#d8d8d8', 3);
  const mo = o.mo || 0; if (mo > .06) sh(el(0, hy + 46, 12, 3 + mo * 12), '#6a2424', 4); else sh(() => { g.moveTo(-14, hy + 48); g.lineTo(14, hy + 48); }, null, 4);
  g.restore();
}
// ---------- le nawal : bête noire décharnée, à quatre pattes, yeux verts
const BEAST = '#16141a', BEAST_L = '#2a2630';
function nawal(x, y, s, o = {}) {      // vue de profil, regarde à droite ; pattes au sol en y
  g.save(); g.translate(x, y); g.scale(s * (o.flip ? -1 : 1), s);
  const ph = o.run || 0, ra = o.runA || 0, sn = o.sniff || 0;
  g.translate(0, -Math.abs(Math.sin(ph)) * 20 * ra);
  const leg = (bx, by, k, back) => { const sw = Math.sin(ph + k) * ra * .7, a1 = (back ? -.35 : .25) + sw;
    const kx = bx + Math.sin(a1) * 150, ky = by + Math.cos(a1) * 150, a2 = back ? .9 + sw * .6 : -.15 + sw * .4;
    const fx = kx + Math.sin(a1 - a2) * 150, fy = Math.min(0, ky + Math.cos(a1 - a2) * 150);
    line([[bx, by], [kx, ky], [fx, fy]], 34, BEAST, 3); line([[fx, fy], [fx + 34, fy]], 16, BEAST, 3);
    g.strokeStyle = '#d8d0c0'; g.lineWidth = 3; for (let c = 0; c < 3; c++) { g.beginPath(); g.moveTo(fx + 40, fy - 6 + c * 5); g.lineTo(fx + 54, fy + c * 5); g.stroke(); } };
  leg(-160, -300, 1.6, 1); leg(140, -320, 0, 0);
  // corps voûté
  sh(() => { g.moveTo(-230, -320); g.quadraticCurveTo(-200, -470, 0, -440); g.quadraticCurveTo(160, -460, 230, -380); g.quadraticCurveTo(200, -280, 100, -280); g.quadraticCurveTo(0, -250, -120, -270); g.quadraticCurveTo(-210, -260, -230, -320); g.closePath(); }, BEAST, 5);
  g.strokeStyle = BEAST_L; g.lineWidth = 6; for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(-40 + i * 34, -420); g.quadraticCurveTo(-30 + i * 34, -350, -50 + i * 34, -290); g.stroke(); }
  g.fillStyle = BEAST; for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(-200 + i * 45, -440 + Math.abs(i - 4) * 6); g.lineTo(-180 + i * 45, -490 + Math.abs(i - 4) * 4 + Math.sin(T * 9 + i) * 4); g.lineTo(-160 + i * 45, -440); g.fill(); }
  sh(() => { g.moveTo(-220, -330); g.quadraticCurveTo(-330, -330 - 60 * Math.sin(ph * .5 + 1), -360, -240); g.quadraticCurveTo(-300, -300, -220, -300); }, BEAST, 4);
  leg(-110, -290, 1.6 + Math.PI, 1); leg(190, -320, Math.PI, 0);
  if (o.wound) { g.fillStyle = '#b01820'; g.beginPath(); g.ellipse(150, -400, 22, 16, .4, 0, 7); g.fill(); }
  // tête de canidé, cou tendu
  g.save(); g.translate(220, -400); g.rotate(.15 + sn * .35 + (o.howl ? -.9 : 0));
  sh(() => { g.moveTo(-20, -40); g.quadraticCurveTo(60, -80, 120, -40); g.lineTo(220, -10); g.quadraticCurveTo(230, 20, 200, 30); g.lineTo(100, 40); g.quadraticCurveTo(20, 50, -20, 30); g.closePath(); }, BEAST, 5);
  sh(poly([[20, -50], [50, -130], [80, -55]]), BEAST, 5);
  g.fillStyle = '#6dff6a'; g.shadowColor = '#6dff6a'; g.shadowBlur = 26; g.beginPath(); g.ellipse(110, -26, 13, 8, -.2, 0, 7); g.fill(); g.shadowBlur = 0;
  const jaw = o.howl ? 1 : (o.jaw || 0);
  sh(() => { g.moveTo(110, 30); g.lineTo(210, 26 + jaw * 40); g.lineTo(110, 40 + jaw * 30); g.closePath(); }, '#3a0e12', 3);
  g.fillStyle = '#eee8d8'; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(120 + i * 15, 30); g.lineTo(126 + i * 15, 44); g.lineTo(132 + i * 15, 30); g.fill(); }
  g.restore();
  g.restore();
}
function nawalFace(x, y, s, o = {}) {   // tête de face, gros plan
  g.save(); g.translate(x, y); g.scale(s, s);
  for (const k of [-1, 1]) sh(poly([[k * 70, -90], [k * 140, -260], [k * 160, -60]]), BEAST, 6);
  sh(() => { g.moveTo(-170, -40); g.quadraticCurveTo(-180, -170, 0, -180); g.quadraticCurveTo(180, -170, 170, -40); g.quadraticCurveTo(140, 120, 60, 220); g.quadraticCurveTo(0, 250, -60, 220); g.quadraticCurveTo(-140, 120, -170, -40); }, BEAST, 6);
  g.fillStyle = BEAST_L; g.beginPath(); g.ellipse(0, 120, 70, 110, 0, 0, 7); g.fill();
  for (const k of [-1, 1]) { g.fillStyle = '#6dff6a'; g.shadowColor = '#6dff6a'; g.shadowBlur = 50; g.beginPath(); g.ellipse(k * 72, -40, 30, 16, k * .3, 0, 7); g.fill(); g.shadowBlur = 0;
    g.fillStyle = '#0a2a0a'; g.beginPath(); g.ellipse(k * 72, -40, 5, 13, 0, 0, 7); g.fill(); }
  sh(el(0, 190, 34, 22), '#050406', 3);
  const j = o.jaw || 0;
  if (j > .05) { sh(() => { g.moveTo(-70, 230); g.quadraticCurveTo(0, 230 + j * 160, 70, 230); g.closePath(); }, '#3a0e12', 4);
    g.fillStyle = '#eee8d8'; for (let i = -3; i <= 3; i++) { g.beginPath(); g.moveTo(i * 18 - 7, 232); g.lineTo(i * 18, 232 + 26); g.lineTo(i * 18 + 7, 232); g.fill(); } }
  if (o.breath) { g.fillStyle = `rgba(220,230,240,${.25 * o.breath})`; for (const k of [-1, 1]) { g.beginPath(); g.ellipse(k * 30, 250 + o.breath * 40, 30 + o.breath * 30, 18, 0, 0, 7); g.fill(); } }
  g.restore();
}
// ---------- village mexicain
const ADOBE = ['#d98c5f', '#e2b36a', '#c97a62', '#e6c79a'];
function door(x, y, w, h, col, o = {}) {      // (x,y) = bas-gauche
  sh(rr(x, y - h, w, h, 8), col, 6);
  g.fillStyle = 'rgba(0,0,0,.18)'; for (let i = 1; i < 4; i++) g.fillRect(x + w * i / 4 - 2, y - h + 10, 4, h - 20);
  sh(el(x + w - 26, y - h * .48, 9, 9), '#c9a04a', 3);
  const c = o.cross ?? 0;
  if (c > 0) { g.save(); g.globalAlpha = o.crossA ?? 1; g.strokeStyle = '#f8f6f0'; g.lineCap = 'round'; g.lineWidth = w * .09;
    const cx = x + w / 2, cy = y - h * .62, L = h * .32;
    g.beginPath(); g.moveTo(cx, cy - L * .55); g.lineTo(cx, cy - L * .55 + L * 1.1 * cl(c * 2)); g.stroke();
    if (c > .5) { g.beginPath(); g.moveTo(cx - L * .35, cy - L * .2); g.lineTo(cx - L * .35 + L * .7 * cl((c - .5) * 2), cy - L * .2); g.stroke(); }
    if (o.drip) { g.lineWidth = 4; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(cx - 30 + i * 12, cy - L * .1); g.lineTo(cx - 30 + i * 12, cy + o.drip * (60 + i * 17 % 40)); g.stroke(); } }
    g.restore(); }
  if (o.blood) { g.fillStyle = '#9a1418'; g.globalAlpha = o.blood; for (const [dx, dy, r] of [[.3, .5, 30], [.42, .46, 18], [.55, .58, 24], [.38, .66, 12]]) { g.beginPath(); g.arc(x + w * dx, y - h * dy, r, 0, 7); g.fill(); g.fillRect(x + w * dx - 4, y - h * dy, 8, r * 3); } g.globalAlpha = 1; }
  if (o.scratch) { g.strokeStyle = `rgba(30,20,20,${o.scratch})`; g.lineWidth = 5; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(x + w * .3 + i * 18, y - h * .35); g.lineTo(x + w * .36 + i * 18, y - h * .12); g.stroke(); } }
}
function street(night = 0, crosses = [1, 1, 0, 1], o = {}) {   // une rue de maisons en adobe, vue de face
  const dk = night ? .68 : 0;
  sky(night ? '#0d1430' : (o.sunset ? '#f0a060' : '#8cc8ee'), night ? '#26325a' : (o.sunset ? '#f8d8a0' : '#e8f4fa'), 0, 900);
  if (night) { g.fillStyle = '#f4f0dc'; g.beginPath(); g.arc(860, 220, 60, 0, 7); g.fill(); }
  else if (o.sunset) { g.fillStyle = '#ffe2a0'; g.beginPath(); g.arc(820, 420, 90, 0, 7); g.fill(); }
  // drapeaux en papier découpé
  g.strokeStyle = '#3a3a3a'; g.lineWidth = 2; g.beginPath(); g.moveTo(-200, 300); g.quadraticCurveTo(540, 420, 1300, 300); g.stroke();
  for (let i = 0; i < 18; i++) { const px = -160 + i * 80, py = 300 + 120 * (1 - ((px - 550) / 750) ** 2) * .82 + 4; g.fillStyle = mix(['#e84a5f', '#3aa0d8', '#f2c230', '#7ac943', '#b24ad0'][i % 5], '#141a30', dk); g.fillRect(px, py, 46, 56); }
  const houses = [[-260, 520], [260, 580], [840, 520]];
  houses.forEach(([hx, hw], i) => { sh(rr(hx, 600, hw, 900, 0), mix(ADOBE[i % 4], '#1a1e34', dk), 6);
    g.fillStyle = mix('#a86a48', '#141626', dk); g.fillRect(hx, 600, hw, 26);
    for (let j = 0; j < 5; j++) { g.fillStyle = 'rgba(0,0,0,.25)'; g.beginPath(); g.arc(hx + 60 + j * (hw / 5), 640, 10, 0, 7); g.fill(); } });
  const D = [[30, '#2f6fb0'], [430, '#3a7d4f'], [830, '#2f6fb0']];
  D.forEach(([dx, col], i) => door(dx, 1500, 220, 420, mix(col, '#101428', dk), {cross: crosses[i] ?? 1, scratch: (o.scratch || [])[i], blood: (o.blood || [])[i]}));
  for (const wx of [262, 660]) { sh(rr(wx, 860, 170, 190, 6), night ? '#141830' : '#3a4a5a', 5); g.fillStyle = mix('#6a4a32', '#101010', dk); for (let j = 0; j < 4; j++) g.fillRect(wx + 20 + j * 40, 860, 10, 190); }
  g.fillStyle = mix('#c8a27a', '#1a1a26', dk); g.fillRect(-300, 1500, 1700, 600);
  g.strokeStyle = mix('#a8845e', '#121218', dk); g.lineWidth = 4; for (let i = 0; i < 8; i++) { g.beginPath(); g.moveTo(-300, 1540 + i * i * 7); g.lineTo(1400, 1540 + i * i * 7); g.stroke(); }
  if (!night) { cactus(60, 1560, .9); cactus(1000, 1580, .7); }
}
function cactus(x, y, s) { g.save(); g.translate(x, y); g.scale(s, s); sh(rr(-110, -40, 220, 60, 12), '#b0603a', 5);
  sh(rr(-26, -260, 52, 230, 26), '#4f9a52', 5); sh(rr(-80, -200, 40, 100, 20), '#4f9a52', 5); sh(rr(40, -230, 40, 110, 20), '#4f9a52', 5); g.restore(); }
function fire(x, y, s, t, ember = 0) {
  g.save(); g.translate(x, y); g.scale(s, s);
  for (let i = 0; i < 7; i++) sh(el(-120 + i * 40, 10, 30, 18), '#6a6a6e', 4);
  for (const a of [-.5, .5]) { g.save(); g.rotate(a); sh(rr(-110, -14, 220, 28, 10), '#5a3a22', 4); g.restore(); }
  if (ember) { for (let i = 0; i < 14; i++) { g.fillStyle = `rgba(255,${80 + (i * 37) % 80},30,${.6 + .4 * Math.sin(t * 5 + i)})`; g.beginPath(); g.arc(-80 + (i * 53) % 160, -6 + (i * 17) % 14, 8, 0, 7); g.fill(); }
    g.fillStyle = rg(0, -10, 10, 200, [[0, 'rgba(255,110,40,.35)'], [1, 'rgba(255,80,20,0)']]); g.beginPath(); g.arc(0, -10, 200, 0, 7); g.fill(); }
  else { for (const [c, k] of [['#ff7a1a', 1], ['#ffc23a', .65], ['#fff2b0', .3]]) { g.fillStyle = c; g.beginPath(); g.moveTo(-90 * k, 0);
      for (let i = 0; i <= 8; i++) { const xx = -90 * k + 180 * k * i / 8; g.lineTo(xx, -(i % 2 ? 220 : 120) * k * (.85 + .15 * Math.sin(t * 13 + i * 2))); } g.lineTo(90 * k, 0); g.fill(); }
    g.fillStyle = rg(0, -60, 20, 420, [[0, 'rgba(255,150,60,.35)'], [1, 'rgba(255,120,40,0)']]); g.beginPath(); g.arc(0, -60, 420, 0, 7); g.fill(); }
  g.restore();
}
function legsAlone(x, y, s, o = {}) {    // deux jambes humaines debout, sans corps
  g.save(); g.translate(x, y); g.scale(s, s);
  for (const k of [-1, 1]) { line([[k * 32, -300], [k * 34, -30]], 44, o.pants || '#6a4a32'); sh(el(k * 38, -14, 38, 16), '#4a3020', 4); }
  sh(rr(-84, -320, 168, 34, 8), '#3a2a20', 5);
  sh(() => { g.moveTo(-80, -320); g.quadraticCurveTo(0, -360, 80, -320); g.closePath(); }, '#8a1418', 4);
  g.restore();
}
function rainFx(t, a = 1) { g.strokeStyle = `rgba(190,210,240,${.45 * a})`; g.lineWidth = 3; const r = rnd(5);
  for (let i = 0; i < 160; i++) { const x = r() * 1300 - 100, sp = 1800 + r() * 900, y = ((r() * 2400 + t * sp) % 2400) - 300; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 14, y + 60); g.stroke(); } }
function clawMarks(x, y, t, s = 1, a = 1) {   // onomatopée visuelle de griffes
  g.save(); g.translate(x, y); g.scale(s, s); g.strokeStyle = `rgba(255,255,255,${a})`; g.lineWidth = 7; g.lineCap = 'round';
  const k = (t * 3) % 1; for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(-40 + i * 30, -60); g.lineTo(-50 + i * 30, -60 + 120 * cl(k * 1.6)); g.stroke(); } g.restore(); }
