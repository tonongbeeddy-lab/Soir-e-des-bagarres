// Lois physiques : objets de rue percutés (chute, rebond, frottement, casse), carrosseries cabossées et rayées, traces de pneus et de pas, sable et poussière soulevés.
// Objets : tools/build_rue.py. Tout objet posé avec un Lot (js/monde.js, js/parc.js) et cité dans GENRE peut être renversé, quelle que soit la ville.
import * as T from 'three';
import * as W from './monde.js';
import * as Son from './son.js';
import { GEO, Lot, packMat, POSES, U } from './pack.js';
import { Veh, surRoute } from './ia.js';
const { sin, cos, abs, hypot, min, max, floor, random, exp, sqrt, atan2, PI, sign } = Math, G9 = 9.81, BIT = 8;
let X, G, p, bas = false, matP;
// ------------------------------------------------------------------ ce qui se renverse
// [masse en kg, vitesse qu'il faut à une voiture ordinaire (m/s), rayon du pied (0 : la forme entière), façon : tombe, lampe, casse, plie]
const GENRE = { lampadaire: [170, 8, .16, 'lampe'], ma_lampe: [240, 10, .20, 'lampe'], ma_lampe1: [170, 8, .15, 'lampe'], ec_lampe: [180, 8, .15, 'lampe'], pn_lampe: [120, 7, .15, 'lampe'],
  banc: [60, 4, 0], uc_banc: [80, 5, 0], ub_banc: [80, 5, 0], ub_table: [90, 5, 0], chaises: [22, 1.5, 0], barils: [70, 3, 0], ma_bac: [160, 7, 0], co_barriere: [35, 2, 0], pn_barriere: [35, 2, 0], pn_borne: [90, 7, 0], uf_panonceau: [12, 1.5, 0], pn_caisse: [12, 1.5, 0], pn_arrosoir: [2, 1, 0], pn_tambour: [14, 2, 0],
  etal: [130, 5, 0, 'etal'], etal_pagne: [120, 5, 0, 'etal'], etal_fruits: [130, 5, 0, 'etal'], etal_epices: [120, 5, 0, 'etal'], etal_poisson: [130, 5, 0, 'etal'], ga_parasol: [70, 3, 0, 'etal'], ga_sacs: [180, 5, 0], ga_pousse: [60, 3, 0], buisson: [0, 1, .5, 'plie'], massif: [0, 1, .5, 'plie'],
  ru_cone: [4, .8, 0], ru_caisse: [22, 1.5, 0, 'casse'], ru_carton: [5, .8, 0], ru_poubelle: [18, 1.2, 0], ru_chaise: [3, .8, 0], ru_bidon: [9, 1, 0], ru_kpayo: [60, 2, 0, 'casse'], ru_pneu: [11, 1, 0] };
const genre = n => GENRE[n] || GENRE[n.replace(/\d+$/, '')] || (n === 'arbre' || n === 'manguier' ? [420, 17, .2, 'arbre'] : null);
const grille = new Map(), cle = (i, j) => i * 65536 + j, NUL = new T.Matrix4().makeScale(0, 0, 0); let lu = 0;
const M = new T.Matrix4(), V = new T.Vector3(), V2 = new T.Vector3(), V3 = new T.Vector3(), Q = new T.Quaternion(), Q2 = new T.Quaternion(), E = new T.Euler(), UN = new T.Vector3(1, 1, 1), UP = new T.Vector3(0, 1, 0);
/** Range les objets renversables dans une grille, quelques groupes par image. */
function indexe(k = 6) {
  for (; lu < POSES.length && k > 0; lu++) { const e = POSES[lu], g = genre(e.n); if (!g || !GEO[e.n]) continue; k--; e.lot.m.updateWorldMatrix(true, false); const w = e.lot.m.matrixWorld.elements, l = e.c.l, n = l ? l.length : e.lot.k;
    for (let i = 0; i < n; i++) { const m = l ? l[i].m : new T.Matrix4().fromArray(e.lot.m.instanceMatrix.array, i * 16), a = m.elements, s = hypot(a[0], a[1], a[2]); if (g[3] === 'arbre' && s > .9 || !s) continue;
      const o = { n: e.n, g, e, i, l: l && l[i], m: m.clone(), x: a[12] + w[12], y: a[13] + w[13], z: a[14] + w[14], ox: w[12], oy: w[13], oz: w[14], s, r: atan2(-a[2], a[0]), t: 0 }, c = cle(floor(o.x / BIT), floor(o.z / BIT)); if (!grille.has(c)) grille.set(c, []); grille.get(c).push(o); } } }
const autour = (x, z, r, f) => { for (let i = floor((x - r) / BIT); i <= floor((x + r) / BIT); i++) for (let j = floor((z - r) / BIT); j <= floor((z + r) / BIT); j++) { const l = grille.get(cle(i, j)); if (l) for (const o of l) if (!o.t && f(o)) return; } };
/** Montre ou cache un objet posé, sans toucher aux autres. */
function montre(o, m) {
  const { e, l } = o; if (l) { l.m.copy(m || NUL); if (!m) { l.m.elements[12] = o.m.elements[12]; l.m.elements[14] = o.m.elements[14]; } e.lot.begin(); for (const q of e.c.l) if (!q.pres) e.lot.push(q.m, ...q.t); e.lot.end(); e.relit(); } else { e.lot.m.setMatrixAt(o.i, m || NUL); e.lot.m.instanceMatrix.needsUpdate = true; } }
const teinte = o => { const a = o.l ? o.l.t : o.e.lot.tint.array.slice(o.i * 4, o.i * 4 + 4); return [a[0], a[1], a[2], a[3]]; };
// flaque de lumière et halo d'un lampadaire tombé
function eteint(o, on) {
  if (!o.halo) { o.halo = []; const h = W.World.halo; if (!h) return; for (const m of HALOS()) { m.updateWorldMatrix(true, false); const w = m.matrixWorld.elements, a = m.isPoints ? m.geometry.attributes.position.array : m.instanceMatrix.array, k = m.isPoints ? 3 : 16, d = m.isPoints ? 0 : 12; for (let i = 0; i < a.length; i += k) if (hypot(a[i + d] + w[12] - o.x, a[i + d + 2] + w[14] - o.z) < 3.4) o.halo.push([m, i + d + 1, a[i + d + 1]]); } }
  for (const [m, i, y] of o.halo) { const q = m.isPoints ? m.geometry.attributes.position : m.instanceMatrix; q.array[i] = on ? y : -300; q.needsUpdate = true; } }
const HALOS = () => { const l = [], g = W.World.halo.geometry, k = W.World.glow.material; X.scene.traverse(o => { if (o.isInstancedMesh && o.geometry === g || o.isPoints && o.material === k) l.push(o); }); return l; };
// ------------------------------------------------------------------ corps en mouvement
const FORMES = {}, LOTS = {}, corps = [], casses = []; let sale = false;
/** Points d'appui (les plus en dehors de la forme), centre et taille d'un modèle. */
function forme(n) {
  if (FORMES[n]) return FORMES[n]; const a = GEO[n].attributes.position, b = GEO[n].boundingBox || (GEO[n].computeBoundingBox(), GEO[n].boundingBox), c = b.getCenter(new T.Vector3()), h = b.getSize(new T.Vector3()).multiplyScalar(.5), D = [], S = new Set(); if (h.y > 2) { c.y = b.min.y + h.y * .8; c.x *= .3; c.z *= .3; }
  for (let x = -1; x < 2; x++) for (let y = -1; y < 2; y++) for (let z = -1; z < 2; z++) if (x || y || z) D.push([x / max(h.x, .02), y / max(h.y, .02), z / max(h.z, .02)]);
  for (const d of D) { let k = 0, m = -1e9; for (let i = 0; i < a.count; i++) { const v = a.getX(i) * d[0] + a.getY(i) * d[1] + a.getZ(i) * d[2]; if (v > m + 1e-5) { m = v; k = i; } } S.add(k); }
  const P = [...S].map(i => new T.Vector3().fromBufferAttribute(a, i).sub(c)), L = []; for (const q of P) if (!L.some(o => o.distanceTo(q) < h.length() * .08)) L.push(q); return FORMES[n] = { c, h, P: L, b, r: h.length() }; }
const lotDe = (n, mat) => LOTS[n] ||= new Lot(GEO[n], mat, /^ru_(planche|bouteille|tole)/.test(n) ? 60 : 16, X.scene, true, true);
const MAX = () => bas ? 26 : 70;
/** Lance un objet : matrice de départ, couleur, vitesse et rotation. */
function lance(n, m, t, mat, v, w, kg, o) {
  const F = forme(n), B = { n, F, lot: lotDe(n, mat), t, kg, o, P: new T.Vector3(), Q: new T.Quaternion(), S: new T.Vector3(), V: v.clone(), W: w.clone(), age: 0, calme: 0, dort: false, sol: 0 }; m.decompose(B.P, B.Q, B.S); B.s = B.S.y; B.P.add(V.copy(F.c).multiplyScalar(B.s).applyQuaternion(B.Q));
  const h = F.h, s = B.s * B.s / 3; B.I = [1 / max(1e-3, (h.y * h.y + h.z * h.z) * s), 1 / max(1e-3, (h.x * h.x + h.z * h.z) * s), 1 / max(1e-3, (h.x * h.x + h.y * h.y) * s)]; B.R = F.r * B.s; B.gros = B.R > 1.2; B.pts = F.P.map(q => q.clone().multiplyScalar(B.s));
  if (corps.length >= MAX()) { let k = corps.findIndex(q => !q.o); if (k < 0) k = 0; const q = corps[k]; if (q.o) q.o.B = null; corps.splice(k, 1); } corps.push(B); if (o) o.B = B; sale = true; return B; }
const inerte = (B, v, o) => { Q2.copy(B.Q).invert(); o.copy(v).applyQuaternion(Q2); o.x *= B.I[0]; o.y *= B.I[1]; o.z *= B.I[2]; return o.applyQuaternion(B.Q); };
const rr = new T.Vector3(), vp = new T.Vector3(), n0 = new T.Vector3(), a0 = new T.Vector3(), b0 = new T.Vector3(), j0 = new T.Vector3();
/** Choc au point rr le long de n : la vitesse d'éloignement passe à cible. Rend la force. */
function pousse(B, n, cible) { a0.crossVectors(rr, n); inerte(B, a0, b0); const k = 1 + b0.cross(rr).dot(n); vp.crossVectors(B.W, rr).add(B.V); const j = (cible - vp.dot(n)) / k; B.V.addScaledVector(n, j); B.W.add(inerte(B, a0.multiplyScalar(j), b0)); return j; }
function bouge(B, h) {
  B.V.y -= G9 * h; B.P.addScaledVector(B.V, h); const w = B.W.length(); if (w > 24) B.W.multiplyScalar(24 / w); if (w > 1e-4) { Q.setFromAxisAngle(V.copy(B.W).divideScalar(w), min(w, 24) * h); B.Q.premultiply(Q); B.Q.normalize(); } B.W.multiplyScalar(exp(-.5 * h)); B.V.multiplyScalar(exp(-.08 * h));
  const eau = W.groundH(B.P.x, B.P.z) < W.WATER - .3 && B.P.y < W.WATER; if (eau) { B.V.multiplyScalar(exp(-3 * h)); B.W.multiplyScalar(exp(-3 * h)); if (B.kg < 90 && !/lampe|lampadaire/.test(B.n)) B.V.y += (G9 + (W.WATER - B.P.y) * 14) * h; }
  const y0 = W.floorY(B.P.x, B.P.z, B.P.y + .3); let creux = 0, k = 0; if (B.P.y - B.R > y0 + .3 && !B.gros) return;
  for (const q of B.pts) { rr.copy(q).applyQuaternion(B.Q); const x = B.P.x + rr.x, y = B.P.y + rr.y, z = B.P.z + rr.z, g = B.gros ? W.floorY(x, z, B.P.y + .3) : y0, e = g - y; if (e <= 0) continue; k++; creux = max(creux, e); vp.crossVectors(B.W, rr).add(B.V); const vn = vp.y; if (vn > 0) continue;
    const j = pousse(B, UP, vn < -1.2 ? -vn * B.reb : 0); if (vn < -1.6 && B.kg > 3) B.bruit = max(B.bruit || 0, -vn); vp.crossVectors(B.W, rr).add(B.V); vp.y = 0; const t = vp.length(); if (t > 1e-3) { n0.copy(vp).divideScalar(-t); a0.crossVectors(rr, n0); const f = min(j * .55, t / (1 + inerte(B, a0, b0).cross(rr).dot(n0))); B.V.addScaledVector(n0, f); B.W.add(inerte(B, a0.crossVectors(rr, n0).multiplyScalar(f), b0)); } }
  if (creux > .002) B.P.y += (creux - .002) * .55; B.sol = k; if (k > 1) { B.W.multiplyScalar(exp(-2.2 * h)); }
  if (B.V.lengthSq() + B.W.lengthSq() * B.R * B.R * .4 < (k ? B.age > 7 ? .6 : .045 : 0)) { if ((B.calme += h) > .5 || B.age > 25) { B.dort = true; B.V.set(0, 0, 0); B.W.set(0, 0, 0); } } else B.calme = 0; }
const reveille = B => { B.dort = false; B.calme = 0; };
function murs(B) { V.set(B.P.x, 0, B.P.z); const h = W.collide(V, min(.35, B.F.h.x * B.s + .05), B.P.y); if (!h) return; B.P.x = V.x; B.P.z = V.z; const v = B.V.x * h.x + B.V.z * h.z; if (v < 0) { B.V.x -= v * h.x * 1.35; B.V.z -= v * h.z * 1.35; B.W.y += (random() - .5) * -v; } }
/** Une voiture, le joueur ou un passant pousse ce qui traîne. */
function roule(B, dt) {
  for (const v of G.garage.list) { const vv = hypot(v.vx, v.vz); if (vv < .6 || v.m.fly || v.boat) continue; const dx = B.P.x - v.x, dz = B.P.z - v.z, L = v.m.len[1] + B.R; if (abs(dx) > L || abs(dz) > L || B.P.y - v.y > 1.5 || B.P.y < v.y - .5) continue; const s = sin(v.yaw), c = cos(v.yaw), f = dx * s + dz * c, l = dx * c - dz * s, b = min(B.R, .5); if (abs(l) > v.m.w + b || f < v.m.len[0] - b || f > v.m.len[1] + b) continue;
    const ux = v.vx / vv, uz = v.vz / vv, va = B.V.x * ux + B.V.z * uz, d = vv * (B.kg < 40 ? 1.12 : .95) - va; if (d < .4) continue; reveille(B); const lat = sign(l || random() - .5) * d * .28; B.V.x += ux * d + c * lat; B.V.z += uz * d - s * lat; B.V.y += min(4.5, d * (.12 + random() * .16)); B.W.x += (random() - .5) * d * .9; B.W.y += (random() - .5) * d * .7; B.W.z += (random() - .5) * d * .9; if (d > 2) B.bruit = max(B.bruit || 0, d * .5);
    const k = min(.25, B.kg / (1300 * v.s.m)); v.vx *= 1 - k; v.vz *= 1 - k; if (B.kg > 40) v.pp += (random() - .3) * .5; }
  if (!p.veh && !p.inside && B.kg < 45) { const dx = B.P.x - p.x, dz = B.P.z - p.z, d = hypot(dx, dz), r = .28 + min(.4, B.R * .8); if (d < r && abs(B.P.y - p.y) < 1 && d > 1e-3) { reveille(B); const sp = hypot(p.vx, p.vz), u = max(0, (sp * .9 + .3) - (B.V.x * dx + B.V.z * dz) / d); B.V.x += dx / d * u; B.V.z += dz / d * u; if (sp > 3) { B.V.y += .8 + random(); B.W.x += (random() - .5) * 5; B.W.z += (random() - .5) * 5; } } } }
// ------------------------------------------------------------------ la casse
const alea = (a, b) => a + (b - a) * random();
/** Morceaux projetés : n pièces du modèle k autour du point. */
function eclats(k, n, x, y, z, vx, vz, f, t, kg = 1.2, s0 = .7, s1 = 1.15) { if (bas) n = Math.ceil(n * .5); for (let i = 0; i < n; i++) { const s = alea(s0, s1); M.compose(V.set(x + alea(-.35, .35), y + alea(.05, .5), z + alea(-.35, .35)), Q.setFromEuler(E.set(alea(0, 6), alea(0, 6), alea(0, 6))), V2.set(s, s, s)); const B = lance(k, M, t || [1, 1, 1, 0], matP, V3.set(vx * alea(.5, 1.1) + alea(-1, 1) * f, alea(1, 2 + f * .6), vz * alea(.5, 1.1) + alea(-1, 1) * f), n0.set(alea(-9, 9), alea(-9, 9), alea(-9, 9)).clone(), kg); B.reb = .3; } }
const verre = (x, y, z, n = 10) => { X.puff(x, y, z, { n, col: '#dff1f5', g0: .05, g1: .02, d: .7, a: .95, v: 6, gr: 9 }); };
const feux = [];
/** Renverse l'objet o ; (dx, dz) : direction du coup, f : vitesse du coup. */
export function brise(o, dx, dz, f) {
  if (o.t) return; o.t = G.t; casses.push(o); montre(o); o.boites = []; const [kg, , , k = 'tombe'] = o.g, pres = max(0, 1 - hypot(o.x - p.x, o.z - p.z) / 70), y = o.y; for (const b of W.boites(o.x, o.z, .75)) if (b.h > 0) { o.boites.push([b, b.h]); b.h = -999; }
  const m = o.m.clone(); m.elements[12] += o.ox; m.elements[13] += o.oy; m.elements[14] += o.oz; const t = teinte(o), mat = o.e.lot.m.material, choc = q => { if (pres) Son.jouer.choc(q * pres); };
  if (k === 'plie') { X.puff(o.x, y + .5, o.z, { n: bas ? 3 : 7, col: '#4f7a2c', g0: .10, g1: .05, d: 1.1, a: .95, v: 4, gr: 5 }); m.copy(o.m).multiply(M.makeScale(1.15, .22, 1.15)); montre(o, m); return; }
  if (k === 'casse') { choc(4); if (o.n === 'ru_caisse') { eclats('ru_planche', 8, o.x, y, o.z, dx * f * .8, dz * f * .8, 2.4); X.puff(o.x, y + .4, o.z, { n: 9, col: '#f08a18', g0: .09, g1: .09, d: 1.5, a: 1, v: 6, gr: 9 }); } else { eclats('ru_planche', 7, o.x, y + .3, o.z, dx * f * .7, dz * f * .7, 2.6); eclats('ru_bouteille', 9, o.x, y + .7, o.z, dx * f * .8, dz * f * .8, 2.2, null, .8, .9, 1); verre(o.x, y + .9, o.z, 12); if (pres) Son.jouer.verre(pres * 1.6); if (f > 9) feux.push([o.x, y + .1, o.z, 5]); } return; }
  // ce qui tombe d'un bloc : le coup est donné en bas, le haut part en arrière
  const F = forme(o.n), haut = F.h.y * o.s * 2, B = lance(o.n, m, t, mat, V3.set(dx * f * (k === 'lampe' || k === 'arbre' ? .22 : .85), k === 'lampe' ? .6 : min(4, f * .16), dz * f * (k === 'lampe' || k === 'arbre' ? .22 : .85)), n0.set(0, 0, 0), kg, o); B.reb = k === 'arbre' ? .05 : kg < 30 ? .35 : .16;
  if (k === 'lampe' || k === 'arbre') { const w = k === 'arbre' ? .5 : .35 + f * .028; B.W.set(dz * w, alea(-.2, .2), -dx * w); if (k === 'lampe') { eteint(o); X.puff(o.x, y + .2, o.z, { n: 7, col: '#ffd890', add: true, g0: .06, g1: .02, d: .5, a: 1, v: 7, gr: 9 }); } else X.puff(o.x, y + haut * .6, o.z, { n: 9, col: '#4f7a2c', g0: .12, g1: .06, d: 1.8, a: .95, v: 5, gr: 4 }); }
  else B.W.set(dz * f / max(.4, haut) * alea(.3, .9) + alea(-1, 1), alea(-2, 2), -dx * f / max(.4, haut) * alea(.3, .9) + alea(-1, 1));
  if (k === 'etal') { eclats('ru_planche', 4, o.x, y + .5, o.z, dx * f * .7, dz * f * .7, 2.2); X.puff(o.x, y + 1, o.z, { n: 12, col: random() < .5 ? '#e23a22' : '#f0b01c', g0: .09, g1: .08, d: 1.5, a: 1, v: 6, gr: 9 }); }
  if (kg > 6) choc(min(12, 1.5 + kg * .03 + f * .2)); }
/** Avant qu'un véhicule touche les murs : renverse ce qui cède, garde solide ce qui résiste. */
function heurte(v) {
  if (v.boat || v.m.fly || v.vx * v.vx + v.vz * v.vz < .7) return; const m = v.m, s = sin(v.yaw), c = cos(v.yaw), r = m.w, a = m.len[1] - r, b = m.len[0] + r;
  for (const q of m.moto ? [.35, -.35] : [a, (a + b) / 2, b]) { const x = v.x + s * q, z = v.z + c * q; autour(x, z, r + 1.6, o => {
    if (abs(o.y - v.y) > 1.6) return; let dx = o.x - x, dz = o.z - z, d, R = o.g[2] * o.s; if (!R) { const F = forme(o.n), co = cos(o.r), si = sin(o.r), lx = (-dx * co + dz * si) / o.s, lz = (-dx * si - dz * co) / o.s, ex = lx - max(F.b.min.x, min(F.b.max.x, lx)), ez = lz - max(F.b.min.z, min(F.b.max.z, lz)); d = hypot(ex, ez) * o.s; if (d >= r) return; if (d > 1e-4) { dx = -(ex * co + ez * si) * o.s; dz = -(-ex * si + ez * co) * o.s; } } else { d = hypot(dx, dz); if (d >= r + R) return; }
    const n = hypot(dx, dz) || 1; dx /= n; dz /= n; const vn = v.vx * dx + v.vz * dz, mv = v.s.m, cede = o.g[1] / sqrt(mv); if (vn <= 0 || vn < cede) return; const kg = o.g[0], vv = hypot(v.vx, v.vz); brise(o, (v.vx / vv + dx) / 2, (v.vz / vv + dz) / 2, vn * (kg < 40 ? 1.1 : .9)); if (!kg) return;
    const k = min(.7, kg / (1300 * mv + kg) + (kg > 100 ? .32 : .06) * (cede / vn) ** 2); v.vx -= dx * vn * k; v.vz -= dz * vn * k; const f = vn * min(1, .12 + kg / 160); v.hit = max(v.hit, min(10, f * .55)); if (f > 2) abime(v, x + dx * r, z + dz * r, f * .8, 1); if (kg > 40) { v.pp += min(1, f * .05); v.pr += (random() - .5) * f * .08; } }); } }
/** Bosse la carrosserie au point touché (x, z) ; f : force du coup en m/s. */
export function abime(v, x, z, f, net) {
  if (v.boat || v.m.fly || v.moto || v.m.char || f < 2.2) return; const D = v.deg ||= new Float32Array(8), dx = x - v.x, dz = z - v.z, s = sin(v.yaw), c = cos(v.yaw), u = (dx * c - dz * s) / v.m.w, w = (dx * s + dz * c) / max(v.m.len[1], .1), a = (atan2(u, w) / (PI / 4) + 8) % 8, i = floor(a) % 8, e = a - floor(a), d = min(.85, (f - 1.8) * .06), avant = max(...D); const q = [[i, 1 - e], [(i + 1) % 8, e]]; if (!net) q.push([(i + 7) % 8, .4 * (1 - e)], [(i + 2) % 8, .4 * e]); for (const [k, g] of q) D[k] = min(1, D[k] + d * g);
  if (hypot(v.x - p.x, v.z - p.z) > 60) return; const y = v.y + .6; if (f > 5) X.puff(x, y, z, { n: min(8, f | 0), col: '#ffd890', add: true, g0: .05, g1: .02, d: .4, a: 1, v: 7, gr: 9 }); if (f > 7 && (v.dT || 0) < G.t) { v.dT = G.t + .5; eclats('ru_tole', min(4, 1 + f * .2 | 0), x, y - .3, z, v.vx * .5, v.vz * .5, 2.4, [...v.rgb, 0], 2, .5, 1.1); if (f > 9 || max(...D) > .5 && avant <= .5) { verre(x, y + .3, z, 12); Son.jouer.verre(1.3); } } }
/** Explosion : tout ce qui est léger s'envole. */
export function souffle(x, y, z, R) {
  autour(x, z, R, o => { const dx = o.x - x, dz = o.z - z, d = hypot(dx, dz) || 1; if (d < R && abs(o.y - y) < 5 && o.g[1] < 11) brise(o, dx / d, dz / d, 13 * (1 - d / R) + 3); });
  for (const B of corps) { V.subVectors(B.P, V2.set(x, y - .8, z)); const d = V.length(); if (d < R * 1.3) { reveille(B); const k = (1 - d / R / 1.3) * 16 * min(1, 60 / B.kg); B.V.addScaledVector(V.divideScalar(d || 1), k); B.V.y += k * .4; B.W.set(alea(-6, 6), alea(-6, 6), alea(-6, 6)); } } }
/** Une balle tirée de o dans la direction d, arrêtée à la distance fin, pousse ou casse l'objet léger qu'elle touche. */
export function balle(o, d, fin) {
  const n = min(fin + .8, 55), passe = (x, y, z, r) => { V.set(x - o.x, y - o.y, z - o.z); const t = V.dot(d); return t > 0 && t < n && V.addScaledVector(d, -t).length() < r; };
  for (const B of corps) if (B.kg < 61 && passe(B.P.x, B.P.y, B.P.z, B.R * .6)) { reveille(B); B.V.addScaledVector(d, min(5, 30 / B.kg)); B.V.y += 1; B.W.set(alea(-8, 8), alea(-8, 8), alea(-8, 8)); return; }
  let q = null; for (let t = 1; t < n && !q; t += 3) autour(o.x + d.x * t, o.z + d.z * t, 2.2, c => { if (c.g[0] && c.g[0] < 61) { const F = forme(c.n); if (passe(c.x, c.y + F.h.y * c.s, c.z, min(.55, F.r * c.s * .6))) return q = c; } }); if (q) brise(q, d.x, d.z, 3.5); }
// ------------------------------------------------------------------ sols : sable, terre, herbe, bitume
/** Nature du sol sous le point : 0 bitume ou béton, 1 sable, 2 terre, 3 herbe, -1 eau. */
export function nature(x, z, y) {
  if (W.groundH(x, z) < W.WATER) return -1; if (z < W.AILLEURS) return W.VILLE.nature ? W.VILLE.nature(x, z) : surRoute(x, z) ? 0 : 2; const f = W.floorY(x, z, y); if (z > 164 && f < .04) return 1; if (f < 0) return 2;
  for (const b of W.blocks) if (x > b.x0 && x < b.x1 && z > b.z0 && z < b.z1) { const d = min(x - b.x0, b.x1 - x, z - b.z0, b.z1 - z); return d < 4.3 || f > .2 ? 0 : b.i === 1 && b.j === 0 ? 3 : 2; }
  return f > .04 || surRoute(x, z) ? 0 : z < -322 ? 3 : 2; }
let tr, trA, tk = 0, NT = 0; const TETE = { value: 0 }, NTU = { value: 1 };
/** Rubans de traces : une seule géométrie, chaque morceau garde son dessin (pneu sur bitume, sable, terre, herbe, semelle) ; les plus anciens s'effacent. */
function traces() {
  NT = bas ? 420 : 1300; NTU.value = NT; const g = new T.PlaneGeometry(1, 1, 1, 1).rotateX(-PI / 2).translate(0, 0, .5); trA = new T.InstancedBufferAttribute(new Float32Array(NT * 4), 4); trA.setUsage(T.DynamicDrawUsage); g.setAttribute('tr', trA);
  const m = new T.MeshStandardMaterial({ transparent: true, depthWrite: false, roughness: 1, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }); m.onBeforeCompile = s => { Object.assign(s.uniforms, { tete: TETE, nt: NTU }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 tr; varying vec3 vT; varying float vA; uniform float tete,nt;').replace('#include <begin_vertex>', '#include <begin_vertex>\nfloat ag=mod(tete-tr.y+nt,nt)/nt; vA=tr.w*(1.-smoothstep(.72,.98,ag)); vT=vec3(position.x*2.,tr.z+position.z*length(instanceMatrix[2].xyz),tr.x);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vT; varying float vA;').replace('#include <color_fragment>', `float x=abs(vT.x), v=vT.y, a=0.; vec3 c=vec3(.02); float fl=smoothstep(.10,.02,fwidth(v));
      if(vT.z<.5){ a=smoothstep(1.,.82,x)*(.42+.20*step(.5,fract(x*3.2))); c=vec3(.016); }
      else if(vT.z<3.5){ float w=x*1.45, ch=smoothstep(.25,.45,abs(fract(v*5.5+x*.9)-.5)*2.), g=smoothstep(1.02,.90,w); vec3 f=vT.z<1.5?vec3(.21,.125,.062):vT.z<2.5?vec3(.115,.045,.022):vec3(.06,.048,.02), l=vT.z<1.5?vec3(.62,.47,.31):vT.z<2.5?vec3(.34,.17,.09):vec3(.12,.10,.04); float b=smoothstep(.95,1.08,w)*smoothstep(1.45,1.18,w); a=g*mix(.52,.38+.34*ch,fl)+b*.42; c=mix(f,l,b/(g+b+.001)); }
      else { vec2 q=vec2(vT.x,v); float s=smoothstep(1.,.75,length(vec2(q.x*1.05,(q.y-.60)*2.6)))+smoothstep(1.,.75,length(vec2(q.x*1.35,(q.y-.17)*6.2))); a=min(1.,s)*.55; c=vec3(.19,.115,.06); }
      diffuseColor=vec4(c,a*vA); if(diffuseColor.a<.01) discard;`); };
  tr = new T.InstancedMesh(g, m, NT); tr.frustumCulled = false; tr.receiveShadow = true; tr.renderOrder = 3; tr.instanceMatrix.setUsage(T.DynamicDrawUsage); for (let i = 0; i < NT; i++) tr.setMatrixAt(i, NUL); X.scene.add(tr); }
function morceau(x0, y0, z0, x1, y1, z1, large, sorte, s, a) { const dx = x1 - x0, dz = z1 - z0, dy = y1 - y0, L = hypot(dx, dy, dz) || .01, i = tk++ % NT; M.compose(V.set(x0, y0 + .014, z0), Q.setFromEuler(E.set(-atan2(dy, hypot(dx, dz)), atan2(dx, dz), 0, 'YXZ')), V2.set(large, 1, L)); tr.setMatrixAt(i, M); trA.setXYZW(i, sorte, i, s % 400, a); TETE.value = i; for (const b of [tr.instanceMatrix, trA]) { b.addUpdateRange(i * b.itemSize, b.itemSize); b.needsUpdate = true; } }
const SABLE = ['#ecc78c', '#a67c48', '#dcb67c'], COUL = { 1: '#ecd5a9', 2: '#b0704a', 3: '#8d7a4a' };
/** Roues d'un véhicule : traces continues, sable projeté, poussière. */
function roues(v, dt) {
  const vv = hypot(v.vx, v.vz), m = v.m, D = hypot(v.x - p.x, v.z - p.z); if (D > (bas ? 45 : 85) || vv < .4 || v.y > W.floorY(v.x, v.z, v.y + .4) + .25) { v.rz = null; return; } if ((v.nT = (v.nT || 0) - dt) < 0) { v.nT = .14; v.nat = nature(v.x, v.z, v.y + .4); } const k = v.nat; if (k < 0) { v.rz = null; return; }
  const glisse = v.slip > 2.2, marque = k > 0 || glisse, s = sin(v.yaw), c = cos(v.yaw), L = m.moto ? [[0, m.axles[1], .10]] : m.char ? [[m.w - .25, m.len[0] * .5, .5], [.25 - m.w, m.len[0] * .5, .5]] : [[m.track, m.axles[1], .24], [-m.track, m.axles[1], .24]]; if (k > 0 && !m.moto && !m.char && !bas && abs(v.steer) > .08) L.push([m.trackF ?? m.track, m.axles[0], .22], [-(m.trackF ?? m.track), m.axles[0], .22]);
  if (!marque) v.rz = null; else { const Z = v.rz ||= []; L.forEach(([a, b, l], i) => { const x = v.x + c * a + s * b, z = v.z - s * a + c * b, o = Z[i]; if (!o) { Z[i] = [x, W.floorY(x, z, v.y + .4), z, 0, k]; return; } const d = hypot(x - o[0], z - o[2]); if (d > 4) { Z[i] = null; return; } if (d < (k ? .55 : .35) + vv * .012) return; const y = W.floorY(x, z, v.y + .4); if (abs(y - o[1]) < .5) morceau(o[0], o[1], o[2], x, y, z, l * (k ? 1.45 : 1), k, o[3], k ? .85 : min(1, .35 + v.slip * .08)); o[3] += d; o[0] = x; o[1] = y; o[2] = z; }); Z.length = L.length; }
  if (k < 1) { if (glisse && D < 60 && random() < dt * 20) { const a = random() < .5 ? L[0] : L[1] || L[0]; X.puff(v.x + c * a[0] + s * a[1], v.y + .2, v.z - s * a[0] + c * a[1], { col: '#d9d5ce', g0: .3, g1: 1.7, d: .9, a: .28, v: .8 }); } if (glisse && v === p.veh && random() < dt * 9) Son.jouer.pneu(); return; }
  const patine = v === p.veh && p.gas > .5 && vv < 6 ? 9 : 0; v.pous = min(4, (v.pous || 0) + dt * (min(vv, 26) * (k === 1 ? 2.3 : 1) + patine + (glisse ? 10 : 0)) * (bas ? .4 : 1) * (D > 40 ? .35 : 1));
  while (v.pous > 1) { v.pous--; const a = L[random() * min(2, L.length) | 0], x = v.x + c * a[0] + s * a[1], z = v.z - s * a[0] + c * a[1], q = min(1, vv / 18 + patine * .06), rec = -.28 * vv - patine * .25; if (k === 1 && random() < .5) X.puff(x, v.y + .10, z, { n: 3, col: '#a87e4a', g0: .13, g1: .07, d: .9, a: 1, v: .8 + q * 1.6, gr: 9, dir: [s * rec * 1.1 + v.vx * .2, 1.4 + 3.4 * q * random(), c * rec * 1.1 + v.vz * .2] }); X.puff(x, v.y + .15, z, { col: k === 1 ? SABLE[random() * 3 | 0] : COUL[k], g0: .5, g1: k === 1 ? 1.3 + 1.9 * q : 1.2 + 2.2 * q, d: k === 1 ? 1.1 : 1.6, a: k === 1 ? .8 : k === 2 ? .36 : .16, v: .6, gr: k === 1 ? 3 : -.3, dir: [s * rec * .5, .7 + 1.4 * q, c * rec * .5] }); } }
/** Empreinte de pied sur le sable. */
export function pas(x, z, yaw, cote) { if (!tr || nature(x, z, p.y + .3) !== 1) return; const s = sin(yaw), c = cos(yaw), a = x + c * cote * .1, b = z - s * cote * .1, y = W.floorY(a, b, p.y + .3); morceau(a - s * .14, y, b - c * .14, a + s * .15, y, b + c * .15, .115, 4, 0, 1); }
// ------------------------------------------------------------------ objets posés le long des rues
const COUR = { ru_poubelle: ['#1f6f45', '#2b5d9a', '#5d6167', '#c9a11c'], ru_chaise: ['#e8e6e0', '#2f6fb0', '#b3261e', '#1f7a4a'], ru_bidon: ['#e2b21c', '#e9e6dc', '#2f6fb0'] };
function seme(L, parent) {
  const S = {}, mat = matP; for (const [n, x, y, z, r, s = 1] of L) (S[n + '|' + floor(x / 90) + '|' + floor(z / 90)] ||= []).push([W.mat4(x, y, z, r, s), COUR[n]?.[random() * COUR[n].length | 0]]); const C = new T.Color();
  for (const [k, l] of Object.entries(S)) { const n = k.split('|')[0], o = GEO[n], lot = new Lot(o, mat, l.length, parent, true, false); lot.begin(); for (const [m, c] of l) { C.set(c || '#ffffff'); lot.push(m, C.r, C.g, C.b, 0); } lot.end(); W.secteur(lot, n, l, bas ? 70 : 120, o, parent); } }
/** Trottoirs de Cotonou : poubelles, chaises, étals d'essence, caisses, cônes de chantier. Rien sur la route. */
function garnit() {
  let s = 77; const h = () => { s = Math.imul(s ^ s >>> 15, 0x2c1b3c6d) + 0x9e3779b9 | 0; return ((s ^ s >>> 13) >>> 0) / 4294967296; }, L = [], q = bas ? .45 : 1, libre = (x, z, r) => !W.boites(x, z, r + 1).length && !W.portes.some(e => hypot((e.x ?? e[0]) - x, (e.z ?? e[1]) - z) < 5) && hypot(x - W.ETAL[0], z - W.ETAL[1]) > 6 && hypot(x - W.STAR.x, z - W.STAR.z) > W.STAR.r1 + 3;
  const groupe = (x, z, r) => { const co = cos(r), si = sin(r), P = (n, a, b, t = 0, e = 1, y = 0) => { const X_ = x + co * a + si * b, Z_ = z - si * a + co * b; if (libre(X_, Z_, .5)) L.push([n, X_, max(W.floorY(X_, Z_), 0) + y, Z_, r + t, e]); }, k = h(); // a : le long du trottoir, b : vers la rue
    if (k < .22) { P('ru_kpayo', 0, -.4); P('ru_chaise', 1.3, -.6, PI + .5); P('ru_bidon', -1, -.2, h() * 6); P('ru_bidon', -1.35, -.35, h() * 6); }
    else if (k < .42) { P('ru_caisse', 0, -.4, h() * .3); P('ru_caisse', .8, -.45, h() * .4); P('ru_caisse', -.8, -.4, 1.6); P('ru_carton', 1.7, -.4, h() * 6); }
    else if (k < .6) { P('ru_poubelle', 0, -.6); P('ru_poubelle', .8, -.6, .1); if (h() < .6) P('ru_carton', -.9, -.5, h() * 6); }
    else if (k < .78) { P('ru_chaise', -.9, -.3, .3); P('ru_chaise', 0, -.5); P('ru_chaise', .9, -.3, -.4); P('ru_pneu', 1.9, -.6); }
    else if (k < .9) for (let i = -2; i < 3; i++) P('ru_cone', i * 1.5, .7, h() * 6); else { P('ru_pneu', 0, -.6); P('ru_pneu', 0.02, -.6, 1, .97, .2); P('ru_pneu', .8, -.5, 2); P('ru_bidon', -.8, -.5, 1); } };
  for (const b of W.blocks) { const pal = b.i === 1 && b.j === 0; if (pal) continue; for (let x = b.x0 + 24; x < b.x1 - 22; x += 27 + h() * 16) { if (h() < q) groupe(x, b.z1 - 1.7, 0); if (h() < q) groupe(x + 9, b.z0 + 1.7, PI); } for (let z = b.z0 + 24; z < b.z1 - 22; z += 27 + h() * 16) { if (h() < q) groupe(b.x1 - 1.7, z, PI / 2); if (h() < q) groupe(b.x0 + 1.7, z + 9, -PI / 2); } }
  for (const [n, x, , z, r] of L) { const t = { ru_kpayo: [.75, .35, 1], ru_poubelle: [.3, .3, 1], ru_caisse: [.32, .24, .5] }[n]; if (t) W.addBox(x, z, t[0], t[1], r, t[2]); }
  seme(L, X.world); }
/** Où sont posés les objets n d'une ville en construction : [x, z, cap, y]. */
export const reperes = (place, n) => Object.entries(place).filter(([k]) => k.split('|')[0] === n).flatMap(([, l]) => l.map(([m]) => { const e = m.elements; return [e[12], e[14], atan2(-e[2], e[0]), e[13]]; })).filter(q => q[3] < .5);
/** Les autres villes : on garnit au pied des lampadaires (appelé avant la pose des lots). */
export function pied(put, L) { L.forEach(([x, z, r, y = 0], i) => { const h = k => { const v = sin(i * 12.9898 + k * 78.233) * 43758.5; return v - floor(v); }; if (h(1) > (bas ? .3 : .62)) return; const s = h(2) < .5 ? 1 : -1, co = cos(r), si = sin(r), P = (n, a, t = 0, e = 1) => put(n, x + co * a * s, z - si * a * s, r + t, COUR[n]?.[h(9) * COUR[n].length | 0] || null, e, y), k = h(3); if (k < .3) { P('ru_poubelle', 1.5); P('ru_poubelle', 2.3); } else if (k < .5) { P('ru_caisse', 1.6, .2); P('ru_caisse', 2.4, 1.4); P('ru_carton', 3.2, h(4) * 6); } else if (k < .7) { P('ru_chaise', 1.6, .3); P('ru_chaise', 2.5, -.3); } else if (k < .86) { P('ru_kpayo', 2.2); P('ru_bidon', 3.4, 1); } else for (let a = 1.4; a < 6; a += 1.5) P('ru_cone', a, a); }); }
// ------------------------------------------------------------------ vie
export function installe(c) { X = c; G = c.G; p = G.p; bas = c.qualite === 'bas'; matP = packMat({}); Veh.heurte = heurte; Veh.abime = abime; traces(); for (const n of ['ru_planche', 'ru_tole', 'ru_bouteille']) lotDe(n, matP); garnit(); const f = G.souffle; G.souffle = (...a) => { f?.(...a); souffle(a[0], a[1], a[2], a[3]); }; }
export function vie(dt) {
  if (!X || !dt) return; indexe(); for (const v of G.garage.list) if (!v.boat && !v.m.fly) roues(v, dt); const n = min(4, Math.ceil(dt / .012)), h = dt / n; let bruit = 0;
  for (let i = corps.length - 1; i >= 0; i--) { const B = corps[i]; B.age += dt; const d = hypot(B.P.x - p.x, B.P.z - p.z); if (!B.o && (B.age > 24 || d > 110)) { corps.splice(i, 1); sale = true; continue; } if (d > 160) continue; roule(B, dt); if (B.dort) continue; sale = true; for (let k = 0; k < n && !B.dort; k++) bouge(B, h); murs(B); if (B.bruit) { bruit = max(bruit, B.bruit * min(1, .15 + B.kg / 90) * max(0, 1 - d / 60)); B.bruit = 0; } }
  if (bruit > .5 && (vie.t = (vie.t || 0) - dt) < 0) { vie.t = .09; Son.jouer.choc(min(7, bruit)); } else vie.t = (vie.t || 0) - dt;
  if (sale) { sale = false; for (const k in LOTS) LOTS[k].begin(); for (const B of corps) { V.copy(B.F.c).multiplyScalar(B.s).applyQuaternion(B.Q); M.compose(V2.copy(B.P).sub(V), B.Q, V3.set(B.s, B.s, B.s)); B.lot.push(M, ...B.t); } for (const k in LOTS) LOTS[k].end(); }
  for (let i = feux.length - 1; i >= 0; i--) { const f = feux[i]; if ((f[3] -= dt) < 0) { feux.splice(i, 1); continue; } if (random() < dt * (bas ? 14 : 30)) X.puff(f[0] + alea(-.8, .8), f[1] + .2, f[2] + alea(-.8, .8), random() < .75 ? { col: '#ff8a2a', add: true, g0: .35, g1: .9, d: .5, a: .85, v: .5, dir: [0, 2.2, 0] } : { col: '#2b2826', g0: .4, g1: 1.9, d: 1.5, a: .4, v: .5, dir: [0, 2, 0] }); }
  // loin des yeux, la ville est remise en état
  if ((vie.r = (vie.r || 0) - dt) < 0) { vie.r = 1; for (let i = casses.length - 1; i >= 0; i--) { const o = casses[i]; if (G.t - o.t < 30 || hypot(o.x - p.x, o.z - p.z) < 170 || o.B && hypot(o.B.P.x - p.x, o.B.P.z - p.z) < 170) continue; casses.splice(i, 1); if (o.B) { const k = corps.indexOf(o.B); if (k >= 0) corps.splice(k, 1); o.B = null; sale = true; } o.t = 0; montre(o, o.m); for (const [b, y] of o.boites) b.h = y; if (o.halo) eteint(o, 1); } } }
/** Pour les essais. */
export const etat = () => ({ objets: [...grille.values()].reduce((a, l) => a + l.length, 0), lus: lu, poses: POSES.length, corps: corps.map(B => [B.n, +B.P.x.toFixed(1), +B.P.y.toFixed(2), +B.P.z.toFixed(1), B.dort]), casses: casses.length, traces: tk, autour });
