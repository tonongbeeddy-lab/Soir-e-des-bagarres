// La vie dans la rue : braqueurs qui tirent sur les passants, règlements de comptes, voleurs de sac, patrouilles, et la police qui arrive derrière.
import * as T from 'three';
import * as W from './monde.js';
import * as Poursuite from './poursuite.js';
import * as Course from './course.js';
import * as Prison from './prison.js';
const { sin, cos, hypot, atan2, PI, min, max, random, round } = Math, V = new T.Vector3(), U = new T.Vector3(), pick = a => a[random() * a.length | 0];
let X, G, p, S = null, attente = 26, tour = 0, patT = 8, dernier = '', bruitT = 0; const bandits = [], patrouille = [];
export const installe = c => { X = c; G = c.G; p = G.p; G.duel = ordre; G.renfort = renfort; };
export const etat = () => S && { k: S.k, phase: S.ph, t: S.t, bandits: S.l.map(h => [h.on, h.down, round(h.hp)].join()), police: S.cops.map(h => [h.on, h.down, round(h.hp)].join()), touches: S.touches, voiture: !!S.auto, tirs: S.tirs }, lance = k => { attente = 0; tour = k; };
export const patrouilleurs = patrouille;

// ------------------------------------------------------------------ les braqueurs
let gFoulard; const tissus = {};
/** Foulard noué sur le nez : une bande plissée qui suit la joue, avec la pointe devant. */
function foulard(h, col) {
  if (!gFoulard) { const n = 22, m = 7, P = [], I = []; for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) { const u = i / n * 2 - 1, v = j / m, a = u * 2.05, k = 1 - Math.abs(u), nez = Math.exp(-((u * 7) ** 2)), pli = .0016 * sin(v * 17 + u * 9) * v, bas = .072 + .062 * k ** 1.5, r = 1 - .19 * v * k + .06 * v * v * k; P.push(sin(a) * (.083 + pli) * (1 - .08 * v), -.024 - .010 * (1 - k) - v * bas, cos(a) * (.118 + pli) * r + nez * .020 * (1 - v * .7)); } for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i, b = a + n + 1; I.push(a, b, a + 1, b, b + 1, a + 1); } gFoulard = new T.BufferGeometry(); gFoulard.setAttribute('position', new T.Float32BufferAttribute(P, 3)); gFoulard.setIndex(I); gFoulard.computeVertexNormals(); }
  const R = h.rig, J = n => new T.Vector3().setFromMatrixPosition(R.inv[h.idx[n]].clone().invert()), e = J('eyeL').add(J('eyeR')).multiplyScalar(.5), m = new T.Mesh(gFoulard, tissus[col] ||= new T.MeshStandardMaterial({ color: col, roughness: .95, side: T.DoubleSide }));
  m.matrixAutoUpdate = false; m.matrix.copy(R.inv[h.idx.head]).multiply(new T.Matrix4().makeTranslation(0, e.y, e.z - .078)); R.bones.head.add(m); h.foulard = m;
}
/** Fabrique un bandit d'avance, pendant que les passants arrivent, pour ne pas bloquer l'image en pleine partie. */
export function prepare() { if (bandits.length >= 4) return; const i = bandits.length, h = G.crowd.wrap(new X.Human({ ...X.randomLook('gang'), hat: ['casquette', 'durag', 'casquette', 'durag'][i], hatColor: ['#141416', '#1a1c22', '#23262e', '#5e1212'][i], top: ['#23262e', '#4a4038', '#6b1414', '#2f3b33'][i], barbe: '' }, { lod: 1, size: 512 }), 'gang'); foulard(h, ['#741818', '#17181c', '#1d2b49', '#17181c'][i]); X.hide(h); bandits.push(h); }
export function renforts() { if (G.humans.filter(h => h.kind === 'police').length < 7) G.crowd.wrap(new X.Human(X.randomLook('police'), { lod: 1, size: 512 }), 'police'); }

// ------------------------------------------------------------------ quand et où
const serre = () => X.qualite === 'bas' || G.crowd.max < 20, dist = (a, b) => hypot(a.x - b.x, a.z - b.z), debout = h => h.on && !h.down;
const libre = () => G.mode === 'jeu' && !p.inside && !p.ko && !p.espace && !p.para && !p.train && !p.swim && !p.act && p.y < 6 && !G.cine && !G.dial && !G.fading && !p.alert && !Poursuite.actif() && !Course.K.on && !Prison.P_.on && (!G.mis || !!G.s?.go) && (!p.veh || Math.abs(p.veh.v) < 13);
const civils = (x, z, r) => G.crowd.l.filter(h => h.kind === 'civ' && debout(h) && !h.lock && !h.inside && hypot(h.x - x, h.z - z) < r);
/** Une place libre autour d'un point, hors de l'image ou assez loin pour qu'on ne voie personne surgir. */
function place(x, z, r0, r1) { const y0 = W.floorY(x, z); for (let i = 0; i < 40; i++) { const a = random() * 6.28, r = r0 + (r1 - r0) * i / 40, q = V.set(x + sin(a) * r, 0, z + cos(a) * r), d = hypot(q.x - p.x, q.z - p.z); if (d < 13 || G.inView(q.x, q.z) && d < 48 || W.isWater(q.x, q.z) || W.collide(q, .5, .2) || Math.abs(W.floorY(q.x, q.z) - y0) > .7) continue; return [q.x, q.z]; } return null; }
const pose = (h, q, o) => { G.crowd.place(h, q[0], q[1]); Object.assign(h, { duel: 1, lock: 0, fige: 0, chasse: 0, par: null, cible: null, cT: 0, vuT: 0, vu: 0, st: 'marche', tm: 0, cd: .6 + random() * .8, look: null, camp: 0, vise: 0 }, o); h.hp = 90; return h; };

function commence() {
  const C = civils(p.x, p.z, 44).filter(h => dist(h, p) > 14 && h.y < 3), v = pick(C.filter(h => G.inView(h.x, h.z)).length ? C.filter(h => G.inView(h.x, h.z)) : C); if (!v || C.length < 3) return false;
  const L = bandits.filter(h => !h.on && !h.lock), T_ = ['braquage', 'sac', 'braquage', 'bandes'], k = T_[tour % 4]; if (L.length < 2) return false;
  if (k === 'sac') { const q = place(v.x, v.z, 6, 26); if (!q) return false; const h = pose(L[0], q, { role: 'voleur', arme: false }); S = { k, t: 0, ph: 0, l: [h], cops: [], v, x: v.x, z: v.z, trace: [], touches: 0, tirs: 0, aide: 0 }; tour++; return true; }
  const n = k === 'bandes' ? 4 : serre() ? 2 : 3, l = []; let q = place(v.x, v.z, 9, 32), r = k === 'bandes' && place(v.x, v.z, 9, 32); if (!q || k === 'bandes' && (!r || L.length < 4)) { if (k === 'bandes') tour++; return false; }
  for (let i = 0; i < n; i++) { const b = k === 'bandes' && i > 1 ? r : q, a = [b[0] + (i % 2) * 1.1, b[1] + (i === 2 && k !== 'bandes' ? 1.3 : (i % 2) * .7)]; l.push(pose(L[i], a, { role: 'braqueur', arme: true, camp: k === 'bandes' ? 1 + (i > 1) : 1 })); }
  S = { k, t: 0, ph: 0, l, cops: [], v, x: v.x, z: v.z, touches: 0, tirs: 0, aide: 0, trace: [] }; tour++; return true;
}
const cacher = h => { h.duel = 0; h.role = null; for (const k of ['pistolet', 'garde', 'mains', 'parle']) h.play(k, false); h.look = null; X.hide(h); };
/** Rend tout le monde : les braqueurs disparaissent, les agents gardent leur vie normale. */
export function range() { if (!S) return; for (const h of S.l) if (h.duel) cacher(h); for (const h of S.cops) if (h.duel) { h.duel = 0; if (!h.down) { h.st = 'attaque'; h.tm = 6; } } if (S.auto) { S.auto.ai && (S.auto.ai.vers = null); } S = null; attente = 45 + random() * 45; }

// ------------------------------------------------------------------ tirs
function tire(h, c, dx, dz, d, chance) {
  h.cd = .85 + random() * 1.1; h.recoil = 1; S.tirs++; const hit = random() < chance; if (c === p) { G.enemyShot(h, hit, dx / d, dz / d); return bruit(h); }
  X.Son.jouer.pistolet(max(.05, min(1, 1 - dist(h, p) / 70)) * .75); V.set(h.x + dx / d * .7, h.y + 1.42, h.z + dz / d * .7); X.puff(V.x, V.y, V.z, { col: '#ffc46a', add: true, g0: .3, g1: .1, d: .07, a: 1, v: 0 });
  const o = hit ? .1 : 1.3; U.set(c.x + (random() - .5) * o, c.y + 1.15 + (random() - .5) * o, c.z + (random() - .5) * o); if (!hit) U.addScaledVector(new T.Vector3().copy(U).sub(V), .4); X.tracer(V.clone(), U.clone());
  if (hit) { S.touches++; X.puff(c.x, c.y + 1.2, c.z, { col: '#e8d9c0', g0: .05, g1: .3, d: .25, a: .5 }); G.crowd.hurt(c, 24, dx / d, dz / d, h.kind); } bruit(h);
}
const bruit = h => { if (G.t - bruitT < .9) return; bruitT = G.t; G.crowd.noise(h.x, h.z, 30); for (const v of G.garage.list) if (v.ai && !v.ai.cop && dist(v, h) < 28) v.ai.scare = 5; };

/** Le héros peut intervenir sans que la police lui tombe dessus. */
export const legitime = () => !!S && S.ph > 0 && S.ph < 4 && !p.alert && S.l.some(h => debout(h) && dist(h, p) < 60);
/** Un combattant de la scène est à terre. */
export function ko(h, by) { if (!S || !h.duel) return; h.tombe = G.t; if (by === 'p' && S.l.includes(h)) S.aide++; }

// ------------------------------------------------------------------ comportement, appelé par la foule (js/ia.js) : [direction x, z, vitesse, regard]
const RIEN = [0, 0, 0, null];
function ordre(h, dt) {
  const cop = h.kind === 'police'; if (h.role === 'ronde') return ronde(h); if (!S) return RIEN;
  if (cop && p.alert && (h.par === 'p' || S.ph > 3 || !S.l.some(debout))) { h.duel = 0; h.arme = true; h.st = 'attaque'; return RIEN; }
  if (h.role === 'voleur' || S.k === 'sac') return cop ? chasse(h) : fuit(h);
  if (h.role === 'fuite') { h.play('pistolet', false); h.look = null; const [x, z] = G.crowd.suit(h); return [x, z, 5.9, null]; }
  if (h.role === 'retour') { h.play('pistolet', false); h.look = null; const a = S.auto, x = a.x - h.x, z = a.z - h.z, e = hypot(x, z); if (e < 2.6) { cacher(h); return RIEN; } return [x / e, z / e, 2.6, null]; }
  // le braquage : on marche vers la victime, on la menace
  if (!cop && S.ph < 2 && S.k === 'braquage') { const v = S.v, x = v.x - h.x, z = v.z - h.z, e = hypot(x, z) || 1, i = S.l.indexOf(h); regarde(h, v); if (S.ph === 1) { h.play('pistolet', true, 9); return e > 3 + i * 1.6 ? [x / e, z / e, 2, null] : [0, 0, 0, [x, z]]; } return e > 2.4 + i * 1.5 ? [x / e, z / e, e > 9 ? 4.6 : 2.6, null] : [0, 0, 0, [x, z]]; }
  // à qui le tour ?
  if ((h.cT -= dt) < 0 || !h.cible || h.cible !== p && !debout(h.cible)) { h.cT = .7 + random() * .6; h.vuT = 0; h.cible = choisit(h, cop); } const c = h.cible;
  if (!c) { h.play('pistolet', false); h.look = null; if (S.ph === 2 && !cop) { const [x, z] = G.crowd.suit(h); return [x, z, 1.6, null]; } return RIEN; }
  const x = c.x - h.x, z = c.z - h.z, e = hypot(x, z) || .1; if ((h.vuT -= dt) < 0) { h.vuT = .25; V.set(h.x, h.y + 1.4, h.z); U.set(x / e, 0, z / e); h.vu = e < 55 && W.ray(V, U, e) > e - .5; } regarde(h, c); h.emote('colere', 0, .8);
  let gx = x / e, gz = z / e, sp = 0; const loin = 10 + h.seed % 1 * 6; if (e > loin || !h.vu) { sp = e > loin + 9 ? 5.2 : 3.1; if (!h.vu) { const a = sin(h.seed * 7 + Math.floor(G.t / 2)) * .9; [gx, gz] = [gx * cos(a) - gz * sin(a), gx * sin(a) + gz * cos(a)]; } } else { const k = sin(G.t * .6 + h.seed * 5) > 0 ? 1 : -1; [gx, gz] = e < 4 ? [-gx, -gz] : [-gz * k, gx * k]; sp = e < 4 ? 1.8 : .8; }
  const vise = h.vu && e < 34 && sp < 4; h.play('pistolet', vise, 9); h.aimPitch = c === p && p.veh ? 4 : 0; if (vise && h.cd < 0) tire(h, c, x, z, e, c === p ? min(.4, .5 - e * .015 - (p.veh ? Math.abs(p.veh.v) : p.speed) * .03) : (cop ? .56 : c.kind === 'civ' ? .5 : .42) - e * .011);
  return [gx, gz, sp, sp > 3 ? null : [x, z]];
}
const regarde = (h, c) => { h.look = (h._l ||= new T.Vector3()).set(c.x, (c.y || 0) + 1.45, c.z); };
function choisit(h, cop) {
  const pr = (l, r) => { let b = null, m = r; for (const q of l) if (debout(q)) { const d = dist(q, h); if (d < m) { m = d; b = q; } } return b; };
  if (cop) return pr(S.l, 60); const dp = dist(h, p), ok = !p.inside && !p.ko && !p.espace;
  if (ok && h.par === 'p' && G.t - (h.parT || 0) < 14 && dp < 45) return p;
  const agent = pr(S.cops, 42), rival = pr(S.l.filter(q => q.camp !== h.camp), 45), e = agent && rival ? dist(agent, h) < dist(rival, h) ? agent : rival : agent || rival; if (e && (S.k === 'bandes' || random() < .8)) return e;
  if (ok && !G.mis && dp < 11 && random() < .3) return p; return pr(civils(h.x, h.z, 28), 28) || e;
}
/** Le voleur de sac court le long des trottoirs, l'agent suit ses traces. */
function fuit(h) {
  if (S.ph === 0) { const v = S.v, x = v.x - h.x, z = v.z - h.z, e = hypot(x, z) || 1; return [x / e, z / e, e > 7 ? 5 : 3.2, null]; }
  if (S.ph === 1) { const l = S.trace.at(-1); if (!l || hypot(l[0] - h.x, l[1] - h.z) > 1.5) S.trace.push([h.x, h.z]); h.emote('peur', 0, .7); const [x, z] = G.crowd.suit(h); return [x, z, 5.1, null]; } return [0, 0, 0, S.cops[0] ? [S.cops[0].x - h.x, S.cops[0].z - h.z] : null];
}
function chasse(h) { const v = S.l[0], x = v.x - h.x, z = v.z - h.z, e = hypot(x, z) || 1; regarde(h, v); if (S.ph > 1) { return e > 1.5 ? [x / e, z / e, 2, null] : [0, 0, 0, [x, z]]; } if (e < 7) return [x / e, z / e, 5.8, null]; while (S.trace.length > 1 && hypot(S.trace[0][0] - h.x, S.trace[0][1] - h.z) < 1.6) S.trace.shift(); const q = S.trace[0]; if (!q) return [x / e, z / e, 5.8, null]; const a = q[0] - h.x, b = q[1] - h.z, d = hypot(a, b) || 1; return [a / d, b / d, 6, null]; }

// ------------------------------------------------------------------ la police
/** Deux agents descendent de la voiture appelée. */
function renfort(v) { if (!S || v.out || v.driver < 0) return; v.out = 1; v.driver = v.pass = -1; v.vx = v.vz = 0; v.ai.vers = null; v.siren = 1; S.auto = v; agents(2, i => { const d = v.local([i ? -1.5 : 1.5, 0, .4]); return [d.x, d.z]; }); }
function agents(n, ou) { const l = G.humans.filter(h => h.kind === 'police' && !h.on).slice(0, n); l.forEach((h, i) => { const q = ou(i); if (q) { pose(h, q, { role: 'agent', arme: true }); h.hp = 110; S.cops.push(h); } }); if (l[0]?.on) G.crowd.say(l[0], pick(['Police ! Lâche ton arme !', 'Police ! Plus personne ne bouge !']), 2.5); }
function ronde(h) {
  if (p.alert) { h.duel = 0; h.role = null; h.arme = true; h.st = 'attaque'; return RIEN; } const c = patrouille[0]; if (h === c || !debout(c)) { const [x, z] = G.crowd.suit(h); return [x, z, 1.25, null]; }
  const x = c.x - sin(c.yaw) * .1 + cos(c.yaw) * .9 - h.x, z = c.z - cos(c.yaw) * .1 - sin(c.yaw) * .9 - h.z, e = hypot(x, z) || 1; return e < .15 ? RIEN : [x / e, z / e, min(3, e * 2), e < .8 ? [sin(c.yaw), cos(c.yaw)] : null];
}
function rondes(dt) {
  if ((patT -= dt) > 0) return; patT = 1.5; for (let i = patrouille.length - 1; i >= 0; i--) { const h = patrouille[i]; if (h.role !== 'ronde' || !h.on || h.down) { patrouille.splice(i, 1); continue; } if (dist(h, p) > 75 && !G.inView(h.x, h.z) || dist(h, p) > 110) { cacher(h); patrouille.splice(i, 1); } }
  if (patrouille.length || S || !libre()) return; const l = G.humans.filter(h => h.kind === 'police' && !h.on); if (l.length < 5) { patT = 4; return; } const C = civils(p.x, p.z, 60).filter(h => h.loop && dist(h, p) > 22), c = pick(C), q = c && place(c.x, c.z, 0, 5); if (!q) return;
  for (let i = 0; i < 2; i++) { const h = pose(l[i], [q[0] + i * .9, q[1]], { role: 'ronde', arme: false }); h.loop = null; h.emote('neutre'); patrouille.push(h); }
}

// ------------------------------------------------------------------ le fil de la scène
const dire = (h, t, d = 2.4) => G.crowd.say(h, t, d);
export function vie(dt) {
  rondes(dt); if (!S) { if (!libre()) return; if ((attente -= dt) < 0 && !commence()) attente = 2; return; }
  if (Poursuite.actif() || Course.K.on || Prison.P_.on || G.cine) return range(); S.t += dt; const vifs = S.l.filter(debout), cops = S.cops.filter(debout), c = vifs[0] || S.l[0], D = hypot(c.x - p.x, c.z - p.z); if (D > 135) return range();
  if (S.k === 'sac') return sac(vifs[0], cops[0]);
  if (S.ph === 0) { const a = vifs[0]; if (!a) return finit(); if (S.k === 'bandes') { const b = vifs.find(h => h.camp !== a.camp); if (!b || dist(a, b) < 22 || S.t > 9) feu(b ? pick(['Tu es mort !', 'Tu vas le regretter !']) : 0); return; }
    if (!debout(S.v) || S.t > 13) { const n = civils(a.x, a.z, 16)[0]; if (n) S.v = n; else if (S.t > 20) return feu(); } if (dist(a, S.v) < 4 && debout(S.v)) { S.ph = 1; S.f = S.t; const v = S.v; v.st = 'mains'; v.tm = 3.6; v.face2 = a; for (const k of ['parle', 'danse', 'telephone']) v.play(k, false); v.play('mains', true); v.emote('peur', 6); dire(a, pick(['Donne l’argent ! Vite !', 'Ton téléphone, ton argent, tout !', 'On ne bouge pas ! C’est un braquage !'])); for (const h of civils(a.x, a.z, 9)) if (h !== v) G.crowd.scare(h, a.x, a.z); } return; }
  if (S.ph === 1) { if (S.t - S.f > 3.2 || !vifs.length || vifs.some(h => h.par === 'p')) { S.v.face2 = null; feu('Par là, par là !'); } return; }
  if (S.ph === 2) {
    const e = S.t - S.f; S.x = c.x; S.z = c.z; if (!S.appel && e > 1.5) { S.appel = 1; const v = p.alert ? null : G.traffic.spawn(p.x, p.z, G.inView, true); if (v) { v.ai.vers = S; v.ai.cop = true; S.voit = v; } for (const h of patrouille.splice(0)) if (debout(h) && dist(h, c) < 80) { h.role = 'agent'; h.arme = true; h.cT = 0; h.hp = 110; S.cops.push(h); } else if (h.on) cacher(h); }
    if (!S.pied && !S.auto && e > (S.voit ? 13 : 6)) { S.pied = 1; if (S.voit?.ai) S.voit.ai.vers = null; const q = place(c.x, c.z, 18, 46); if (q) agents(serre() ? 2 : 3, i => [q[0] + i * .9, q[1] + (i & 1) * .8]); return; }
    if (!vifs.length) return finit(); if (S.cops.length && !cops.length && e > 8 || e > 55 || S.k === 'bandes' && !cops.length && e > 24 && new Set(vifs.map(h => h.camp)).size < 2) { S.ph = 3; S.f = S.t; for (const h of vifs) { h.role = 'fuite'; h.loop = null; } dire(vifs[0], 'Par là, par là !'); } return;
  }
  if (S.ph === 3) { for (const h of vifs) if (D > 60 && !G.inView(h.x, h.z) || S.t - S.f > 26) cacher(h); if (!vifs.length) { if (S.l.some(h => h.down && h.on)) finit(); else range(); } return; }
  // fin : les agents remontent, les corps sont enlevés loin des regards
  const e = S.t - S.f; if (S.auto && e > 4) for (const h of cops) if (h.role === 'agent') h.role = 'retour'; if (S.auto && !S.parti && e > 5 && (!cops.length || e > 16) && !S.cops.every(h => h.down)) { S.parti = 1; for (const h of cops) if (h.role === 'retour') cacher(h); const v = S.auto; if (v !== p.veh && v.ai && v.hp > 0) { v.out = 0; v.siren = 0; v.driver = v.pass = G.garage.R.pol[0]; G.traffic.snap(v, v.ai); } }
  for (const h of [...S.l, ...S.cops]) if (h.on && h.down && G.t - (h.tombe || 0) > 14 && (!G.inView(h.x, h.z) || G.t - h.tombe > 26)) cacher(h); for (const h of cops) if (!S.auto && e > 6 && h.role === 'agent') { h.role = 'fuite'; } if (!S.auto) for (const h of cops) if (h.role === 'fuite' && (dist(h, p) > 60 && !G.inView(h.x, h.z) || e > 30)) cacher(h);
  if (e > 4 && !S.l.some(h => h.on) && !S.cops.some(h => h.on && h.duel)) range();
}
function feu(t) { S.ph = 2; S.f = S.t; const a = S.l.find(debout); for (const h of S.l) { h.cT = 0; h.cd = random() * .7; } if (a) { if (t) dire(a, t); G.crowd.noise(a.x, a.z, 20); if (dist(a, p) < 75) X.toast(S.k === 'bandes' ? 'Deux bandes se tirent dessus ! La police arrive.' : 'Braquage dans la rue ! La police arrive.', 3.5); } }
function finit() { S.ph = 4; S.f = S.t; const c = S.cops.find(debout); for (const h of S.cops) if (debout(h)) { h.play('pistolet', false); h.look = null; h.cible = null; } if (c) dire(c, 'C’est fini. Vous pouvez sortir.', 3); if (S.aide && !p.alert) prime(S.aide * 4000, 'Tu as arrêté les braqueurs'); else if (S.cops.length && hypot(S.x - p.x, S.z - p.z) < 75) X.toast('La police a repris la rue.', 2.6); }
const prime = (n, t) => { X.money(n); X.toast(`${t} : +${X.fmt(n)}`, 3.5); };
function sac(h, cop) {
  if (S.ph === 0) { if (!h || !debout(S.v) || S.t > 14) return range(); if (dist(h, S.v) < 1.5) { S.ph = 1; S.f = S.t; const v = S.v; dire(v, 'Au voleur ! Mon sac !', 3); G.crowd.scare(v, h.x, h.z, 3); v.emote('colere', 6); h.loop = null; const q = place(h.x, h.z, 12, 30), r = patrouille.splice(0).filter(debout); if (r.length) for (const o of r) { o.role = 'agent'; S.cops.push(o); } else if (q) agents(1, () => q); for (const o of S.cops) o.arme = false; if (dist(h, p) < 60) X.toast('Un voleur vient d’arracher un sac ! Un agent le poursuit.', 3.2); } return; }
  if (S.ph === 1) { if (!h) { S.ph = 3; S.f = S.t; if (S.aide && !p.alert) prime(3000, 'Tu as rendu le sac'); return; } if (cop && dist(h, cop) < 1.5 && S.t - S.f > 3) { S.ph = 2; S.f = S.t; h.play('mains', true); dire(cop, 'Ne bouge plus ! Tu es arrêté !', 3); return; } if (S.t - S.f > 40 || S.t - S.f > 8 && dist(h, p) > 70 && !G.inView(h.x, h.z)) range(); return; }
  const e = S.t - S.f; if (S.ph === 2 && !h) { S.ph = 3; S.f = S.t; return; } if (e > 5 && !S.l.concat(S.cops).some(o => o.on && G.inView(o.x, o.z) && dist(o, p) < 45) || e > 20) { for (const o of S.cops) if (o.on) cacher(o); range(); }
}
