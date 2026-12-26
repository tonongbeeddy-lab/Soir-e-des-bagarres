// Décor répété des villes lointaines (Savalou, Porto-Novo) : maisons, arbres, murs…
// Les objets proches sont dessinés en détail, un par un ; les autres restent groupés en grands carrés, en version légère.
import * as T from 'three';
import { GEO, Lot, POSES, ombreLegere } from './pack.js';
const { hypot, min, floor } = Math, C = new T.Color(), COTE = 220;
export class Parc {
  constructor(groupe, cote = COTE) { this.g = groupe; this.cote = cote; this.l = []; this.P = {}; this.x = this.z = 1e9; this.k = this.h = 0; }
  /** Objet isolé : m en détail jusqu'à pr mètres, puis lo, puis lo2 au-delà de pr + pas. */
  note(m, x, z, r, d, lo, lo2, pr = 22, pas = 50) { this.l.push({ m, x, z, r, d, hi: m.geometry.index, lo, lo2, pr, pas }); return m; }
  /** Pose tout ce que contient place (clé « modèle|case|case ») ; regle(nom) rend { mat, d, ombre, base, pas }. */
  pose(place, regle, rng) {
    const S = {}, COTE = this.cote; for (const [k, l] of Object.entries(place)) { delete place[k]; const n = k.split('|')[0], o = GEO[n]; if (!o) { console.warn('modèle absent', n); continue; } if (!o.userData.lod) { S[k] = l; continue; } for (const q of l) { const e = q[0].elements; (S[n + '|' + floor(e[12] / COTE) + '|' + floor(e[14] / COTE) + '|'] ||= []).push(q); } }
    for (const [k, l] of Object.entries(S)) {
      const n = k.split('|')[0], o = GEO[n], u = o.userData, { mat, d, ombre = true, base = 7, pas = 22 } = regle(n), lot = new Lot(o, mat, l.length, this.g, ombre, false); lot.begin(); for (const [m, c] of l) { C.set(c || '#ffffff'); lot.push(m, C.r, C.g, C.b, rng()); } lot.end(); lot.m.computeBoundingSphere(); const s = lot.m.boundingSphere, c = { m: lot.m, x: s.center.x, z: s.center.z, r: s.radius, d }; this.l.push(c); POSES.push({ n, lot, c, relit: () => { this.x = 1e9; } }); if (!u.lod) continue;
      lot.m.geometry.setIndex(u.lod); Object.assign(c, { n, lot, lo: u.lod, lo2: u.lod2, prises: 0, l: l.map(([m], i) => ({ m, t: [0, 1, 2, 3].map(j => lot.tint.array[i * 4 + j]), x: m.elements[12], z: m.elements[14], q: false, pres: false })) }); if (u.lod2) ombreLegere(lot.m, u.lod2); (this.P[n] ||= { n: 0, base, pas, mat, ombre, v: [] }).n += l.length;
    }
    for (const n in this.P) { const N = this.P[n]; if (!N.lot) { N.lot = new Lot(GEO[n], N.mat, min(N.n, N.base > 10 ? 18 : 40), this.g, N.ombre, true); const u = GEO[n].userData; ombreLegere(N.lot.m, u.lod2 && u.lod.count > 3600 ? u.lod2 : u.lod); } }
  }
  proches(x, z, k, h) {
    if (hypot(x - this.x, z - this.z) < 2.5 && Math.abs(k - this.k) < .05 && Math.abs(h - this.h) < 4) return; this.x = x; this.z = z; this.k = k; this.h = h; const P = this.P; for (const n in P) P[n].v.length = 0;
    for (const c of this.l) if (c.l) { const N = P[c.n], R = N.base + N.pas * k; if (hypot(c.x - x, c.z - z) - c.r > R + 4) { if (c.prises) { for (const o of c.l) o.q = false; c.sale = 1; } continue; } for (const o of c.l) { const d = hypot(o.x - x, o.z - z) + h; if (o.q = d < (o.pres ? R + 3 : R)) { o.d = d; N.v.push(o); } } c.sale = 1; }
    for (const n in P) { const N = P[n], v = N.v; if (v.length > N.lot.n) v.sort((a, b) => a.d - b.d).splice(N.lot.n).forEach(o => o.q = false); if (!v.length && !N.lot.k) continue; N.lot.begin(); for (const o of v) N.lot.push(o.m, ...o.t); N.lot.end(); }
    for (const c of this.l) if (c.sale) { c.sale = 0; let ch = false; c.prises = 0; for (const o of c.l) { if (o.q !== o.pres) { ch = true; o.pres = o.q; } if (o.q) c.prises++; } if (ch) { c.lot.begin(); for (const o of c.l) if (!o.pres) c.lot.push(o.m, ...o.t); c.lot.end(); } }
  }
  /** x, z dans le repère de la ville ; k : portée de la qualité ; h : hauteur au-dessus du sol. */
  vue(x, z, k, h) {
    this.proches(x, z, k, h); const g = 1 + min(1.6, h / 90);
    for (const c of this.l) { const d = hypot(c.x - x, c.z - z) - c.r; if (!(c.m.visible = d < c.d * k * g && !(c.l && c.prises === c.l.length)) || !c.lo) continue; const e = d + h, i = c.l ? c.lo2 && e > 26 * k + 14 ? c.lo2 : c.lo : e < c.pr * k ? c.hi : c.lo2 && e > (c.pr + c.pas) * k ? c.lo2 : c.lo; if (c.m.geometry.index !== i) c.m.geometry.setIndex(i); }
  }
}
