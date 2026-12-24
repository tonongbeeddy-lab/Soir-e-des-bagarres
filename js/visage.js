// Visage du joueur : déplace les sommets de la tête pour prendre les proportions relevées sur sa photo (js/avatar.js).
// Seules des proportions sont utilisées : la photo n'est ni gardée ni collée sur le personnage.
import { ANCRES } from './visage-ancres.js';
const hyp = Math.hypot, cl = (v, a, b) => v < a ? a : v > b ? b : v, ss = (a, b, v) => { v = cl((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v); };

/** Pose les points A sur les points B : de face, rotation dans le plan, échelle, translation. La profondeur suit, débarrassée de l'inclinaison de la tête. */
export function cale(A, B, w) {
  let W = 0, ax = 0, ay = 0, bx = 0, by = 0; A.forEach((a, i) => { W += w[i]; ax += w[i] * a[0]; ay += w[i] * a[1]; bx += w[i] * B[i][0]; by += w[i] * B[i][1]; }); ax /= W; ay /= W; bx /= W; by /= W;
  let c = 0, s = 0, n = 0; A.forEach((a, i) => { const u = a[0] - ax, v = a[1] - ay, p = B[i][0] - bx, q = B[i][1] - by; c += w[i] * (u * p + v * q); s += w[i] * (u * q - v * p); n += w[i] * (u * u + v * v); }); c /= n; s /= n; const k = hyp(c, s);
  const Q = A.map(a => { const u = a[0] - ax, v = a[1] - ay; return [c * u - s * v + bx, s * u + c * v + by, a[2] * k]; }), M = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], R = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
  Q.forEach((q, i) => { const l = [1, q[0] - bx, q[1] - by], d = q[2] - B[i][2]; for (let r = 0; r < 3; r++) { for (let t = 0; t < 3; t++) M[r][t] += l[r] * l[t]; R[r][0] += l[r] * d; } }); const P = resous(M, R);
  return Q.map(q => [q[0], q[1], q[2] - P[0][0] - P[1][0] * (q[0] - bx) - P[2][0] * (q[1] - by)]);
}
function resous(M, B) { // élimination de Gauss avec pivot ; B a trois colonnes
  const n = M.length; for (let i = 0; i < n; i++) { let p = i; for (let r = i + 1; r < n; r++) if (Math.abs(M[r][i]) > Math.abs(M[p][i])) p = r; [M[i], M[p]] = [M[p], M[i]];[B[i], B[p]] = [B[p], B[i]]; const d = M[i][i]; for (let r = i + 1; r < n; r++) { const f = M[r][i] / d; if (!f) continue; const a = M[r], b = M[i]; for (let c = i; c < n; c++) a[c] -= f * b[c]; for (let c = 0; c < 3; c++) B[r][c] -= f * B[i][c]; } }
  for (let i = n; i--;) for (let c = 0; c < 3; c++) { let s = B[i][c]; for (let k = i + 1; k < n; k++) s -= M[i][k] * B[k][c]; B[i][c] = s / M[i][i]; } return B;
}
const m = a => { const r = []; for (let i = 0; i < a.length; i += 3) r.push([a[i] / 1e4, a[i + 1] / 1e4, a[i + 2] / 1e4]); return r; };
export const IDX = ANCRES.idx, corps = {};
const base = b => corps[b] ||= (A => A && ({ lm: m(A.lm), p: m(A.p) }))(ANCRES[b]);
/** Haut du front d'un corps : sert à placer la ligne des cheveux. */
export const repere = b => { const B = base(b), i = IDX.indexOf(10); return B && { y: B.p[i][1], z: B.p[i][2] }; };
const memo = new Map();
/** Déformation pour ce corps et ce visage : { oeil: { L, R }, sur(part, x, y, z) → [x, y, z] }, ou null. */
export function deforme(body, vis, yeux) {
  const B = vis && base(body); if (!B) return null; const cle = body + '|' + vis.id; if (memo.has(cle)) return memo.get(cle);
  const w = IDX.map(i => ANCRES.fixes.includes(i) ? 5 : 1), D = cale(m(vis.p), B.lm, w).map((p, i) => p.map((v, c) => v - B.lm[i][c])), K = vis.k ?? 1;
  // un visage n'est jamais tout à fait symétrique, mais l'essentiel de l'écart vient de l'angle de la photo
  const S = D.map((d, i) => { const e = D[ANCRES.miroir[i]], s = .8; return [K * cl(d[0] * (1 - s / 2) - e[0] * s / 2, -.02, .02), K * cl(d[1] * (1 - s / 2) + e[1] * s / 2, -.02, .02), K * cl((d[2] * (1 - s / 2) + e[2] * s / 2) * .4, -.006, .006)]; });
  const front = vis.front || 0, P = [...B.p], V = [...S]; for (const [x, y, z, k] of fixes(B.p, front)) { P.push([x, y, z]); V.push([0, k, 0]); }
  const M = P.map((a, i) => P.map((b, j) => i === j ? .0035 : -hyp(a[0] - b[0], a[1] - b[1], a[2] - b[2]))), W = resous(M, V.map(v => v.slice())), N = P.length;
  const brut = (x, y, z) => { let a = 0, b = 0, c = 0; for (let i = 0; i < N; i++) { const q = P[i], r = -hyp(x - q[0], y - q[1], z - q[2]), w = W[i]; a += r * w[0]; b += r * w[1]; c += r * w[2]; } return [a, b, c]; };
  const menton = Math.min(...B.p.map(p => p[1])), oeil = {}; for (const s of 'LR') { const c = yeux[s], d = brut(c[0], c[1], c[2] + .011); oeil[s] = { c, d: [d[0], d[1], d[2] * .5], r: yeux.r }; }
  const arc = [70, 63, 105, 66, 107, 46, 53, 52, 65, 55].map(i => B.p[IDX.indexOf(i)]).filter(Boolean), axe = x => { let s = 0, y = 0; for (const p of arc) { const w = Math.exp(-(((Math.abs(p[0]) - Math.abs(x)) / .006) ** 2)) + 1e-6; s += w; y += w * p[1]; } return [Math.abs(x), y / s]; };
  const T = i => IDX.indexOf(i), gros = f => Math.abs(f(105)) + Math.abs(f(334)), trait = cl(gros(i => { const j = T(i), k = T(i === 105 ? 52 : 282); return B.lm[j][1] + D[j][1] - B.lm[k][1] - D[k][1]; }) / gros(i => B.lm[T(i)][1] - B.lm[T(i === 105 ? 52 : 282)][1]), .9, 1.5);   // épaisseur des sourcils
  const sur = (part, x, y, z) => {
    const O = oeil[x > 0 ? 'L' : 'R']; if (part === 'yeux') return [x + O.d[0], y + O.d[1], z + O.d[2]]; const fa = ss(menton - .055, menton - .006, y + Math.max(0, .03 - z) * -.35); if (fa <= 0) return [x, y, z];
    if (part === 'sourcils') { const c = Math.sign(x), i = axe(x), d = brut(c * i[0], i[1], z), e = brut(x, y, z); return [x + e[0], i[1] + (y - i[1]) * trait + d[1] + .0045 * (1 - ss(.008, .026, i[0])), z + e[2] + .0008]; } // le trait suit l'arcade sans s'épaissir
    const d = brut(x, y, z), r = [x + d[0] * fa, y + d[1] * fa, z + d[2] * fa]; if (part === 'dents') return r;
    const e = [x - O.c[0], y - O.c[1], z - O.c[2]], r0 = hyp(...e), k = 1 - ss(O.r * 1.12, O.r * 1.75, r0); if (k > 0) { const c = O.c.map((v, i) => v + O.d[i]), q = r.map((v, i) => v - c[i]), l = hyp(...q) || 1; for (let i = 0; i < 3; i++) r[i] += (c[i] + q[i] / l * r0 - r[i]) * k; } return r;
  };
  const o = { oeil, sur }; memo.set(cle, o); if (memo.size > 24) memo.delete(memo.keys().next().value); return o;
}
/** Points qui ne bougent pas (arrière du crâne, nuque) ; le haut du front suit la ligne des cheveux. */
function fixes(P, front) {
  const y = P.map(p => p[1]), z = P.map(p => p[2]), h = Math.max(...y), b = Math.min(...y), a = Math.max(...z), H = h - b, r = []; for (const x of [-.055, 0, .055]) for (const t of [-.15, .25, .65, 1.0]) r.push([x, b + H * t, a - .20, 0]); for (const x of [-.04, 0, .04]) r.push([x, h + .062, a - .10, 0]); for (const x of [-.045, 0, .045]) r.push([x, h + .016, a - .034, front]); return r;
}

/** Points de la photo (pixels) en mesures de visage. Un selfie est pris de près : le nez grossit et les oreilles s'effacent, on en corrige une part. */
export function redresse(P, w, h) { const f = Math.max(w, h) / 2 / Math.tan(35.8 * Math.PI / 180), L = hyp(P[454][0] - P[234][0], P[454][1] - P[234][1]) / .137; return IDX.flatMap(i => { const k = 1 + PERS * P[i][2] / f; return [(P[i][0] - w / 2) * k / L, (h / 2 - P[i][1]) * k / L, -P[i][2] / L].map(v => Math.round(v * 1e4)); }); }
const PERS = .35;
