// Véhicules (conduite, circulation), passants et police.
import * as T from 'three';
import { GEO, META, Lot, packMat, U } from './pack.js';
import { RX, RZ, STAR, WATER, floorY, groundH, isWater, collide, ray, roadW, blocks, mat4, addPole, World } from './monde.js';
import { Human, randomLook, baked, SKINS } from './humains.js';

const { sin, cos, abs, hypot, min, max, PI, atan2, exp, random, sign, floor } = Math;
export const cl = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, damp = (a, b, k, dt) => a + (b - a) * (1 - exp(-k * dt)), wrap = a => { a = (a + PI) % (2 * PI); return a < 0 ? a + PI : a - PI; };
const pick = a => a[random() * a.length | 0], V = new T.Vector3(), V2 = new T.Vector3(), Q = new T.Quaternion(), QX = new T.Quaternion(), E = new T.Euler(), M = new T.Matrix4(), M2 = new T.Matrix4(), M3 = new T.Matrix4(), ONE = new T.Vector3(1, 1, 1), C = new T.Color();

export const SPEC = {
  berline: { nom: 'Berline Agbé', v: 38, a: 7, grip: 10, hp: 100, m: 1 }, coupe: { nom: 'Coupé Panthère', v: 56, a: 12, grip: 12, hp: 100, m: 1 }, quatre: { nom: '4x4 Atacora', v: 42, a: 7.5, grip: 9.5, hp: 140, m: 1.4 }, pickup: { nom: 'Pick-up Zogbo', v: 38, a: 6.5, grip: 8.5, hp: 140, m: 1.3 },
  minibus: { nom: 'Taxi-brousse', v: 32, a: 5, grip: 8, hp: 130, m: 1.5 }, camion: { nom: 'Camion du Port', v: 27, a: 3.8, grip: 8, hp: 220, m: 3 }, police: { nom: 'Patrouille', v: 47, a: 9.5, grip: 11, hp: 150, m: 1.4 }, zem: { nom: 'Zémidjan', v: 31, a: 8.5, grip: 14, hp: 60, m: .3 }, pirogue: { nom: 'Pirogue', v: 8.5, a: 2.6, grip: 1.6, hp: 90, m: .5 },
};
const COL = { berline: ['#d9d9d6', '#2b3138', '#7f1d1d', '#23405f', '#b8a16a', '#8a8d90'], coupe: ['#b01f1f', '#141416', '#d9a514', '#e8e6df', '#175c4c'], quatre: ['#1c2126', '#d8d6cf', '#5b3a22', '#33475a'], pickup: ['#c9c6bb', '#6b1f1a', '#2f4a36', '#d8a33a'], minibus: ['#e2b32c', '#d9d6cb', '#3f6f9a', '#357a52'], camion: ['#b5442e', '#2a5f8c', '#c9a13a'], police: ['#ffffff'], zem: ['#a81d1d', '#1b1c20', '#1e4f8a', '#2e6b3c'], pirogue: ['#8b6a45', '#5d7f8a', '#9c4a32'] };
const lin = h => { C.set(h); return [C.r, C.g, C.b]; };

export class Veh {
  constructor(k, x, z, yaw, col) { this.k = k; this.m = META[k]; this.s = SPEC[k]; this.x = x; this.z = z; this.yaw = yaw; this.vx = this.vz = 0; this.w = 0; this.v = 0; this.steer = 0; this.roll = this.pitch = 0; this.pr = this.pp = 0; this.spin = random() * 6; this.y = floorY(x, z); this.gp = 0; this.gr = 0; this.door = 0; this.doorT = 0; this.brake = 0; this.siren = 0; this.hp = this.s.hp; this.rgb = lin(col || pick(COL[k])); this.driver = -1; this.pass = -1; this.ai = null; this.slip = 0; this.hit = 0; this.parked = false; this.bob = random() * 6; if (this.m.boat) this.y = WATER; }
  get moto() { return !!this.m.moto; } get boat() { return !!this.m.boat; }
  /** Physique : moteur, adhérence limitée (dérapage), transferts de masse, chocs. */
  step(dt, thr, st, hb) {
    const s = this.s, m = this.m, fx = sin(this.yaw), fz = cos(this.yaw); let vf = this.vx * fx + this.vz * fz, vl = this.vx * fz - this.vz * fx; const v0 = vf, L = m.axles ? m.axles[0] - m.axles[1] : 3;
    if (this.hp <= 0) thr = 0; const off = !m.boat && floorY(this.x, this.z) !== 0 && groundH(this.x, this.z) < 0 || (this.z > 168 && !m.boat), vmax = s.v * (off ? .55 : 1);
    this.brake = 0; if (thr > 0) { if (vf < -.3) { vf += 14 * dt * thr; this.brake = 1; } else vf += s.a * thr * max(0, 1 - vf / vmax) * dt; } else if (thr < 0) { if (vf > .6) { vf = max(0, vf + (m.boat ? 2.5 : 15) * thr * dt); this.brake = 1; } else vf += (vf > -6.5 ? s.a * .6 : 0) * thr * dt; }
    if (hb && !m.boat) { vf -= sign(vf) * min(abs(vf), 6.5 * dt); this.brake = 1; } vf -= vf * (m.boat ? .28 : off ? .35 : .06) * dt + sign(vf) * min(abs(vf), (thr ? .0 : .9) * dt);
    this.steer = damp(this.steer, st, 7, dt); const ms = (m.moto ? .62 : m.boat ? .5 : .60) / (1 + abs(vf) * (m.moto ? .085 : .075)), maxLat = s.grip * (off ? .75 : 1);
    const gripK = m.boat ? 1.2 : hb ? 1.5 : 9, dv = vl * (1 - exp(-gripK * dt)), lim = maxLat * (hb ? .55 : 1.15) * dt; vl -= cl(dv, -lim, lim); this.slip = damp(this.slip, abs(vl) + (hb ? abs(vf) * .1 : 0), 12, dt);
    let w = m.boat ? this.steer * (.25 + .10 * abs(vf)) * (thr || abs(vf) > .5 ? 1 : 0) * (vf < -.2 ? -1 : 1) : vf * Math.tan(this.steer * ms) / L; const wl = maxLat * (hb ? 1.7 : 1.05) / max(3, abs(vf)); w = m.boat ? w : cl(w, -wl, wl); this.w = damp(this.w, w, hb ? 5 : 11, dt); this.yaw = wrap(this.yaw + this.w * dt);
    const f2x = sin(this.yaw), f2z = cos(this.yaw); this.vx = f2x * vf + f2z * vl; this.vz = f2z * vf - f2x * vl; this.v = vf; this.x += this.vx * dt; this.z += this.vz * dt;
    // suspension : ressort amorti
    const ax = cl((vf - v0) / dt, -16, 16), ay = vf * this.w; if (m.moto) { this.roll = damp(this.roll, -cl(Math.atan(ay / 9.8) * 1.05, -.82, .82), 9, dt); this.pitch = damp(this.pitch, -ax * .006, 6, dt); } else { this.pr += (ay * .0085 * 90 - this.roll * 90 - this.pr * 11) * dt; this.roll += this.pr * dt; this.pp += (-ax * .0055 * 90 - this.pitch * 90 - this.pp * 10) * dt; this.pitch += this.pp * dt; }
    this.solid(dt); this.ground(dt); this.spin += vf * dt / (m.r || .3);
  }
  solid() {
    this.hit = 0; const m = this.m, fx = sin(this.yaw), fz = cos(this.yaw), r = m.w, a = m.len[1] - r, b = m.len[0] + r;
    for (const o of m.moto ? [.35, -.35] : [a, (a + b) / 2, b]) { V.set(this.x + fx * o, 0, this.z + fz * o); const X = V.x, Z = V.z; let h = collide(V, r, .3); if (m.boat && !isWater(V.x, V.z)) { h = { x: -fx * sign(o || 1), z: -fz * sign(o || 1) }; V.x += h.x * .12; V.z += h.z * .12; }
      if (h) { this.x += V.x - X; this.z += V.z - Z; const vn = this.vx * h.x + this.vz * h.z; if (vn < 0) { const e = m.boat ? 1 : 1.22; this.vx -= vn * h.x * e; this.vz -= vn * h.z * e; this.vx *= .97; this.vz *= .97; const tq = (fz * h.x - fx * h.z) * o; this.yaw += tq * min(.05, -vn * .006); this.hit = max(this.hit, -vn); if (m.boat && vn < -2) this.vx *= .9; } } }
    if (this.hit > 4) this.hp -= (this.hit - 4) * 1.5; if (this.hit > 2) { this.pp += this.hit * .05; this.pr += (random() - .5) * this.hit * .1; }
  }
  ground(dt) {
    const m = this.m; if (m.boat) { this.bob += dt; this.y = damp(this.y, WATER - .12 + sin(this.bob * 1.6) * .035, 8, dt); this.roll = sin(this.bob * 1.1) * .035 - this.steer * .05 * cl(this.v / 4); this.pitch = sin(this.bob * 1.35) * .015 - this.v * .004; return; }
    const fx = sin(this.yaw), fz = cos(this.yaw), h1 = floorY(this.x + fx * m.axles[0], this.z + fz * m.axles[0]), h2 = floorY(this.x + fx * m.axles[1], this.z + fz * m.axles[1]); this.y = damp(this.y, (h1 + h2) / 2, 16, dt); this.gp = damp(this.gp, -atan2(h1 - h2, m.axles[0] - m.axles[1]), 14, dt);
    if (groundH(this.x, this.z) < WATER - .7) { this.vx *= exp(-3 * dt); this.vz *= exp(-3 * dt); this.hp -= 30 * dt; this.wet = 1; }
  }
  mat(o = M) { E.set(this.pitch + this.gp, this.yaw, this.roll, 'YXZ'); return o.compose(V.set(this.x, this.y, this.z), Q.setFromEuler(E), ONE); }
  local(p, o = new T.Vector3()) { return o.set(p[0], p[1], p[2]).applyMatrix4(this.mat()); }
  get doorPos() { const m = this.m, h = m.hinge || [m.w + .15, 0, .3]; return this.local(m.boat ? [m.w + .3, 0, m.seat[2]] : m.moto ? [.62, 0, -.1] : [h[0] + .62, 0, h[2] - .62]); }
}

// ------------------------------------------------------------------ dessin de tous les véhicules (instances)
export class Garage {
  constructor(scene, human) {
    this.list = []; this.lots = {}; const paint = packMat({}), glass = packMat({ glass: true }), N = 26; paint.envMapIntensity = 1.15;
    for (const k of Object.keys(SPEC)) { const l = this.lots[k] = { b: new Lot(GEO[k], paint, N, scene), f: new Lot(GEO[k], paint, N, scene, true, true, true) }; for (const s of ['vitre', 'roue', 'porte', 'porte_vitre', 'fourche']) if (GEO[k + '_' + s]) { l[s] = new Lot(GEO[k + '_' + s], /vitre/.test(s) ? glass : paint, s === 'roue' ? N * 4 : N, scene, s === 'porte' || s === 'fourche'); if (/vitre/.test(s)) l[s].m.renderOrder = 2; } }
    // conducteurs et passagers figés au volant
    const civ = () => { const L = randomLook(); L.hat = L.hat === 'casquette' ? null : L.hat; return L; }; this.riders = [];
    const add = (L, p, n) => { const b = baked(L, p); const m = new T.InstancedMesh(b.geo, b.mat, n); m.frustumCulled = false; m.castShadow = true; m.count = 0; scene.add(m); this.riders.push({ m, k: 0 }); return this.riders.length - 1; };
    this.R = { car: [add(civ(), 'volant', 10), add(civ(), 'volant', 10), add(civ(), 'volant', 10)], pol: [add(randomLook('police'), 'volant', 8)], zem: [add(randomLook('zem'), 'moto', 14), add(randomLook('zem'), 'moto', 14)], pas: [add(civ(), 'passager', 14), add(civ(), 'passager', 14)] };
  }
  add(k, x, z, yaw, col) { const v = new Veh(k, x, z, yaw, col); this.list.push(v); return v; }
  remove(v) { const i = this.list.indexOf(v); if (i >= 0) this.list.splice(i, 1); }
  draw(cx, cz, far) {
    for (const k in this.lots) for (const s in this.lots[k]) this.lots[k][s].begin(); for (const r of this.riders) r.k = 0;
    for (const v of this.list) { const d = hypot(v.x - cx, v.z - cz); if (d > far) continue; const l = this.lots[v.k], m = v.m, B = v.mat(M2), [r, g, b] = v.rgb, aux = v.k === 'police' ? (v.siren ? 1 : 0) + (v.brake ? 1.2 : 0) : v.brake ? 2 : 0, dm = v.hp < v.s.hp * .4 ? .55 : 1;
      if (m.boat) M3.copy(B); (d < 34 ? l.b : l.f).push(B, r * dm, g * dm, b * dm, aux); l.vitre?.push(B, 1, 1, 1, 0);
      if (l.porte) { E.set(0, -v.door * 1.15, 0); M3.compose(V.set(...m.hinge), Q.setFromEuler(E), ONE).premultiply(B); l.porte.push(M3, r * dm, g * dm, b * dm, 0); l.porte_vitre?.push(M3, 1, 1, 1, 0); }
      if (d < 80) { if (m.moto) { Q.setFromEuler(E.set(-.42, 0, 0)); QX.setFromAxisAngle(V.set(0, 1, 0), v.steer * .45); const p = m.steer; M3.makeTranslation(p[0], p[1], p[2]); M.makeRotationFromQuaternion(Q); M3.multiply(M); M.makeRotationFromQuaternion(QX); M3.multiply(M); Q.invert(); M.makeRotationFromQuaternion(Q); M3.multiply(M).premultiply(B); l.fourche.push(M3, r, g, b, 0); M.makeTranslation(-p[0], -p[1], -p[2]); M3.multiply(M); this.wheel(l, M3, 0, m.r, m.axles[0], 0, v.spin, 1); this.wheel(l, B, 0, m.r, m.axles[1], 0, v.spin, 1); }
        else if (!m.boat) for (let i = 0; i < 4; i++) { const sg = i & 1 ? -1 : 1; this.wheel(l, B, sg * m.track, m.r, m.axles[i >> 1], i < 2 ? v.steer * .5 : 0, v.spin, sg); } }
      if (d < 90) { if (v.driver >= 0) this.rider(v.driver, B, m.seat); if (v.pass >= 0 && (m.seat2 || !m.moto)) this.rider(v.pass, B, m.seat2 || [-m.seat[0], m.seat[1], m.seat[2] - .1]); } }
    for (const k in this.lots) for (const s in this.lots[k]) this.lots[k][s].end(); for (const r of this.riders) { r.m.count = r.k; r.m.visible = r.k > 0; if (r.k) r.m.instanceMatrix.needsUpdate = true; }
  }
  wheel(l, B, x, y, z, st, spin, sg) { M.makeRotationFromEuler(E.set(spin * sg, 0, 0)); Q.setFromEuler(E.set(0, st + (sg < 0 ? PI : 0), 0)); const W = this._w ||= new T.Matrix4(); W.compose(V.set(x, y, z), Q, ONE).multiply(M).premultiply(B); l.roue.push(W, 1, 1, 1, 0); }
  rider(i, B, s) { const r = this.riders[i]; if (r.k >= r.m.instanceMatrix.count) return; M.makeTranslation(s[0], s[1], s[2]).premultiply(B); r.m.setMatrixAt(r.k++, M); }
}

// ------------------------------------------------------------------ réseau routier
const NI = 4, node = (i, j) => ({ i, j, x: RX[i], z: RZ[j] }), isStar = n => n.i === 1 && n.j === 2, okN = (i, j) => i >= 0 && j >= 0 && i < NI && j < NI;
const DIRS = [[1, 0], [0, 1], [-1, 0], [0, -1]]; // [di, dj] ; dj + => z diminue
const dirOf = (a, b) => { const dx = b.x - a.x, dz = b.z - a.z, l = hypot(dx, dz); return [dx / l, dz / l]; };
const lane = (a, b, t, off) => { const [dx, dz] = dirOf(a, b), l = hypot(b.x - a.x, b.z - a.z), ra = isStar(a) ? 45 : (dx ? roadW(a.x, 1) : 7.5) + 5, rb = isStar(b) ? 45 : (dx ? roadW(b.x, 1) : 7.5) + 5, s = ra + (l - ra - rb) * t; return [a.x + dx * s - dz * off, a.z + dz * s + dx * off]; }; // droite = (-dz, dx)
const offOf = (a, b, zem) => a.x === b.x && a.x === 300 ? (zem ? 9.6 : 4.2) : zem ? 4.7 : 2.9;
const phase = (n, t) => { const p = (t + n.i * 5 + n.j * 7) % 24; return p < 9.5 ? 0 : p < 12 ? -1 : p < 21.5 ? 1 : -1; }; // 0 : nord-sud passe, 1 : est-ouest
const nexts = (a, b) => DIRS.map(([di, dj]) => [b.i + di, b.j + dj]).filter(([i, j]) => okN(i, j) && !(i === a.i && j === a.j)).map(([i, j]) => node(i, j));
export function route(x0, z0, x1, z1) { // itinéraire GPS le long des rues
  const near = (x, z) => { let b, d = 1e9; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const q = abs(RX[i] - x) + abs(RZ[j] - z); if (q < d) { d = q; b = i * 4 + j; } } return b; }; const s = near(x0, z0), e = near(x1, z1), prev = { [s]: -1 }, q = [s]; while (q.length) { const c = q.shift(); if (c === e) break; const i = c >> 2, j = c & 3; for (const [a, b] of DIRS) if (okN(i + a, j + b)) { const k = (i + a) * 4 + j + b; if (!(k in prev)) { prev[k] = c; q.push(k); } } } const p = []; for (let c = e; c >= 0 && c !== undefined; c = prev[c]) p.unshift([RX[c >> 2], RZ[c & 3]]);
  while (p.length > 1 && hypot(p[1][0] - x0, p[1][1] - z0) < hypot(p[1][0] - p[0][0], p[1][1] - p[0][1])) p.shift(); while (p.length > 1 && hypot(p[p.length - 2][0] - x1, p[p.length - 2][1] - z1) < hypot(p[p.length - 2][0] - p[p.length - 1][0], p[p.length - 2][1] - p[p.length - 1][1])) p.pop(); return [[x0, z0], ...p, [x1, z1]];
}

export class Traffic {
  constructor(scene, garage, n) { this.g = garage; this.n = n; this.cars = []; this.t = 0; this.pol = []; this.sp = 0; this.lights(scene);
    // véhicules stationnés, libres d'être empruntés
    const P = [['zem', 26, 162.5, 1.5], ['zem', 27.5, 162.8, 1.7], ['berline', -26, 163, PI / 2], ['coupe', 58, 144.4, -PI / 2], ['quatre', 150, 145.2, -PI / 2], ['zem', 168, 141, 0], ['pirogue', 40, -350, PI / 2], ['pirogue', 60, -352, PI / 2], ['pirogue', 372, -110, .4], ['pirogue', 374, 20, 0], ['pirogue', 378, -225, 0], ['zem', 316, -88, PI], ['zem', 316, -90, PI], ['minibus', 312.8, 40, 0], ['camion', 186, 176, .1], ['camion', 258, 170, 1.2], ['pickup', -168, 162.6, PI / 2], ['zem', -458, 163, 1.6], ['berline', -500, 163, 1.6], ['quatre', -60, 14, PI], ['coupe', -143, -101, -.8]];
    for (const [k, x, z, r] of P) garage.add(k, x, z, r).parked = true;
    for (const b of blocks) { if (b.i === 1 && b.j === 0) continue; for (let q = 0; q < 2; q++) { const z = lerp(b.z0 + 45, b.z1 - 26, random()); garage.add(pick(['berline', 'quatre', 'pickup', 'minibus', 'zem', 'berline', 'coupe']), q ? b.x0 - 1.2 : b.x1 + 1.2, z, q ? PI : 0).parked = true; } }
  }
  lights(scene) { // feux tricolores
    const pole = new T.CylinderGeometry(.07, .09, 4.4, 8).translate(0, 2.2, 0), box = new T.BoxGeometry(.34, 1.05, .3).translate(0, 4.1, .05), dk = new T.MeshStandardMaterial({ color: '#26282b', roughness: .6, metalness: .4 }), P = []; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const n = node(i, j); if (isStar(n)) continue; const w = roadW(n.x, 1) + .9; for (const [ax, dx, dz] of [[0, 0, 1], [0, 0, -1], [1, 1, 0], [1, -1, 0]]) { const a = [i + -dx, j + dz]; if (!okN(...a)) continue; const px = n.x - dx * (w + 3.2) - dz * w, pz = n.z - dz * (8.4 + 3.2) + dx * 8.4; P.push({ n, ax, x: px, z: pz, r: atan2(-dx, -dz) }); addPole(px, pz, .14); } }
    const A = new T.InstancedMesh(pole, dk, P.length), B = new T.InstancedMesh(box, dk, P.length); this.L = new T.InstancedMesh(new T.SphereGeometry(.12, 10, 8), new T.MeshBasicMaterial({ toneMapped: false }), P.length * 3); this.LP = P; P.forEach((p, i) => { const m = mat4(p.x, .1, p.z, p.r); A.setMatrixAt(i, m); B.setMatrixAt(i, m); for (let k = 0; k < 3; k++) { this.L.setMatrixAt(i * 3 + k, M.makeTranslation(0, 4.42 - k * .32, .2).premultiply(m)); this.L.setColorAt(i * 3 + k, C.set('#000')); } }); A.castShadow = B.castShadow = true; scene.add(A, B, this.L); }
  spawn(px, pz, view, cop) {
    for (let k = 0; k < 14; k++) { const a = node(random() * 4 | 0, random() * 4 | 0), d = pick(DIRS); if (!okN(a.i + d[0], a.j + d[1])) continue; const b = node(a.i + d[0], a.j + d[1]), t = random(), kd = cop ? 'police' : random() < .5 ? 'zem' : pick(['berline', 'berline', 'quatre', 'minibus', 'pickup', 'berline', 'coupe', 'camion']), off = offOf(a, b, kd === 'zem') , [x, z] = lane(a, b, t, off), D = hypot(x - px, z - pz); if (D < (view ? 55 : 80) || D > 150 || this.g.list.some(c => hypot(c.x - x, c.z - z) < 11)) continue; if (view && view(x, z) && D < 125) continue;
      const [dx, dz] = dirOf(a, b), v = this.g.add(kd, x, z, atan2(dx, dz)); v.ai = { a, b, off, pts: [lane(a, b, 1, off)], vmax: kd === 'zem' ? 9 + random() * 4 : 8 + random() * 4, wait: 0, next: null, cop: !!cop, stuck: 0 }; const R = this.g.R; v.driver = cop ? R.pol[0] : kd === 'zem' ? pick(R.zem) : pick(R.car); if (cop) { v.pass = R.pol[0]; v.siren = 1; } else if (kd === 'zem' && random() < .65) v.pass = pick(R.pas); const s = v.ai.vmax * .7; v.vx = dx * s; v.vz = dz * s; v.v = s; return v; } }
  plan(c, tgt) { const { a, b } = c.ai, zem = c.k === 'zem'; let N = nexts(a, b); if (!N.length) N = [a]; let n = pick(N); if (tgt) n = N.reduce((p, q) => hypot(q.x - tgt.x, q.z - tgt.z) < hypot(p.x - tgt.x, p.z - tgt.z) ? q : p); const o2 = offOf(b, n, zem), P0 = lane(a, b, 1, c.ai.off), P1 = lane(b, n, 0, o2), pts = [];
    if (isStar(b)) { const R = zem ? 38.5 : 33; let a0 = atan2(-(P0[1] - b.z), P0[0] - b.x) + .16, a1 = atan2(-(P1[1] - b.z), P1[0] - b.x) - .16; while (a1 < a0) a1 += 2 * PI; const m = max(2, Math.ceil((a1 - a0) / .3)); for (let i = 0; i <= m; i++) { const t = a0 + (a1 - a0) * i / m; pts.push([b.x + R * cos(t), b.z - R * sin(t)]); } }
    else { const [d0x, d0z] = dirOf(a, b), k = hypot(P1[0] - P0[0], P1[1] - P0[1]) * .5, [d1x, d1z] = dirOf(b, n); for (let i = 1; i < 6; i++) { const t = i / 6, u = 1 - t, A = u * u * u, B = 3 * u * u * t, Cc = 3 * u * t * t, D = t * t * t; pts.push([A * P0[0] + B * (P0[0] + d0x * k) + Cc * (P1[0] - d1x * k) + D * P1[0], A * P0[1] + B * (P0[1] + d0z * k) + Cc * (P1[1] - d1z * k) + D * P1[1]]); } }
    pts.push(P1, lane(b, n, 1, o2)); c.ai.a = b; c.ai.b = n; c.ai.off = o2; return pts; }
  update(dt, G) {
    this.t += dt; const p = G.p, px = p.x, pz = p.z; const T3 = ['#ff2a1a', '#ffb020', '#27ff7a'];
    if ((this.sp -= dt) < 0) { this.sp = .35; for (let i = 0; i < this.LP.length; i++) { const l = this.LP[i], f = phase(l.n, this.t), g = f === l.ax ? 2 : f === -1 && phase(l.n, this.t - 2.6) === l.ax ? 1 : 0; for (let k = 0; k < 3; k++) { C.set(k === g ? T3[k] : '#0c0c0c'); if (k === g) C.multiplyScalar(1.6); this.L.setColorAt(i * 3 + k, C); } } this.L.instanceColor.needsUpdate = true;
      const lst = this.g.list; for (let i = lst.length - 1; i >= 0; i--) { const v = lst[i]; if (v.ai && v !== p.veh && !v.keep && hypot(v.x - px, v.z - pz) > 175) lst.splice(i, 1); } const n = lst.filter(v => v.ai && !v.ai.cop).length; if (n < this.n && !p.inside) this.spawn(px, pz, G.inView);
      const cops = lst.filter(v => v.ai?.cop).length, want = p.alert ? min(4, p.alert) : 0; if (cops < want && !p.inside && G.copDelay <= 0) { const c = this.spawn(px, pz, G.inView, true); if (c) G.copDelay = 5 - p.alert * .6; } }
    for (const v of this.g.list) { if (v === p.veh) continue; const D = hypot(v.x - px, v.z - pz); if (v.ai && v.driver >= 0) this.drive(v, dt, G); else if (abs(v.vx) + abs(v.vz) > .05 || (v.boat && D < 120)) v.step(dt, 0, 0, !v.boat); if (v.doorT != null) v.door = damp(v.door, v.doorT, 7, dt); }
    this.pairs(G);
  }
  drive(v, dt, G) {
    const A = v.ai, p = G.p, sp = abs(v.v); let tx, tz, vt = A.vmax; const chase = A.cop && p.alert > 0; if (A.cop) v.siren = p.alert > 0 ? 1 : 0;
    const dp = hypot(p.x - v.x, p.z - v.z); let direct = false;
    if (chase) { vt = 17 + p.alert * 2.5; V.set(v.x, 1, v.z); V2.set((p.x - v.x) / dp, 0, (p.z - v.z) / dp); direct = dp < 60 && ray(V, V2, dp) > dp - 4; }
    if (direct) { const lead = p.veh ? min(1.1, dp / 26) : 0; tx = p.x + (p.veh?.vx || 0) * lead; tz = p.z + (p.veh?.vz || 0) * lead; const stop = p.veh ? (abs(p.veh.v) < 3 ? 7.5 : 0) : 9; if (dp < stop + sp * .55) vt = 0; A.direct = 1; if (dp < 13 && sp < 2.2 && (!p.veh || abs(p.veh.v) < 3)) G.copsOut(v); }
    else { if (A.direct) { A.direct = 0; this.snap(v, A); } if (A.pts.length < 2) A.pts.push(...this.plan(v, chase ? p : null)); const r = 2.6 + sp * .28; while (A.pts.length > 1 && hypot(A.pts[0][0] - v.x, A.pts[0][1] - v.z) < r + 1) { A.pts.shift(); if (A.pts.length < 2) A.pts.push(...this.plan(v, chase ? p : null)); } [tx, tz] = A.pts[0]; }
    const al = wrap(atan2(tx - v.x, tz - v.z) - v.yaw); let st = cl(al * (chase ? 2.2 : 1.9), -1, 1); if (abs(al) > .35 && !direct) vt = min(vt, 5.5); if (chase && abs(al) > .7) vt = min(vt, 9);
    // feu rouge
    if (!chase && !direct && A.pts.length === 8 && !isStar(A.a)) { /* déjà planifié : l'arrêt est avant le croisement */ const f = phase(A.a, this.t), dir = abs(cos(v.yaw)) > .7 ? 0 : 1, e = hypot(A.pts[0][0] - v.x, A.pts[0][1] - v.z); if (e < 26 && f !== dir) vt = min(vt, Math.sqrt(max(0, 2 * 5 * (e - 1.9 - r2(v))))); }
    // suivi : ce qui se trouve devant
    const fx = sin(v.yaw), fz = cos(v.yaw), look = 5 + sp * 1.5; let gap = 1e9, who = null; const see = (x, z, r, o) => { const dx = x - v.x, dz = z - v.z, f = dx * fx + dz * fz, s = dx * fz - dz * fx; if (f > 0 && f < look + 6 && abs(s - f * v.steer * .10) < v.m.w + r + .25) { const g = f - v.m.len[1] - r; if (g < gap) { gap = g; who = o; } } };
    if (!direct) { for (const o of this.g.list) if (o !== v && abs(o.x - v.x) + abs(o.z - v.z) < 60) { const L = o.m.len[1] * .55; for (const q of o.moto ? [0] : [-L, 0, L]) see(o.x + sin(o.yaw) * q, o.z + cos(o.yaw) * q, o.m.w * .8, o); } if (!chase) { for (const h of G.humans) if (h.on && !h.down && abs(h.x - v.x) + abs(h.z - v.z) < 40) see(h.x, h.z, .35, h); if (!p.veh && !p.inside) see(p.x, p.z, .4, p); } if (gap < 1e8) vt = min(vt, Math.sqrt(max(0, 2 * 5.5 * (gap - 1.6)))); }
    if (sp < .4 && who && gap < 5) { A.wait += dt; if ((who === p || who === p.veh) && A.wait > 1.6 && random() < dt * .7) G.honk(v); if (A.wait > 9 && who !== p) { vt = 3; st = cl(st + .5, -1, 1); if (A.wait > 12) A.wait = 0; } } else A.wait = max(0, A.wait - dt * 2);
    if (vt > 3 && sp < .5 && !who) { A.stuck += dt; } else A.stuck = max(0, A.stuck - dt); let thr = cl((vt - v.v) * .5, -1, 1); if (A.stuck > 1.4) { thr = -1; st = -st; if (A.stuck > 3.2) A.stuck = -1; } if (vt < .3 && sp < .3) { v.vx = v.vz = 0; thr = 0; }
    if (A.scare > 0) { A.scare -= dt; thr = min(1, thr + .6); } v.step(dt, thr, A.stuck < 0 && 0 || st, false);
  }
  snap(v, A) { let best = 1e9; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (const [di, dj] of DIRS) if (okN(i + di, j + dj)) { const a = node(i, j), b = node(i + di, j + dj), [dx, dz] = dirOf(a, b), t = cl(((v.x - a.x) * dx + (v.z - a.z) * dz) / hypot(b.x - a.x, b.z - a.z)), d = hypot(a.x + (b.x - a.x) * t - v.x, a.z + (b.z - a.z) * t - v.z) - (dx * sin(v.yaw) + dz * cos(v.yaw)) * 6; if (d < best) { best = d; A.a = a; A.b = b; } } A.off = offOf(A.a, A.b, v.moto); A.pts = [lane(A.a, A.b, 1, A.off)]; }
  pairs(G) { const l = this.g.list; for (let i = 0; i < l.length; i++) { const a = l[i]; for (let j = i + 1; j < l.length; j++) { const b = l[j]; if (abs(a.x - b.x) > 8 || abs(a.z - b.z) > 8 || (a.parked && b.parked && !(a.v || b.v))) continue; const A = a.moto ? [0] : [a.m.len[1] * .62, 0, a.m.len[0] * .62], B = b.moto ? [0] : [b.m.len[1] * .62, 0, b.m.len[0] * .62];
    for (const p of A) for (const q of B) { const ax = a.x + sin(a.yaw) * p, az = a.z + cos(a.yaw) * p, bx = b.x + sin(b.yaw) * q, bz = b.z + cos(b.yaw) * q, dx = bx - ax, dz = bz - az, R = (a.m.w + b.m.w) * .98, d = hypot(dx, dz); if (d >= R || d < 1e-4) continue; const nx = dx / d, nz = dz / d, ma = a.s.m, mb = b.s.m, k = mb / (ma + mb), pen = R - d; a.x -= nx * pen * k; a.z -= nz * pen * k; b.x += nx * pen * (1 - k); b.z += nz * pen * (1 - k); const rv = (b.vx - a.vx) * nx + (b.vz - a.vz) * nz; if (rv < 0) { const I = -1.25 * rv; a.vx -= nx * I * k; a.vz -= nz * I * k; b.vx += nx * I * (1 - k); b.vz += nz * I * (1 - k); a.yaw -= (cos(a.yaw) * nx - sin(a.yaw) * nz) * sign(p) * I * k * .012; b.yaw += (cos(b.yaw) * nx - sin(b.yaw) * nz) * sign(q) * I * (1 - k) * .012; if (I > 2.5) { a.hp -= I * .9 * k; b.hp -= I * .9 * (1 - k); a.pp += I * .04; b.pr += I * .05; G.crash(a, b, I, (ax + bx) / 2, (az + bz) / 2); } } } } } }
}
const r2 = v => v.m.len[1];

// ------------------------------------------------------------------ passants
const ZONES = [[-40, 164, 40, 184], [-40, 206, 40, 214], [-190, 160, 60, 172], [-190, 178, -120, 214], [316, -285, 349, 55], [316, -200, 349, -40], [-500, 162, -460, 198], [-24, 34, 24, 82], [60, 172, 170, 212]];
const SAY = { bouscule: ['Eh ! Regarde devant toi !', 'Doucement, mon frère !', 'Tu m’as bousculé là !', 'Ah non hein !'], peur: ['Au secours !', 'Il est armé !', 'Mawu ! Courez !', 'Pitié !'], colere: ['Descends si tu es un homme !', 'Mon véhicule ! Voleur !', 'Voleur ! Attrapez-le !'], salut: ['Bonne arrivée !', 'On dit quoi ?', 'Ça va chez toi ?', 'Bonjour, chef !'], evite: ['Tu veux me tuer ou quoi ?', 'Freine, voyou !', 'Chauffard !'], parle: ['Le marché est chaud aujourd’hui.', 'Le poisson vient d’arriver !', 'Il paraît que les Caïmans tiennent le port.', 'On se retrouve à la plage ce soir.', 'L’Amazone, elle nous protège tous.', 'Ce soir, c’est ambiance au maquis !'] };
export { SAY };
export class Crowd {
  constructor(scene, n, G, size, lod = 1) { this.G = G; this.scene = scene; this.l = []; for (let i = 0; i < n; i++) { const h = new Human(randomLook(), { lod, size }); this.wrap(h, 'civ'); } this.size = size; this.lod = lod; }
  wrap(h, kind) { Object.assign(h, { kind, on: false, x: 0, z: 0, y: 0, yaw: 0, vx: 0, vz: 0, st: 'marche', tm: 0, hp: 60, path: [], down: false, cd: 0, acc: 0 }); h.root.visible = false; this.scene.add(h.root); this.l.push(h); this.G.humans.push(h); return h; }
  place(h, x, z, yaw = random() * 6) { h.on = true; h.root.visible = true; h.x = x; h.z = z; h.y = floorY(x, z); h.yaw = yaw; h.down = false; h.dead = false; h.hp = h.kind === 'civ' ? 45 : h.kind === 'boss' ? 160 : 90; h.st = 'marche'; h.tm = 0; h.layers = {}; h.flash = null; h.emote('neutre'); h.look = null; h.path = []; h.vx = h.vz = 0; h.pair = null; if (h.duo) { h.duo.duo = null; h.duo = null; } h.scared = 0; h.speed = 0; return h; }
  blockPath(b) { const s = 2.3, x0 = b.x0 + s, x1 = b.x1 - s, z0 = b.z0 + s, z1 = b.z1 - s; let P = [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]; return P.flatMap(p => { const dx = p[0] - STAR.x, dz = p[1] - STAR.z; if (hypot(dx, dz) > 45) return [p]; const sx = sign(dx), sz = sign(dz), a = [STAR.x + sx * abs(dx), STAR.z + sz * 45], m = [STAR.x + sx * 33, STAR.z + sz * 33], c = [STAR.x + sx * 45, STAR.z + sz * abs(dz)]; return sx * sz > 0 ? [c, m, a] : [a, m, c]; }); }
  spawn(h, px, pz, view) {
    const near = this.fresh > 0, bl = blocks.filter(b => px > b.x0 - 50 && px < b.x1 + 50 && pz > b.z0 - 50 && pz < b.z1 + 50), G = this.G, far = 56 + hypot(G.p.veh?.vx || 0, G.p.veh?.vz || 0) * 1.6;
    for (let k = 0; k < 14; k++) { let x, z, path, st = 'marche', zone = null; const za = ZONES.filter(q => px > q[0] - 60 && px < q[2] + 60 && pz > q[1] - 60 && pz < q[3] + 60); if (za.length && random() < .7) { zone = pick(za); x = lerp(max(zone[0], px - 40), min(zone[2], px + 40), random()); z = lerp(max(zone[1], pz - 40), min(zone[3], pz + 40), random()); const r = random(); st = r < .22 ? 'parle' : r < .30 ? 'danse' : r < .36 ? 'telephone' : 'marche'; } else { const b = pick(bl.length ? bl : blocks), P = this.blockPath(b), i = random() * P.length | 0, n = P[(i + 1) % P.length], t = random(); x = lerp(P[i][0], n[0], t); z = lerp(P[i][1], n[1], t); const fw = random() < .5; path = { P, i: fw ? (i + 1) % P.length : i, d: fw ? 1 : -1 }; if (random() < .12) st = 'telephone'; }
      const d = hypot(x - px, z - pz); if (d < (near ? 5 : 14) || d > (near ? 38 : far) || (!near && view(x, z) && d < 38) || isWater(x, z) || collide(V.set(x, 0, z), .5, .2)) continue; this.place(h, x, z); h.root.scale.setScalar(.95 + (h.seed * 7.3 % 1) * .1); h.st = st; h.zone = zone; h.loop = path; h.pace = 1.05 + random() * .55; h.play('parle', st === 'parle'); h.play('danse', st === 'danse'); h.play('telephone', st === 'telephone'); if (st === 'parle') { const o = this.l.find(q => q !== h && q.on && q.st === 'parle' && !q.duo && !q.lock && q.kind === 'civ' && hypot(q.x - px, q.z - pz) > (near ? 5 : 42)); if (o) { const a = random() * 6.28; if (!collide(V.set(o.x + sin(a), 0, o.z + cos(a)), .4, .2)) { h.x = o.x + sin(a); h.z = o.z + cos(a); h.duo = o; o.duo = h; h.yaw = a + PI; o.yaw = a; } } } if (st === 'danse') h.emote('joie', 0, .8); else h.emote(random() < .3 ? 'joie' : 'neutre', 0, .5); return true; } }
  say(h, k, dur = 2.4) { const t = SAY[k] ? pick(SAY[k]) : k; h.talk = dur * .8; this.G.bubble(h, t, dur); }
  scare(h, x, z, t = 7) { if (h.down || h.kind !== 'civ' || h.lock) return; h.st = 'fuite'; h.tm = t * (.7 + random() * .6); h.fx = x; h.fz = z; h.emote('peur', t); for (const q of ['parle', 'danse', 'telephone', 'mains']) h.play(q, false); if (random() < .3) this.say(h, 'peur'); }
  noise(x, z, r) { for (const h of this.l) if (h.on && h.kind === 'civ' && hypot(h.x - x, h.z - z) < r) this.scare(h, x, z); }
  hurt(h, dmg, dx, dz, by) { if (!h.on || h.down) return; h.hp -= dmg; h.emote('douleur', .7); h.vx += dx * dmg * .06; h.vz += dz * dmg * .06; if (h.hp <= 0) { h.down = true; h.dead = true; h.st = 'terre'; h.tm = 22; for (const k in h.layers) h.play(k, false); h.play('chute', true, 14); h.yaw = atan2(-dx, -dz); this.G.onKO(h, by); } else if (h.kind === 'civ') { if (dmg < 20 && random() < .35 && !h.lock) { h.st = 'colere'; h.tm = 6; h.emote('colere', 6); this.say(h, 'colere'); } else this.scare(h, h.x - dx, h.z - dz, 9); } else if (h.kind !== 'perso' && h.kind !== 'client') h.st = 'attaque'; }
  update(dt, G) {
    const p = G.p, px = p.x, pz = p.z; if (hypot(px - (this.lx ?? 1e6), pz - this.lz) > 25) { this.fresh = .6; for (const h of this.l) if (h.kind === 'civ' && !h.lock && h.on && hypot(px - h.x, pz - h.z) > 60) { h.on = false; h.root.visible = false; } } this.lx = px; this.lz = pz; this.fresh -= dt; let budget = this.fresh > 0 ? 6 : 2; const loin = 72 + hypot(p.veh?.vx || 0, p.veh?.vz || 0) * 1.6;
    for (const h of this.l) {
      if (!h.on) { if (h.kind === 'civ' && budget && !p.inside && G.crowd !== false) { budget--; this.spawn(h, px, pz, G.inView); } continue; }
      const dx = px - h.x, dz = pz - h.z, d = hypot(dx, dz); if (h.kind === 'civ' && !h.lock && (d > loin || (h.down && (h.tm -= dt) < 0))) { h.on = false; h.root.visible = false; continue; } if (h.inside) { h.update(dt, 0); continue; }
      let gx = 0, gz = 0, sp = 0, face = null; h.tm -= h.down ? 0 : dt; h.cd -= dt;
      if (h.down) { }
      else if (h.kind === 'civ' || h.kind === 'perso' || h.kind === 'client') {
        if (h.st === 'fuite') { const a = atan2(h.x - h.fx, h.z - h.fz) + sin(h.seed * 9) * .5; gx = sin(a); gz = cos(a); sp = 5.2; if (h.tm < 0) { h.st = 'marche'; h.loop = null; h.zone = null; } }
        else if (h.st === 'colere') { face = [dx, dz]; if (d > 2.2) { gx = dx / d; gz = dz / d; sp = 2.8; } h.play('garde', d < 4); if (d < 1.4 && h.cd < 0 && !p.veh) { h.cd = 1.5; h.once('direct', .5); G.hurtPlayer(4, -dx / d, -dz / d, 'poing'); } if (h.tm < 0) { h.st = 'marche'; h.play('garde', false); h.emote('neutre'); } }
        else if (h.st === 'mains') { face = [dx, dz]; if (h.tm < 0) { h.play('mains', false); this.scare(h, px, pz, 8); } }
        else if (h.st === 'va') { const ex = h.to[0] - h.x, ez = h.to[1] - h.z, e = hypot(ex, ez); if (e > .4) { gx = ex / e; gz = ez / e; sp = h.pace2 || 1.7; } else { h.st = 'pose'; h.then?.(); } }
        else if (h.st === 'marche' || h.st === 'telephone') { let q; if (h.loop) { q = h.loop.P[h.loop.i]; if (hypot(q[0] - h.x, q[1] - h.z) < 1.2) { h.loop.i = (h.loop.i + h.loop.d + h.loop.P.length) % h.loop.P.length; } } else if (h.zone) { if (!h.goal || hypot(h.goal[0] - h.x, h.goal[1] - h.z) < 1 || h.tm < -14) { h.goal = [cl(h.x + (random() - .5) * 50, h.zone[0], h.zone[2]), cl(h.z + (random() - .5) * 50, h.zone[1], h.zone[3])]; h.tm = 0; h.pause = random() < .5 ? 2 + random() * 5 : 0; } if (h.pause > 0) h.pause -= dt; else q = h.goal; } else { let b = blocks[0], bd = 1e9; for (const k of blocks) { const e = hypot(cl(h.x, k.x0, k.x1) - h.x, cl(h.z, k.z0, k.z1) - h.z); if (e < bd) { bd = e; b = k; } } if (h.kind === 'civ') { const P = this.blockPath(b); let i = 0, m = 1e9; P.forEach((c, k) => { const e = hypot(c[0] - h.x, c[1] - h.z); if (e < m) { m = e; i = k; } }); h.loop = { P, i, d: random() < .5 ? 1 : -1 }; } }
          if (q) { const ex = q[0] - h.x, ez = q[1] - h.z, e = hypot(ex, ez) || 1; gx = ex / e; gz = ez / e; sp = h.pace || 1.3; } }
        else if (h.st === 'parle' && h.kind === 'civ' && h.duo?.on && h.duo.st === 'parle' && hypot(h.duo.x - h.x, h.duo.z - h.z) < 3) face = [h.duo.x - h.x, h.duo.z - h.z];
        if (h.st === 'parle' && h.kind === 'civ' && h.cd < 0) { h.cd = 3 + random() * 6; h.talk = 2; if (d < 9 && random() < .5) this.say(h, 'parle', 3); }
        // regarde le joueur qui passe, le salue
        if (h.st !== 'fuite' && !h.look2) { if (d < 6 && !p.inside && random() < dt * .7) h.lookT = 2.5; h.lookT = (h.lookT || 0) - dt; h.look = h.lookT > 0 ? (h._l ||= new T.Vector3()).set(px, p.y + 1.6, pz) : null; if (h.lookT > 0 && d < 3 && h.cd < 0 && p.alert === 0 && h.kind === 'civ' && random() < dt * .4) { h.cd = 12; h.emote('joie', 2.5, .8); this.say(h, 'salut', 2); } }
        // s'écarte des voitures
        if (h.kind === 'civ' && h.st !== 'fuite') for (const v of G.garage.list) { const vv = hypot(v.vx, v.vz); if (vv < 4) continue; const ex = h.x - v.x, ez = h.z - v.z, e = hypot(ex, ez); if (e > 3 + vv * .75) continue; const f = (ex * v.vx + ez * v.vz) / vv, s = (ex * v.vz - ez * v.vx) / vv; if (f > 0 && abs(s) < 1.6 && (v === p.veh || !v.ai || floorY(h.x, h.z) < .1)) { const k = sign(s) || 1; h.vx += k * v.vz / vv * 9 * dt * 4; h.vz -= k * v.vx / vv * 9 * dt * 4; h.emote('surprise', .9); if (v === p.veh && h.cd < 0) { h.cd = 5; this.say(h, 'evite'); } } }
      } else [gx, gz, sp, face] = this.fighter(h, dt, G, dx, dz, d);
      const ac = 1 - exp(-dt * 7); h.vx += (gx * sp - h.vx) * ac; h.vz += (gz * sp - h.vz) * ac; const ox = h.x, oz = h.z; h.x += h.vx * dt; h.z += h.vz * dt; V.set(h.x, 0, h.z); const c = collide(V, .3, h.y + .3); h.x = V.x; h.z = V.z; if (c && sp && h.kind === 'civ') { h.bump = (h.bump || 0) + dt; const k = sin(h.seed) > 0 ? 1 : -1; h.x += -c.z * k * dt * 1.4; h.z += c.x * k * dt * 1.4; if (h.bump > 2.5) { h.bump = 0; h.goal = null; if (h.loop) h.loop.d *= -1; } } if (isWater(h.x, h.z)) { h.x = ox; h.z = oz; h.goal = null; if (h.st === 'fuite') h.fx = h.x + (random() - .5), h.fz = h.z + (random() - .5); }
      const s = hypot(h.vx, h.vz), dir = face ? atan2(face[0], face[1]) : s > .25 ? atan2(h.vx, h.vz) : h.yaw, t = wrap(dir - h.yaw); h.yaw += t * (1 - exp(-dt * 8)); h.turn = damp(h.turn, cl(t * 1.2, -1, 1), 6, dt); h.y = damp(h.y, floorY(h.x, h.z), 14, dt);
      h.root.position.set(h.x, h.y, h.z); h.root.rotation.y = h.yaw; const vis = G.inView(h.x, h.z) && d < 75; h.root.visible = vis; if (vis) { h.acc += dt; const st = d < 18 ? 0 : d < 32 ? .03 : d < 50 ? .05 : .08; const L = h.lod0 ?? 1, want = d < 13 ? L : d < 26 ? max(L, 1) : 2; if (want !== h.lod && (want < h.lod || d > (want === 2 ? 29 : 15))) h.setLod(want); h.mesh.castShadow = d < 34; if (h.acc >= st) { h.update(h.acc, h.down ? 0 : s); h.acc = 0; } } else { h.talk -= dt; if (h.flash && (h.flash.t -= dt) < 0) h.flash = null; for (const k in h.layers) h.layers[k].t += dt; }
    }
    // les gens ne se traversent pas
    const l = this.l; for (let i = 0; i < l.length; i++) if (l[i].on && !l[i].down && !l[i].inside) { for (let j = i + 1; j < l.length; j++) if (l[j].on && !l[j].down && !l[j].inside) { const a = l[i], b = l[j], x = b.x - a.x, z = b.z - a.z, e = hypot(x, z); if (e < .62 && e > .001) { const k = (.62 - e) / e * .5; a.x -= x * k; a.z -= z * k; b.x += x * k; b.z += z * k; } } }
  }
  /** Policiers et bandits : approche, couverture de distance, tirs, arrestation. */
  fighter(h, dt, G, dx, dz, d) {
    const p = G.p, cop = h.kind === 'police'; if (p.ko || (cop && !p.alert)) { h.play('pistolet', false); h.play('garde', false); if (cop) { h.tm = min(h.tm, 6); if (h.tm < -8 || d > 70) { h.on = false; h.root.visible = false; } } h.look = null; return [0, 0, 0, null]; }
    if (!cop && h.st !== 'attaque') { if (d < (h.see || 16) && !p.inside) { h.st = 'attaque'; h.emote('colere'); this.say(h, pick(['C’est lui !', 'Dégage de notre port !', 'Tu vas le regretter !'])); for (const q of this.l) if (q.kind === h.kind && hypot(q.x - h.x, q.z - h.z) < 25) q.st = 'attaque'; } return [0, 0, 0, null]; }
    if (cop && d > 95) { h.on = false; h.root.visible = false; return [0, 0, 0, null]; }
    h.look = (h._l ||= new T.Vector3()).set(p.x, p.y + 1.45, p.z); h.emote('colere', 0, .8); V.set(h.x, 1.4, h.z); V2.set(dx / d, 0, dz / d); const clear = ray(V, V2, d) > d - .5, gun = h.arme && (cop ? p.alert >= 2 || p.armed : true); let gx = dx / d, gz = dz / d, sp = 0; const want = gun ? 9 : 1.0;
    if (d > want || !clear) sp = d > 6 ? 5 : 2.6; else if (gun && d < 4.5) { gx = -gx; gz = -gz; sp = 1.8; } if (gun && clear && sp === 0) { const k = sin(G.t * .7 + h.seed) > 0 ? 1 : -1, o = gx; gx = -gz * k; gz = o * k; sp = .9; } if (h.st === 'touche') sp = 0;
    const aim = gun && clear && d < 26; h.play('pistolet', aim && sp < 3); h.play('garde', !gun && d < 3); h.aimPitch = p.veh ? 4 : 0; if (!clear) { const a = sin(h.seed * 7 + floor(G.t / 2)) * .9; [gx, gz] = [gx * cos(a) - gz * sin(a), gx * sin(a) + gz * cos(a)]; }
    if (h.cd < 0) { if (aim && sp < 3) { h.cd = (cop ? 1.15 : 1.0) + random() * .9; h.recoil = 1; const mv = p.veh ? abs(p.veh.v) : p.speed, hit = random() < cl(.62 - d * .018 - mv * .035, .06, .6); G.enemyShot(h, hit, dx / d, dz / d); } else if (!gun && d < 1.5 && !p.veh) { h.cd = 1.1 + random() * .6; h.once(random() < .5 ? 'direct' : 'crochet', .5); G.later(.14, () => { if (!h.down && hypot(p.x - h.x, p.z - h.z) < 1.8) G.hurtPlayer(cop ? 4 : 7, dx / d, dz / d, 'poing'); }); } }
    if (cop && d < 1.9 && p.speed < 1.4 && (!p.veh || abs(p.veh.v) < 1)) G.arrest += dt * 2; return [gx, gz, sp, sp > 3 ? null : [dx, dz]];
  }
}
