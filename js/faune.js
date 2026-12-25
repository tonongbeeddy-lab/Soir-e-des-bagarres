// Animaux : savane, rivière, rues et mer. Un lot d'instances par espèce, pattes et cous animés dans la carte graphique.
import * as T from 'three';
import { GEO, META, Lot, packMat, U } from './pack.js';
import { groundH, floorY, collide, isWater, blocks, WATER, addPole } from './monde.js';
import { SAVANE } from './lieux.js';
const { sin, cos, abs, hypot, min, max, PI, atan2, exp, random, sign } = Math, V = new T.Vector3(), M = new T.Matrix4(), Q = new T.Quaternion(), E = new T.Euler(), S = new T.Vector3();
const cl = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, wrap = a => atan2(sin(a), cos(a)), al = (a, b) => a + (b - a) * random(), pick = a => a[random() * a.length | 0];

const ANIME = `
attribute vec4 anim; uniform vec4 uA,uN; uniform vec3 uM; uniform float uTime; varying vec3 vObj;
void tourne(inout vec3 p,inout vec3 n,vec2 c,float a){ float s=sin(a),k=cos(a); vec2 q=p.yz-c; p.yz=c+vec2(q.x*k+q.y*s,-q.x*s+q.y*k); n.yz=vec2(n.y*k+n.z*s,-n.y*s+n.z*k); }
void anime(inout vec3 p,inout vec3 n){ float c=floor(prp.w+.5), h=uA.x, ph=anim.x, am=anim.y; vObj=p;
  if(uM.x>.5){ float L=uM.z, t=smoothstep(.35,-.55,p.z/L); if(uM.x<1.5) p.y+=sin(ph+p.z/L*4.2)*L*.055*t*am+sin(ph)*L*.006; else if(uM.x<2.5) p.x+=sin(ph+p.z/L*5.)*L*.06*t*am; else { float w=abs(p.x); p.y+=sin(ph-w*.9)*w*sqrt(w)*.24*am; } return; }
  if(c>20.5&&c<24.5){ bool av=c<22.5; float o=c<21.5?1.571:c<22.5?4.712:c<23.5?0.:3.1416; float q=ph+o, z0=av?uA.z:uA.w;
    tourne(p,n,vec2(uA.y,z0),-max(0.,cos(q))*am*(av?1.15:.85)*smoothstep(uA.y*1.25,uA.y*.7,p.y)); tourne(p,n,vec2(h,z0),sin(q)*am*.52*smoothstep(h*1.04,h*.62,p.y)); }
  else { vec2 d=vec2(sin(uN.z),cos(uN.z)); float w=smoothstep(0.,uN.w,dot(p.yz-uN.xy,d)); tourne(p,n,uN.xy,(anim.z+sin(ph*2.)*am*.05)*w);
    if(c>24.5&&c<25.5) p.z+=sin(uTime*1.6+anim.w*9.)*.22*max(0.,abs(p.x)-h*.24);
    if(c>25.5&&c<26.5){ float l=max(0.,length(p.yz-vec2(h*1.3,uA.w-h*.42))-.05*h); p.x+=sin(uTime*(1.8+am*3.)+anim.w*7.)*l*.42; } }
  if(uM.y>.5) p.x+=sin(ph*.5+p.z*1.5)*(.03+.09*am)*abs(p.z); p.y+=am*.022*h*abs(sin(ph)); }`;
const MOTIF = {
  1: `{ float y=vObj.y, z=vObj.z; vec3 q=vec3(vObj.x*1.5,y,z)*4.4, i=floor(q); float a=9.,b=9.; for(int x=-1;x<2;x++)for(int k=-1;k<2;k++)for(int l=-1;l<2;l++){ vec3 g=i+vec3(x,k,l); vec3 o=g+.5+.36*vec3(h1(g)-.5,h1(g+7.1)-.5,h1(g+3.7)-.5)*2.; float d=length(q-o); if(d<a){b=a;a=d;} else b=min(b,d); } float e=smoothstep(.06,.17,b-a)*smoothstep(.75,1.35,y)*(1.-smoothstep(1.62,1.9,z)*step(4.5,y)); diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.24,.095,.03),vec3(.13,.045,.014),smoothstep(.0,.5,b-a)*.6),e*.93); }`,
  2: `{ float y=vObj.y, z=vObj.z, t; float pat=smoothstep(.82,.66,y); float cou=smoothstep(.42,.62,z)*smoothstep(1.1,1.25,y); float a=z*19.+sin(y*7.)*.7+smoothstep(-.2,-.7,z)*(y-1.)*-13.; a=mix(a,(z*.75+y*.75)*27.,cou); a=mix(a,y*52.,pat); t=sin(a+vn(vObj*9.)*1.6); float w=fwidth(a)*.9+.18; float e=smoothstep(-w,w,t+.05)*smoothstep(-.9,-.45,vWN.y+ .25); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.018,.014,.012),e*.95); }`,
  3: `{ vec3 q=vObj*vec3(3.1,3.1,2.4); vec2 g=vec2(q.z+.0,q.x*.8+q.y*1.2); vec2 i=floor(g),f=fract(g)-.5; float d=length(f); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.75,.82,.8),smoothstep(.24,.15,d)*smoothstep(-.35,.1,vObj.y)*.85); }` };
function pelage(k) {
  const m = META[k], mat = packMat({ grain: 0 }), o = mat.onBeforeCompile, u = { uA: { value: new T.Vector4(m.hanche || 1, m.genou || .5, m.zav || 0, m.zar || 0) }, uN: { value: new T.Vector4(...(m.cou || [0, 0, 0, 1])) }, uM: { value: new T.Vector3(m.nage || 0, m.onde || 0, m.l || 1) } }; u.uFq = { value: m.nage ? 3 : 60 / (m.h || 1) };
  const vtx = s => { Object.assign(s.uniforms, u, { uTime: U.uTime }); s.vertexShader = s.vertexShader.replace('attribute vec4 prp;', 'attribute vec4 prp;' + ANIME).replace('#include <beginnormal_vertex>', 'vec3 dP=position,dN=normal; anime(dP,dN);\n#include <beginnormal_vertex>\nobjectNormal=dN;').replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed=dP;').replace('step(127.,prp.z)', '1.'); };
  mat.onBeforeCompile = s => { o(s); vtx(s); s.fragmentShader = s.fragmentShader.replace('varying vec3 vC;', 'varying vec3 vC; varying vec3 vObj; uniform float uFq;').replace('diffuseColor.rgb=vC;', `diffuseColor.rgb=vC; ${MOTIF[m.motif] || ''} { float a=length(fwidth(vObj))*uFq; float n=vn(vObj*vec3(1.,.7,.55)*uFq)*.6+vn(vObj*uFq*2.3)*.4; diffuseColor.rgb*=1.+(n-.5)*.42*(1.-smoothstep(.3,1.1,a)); }`); };
  mat.customProgramCacheKey = () => 'faune' + (m.motif || 0);
  const dm = new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking }); dm.onBeforeCompile = s => { Object.assign(s.uniforms, u, { uTime: U.uTime }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 prp;' + ANIME).replace('#include <begin_vertex>', '#include <begin_vertex>\n{ vec3 dN=normal; anime(transformed,dN); }'); }; dm.customProgramCacheKey = () => 'fauneOmbre';
  return [mat, dm];
}
export class Troupeau { // instances d'une espèce
  constructor(k, n, scene) { const [mat, dm] = pelage(k); this.lot = new Lot(GEO[k], mat, n, scene, true); this.an = new T.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(T.DynamicDrawUsage); this.lot.m.geometry.setAttribute('anim', this.an); this.lot.m.customDepthMaterial = dm; this.hi = this.lot.m.geometry.index; this.lo = GEO[k].userData.lod; }
  begin() { this.lot.begin(); this.pres = 1e9; }
  push(m, ph, am, cou, sd, r = 1, g = 1, b = 1, d = 0) { if (this.lot.k >= this.lot.n) return; this.an.setXYZW(this.lot.k, ph, am, cou, sd); this.lot.push(m, r, g, b, 0); this.pres = min(this.pres, d); }
  end(L = 1) { this.lot.end(); if (this.lot.k) { this.an.needsUpdate = true; const i = this.lo && this.pres > L ? this.lo : this.hi, g = this.lot.m.geometry; if (g.index !== i) g.setIndex(i); } }
}

// [nom affiché, points de vie, marche, course, distance de fuite ou d'attaque, dégâts]
const ESP = {
  elephant: ['Éléphant', 900, 1.3, 7.5, 7, 45], girafe: ['Girafe', 300, 1.4, 9, 13, 0], lion: ['Lion', 180, 1.2, 9.5, 17, 24], lionne: ['Lionne', 150, 1.2, 10, 19, 20], zebre: ['Zèbre', 140, 1.3, 11, 18, 0], antilope: ['Antilope', 60, 1.2, 12, 24, 0], bovin: ['Buffle', 350, 1.1, 8.5, 8, 30], phacochere: ['Phacochère', 90, 1.1, 8, 15, 0],
  hippo: ['Hippopotame', 600, .8, 6, 8, 45], croco: ['Crocodile', 200, .6, 5, 7, 32], chien: ['Chien', 45, 1.3, 6.5, 0, 6], chat: ['Chat', 25, .8, 7, 4, 0], chevre: ['Chèvre', 45, .8, 5, 4, 0], poule: ['Poule', 10, .5, 3.6, 2.6, 0],
  baleine: ['Baleine', 2500, 2.6, 5, 0, 0], dauphin: ['Dauphin', 120, 5, 11, 0, 0], requin_baleine: ['Requin-baleine', 1500, 1.6, 3, 0, 0], manta: ['Raie manta', 150, 1.8, 4, 0, 0] };
const ATT = { elephant: 1, lion: 1, lionne: 1, bovin: 1, hippo: 1, croco: 1 }, ROBES = { chien: ['#ffffff', '#6d625a', '#d8b98a', '#8a6a55', '#fff3dc'], chat: ['#ffffff', '#4a4642', '#ffb978', '#fff6ea'], chevre: ['#ffffff', '#b98a62', '#6b5a50', '#ffffff'], poule: ['#ffffff', '#fff0d8', '#55423a'] }, C = new T.Color();
const F = { l: [], lots: {}, par: {} }; export const liste = F.l; let X;
const eau = (x, z) => groundH(x, z) < WATER - .5;
function ne(k, x, z, o = {}) { const e = ESP[k], a = { k, e, bete: 1, x, z, y: 0, yaw: random() * 6.28, v: 0, ph: random() * 6, am: 0, cou: 0, sd: random(), hp: e[1], t: random() * 6, st: 'broute', s: al(.9, 1.08), but: null, on: true, down: false, vx: 0, vz: 0, m: META[k], tint: [1, 1, 1], ...o }; if (o.petit) a.s = al(.5, .62); const R = ROBES[k]; if (R) { C.set(pick(R)); a.tint = [C.r, C.g, C.b]; } a.x0 = x; a.z0 = z; a.y = o.mer ? o.y : solY(a); F.l.push(a); (F.par[k] ||= []).push(a); return a; }
function solY(a) { const g = groundH(a.x, a.z); if (a.zone === 'riv' && g < WATER) return max(g, WATER - (a.m.eau || 0) * a.s); return a.rue ? floorY(a.x, a.z) : max(0, g > -.05 ? 0 : g); }

export function installe(ctx) {
  X = ctx; const q = ctx.qualite === 'bas' ? .6 : 1, [x0, z0, x1, z1] = SAVANE, tr = (k, n, x, z, r, o) => { for (let i = 0; i < max(1, Math.round(n * q)); i++) ne(k, cl(x + al(-r, r), x0 + 6, x1 - 6), cl(z + al(-r, r), z0 + 6, z1 - 6), { zone: 'sav', petit: i && i % 4 === 3, ...o }); };
  tr('elephant', 5, -60, -560, 20); tr('girafe', 5, 60, -500, 24); tr('zebre', 8, -140, -500, 20); tr('antilope', 11, 140, -570, 26); tr('bovin', 6, 180, -480, 18); tr('phacochere', 4, -180, -590, 14); ne('lion', -10, -612, { zone: 'sav' }); for (let i = 0; i < 3; i++) ne('lionne', -4 + i * 6, -606 + i * 3, { zone: 'sav' });
  for (let i = 0; i < 6; i++) ne('hippo', -120 + i * 38 + al(-8, 8), -362 + al(-4, 4), { zone: 'riv', petit: i === 5 }); for (let i = 0; i < 7; i++) { const b = i % 2; ne('croco', -190 + i * 66 + al(-8, 8), b ? -383 + al(-3, 2) : -362 + al(-6, 6), { zone: 'riv', berge: b }); }
  for (const [k, n] of [['chien', 9], ['chat', 8], ['chevre', 7], ['poule', 12]]) for (let i = 0; i < n * q; i++) ne(k, 1e5, 1e5, { rue: 1, on: false });
  const mer = (k, x, z, y, r, o) => ne(k, x, z, { mer: 1, y, r, a: random() * 6.28, ...o }); mer('baleine', 40, 500, -7, 70); mer('baleine', -120, 520, -8, 60, { s: .72 }); mer('requin_baleine', 150, 470, -6, 45); for (let i = 0; i < 3; i++) mer('manta', 90 + i * 18, 400 + i * 14, -6 - i, 24 + i * 6); for (let i = 0; i < 7; i++) mer('dauphin', 0, 380, -2, 60, { a: i * .11, dec: i });
  for (const k in F.par) F.lots[k] = new Troupeau(k, F.par[k].length, ctx.scene); return F;
}
export function ajoute(k, x, z, o) { return ne(k, x, z, o); }
/** Coup reçu. */
export function touche(a, d, dx, dz, par) {
  if (a.down) return; a.hp -= d; a.peur = 9; a.fx = a.x - dx; a.fz = a.z - dz; if (ATT[a.k]) a.colere = 10; else if (a.k === 'chien' && random() < .6) a.colere = 6; for (const b of F.par[a.k]) if (b !== a && !b.down && hypot(b.x - a.x, b.z - a.z) < 35) { b.peur = 8; b.fx = a.x; b.fz = a.z; if (ATT[a.k] && random() < .5) b.colere = 8; }
  if (a.hp <= 0) { a.down = true; a.tm = a.rue ? 14 : 40; a.chute = 0; if (par === 'p') { const g = Math.round(({ elephant: 20000, lion: 15000, lionne: 10000, hippo: 12000, croco: 9000, girafe: 8000, bovin: 7000, baleine: 30000 }[a.k] || 1200) / 50) * 50; X.billets(a.x, a.z, g); if (a.rue) X.crime(6); } }
}
/** Souffle d'une explosion. */
export function souffle(x, y, z, r, dmg, par) { for (const a of F.l) if (a.on && !a.down) { const dx = a.x - x, dz = a.z - z, d = hypot(dx, dz, (a.y + .5 - y)); if (d < r * 1.5) touche(a, dmg * (1 - d / (r * 1.5)) * 2, dx / (d + .1), dz / (d + .1), par); else if (d < 70) { a.peur = 7; a.fx = x; a.fz = z; } } }
export function bruit(x, z, r) { for (const a of F.l) if (a.on && !a.down && !a.mer && hypot(a.x - x, a.z - z) < r) { a.peur = 5; a.fx = x; a.fz = z; } }
/** Premier animal sur la trajectoire d'un tir : [distance, animal]. */
export function vise(o, d, mx) { let best = mx, q = null; for (const a of F.l) { if (!a.on || a.down) continue; const dx = a.x - o.x, dz = a.z - o.z; if (abs(dx) + abs(dz) > mx * 1.5) continue; const R = (a.m.ray || .5) * a.s, h = (a.m.nage ? 0 : (a.m.hanche || .5) * a.s), dy = a.y + h - o.y, t = dx * d.x + dy * d.y + dz * d.z; if (t < 0 || t - R > best) continue; const ex = o.x + d.x * t - a.x, ey = o.y + d.y * t - a.y - h, ez = o.z + d.z * t - a.z, k = a.m.h ? a.m.h * a.s * .5 / R : 1; if (ex * ex + ez * ez + ey * ey / max(.5, k * k) < R * R * .8) { best = max(.1, t - R * .6); q = a; } } return q ? [best, q] : null; }

const SONS = { chien: 'aboie', chat: 'miaule', chevre: 'bele', poule: 'glousse', lion: 'rugit', lionne: 'rugit', elephant: 'barrit', hippo: 'grogne' };
function placeRue(a, p, G) { // près du joueur, hors de sa vue
  for (let i = 0; i < 6; i++) { let x, z; if (a.k !== 'chat' && random() < .3) { const w = random() * 6.28, r = al(25, 60); x = p.x + sin(w) * r; z = p.z + cos(w) * r; } else { const l = blocks.filter(b => p.x > b.x0 - 50 && p.x < b.x1 + 50 && p.z > b.z0 - 50 && p.z < b.z1 + 50); if (!l.length) { if (a.k === 'chat') return; const w = random() * 6.28, r = al(25, 60); x = p.x + sin(w) * r; z = p.z + cos(w) * r; } else { const b = pick(l), s = al(1, 6); if (random() < .5) { x = al(b.x0, b.x1); z = random() < .5 ? b.z0 + s : b.z1 - s; } else { z = al(b.z0, b.z1); x = random() < .5 ? b.x0 + s : b.x1 - s; } } }
    const d = hypot(x - p.x, z - p.z); if (d < 12 || d > 65 || d < 40 && G.inView(x, z) || eau(x, z) || z < -368 || x < -700 && x > -850 && z > 40 && z < 200 /* l'hôtel et sa plage */ || abs(x + 570) < 108 && abs(z + 20) < 84 || collide(V.set(x, 0, z), .5, .2)) continue; Object.assign(a, { x, z, x0: x, z0: z, on: true, down: false, hp: a.e[1], v: 0, peur: 0, colere: 0, chute: 0, st: 'broute', t: random() * 4, suit: a.k === 'chien' && random() < .3 }); a.y = solY(a); return; } }
export function vie(dt, G, cam) {
  const p = G.p, px = p.x, pz = p.z, dedans = p.inside || p.espace, haut = p.y > 25, cx = cam.position.x, cz = cam.position.z, cy = cam.position.y; for (const k in F.lots) F.lots[k].begin(); if (dedans) { for (const k in F.lots) F.lots[k].end(); return; }
  const portee = 230 + min(420, max(0, cy - 10) * 2);
  for (const a of F.l) {
    const e = a.e; if (a.rue) { if (!a.on) { if (!haut && random() < dt * 1.5) placeRue(a, p, G); continue; } if (hypot(a.x - px, a.z - pz) > 80 || a.down && (a.tm -= dt) < 0) { a.on = false; continue; } }
    const dcam = hypot(a.x - cx, a.z - cz, cy - a.y); if (a.mer) { marin(a, dt, G, dcam); continue; } if (dcam > portee && !a.down) continue; if (a.down && !a.rue && (a.tm -= dt) < 0) { a.down = false; a.hp = e[1]; a.chute = 0; a.x = a.x0; a.z = a.z0; a.y = solY(a); }
    const dx = px - a.x, dz = pz - a.z, d = hypot(dx, dz) || .01, pres = !haut && abs(p.y - a.y) < 5 && !p.train; let gx = 0, gz = 0, sp = 0; a.t -= dt; a.peur = max(0, (a.peur || 0) - dt); a.colere = max(0, (a.colere || 0) - dt);
    if (!a.down) {
      const seuil = e[4] * (p.veh ? 1.6 : p.speed > 4 ? 1.25 : 1), att = ATT[a.k];
      if (pres && !p.ko && d < seuil) { if (att && !p.veh) { if (!a.colere && random() < dt * (a.k[0] === 'l' ? .9 : .5)) { a.colere = 7; const s = SONS[a.k]; if (s) X.son(s, 1); } } else if (!a.suit && (a.k !== 'chien')) { a.peur = max(a.peur, 2.5); a.fx = px; a.fz = pz; } }
      if (a.colere && pres && !p.ko && d < 45 && !(p.veh && a.k !== 'elephant')) { gx = dx / d; gz = dz / d; sp = e[3]; const po = (a.m.ray || .5) * a.s * .9 + .9; if (d < po) { sp = 0; if ((a.cd = (a.cd || 0) - dt) < 0) { a.cd = 1.3; a.coup = .35; if (p.veh) { p.veh.hp -= 25; p.veh.vx += dx / d * 5; p.veh.vz += dz / d * 5; X.son('choc', 6); } else G.hurtPlayer(e[5], dx / d, dz / d, 'choc'); } } }
      else if (a.peur && a.fx != null) { const ex = a.x - a.fx, ez = a.z - a.fz, l = hypot(ex, ez) || 1, w = sin(a.sd * 40 + a.ph * .1) * .5; gx = (ex * cos(w) - ez * sin(w)) / l; gz = (ex * sin(w) + ez * cos(w)) / l; sp = e[3]; }
      else if (a.suit && pres && d < 25) { if (d > 2.6) { gx = dx / d; gz = dz / d; sp = d > 7 ? e[3] * .8 : e[2] * 1.4; } }
      else if (a.st === 'va') { const ex = a.but[0] - a.x, ez = a.but[1] - a.z, l = hypot(ex, ez); if (l < 1.2 || a.t < 0) { a.st = 'broute'; a.t = al(3, 12); } else { gx = ex / l; gz = ez / l; sp = e[2]; } }
      else if (a.t < 0) { a.st = 'va'; a.t = 22; const r = a.rue ? 10 : a.zone === 'riv' ? 16 : 30; a.but = [a.x0 + al(-r, r), a.z0 + al(-r, r) * (a.zone === 'riv' ? .4 : 1)]; if (random() < .12 && d < 30 && SONS[a.k]) X.son(SONS[a.k], cl(1 - d / 32)); }
      // limites du territoire
      if (a.zone === 'sav') { const [x0, z0, x1, z1] = SAVANE; if (a.x < x0) gx = 1; if (a.x > x1) gx = -1; if (a.z < z0) gz = 1; if (a.z > z1) gz = -1; } else if (a.zone === 'riv') { if (a.x < -215) gx = 1; if (a.x > 330) gx = -1; if (a.z > -349) gz = -1; if (a.z < -392) gz = 1; if (!a.berge && a.z < -374) gz = 1; if (a.berge && !a.colere && a.z > -379) gz = -1; }
    }
    const w = wrap(atan2(gx, gz) - a.yaw), ac = 1 - exp(-dt * 2.6); if (sp) a.yaw += cl(w, -1, 1) * min(1, dt * (sp > 3 ? 3.2 : 1.6)); a.v += (sp * (abs(w) > 1.6 ? .35 : 1) - a.v) * ac; const ox = a.x, oz = a.z; a.x += sin(a.yaw) * a.v * dt; a.z += cos(a.yaw) * a.v * dt; if (a.v > .05 && !a.zone) { V.set(a.x, 0, a.z); if (collide(V, a.m.ray * .7, a.y + .2)) { a.x = V.x; a.z = V.z; a.yaw += dt * 2.5 * (a.sd > .5 ? 1 : -1); } } else if (a.zone === 'sav' && a.v > .05) { V.set(a.x, 0, a.z); if (collide(V, .6, .3)) { a.x = V.x; a.z = V.z; } } if (a.zone !== 'riv' && eau(a.x, a.z)) { a.x = ox; a.z = oz; a.yaw += .5; a.but = [a.x0, a.z0]; }
    a.vx = sin(a.yaw) * a.v; a.vz = cos(a.yaw) * a.v; a.y += (solY(a) - a.y) * min(1, dt * 6); a.ph += dt * a.v / ((a.m.pas || 1) * a.s) * 6.28 * (a.v > 3 ? .62 : 1); a.am += (cl(a.v / e[2], 0, 1) * (a.v > 3 ? 1.5 : 1) - a.am) * min(1, dt * 6);
    const br = !a.down && a.v < .2 && a.st === 'broute' && !/lion|croco|chat|chien/.test(a.k), cou = a.down ? -.2 : a.coup > 0 ? .35 : br ? (a.k === 'girafe' ? -.12 : a.k === 'elephant' ? -.10 : a.k === 'poule' ? (sin(X.t() * 5 + a.sd * 9) > .2 ? -1.1 : 0) : -.95) + sin(X.t() * .9 + a.sd * 20) * .06 : sin(X.t() * .5 + a.sd * 20) * .07; a.coup = max(0, (a.coup || 0) - dt); a.cou += (cou - a.cou) * min(1, dt * (a.k === 'poule' ? 14 : 2.4)); a.chute = a.down ? min(1, (a.chute || 0) + dt * 1.8) : 0;
    if (a.zone === 'riv' && a.v > .3 && eau(a.x, a.z) && d < 50 && random() < dt * 5) X.puff(a.x + sin(a.yaw) * 1.4, WATER + .05, a.z + cos(a.yaw) * 1.4, { col: '#e8f0ea', g0: .2, g1: 1, a: .4, d: .6 });
    if (dcam < portee) { const c = a.chute * a.chute * (3 - 2 * a.chute), b = a.m.bord ?? (a.m.ray || .5) * .42; E.set(0, a.yaw, c * 1.45, 'YXZ'); M.compose(V.set(a.x, a.y + c * b * a.s, a.z), Q.setFromEuler(E), S.setScalar(a.s)); F.lots[a.k].push(M, a.ph, a.am, a.cou, a.sd, ...a.tint, dcam); }
  }
  for (const k in F.lots) F.lots[k].end((META[k].h || 3) * 11);
}
function marin(a, dt, G, dcam) { // grands animaux de la mer : ronde lente, surface, sauts
  const p = G.p, e = a.e, v = e[2] * (a.peur > 0 ? 2 : 1); a.peur = max(0, (a.peur || 0) - dt); a.t -= dt; if (a.down) { a.y += (WATER - .3 - a.y) * min(1, dt * .4); a.chute = min(1, (a.chute || 0) + dt * .4); if ((a.tm -= dt) < 0) { a.down = false; a.hp = e[1]; a.chute = 0; } }
  else { let gx, gz; const ch = a.k === 'dauphin'; if (ch && !a.dec) { a.a += dt * .07; const suit = p.veh?.k === 'jetski' && p.z > 300; gx = suit ? p.x + 7 : a.x0 + sin(a.a) * a.r * 2; gz = suit ? p.z + 7 : a.z0 + cos(a.a) * a.r * .5; F.chef = a; } else if (ch) { const c = F.chef, i = a.dec; gx = c.x - sin(c.yaw) * i * 1.7 + cos(c.yaw) * (i % 2 ? 2.4 : -2.4); gz = c.z - cos(c.yaw) * i * 1.7 - sin(c.yaw) * (i % 2 ? 2.4 : -2.4); } else { a.a += dt * v / a.r; gx = a.x0 + sin(a.a + .3) * a.r; gz = a.z0 + cos(a.a + .3) * a.r * .55; }
    const dx = gx - a.x, dz = max(gz, 300) - a.z, d = hypot(dx, dz), w = wrap(atan2(dx, dz) - a.yaw); a.yaw += cl(w, -.7, .7) * dt * (ch ? 2.6 : .5); a.v += ((ch ? min(e[3], 2 + d * .7) : v) - a.v) * min(1, dt); a.x += sin(a.yaw) * a.v * dt; a.z += cos(a.yaw) * a.v * dt; const fond = groundH(a.x, a.z), R = (a.m.ray || 1) * a.s * .55, oy = a.y;
    if (a.vol) { a.vy -= 9.8 * dt; a.y += a.vy * dt; if (a.vy < 0 && a.y < WATER - R) { a.vol = 0; if (dcam < 160) { for (let i = 0; i < (ch ? 3 : 16); i++) X.puff(a.x + al(-1, 1) * R * 2, WATER + .2, a.z + al(-1, 1) * R * 2, { col: '#eef7f7', g0: ch ? .3 : 1.2, g1: ch ? 1.2 : 5, a: .6, d: 1.2, v: ch ? 2 : 6 }); X.son('eau', 1); } } }
    else { let but; if (ch) { but = -1.6; if (a.t < 0) { a.t = al(2.2, 5); a.vol = 1; a.vy = al(5, 7); } } else if (a.k === 'baleine') { const c = (X.t() * .035 + a.sd) % 1; but = c < .3 ? WATER - 1.15 * a.s : -6.5; if (c < .3 && (a.jet = (a.jet || 0) - dt) < 0 && a.y > WATER - 2) { a.jet = 5; if (dcam < 260) for (let i = 0; i < 9; i++) X.puff(a.x + sin(a.yaw) * 3.4 * a.s + al(-.2, .2), a.y + 1.6 * a.s + i * .45, a.z + cos(a.yaw) * 3.4 * a.s, { col: '#f3fafa', g0: .4, g1: 1.6 + i * .16, a: .55, d: 1.6, v: .8 }); } if (a.t < 0) { a.t = al(28, 60); if (dcam < 320) { a.vol = 1; a.vy = 12.5; } } } else but = a.k === 'manta' ? fond + 2.4 : -4.5 + sin(X.t() * .1) * 2.6; a.y += (max(but, fond + R + .3) - a.y) * min(1, dt * .7); } a.tang = (a.tang || 0) + (cl((a.y - oy) / max(dt, .001) / max(3, a.v) * (a.vol ? .8 : .7), -1.1, 1.1) - (a.tang || 0)) * min(1, dt * 5); }
  a.ph += dt * (a.k === 'dauphin' ? 9 : a.k === 'manta' ? 1.9 : 1.5) * (.5 + a.v / e[2] * .5); if (dcam < 420) { E.set(-(a.tang || 0), a.yaw, (a.chute || 0) * 2.6, 'YXZ'); M.compose(V.set(a.x, a.y, a.z), Q.setFromEuler(E), S.setScalar(a.s)); F.lots[a.k].push(M, a.ph, 1, 0, a.sd, 1, 1, 1, dcam); }
}
