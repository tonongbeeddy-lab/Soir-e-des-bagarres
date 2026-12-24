// Tracé de l'échangeur de Godomey et des rues de l'université : courbes, hauteurs du viaduc, réseau pour la circulation.
// Calcul pur, sans affichage. Nord = -z, ouest = -x. Chaque voie est une suite de points tous les 2,5 m : {x, z, tx, tz, s, y, w}.
const { sin, cos, hypot, min, max, PI, floor, abs, atan2 } = Math, cl = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, ss = (a, b, v) => { v = cl((v - a) / (b - a)); return v * v * (3 - 2 * v); }, PAS = 2.5;
export const HAUT = 6.6, NOEUD = [-1230, 60], PORTAIL = [-1545, 20], RONDP = [-1625, 20], CAMPUS = { x0: -1905, z0: -195, x1: -1545, z1: 128 };
/** Courbe adoucie passant par les points, puis pas régulier. */
function courbe(P, w, y = () => 0, droite) {
  const q = []; if (droite) q.push(...P); else for (let i = 0; i < P.length - 1; i++) { const a = P[max(i - 1, 0)], b = P[i], c = P[i + 1], d = P[min(i + 2, P.length - 1)]; for (let k = 0; k < 24; k++) { const t = k / 24, f = j => b[j] + .5 * t * (c[j] - a[j] + t * (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j] + t * (3 * (b[j] - c[j]) + d[j] - a[j]))); q.push([f(0), f(1)]); } } if (!droite) q.push(P[P.length - 1]);
  const L = [0]; for (let i = 1; i < q.length; i++) L.push(L[i - 1] + hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1])); const T = L[L.length - 1], n = max(1, Math.round(T / PAS)), o = []; let j = 0;
  for (let i = 0; i <= n; i++) { const s = T * i / n; while (j < L.length - 2 && L[j + 1] < s) j++; const t = (s - L[j]) / (L[j + 1] - L[j] || 1); o.push({ x: q[j][0] + (q[j + 1][0] - q[j][0]) * t, z: q[j][1] + (q[j + 1][1] - q[j][1]) * t, s }); }
  o.forEach((p, i) => { const a = o[max(i - 1, 0)], b = o[min(i + 1, n)], l = hypot(b.x - a.x, b.z - a.z); p.tx = (b.x - a.x) / l; p.tz = (b.z - a.z) / l; p.w = typeof w === 'function' ? w(p) : w; p.y = 0; }); o.T = T; o.forEach(p => { p.y = y(p, T); }); return o;
}
// viaduc : deux sens, il monte vers l'ouest, enjambe la rue du village et redescend vers Calavi
export const V = courbe([[-905, 150], [-955, 147], [-1005, 135], [-1055, 107], [-1105, 68], [-1160, 31], [-1220, 7], [-1285, -2], [-1350, 2], [-1415, 14], [-1480, 24]], p => 7.5 + 1.5 * ss(0, 60, p.s), (p, T) => HAUT * ss(108, 262, p.s) * ss(T - 50, T - 196, p.s));
// voie du sol, en diagonale entre la route de Ouidah et Calavi
export const D = courbe([[-1010, 150], [-1070, 141], [-1150, 116], [-1235, 86], [-1320, 57], [-1390, 37], [-1440, 27], [-1480, 24]], 7.5);
// bretelle : elle quitte le viaduc et rejoint la voie du sol par une boucle
const iB = V.findIndex(p => p.x < -1178), R0 = 25;
export const B = (() => {
  const P = [], pt = (i, o) => { const p = V[i]; return [p.x - p.tz * o * -1, p.z + p.tx * o * -1]; }; // o : à droite en allant vers l'est
  P.push(pt(iB + 6, 5), pt(iB, 6.2), pt(iB - 7, 8.6)); const v = V[iB - 13], dx = -v.tx, dz = -v.tz, a = pt(iB - 13, 13), cx = a[0] - dz * R0, cz = a[1] + dx * R0, a0 = atan2(a[1] - cz, a[0] - cx); for (let k = 0; k <= 11; k++) { const t = a0 + 2.93 * k / 11; P.push([cx + R0 * cos(t), cz + R0 * sin(t)]); }
  const l = P[P.length - 1], m = P[P.length - 2], e = hypot(l[0] - m[0], l[1] - m[1]); B0 = [cx, cz]; const d = [(l[0] - m[0]) / e, (l[1] - m[1]) / e]; P.push([l[0] + d[0] * 24, l[1] + d[1] * 24 + 1.5], [l[0] + d[0] * 48, l[1] + d[1] * 48 + 5]); const c = courbe(P, p => 4.3); let s1 = null; for (const p of c) { const h = sur(V, p.x, p.z, 2.2); if (h != null && s1 === null || h != null && p.s < 60) { p.y = h; s1 = p.s; } else p.y = HAUT * ss(c.T - 34, s1 - 6, p.s); } return c;
})();
var B0; export const boucle = () => B0;
export const M = [[-707.5, 7.5], [-915, 7.5], [-965, 12], [-1900, 12]];
/** Hauteur d'un tablier au point (x, z), ou null à côté. */
function sur(R, x, z, marge = 0) { let b, d = 1e9; for (const p of R) { const e = (p.x - x) ** 2 + (p.z - z) ** 2; if (e < d) { d = e; b = p; } } if (d > 200) return null; const l = (x - b.x) * b.tx + (z - b.z) * b.tz, u = (x - b.x) * -b.tz + (z - b.z) * b.tx; if (abs(u) > b.w + .35 + marge || abs(l) > 4) return null; const i = R.indexOf(b), n = R[cl(i + (l > 0 ? 1 : -1), 0, R.length - 1)]; return b.y + (n.y - b.y) * cl(abs(l) / PAS); }
const C = 12, H = new Map(), cle = (x, z) => floor(x / C) * 4096 + floor(z / C); for (const R of [V, B]) for (const p of R) if (p.y > .02) for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) { const k = cle(p.x + i * C, p.z + j * C); if (!H.has(k)) H.set(k, new Set()); H.get(k).add(R); }
/** Tablier sous les pieds : seulement si l'on est déjà à sa hauteur. y absent : on reste au sol. */
export function tablier(x, z, y) { if (y == null) return 0; const l = H.get(cle(x, z)); if (!l) return 0; let m = 0; for (const R of l) { const h = sur(R, x, z); if (h != null && y > h - 1 && h > m) m = h; } return m; }
export const couvre = (R, x, z, y) => { const h = sur(R, x, z, -.2); return h != null && abs(h - y) < 1.2; };

// ------------------------------------------------------------------ rues de l'université et du village
const rue = (P, w, n, droite = 1) => Object.assign(courbe(P, w, undefined, droite), { n });
export const RUES = {
  calavi: rue([[-1480, 24], [-1512, 21], [-1528, 20]], 7.5, 'bitume', 0), entree: rue([[-1520, 20], [-1536, 10.2], [-1558, 10.2], [-1576, 20]], 3.1, 'pave', 0), sortie: rue([[-1520, 20], [-1536, 29.8], [-1558, 29.8], [-1576, 20]], 3.1, 'pave', 0),
  avenue1: rue([[-1570, 20], [-1609, 20]], 6, 'pave'), avenue2: rue([[-1641, 20], [-1892, 20]], 6, 'pave'), nord: rue([[-1740, 14], [-1740, -178]], 5, 'pave'), sud: rue([[-1740, 26], [-1740, 114]], 5, 'pave'),
  village: rue([[-1290, 74], [-1292, 40], [-1294, -40], [-1286, -110], [-1290, -185]], 4, 'terre', 0), piste1: rue([[-1292, -60], [-1240, -72], [-1180, -58], [-1120, -20], [-1080, 20]], 3, 'terre', 0), piste2: rue([[-1288, -120], [-1350, -112], [-1420, -96], [-1452, -40], [-1456, 14]], 3, 'terre', 0),
  jardin: rue([[-1734, -122], [-1690, -118], [-1650, -128], [-1615, -112]], 3.4, 'terre', 0), jardin2: rue([[-1690, -118], [-1680, -150], [-1640, -172], [-1612, -150], [-1615, -112]], 2.4, 'terre', 0),
};
/** Distance au bord de la voie la plus proche (négative dessus). */
const TOUT = [V, D, B, ...Object.values(RUES)], G = new Map(); for (const R of TOUT) R.forEach((p, i) => { if (i % 2) return; const k = cle(p.x, p.z); if (!G.has(k)) G.set(k, []); G.get(k).push(p); });
export function ecart(x, z) { let m = z > 60 && x > -1900 ? max(0, abs(z - 150) - 12) : 99; if (z > 138 && z < 162) return -1; for (let i = -2; i < 3; i++) for (let j = -2; j < 3; j++) for (const p of G.get(cle(x + i * C, z + j * C)) || []) m = min(m, hypot(p.x - x, p.z - z) - p.w); return min(m, abs(hypot(x - RONDP[0], z - RONDP[1]) - 13) - 5); }

// ------------------------------------------------------------------ réseau pour les voitures
// of : écart à l'axe [voiture, zem] ; lat : écart forcé au passage du noeud ; seul : bretelle à sens unique ; vers : suites possibles [noeud, noeud d'où il faut venir]
let nb = 0; const nd = (x, z, o = {}) => ({ ext: 1, i: 'o' + nb++, j: 0, x, z, y: 0, libre: 1, ra: 2.5, vers: [], ...o }), lie = (a, b, sens) => { a.vers.push([b]); if (!sens) b.vers.push([a]); };
export const E1 = nd(-905, 150, { ra: 16 }), FO = nd(-962, 148.6, { ra: 13, of: [4, 7] }), E2 = nd(-1032, 150, { ra: 13, of: [4.2, 7.6] }), FIN = nd(-1480, 24, { ra: 10 });
export const NOEUDS = [E1, FO, E2, FIN];
const chaine = (R, a, b, pas, o, i0 = 1, i1 = 1) => { const n = max(1, Math.round((R.T - 0) / pas)), l = [a]; for (let k = i0; k <= n - i1; k++) { const p = R[Math.round((R.length - 1) * k / n)], q = nd(p.x, p.z, { ...o, y: p.y }); NOEUDS.push(q); lie(l[l.length - 1], q); l.push(q); } if (b) { lie(l[l.length - 1], b); l.push(b); } return l; };
lie(E1, FO); lie(FO, E2); const LV = chaine(V, FO, FIN, 30, { of: [3.2, 6.4] }, 4, 1), LD = chaine(D, E2, FIN, 34, { of: [3, 5.6] }, 2, 1);
{ let a = E2; for (const x of [-1200, -1390, -1580, -1760, -1885]) { const q = nd(x, 150, { ra: 6, of: [4.2, 9] }); if (a === E2) { // priorité à la route de Ouidah : [qui cède, d'où vient l'autre, où il va]
    FO.cede = [LV[1], E1, E2]; E2.cede = [LD[1], FO, q]; } NOEUDS.push(q); lie(a, q); a = q; } }
{ // la bretelle : on la prend en venant de Calavi, elle rejoint la voie du sol vers l'ouest
  const s = V[iB + 6].s, i = LV.findIndex((n, k) => k > 0 && hypot(n.x - V[iB + 6].x, n.z - V[iB + 6].z) < 34 && LV[k + 1] && V.findIndex(p => p.x === n.x) > iB + 6), dep = LV[i], l = [dep]; const n = Math.round(B.T / 13); for (let k = 1; k < n; k++) { const p = B[Math.round((B.length - 1) * k / n)], q = nd(p.x, p.z, { seul: 1, y: p.y, ra: 1.2 }); NOEUDS.push(q); if (k === 1) dep.vers.push([q, LV[i + 1]]); else lie(l[l.length - 1], q, 1); l.push(q); }
  const f = l[l.length - 1], k = LD.findIndex((n, j) => j > 0 && n.x < f.x - 14); lie(f, LD[k], 1);
}
{ // campus
  const a = nd(-1514, 20.6, { ra: 5 }), b = nd(-1534, 20, { lat: 9.8 }), c = nd(-1560, 20, { lat: 9.8 }), r = nd(...RONDP, { rond: 1, ra: 19, rd: [12, 14.6], da: .22 }), x = nd(-1740, 20, { ra: 11 }), o = nd(-1888, 20, { ra: 3 }), n = nd(-1740, -172, { ra: 3 }), s = nd(-1740, 72, { ra: 3 }), v = nd(-1291, 60, { ra: 8, of: [2, 2.6] }), w = nd(-1293, -10, { of: [2, 2.6] }), y = nd(-1286, -110, { of: [2, 2.6] }), z = nd(-1290, -180, { ra: 3, of: [2, 2.6] });
  NOEUDS.push(a, b, c, r, x, o, n, s, v, w, y, z); lie(FIN, a); lie(a, b); lie(b, c); lie(c, r); lie(r, x); lie(x, o); lie(x, n); lie(x, s); lie(v, w); lie(w, y); lie(y, z); const k = LD.reduce((p, q) => hypot(q.x + 1290, q.z - 67) < hypot(p.x + 1290, p.z - 67) ? q : p); k.ra = 9; lie(k, v);
}
