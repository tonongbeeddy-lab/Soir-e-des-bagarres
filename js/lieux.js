// Quartier ouest et front de mer : aéroport, stade de l'Amitié, pas de tir Space B, camp, showroom, base nautique, fonds marins.
const { abs, max, min, sin, cos, sign, hypot, PI, atan2, floor } = Math;
export const SAVANE = [-235, -642, 185, -442], VOIE = [-840, 150, -432, 110], GARES = [['COTONOU-NORD', -280], ['AÉROPORT', -702]];
export const AERO = [-570, -205], STADE = [-570, -20], PAD = [-860, 40], CAMP = [-790, -100], AUTO = [200, 126], MER = [75, 200], HELI = [135, 188], HANGAR = [-395, -262], TOUR = [-484, -206], RECIF = [115, 305];
const ss = (a, b, v) => { v = min(1, max(0, (v - a) / (b - a))); return v * v * (3 - 2 * v); };

// ---- relief : tribunes, dalles, ponton
const A0 = 74, B0 = 51, DL = 23, EX = 2 / .86, hy = i => 1.3 + 8.6 * (i / 15) ** 1.12;
const dansOvale = (x, z, u) => (abs(x) / (A0 + DL * u)) ** EX + (abs(z) / (B0 + DL * u)) ** EX <= 1;
export const ovale = (u, a) => [(A0 + DL * u) * sign(cos(a)) * abs(cos(a)) ** .86, (B0 + DL * u) * sign(sin(a)) * abs(sin(a)) ** .86];
function stadeY(x, z) { if (abs(z) < 6.3 || dansOvale(x, z, 0)) return .04; if (!dansOvale(x, z, 1.1)) return null; let a = 0, b = 1.1; for (let i = 0; i < 8; i++) { const m = (a + b) / 2; dansOvale(x, z, m) ? b = m : a = m; } return hy(min(15, floor(b * 15))); }
export const hautGradin = i => hy(i);
/** Hauteur d'un sol construit, ou null. */
export function lieuY(x, z) {
  if (z < -414 && z > -431) { const b = z + 427.35; for (const [, g] of GARES) { const a = abs(x - g); if (a < 74 && b > -3.05 && b < 6.2) return .92; if (a < 13 && b >= 6.2 && b < 8.1) return max(.04, .92 * (8.1 - b) / 1.9); } }
  if (x < -445) { let a = x - STADE[0], b = z - STADE[1]; if (abs(a) < 101 && abs(b) < 77) return stadeY(a, b); a = x - AERO[0]; b = z - AERO[1]; if (abs(a) < 54 && b > -15 && b < 13) return .05; a = abs(x - PAD[0]); b = abs(z - PAD[1]); if (a < 13 && b < 13) return min(1.24, (13 - a) * .82); return null; }
  if (z > 110 && x > 40) { let a = abs(x - AUTO[0]), b = z - AUTO[1]; if (a < 15 && abs(b) < 9) { for (const q of [0, 9.5]) if (hypot(a - q, b + 1) < 3) return .32; return .14; } if (hypot(x - HELI[0], z - HELI[1]) < 9) return .17; a = x - MER[0]; b = z - MER[1]; if (abs(a) < 5.2 && abs(b) < 3.5 || abs(a) < 1.35 && b > 3 && b < 50 || abs(a) < 4.5 && b >= 49 && b < 54) return .46; }
  if (x < -378 && x > -412 && z < -241 && z > -283) return .05; return null;
}
/** Fond de la mer : pente, puis récif vallonné et tombant. */
export function fondY(x, z) {
  const f = -8.4 - 9 * ss(300, 460, z), w = ss(1, .25, hypot((x - RECIF[0]) / 105, (z - RECIF[1]) / 62)); let b = sin(x * .11 + 1.3) * cos(z * .13) * .9 + sin(x * .031 + z * .023) * 1.3;
  if (w > 0) b += w * (1.6 + 1.9 * sin(x * .17) * sin(z * .19 + 1) + .8 * sin(x * .37 + z * .29)); return f + b;
}

// ---- sols : pistes, routes, parkings
export function sols({ R, P, B, G, L }) {
  const Y = .015, d = (a, b, c, e) => L.flat(a, b, c, e, Y + .014);
  R.flat(-707.5, 142.5, -307.5, 157.5, Y); R.flat(-707.5, -157.5, -692.5, 142.5, Y); R.flat(-447.5, -142.5, -432.5, 142.5, Y); R.flat(-432.5, -7.5, -307.5, 7.5, Y); R.flat(-692.5, -157.5, -307.5, -142.5, Y);
  for (let z = -132; z < 135; z += 7) { d(-700.08, z, -699.92, z + 3); if (abs(z + 1) > 11) d(-440.08, z, -439.92, z + 3); } for (let x = -690; x < -312; x += 7) if (abs(x + 440) > 13) { d(x, -150.08, x + 3, -149.92); d(x, 149.92, x + 3, 150.08); } for (let x = -426; x < -314; x += 7) d(x, -.08, x + 3, .08);
  for (const z of [150, 0, -150]) for (let k = -7; k < 6.8; k += 1.05) { d(-431, z + k, -428.2, z + k + .5); d(-311.8, z + k, -309, z + k + .5); if (z) d(-451.8, z + k, -449, z + k + .5); } for (let k = -6.9; k < 7; k += 1.05) for (const z of [139, 9, -11.8, -141.8]) d(-440 + k, z, -439.5 + k, z + 2.8);
  // stade : esplanade pavée et parking
  P.flat(-692.5, -142.5, -447.5, 142.5, .008); R.flat(-690, 84, -450, 140, Y - .002); for (let x = -686; x < -452; x += 3) if (abs(x + 570) > 9) for (const z of [90, 121]) d(x, z, x + .12, z + 5.2); B.flat(-579, 68, -561, 142.5, Y + .004);
  // aéroport : parking, tarmac, voies, piste
  const [ax, az] = AERO; R.flat(ax - 62, -190.5, ax + 62, -157.5, Y); P.flat(ax - 58, -220, ax + 58, -190.5, .02); for (let x = ax - 54; x < ax + 54; x += 3) d(x, -168.5, x + .12, -163.3); R.flat(-456, -222, -444, -157.5, Y); R.flat(-770, -304, -376, -220, Y); R.flat(-712, -380, -692, -304, Y); R.flat(-452, -380, -432, -304, Y); R.flat(-1010, -412, -330, -380, Y);
  for (let x = -1000; x < -340; x += 24) d(x, -396.35, x + 13, -395.65); for (const x of [-1006, -350]) for (let k = -13; k < 13; k += 3) d(x, -396 + k, x + 14, -394.4 + k); d(-1008, -411, -332, -410.6); d(-1008, -381.4, -452, -381); for (const x of [-960, -920, -420, -385]) for (const k of [-6, 5]) d(x, -396 + k, x + 16, -394.8 + k);
  for (const x of [-660, -600, -540, -480]) { d(x - .15, -296, x + .15, -232); d(x - 3, -236, x + 3, -235.7); } for (const x of [-702, -442]) d(x - .1, -380, x + .1, -304); d(-765, -300.1, -380, -299.9);
  // pas de tir et camp
  R.flat(-846, 34, -707.5, 46, Y); R.flat(-885, 15, -835, 65, Y - .003); R.flat(-815, -106, -707.5, -94, Y); G.flat(-830, -140, -745, -60, .006);
  // gares du TGV et piste de la savane
  R.flat(-307.5, -419.4, -292.5, -307.5, Y); R.flat(-307.5, -419.4, -262, -411.4, Y); R.flat(-712, -419.4, -686, -412, Y); for (let z = -404; z < -312; z += 7) d(-300.08, z, -299.92, z + 3);
  // front de mer
  P.flat(HELI[0] - 14, 162, HELI[0] + 14, 200, .02); P.flat(MER[0] - 9, 158, MER[0] + 9, 196, .02);
}
/** Terrain à pas variable : fin près des rives et du récif, large au loin. */
export function lignes() {
  const l = (a, b, s) => { const r = []; for (let v = a; v < b; v += s) r.push(v); return r; };
  return [[-3600, -2400, -1600, ...l(-1100, -240, 43), ...l(-240, -200, 6), ...l(-200, 20, 22), ...l(20, 210, 7.5), ...l(210, 345, 22), ...l(345, 372, 3), ...l(372, 640, 24), 640, 1100, 2000, 3600], [-3600, -2200, -1500, -1100, ...l(-820, -392, 26), ...l(-392, -334, 3.2), ...l(-334, 46, 38), ...l(46, 86, 5), ...l(86, 206, 20), ...l(206, 262, 3), ...l(262, 372, 6.5), ...l(372, 640, 26), 640, 900, 1500, 3600]];
}

// ---- constructions
export const comptoirs = [], PARC = [], EXPO = [];
export function batir({ mono, vitre, put, tree, lamp, addBox, addPole, poster, sc, rng }) {
  const mur = (cx, cz, r, l) => { for (const [x, z, hx, hz, h, y0] of l) { const b = addBox(cx + x * cos(r) + z * sin(r), cz - x * sin(r) + z * cos(r), hx, hz, r, h); if (y0) b.y0 = y0; } };
  { const [x, z] = AERO; mono('aeroport', x, z, 0, .12, 0, 60, 900); vitre('aeroport_v', x, z, 0, 420); const l = [[54.2, -1, .3, 14.2, 9], [-54.2, -1, .3, 14.2, 9], [0, -11, 44, .3, 4]]; for (const [a, b] of [[-54, -33], [-27, -3], [3, 27], [33, 54]]) l.push([(a + b) / 2, 13, (b - a) / 2, .2, 9]); for (const s of [-1, 1]) l.push([s * 28.5, -15, 25.5, .2, 9]); for (let i = 0; i < 10; i++) l.push([-33.5 + i * 5.2 + (i > 4 ? 16 : 0), -8, 1.9, .6, 1.3]); for (const s of [1, -1]) { for (let j = 0; j < 3; j++) for (const q of [2, 6]) l.push([s * (14 + j * 7), q, 2.3, .35, 1]); for (const c of [10, 28, 46]) for (const q of [-3, 7]) l.push([s * c, q, .3, .3, 9]); } for (let i = 0; i < 12; i++) l.push([-51 + i * 102 / 11, 24.6, .3, .3, 6]); mur(x, z, 0, l); comptoirs.push({ k: 'aero', x, z: z - 5.6, r: 0, nom: 'Vols et jets privés', px: x - 1.1, pz: z - 9.6, qui: 'hotesse' });
    mono('tour', ...TOUR, 0, .12, 0, 20, 900); vitre('tour_v', ...TOUR, 0, 500); mur(...TOUR, 0, [[0, 0, 2.6, 2.6, 33], [6, -1, 4, 3.5, 3.8]]); const H = HANGAR; mono('hangar', H[0], H[1], -PI / 2, .12, 0, 28, 700); mur(H[0], H[1], -PI / 2, [[21, 0, .3, 17, 9], [-21, 0, .3, 17, 9], [0, -17, 21, .3, 12], [-14, -14, 3, .6, 1.3], [15.4, -15.5, 3.4, .5, 2]]); comptoirs.push({ k: 'aero', x: H[0] + 12.4, z: H[1] - 14, r: -PI / 2, nom: 'Jets et hélicos', px: H[0] + 15.3, pz: H[1] - 14, qui: 'pilote' });
    for (let i = 0; i < 9; i++) lamp(-740 + i * 42, -222, PI); for (const q of [-45, -15, 15, 45]) lamp(x + q, -174, 0); for (const q of [-56, 56]) for (const w of [-182, -166]) tree('palmier', x + q, w, 1.1, .3); for (let i = 0; i < 6; i++) put('manguier', -1000 + i * 47 + rng() * 20, -330 + rng() * 24, rng() * 6, null, .9); }
  { const [x, z] = STADE; mono('stade', x, z, 0, .16, 0, 118, 1000); mono('pelouse', x, z, 0, .3, 0, 80, 700); const n = 56; for (let i = 0; i < n; i++) { const p = ovale(1.07, i / n * 2 * PI), q = ovale(1.07, (i + 1) / n * 2 * PI), mx = (p[0] + q[0]) / 2, mz = (p[1] + q[1]) / 2, L = hypot(q[0] - p[0], q[1] - p[1]); if (abs(mx) > 80 && abs(mz) < 8) continue; addBox(x + mx, z + mz, L / 2 + .2, 1.4, atan2(-(q[1] - p[1]) / L, (q[0] - p[0]) / L), 11.4); }
    for (const s of [1, -1]) { for (const t of [1, -1]) { addBox(x + s * 86.5, z + t * 6.1, 13, .35, 0, 11); addPole(x + s * 82, z + t * 66, 1.6, 38); addPole(x + s * 50, z + t * 3.66, .12, 2.4); } addBox(x + s * 12, z - 38.3, 3.2, .3, 0, 2.2); addBox(x + s * 51.4, z, .3, 3.6, 0, 2.2); }
    for (let i = 0; i < 9; i++) { lamp(-680 + i * 27.5, 82, 0); if (i % 2) tree('arbre', -676 + i * 27, 141, .8, .25); } for (const s of [1, -1]) for (let i = 0; i < 4; i++) tree('palmier', -570 + s * 13, 76 + i * 17, 1.1, .3); for (let i = 0; i < 8; i++) for (const q of [-686, -453]) tree('arbre', q, -128 + i * 26, .8, .25); poster(sc, 'STADE DE L’AMITIÉ', 'Bénin - Argentine, en direct', -548, 141.5, 0, '#16633a'); poster(sc, 'AÉROPORT', 'Départs et arrivées', -470, -140, PI, '#1f4f96'); for (const [a, b, r] of [[-548, 141.5, 0], [-470, -140, PI]]) { put('panneau', a, b, r, null, 1, .02); addPole(a - 2, b, .16); addPole(a + 2, b, .16); } }
  { const [x, z] = PAD; mono('pas_tir', x, z, 0, .15, 0, 30, 900); for (const s of [1, -1]) for (const t of [1, -1]) addBox(x + s * 11, z + t * 11, .7, .7, 0, 30); addBox(x - 6.6, z, 1.7, 1.7, 0, 36); addBox(x + 9.5, z - 6, 1.6, 2.3, 0, 2.7); for (let i = 0; i < 4; i++) { const a = i * PI / 2; addBox(x + 3.9 * cos(a), z + 3.9 * sin(a), .5, .5, 0, 3); } poster(sc, 'SPACE B', 'Le Bénin vise les étoiles', -716, 28, PI / 2, '#10264f'); put('panneau', -716, 28, PI / 2, null, 1, .02); for (const q of [-830, -790, -750]) lamp(q, 48, PI); comptoirs.push({ k: 'fusee', x: x + 1.5, z: z + 9.5, r: 0, nom: 'Monter dans la fusée' }); }
  { const [x, z] = CAMP; for (const [a, b, c] of [[-30, 26, '#4a5a3a'], [-27, 26, '#56613c'], [-24, 26, '#4a5a3a'], [-30, -27, '#4a5a3a'], [28, -28, '#56613c'], [31, -28, '#4a5a3a']]) { put('conteneur', x + a, z + b, 0, c); addBox(x + a, z + b, 1.3, 3, 0, 2.7); } for (const [a, b] of [[-18, 24], [20, -26], [24, -22]]) { put('barils', x + a, z + b, 0); addPole(x + a, z + b, .8, 1); } poster(sc, 'CAMP MILITAIRE', 'Accès interdit', -716, -112, PI / 2, '#4a5a2c'); put('panneau', -716, -112, PI / 2, null, 1, .02); for (const q of [-25, 0, 25]) lamp(x + q, z - 34, 0); PARC.push(['char', x, z, PI / 2], ['char', x, z + 14, PI / 2], ['quatre', x + 22, z + 8, PI / 2]); }
  { const [x, z] = AUTO; mono('concession', x, z, 0, .1, 0, 18, 500); vitre('concession_v', x, z, 0, 200); mur(x, z, 0, [[15, 0, .3, 9, 7], [-15, 0, .3, 9, 7], [0, -9, 15, .3, 7], [9.5, 9, 5.5, .2, 6], [-9.5, 9, 5.5, .2, 6], [12, -6.8, 2, .5, 1.3], [13.6, 7.6, .4, .4, 2], [-13.6, 7.6, .4, .4, 2]]); comptoirs.push({ k: 'auto', x: x + 11, z: z - 5, r: 0, nom: 'Prestige Motors', px: x + 12, pz: z - 8, qui: 'vendeur' }); EXPO.push(['scarlatta', x - 9.5, z - 1, .6], ['meteore', x, z - 1, .4], ['buffle', x + 9.5, z - 1, -.4], ['soleil', x - 6, z + 13.2, PI / 2], ['titan', x + 1.5, z + 13.2, PI / 2], ['souveraine', x + 11, z + 13.2, PI / 2]); }
  { const [x, z] = MER; mono('nautique', x, z, 0, .15, .12, 56, 500); mur(x, z, 0, [[0, -1.4, 2.6, .45, 1.7], [-4.6, -3.1, .12, .12, 3], [4.6, -3.1, .12, .12, 3], [-4.6, 3.1, .12, .12, 3], [4.6, 3.1, .12, .12, 3], [-2.85, 2.2, 1.2, .2, 2.5], [-3.6, -2.6, .7, .15, 2.5]]); for (let q = 0; q < 6; q++) addBox(x, z + 12 + q * 7.5, 1.3, 3.75, 0, .5); addBox(x, z + 51.5, 4.5, 2.5, 0, .5); comptoirs.push({ k: 'mer', x: x + 1, z: z - 2.9, r: PI, nom: 'Base nautique', px: x + .4, pz: z + .3, qui: 'plongeur', yaw: PI }); PARC.push(['jetski', x + 3.6, z + 41, PI / 2], ['jetski', x - 3.6, z + 38, -PI / 2], ['jetski', x + 3.6, z + 34, PI / 2]); }
  // savane : acacias, manguiers, buissons et hautes herbes
  { const [x0, z0, x1, z1] = SAVANE; for (let i = 0; i < 74; i++) { const x = x0 + rng() * (x1 - x0), z = z0 + rng() * (z1 - z0), k = rng(); if (k < .5) tree('arbre', x, z, 1.1 + rng() * .8, .35); else if (k < .68) tree('manguier', x, z, .8 + rng() * .5, .4); else put('buisson', x, z, rng() * 6, null, 1.2 + rng()); } for (let i = 0; i < 520; i++) { const a = rng() * 6.28, r = 16 * rng(), c = i % 40, x = x0 + 14 + ((c * 97) % (x1 - x0 - 28)), z = z0 + 14 + ((c * 61) % (z1 - z0 - 28)); put('herbe', x + r * cos(a), z + r * sin(a), a, '#e8c878', 1.2 + rng() * 1.3); } }
  mono('heliport', ...HELI, 0, .1, 0, 10, 300); PARC.push(['heli', HELI[0], HELI[1], PI], ['heli', -420, -290, -PI / 2], ['jet', -540, -262, PI], ['jet', -505, -262, PI], ['ligne', -625, -262, PI]);
}
