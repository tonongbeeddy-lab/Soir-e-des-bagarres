// Scènes filmées du mode histoire : ouverture, reprise d'un chapitre, et plan qui montre le but avant de rendre la main.
import * as T from 'three';
import * as Voix from './voix.js';
import * as W from './monde.js';
import { INTRO, POURSUITE } from './histoire.js';
import { bandit, range } from './poursuite.js';
import { PERSOS } from './missions.js';
import { PERSOS_H } from './histoire.js';
const { sin, cos, hypot, atan2, PI, min, max } = Math; let X, G, p, S = null;
const sm = t => (t = min(1, max(0, t)), t * t * (3 - 2 * t)), mix = (a, b, k) => a + (b - a) * k, dur = l => 1.3 + l[2].length * .062;
export const installe = ctx => { X = ctx; G = X.G; p = G.p; X.$('#passer').addEventListener('click', e => { e.stopPropagation(); passe(); }); };
export const actif = () => !!S;

/** Joue une suite de plans. Un plan : { d, l, va(), vie(t, k, dt), cam(k, t) → [x, y, z, visée x, y, z, angle] }. */
export function joue(plans, fin) { S = { plans, i: -1, fin, t: 0 }; G.cine = S; document.body.classList.add('cine', 'film'); document.exitPointerLock?.(); X.$('#qui').textContent = X.$('#dit').textContent = ''; p.aimT = 0; suivant(); }
export function suivant() {
  if (!S || S.i >= 0 && S.t < .35) return; S.plans[S.i]?.sort?.(); if (++S.i >= S.plans.length) return termine(); const P = S.plans[S.i]; S.t = 0; P.va?.(); const l = P.l, v = l ? Voix.dire(l[3]) : (Voix.tais(), 0);
  S.d = l ? max(P.d || 0, v ? v + .35 : dur(l)) : P.d; X.$('#qui').textContent = l ? l[0] === 'moi' ? 'Toi' : l[4] || (PERSOS[l[0]] || PERSOS_H[l[0]]).nom : ''; X.$('#dit').textContent = l ? l[2] : P.texte || ''; const h = P.qui?.(); if (h && l) { h.emote(l[1], 0, 1); h.talk = v || dur(l) - .6; h.play('parle', true, 5); } X.C.init = 0;
}
export function passe() { if (!S) return; S.plans[S.i]?.sort?.(); for (const P of S.plans) P.fin?.(); termine(1); }
function termine(saute) { const f = S.fin; Voix.tais(); S = null; G.cine = null; document.body.classList.remove('cine', 'film'); const C = X.C; C.init = 0; C.real = null; C.idle = 0; C.yaw = p.yaw; C.pitch = .1; G.inp.lx = G.inp.ly = 0; f?.(saute); }
export function vie(dt) { if (!S) return; S.t += dt; const P = S.plans[S.i]; P.vie?.(S.t, min(1, S.t / S.d), dt); if (S.t > S.d) suivant(); }
export function camera(cam) {
  const P = S.plans[S.i], [x, y, z, a, b, c, f] = P.cam(min(1, S.t / S.d), S.t), port = cam.aspect < .8; cam.position.set(x, max(y, max(W.floorY(x, z), W.WATER) + .3), z); cam.lookAt(a, b, c); cam.fov = port ? min(78, f * 1.45) : f; cam.updateProjectionMatrix(); X.C.pos.copy(cam.position);
}

// ------------------------------------------------------------------ l'ouverture
const tete = (h, F, R, U = 1.6) => [h.x + sin(h.yaw) * F + cos(h.yaw) * R, h.y + U, h.z + cos(h.yaw) * F - sin(h.yaw) * R];
export function ouverture(fin) {
  const L = INTRO, garde = {}; let zem, avion, baron, houeto, gardes = [], B = [];
  const place = (x, z, yaw = 0, vu = true) => { Object.assign(p, { x, z, yaw, vx: 0, vz: 0, vy: 0, speed: 0 }); p.y = W.floorY(x, z); p.h.root.visible = vu; };
  const gros = (h, o, s) => k => { const t = h().h ? h() : h(), c = tete(t, 1.5 - .12 * k, .5 * s, 1.62); return [...c, t.x + cos(t.yaw) * .12 * s, t.y + 1.56, t.z - sin(t.yaw) * .12 * s, 32]; };
  // le Baron et le commissaire attendent au port ; ils sont préparés d'avance pour éviter tout à-coup
  const port = () => { place(219, 199, 0, false); baron = X.perso('boss', 217, 195, .5); houeto = X.perso('commissaire', 218.1, 197, .5 + PI); for (const h of [baron, houeto]) h.root.visible = true; baron.play('hanches', true); [[214.2, 193.6, .4], [219.8, 192.6, .2]].forEach(([x, z, r], i) => { const h = gardes[i] ||= G.crowd.wrap(new X.Human(X.randomLook('gang'), { lod: 1, size: 512 }), 'perso'); h.lock = 1; G.crowd.place(h, x, z, r); h.st = 'pose'; h.cd = 1e9; h.look2 = 1; h.emote('colere', 0, .6); h.play('bras', true); }); for (const h of [baron, houeto]) h.look2 = 1; baron.look = houeto._f ||= new T.Vector3(); houeto.look = baron._f ||= new T.Vector3(); };
  const face = () => { for (const h of [baron, houeto]) { h.yaw = h === baron ? atan2(houeto.x - baron.x, houeto.z - baron.z) : atan2(baron.x - houeto.x, baron.z - houeto.z); h.b.head.getWorldPosition(h._f); } };
  const tais = h => () => h()?.play('parle', false, 5);
  const plans = [
    { d: 6.5, l: L[0], va: () => { G.h = 17.1; place(-3, 176, PI, false); }, cam: k => [mix(-78, -34, sm(k)), mix(32, 12, sm(k)), mix(326, 262, sm(k)), mix(10, 0, k), mix(6, 12, k), 190, 46] },
    { d: 6, l: L[1], va: () => { place(-800, -372, 0, false); avion = G.garage.list.find(v => v.k === 'ligne' && !v.mine && !v.ai); if (avion) { garde.a = [avion.x, avion.y, avion.z, avion.yaw]; avion.train = 1; } }, vie: t => { if (!avion) return; const x = -1010 + t * 44, sol = .1, y = sol + max(0, 26 * (1 - t / 4.2)) ** 1.05; Object.assign(avion, { x, y, z: -396, yaw: PI / 2, pitch: y > sol + .4 ? -.07 : 0, roll: sin(t * 1.3) * .02 * (y > 1 ? 1 : 0), vx: 0, vz: 0, v: 0 }); }, cam: (k, t) => { const x = avion?.x ?? -800; return [mix(-830, -800, k), 2.4, -352, x + 6, (avion?.y || 0) + 4, -396, 44]; }, sort: () => { if (avion) { [avion.x, avion.y, avion.z, avion.yaw] = garde.a; avion.pitch = avion.roll = 0; } } },
    { d: 4.2, l: L[2], va: port, vie: face, cam: k => [mix(222.8, 220.7, sm(k)), mix(2.1, 1.6, sm(k)), mix(192.6, 193.9, sm(k)), 217.5, 1.25, 196, 42], qui: () => houeto, sort: tais(() => houeto) },
    { l: L[3], vie: face, cam: gros(() => baron, 0, 1), qui: () => baron, sort: tais(() => baron) },
    { l: L[4], vie: face, cam: gros(() => baron, 0, -1), qui: () => baron, sort: tais(() => baron) },
    { d: 1.6, l: L[5], vie: face, cam: gros(() => houeto, 0, 1), qui: () => houeto, sort: () => { for (const h of [baron, houeto, ...gardes]) { h.play('parle', false); h.look2 = 0; h.look = null; X.hide(h); } } },
    { d: 7, l: L[6], va: () => { G.h = 17.6; place(-78, 154.7, PI / 2); zem = G.garage.add('zem', -78, 154.7, PI / 2); zem.driver = G.garage.R.zem[0]; zem.keep = 1; G.zemI = zem; p.h.play('passager', true, 99); p.h.sitY = 0; p.h.emote('neutre', 0, 1); const l = G.garage.list; for (let i = l.length - 1; i >= 0; i--) { const v = l[i]; if (v.ai && !v.ai.air && !v.ai.mer && v.z > 149 && v.z < 160 && v.x > -140 && v.x < 25) l.splice(i, 1); } },
      vie: (t, k) => { const u = min(1, t / 6.6), s = u < .7 ? u * 1.176 : 1 - (1 - u) ** 2 * 1.96, x = mix(-78, -15, s), v = u < .7 ? 11 : 11 * (1 - u) / .3; pose(zem, x, 154.7 + 3 * sm((x + 40) / 24), v); zem.spin += v * .016 / .3; }, cam: (k, t) => { const a = mix(.75, 2.2, sm(k)); return [zem.x + 3.9 * cos(a), zem.y + 1.5, zem.z - 3.6 * sin(a) + (k > .8 ? 0 : 0), zem.x - .15, zem.y + 1.12, zem.z, 42]; } },
    { d: 2.4, l: L[7], va: () => { pose(zem, -15, 157.7, 0); }, vie: () => pose(zem, -15, 157.7, 0), cam: k => [-12.6, 1.6, 155.6 - k * .2, -15.2, 1.3, 157.7, 40], sort: () => descend() },
    // les hommes du Baron le reconnaissent, tirent, et la moto prend feu : il n'a plus qu'à courir
    { d: 3.4, l: POURSUITE.bandit, va: () => { G.h = 17.8; descend(); p.yaw = -1.2; B = [[7, 151.6], [9.1, 153.6], [8.6, 149.9], [10.8, 151.8]].map(([x, z], i) => bandit(i, x, z, -1.4)); B[0].play('telephone', true, 99); }, vie: (t, k) => { if (t > .9) B[0].play('telephone', false, 9); if (t > 1.1) for (const h of B) h.play('pistolet', true, 7); }, cam: k => [mix(4.0, 4.7, sm(k)), 1.62, mix(153.3, 152.7, sm(k)), 7.3, 1.5, 151.7, 40], qui: () => B[0], sort: () => B[0]?.play('parle', false, 5) },
    { d: 2.6, l: POURSUITE.moi, va: () => { p.yaw = 1.75; }, cam: k => { const t = { x: p.x, y: p.y, z: p.z, yaw: p.yaw }; return [...tete(t, 1.55 - .15 * k, -.5, 1.6), p.x + .05, p.y + 1.55, p.z, 34]; }, qui: () => p.h, sort: () => p.h.play('parle', false, 5) },
    { d: 3.3, va: () => { G.chemin = { i: 0, P: [[-19, 157.6], [-60, 154.5]] }; p.yaw = -1.3; B.forEach((h, i) => { h.tirs = .15 + i * .16; }); }, vie: (t, k, dt) => { marche(dt, t < .35 ? 3.5 : 6.4); for (const h of B) { h.play('pistolet', true, 9); if ((h.tirs -= dt) < 0) { h.tirs = .5; h.recoil = 1; const x = zem.x - h.x, z = zem.z - h.z, d = hypot(x, z); G.enemyShot(h, false, x / d, z / d); if (t > .5) X.puff(zem.x, zem.y + .7, zem.z, { n: 3, col: '#ffcf7a', add: true, g0: .1, g1: .4, d: .2, a: 1 }); } } if (t > .9 && zem.hp > 0) { zem.hp = -5; zem.feu = 5.2; } }, cam: k => [min(-20.5, p.x - mix(5.6, 4.2, k)), 1.35, p.z + 1.9 - k * 3.2, p.x + 2.2, 1.2, p.z - .3, 50] },
  ];
  function pose(v, x, z, vit) { const dx = x - v.x, dz = z - v.z; if (hypot(dx, dz) > .002 && vit > .4) v.yaw = atan2(dx, dz); v.x = x; v.z = z; v.y = W.floorY(x, z); v.vx = v.vz = 0; v.v = 0; const c = v.local(v.m.seat2); p.x = c.x; p.y = c.y; p.z = c.z; p.yaw = v.yaw; p.speed = 0; }
  function descend() { if (p.h.sitY == null) return; p.h.sitY = null; p.h.play('passager', false, 14); place(-14.6, 159.6, .8); if (zem) { zem.driver = -1; zem.x = -15; zem.z = 157.7; zem.v = 0; zem.vx = zem.vz = 0; zem.parked = true; zem.y = W.floorY(-15, 157.7); } }
  joue(plans, () => { // on arrive ici à la fin ou en passant la scène : tout doit être en place
    for (const h of [baron, houeto, ...gardes]) if (h) { h.look2 = 0; h.look = null; h.play('parle', false); X.hide(h); } if (avion && garde.a) { [avion.x, avion.y, avion.z, avion.yaw] = garde.a; avion.pitch = avion.roll = 0; }
    G.h = 17.8; if (!zem) zem = G.garage.add('zem', -15, 157.7, PI / 2); zem.keep = 0; if (zem.hp > 0) { zem.hp = -5; zem.feu = 4; } G.zemI = null; p.h.sitY = 0; descend(); p.h.layers.passager && (p.h.layers.passager.w = 0); place(-36, 155.5, -PI / 2); p.h.play('parle', false); p.h.emote('peur', 0, .8); G.chemin = null; range(); fin();
  });
}

// avance le héros le long de G.chemin.P pendant un plan
function marche(dt, vit) { const c = G.chemin, q = c.P[c.i]; if (!q) { p.speed = 0; return; } const dx = q[0] - p.x, dz = q[1] - p.z, d = hypot(dx, dz); if (d < .15) { c.i++; return; } const y = atan2(dx, dz), e = atan2(sin(y - p.yaw), cos(y - p.yaw)); p.yaw += e * (1 - Math.exp(-6 * dt)); p.x += dx / d * vit * dt; p.z += dz / d * vit * dt; p.y = X.damp(p.y, W.floorY(p.x, p.z), 14, dt); p.speed = vit; }

/** Fin de la poursuite : plaqué contre le mur, il laisse passer les bandits, puis rejoint Afi. */
export function cachette(at, l, fin) {
  const [ax, az, ar] = at, fx = sin(ar), fz = cos(ar); let B = [], afi; const va = (x, z, yaw) => { Object.assign(p, { x, z, yaw, vx: 0, vz: 0, vy: 0, speed: 0 }); p.y = W.floorY(x, z); p.h.root.visible = true; };
  joue([
    { d: 3.6, l, va: () => { va(-165.6, 121.5, .5); p.h.emote('peur', 0, .9); B = [[-159.5, 139], [-156, 141], [-153.5, 139.6], [-150.5, 141.4]].map(([x, z], i) => { const h = bandit(i, x, z, -PI / 2); if (i) { h.kind = 'perso'; h.fige = 0; h.st = 'va'; h.to = [-190 - i, z]; h.pace2 = 5.4; } return h; }); }, vie: t => { B[0].yaw = -PI / 2 + sm((t - .4) / .8) * 1.9 - sm((t - 2) / .8) * 1.2; }, cam: k => [mix(-164.2, -163.8, k), 1.75, mix(117.4, 118.2, sm(k)), mix(-161.2, -160.6, k), 1.25, 139, 38], qui: () => B[0], sort: () => { B[0]?.play('parle', false, 5); for (const h of B) h.kind = 'gang'; range(); } },
    { d: 5, l: INTRO[8], va: () => { afi = X.perso('afi', ...at); afi.emote('joie', 0, .9); va(-163.4, 116, 2.8); p.h.emote('joie', 0, .7); G.chemin = { i: 0, P: [[-161.6, 111], [ax + fx * 3 - .3, az + fz * 3], [ax + fx * 1.6, az + fz * 1.6]] }; }, vie: (t, k, dt) => marche(dt, t < 1 ? 1.2 : 2.3), cam: k => [mix(p.x - sin(p.yaw) * 2.9, ax + 2.6, sm(k * 1.1 - .1)), p.y + 1.6, mix(p.z - cos(p.yaw) * 2.9, az + fz * 3.4, sm(k * 1.1 - .1)), mix(p.x, ax, .5 + k * .2), 1.35, mix(p.z, az, .5 + k * .2), 44] },
  ], () => { for (const h of B) h.kind = 'gang'; X.perso('afi', ...at); va(ax + fx * 1.6, az + fz * 1.6, ar + PI); p.h.emote('neutre'); G.chemin = null; fin(); });
}

// ------------------------------------------------------------------ montrer le but
/** La caméra s'envole de derrière le joueur jusque devant le but (r : côté d'où on le voit), puis revient à lui. */
export function montre(x, z, r, texte, fin, titre, D = 11) {
  const dx = x - p.x, dz = z - p.z, d = hypot(dx, dz) || 1, ux = dx / d, uz = dz / d, haut = min(60, 10 + d * .16), y = W.floorY(x, z); let m = 0, ex = x, ez = z; for (const e of [.35, -.35, .8, -.8, 0, 1.3, -1.3]) { const s = sin(r + e), c = cos(r + e), l = min(D, W.ray(new T.Vector3(x, y + 2.4, z), new T.Vector3(s, .1, c).normalize(), 12) - .7); if (l > m + .5) { m = l; ex = x + s * l; ez = z + c * l; } } p.yaw = atan2(dx, dz);
  if (titre) X.carte(...titre); const pas = () => { p.speed = 0; };
  joue([{ d: 5, texte, vie: pas, cam: k => { const a = sm(k / .62), v = sm(k / .45); return [mix(p.x - ux * 3.2, ex, a), mix(p.y + 1.7, y + 1.6 + m * .16, a) + haut * sin(PI * a), mix(p.z - uz * 3.2, ez, a), mix(p.x + ux * 8, x, v), mix(p.y + 1.4, y + 1.2 + m * .09, v), mix(p.z + uz * 8, z, v), 52]; } }], fin);
}
