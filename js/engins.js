// Pilotage de l'hélicoptère, des avions, du jet-ski et du char.
import { WATER, floorY, groundH, collide } from './monde.js';
const { sin, cos, abs, hypot, min, max, PI, exp, tan, sign } = Math;
const cl = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, damp = (a, b, k, dt) => a + (b - a) * (1 - exp(-k * dt)), wrap = a => { a = (a + PI) % (2 * PI); return a < 0 ? a + PI : a - PI; };
const P = { x: 0, y: 0, z: 0 }, LIM = 1500;
const solDe = (x, z, y) => groundH(x, z) < WATER - .3 && floorY(x, z) < 0 ? WATER : floorY(x, z, y);
function bords(v, dt) { const d = hypot((v.x + 200) * (v.x < -200 ? .78 : 1), v.z); if (d > LIM) { const w = wrap(Math.atan2(-200 - v.x, -v.z) - v.yaw); v.yaw = wrap(v.yaw + cl(w, -1, 1) * dt * 1.5); v.loin = 1; } else v.loin = 0; }
function chocs(v, r, k) { P.x = v.x; P.z = v.z; const h = collide(P, r, v.y + .6); v.hit = 0; if (!h) return; v.x = P.x; v.z = P.z; const vn = v.vx * h.x + v.vz * h.z; if (vn < 0) { v.vx -= vn * h.x * 1.4; v.vz -= vn * h.z * 1.4; v.hit = -vn; if (-vn > 3) v.hp -= (-vn - 3) * k; } }

/** Hélicoptère : av (avance), st (virage), haut (monte ou descend), on (moteur). */
export function heli(v, dt, av, st, haut, on) {
  on = on && v.hp > 0; v.tr = cl((v.tr || 0) + (on ? .42 : -.16) * dt); v.ang = (v.ang || 0) + v.tr * 34 * dt; const sol = solDe(v.x, v.z, v.y + .2), auSol = v.y <= sol + .03, plein = v.tr > .82; v.vy ||= 0;
  if (on && plein) { let t = haut * (haut > 0 ? 9 : 8); if (haut < 0 && v.y - sol < 6) t = max(t, -1.6 - (v.y - sol) * .9); if (v.y > 330) t = min(t, 0); v.vy = damp(v.vy, t, 1.7, dt); } else if (!auSol) v.vy = max(-13, v.vy - (v.hp > 0 ? 4 : 8) * dt);
  const fx = sin(v.yaw), fz = cos(v.yaw); let vf = v.vx * fx + v.vz * fz, vl = v.vx * fz - v.vz * fx; const F = auSol || !plein ? 0 : av > 0 ? av * v.s.v : av * 16; vf = damp(vf, F, auSol ? 4 : F ? .75 : .55, dt); vl = damp(vl, 0, auSol ? 4 : 1.1, dt); v.steer = damp(v.steer, st, 5, dt);
  v.w = auSol ? 0 : damp(v.w, v.steer * 1.3, 4, dt); v.yaw = wrap(v.yaw + v.w * dt); const gx = sin(v.yaw), gz = cos(v.yaw); v.vx = gx * vf + gz * vl; v.vz = gz * vf - gx * vl; v.v = vf; v.x += v.vx * dt; v.z += v.vz * dt; v.y += v.vy * dt; v.sink = 0;
  if (v.y <= sol) { v.sink = -v.vy; v.y = sol; v.vy = 0; if (v.sink > 7) v.hp -= (v.sink - 6) * 14; if (sol === WATER) v.wet = 1; }
  const s = v.y <= sol + .03 ? 0 : 1; v.pitch = damp(v.pitch, s * cl((F - vf) * .012 + vf * .0045, -.32, .42), 2.6, dt); v.roll = damp(v.roll, s * (-v.steer * .34 * cl(abs(vf) / 18 + .3) + sin(v.ang * .05) * .01), 3, dt); if (v.hp <= 0 && s) v.yaw += dt * 3; chocs(v, 2.3, 4); bords(v, dt); v.gp = 0; v.air = s;
}
/** Avion : gaz, st (virage), tire (nez vers le haut). */
export function avion(v, dt, gaz, st, tire) {
  const s = v.s, sol = solDe(v.x, v.z, v.y + .2); if (v.hp <= 0) gaz = 0; v.steer = damp(v.steer, st, 5, dt); v.vy ||= 0; v.sink = 0; let w;
  if (!v.air) {
    if (gaz > 0) v.v += s.a * gaz * (1 - v.v / s.v) * dt; else if (gaz < 0) v.v += (v.v > .4 ? 11 : v.v > -4 ? 3 : 0) * gaz * dt; v.v -= sign(v.v) * min(abs(v.v), (gaz ? .1 : 1) * dt); if (floorY(v.x, v.z) !== 0 && v.x > -880) v.v *= exp(-.8 * dt);
    w = v.steer * cl(abs(v.v) * .12, 0, .65) / (1 + abs(v.v) * .045) * (v.v < 0 ? -1 : 1); v.roll = damp(v.roll, 0, 6, dt); v.pitch = damp(v.pitch, v.v > s.dec * .85 && tire > .1 ? -.12 : 0, 3, dt); v.y = damp(v.y, sol, 16, dt); if (v.hp > 0 && v.v > s.dec && (tire > .12 || v.v > s.dec * 1.22)) { v.air = 1; v.vy = 2; v.y += .1; } if (sol === WATER) v.wet = 1;
  } else {
    const croi = s.v * .72; v.v += (gaz > 0 ? s.a * gaz * (1 - v.v / s.v) : gaz < 0 ? 7 * gaz : (croi - v.v) * .12) * dt + sin(v.pitch) * 3.2 * dt; const lent = v.v < s.dec * .72; let tp = -tire * (tire > 0 ? .55 : .5); if (v.y - sol < 14 && tire < .1 && tire > -.1 && gaz > 0) tp = -.13; if (lent) tp = max(tp, .4); if (v.y > 420) tp = max(tp, .1);
    v.pitch = damp(v.pitch, tp, s.vir, dt); v.roll = damp(v.roll, -v.steer * .95, s.vir * 1.2, dt); w = -tan(v.roll) * 9.8 / max(v.v, 22) * 1.7; v.vy = damp(v.vy, -sin(v.pitch) * v.v - (lent ? 5 : 0), 3, dt); v.y += v.vy * dt;
    if (v.y <= sol) { v.sink = -v.vy; v.y = sol; v.air = 0; if (v.sink > 9 || abs(v.roll) > .55 || sol === WATER) { v.hp = 0; v.v *= .3; } else if (v.sink > 5) v.hp -= 12; v.vy = 0; }
  }
  v.w = w; v.yaw = wrap(v.yaw + w * dt); const c = v.air ? cos(v.pitch) : 1; v.vx = sin(v.yaw) * v.v * c; v.vz = cos(v.yaw) * v.v * c; v.x += v.vx * dt; v.z += v.vz * dt; const v0 = hypot(v.vx, v.vz); chocs(v, v.m.w + .5, v0 > 14 ? 40 : 2); if (v.hit > 2) v.v *= .3; bords(v, dt); v.gp = 0; v.tr = cl((v.tr || 0) + (gaz > 0 || v.air ? .5 : -.2) * dt);
}
/** Tourelle : suit le regard avec inertie. */
export function tourelle(v, yaw, pitch, dt) { const t = wrap(yaw - v.yaw - (v.ty || 0)); v.ty = wrap((v.ty || 0) + cl(t, -1.5 * dt, 1.5 * dt)); v.tp = damp(v.tp || 0, cl(pitch, -.32, .10), 3, dt); return abs(t); }

/** Sous-marin : av (avance), st (virage), haut (monte, descend). */
export function sousmarin(v, dt, av, st, haut, on) {
  const fx = sin(v.yaw), fz = cos(v.yaw); let vf = v.vx * fx + v.vz * fz; vf = damp(vf, av > 0 ? av * v.s.v : av * 5, av ? .7 : .45, dt); v.steer = damp(v.steer, st, 4, dt); v.w = damp(v.w, v.steer * .85, 3, dt); v.yaw = wrap(v.yaw + v.w * dt); v.vy = damp(v.vy || 0, on ? haut * (v.large ? 9 : 4.2) - sin(v.pitch) * vf * .4 : v.y < WATER - 1.6 && v.hp > 0 ? .7 : 0, 1.8, dt);
  const X = v.x, Z = v.z; v.vx = sin(v.yaw) * vf; v.vz = cos(v.yaw) * vf; v.x += v.vx * dt; v.z += v.vz * dt; const P_ = [[0, 0], [4.6, 0], [-4.6, 0]]; let f = -1e5; for (const [a] of P_) f = max(f, groundH(v.x + sin(v.yaw) * a, v.z + cos(v.yaw) * a)); v.hit = 0; if (f > WATER - 3.3) { v.x = X; v.z = Z; v.vx *= -.25; v.vz *= -.25; vf *= -.25; if (groundH(X, Z) > WATER - 3.3) v.z += dt * 2; }
  if (v.auto != null) v.vy = v.auto; chocs(v, 1.6, 2); v.y += v.vy * dt; const sol = f + 1.55, top = WATER - 1.55 + sin((v.bob += dt) * 1.3) * .04; if (v.y < sol) { v.y = damp(v.y, sol, 8, dt); v.vy = max(0, v.vy); } if (v.y > top && !v.base) { v.y = damp(v.y, top, 6, dt); v.vy = min(0, v.vy); }
  if (v.z > 3300) v.z = 3300; if (v.x < -1050) v.x = -1050; if (v.x > 660) v.x = 660; v.pitch = damp(v.pitch, -haut * .22 * (on ? 1 : 0), 1.6, dt); v.roll = damp(v.roll, -v.steer * .12, 2, dt); v.v = vf; v.spin += (vf * 1.6 + av * 2) * dt; v.gp = 0; v.wet = 0;
}
