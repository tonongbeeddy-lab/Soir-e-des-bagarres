// Explosions, roquettes, grenades, véhicules en feu, argent des dégâts, police volante, fusée Space B.
import * as T from 'three';
import { GEO, META, packMat } from './pack.js';
import * as Espace from './espace.js';
import * as W from './monde.js';
import { PAD, HELI, MER } from './lieux.js';
import { heli, avion } from './engins.js';
import { ARMES } from './arsenal.js';
import * as Son from './son.js';
const { sin, cos, abs, hypot, min, max, PI, atan2, exp, random, floor } = Math, cl = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, wrap = a => { a = (a + PI) % (2 * PI); return a < 0 ? a + PI : a - PI; }, damp = (a, b, k, dt) => a + (b - a) * (1 - exp(-k * dt));
const V = new T.Vector3(), V2 = new T.Vector3(), V3 = new T.Vector3(), Z = new T.Vector3(0, 0, 1), Q = new T.Quaternion();
let X, G, p; const proj = [], flot = [], libre = { roquette: [], grenade: [], citron: [], obus: [] };
export const mat1 = () => { const m = packMat({}); m.userData.tint = { value: new T.Vector4(1, 1, 1, 0) }; return m; };

export function installe(ctx) {
  X = ctx; G = X.G; p = G.p; X.mat = mat1(); G.boom = boom; G.lance = lance; G.gagne = gagne; G.heliPolice = heliPolice; G.balade = balade; fuseeInit();
  // promeneurs en jet-ski
  G.later(.1, () => { for (let i = 0; i < 3; i++) { const v = G.garage.add('jetski', 10 + i * 60, 262 + i * 12, random() * 6); const R = G.garage.R; v.driver = R.zem[i % 2]; v.ai = { mer: 1, a: random() * 6, R: 34 + i * 16, cx: 90 - i * 55, cz: 292 + i * 14 }; } });
}
/** Argent gagné : le montant flotte au-dessus de l'endroit. */
function gagne(n, x, y, z) { n = Math.round(n / 50) * 50; if (n <= 0) return; X.money(n); { const d = flot[flot.length - 1]; if (d && d.t < .5) y = Math.max(y, d.y + .7); } flot.push({ x, y, z, t: 0, n }); if (flot.length > 6) { flot[0].e?.remove(); flot.shift(); } }
export function flottants(dt, cam) { for (let i = flot.length - 1; i >= 0; i--) { const f = flot[i]; if (!f.e) { f.e = document.createElement('b'); f.e.className = 'gain'; f.e.textContent = '+' + X.fmt(f.n); X.el.bulles.append(f.e); } f.t += dt; V.set(f.x, f.y + f.t * .9, f.z).project(cam); f.e.style.transform = `translate(-50%,-50%) translate(${(V.x * .5 + .5) * innerWidth}px,${(-V.y * .5 + .5) * innerHeight}px)`; f.e.style.opacity = V.z < 1 ? cl((1.8 - f.t) * 2) : 0; if (f.t > 1.8) { f.e.remove(); flot.splice(i, 1); } } }

// ------------------------------------------------------------------ explosions
function boom(x, y, z, R = 7, dmg = 200, by = 'p', src) {
  const D = hypot(x - p.x, z - p.z), eau = y < W.WATER - .2; Son.jouer.boom(cl(1.15 - D / 170, .08)); X.C.shake = max(X.C.shake, cl(1.3 - D / 55) * 1.1); X.fx.flash.position.set(x, y + 1.5, z); X.fx.flash.intensity = 260; X.fx.flash.distance = 40;
  if (eau) X.puff(x, W.WATER + .3, z, { n: 9, col: '#e9f5f6', g0: 1, g1: 5, d: 1.1, a: .7, v: 7 }); else { X.puff(x, y + .8, z, { n: 5, col: '#fff0b8', add: true, g0: 1.2, g1: R * .85, d: .28, a: 1, v: 2 }); X.puff(x, y + 1, z, { n: 9, col: '#ff8a2a', add: true, g0: .9, g1: R * .62, d: .55, a: .9, v: 9 }); X.puff(x, y + 1.6, z, { n: 9, col: '#2c2826', g0: 1, g1: R * .8, d: 2.1, a: .62, v: 4.5 }); X.puff(x, y + .3, z, { n: 6, col: '#b99a74', g0: .6, g1: R * .7, d: 1.1, a: .4, v: 8 }); }
  let tot = 0; for (const h of G.humans) { if (!h.on || h.down || h.inside || h.kind === 'perso' || h.kind === 'client') continue; const dx = h.x - x, dz = h.z - z, d = hypot(dx, dz, (h.y + .9 - y) * .8); if (d > R) continue; const k = 1 - (d / R) ** 1.5, n = hypot(dx, dz) || 1; G.crowd.hurt(h, dmg * k, dx / n, dz / n, by); h.vx += dx / n * 7 * k; h.vz += dz / n * 7 * k; h.vh = 5.5 * k; }
  for (const v of G.garage.list) { if (v === src) continue; const L = v.m.len[1] * .6, dx = v.x - x, dz = v.z - z, d = max(0, hypot(dx, dz, v.y + .6 - y) - L); if (d > R) continue; const k = 1 - d / R, n = hypot(dx, dz) || 1, avant = v.hp; v.hp -= dmg * k * (v.m.char ? .9 : 1); v.vx += dx / n * 7 * k / max(.5, v.s.m); v.vz += dz / n * 7 * k / max(.5, v.s.m); v.pp += (random() - .5) * 3 * k; v.pr += (random() - .5) * 4 * k; if (by === 'p') { v.moi = 1; tot += min(max(avant, 0), dmg * k); } if (v.ai) v.ai.scare = 8; }
  { const dx = p.x - x, dz = p.z - z, d = hypot(dx, dz, p.y + .9 - y); if (d < R && !p.inside) { const n = hypot(dx, dz) || 1, k = 1 - d / R; G.hurtPlayer(dmg * k * .45, dx / n, dz / n, 'choc'); if (!p.veh && !p.act && p.ground && k > .15) { p.vy = 5 * k; p.ground = false; } } }
  G.souffle?.(x, y, z, R, dmg, by); G.crowd.noise(x, z, 46); if (by === 'p') { if (tot > 5) gagne(tot * 9, x, y + 2.6, z); if (G.humans.some(h => h.on && (h.kind === 'civ' || h.kind === 'police') && hypot(h.x - x, h.z - z) < 60)) G.crime(12, x, z); }
}
/** Véhicules : fumée, incendie, explosion, épave. */
export function vehicules(dt) {
  const l = G.garage.list; for (let i = l.length - 1; i >= 0; i--) { const v = l[i]; if (v.epave) { if ((v.epave -= dt) < 0 && v !== p.veh) l.splice(i, 1); else if (random() < dt * 5 && hypot(v.x - p.x, v.z - p.z) < 120) X.puff(v.x, v.y + 1, v.z, { col: '#2a2725', g0: .5, g1: 2.6, d: 2, a: .4, v: 1.4 }); continue; }
    if (v.vide && (!v.air || v.wet)) { v.vide = 0; v.hp = -60; v.keep = 0; }
    if (v.hp > 0) { v.feu = 0; continue; } if (v.k === 'pirogue') continue; if (!v.feu) { v.feu = v.m.fly && !v.air ? .05 : v.m.char ? 2.5 : v.hp < -40 ? .15 : 3.2 + random() * 2; if (v === p.veh) X.toast('Ça brûle ! Sors vite !', 3); }
    v.feu -= dt; if (v.m.fly && v.air) v.feu = 1; const d = hypot(v.x - p.x, v.z - p.z); if (d < 130 && random() < dt * 26) { const w = v.local([(random() - .5) * v.m.w, .9, v.m.len[1] * (.2 + random() * .5)], V); X.puff(w.x, w.y, w.z, random() < .6 ? { col: '#ff9a3a', add: true, g0: .4, g1: 1.3, d: .45, a: .8, v: 1.6 } : { col: '#2b2826', g0: .5, g1: 2.4, d: 1.5, a: .5, v: 1.8 }); }
    if (v.feu <= 0) { const etait = v === p.veh, val = (v.s.prix || 45000) * .05 + 1500; v.epave = 26; v.feu = 0; v.driver = v.pass = -1; v.ai = null; v.siren = 0; v.parked = true; if (etait) { X.eject(v); G.hurtPlayer(130, 0, 1, 'choc'); } boom(v.x, v.y + .6, v.z, v.m.fly ? 10 : v.moto ? 5 : 7.5, v.moto ? 90 : 190, v.moi || etait ? 'p' : 'feu', v); if (v.moi || etait) gagne(val, v.x, v.y + 3.2, v.z); v.vy = 0; if (!v.m.fly) v.pp += 2.2; if (v.mine) X.perdu(v); } }
}

// ------------------------------------------------------------------ projectiles
function lance(kind, o, d, vit, by = 'p', dmg = 240, R = 7.5) { const geo = { roquette: GEO.roquette, obus: GEO.obus }[kind] || GEO[ARMES[kind].geo]; const m = libre[kind].pop() || new T.Mesh(geo, X.mat); m.visible = true; m.position.copy(o); m.scale.setScalar(kind === 'obus' ? 1.6 : 1); X.scene.add(m); proj.push({ m, kind, v: d.clone().multiplyScalar(vit), t: 0, by, dmg, R, reb: kind === 'grenade' || kind === 'citron' }); }
export function projectiles(dt) {
  for (let i = proj.length - 1; i >= 0; i--) { const o = proj[i], m = o.m; o.t += dt; let fini = false; const reb = o.reb; o.v.y -= (reb ? 11 : o.kind === 'obus' ? 3 : 1.2) * dt; const L = o.v.length() * dt; V2.copy(o.v).normalize();
    if (reb) { const x = m.position.x, z = m.position.z; m.position.addScaledVector(o.v, dt); V.copy(m.position); const h = W.collide(V, .08, m.position.y); if (h) { m.position.x = V.x; m.position.z = V.z; const vn = o.v.x * h.x + o.v.z * h.z; o.v.x -= vn * h.x * 1.5; o.v.z -= vn * h.z * 1.5; } const s = max(W.floorY(m.position.x, m.position.z), W.groundH(m.position.x, m.position.z)) + .05; if (m.position.y < s) { m.position.y = s; o.v.y = abs(o.v.y) * .38; o.v.x *= .62; o.v.z *= .62; if (o.v.y > .8) Son.jouer.pas(1); } m.rotation.x += dt * 9 * min(1, o.v.length()); m.rotation.z += dt * 5; void x; void z; fini = o.t > 2.4; }
    else { const r = X.target(m.position, V2, L + .1); m.quaternion.setFromUnitVectors(Z, V2); const tr = o.par && r.who === o.par ? L + 1 : r.t; if (tr <= L + .05) { m.position.addScaledVector(V2, max(0, tr - .15)); fini = true; } else m.position.addScaledVector(V2, L); if (o.kind === 'roquette') X.puff(m.position.x, m.position.y, m.position.z, { n: 2, col: '#d9d4cc', g0: .18, g1: 1.1, d: .9, a: .45, v: .5 }); if (o.by !== 'p' && hypot(m.position.x - p.x, m.position.y - p.y - 1, m.position.z - p.z) < 1.4) fini = true; if (o.t > 6) fini = true; if (m.position.y < W.WATER - .3 && W.isWater(m.position.x, m.position.z)) fini = true; }
    if (fini) { boom(m.position.x, max(m.position.y, -30), m.position.z, o.R, o.dmg, o.by); m.visible = false; X.scene.remove(m); libre[o.kind].push(m); proj.splice(i, 1); } }
}
/** Tir du canon du char : l'obus part de la bouche. */
export function canon(v) { if ((v.rech || 0) > 0) return; v.rech = 1.7; v.recul = 1; const a = v.yaw + v.ty, c = cos(v.tp), d = V3.set(sin(a) * c, -sin(v.tp), cos(a) * c), t = v.m.tourelle, k = v.m.canon, B = v.local([t[0] + sin(v.ty) * (k[2] + v.m.bouche * c), t[1] + k[1] - sin(v.tp) * v.m.bouche, t[2] + cos(v.ty) * (k[2] + v.m.bouche * c)], new T.Vector3()); lance('obus', B, d.clone(), 95, 'p', 420, 8.5); proj[proj.length - 1].par = v; Son.jouer.canon(); X.C.shake = max(X.C.shake, .55); v.pp -= .55; X.fx.flash.position.copy(B); X.fx.flash.intensity = 120; X.puff(B.x, B.y, B.z, { n: 4, col: '#ffc46a', add: true, g0: .8, g1: 2.4, d: .16, a: 1, v: 3 }); X.puff(B.x, B.y, B.z, { n: 6, col: '#c9c2b8', g0: .5, g1: 3, d: 1.2, a: .4, v: 4 }); X.puff(v.x, .3, v.z, { n: 6, col: '#c9ad86', g0: 1, g1: 4, d: 1, a: .35, v: 6 }); G.crowd.noise(v.x, v.z, 60); G.crime(10); }

// ------------------------------------------------------------------ police volante et promeneurs
let ph = null, phT = 6;
function police(dt) {
  const vole = p.veh?.m.fly && p.veh.air; phT -= dt; if (!ph && (p.alert >= 3 || p.alert >= 2 && vole) && phT < 0 && !p.inside && !p.espace) { const a = random() * 6.28; ph = G.garage.add('heli', p.x + sin(a) * 190, p.z + cos(a) * 190, a + PI, '#2a4f9a'); ph.y = 40; ph.air = 1; ph.tr = 1; ph.driver = ph.pass = G.garage.R.pol[0]; ph.ai = { cop: true, air: 1, t: 0, tir: 3 }; X.toast('Hélicoptère de police !', 2.4); phT = 45; }
  if (ph && (ph.epave || !G.garage.list.includes(ph))) { ph = null; phT = 30; }
}
function heliPolice(v, dt) {
  const A = v.ai, d = hypot(p.x - v.x, p.z - v.z); if (v.hp <= 0) return heli(v, dt, 0, 1, 0, true); A.t += dt; const part = p.alert < 2 || A.t > 42 || p.ko; if (part && d > 230) { G.garage.remove(v); ph = null; phT = 24; return; }
  const vole = p.veh?.air, tx = part ? v.x * 2 - p.x : p.x + sin(G.t * .23) * 24, tz = part ? v.z * 2 - p.z : p.z + cos(G.t * .23) * 24, al = wrap(atan2(tx - v.x, tz - v.z) - v.yaw), e = hypot(tx - v.x, tz - v.z), alt = (vole ? p.y + 6 : max(0, W.floorY(p.x, p.z)) + 24); v.siren = p.alert ? 1 : 0;
  heli(v, dt, abs(al) < 1.1 ? cl(e / 40, 0, 1) : 0, cl(al * 1.4, -1, 1), cl((alt - v.y) * .12, -1, 1), true); if (vole && d < 60) { v.vx += (p.x - v.x) * .1 * dt; v.vz += (p.z - v.z) * .1 * dt; }
  if (!part && d < 75 && !p.ko && !p.swim && (A.tir -= dt) < 0) { A.tir = A.raf > 0 ? .16 : 2.4 + random() * 1.8; A.raf = A.raf > 0 ? A.raf - 1 : 5; V.set(v.x, v.y + .6, v.z); V2.set(p.x + (random() - .5) * 2.6, p.y + 1, p.z + (random() - .5) * 2.6); const libreV = W.ray(V, V3.copy(V2).sub(V).normalize(), V.distanceTo(V2)) > V.distanceTo(V2) - 1; if (libreV) { X.tracer(V.clone(), V2.clone()); Son.jouer.mitraillette(cl(1 - d / 110) * .6); if (random() < (p.veh ? .4 : .26) - (p.speed > 5 ? .1 : 0)) { G.hurtPlayer(6, 0, 0, 'balle'); if (p.veh) p.veh.hp -= 4; } else X.puff(V2.x, max(W.floorY(V2.x, V2.z), W.WATER) + .1, V2.z, { n: 1, g0: .1, g1: .6, d: .5, a: .5 }); } }
}
function balade(v, dt) { const A = v.ai; if (A.scare > 0) A.scare -= dt; A.a += dt * .28; const tx = A.cx + sin(A.a) * A.R * 1.6, tz = A.cz + cos(A.a) * A.R * .6, al = wrap(atan2(tx - v.x, tz - v.z) - v.yaw); if (hypot(v.x - p.x, v.z - p.z) > 330) return; v.step(dt, A.scare > 0 ? 1 : .62, cl(al * 1.6, -1, 1), false); if (random() < dt * 10 && abs(v.v) > 4) { const w = v.local([0, 0, -1.7], V); X.puff(w.x, W.WATER + .1, w.z, { col: '#eaf5f5', g0: .2, g1: 1.3, d: .8, a: .35, v: .8 }); } }

// ------------------------------------------------------------------ fusée Space B
export const F = { st: 'sol', t: 0, y: 0, vy: 0 };
function fuseeInit() { F.m = new T.Mesh(GEO.fusee, X.mat); F.m.castShadow = true; F.m.position.set(PAD[0], 0, PAD[1]); X.scene.add(F.m); F.feu = new T.PointLight('#ffb060', 0, 120, 1.3); X.scene.add(F.feu);
  // espace : système solaire (espace.js), vaisseau et capsules
  Espace.creer(F, X); const s = F.espace; F.nef = new T.Group(); const n = new T.Mesh(GEO.fusee, X.mat); n.rotation.x = PI / 2; n.position.z = -18; F.nef.add(n); s.add(F.nef); F.caps = []; const cg = new T.IcosahedronGeometry(3.2, 1), cm = new T.MeshStandardMaterial({ color: '#ffc445', emissive: '#c97a10', emissiveIntensity: .9, metalness: .8, roughness: .25 }); for (let i = 0; i < 8; i++) { const o = new T.Mesh(cg, cm); s.add(o); F.caps.push(o); } }
/** Saut depuis l'orbite : combinaison, casque, puis chute vers Cotonou. */
export function sautEspace() { if (F.st !== 'espace' || G.fading) return; X.fade(() => { F.st = 'sol'; F.y = 0; F.vy = 0; F.m.position.y = 0; F.feu.intensity = 0; const L = G.save.look; X.dress({ ...L, outfit: 'plongee', top: '#eceef0', bottom: '#c3c8cd', accent: '#17834a', over: null, hat: null, shoes: 'baskets', shoeColor: '#eceef0' }); X.saut.sauter(-900, 1500, -20, { espace: 1, vy: -95, vx: 24, yaw: 1.57 }); }, .6); }
export function fuseeAction() { const d = hypot(p.x - PAD[0], p.z - PAD[1]); if (F.st === 'espace') return ['Revenir à Cotonou', retour]; return F.st === 'sol' && !p.veh && d < 15 ? ['Embarquer dans Space B', embarque] : null; }
function embarque() { if (p.alert > 1) return X.toast('Impossible, la police est là.'); F.st = 'compte'; F.t = 0; p.espace = 1; Espace.charge(); p.h.root.visible = false; X.C.yaw = PI * .75; X.C.pitch = -.05; X.C.init = 0; G.save.vols = (G.save.vols || 0) + 1; }
function retour() { X.fade(() => { F.st = 'descente'; F.t = 0; F.y = 520; X.C.pitch = -.2; X.C.init = 0; }, .5); }
/** Étapes du vol : compte à rebours, décollage, espace, retour. */
export function fusee(dt) {
  if (F.st === 'sol') { F.feu.intensity = 0; return; } F.t += dt; p.vx = p.vz = 0; p.speed = 0; const grand = X.$('#compte');
  if (F.st === 'compte') { const n = 5 - floor(F.t); if (n !== F.n) { F.n = n; if (n > 0) { grand.textContent = n; Son.jouer.bip(); } else { grand.textContent = ''; F.st = 'monte'; F.t = 0; F.vy = 0; Son.jouer.fusee(); } } if (F.t > 2.5) X.C.shake = max(X.C.shake, .15); }
  if (F.st === 'monte') { F.vy += (3 + F.t * 2.4) * dt; F.y += F.vy * dt; X.C.shake = max(X.C.shake, .42 * cl(1 - F.t / 14)); if (F.y > 700 && !F.fin) { F.fin = 1; X.fade(() => { F.st = 'espace'; F.t = 0; F.fin = 0; F.nef.position.set(0, 0, 0); F.nef.rotation.set(0, 0, 0); F.v = 26; F.yaw = 0; F.pit = 0; X.C.yaw = 0; X.C.pitch = .12; F.caps.forEach((o, i) => { o.visible = true; const a = i * .8; o.position.set(sin(a) * 90 * (1 + i * .15), 20 + sin(i * 2.1) * 34, 130 + i * 62); }); X.toast('Bienvenue dans l’espace. Accélère pour t’éloigner de la Terre et voir le système solaire.', 7); G.gagne(G.save.vols === 1 ? 50000 : 5000, 0, 0, 0); }, .6); } }
  if (F.st === 'descente') { const sol = 0, v = 9 + max(0, F.y - 20) * .42; F.y = max(sol, F.y - min(95, v) * dt); if (F.y < 60) X.C.shake = max(X.C.shake, .3); if (F.y <= .05) { F.y = 0; F.st = 'sol'; F.vy = 0; p.espace = 0; p.h.root.visible = true; Object.assign(p, { x: PAD[0] + 2, z: PAD[1] + 16, yaw: PI }); p.y = W.floorY(p.x, p.z); X.C.init = 0; X.toast('Retour sur Terre. Belle mission !', 4); } }
  if (F.st === 'espace') { Espace.vol(dt); for (const o of F.caps) if (o.visible) { o.rotation.y += dt; o.rotation.x += dt * .7; if (o.position.distanceTo(F.nef.position) < 15) { o.visible = false; X.money(5000); X.toast('Capsule récupérée : +5 000 F', 1.6); } } p.x = PAD[0]; p.z = PAD[1]; return; }
  F.m.position.y = F.y; p.x = PAD[0]; p.z = PAD[1]; p.y = F.y; const feu = F.st === 'monte' ? 1 : F.st === 'descente' && F.y < 260 ? 1 : F.t > 3.6 && F.st === 'compte' ? .5 : 0; F.feu.position.set(PAD[0], F.y + 1, PAD[1]); F.feu.intensity = feu * (700 + random() * 300);
  if (feu) { for (let i = 0; i < 2; i++) { const a = random() * 6.28; X.puff(PAD[0] + sin(a) * 1.6, F.y + .4, PAD[1] + cos(a) * 1.6, { col: random() < .5 ? '#fff0c0' : '#ff9a3a', add: true, g0: 2.4, g1: 1, d: .3, a: 1, v: 3 }); } if (F.y < 60) { const a = random() * 6.28; X.puff(PAD[0] + sin(a) * 6, 1, PAD[1] + cos(a) * 6, { n: 2, col: '#e9e4dc', g0: 2.5, g1: 11, d: 2.6, a: .55, v: 16 }); } }
}
export function fuseeCam(cam, C, dt) { // caméra des vols
  if (F.st === 'espace') { cam.up.set(0, 1, 0); const a = C.yaw + F.yaw, q = C.pitch; V.set(sin(a) * cos(q), -sin(q), cos(a) * cos(q)); V2.copy(F.nef.position); cam.position.copy(V2).addScaledVector(V, -46); cam.position.y += 6; cam.lookAt(V2); cam.fov = 56; cam.updateMatrixWorld(); Espace.image(cam); } else { const h = F.y + 16, d = 44 + min(60, F.y * .16); C.pos.set(PAD[0] - sin(C.yaw) * d * cos(C.pitch), max(1.4, h + sin(C.pitch) * d), PAD[1] - cos(C.yaw) * d * cos(C.pitch)); if (F.st === 'monte' && F.y < 90) C.pos.y = max(1.4, 3 + F.y * .35); const s = C.shake * C.shake * .7; cam.position.copy(C.pos); cam.position.x += sin(G.t * 47) * s; cam.position.y += sin(G.t * 53) * s; cam.lookAt(PAD[0], h, PAD[1]); cam.fov = 58; } cam.updateProjectionMatrix(); }
export function actions(dt) { projectiles(dt); vehicules(dt); police(dt); if (F.st !== 'sol') fusee(dt); const v = p.veh; if (v?.m.char) { v.rech = max(0, (v.rech || 0) - dt); v.recul = (v.recul || 0) * exp(-6 * dt); } for (const h of G.humans) if (h.vh) { h.y += h.vh * dt; h.vh -= 13 * dt; if (h.y <= W.floorY(h.x, h.z)) h.vh = 0; } }
