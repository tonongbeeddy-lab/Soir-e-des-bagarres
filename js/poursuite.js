// La poursuite du chapitre 1 : la tête du héros est mise à prix, les hommes du Baron le chassent jusqu'à la cachette d'Afi.
import * as T from 'three';
import * as W from './monde.js';
import * as Intro from './intro.js';
import { POURSUITE } from './histoire.js';
const { sin, cos, hypot, atan2, PI, min, max, random } = Math; let X, G, p;
export const installe = ctx => { X = ctx; G = X.G; p = G.p; G.chasse = null; };

const FUITE = [[-98, 151], [-150, 146], [-162.5, 141], [-162.5, 119]], DEPART = [-36, 155.5, -PI / 2], RELAIS = [-104, 150, -PI / 2], pris = [], V = new T.Vector3(), U = new T.Vector3();
let S = null;
/** Fabrique les bandits d'avance, pendant le fondu, pour que la scène reste fluide. */
export function prepare(n = 6) { for (let i = pris.length; i < n; i++) { const h = G.humans.find(h => h.kind === 'gang' && !h.on && !pris.includes(h)) || G.crowd.wrap(new X.Human(X.randomLook('gang'), { lod: 1, size: 512 }), 'gang'); X.hide(h); pris.push(h); } return pris; }
export const bandit = (i, x, z, yaw) => { const h = prepare()[i]; G.crowd.place(h, x, z, yaw); h.kind = 'gang'; h.lock = 1; h.arme = true; h.hp = 100; h.st = 'pose'; h.fige = 1; h.emote('colere', 0, .8); return h; };
export const range = () => { for (const h of pris) { h.fige = 0; h.chasse = 0; h.lock = 0; for (const k of ['pistolet', 'telephone', 'parle', 'garde']) h.play(k, false); X.hide(h); } };
export const actif = () => !!S;

/** Lance la poursuite : at = place d'Afi, fin = suite du chapitre. */
export function commence(at, fin) {
  prepare(); S = { at, fin, t: 0, i: 0, relais: 0, barrage: 0, trace: [], cri: 2.5 }; G.goal = [at[0] + sin(at[2]) * 1.3, at[1] + cos(at[2]) * 1.3]; G.goalR = 0; place(DEPART); G.chasse = ordre; X.Son.chasse(true);
  X.carte('Fuis !', 'Rejoins Afi'); X.toast(X.TOUCH ? 'Cours ! Pousse le rond de gauche à fond et suis le repère orange.' : 'Cours ! Z + Maj, et suis le repère orange.', 6);
}
function place([x, z, r]) {
  Object.assign(p, { x, z, yaw: r, vx: 0, vz: 0, hp: 100, stam: 1 }); p.y = W.floorY(x, z); X.C.yaw = r; X.C.pitch = .1; X.C.init = 0; S.trace = [[x, z]]; S.t = 0; const fx = sin(r), fz = cos(r);
  for (let i = 0; i < 4; i++) { const a = 21 + (i >> 1) * 4.5, c = (i & 1 ? 1 : -1) * (1.6 + i * .7), h = bandit(i, x - fx * a + fz * c, z - fz * a - fx * c, r); h.fige = 0; h.st = 'attaque'; h.chasse = 1; h.cd = 2.2 + i * .55; }
}
/** K.O. pendant la fuite : on repart du dernier relais, sans perdre d'argent. */
export function reprend() { if (!S) return false; X.toast('Ils t’ont eu. Cours sans t’arrêter, et change de rue !', 5); for (const h of pris) X.hide(h); S.barrage = 0; S.i = S.relais ? 1 : 0; place(S.relais ? RELAIS : DEPART); return true; }
export function arrete() { if (!S) return; S = null; G.chasse = null; X.Son.chasse(false); range(); }

// déplacement et tirs d'un bandit lancé à la poursuite ; appelé par la foule (js/ia.js)
function ordre(h, dt, dx, dz, d) {
  if (h.fige) return [0, 0, 0, null]; if (p.ko) { h.play('pistolet', false); return [0, 0, 0, [dx, dz]]; }
  h.look = (h._l ||= new T.Vector3()).set(p.x, p.y + 1.4, p.z); V.set(h.x, 1.4, h.z); U.set(dx / d, 0, dz / d); const vue = d < 60 && W.ray(V, U, d) > d - .5; let gx = dx / d, gz = dz / d;
  if (!vue && S?.trace.length > 1) { let b = 0, m = 1e9; S.trace.forEach((q, i) => { const e = hypot(q[0] - h.x, q[1] - h.z); if (e < m) { m = e; b = i; } }); const q = S.trace[min(S.trace.length - 1, b + 1)], ex = q[0] - h.x, ez = q[1] - h.z, e = hypot(ex, ez) || 1; gx = ex / e; gz = ez / e; }
  const sp = d < 5 ? 0 : d < 10 ? 4 : d < 17 ? 5.4 : d < 28 ? 6.7 : 8.2, tir = vue && d < 34 && !p.veh?.m.char; h.play('pistolet', tir, 9); h.aimPitch = p.veh ? 4 : 0;
  if (tir && h.cd < 0) { h.cd = 1.4 + random() * 1.5; h.recoil = 1; const v = p.veh ? Math.abs(p.veh.v) : p.speed; G.enemyShot(h, random() < (v > 5.4 ? .07 : v > 3 ? .13 : .36) + (d < 12 ? .04 : 0), dx / d, dz / d); }
  return [gx, gz, sp, sp ? null : [dx, dz]];
}
export function vie(dt) {
  if (!S || G.cine || p.ko) return; S.t += dt; p.stam = min(1, p.stam + (p.speed > 5.5 ? .04 : 0) * dt); // la peur donne des ailes
  const l = S.trace.at(-1); if (hypot(l[0] - p.x, l[1] - p.z) > 3) { S.trace.push([p.x, p.z]); if (S.trace.length > 90) S.trace.shift(); }
  while (S.i < FUITE.length && (hypot(FUITE[S.i][0] - p.x, FUITE[S.i][1] - p.z) < 12 || S.i + 1 < FUITE.length && hypot(FUITE[S.i + 1][0] - p.x, FUITE[S.i + 1][1] - p.z) < hypot(FUITE[S.i + 1][0] - FUITE[S.i][0], FUITE[S.i + 1][1] - FUITE[S.i][1]))) S.i++;
  if (p.x < -100) S.relais = 1;
  if (!S.barrage && p.x < -62) { S.barrage = 1; [[-101, 122], [-98.5, 119]].forEach(([x, z], i) => { const h = bandit(4 + i, x, z, 0); h.fige = 0; h.st = 'attaque'; h.chasse = 1; h.cd = 1.8 + i * .7; if (!i) G.crowd.say(h, 'Il est là ! Barrez-lui la route !', 3); }); }
  if ((S.cri -= dt) < 0) { S.cri = 3.2 + random() * 3; G.crowd.noise(p.x, p.z, 24); const loin = h => hypot(h.x - p.x, h.z - p.z), v = pris.filter(h => h.on && !h.down && h.chasse && loin(h) < 45), h = v[random() * v.length | 0]; if (h) { const l = (h === pris[0] ? ['Cinquante millions !'] : ['Arrête-toi !', 'Tu es mort !', 'Par là, par là !', 'C’est lui !']).filter(t => t !== S.dit || h === pris[0]), t = S.dit = l[random() * l.length | 0]; if (G.inView(h.x, h.z)) G.crowd.say(h, t, 2); else G.crie(h, t); } }
  if (hypot(p.x - G.goal[0], p.z - G.goal[1]) < 5 && !G.fading) arrivee();
}
/** Prochain point du chemin de fuite, avec la distance qui reste : [x, z, nom, distance]. */
export function but() { if (!S) return null; const P = [...FUITE.slice(S.i), G.goal]; let d = 0, a = [p.x, p.z]; for (const q of P) { d += hypot(q[0] - a[0], q[1] - a[1]); a = q; } return [P[0][0], P[0][1], 'Afi', d]; }
export const trait = () => S && [[p.x, p.z], ...FUITE.slice(S.i), G.goal];

function arrivee() {
  const { at, fin } = S; arrete(); if (p.veh) { p.veh.vx = p.veh.vz = p.veh.v = 0; p.veh.driver = -1; p.veh.keep = 0; p.veh = null; p.h.layers = {}; p.h.sitY = null; } p.alert = p.heat = 0; p.hp = 100; p.arme = 'poings';
  Intro.cachette(at, POURSUITE.cache, () => { range(); G.zemI?.epave || (G.zemI && (G.zemI.keep = 0)); const v = G.garage.add('zem', -157.4, 113.5, PI); v.driver = -1; v.parked = true; v.keep = 1; v.y = W.floorY(v.x, v.z); G.zemI = v; fin(); });
}
