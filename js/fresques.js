// Mur peint du port de Cotonou, le long du boulevard de la Marina : fresques redressées d'après photos (tools : assets/fresques1 et 2), porte du port, conteneurs et grues.
import * as T from 'three';
import { GEO, U, image } from './pack.js';
import PLAN from './fresques_plan.js';
const { hypot, atan2, cos, sin, min, floor, round } = Math;
/** Ligne du mur, d'est en ouest, façade au nord ; PORTE : distance du milieu de l'entrée depuis l'est. */
const LIGNE = [[321, 10], [132, 13.72], [69, 13.72]], H = 4.2, Y0 = .06, AV = .152;
const LONG = LIGNE.slice(1).map((b, i) => hypot(b[0] - LIGNE[i][0], b[1] - LIGNE[i][1])), TOTAL = LONG[0] + LONG[1];
/** Point du mur à la distance s, décalé de d vers la rue : [x, z, cap]. */
const point = (s, d = 0) => { let i = 0; if (s > LONG[0]) { s -= LONG[0]; i = 1; } const [a, b] = [LIGNE[i], LIGNE[i + 1]], u = [(b[0] - a[0]) / LONG[i], (b[1] - a[1]) / LONG[i]], r = -atan2(u[1], u[0]); return [a[0] + u[0] * s + sin(r) * d, a[1] + u[1] * s + cos(r) * d, r]; };
// ordre des fresques ; « PORTE » est l'entrée du port, le vide se remplit d'enduit clair
const ORDRE = ['orn3', 'tassi', 'guerriere', 'orn1', 'visages', 'tambours', 'orn2', 'trompette', 'PORTE', 'disque', 'peuples', 'orn4', 'femme', 'enfant', 'cubiste', 'orn1', 'amazones'], LP = 22;
export const PORTAIL = [0, 0, 0]; let mats = [];
/** Dessin de la carte : une bande de couleurs. */
export const trace = g => { const c = ['#e2572c', '#1f8f86', '#e0a526', '#2a6ab0', '#8a3a8a']; g.lineWidth = 3; for (let s = 0, i = 0; s < TOTAL; s += 9, i++) { const a = point(s), b = point(min(TOTAL, s + 9)); g.strokeStyle = c[i % 5]; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); } };
/** o : outils de marina.js { put, mono, box, boite, pole, panneau, dans, chunks, groupe, qualite, lampe }. */
export async function construit(o) {
  const nom = Object.fromEntries(PLAN.map(p => [p[0], p])), l = ORDRE.filter(n => n === 'PORTE' || nom[n]), pl = l.reduce((s, n) => s + (n === 'PORTE' ? LP : nom[n][1]), 0), jeu = (TOTAL - pl) / l.length, ec = Math.max(.6, jeu); // écart entre deux fresques, avec un pilier
  const Q = {}, quad = (a, s0, s1, u0, u1, v0, v1, y0 = Y0, y1 = Y0 + H) => { // découpé tous les 6 m pour suivre l'angle et garder de bonnes sphères de vue
    const q = Q[a + '|' + floor(s0 / 90)] ||= { p: [], n: [], u: [], i: [], a }; const cut = s0 < LONG[0] && s1 > LONG[0] ? [s0, LONG[0] - .001, LONG[0] + .001, s1] : [s0, s1]; for (let k = 0; k < cut.length; k += 2) { const A = point(cut[k], AV), B = point(cut[k + 1], AV), f = v => u0 + (u1 - u0) * (v - s0) / (s1 - s0), e = q.p.length / 3; q.p.push(A[0], y0, A[1], B[0], y0, B[1], B[0], y1, B[1], A[0], y1, A[1]); for (let j = 0; j < 4; j++) q.n.push(sin(A[2]), 0, cos(A[2])); q.u.push(f(cut[k]), v1, f(cut[k + 1]), v1, f(cut[k + 1]), v0, f(cut[k]), v0); q.i.push(e, e + 1, e + 2, e, e + 2, e + 3); } };
  let s = ec / 2; const mur = (a, b) => { const n = Math.max(1, round((b - a) / 6)); for (let i = 0; i < n; i++) { const c = point((a + b) / 2 - (b - a) / 2 + (i + .5) * (b - a) / n); o.lot('co_mur', c[0], c[1], c[2], (b - a) / n / 6); } }, pile = q => { const c = point(q); o.put('co_pile', c[0], c[1], c[2]); };
  pile(.05); for (const n of l) {
    if (n === 'PORTE') { const c = point(s + LP / 2); PORTAIL.splice(0, 3, ...c); mur(s - ec / 2, s + 1.2); mur(s + LP - 1.2 - 4, s + LP + ec / 2); pile(s - ec / 2); s += LP + ec; continue; }
    const [, w, q] = nom[n]; for (const [a, u0, u1, v0, v1, f0, f1] of q) quad(a, s + f0 * w, s + f1 * w, u0, u1, v0, v1);
    if (n === 'peuples') { const c = point(s + w * .4770), [a, u0, u1, v0, v1] = nom.carre[2][0]; o.put('co_carre', c[0], c[1], c[2]); quad(a, s + w * .4770 - 2.56, s + w * .4770 + 2.56, u0, u1, v0, v1, Y0 + H - .02, 6.72); }
    mur(s - ec / 2, s + w + ec / 2); pile(s - ec / 2); s += w + ec;
  }
  pile(TOTAL - .05); for (let i = 0, a = 0; i < 2; a += LONG[i++]) { const [x0, , r] = point(a + .01), g = PORTAIL, sg = hypot(LIGNE[0][0] - g[0], LIGNE[0][1] - g[1]); const seg = i ? [[a, TOTAL]] : [[0, sg - LP / 2 + 1.2], [sg + LP / 2 - 5.2, LONG[0]]]; void x0; for (const [b, c] of seg) { const m = point((b + c) / 2); o.box(m[0], m[1], (c - b) / 2, .26, r, 4.4); } }
  // porte du port : arche, guérite, grille ouverte
  { const [x, z, r] = PORTAIL, at = (a, b) => o.dans([x, z], r, a, b); o.mono('co_portail', x, z, r, 0, 420); for (const e of [5.4, -5.4]) o.box(...at(e, 0), .6, .6, r, 7); o.box(...at(7.8, -3.2), 1.3, 1.3, r, 3); o.box(...at(-7.9, -.8), 2.9, .15, r, 2.7); const [a, b] = at(0, .40); o.panneau('PORT AUTONOME DE COTONOU', null, a, 6.28, b, r, 11.2, 1.02, '#1d4d7a', '#fff6e2', 260); }
  // terre-plein du port : murs de fond, conteneurs, grues
  const fond = (a, b, c, d) => { const k = Math.max(1, round(hypot(c - a, d - b) / 6)), r = -atan2(d - b, c - a), e = hypot(c - a, d - b) / k / 6; for (let i = 0; i < k; i++) { const t = (i + .5) / k; o.lot('co_mur', a + (c - a) * t, b + (d - b) * t, r, e); } o.box((a + c) / 2, (b + d) / 2, hypot(c - a, d - b) / 2, .2, r, 4.4); }; fond(69, 136, 69, 14); fond(321, 11, 321, 136); fond(321, 136, 69, 136);
  const T_ = ['#a8391f', '#1f4f8a', '#2f7a4a', '#c98a1e', '#7a7f85', '#8a2230', '#2b6f86', '#d8d3c6']; let g = 3; const al = () => (g = (g * 16807) % 2147483647) / 2147483647;
  for (const [x0, x1, z0, z1] of [[82, 140, 30, 60], [82, 132, 80, 122], [170, 238, 30, 58], [168, 232, 84, 124], [262, 312, 28, 62], [262, 308, 86, 124]]) for (let z = z0; z < z1; z += 6.3) for (let x = x0; x < x1; x += 2.75) { const u = (x - x0) / 2.75 | 0; if (u % 9 > 6 || al() < .12) continue; const n = z === z0 ? 2 + (al() * 2.4 | 0) : 1 + (al() * 3 | 0); for (let k = 0; k < n; k++) if (o.qualite !== 'bas' || k === n - 1 || z < z0 + 7) o.put('co_boite', x, z, 0, T_[al() * 8 | 0], 1, k * 2.46); o.box(x, z, 1.2, 3, 0, n * 2.46); }
  if (GEO.co_grue) for (const [x, z, r] of [[152, 68, 2.5], [250, 74, -2.2]]) { o.mono('co_grue', x, z, r, 0, 1500); o.box(x, z, 5.8, 6, r, 6); }
  // les deux images de fresques
  const im = await Promise.all(['fresques1', 'fresques2'].map(image)); mats = im.map(i => { let c = i; if (o.qualite === 'bas') { c = document.createElement('canvas'); c.width = c.height = 1024; c.getContext('2d').drawImage(i, 0, 0, 1024, 1024); } const t = new T.Texture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = o.qualite === 'bas' ? 4 : 8; t.needsUpdate = true; return new T.MeshStandardMaterial({ map: t, roughness: .82, emissiveMap: t, emissive: '#ffffff', emissiveIntensity: 0, envMapIntensity: .6 }); });
  for (const q of Object.values(Q)) { const b = new T.BufferGeometry(); b.setAttribute('position', new T.Float32BufferAttribute(q.p, 3)); b.setAttribute('normal', new T.Float32BufferAttribute(q.n, 3)); b.setAttribute('uv', new T.Float32BufferAttribute(q.u, 2)); b.setIndex(q.i); b.computeBoundingSphere(); const m = new T.Mesh(b, mats[q.a]), c = b.boundingSphere; m.receiveShadow = true; o.groupe.add(m); o.chunks.push({ m, x: c.center.x, z: c.center.z, r: c.radius, d: 620 }); }
}
/** Le soir, les lampadaires éclairent la peinture. */
export const vie = () => { const n = U.uNight.value * .22 + .11; for (const m of mats) m.emissiveIntensity = n; };
