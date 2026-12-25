// Clôture de l'université d'Abomey-Calavi et bord du boulevard, d'après la vidéo : panneaux de béton blanc, murs à emblème,
// trottoir de sable, bordure à cubes, poteaux, amphithéâtres roses et bâtiment blanc. Modèles : tools/build_cloture.py.
import * as T from 'three';
import { legere } from './pack.js';
import * as W from './monde.js';
const { sin, cos, hypot, PI, atan2, abs, round, max } = Math, H2 = PI / 2, un = l => l[rng() * l.length | 0];
const rng = (s => () => (s = Math.imul(s ^ s >>> 15, 2246822519) + 0x9e3779b9 | 0, ((s ^ s >>> 13) >>> 0) / 4294967296))(9041), A = (a, b) => a + rng() * (b - a);
const M_ = 9, C_ = 4.85, A_ = 6; // longueurs : grand mur, travée courte, travée avec dalle basse
export const ZONES_ = [[-1890, 130, -1560, 134]];
/** Suite de travées qui remplit une longueur : un grand mur, une travée courte, deux travées, et on recommence. */
function suite(l) { let b = null; for (let m = 1; m < 24; m++) { const a = max(0, round((l - m * (M_ + C_)) / A_)), t = m * (M_ + C_) + a * A_, e = abs(t / l - 1) * 9 + abs(a / m - 2) * .16; if (!b || e < b.e) b = { e, m, a, t }; } const o = []; let r = b.a; for (let i = 0; i < b.m; i++) { o.push(['uf_mur', M_], ['uf_c', C_]); const n = round(r / (b.m - i)); for (let k = 0; k < n; k++) o.push(['uf_a', A_]); r -= n; } return [o, l / b.t]; }
const toile = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = legere(new T.CanvasTexture(c)); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };
/** Emblème en relief : torche, palmes, ruban, demi-disque vert à lettres. */
function embleme(n) {
  return toile(n, n, g => {
    const k = n / 512, N = '#37413b', V = '#4c7260', B = '#c9bfae', P = '#a08a74'; g.scale(k, k); g.translate(256, 268); g.lineCap = g.lineJoin = 'round';
    g.fillStyle = B; g.beginPath(); g.arc(0, 0, 214, PI, 2 * PI); g.fill(); g.fillStyle = V; g.beginPath(); g.arc(0, 0, 214, 0, PI); g.fill();
    g.strokeStyle = N; g.lineWidth = 15; g.beginPath(); g.arc(0, 0, 214, 0, 7); g.stroke(); g.lineWidth = 5; g.strokeStyle = P; g.beginPath(); g.arc(0, 0, 192, PI, 2 * PI); g.stroke(); g.strokeStyle = N; g.beginPath(); g.arc(0, 0, 178, PI, 2 * PI); g.stroke();
    for (const s of [1, -1]) for (let i = 0; i < 5; i++) { g.save(); g.scale(s, 1); g.translate(146 - i * 17, -34 - i * 30); g.rotate(-.62 - i * .05); g.fillStyle = i & 1 ? '#5d6358' : N; g.beginPath(); g.ellipse(0, 0, 12, 36, 0, 0, 7); g.fill(); g.restore(); }
    g.fillStyle = P; g.beginPath(); g.moveTo(-20, -178); g.quadraticCurveTo(-26, -222, 0, -262); g.quadraticCurveTo(26, -222, 20, -178); g.fill(); g.strokeStyle = N; g.lineWidth = 5; g.stroke();
    g.strokeStyle = N; g.lineWidth = 13; for (const s of [1, -1]) { g.beginPath(); g.moveTo(0, -30); g.quadraticCurveTo(s * 50, -60, s * 34, -138); g.stroke(); g.lineWidth = 8; g.beginPath(); g.moveTo(0, -52); g.quadraticCurveTo(s * 26, -84, s * 14, -150); g.stroke(); g.lineWidth = 13; } g.strokeStyle = P; g.lineWidth = 9; g.beginPath(); g.moveTo(0, -16); g.lineTo(0, -160); g.stroke();
    g.beginPath(); g.moveTo(-246, -34); g.lineTo(-72, -20); g.lineTo(-58, 18); g.lineTo(58, 18); g.lineTo(72, -20); g.lineTo(246, -34); g.lineTo(238, 10); g.lineTo(92, 24); g.lineTo(76, 58); g.lineTo(-76, 58); g.lineTo(-92, 24); g.lineTo(-238, 10); g.closePath(); g.fillStyle = '#d3cabb'; g.fill(); g.lineWidth = 8; g.strokeStyle = N; g.stroke(); g.fillStyle = N; g.fillRect(-196, -14, 92, 11); g.fillRect(104, -14, 92, 11); g.fillRect(-44, 32, 88, 12);
    g.fillStyle = '#d5dccf'; g.font = '800 34px "Barlow Condensed",sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; const L = 'UNIVERSITÉ D’ABOMEY-CALAVI'; for (let i = 0; i < L.length; i++) { const a = 2.86 - i / (L.length - 1) * 2.58; g.save(); g.translate(cos(a) * 170, sin(a) * 170); g.rotate(a - H2); g.fillText(L[i], 0, 0); g.restore(); }
    g.font = '800 46px "Barlow Condensed",sans-serif'; g.fillText('UAC', 0, 102);
    g.globalCompositeOperation = 'source-atop'; for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(${rng() < .5 ? '205,196,180' : '60,54,44'},${A(.05, .2)})`; g.fillRect(A(-256, 256), A(-268, 244), A(1, 4), A(3, 22)); }
  });
}
/** Peinture jaune passée au rouleau sur une ancienne publicité. */
const jaune = () => toile(1024, 300, g => { let h = 120, y = 60; for (let x = 10; x < 1000; x += 7) { if (rng() < .16) { h = A(104, 138); y = A(48, 72); } if (abs(x - 405) < 10) continue; const f = x > 830 && x < 930 ? 90 : 0; g.fillStyle = `rgb(${214 + A(-6, 6) | 0},${168 + A(-6, 6) | 0},${52 + A(-8, 8) | 0})`; g.fillRect(x, y + A(-3, 3), 9, h + f + A(-4, 5)); } g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 46; i++) { g.fillStyle = `rgba(0,0,0,${A(.4, 1)})`; g.fillRect(A(0, 1024), A(50, 260), A(3, 18), A(2, 7)); } });
/** Décalcomanies posées sur les murs : une matrice par exemplaire, un seul appel. */
function colle(O, tex, w, h, L, d) { if (!L.length) return; const m = new T.InstancedMesh(colle[w + '|' + h] ||= new T.PlaneGeometry(w, h), new T.MeshStandardMaterial({ map: tex, roughness: .85, alphaTest: .4, polygonOffset: true, polygonOffsetFactor: -2 }), L.length); let x = 0, z = 0; L.forEach(([a, y, b, r], i) => { m.setMatrixAt(i, W.mat4(a, y, b, r, 1)); x += a / L.length; z += b / L.length; }); m.computeBoundingSphere(); m.receiveShadow = true; O.grp.add(m); O.chunk(m, x, z, m.boundingSphere.radius, d); }
export function pose(O) {
  const { X, q, grp, mats, put, mono, boite, loc, arbre, enseigne, pied, chunk, PRIS, CAMPUS, PORTAIL } = O, bas = X.qualite === 'bas', { x0, z0, x1, z1 } = CAMPUS, gz = PORTAIL[1];
  const tE = embleme(bas ? 256 : 512), J = [];
  // la façade de chaque mur regarde dehors : on tourne autour du campus dans le bon sens
  const mur = (ax, az, bx, bz, sud) => { const l = hypot(bx - ax, bz - az), tx = (bx - ax) / l, tz = (bz - az) / l, r = atan2(-tz, tx), [L, s] = suite(l), E = []; let u = 0, k = 0; for (const [n, w] of L) { const c = u + w * s / 2, x = ax + tx * c, z = az + tz * c; put(n, x, z, r, null, s); if (n === 'uf_mur') { E.push([...loc([x, z], r, 0, .158 * s), 1.78 * s]); if (sud && k++ % 4 === 1) J.push([...loc([x, z], r, -2.62, .165), r]); } u += w * s; } colle(O, tE, 1.36, 1.36, E.map(([x, z, y]) => [x, y, z, r]), 190); W.addBox((ax + bx) / 2, (az + bz) / 2, l / 2, .17, r, 2.5); };
  mur(x0, z1, x1, z1, 1); mur(x1, z1, x1, gz + 13.6); mur(x1, gz - 13.6, x1, z0); mur(x1, z0, x0, z0); mur(x0, z0, x0, z1); colle(O, jaune(), 3.6, 1.05, J.map(([x, z, r]) => [x, 1.25, z, r]), 170);
  // trottoir de sable et bordure à cubes, avec des passages
  const sa = W.groundMat('sable', 5, .97); sa.color.set('#d9b48c'); const Q = new W.Quads(); Q.flat(x0, z1 - .1, x1 + 12, 138, .0125); O.pose(Q, sa, (x0 + x1) / 2, 133, 192, 620);
  for (let x = x0 + 3, i = 0; x < x1 + 6; x += 6, i++) { if (i % 9 === 5) continue; put('uf_bordure', x, 137.25); W.addBox(x, 137.57, 3, .39, 0, .2); for (let k = 0; k < 5; k++) W.addBox(x - 2.4 + k * 1.2, 137.5, .23, .2, 0, .55); }
  for (const [x, r, s] of [[-1838.6, .1, 1.15], [-1757.4, -.15, 1.3], [-1700.6, .2, 1], [-1631, 3, 1.2]]) { put('uf_debris', x, 137.45, r, null, s); W.addBox(x, 137.45, .95 * s, .5 * s, r, .85); put('uf_panonceau', x - 1.1, 135.9, A(-.2, .2)); }
  // arbres du trottoir, racines à l'air
  for (const [a, b] of [[-1886, -1862], [-1748, -1690], [-1662, -1600]]) for (let x = a; x < b; x += 8.6 / Math.sqrt(q)) { const u = x + A(-.8, .8), z = 131.2 + A(-.5, .4), s = A(.72, .95); arbre(un(['uc_arbre0', 'uc_arbre1']), u, z, s, .3); put('uf_racines', u, z, A(0, 6), null, s * .9); }
  // poteaux et fils
  const PX = []; for (let x = -1896; x < -1536; x += 45) { put('uf_poteau', x, 134.4); W.addPole(x, 134.4, .24, 9); PX.push(x); } { const P = []; for (let i = 0; i < PX.length - 1; i++) for (const d of [-.65, 0, .65]) { const f = t => [PX[i] + d + 45 * t, 8.97 - 1.1 * 4 * t * (1 - t), 134.52]; for (let k = 0; k < 8; k++) P.push(...f(k / 8), ...f((k + 1) / 8)); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.computeBoundingSphere(); const l = new T.LineSegments(g, new T.LineBasicMaterial({ color: '#3b3d40', transparent: true, opacity: .75 })); grp.add(l); chunk(l, -1716, 134, 185, 160); }
  // panneau jaune et tente
  { const [x, z] = [-1822, 133.4]; for (const [r, d] of [[H2 - .4, .2], [H2 - .4 + PI, .2]]) enseigne([['BIENVENUE', .20, .13, '#c4256a'], ['À CALAVI', .36, .16, '#c4256a'], ['Gangster in Benin', .60, .075, '#5a3208'], ['UNIVERSITÉ · BOULEVARD', .86, .055, '#5a3208']], x + d * sin(r), 8.2, z + d * cos(r), r, 4.2, 6.2, '#e8a92a', '#a5701a', .22, 420); pied(x, z, 11.6, .16); mono('uf_tente', -1832, 131.6, .1, 260); for (const a of [1, -1]) for (const b of [1, -1]) W.addPole(-1832 + a * 2.1, 131.6 + b * 2.1, .06, 2.5); }
  // bâtiments derrière la clôture
  for (const [x, nom] of [[-1712, 1], [-1684, 0], [-1652, 0]]) { const z = 107; mono('uf_amphi', x, z, 0, 900); W.addBox(x, z, 8.9, 12.4, 0, 15); PRIS.push([x, z - 5, 11], [x, z + 6, 11]); if (nom) enseigne([['AMPHITHÉÂTRE ALASSANE OUATTARA', .5, .5, '#46615c']], x, 13.45, z + 12.31, 0, 7.4, 1.5, '#dfe6e1', null, .12, 420); }
  { const [x, z] = [-1785, 108]; mono('uf_blanc', x, z, 0, 900); W.addBox(x, z, 16.1, 5.8, 0, 11); for (const s of [1, -1]) W.addBox(x + s * 17, z, 1.1, 2.8, 0, 8); PRIS.push([x, z, 9], [x - 13, z, 8], [x + 13, z, 8]); }
  for (let x = -1896; x < -1560; x += (bas ? 9 : 6)) { const u = x + A(-2, 2), z = A(124.2, 125.8); put('buisson', u, z, A(0, 6), null, A(1.2, 2.1)); if (rng() < .3 && z < 126 && !PRIS.some(p => hypot(p[0] - u, p[1] - 123.5) < p[2] - 1)) arbre(un(['uc_arbre0', 'uc_arbre1', 'manguier']), u, 123.5, A(1.1, 1.5), .3); }
}
