// Base militaire : prison à ciel ouvert. On paie, on gagne l'argent en se battant, ou la petite amie vient casser les murs.
import * as T from 'three';
import { CAMP, EVADE } from './lieux.js';
import { REPLIQUES as R, PERSOS_H } from './histoire.js';
import * as Voix from './voix.js';
const { sin, cos, hypot, atan2, PI, random, min } = Math; let X, G, p, V, V2; export const P_ = { on: 0, t: 0, raid: 0 }; const cour = [], garde = [], amis = []; let chefs = null, vieux = null, afi = null;
const ORANGE = { outfit: 'tee', top: '#d9702a', bottom: '#d9702a', accent: '#fff', over: null, hat: null, shoes: 'baskets', shoeColor: '#e6e2da' };
export function installe(c) { X = c; G = X.G; p = G.p; V = new T.Vector3(); V2 = new T.Vector3(); }
export const prix = () => 25000 + Math.round(min(75000, X.save.argent * .15) / 500) * 500;
const homme = (l, L, kind) => { const h = G.crowd.wrap(new X.Human(L, { lod: 1, size: 512 }), kind); h.lock = 1; l.push(h); return h; };
const pose = (h, x, z, r, q) => { G.crowd.place(h, CAMP[0] + x, CAMP[1] + z, r); h.lock = 1; h.st = 'pose'; h.cd = 1e9; if (q) h.play(q, true); };
/** Enferme le joueur. À appeler écran noir. */
export function entre() {
  for (const h of amis) { X.hide(h); h.arme = false; } if (P_.auto) { const i = G.garage.list.indexOf(P_.auto); if (i >= 0) G.garage.list.splice(i, 1); P_.auto = null; } G.goal = null;
  P_.on = 1; P_.t = 0; P_.raid = 0; X.save.prison = 1; P_.tenue ||= { ...X.save.look }; X.save.look = { ...P_.tenue }; X.dress({ ...P_.tenue, ...ORANGE, sex: P_.tenue.sex }); Object.assign(p, { x: CAMP[0] - 26, z: CAMP[1] + 4, yaw: PI / 2, vx: 0, vz: 0, alert: 0, heat: 0, arme: 'poings', hp: 100, inside: null, veh: null }); p.y = 0; X.C.yaw = PI / 2; X.C.init = 0; X.C.real = null; EVADE.cour.mets(false); EVADE.base.mets(false); EVADE.cour.m.position.y = EVADE.base.m.position.y = 0;
  const n = X.qualite === 'bas' ? 5 : 8, P = [[-8, 24, 2, 'bras'], [-14, 22, .5, 'parle'], [-13, 23.6, -2.4, 'parle'], [-20, -14, 1, 'hanches'], [-6, -20, 3, 'bras'], [-18, -26, .3, 'garde'], [-2, 10, -1.6, 'hanches'], [-10, -6, 1.2, 'parle']];
  for (let i = 0; i < n; i++) { const h = cour[i] || homme(cour, { ...X.randomLook(), sex: 'M', body: i % 2 ? 'M2' : 'M1', hair: 'ras', ...ORANGE }, 'detenu'); if (!h.L.outfit) h.setLook(h.L, 1, 512); pose(h, ...P[i]); h.kind = 'detenu'; h.st = 'garde'; h.see = .01; h.arme = false; h.cd = 1; h.pp = P[i]; h.hp = 70; }
  for (let i = 0; i < 4; i++) { const h = garde[i] || homme(garde, X.randomLook('police'), 'perso'); h.kind = 'perso'; h.arme = false; pose(h, [5, 5, -31.5, 24][i], [16, 4, 5, 10][i], [-PI / 2, -PI / 2, PI / 2, -PI / 2][i], 'bras'); }
  chefs ||= homme([], PERSOS_H.commissaire.L, 'perso'); pose(chefs, -32, 0, PI / 2, 'bras'); vieux ||= homme([], PERSOS_H.detenu.L, 'perso'); pose(vieux, -22, 9, 2.6, 'hanches'); G.wp = null; X.persist();
  G.later(1, () => { dit('prison', chefs); }); G.later(8, () => P_.on && !P_.raid && dit('vieux', vieux)); X.toast('Prison de la base militaire', 4);
}
const dit = (k, h) => { const r = R[k], d = Voix.dire(r[3]); h.emote?.(r[1], 5); h.talk = d || 3; G.bubble(h, r[2], d ? d + 1 : 6); if (hypot(h.x - p.x, h.z - p.z) > 13) X.toast(`${PERSOS_H[r[0]]?.nom || 'Toi'} : ${r[2]}`, d ? d + 1 : 5); };
function libere() { P_.on = 0; X.save.prison = 0; X.but(''); X.save.look = { ...P_.tenue }; X.dress(X.save.look); P_.tenue = null; for (const l of [cour, garde]) for (const h of l) X.hide(h); if (chefs) X.hide(chefs); if (vieux) X.hide(vieux); X.persist(); }
export function action() {
  if (!P_.on) return null; if (chefs?.on && !P_.raid && hypot(p.x - chefs.x, p.z - chefs.z) < 3) return ['Payer pour sortir · ' + X.fmt(prix()), () => { const n = prix(); if (X.save.argent < n) return X.toast(`Il te manque ${X.fmt(n - X.save.argent)}. Bats-toi dans la cour pour les gagner.`, 4); X.money(-n); dit('libre', chefs); G.later(1.6, () => X.fade(() => { libere(); EVADE.cour.mets(false); EVADE.base.mets(true); Object.assign(p, { x: CAMP[0] + 62, z: CAMP[1] + 10, yaw: PI / 2, vx: 0, vz: 0 }); X.C.yaw = PI / 2; X.C.init = 0; X.toast('Libre !', 3); G.fait('evade'); })); }];
  if (vieux?.on && hypot(p.x - vieux.x, p.z - vieux.z) < 2.3) return ['Parler au Vieux', () => dit('vieux', vieux)]; return null;
}
// ------------------------------------------------------------------ l'évasion
function raid() {
  P_.raid = 1; const Q = (P_.voit = []), A = [PERSOS_H.afi.L, ...Array.from({ length: X.qualite === 'bas' ? 3 : 5 }, (_, i) => ({ ...X.randomLook(i % 2 ? 'gang' : 'chic'), sex: i % 2 ? 'M' : 'F', ...(i % 2 ? {} : { body: 'F1', outfit: 'tee', top: ['#1b1b1f', '#7a1020', '#2f6fa8'][i >> 1], bottom: '#2b3a55', shoes: 'baskets', hair: 'tresses', hat: null, over: null }) }))];
  G.boom(EVADE.base.x, 1, EVADE.base.z, 6, 0, 'feu'); EVADE.base.mets(true, true); A.forEach((L, i) => { const h = amis[i] || homme(amis, L, 'perso'); h.kind = 'perso'; pose(h, 62 + i * 1.8, 8 + (i % 3) * 2, -PI / 2); h.arme = true; h.tir = 1 + random(); h.rang = i; h.emote('colere'); }); afi = amis[0]; const v = G.garage.add('quatre', CAMP[0] + 66, CAMP[1] + 5, -PI / 2, '#1c2126'); v.keep = 1; v.parked = true; v.vole = 1; P_.auto = v; Q.push(v); dit('raid', afi); X.but('Mets-toi à l’abri : tes amis arrivent !');
  garde.forEach((h, i) => { h.kind = 'soldat'; h.st = 'attaque'; h.arme = true; h.see = 60; h.cd = 1.5 + i * .4; h.play('bras', false); h.hp = 55; }); p.armor = 100;
  G.later(3.5, () => { if (!P_.on || p.ko) return; G.boom(EVADE.cour.x, 1, EVADE.cour.z, 5, 0, 'feu'); EVADE.cour.mets(true, true); const k = Object.keys(X.save.armes).filter(k => X.ARMES[k].cad && !X.ARMES[k].jet && !X.ARMES[k].tir).pop() || 'tt33'; X.save.armes[k] = 1; X.save.balles[k] = (X.save.balles[k] || 0) + 60; p.arme = k; X.toast('Afi t’a lancé ton arme !', 3); G.goal = [CAMP[0] + 62, CAMP[1] + 6]; G.goalR = 5; X.but('Rejoins la voiture d’Afi.'); });
}
export function vie(dt) {
  for (const k of ['base', 'cour']) { const g = EVADE[k]; if (g && Math.abs(g.m.position.y - g.but) > .01) g.m.position.y += (g.but - g.m.position.y) * min(1, dt * (g.but < -5 ? 14 : 2)); }
  if (P_.on && !p.ko) {
    P_.t += dt; if (!P_.raid) { X.but(X.save.mode === 'histoire' ? 'Paie le commissaire, gagne l’argent dans la cour, ou attends Afi.' : `Paie ${X.fmt(prix())} au commissaire, ou gagne l’argent en te battant dans la cour.`); if (X.save.mode === 'histoire' && P_.t > 40 && !G.dial && !G.menu) raid(); }
    for (const h of cour) { if (h.down) { h.dT = (h.dT || 0) + dt; if (h.dT > 26 && hypot(h.x - p.x, h.z - p.z) > 9) { h.dT = 0; pose(h, ...h.pp); h.st = 'garde'; h.cd = 1; h.hp = 70; h.arme = false; } } else if (h.on && h.st === 'attaque' && hypot(h.x - p.x, h.z - p.z) > 26) h.st = 'garde'; }
    const dx = p.x - CAMP[0], dz = p.z - CAMP[1]; if (dx > 52 || dx < -53 || Math.abs(dz) > 48) { const r = P_.raid; libere(); G.goal = null; if (r) { p.heat = 75; p.alert = 3; p.seen = 0; G.copDelay = 4; } G.fait('evade'); X.toast('Évadé !', 3); if (r && afi) dit('monte', afi); }
  }
  if (!amis.length) return; const c = garde.filter(h => h.on && !h.down);
  for (const h of amis) { if (!h.on) continue; const D = hypot(h.x - p.x, h.z - p.z); if (!P_.on && D > 55) { X.hide(h); h.arme = false; continue; } let g = null, b = 45; for (const o of c) { const d = hypot(o.x - h.x, o.z - h.z); if (d < b) { b = d; g = o; } } h.tir -= dt;
    if (g && P_.raid && P_.on) { const s = atan2(g.x - h.x, g.z - h.z); if (b > 15) { h.play('pistolet', false); h.st = 'va'; h.pace2 = 4.6; h.to = h.x > CAMP[0] + 47 ? [CAMP[0] + 44, CAMP[1] + 10 + (h.rang % 3 - 1) * 1.6] : g.x < CAMP[0] + 8 && h.x > CAMP[0] + 14 ? [CAMP[0] + 12, CAMP[1] + 10 + (h.rang % 3 - 1) * 1.6] : [g.x - sin(s) * 11, g.z - cos(s) * 11]; } else { h.st = 'pose'; h.yaw += Math.atan2(sin(s - h.yaw), cos(s - h.yaw)) * min(1, dt * 9); h.play('pistolet', true); if (h.tir < 0) { h.tir = .7 + random() * .8; h.recoil = 1; X.Son.jouer.pistolet(Math.max(.1, 1 - D / 60) * .6); X.tracer(V.set(h.x + sin(s) * .7, h.y + 1.42, h.z + cos(s) * .7).clone(), V2.set(g.x, g.y + 1.2, g.z).clone()); X.puff(V.x, V.y, V.z, { col: '#ffc46a', add: true, g0: .3, g1: .1, d: .07, a: 1, v: 0 }); if (random() < .55) G.crowd.hurt(g, 24, sin(s), cos(s), 'ami'); } } }
    else { h.play('pistolet', false); const q = P_.on ? [CAMP[0] + 58 + h.rang * 1.4, CAMP[1] + 12 + h.rang % 2 * 2] : null; if (q && hypot(q[0] - h.x, q[1] - h.z) > 2 && h.st !== 'va') { h.st = 'va'; h.pace2 = 4.6; h.to = q; } } }
}
