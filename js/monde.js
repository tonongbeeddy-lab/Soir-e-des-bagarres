// Cotonou en miniature : plan, sols, routes, bâtiments, eau, ciel, collisions. Nord = -z, mer au sud (+z).
import * as T from 'three';
import { CIEL, GEO, Lot, POSES, packMat, ombreLegere, U, B2, legere } from './pack.js';
import { sols, batir, lignes, lieuY, fondY, comptoirs, PARC, EXPO, AUTO, MER, HELI } from './lieux.js';
export { comptoirs, PARC, EXPO };
export const RX = [-300, -100, 100, 300], RZ = [150, 0, -150, -300], SEA = 224, LAG = 356, RIV = [-378, -346], WATER = -.35;
export const STAR = { x: -100, z: -150, r0: 27, r1: 42 };
export const SAPIN = [31, 191], ETAL = [-12, 173];   // étal : la vendeuse de pain est debout à ce point
export const LIEUX = { amazone: [0, 197], avion: [-205, 203], arche: [-480, 203], etoile: [-100, -150], palais: [0, 95], tokpa: [332, -110], port: [215, 200], riviere: [40, -340], ganvie: [420, -190] };
const rng = (s => () => (s = Math.imul(s ^ s >>> 15, 2246822519) + 0x9e3779b9 | 0, ((s ^ s >>> 13) >>> 0) / 4294967296))(77);
const ss = (a, b, v) => { v = Math.min(1, Math.max(0, (v - a) / (b - a))); return v * v * (3 - 2 * v); };

// ------------------------------------------------------------------ relief
/** Deuxième ville (js/savalou.js), loin au nord : son sol, son décor et ses lampadaires prennent la place de ceux de Cotonou. */
export const VILLE = { on: 0, sol: null, pieds: null, vue: null, lampes: null, coin: null, ouest: null, hotel: null, hotelVue: null, bassin: null, fosse: null, nature: null }, AILLEURS = -3000, BASSIN = [-816, 92, -740, 114];
export function groundH(x, z) {
  if (z < AILLEURS && VILLE.sol) return VILLE.sol(x, z);
  if (z > 640 && VILLE.fosse) return VILLE.fosse(x, z); // le grand fond, au large
  if (x < -720 && x > -846 && z > 90 && z < 116 && VILLE.bassin) { const b = VILLE.bassin(x, z); if (b !== null) return b; }
  let h = 0; if (z > SEA - 14) h = -.05 * (z - SEA + 14) - .004 * Math.max(0, z - SEA + 4) ** 2;
  if (z < 80 && x > LAG - 8) h = Math.min(h, -ss(LAG - 8, LAG + 12, x) * ss(80, 55, z) * 3);
  if (x > -230 && z < RIV[1] + 7) h = Math.min(h, -ss(RIV[1] + 7, RIV[1] - 7, z) * ss(RIV[0] - 7, RIV[0] + 7, z) * ss(-230, -210, x) * 2.6);
  return z > 236 ? Math.max(h, fondY(x, z)) : Math.max(h, -4);
}
const inArche = (x, z) => Math.abs(x + 480) < 22 && z > 158 && z < 222;
/** Sol sous les pieds, trottoirs compris. y : hauteur de celui qui demande, pour savoir s'il est sur un pont ou dessous. */
export function floorY(x, z, y) {
  if (z < AILLEURS && VILLE.pieds) return VILLE.pieds(x, z, y); if (x > 322 && z > 90 && z < 150 && VILLE.coin) { const c = VILLE.coin(x, z); if (c) return c; }
  if (x < -880 && z > -200 && VILLE.ouest) { const o = VILLE.ouest(x, z, y); if (o !== null) return o; }
  if (x < -720 && x > -846 && z > 47 && z < 142 && VILLE.hotel) { const o = VILLE.hotel(x, z, y); if (o !== null) return o; }
  if (x < -375 || z > 110 || z < -414) { const l = lieuY(x, z); if (l !== null) return l; }
  if (inArche(x, z) ) { const dx = Math.abs(x + 480), dz = Math.abs(z - 203); if (dx < 12 && dz < 3.7) return 1.05; if (dx < 13 && dz < 4.5) return .7; return .06; }
  if (Math.abs(x) < 46 && z > 160 && z < 216) { const d = Math.max(Math.abs(x), Math.abs(z - 197)); return d < 13 ? 1 : .15; }
  for (const b of blocks) if (x > b.x0 && x < b.x1 && z > b.z0 && z < b.z1) { const dx = Math.hypot(x - STAR.x, z - STAR.z); return dx < STAR.r1 + .2 ? .02 : .15; }
  const d = Math.hypot(x - STAR.x, z - STAR.z); if (d < 13) return d < 6 ? .7 : .36; if (d < STAR.r0) return .16;
  return Math.max(groundH(x, z), 0 > groundH(x, z) ? -99 : 0);
}
export const isWater = (x, z) => groundH(x, z) < WATER - .75;

// ------------------------------------------------------------------ collisions
const CELL = 16, grid = new Map(); const key = (i, j) => i * 4096 + j;
export function addBox(cx, cz, hx, hz, rot = 0, h = 30) {
  const b = { cx, cz, hx, hz, c: Math.cos(rot), s: Math.sin(rot), h, q: 0 }, r = Math.hypot(hx, hz);
  for (let i = Math.floor((cx - r) / CELL); i <= Math.floor((cx + r) / CELL); i++) for (let j = Math.floor((cz - r) / CELL); j <= Math.floor((cz + r) / CELL); j++) { const k = key(i, j); if (!grid.has(k)) grid.set(k, []); grid.get(k).push(b); } return b;
}
/** Obstacles dont le centre est à moins de r mètres, plus petits que t. */
export const boites = (x, z, r, t = 2.4) => { const l = []; near(x, z, r, b => { if (Math.hypot(b.cx - x, b.cz - z) < r + (t > 3 ? 0 : 0) && Math.max(b.hx, b.hz) < t) l.push(b); }); return l; };
export const addPole = (x, z, r = .2, h = 8) => { const b = addBox(x, z, r, r, 0, h); b.pole = 1; return b; };
let qn = 1; const near = (x, z, r, f) => { qn++; for (let i = Math.floor((x - r) / CELL); i <= Math.floor((x + r) / CELL); i++) for (let j = Math.floor((z - r) / CELL); j <= Math.floor((z + r) / CELL); j++) { const l = grid.get(key(i, j)); if (l) for (const b of l) if (b.q !== qn) { b.q = qn; if (f(b)) return true; } } return false; };
/** Repousse un cercle hors des obstacles ; renvoie la normale du choc ou null. */
export function collide(p, r, y = 0) {
  let hit = null; near(p.x, p.z, r + .5, b => {
    if (y > b.h || b.y0 > y + 1.5) return; const dx = p.x - b.cx, dz = p.z - b.cz, lx = dx * b.c - dz * b.s, lz = dx * b.s + dz * b.c, qx = Math.max(-b.hx, Math.min(b.hx, lx)), qz = Math.max(-b.hz, Math.min(b.hz, lz)); let ex = lx - qx, ez = lz - qz, d = Math.hypot(ex, ez);
    if (d >= r) return; let nx, nz, pen; if (d > 1e-5) { nx = ex / d; nz = ez / d; pen = r - d; } else { const ax = b.hx - Math.abs(lx), az = b.hz - Math.abs(lz); if (ax < az) { nx = Math.sign(lx) || 1; nz = 0; pen = ax + r; } else { nx = 0; nz = Math.sign(lz) || 1; pen = az + r; } }
    const wx = nx * b.c + nz * b.s, wz = -nx * b.s + nz * b.c; p.x += wx * pen; p.z += wz * pen; hit = { x: wx, z: wz, pen, b };
  }); return hit;
}
/** Distance libre le long d'un rayon horizontal incliné (caméra, tirs). */
export function ray(o, d, max) {
  let best = max; const L = Math.hypot(d.x, d.z) || 1e-6, seen = ++qn; let t = 0; while (t < best) {
    const l = grid.get(key(Math.floor((o.x + d.x * t) / CELL), Math.floor((o.z + d.z * t) / CELL)));
    if (l) for (const b of l) { if (b.q === seen) continue; b.q = seen; const dx = o.x - b.cx, dz = o.z - b.cz, lx = dx * b.c - dz * b.s, lz = dx * b.s + dz * b.c, rx = d.x * b.c - d.z * b.s, rz = d.x * b.s + d.z * b.c; let a = 0, e = best; for (const [p, v, h] of [[lx, rx, b.hx], [lz, rz, b.hz]]) { if (Math.abs(v) < 1e-7) { if (Math.abs(p) > h) { a = 9e9; } continue; } let t0 = (-h - p) / v, t1 = (h - p) / v; if (t0 > t1) [t0, t1] = [t1, t0]; a = Math.max(a, t0); e = Math.min(e, t1); } if (a < e && a < best) { const y = o.y + d.y * a; if (y < b.h && y > (b.y0 || -99)) best = a; } }
    t += CELL * .5 / L;
  } return best;
}

// ------------------------------------------------------------------ textures de sol (hauteur -> couleur + relief)
function noiseTex(S, seed) { const p = new Float32Array(S * S), r = rng; return (oct) => { p.fill(0); let amp = 1; for (const c of oct) { const g = Float32Array.from({ length: c * c }, r); for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const u = x / S * c, v = y / S * c, i = u | 0, j = v | 0, fx = ss(0, 1, u - i), fy = ss(0, 1, v - j), a = g[(j % c) * c + i % c], b = g[(j % c) * c + (i + 1) % c], e = g[((j + 1) % c) * c + i % c], f = g[((j + 1) % c) * c + (i + 1) % c]; p[y * S + x] += (a + (b - a) * fx + (e - a) * fy + (a - b - e + f) * fx * fy - .5) * amp; } amp *= .62; } return p; }; }
function groundTex(kind) {
  const S = 512, N = noiseTex(S), h = N(kind === 'sable' ? [6, 13, 26, 60, 128, 256] : [4, 16, 64, 128, 256]).slice(), f = N([256, 512]).slice(), cv = document.createElement('canvas'), nv = document.createElement('canvas'); cv.width = cv.height = nv.width = nv.height = S; const g = cv.getContext('2d'), gn = nv.getContext('2d'), d = g.createImageData(S, S), n = gn.createImageData(S, S), H = new Float32Array(S * S), C = [0, 0, 0];
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const i = y * S + x; let b = h[i], q = f[i], l = 1, hh = b, c;
    if (kind === 'bitume') { l = .92 + b * .22 + q * .38; hh = q * .6; c = [86, 84, 83]; const cr = Math.abs(h[(i * 3) % (S * S)] + h[i] * .7); if (cr < .006) l *= .72; }
    if (kind === 'sable') { const rip = Math.sin((y + b * 90) * .11) * .12; l = 1 + b * .22 + q * .18 + rip * .35; hh = b * 1.6 + rip + q * .22; c = [205, 163, 112]; }
    if (kind === 'terre') { l = 1 + b * .3 + q * .3; hh = b * .8 + q * .5; c = [158, 104, 70]; if (q > .42) { l *= 1.25; hh += .3; } }
    if (kind === 'herbe') { l = .8 + b * .4 + q * .75; hh = q * 1.2; c = [84, 118, 44]; }
    if (kind === 'pave' || kind === 'brique') { const w = kind === 'pave' ? 64 : 64, hgt = kind === 'pave' ? 64 : 32, row = y / hgt | 0, xx = kind === 'pave' ? x : x + (row & 1) * 32, ex = xx % w, ey = y % hgt, j = Math.min(ex, w - ex, ey, hgt - ey), t = Math.sin((xx / w | 0) * 37.7 + row * 91.3) * .5; l = 1 + b * .22 + q * .2 + t * .1; hh = Math.min(1, j / 2.5) * .6 + q * .16 + t * .08; if (j < 1.6) l *= .62; c = kind === 'pave' ? [178, 160, 138] : [142, 96, 82]; }
    H[i] = hh; d.data.set([c[0] * l, c[1] * l, c[2] * l, 255], i * 4);
  }
  const k = { bitume: 1.6, sable: 2.6, terre: 2, herbe: 2.4, pave: 2.2, brique: 2.2 }[kind]; for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const i = y * S + x, dx = (H[y * S + (x + 1) % S] - H[y * S + (x + S - 1) % S]) * k, dy = (H[((y + 1) % S) * S + x] - H[((y + S - 1) % S) * S + x]) * k, m = 1 / Math.hypot(dx, dy, 1); n.data.set([(-dx * m * .5 + .5) * 255, (dy * m * .5 + .5) * 255, (m * .5 + .5) * 255, 255], i * 4); }
  g.putImageData(d, 0, 0); gn.putImageData(n, 0, 0); const mk = (c, srgb) => { const t = legere(new T.CanvasTexture(c)); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = NET; if (srgb) t.colorSpace = T.SRGBColorSpace; return t; }; return [mk(cv, 1), mk(nv)];
}
export const NOISE = `float hh(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} float nz(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x),f.y);}`;
const NOISE_E = NOISE.replace(/float nz\(.*$/, 'uniform sampler2D uB2; float nz(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);ivec2 a=ivec2(i)&255,b=(a+1)&255;return mix(mix(texelFetch(uB2,a,0).r,texelFetch(uB2,ivec2(b.x,a.y),0).r,f.x),mix(texelFetch(uB2,ivec2(a.x,b.y),0).r,texelFetch(uB2,b,0).r,f.x),f.y);}'); // surfaces lisses (eau)
export const NOISE_T = NOISE.replace(/float nz\(.*$/, 'uniform sampler2D uB2; float nz(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return texture2D(uB2,(i+f+.5)/256.).r;}');
export const CAUS = v => `(pow(1.-abs(sin(${v}.x*.9+sin(${v}.z*.7+uTime*.9)*1.3+uTime*.6))*abs(cos(${v}.z*1.0+sin(${v}.x*.8-uTime*.7)*1.2)),6.)*2.2-.15)`;
let NET = 16; // finesse des sols vus en biais
const TEX = {}, MOY = { bitume: '.095', sable: '.40', terre: '.16', herbe: '.105', pave: '.36', brique: '.15' };
// campagne vue du ciel : champs, haies, forêts, villages, rivières et lacs
const FAR = `
        float hr=max(smoothstep(-672.,-740.,vWp.z),smoothstep(-2000.,-2080.,vWp.x)*step(vWp.z,175.)); if(vWp.z<-436.){ float sv=nz(vWp.xz*.021)*.6+nz(vWp.xz*.09)*.4; float hv=dot(diffuseColor.rgb,vec3(.25,.6,.15)); diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(3.1,2.15,.80),vec3(2.3,1.95,.62),nz(vWp.xz*.05))*hv,(.45+.5*smoothstep(.25,.7,sv))*smoothstep(-436.,-452.,vWp.z)*smoothstep(-760.,-690.,vWp.z)); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.30,.16,.075),smoothstep(.66,.78,nz(vWp.xz*.035+40.)*.7+nz(vWp.xz*.3)*.3)*smoothstep(-440.,-456.,vWp.z)*.9); }
        if(hr>.001){ vec2 q=vWp.xz; float w1=nz(q*.0011)*6.28; vec2 c1=floor(q/420.); float an=hh(c1)*1.6-.8; mat2 ro=mat2(cos(an),-sin(an),sin(an),cos(an)); vec2 f=ro*q/vec2(74.,46.), ci=floor(f), fr=fract(f); float k=hh(ci+c1*7.); vec3 ch=k<.28?vec3(.10,.19,.035):k<.5?vec3(.20,.27,.06):k<.66?vec3(.42,.34,.13):k<.8?vec3(.27,.15,.075):vec3(.07,.14,.03);
          ch*=.82+.30*sin(ro[0].x*q.x*2.2+(ro*q).y*1.7)*smoothstep(500.,60.,vVd); ch*=.75+nz(q*.03)*.5; float hd=min(min(fr.x,1.-fr.x)*74.,min(fr.y,1.-fr.y)*46.); ch=mix(vec3(.035,.075,.02),ch,smoothstep(1.2,3.4,hd));
          float fo=smoothstep(.50,.58,nz(q*.0042)*.62+nz(q*.017)*.26+nz(q*.07)*.12); ch=mix(ch,vec3(.028,.072,.018)*(.55+nz(q*.16)*.95),fo);
          vec2 vl=floor(q/620.), vc=(vl+.5+(vec2(hh(vl+3.),hh(vl+9.))-.5)*.5)*620.; float vd=length(q-vc), vi=step(.42,hh(vl+1.7))*smoothstep(120.,60.,vd+nz(q*.05)*40.); vec2 m=fract(q/19.), mi=floor(q/19.); float mz=step(.22,m.x)*step(m.x,.80)*step(.25,m.y)*step(m.y,.78)*step(.25,hh(mi)); vec3 to=mix(vec3(.50,.17,.08),vec3(.62,.58,.50),step(.6,hh(mi+5.))); ch=mix(ch,mix(vec3(.36,.24,.14),to,mz),vi);
          float rt=min(abs(q.x+720.-60.*sin(q.y*.004)),abs(q.y+1240.-90.*sin(q.x*.0031))); ch=mix(vec3(.30,.27,.24),ch,smoothstep(3.,5.,rt));
          float riv=abs(q.x+340.-170.*sin(q.y*.0043)-60.*sin(q.y*.013)), ri2=abs(q.y+1630.-190.*sin(q.x*.0027)-50.*sin(q.x*.011)); float ea=min(riv-13.-nz(q*.01)*9.,ri2-17.); ea=min(ea,min(length((q-vec2(-1500.,-1050.))*vec2(1.,1.5))-190.-nz(q*.012)*70.,length((q-vec2(420.,-1480.))*vec2(1.4,1.))-150.-nz(q*.014)*60.)); ch=mix(vec3(.46,.39,.24),ch,smoothstep(1.,9.,ea)); lac=smoothstep(1.5,-1.5,ea)*hr; ch=mix(ch,mix(vec3(.05,.30,.30),vec3(.015,.12,.17),smoothstep(0.,-40.,ea)),smoothstep(1.5,-1.5,ea));
          diffuseColor.rgb=mix(diffuseColor.rgb,ch,hr); }`;
/** Remplace un sol calculé par sa photo, sans toucher aux matières déjà posées. */
export const solPhoto = (k, im) => { const n = ['bitume', 'sable', 'terre', 'herbe', 'pave', 'brique'][k]; (TEX[n] ||= groundTex(n)).forEach((t, j) => { t.dispose(); t.image = im[j]; t.needsUpdate = true; }); };
export function groundMat(kind, size, rough = .95, extra = '') { size *= kind === 'pave' ? .56 : kind === 'brique' ? .85 : 1;
  const [map, nm] = TEX[kind] ||= groundTex(kind); const m = new T.MeshStandardMaterial({ map, normalMap: nm, roughness: rough, metalness: 0, envMapIntensity: .55 });
  m.onBeforeCompile = s => {
    s.uniforms.uTime = U.uTime; s.uniforms.uNight = U.uNight; s.uniforms.uB2 = B2; if (extra === 'terrain') { const a = TEX.sable ||= groundTex('sable'); s.uniforms.tS = { value: a[0] }; s.uniforms.tG = { value: (TEX.herbe ||= groundTex('herbe'))[0] }; }
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp; varying float vVd;').replace('#include <uv_vertex>', `#include <uv_vertex>\nvec2 wuv=(modelMatrix*vec4(position,1.)).xz*${(1 / size).toFixed(5)}; vMapUv=wuv; vNormalMapUv=wuv; vWp=(modelMatrix*vec4(position,1.)).xyz; vVd=distance(cameraPosition,vWp);`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vWp; varying float vVd; ${NOISE_T} uniform float uNight,uTime; ${extra === 'terrain' ? 'uniform sampler2D tS,tG;' : ''}`).replace('#include <map_fragment>', `#include <map_fragment>
      float lac=0.; float big=nz(vWp.xz*.045)*.6+nz(vWp.xz*.19)*.4; ${/terre|sable|herbe|bitume/.test(kind) ? 'diffuseColor.rgb=mix(diffuseColor.rgb,texture2D(map,vMapUv.yx*.37+.31).rgb,.5);' : ''}
      ${extra === 'terrain' ? `float sand=smoothstep(158.,170.,vWp.z+big*8.); vec3 s1=mix(texture2D(tS,vWp.xz*.16).rgb,texture2D(tS,vWp.zx*.053).rgb,.45); float gr=max(smoothstep(-318.,-334.,vWp.z+big*14.),smoothstep(.56,.72,nz(vWp.xz*.07+9.)*.7+nz(vWp.xz*.6)*.3)*(1.-sand)*.85); vec3 g1=mix(texture2D(tG,vWp.xz*.35).rgb,texture2D(tG,vWp.zx*.11).rgb,.5);
        diffuseColor.rgb=mix(diffuseColor.rgb,g1,gr); diffuseColor.rgb=mix(diffuseColor.rgb,s1,sand); float wet=smoothstep(-.02,-.42,vWp.y); diffuseColor.rgb*=mix(1.,.62,wet); float fd=smoothstep(-1.2,-3.,vWp.y)*step(200.,vWp.z); diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.42,.40,.30),vec3(.16,.20,.13),smoothstep(.45,.7,nz(vWp.xz*.16)*.6+nz(vWp.xz*.7)*.4)),fd*.75); diffuseColor.rgb*=1.+fd*${CAUS('vWp')};${FAR}` : ''}
      { float pr=smoothstep(15.,2.5,vVd); if(pr>.01){ vec3 t=texture2D(map,vMapUv*4.7+.13).rgb; float l=dot(t,vec3(.33))/${MOY[kind]}; diffuseColor.rgb*=mix(1.,clamp(l,.45,1.7),pr*.8); } }
      diffuseColor.rgb*=.80+big*.40; ${extra === 'route' ? `diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.42,.27,.17),smoothstep(.62,.95,nz(vWp.xz*.11+3.)*.65+nz(vWp.xz*.9)*.35)*.55);` : ''}`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${extra === 'route' ? 'float pud=smoothstep(.70,.84,nz(vWp.xz*.085+31.)); roughnessFactor=mix(roughnessFactor,.42,pud); diffuseColor.rgb*=1.-pud*.38;' : extra === 'terrain' ? 'roughnessFactor=mix(roughnessFactor,.25,wet*.8); roughnessFactor=mix(roughnessFactor,.10,lac);' : ''}`);
  }; m.customProgramCacheKey = () => 'sol' + kind + extra + size; return m;
}
export class Quads { constructor() { this.p = []; this.n = []; this.i = []; }
  q(a, b, c, d, n = [0, 1, 0]) { const o = this.p.length / 3; this.p.push(...a, ...b, ...c, ...d); for (let k = 0; k < 4; k++) this.n.push(...n); this.i.push(o, o + 1, o + 2, o, o + 2, o + 3); }
  flat(x0, z0, x1, z1, y) { this.q([x0, y, z1], [x1, y, z1], [x1, y, z0], [x0, y, z0]); }
  slab(x0, z0, x1, z1, y) { this.flat(x0, z0, x1, z1, y); this.q([x0, 0, z1], [x1, 0, z1], [x1, y, z1], [x0, y, z1], [0, 0, 1]); this.q([x1, 0, z0], [x0, 0, z0], [x0, y, z0], [x1, y, z0], [0, 0, -1]); this.q([x1, 0, z1], [x1, 0, z0], [x1, y, z0], [x1, y, z1], [1, 0, 0]); this.q([x0, 0, z0], [x0, 0, z1], [x0, y, z1], [x0, y, z0], [-1, 0, 0]); }
  ring(x, z, r0, r1, y, a0 = 0, a1 = Math.PI * 2, n = 64) { for (let k = 0; k < n; k++) { const a = a0 + (a1 - a0) * k / n, b = a0 + (a1 - a0) * (k + 1) / n, P = (r, t) => [x + r * Math.cos(t), y, z + r * Math.sin(t)]; this.q(P(r0, b), P(r1, b), P(r1, a), P(r0, a)); } }
  mesh(mat) { const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(this.n, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(new Float32Array(this.p.length / 3 * 2), 2)); g.setIndex(this.i); const m = new T.Mesh(g, mat); m.receiveShadow = true; m.renderOrder = mat.transparent ? 0 : 1; return m; } }

// ------------------------------------------------------------------ plan
export const roadW = (v, vert) => vert && v === 300 ? 12 : 7.5; // demi-largeur
export const blocks = [];
for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) blocks.push({ i, j, x0: RX[i] + roadW(RX[i], 1), x1: RX[i + 1] - roadW(RX[i + 1], 1), z0: RZ[j + 1] + 7.5, z1: RZ[j] - 7.5 });
blocks.push({ i: -1, j: 0, x0: -432.5, x1: -307.5, z0: 7.5, z1: 142.5 }, { i: -1, j: 1, x0: -432.5, x1: -307.5, z0: -142.5, z1: -7.5 });
export const chunks = []; // {m, x, z, d}
export let lampPos = [];
export const portes = [], etals = [], TOKPA = [200, -76];
const M4 = new T.Matrix4(), Q = new T.Quaternion(), P3 = new T.Vector3(), S3 = new T.Vector3(), UP = new T.Vector3(0, 1, 0), COL = new T.Color();
export const mat4 = (x, y, z, r = 0, s = 1) => M4.compose(P3.set(x, y, z), Q.setFromAxisAngle(UP, r), S3.setScalar(s)).clone();

export function buildWorld(scene, quality) {
  NET = { bas: 2, moyen: 4 }[quality] || 16;
  const place = {}, put = (n, x, z, r = 0, c = null, s = 1, y = 0) => { const k = n + '|' + Math.floor((x + 1100) / (n[0] === 'e' && n[1] === 't' && n[2] === 'a' ? 48 : 130)) + '|' + Math.floor((z + 500) / (n[0] === 'e' && n[1] === 't' && n[2] === 'a' ? 48 : 130)); (place[k] ||= []).push([mat4(x, y, z, r, s), c]); };
  const PASTEL = ['#e9ddc3', '#d8b98a', '#c98b62', '#b9cdbf', '#e7d7b0', '#c9a98f', '#d9d4c7', '#9fb7bf', '#e2bd7d', '#d7a58c'], col = () => PASTEL[rng() * PASTEL.length | 0];
  // --- sols
  const creuse = (x, z) => x >= BASSIN[0] && x <= BASSIN[2] && z >= BASSIN[1] && z <= BASSIN[3]; /* le bassin de l'hôtel traverse le terrain */
  const [LX, LZ] = lignes(BASSIN), nx = LX.length, tg = new T.BufferGeometry(), tv = [], ti = []; LZ.forEach((z, j) => LX.forEach((x, i) => { tv.push(x, (creuse(x, z) ? 0 : groundH(x, z)) - (z < SEA - 16 && x < LAG - 10 && !(x > -240 && z < RIV[1] + 8 && z > RIV[0] - 8) ? .03 : 0), z); if (i && j && z <= 640 && !creuse((x + LX[i - 1]) / 2, (z + LZ[j - 1]) / 2)) { const k = j * nx + i; ti.push(k - nx - 1, k - 1, k, k - nx - 1, k, k - nx); } })); tg.setAttribute('position', new T.Float32BufferAttribute(tv, 3)); tg.setAttribute('uv', new T.Float32BufferAttribute(new Float32Array(tv.length / 3 * 2), 2)); tg.setIndex(ti); tg.computeVertexNormals(); const ter = new T.Mesh(tg, groundMat('terre', 5, .97, 'terrain')); ter.receiveShadow = true; ter.renderOrder = 2; /* après tout ce qui le cache */ ter.frustumCulled = false; scene.add(ter);
  const R = new Quads(), P = new Quads(), B = new Quads(), G = new Quads(), L = new Quads(), Y = .015;
  for (const x of RX) R.flat(x - roadW(x, 1), -307.5, x + roadW(x, 1), 157.5, Y); for (const z of RZ) for (let k = 0; k < 3; k++) R.flat(RX[k] + roadW(RX[k], 1), z - 7.5, RX[k + 1] - roadW(RX[k + 1], 1), z + 7.5, Y);
  sols({ R, P, B, G, L }); B.flat(-488, 157.5, -472, 190, Y + .01); B.flat(-502, 184, -458, 221, .06);
  R.ring(STAR.x, STAR.z, STAR.r0, STAR.r1, Y + .012); P.ring(STAR.x, STAR.z, 13, STAR.r0, .16); P.ring(STAR.x, STAR.z, STAR.r0 - .01, STAR.r0, .16);
  for (const b of blocks) { const s = 4.2, pal = b.i === 1 && b.j === 0, y = .15; const st = [b.x0, b.z0, b.x1, b.z1]; const near = b.i >= 0 && (Math.abs(b.x0 + 100) < 12 || Math.abs(b.x1 + 100) < 12), nz = Math.abs(b.z0 + 150) < 12 ? 1 : Math.abs(b.z1 + 150) < 12 ? -1 : 0, cut = near && nz ? 36 : 0, west = Math.abs(b.x0 + 100) < 12;
    // trottoirs, avec angle libre autour du rond-point
    const zA = nz === 1 ? b.z0 : b.z1; const sx0 = cut && west ? b.x0 + cut : b.x0, sx1 = cut && !west ? b.x1 - cut : b.x1; const topCut = cut && nz === 1, botCut = cut && nz === -1;
    P.slab(topCut ? sx0 : b.x0, b.z0, topCut ? sx1 : b.x1, b.z0 + s, y); P.slab(botCut ? sx0 : b.x0, b.z1 - s, botCut ? sx1 : b.x1, b.z1, y); P.slab(b.x0, b.z0 + (topCut && west ? cut : s), b.x0 + s, b.z1 - (botCut && west ? cut : s), y); P.slab(b.x1 - s, b.z0 + (topCut && !west ? cut : s), b.x1, b.z1 - (botCut && !west ? cut : s), y);
    if (pal) { G.flat(b.x0 + s, b.z0 + s, b.x1 - s, b.z1 - s, .12); B.flat(-9, b.z0, 9, 52, .135); B.ring(0, 58, 9, 24, .137); B.flat(-24, 80, 24, 84, .13); } }
  P.slab(-46, 160, 46, 216, .15); B.ring(0, 197, 15, 19, .155); B.ring(0, 197, 24, 25, .155); P.slab(314, -287, 350, 60, .12); B.flat(116.2, -138.3, 283.8, -11.7, .145);
  // marquages
  const dash = (x0, z0, x1, z1) => L.flat(x0, z0, x1, z1, Y + .012), inStar = (x, z) => Math.hypot(x - STAR.x, z - STAR.z) < STAR.r1 + 3; const cross = (x, z) => RX.some(q => Math.abs(x - q) < 15) && RZ.some(q => Math.abs(z - q) < 12);
  for (const x of RX) for (let z = -290; z < 145; z += 7) { if (cross(x, z + 1.5) || inStar(x, z)) continue; if (x === 300) { dash(x - 6.6, z, x - 6.45, z + 3); dash(x + 6.45, z, x + 6.6, z + 3); } else dash(x - .08, z, x + .08, z + 3); }
  for (const z of RZ) for (let x = -285; x < 290; x += 7) if (!cross(x + 1.5, z) && !inStar(x, z)) dash(x, z - .08, x + 3, z + .08);
  for (const x of RX) for (const z of RZ) { if (x === STAR.x && z === STAR.z) continue; const w = roadW(x, 1); for (let k = -w + .6; k < w - .4; k += 1.05) { if (z > -300) dash(x + k, z - 11.8, x + k + .5, z - 9); if (z < 150) dash(x + k, z + 9, x + k + .5, z + 11.8); } for (let k = -7; k < 6.8; k += 1.05) { if (x > -300 || z === 150) dash(x - w - 4.3, z + k, x - w - 1.5, z + k + .5); if (x < 300) dash(x + w + 1.5, z + k, x + w + 4.3, z + k + .5); } }
  scene.add(R.mesh(groundMat('bitume', 6, .9, 'route')), P.mesh(groundMat('pave', 3.2, .88)), B.mesh(groundMat('brique', 2.4, .86)), G.mesh(groundMat('herbe', 3, .98))); const lm = L.mesh(new T.MeshStandardMaterial({ color: '#cfcac0', roughness: .8, transparent: true, opacity: .75, polygonOffset: true, polygonOffsetFactor: -2 })); scene.add(lm);
  // terre-plein de l'avenue du marché
  const M = new Quads(); for (let j = 0; j < 3; j++) M.slab(298.6, RZ[j + 1] + 14, 301.4, RZ[j] - 14, .22); scene.add(M.mesh(groundMat('pave', 3.2, .9))); for (let j = 0; j < 3; j++) addBox(300, (RZ[j] + RZ[j + 1]) / 2, 1.4, (RZ[j] - RZ[j + 1]) / 2 - 14, 0, .22);

  // --- bâtiments le long des rues
  const TYPES = { im_arcades: [30, 13, 2.6], im_balcons: [15, 13, 1.4], im_villa: [13, 11, 2.3], im_boutiques: [16, 8, 2.2], im_bureaux: [19, 14, .8], im_case: [14, 12, 0], im_tour: [19, 19, 4], im_banque: [24, 14, 1.8], im_gym: [20, 12, 1.6], im_jeux: [20, 12, 1.6] };
  const bat = (n, x, z, r, c = col()) => { const [w, d] = TYPES[n]; put(n, x, z, r, c, 1, n === 'im_banque' ? -.34 : .13); if (n === 'im_banque') { const f = q => [x + q * Math.cos(r) + 7.1 * Math.sin(r), z - q * Math.sin(r) + 7.1 * Math.cos(r)]; addBox(x - .6 * Math.sin(r), z - .6 * Math.cos(r), 12, 6.4, r, 9.5); for (let i = 0; i < 6; i++) addPole(...f(-9.5 + i * 3.8), .45); } else if (n === 'im_case') { addBox(x, z, 7.1, 6.1, r, 2.2); addBox(x + Math.sin(r) * -2.75, z + Math.cos(r) * -2.75, 4.6, 2.8, r, 4); } else addBox(x, z, w / 2, d / 2, r, n === 'im_tour' ? 60 : n === 'im_boutiques' ? 4 : 16); };
  const SHOPS = [ // boutiques où l'on peut entrer : [clé, intérieur, enseigne, îlot, côté, position]
    ['armes', 'CHEZ KPAKPA · ARMURERIE', -47, -150 + 7.5 + 4.2, Math.PI, '#7d8a5c'], ['habits', 'TOKPA MODE · PAGNES & SAPE', 288 - 4.2, -62, Math.PI / 2, '#c9713d'], ['maquis', 'MAQUIS LA LAGUNE', -150, 150 - 7.5 - 4.2, 0, '#d1a045'], ['maison', 'TA MAISON', 160, 150 - 7.5 - 4.2, 0, '#8fb0a8'], ['armes', 'ARMURERIE DU PORT', 240, 150 - 7.5 - 4.2, 0, '#6c7f8a'], ['habits', 'BOUTIQUE ÉTOILE', -153, -150 - 7.5 - 4.2, 0, '#b8573f'], ['maquis', 'BUVETTE DU STADE', -432.5 + 4.2, 60, -Math.PI / 2, '#d1a045'], ['armes', 'ARSENAL DE L’OUEST', -432.5 + 4.2, -70, -Math.PI / 2, '#6c7f8a'],
    ['club', 'EGIDIO CLUB · BAR & DANSE', -245, 150 - 7.5 - 4.2, 0, '#c2307c'], ['club', 'BAR LE TGV · OUVERT LA NUIT', 40, -7.5 - 4.2, 0, '#2458a8'], ['club', 'BAR DES ÉCUREUILS · SOIR DE MATCH', -432.5 + 4.2, 112, -Math.PI / 2, '#1f8f4a'],
    ['banque', 'BANQUE DU GOLFE', -200, -11.7, 0, '#f3ecda'], ['banque', 'BANQUE DU GOLFE · DANTOKPA', 200, 11.7, Math.PI, '#e8e4d6'], ['banque', 'BANQUE DU GOLFE · OUEST', -370, -11.7, 0, '#e9ddc3'], ['gym', 'IRON COTONOU', -200, 138.3, 0, '#ffffff'], ['gym', 'IRON COTONOU · NORD', 200, -161.7, 0, '#ffffff'], ['jeux', 'LE JOYSTICK', 20, -161.7, 0, '#ffffff'], ['jeux', 'LE JOYSTICK · OUEST', -370, 138.3, 0, '#ffffff']];
  const busy = [[AUTO[0], AUTO[1], 19], [AUTO[0] - 13, AUTO[1] + 10, 6], [AUTO[0] + 13, AUTO[1] + 10, 6]]; for (const [k, nom, x, z, r, c] of SHOPS) { const dx = -Math.sin(r), dz = -Math.cos(r), gr = { banque: 'im_banque', gym: 'im_gym', jeux: 'im_jeux' }[k]; if (gr) { const [, D, o] = TYPES[gr], cx = x + dx * (o + D / 2), cz = z + dz * (o + D / 2), q = k === 'banque' ? o + .75 : o - .55; bat(gr, cx, cz, r, c); busy.push([cx, cz, k === 'banque' ? 14 : 12]); portes.push({ k, nom, x: x + dx * q, z: z + dz * q, r }); continue; } const off = 2.4 + 4, cx = x + dx * off, cz = z + dz * off; bat('im_boutiques', cx, cz, r, c); busy.push([cx, cz, 9]); portes.push({ k, nom, x: x + dx * 1.9, z: z + dz * 1.9, r }); sign(scene, nom, x + dx * 2.3, k === 'club' ? 4.45 : 3.75, z + dz * 2.3, r, c); }
  const free = (x, z, w) => !busy.some(b => Math.hypot(b[0] - x, b[1] - z) < b[2] + w / 2 + .5);
  for (const b of blocks) {
    if (b.i === 1 && b.j === 0 || b.i === 2 && b.j === 1) continue; const s = 4.2;
    const sides = [[b.x0 + 2, b.x1 - 2, b.z1 - s, 0, 0], [b.x0 + 2, b.x1 - 2, b.z0 + s, Math.PI, 0], [b.z0 + 24, b.z1 - 24, b.x1 - s, Math.PI / 2, 1], [b.z0 + 24, b.z1 - 24, b.x0 + s, -Math.PI / 2, 1]];
    for (const [a0, a1, line, r, vert] of sides) { let a = a0; const ave = vert && line > 270; let guard = 0; while (a < a1 - 12 && guard++ < 40) {
      let n = ave ? (rng() < .55 ? 'im_arcades' : rng() < .5 ? 'im_bureaux' : 'im_balcons') : ['im_balcons', 'im_villa', 'im_boutiques', 'im_balcons', 'im_bureaux', 'im_boutiques', 'im_villa', 'im_arcades'][rng() * 8 | 0]; let [w, d, o] = TYPES[n]; if (a + w > a1) { n = 'im_villa'; [w, d, o] = TYPES[n]; if (a + w > a1) break; }
      const m = a + w / 2, off = o + d / 2, sg = r === 0 || r === Math.PI / 2 ? -1 : 1, x = vert ? line + sg * off : m, z = vert ? m : line + sg * off;
      if (Math.hypot(x - STAR.x, z - STAR.z) > STAR.r1 + 4 + d / 2 + w * .28 && free(x, z, w)) { bat(n, x, z, r); a += w + (rng() < .2 ? 5 + rng() * 5 : .3); } else a += 4; } }
    for (let x = b.x0 + 32; x < b.x1 - 30; x += 17) for (let z = b.z0 + 32; z < b.z1 - 30; z += 17) { if (!free(x, z, 14)) continue; if (rng() < .68) bat('im_case', x, z, (rng() * 4 | 0) * Math.PI / 2); else { put(rng() < .5 ? 'manguier' : 'cocotier', x, z, rng() * 6, null, .8 + rng() * .4); addPole(x, z, .35); } }
  }
  bat('im_tour', -262, -222, -Math.PI / 2, '#ffffff'); 
  for (let x = -285; x < 300; x += 17) for (const z of [-322]) if (rng() < .7) bat('im_case', x, z, Math.PI); for (let z = -290; z < -165; z += 18) if (rng() < .75) bat('im_case', -322, z, Math.PI / 2);

  // --- monuments
  const mono = (n, x, z, r, grain, y = 0) => { const m = new T.Mesh(GEO[n], packMat({ grain, flood: !/avion|pelouse|heliport|nautique|hangar|concession|aeroport|portail|halle/.test(n) })); m.material.userData.tint = { value: new T.Vector4(1, 1, 1, 0) }; m.position.set(x, y, z); m.rotation.y = r; m.castShadow = m.receiveShadow = true; scene.add(m); if (GEO[n].userData.lod) chunks.push({ m, hi: GEO[n].index, lo: GEO[n].userData.lod, x, z, r: 20, d: 700 }); return m; };
  const mono0 = mono, monoL = (n, x, z, r, grain, y, ray, d) => { const m = mono0(n, x, z, r, grain, y), c = chunks[chunks.length - 1]; if (c?.m === m) { c.r = ray; c.d = d; c.gros = 1; } else chunks.push({ m, x, z, r: ray, d }); return m; };
  const vitre = (n, x, z, r, d) => { const m = new T.Mesh(GEO[n], packMat({ glass: true })); m.material.userData.tint = { value: new T.Vector4(1, 1, 1, 0) }; m.position.set(x, .12, z); m.rotation.y = r; m.renderOrder = 2; scene.add(m); chunks.push({ m, x, z, r: 20, d }); };
  mono('amazone', 0, 197, Math.PI, .3, .13); addBox(0, 197, 7.5, 7.5, 0, 40);
  // grand sapin de Noël : on passe dessous, d'est en ouest
  { const [sx, sz] = SAPIN, b = (x, z, a, c, h) => addBox(sx - x, sz - z, a, c, 0, h); mono('sapin', sx, sz, Math.PI, 0, .1); for (const q of [1, -1]) { b(0, q * 3.05, 4.3, .85, 12); b(0, q * 4.4, 2.6, .6, 8); b(6, q * 2.55, 1.1, .3, 5); } b(0, 7.1, 3.8, .7, 3.2); b(-5.7, 2.9, .35, .95, 7); b(-5.7, -4.2, .35, 1.9, 4); }
  // étal de pain, face à la route : bureau jaune, bassine, bancs
  { const [x, z] = ETAL, b = (lx, lz, a, c, h) => addBox(x - lx, z - lz, a, c, 0, h); monoL('etal_pain', x, z, Math.PI, .06, .15, 2.2, 150); const m = new T.Mesh(GEO.etal_pain_v, packMat({ glass: true })); m.material.userData.tint = { value: new T.Vector4(1, 1, 1, 0) }; m.position.set(x, .15, z); m.rotation.y = Math.PI; m.renderOrder = 2; scene.add(m); chunks.push({ m, x, z, r: 2, d: 45 }); b(.74, .14, .31, .27, 1.1); b(.58, -.46, .33, .33, 1.7); b(-.92, .28, .24, .19, .55); b(-1.02, -.36, .24, .19, .9); }
  mono('avion', -205, 203, 1.95, .25); { const c = Math.cos(1.95), s = Math.sin(1.95); addBox(-205, 203, 2.2, 21, 1.95, 7).y0 = 1.3; addBox(-205 + 4.4 * c + 13.95 * s, 203 - 4.4 * s + 13.95 * c, 1.8, .9, 1.95, 3); for (const q of [-7.4, 7.4]) addBox(-205 + q * c + 3 * s, 203 - q * s + 3 * c, 1, 2.6, 1.95, 3); }
  mono('arche', -480, 203, 0, .2, .02); for (const x of [-10.2, -5.7, 5.7, 10.2]) addBox(-480 + x, 203, 1, 1.5, 0, 14); mono('etoile', STAR.x, STAR.z, 0, .2, .02); addBox(STAR.x, STAR.z, 1.7, 1.7, 0, 40); for (let i = 0; i < 5; i++) { const a = i * Math.PI * .4; addPole(STAR.x + 11 * Math.sin(a), STAR.z + 11 * Math.cos(a), .6, 3); }
  mono('palais', 0, 108, Math.PI, .18, .1); addBox(0, 112, 13, 6.5, 0, 20); for (const s of [1, -1]) { addBox(s * 33.8, 106, 2, 3.2, 0, 20); addBox(s * 13.6, 111, 2, 3, 0, 20); addBox(s * 54.6, 103, 1.6, 4.6, 0, 20); for (const x of [18, 24, 29]) for (const z of [102, 111]) addPole(s * x, z, .6); for (const x of [38, 43, 49]) for (const z of [98, 107]) addPole(s * x, z, .6); }
  // --- végétation et mobilier
  const tree = (n, x, z, s = 1, r = .3) => { put(n, x, z, rng() * 6.28, null, s, Math.max(-1, floorY(x, z))); addPole(x, z, r); };
  for (let i = 0; i < 14; i++) { const a = i / 14 * 6.283 + .2; tree('arbre', STAR.x + 20.5 * Math.cos(a), STAR.z + 20.5 * Math.sin(a), 1.05); }
  for (const s of [1, -1]) for (const [x, z] of [[20, 78], [27, 72], [34, 78], [41, 71], [30, 30], [55, 40], [70, 70], [76, 30]]) tree('palmier', s * x, z, 1 + rng() * .2, .32); for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283; if (Math.abs(Math.sin(a)) < .95) put('massif', 25.6 * Math.cos(a), 58 + 25.6 * Math.sin(a), -a + Math.PI / 2, null, 1, .12); } for (let x = -80; x < 81; x += 3) if (Math.abs(x) > 10) put('massif', x, 14, 0, null, 1.05, .12);
  for (let i = 0; i < 40; i++) { const a = i / 40 * 6.283, r = 14.5; put('buisson', r * Math.cos(a), 197 + r * Math.sin(a), a, null, 1, .15); }
  for (let x = -900; x < 330; x += 13 + rng() * 12) { if (Math.abs(x) < 50 || Math.abs(x - MER[0]) < 13 || Math.abs(x - HELI[0]) < 17 || Math.abs(x + 480) < 26 || Math.abs(x + 205) < 32 || x > 180) continue; tree('cocotier', x, 170 + rng() * 34, .85 + rng() * .4, .25); }
  for (const p of [[-178, 190], [-186, 216], [-232, 212], [-222, 186], [-168, 206]]) tree('cocotier', ...p, 1, .25);
  for (const b of blocks) { const every = 21; for (let x = b.x0 + 16; x < b.x1 - 12; x += every) for (const z of [b.z0 + .9, b.z1 - .9]) if (Math.hypot(x - STAR.x, z - STAR.z) > STAR.r1 + 4) { if (rng() < .42) tree('arbre', x, z, .62 + rng() * .2, .25); } for (let z = b.z0 + 16; z < b.z1 - 12; z += every) for (const x of [b.x0 + .9, b.x1 - .9]) if (rng() < .35 && Math.hypot(x - STAR.x, z - STAR.z) > STAR.r1 + 4) tree('arbre', x, z, .62, .25); }
  for (let x = -225; x < 350; x += 5.5) for (const [z, k] of [[RIV[1] + 6, 1], [RIV[0] - 7, 1], [RIV[0] - 14, 1]]) if (rng() < .8 && !(Math.abs(x - 40) < 9 && z > RIV[1])) { put(rng() < .7 ? 'raphia' : 'manguier', x + rng() * 3, z + rng() * 3, rng() * 6, null, .8 + rng() * .5, -.3); } for (let i = 0; i < 260; i++) { const x = -225 + rng() * 570, z = RIV[1] + 7 + rng() * 12; put('herbe', x, z, rng() * 6, null, 1 + rng()); } for (let i = 0; i < 160; i++) { const x = -640 + rng() * 900, z = 164 + rng() * 12; if (Math.abs(x) > 50 && Math.abs(x + 480) > 24) put('herbe', x, z, rng() * 6, null, 1); }
  // lampadaires : [x, z, orientation du bras]
  const lamp = (x, z, r) => { put('lampadaire', x, z, r, null, 1, .1); addPole(x, z, .14); lampPos.push([x + Math.sin(r) * 1.9, z + Math.cos(r) * 1.9]); };
  batir({ mono: monoL, vitre, put, tree, lamp, addBox, addPole, poster: (...a) => poster(...a), sc: scene, rng });
  for (let x = -690; x < 290; x += 28) { if (![...RX, -440, -700].some(q => Math.abs(q - x) < 13)) { lamp(x, 158.6, Math.PI); if (x > -290) lamp(x + 14 > 290 ? x : x, 141.4, 0); } } for (const z of [0, -150, -300]) for (let x = -270; x < 290; x += 34) if (!RX.some(q => Math.abs(q - x) < 13) && Math.hypot(x + 100, z + 150) > 50) lamp(x, z + 8.4, Math.PI); for (const x of [-300, -100, 100]) for (let z = -280; z < 140; z += 34) if (!RZ.some(q => Math.abs(q - z) < 13) && Math.hypot(x + 100, z + 150) > 50) lamp(x + 8.4, z, -Math.PI / 2);
  for (let z = -280; z < 140; z += 26) if (!RZ.some(q => Math.abs(q - z) < 13)) { put('lampadaire', 300, z, Math.PI / 2, null, 1, .2); put('lampadaire', 300, z, -Math.PI / 2, null, 1, .2); lampPos.push([302, z], [298, z]); } for (const [x, z] of [[-40, 165], [40, 165], [-40, 210], [40, 210], [-22, 180], [22, 180]]) lamp(x, z, Math.atan2(-x, 197 - z)); for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283; lamp(STAR.x + 25.5 * Math.cos(a), STAR.z + 25.5 * Math.sin(a), Math.atan2(Math.cos(a), Math.sin(a))); } for (const x of [-20, 20]) for (const z of [36, 60, 80]) lamp(x, z, Math.atan2(-x, 0)); for (const x of [-496, -464]) for (const z of [170, 192]) lamp(x, z, Math.atan2(-480 - x, 0));
  for (let z = -130; z < 140; z += 34) { if (Math.abs(z) > 13) lamp(-448.6, z, Math.PI / 2); lamp(-691.4, z, -Math.PI / 2); } for (let x = -680; x < -320; x += 34) if (Math.abs(x + 440) > 14) lamp(x, -141.4, Math.PI);
  // marché Tokpa
  for (let z = -280; z < 52; z += 5) for (const x of [320, 327.5, 336, 344]) { if (rng() < .82 && Math.abs(z + 150) > 5 && Math.abs(z) > 5) { const t = rng() < .55 ? 'etal' : 'etal_pagne', r = (x < 324 || (x > 330 && x < 340)) ? -Math.PI / 2 : Math.PI / 2; put(t, x + rng() * .6, z + rng(), r, ['#d23b2c', '#2c6fa5', '#e0a030', '#2f8f4a', '#ece4d0', '#c95a8a'][rng() * 6 | 0], 1, .12); addBox(x, z, .8, 1.3, 0, 2); } }
  // grand marché Dantokpa : halle, allées d'étals et parasols
  { const [hx, hz] = TOKPA; monoL('halle', hx, hz, 0, .16, .12, 32, 700); for (let i = 0; i < 12; i++) for (const q of [-12.6, -4.5, 4.5, 12.6]) addPole(hx - 27.5 + i * 5, hz + q, .32, 9); for (let i = 0; i < 11; i++) for (const s of [1, -1]) addBox(hx - 25 + i * 5, hz + s * 8.5, 2, 1, 0, 2.6); for (const s of [1, -1]) addBox(hx + s * 29.3, hz - 1.8, 1.4, 4.8, 0, 6);
    const T5 = ['etal_fruits', 'etal_fruits', 'etal_poisson', 'etal_epices', 'etal', 'etal_pagne', 'etal_epices'], C5 = ['#d23b2c', '#2c6fa5', '#e0a030', '#2f8f4a', '#ece4d0', '#c95a8a'];
    for (let j = 0; j < 22; j++) for (let i = 0; i < 32; i++) { const x = 118 + i * 5.2, z = -134 + j * 5.45 + (j % 2 ? -1.1 : 0); if (Math.abs(x - hx) < 33 && Math.abs(z - hz) < 18.5 || Math.abs(x - hx) < 4.5 || Math.abs(z - hz) < 3 || x > 264 && Math.abs(z + 62) < 13 || rng() < .2) continue; const n = T5[rng() * 7 | 0], sx = x + rng() * .7, sz = z + rng() * .5, sr = (j % 2 ? 0 : Math.PI) + (rng() - .5) * .2 + (n === 'etal' || n === 'etal_pagne' ? Math.PI / 2 : 0), sc = n === 'etal' || n === 'etal_pagne' ? C5[rng() * 6 | 0] : null; if (((i >> 2) * 5 + (j + 1 >> 1) * 3) % 7 < 4) { const r = j % 2 ? 0 : Math.PI; TOLES.push([x, z, r]); addBox(x, z + Math.cos(r) * .95, 1.95, .5, 0, .9); etals.push([x, z, r]); continue; } put(n, sx, sz, sr, sc, 1, .13); addBox(x + .3, z + .2, 1.25, .75, 0, 1.4); etals.push([x, z, j % 2 ? 0 : Math.PI]); } }
  // port, plage, divers
  for (let i = 0; i < 16; i++) { const x = 196 + (i % 8) * 9.5, z = 184 + (i / 8 | 0) * 16; for (let k = 0; k < 1 + (rng() * 3 | 0); k++) put('conteneur', x, z, 0, ['#b5442e', '#2a5f8c', '#d1a13a', '#4c7a52', '#8c8f92'][rng() * 5 | 0], 1, k * 2.62); addBox(x, z, 1.3, 3, 0, 5); }
  for (const [x, z] of [[-176, 199], [-182, 185], [-236, 200], [-170, 214], [-150, 182], [-140, 190], [-60, 185], [-66, 194], [62, 182], [94, 186]]) { put('chaises', x, z, rng() * 6); addPole(x, z, .5, 1); } for (const [x, z] of [[-30, 172], [30, 172], [-30, 205], [30, 205], [-480 + 17, 178], [-480 - 17, 178]]) { put('banc', x, z, x < -400 ? Math.PI / 2 : 0, null, 1, .15); addBox(x, z, 1, .3, 0, 1); }
  for (const b of blocks) for (let i = 0; i < 4; i++) { const x = b.x0 + 20 + rng() * (b.x1 - b.x0 - 40); if (!(b.i === 1 && b.j === 0) && rng() < .7) { put('barils', x, b.z0 + 5.2, 0, null, 1, .15); } }
  for (let x = -290; x < 290; x += 31) for (const z of [-8.8, -308.8]) if (!RX.some(q => Math.abs(q - x) < 14)) { put('poteau', x, z, Math.PI / 2, null, 1, .1); addPole(x, z, .15); }
  for (let i = 0; i < 22; i++) { const x = 385 + (i % 6) * 15 + rng() * 5, z = -300 + (i / 6 | 0) * 62 + rng() * 22; put('pilotis', x, z, rng() * 6, null, 1, WATER + .6); addBox(x, z, 3.7, 3.7, 0, 8); }
  for (const [t, u, x, z, r, c] of [['BISSAP ROYAL', 'La fraîcheur du pays', 110.5, 134, -Math.PI / 2 - .5, '#8d1230'], ['TOKPA MOBILE', '1 000 F = 7 jours', 288, 26, Math.PI, '#0b6b4b'], ['SAVON AGBÉ', 'Blanc comme le coton', -112, -92, .5, '#1d4e9e'], ['MAQUIS LA LAGUNE', 'Poisson braisé · ambiance', -90, 160.5, Math.PI, '#b0541b'], ['RADIO WASSA 98.8', 'Le son de Cotonou', 112, -160, 2.6, '#3b1c66'], ['GARI D’OR', 'Le vrai, le croquant', -330, 160.5, Math.PI, '#c48a12']]) { put('panneau', x, z, r, null, 1, .1); addPole(x + 2 * Math.cos(r), z - 2 * Math.sin(r), .16); addPole(x - 2 * Math.cos(r), z + 2 * Math.sin(r), .16); poster(scene, t, u, x, z, r, c); }
  // grands panneaux : photos du créateur et bienvenue
  for (const [x, z, r, ph] of [[56, 163, Math.PI, 1], [-60, 163, Math.PI, 2], [312, 74, -Math.PI / 2, 2], [-505, -137.5, Math.PI, 1], [-640, 161.5, Math.PI, 2], [126, -13.4, 0, 1], [-716, 70, Math.PI / 2, 2]]) { put('grand_panneau', x, z, r, null, 1, .05); for (const s of [3.6, -3.6]) addPole(x + s * Math.cos(r) - .5 * Math.sin(r), z - s * Math.sin(r) - .5 * Math.cos(r), .3, 11); affiche(scene, ph, x, z, r); }
  // --- instances par secteur
  const mats = { b: packMat({ grain: .35, facade: true }), p: packMat({ grain: 0 }), v: packMat({ grain: 0, side: T.DoubleSide }) }; windPatch(mats.v); const VEG = { cocotier: 1, palmier: 1, raphia: 1, arbre: 1, manguier: 1, buisson: 1, massif: 1, herbe: 1 }, SMALL = { etal: 88, etal_pagne: 85, etal_fruits: 78, etal_poisson: 85, etal_epices: 85, grand_panneau: 500, tente: 300, musculation: 160, banc: 90, chaises: 90, barils: 90, herbe: 60, massif: 150, buisson: 130, lampadaire: 260, poteau: 200, panneau: 300 };
  for (const [k, l] of Object.entries(place)) { const n = k.split('|')[0], lot = new Lot(GEO[n], n.startsWith('im_') ? mats.b : VEG[n] ? mats.v : mats.p, l.length, scene, n !== 'herbe', false); lot.begin(); for (const [m, c] of l) { COL.set(c || '#ffffff'); lot.push(m, COL.r, COL.g, COL.b, rng()); } lot.end(); lot.m.computeBoundingSphere(); const s = lot.m.boundingSphere, lo = GEO[n].userData.lod, c = { m: lot.m, x: s.center.x, z: s.center.z, r: s.radius, d: SMALL[n] || (n === 'im_case' ? 260 : 520) }; chunks.push(c);
    if (lo) { lot.m.geometry.setIndex(lo); c.lo = lo; c.lo2 = GEO[n].userData.lod2; c.lot = lot; c.n = n; c.im = n.startsWith('im_'); c.l = l.map(([m], i) => ({ m, t: [0, 1, 2, 3].map(j => lot.tint.array[i * 4 + j]), x: m.elements[12], z: m.elements[14], pres: false })); const N = PRES[n] ||= { n: 0, k: 0, base: c.im ? 16 : VEG[n] ? 7 : 5, pas: c.im ? 32 : VEG[n] ? 24 : 19, mat: lot.m.material, om: n !== 'herbe', im: c.im }; N.n += l.length; } POSES.push({ n, lot, c, relit }); }
  for (const n in PRES) { const N = PRES[n]; N.lot = new Lot(GEO[n], N.mat, Math.min(N.n, N.im ? 16 : 44), scene, N.om, true); if (!N.im) ombreLegere(N.lot.m, GEO[n].userData.lod); }
  // flaques de lumière sous les lampadaires
  { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, 'rgba(255,205,130,.62)'); q.addColorStop(.35, 'rgba(255,190,110,.26)'); q.addColorStop(1, 'rgba(255,180,90,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); const m = new T.InstancedMesh(new T.PlaneGeometry(17, 17).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ map: new T.CanvasTexture(c), transparent: true, blending: T.AdditiveBlending, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4 }), lampPos.length); lampPos.forEach(([x, z], i) => m.setMatrixAt(i, mat4(x, .2, z))); m.frustumCulled = false; scene.add(m); World.halo = m; const pg = new T.BufferGeometry(); pg.setAttribute('position', new T.Float32BufferAttribute(lampPos.flatMap(([x, z]) => [x, 8.6, z]), 3)); World.glow = new T.Points(pg, new T.PointsMaterial({ size: 4.6, map: m.material.map, color: '#ffd9a0', transparent: true, depthWrite: false, blending: T.AdditiveBlending, fog: true })); scene.add(World.glow); }
  World.water = water(scene); World.int = new T.Group(); interiors(World.int);
}
export const World = { halo: null, water: null, int: null };
// Les objets proches sont dessinés en détail, un par un ; tout le reste du secteur garde la version légère.
const PRES = {}; let px = 1e9, pz = 1e9, pk = 0, ph = 0;
function details(x, z, k, haut) {
  if (Math.hypot(x - px, z - pz) < 2.5 && Math.abs(k - pk) < .05 && Math.abs(haut - ph) < 4) return; px = x; pz = z; pk = k; ph = haut; for (const n in PRES) PRES[n].v = [];
  for (const c of chunks) if (c.l) { const N = PRES[c.n], R = N.base + N.pas * k; if (Math.hypot(c.x - x, c.z - z) - c.r > R + 4) { if (c.pr) { for (const o of c.l) o.q = false; c.sale = 1; } continue; } for (const o of c.l) { const d = Math.hypot(o.x - x, o.z - z) + haut; o.q = d < (o.pres ? R + 3 : R); if (o.q) { o.d = d; N.v.push(o); } } c.sale = 1; }
  for (const n in PRES) { const N = PRES[n], v = N.v; if (v.length > N.lot.n) v.sort((a, b) => a.d - b.d).splice(N.lot.n).forEach(o => o.q = false); N.lot.begin(); for (const o of v) N.lot.push(o.m, ...o.t); N.lot.end(); }
  for (const c of chunks) if (c.sale) { c.sale = 0; let ch = false; c.pr = 0; for (const o of c.l) { if (o.q !== o.pres) { ch = true; o.pres = o.q; } if (o.q) c.pr++; } if (ch) { c.lot.begin(); for (const o of c.l) if (!o.pres) c.lot.push(o.m, ...o.t); c.lot.end(); } }
}
/** Un objet a changé de place : les listes d'objets proches sont refaites à l'image suivante. */
const relit = () => { px = 1e9; };
/** Ajoute un secteur d'objets répétés posé après coup (js/calavi.js) : même gestion des détails que la ville. */
export function secteur(lot, n, l, d, o, parent) {
  lot.m.computeBoundingSphere(); const s = lot.m.boundingSphere, u = o.userData, c = { m: lot.m, x: s.center.x, z: s.center.z, r: s.radius, d }; if (u.lod) { lot.m.geometry.setIndex(u.lod); const im = n.startsWith('im_'); Object.assign(c, { lo: u.lod, lo2: u.lod2, lot, n, im, l: l.map(([m], i) => ({ m, t: [0, 1, 2, 3].map(j => lot.tint.array[i * 4 + j]), x: m.elements[12], z: m.elements[14], pres: false })) }); if (!PRES[n]) { const N = PRES[n] = { base: 7, pas: 22, mat: lot.m.material, v: [] }; N.lot = new Lot(o, N.mat, 30, parent, true, true); ombreLegere(N.lot.m, u.lod); } } chunks.push(c); px = 1e9; POSES.push({ n, lot, c, relit }); return c;
}
export function cullChunks(x, z, k = 1, haut = 0) { if (VILLE.on) return VILLE.vue(x, z, k, haut); VILLE.hotelVue?.(x, z, k, haut); details(x, z, k, haut); const g = 1 + Math.min(1.6, haut / 90); for (const c of chunks) { const d = Math.hypot(c.x - x, c.z - z) - c.r; c.m.visible = d < c.d * k * g && !(haut > 60 && c.d < 160) && !(c.l && c.pr === c.l.length); if (c.lo) { const i = c.l ? c.lo2 && d + haut > (c.im ? 60 : 26) * k + 14 ? c.lo2 : c.lo : d + haut < (c.gros ? 8 : 26 * k) ? c.hi : c.lo2 && d + haut > c.loin * k ? c.lo2 : c.lo; if (c.m.geometry.index !== i) c.m.geometry.setIndex(i); } } }

export function windPatch(m) { const o = m.onBeforeCompile; m.onBeforeCompile = s => { o(s); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uTime;').replace('float isT=', 'if(prp.w>6.5&&prp.w<7.5){ float w=sin(uTime*1.7+iM[3].x*.6+iM[3].z*.4+position.y*.35)*.6+sin(uTime*3.9+position.x*2.+iM[3].x)*.4; transformed.x+=w*.022*position.y; transformed.z+=w*.016*position.y; transformed.y+=w*.012*length(position.xz);} float isT='); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>
      if(vP.w>6.5&&vP.w<7.5){ float fw=length(fwidth(vL)), k1=smoothstep(.30,.06,fw), k2=smoothstep(.09,.02,fw); float n1=vn(vL*5.+vSeed*.1), n2=vn(vL*17.); diffuseColor.rgb*=mix(1.,.34+1.32*n1,k1*.8)*mix(1.,.5+n2,k2*.7); diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.25,1.08,.6),smoothstep(.55,.85,vn(vL*2.1+vSeed))*.5);
        if(uDet>.5){ float bord=abs(dot(normal,normalize(vViewPosition))); if(bord<.42*mix(1.,n1*.7+n2*.9,max(k1,.35))-.06) discard; } }`).replace('#include <opaque_fragment>', 'if(vP.w>6.5&&vP.w<7.5) outgoingLight+=diffuseColor.rgb*vec3(.75,.95,.25)*.28*reflectedLight.indirectDiffuse;\n#include <opaque_fragment>'); }; m.customProgramCacheKey = () => 'vent'; }
export function textPlane(w, h, px, draw, em = .25) { const c = document.createElement('canvas'); c.width = px; c.height = Math.round(px * h / w); draw(c.getContext('2d'), c.width, c.height); const t = legere(new T.CanvasTexture(c)); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshStandardMaterial({ map: t, roughness: .6, emissiveMap: t, emissive: '#ffffff', emissiveIntensity: em })); m.userData.sign = 1; signs.push(m.material); return m; }
export const signs = []; /** Échoppes de tôle de Dantokpa : [x, z, cap], posées par js/ghetto.js. */ export const TOLES = [];
function sign(sc, txt, x, y, z, r, c) { const m = textPlane(8.4, 1.05, 1024, (g, w, h) => { g.fillStyle = '#191512'; g.fillRect(0, 0, w, h); g.fillStyle = c; g.fillRect(10, 10, w - 20, h - 20); g.fillStyle = '#fff8e6'; g.textAlign = 'center'; g.textBaseline = 'middle'; let f = 84; do g.font = `800 ${f--}px "Barlow Condensed",sans-serif`; while (g.measureText(txt).width > w - 70); g.fillText(txt, w / 2, h / 2 + 4); }); m.position.set(x, y, z); m.rotation.y = r; sc.add(m); }
function poster(sc, t, u, x, z, r, c) { const m = textPlane(7, 3.2, 1024, (g, w, h) => { g.fillStyle = c; g.fillRect(0, 0, w, h); g.save(); g.translate(w * .84, h * .5); for (let i = 0; i < 12; i++) { g.rotate(Math.PI / 6); g.fillStyle = i % 2 ? 'rgba(255,214,92,.95)' : 'rgba(255,255,255,.22)'; g.beginPath(); g.ellipse(0, h * .27, h * .06, h * .2, 0, 0, 7); g.fill(); } g.restore(); g.fillStyle = '#fff'; g.textBaseline = 'middle'; let f = 150; do g.font = `800 ${f--}px "Barlow Condensed",sans-serif`; while (g.measureText(t).width > w * .66); g.fillText(t, 48, h * .42); g.font = '600 54px "Barlow Condensed",sans-serif'; g.fillStyle = '#ffe9b8'; g.fillText(u, 50, h * .68); }); m.position.set(x + Math.sin(r) * .06, 5.3, z + Math.cos(r) * .06); m.rotation.y = r; sc.add(m); }

// ------------------------------------------------------------------ intérieurs (sous la carte)
const IMG = {}, photo = n => IMG[n] ||= new Promise(ok => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = 'assets/images/photo' + n + '.webp'; });
async function affiche(sc, n, x, z, r) {
  const i = await photo(n), m = textPlane(12, 6.2, 1536, (g, w, h) => {
    const b = g.createLinearGradient(0, 0, w, h); b.addColorStop(0, '#0f5a3c'); b.addColorStop(.55, '#12241d'); b.addColorStop(1, '#5a1014'); g.fillStyle = b; g.fillRect(0, 0, w, h); g.fillStyle = '#17834a'; g.fillRect(0, h - 34, w / 3, 34); g.fillStyle = '#f2c417'; g.fillRect(w / 3, h - 34, w / 3, 34); g.fillStyle = '#c9202b'; g.fillRect(w * 2 / 3, h - 34, w / 3 + 1, 34);
    let tx = 70, tw = w - 140; if (i) { const ph = h - 34, pw = ph * i.width / i.height, X = n === 1 ? 0 : w - pw; g.drawImage(i, X, 0, pw, ph); g.fillStyle = '#f2c417'; g.fillRect(n === 1 ? pw : X - 12, 0, 12, ph); tx = n === 1 ? pw + 62 : 56; tw = w - pw - 120; }
    const L = (t, y, f, c) => { g.fillStyle = c; g.textBaseline = 'middle'; do g.font = `800 ${f--}px "Barlow Condensed",sans-serif`; while (g.measureText(t).width > tw); g.fillText(t, tx, y); }; L('BIENVENUE À', h * .22, 120, '#ffe9b8'); L('GANGSTER', h * .43, 240, '#fff'); L('IN BENIN', h * .66, 240, '#f2c417'); L('By Tonongbe Egidio', h * .84, 62, '#fff');
  }, .3); m.position.set(x + Math.sin(r) * .06, 8.15, z + Math.cos(r) * .06); m.rotation.y = r; sc.add(m); chunks.push({ m, x, z, r: 6, d: 520 });
}
export const INT = { banque: [220, -90, 0], gym: [270, -90, 0], jeux: [320, -90, 0],  armes: [0, -90, 0], habits: [40, -90, 0], maquis: [80, -90, 0], maison: [120, -90, 0], club: [170, -90, 0], vip: [370, -90, 0] };
/** Volume intérieur : demi-largeur, fond, entrée, hauteur, point d'arrivée. */
const PIECE = { z0: -5.6, z1: 5.55, h: 4.0, e: 4.6 }; export const INTD = { banque: { hx: 7.6, ...PIECE }, gym: { hx: 8.6, ...PIECE }, jeux: { hx: 8.6, ...PIECE }, club: { hx: 10.6, z0: -17.1, z1: 5.55, h: 4.42, e: 4.7 }, vip: { hx: 5.6, z0: -5.7, z1: 4.4, h: 3.4, e: 4.0 } }, volume = k => INTD[k] || { hx: 4.15, z0: -3.2, z1: 3.3, h: 2.75, e: 2.7 };
function interiors(sc) { for (const [k, [x, y, z]] of Object.entries(INT)) { if (k === 'club' || k === 'vip') continue; /* js/club.js, js/vip.js */ const m = new T.Mesh(GEO['int_' + k], packMat({ grain: .1 })); m.material.userData.tint = { value: new T.Vector4(1, 1, 1, 0) }; m.position.set(x, y, z); m.receiveShadow = true; sc.add(m); } }
export const INTBOX = { banque: [[1.6, -1.6, 4.9, .45], [-7.3, 1.5, .45, 1], [-7.3, 4, .45, 1], [7.6, .6, .45, 1.4], [4.4, -4.6, .95, .45], [1.45, 1.2, 2.9, .1], [1.45, 2.6, 2.9, .1], [-5.2, -5.6, 2.3, .5], [-6.8, -4.5, .7, .4]], gym: [[-6.6, -3, .6, .9], [-3.6, -3, .6, .9], [-.62, -4.2, .1, .6], [.62, -4.2, .1, .6], [4.4, -3.5, .45, 1], [6.7, -3.5, .45, 1], [-7.2, 1, .25, .25], [-7.2, 3.2, .25, .25], [8.5, 1.6, .35, 1.7], [2.6, 3.6, .7, .25], [2.6, 5, .7, .25], [-4.2, 4.9, 1.3, .45], [0, 1.4, .8, .2], [6.9, 5.4, 1.2, .3]], jeux: [[-3.5, -5.2, 3.6, .55], [-8.4, -.65, .55, 2.4], [8.4, -2.7, .6, 2.1], [-1.6, .9, 1.4, .8], [3.4, .9, 1.4, .8], [-6.4, 4.4, 1.6, .5]], armes: [[0, -1.5, 2.9, .5], [-4.2, -.6, .5, 1.9], [4.2, -.6, .5, 1.9], [-3.3, 2.4, .6, .5]], habits: [[0, -2.2, 1.6, .5], [-3.9, -.2, .4, 2.6], [3.9, -.2, .4, 2.6], [-1.9, .7, .8, .5], [1.9, .7, .8, .5]], maquis: [[0, -2.3, 3.1, .5], [-2.6, .7, .9, .5], [2.6, .7, .9, .5], [-2.6, 2.4, .9, .5], [2.6, 2.4, .9, .5], [-3.9, -2.9, .5, .5]], maison: [[-3.2, -2.2, 1.2, 1.2], [3, .4, .6, 1.4], [.4, -3.1, 1.1, .4], [1.2, .4, .5, .3], [3.9, -2.7, .6, .5]], club: [], vip: [] };

// ------------------------------------------------------------------ eau : houle, écume, profondeur
function water(sc) {
  const m = new T.MeshStandardMaterial({ color: '#ffffff', roughness: .07, metalness: 0, transparent: true, envMapIntensity: 1.15, side: T.DoubleSide, forceSinglePass: true });
  m.onBeforeCompile = s => { s.uniforms.uTime = U.uTime; s.uniforms.uNight = U.uNight; s.uniforms.uB2 = B2; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp; attribute float depth; varying float vD; uniform float uTime;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvWp=(modelMatrix*vec4(position,1.)).xyz; vD=depth; float sea=smoothstep(226.,262.,vWp.z); transformed.y+=sea*(sin(vWp.z*.16-uTime*.9+sin(vWp.x*.03)*2.)*.22+sin(vWp.x*.09+uTime*.6)*.10); vWp.y+=transformed.y;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vWp; varying float vD; uniform float uTime,uNight; ${NOISE_E} float wv(vec2 p){return nz(p*.55+vec2(uTime*.35,uTime*.5))*.55+nz(p*1.5-vec2(uTime*.6,-uTime*.3))*.3+nz(p*4.1+uTime*.9)*.15;}`)
      .replace('#include <map_fragment>', `float sea=smoothstep(200.,215.,vWp.z); vec3 deep=mix(vec3(.028,.050,.030),vec3(.004,.085,.125),sea), shal=mix(vec3(.12,.12,.05),vec3(.07,.33,.30),sea); float dp=clamp(vD*.42,0.,1.); diffuseColor.rgb=mix(shal,deep,pow(dp,.55)); diffuseColor.a=mix(.45,.97,smoothstep(0.,.75,vD));
        float ln=sin(vD*3.4+uTime*.75+nz(vWp.xz*.12)*4.); float foam=sea*smoothstep(1.7,.1,vD)*smoothstep(.35,.95,ln*.5+.5)*smoothstep(.30,.62,nz(vWp.xz*1.6+uTime*.2)*.6+nz(vWp.xz*5.)*.4); foam=max(foam,sea*smoothstep(.22,.02,vD)*.85); float cr=sea*smoothstep(.74,.86,nz(vWp.xz*vec2(.05,.16)+vec2(0.,uTime*.22))*.6+nz(vWp.xz*.7)*.4)*.7; foam=clamp(max(foam,cr),0.,1.); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.92,.95,.94),foam); diffuseColor.a=max(diffuseColor.a,foam); if(!gl_FrontFacing){ float w=pow(1.-abs(wv(vWp.xz*.8)-.5)*2.,3.); diffuseColor.rgb=mix(vec3(.05,.30,.36),vec3(.75,.95,.95),w*.8); diffuseColor.a=.86; }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(.07,.8,foam);')
      .replace('#include <normal_fragment_maps>', `float e=.12, q=length(vViewPosition), amp=mix(.13,1.,sea)*1.1/(1.+q*.012); float h0=wv(vWp.xz); vec3 nw=normalize(vec3((h0-wv(vWp.xz+vec2(e,0.)))/e*.42*amp,1.,(h0-wv(vWp.xz+vec2(0.,e)))/e*.42*amp)); normal=normalize((viewMatrix*vec4(nw,0.)).xyz);`); }; m.customProgramCacheKey = () => 'eau';
  const mk = (x0, z0, x1, z1, nx, nz) => { const g = new T.PlaneGeometry(x1 - x0, z1 - z0, nx, nz).rotateX(-Math.PI / 2).translate((x0 + x1) / 2, 0, (z0 + z1) / 2), p = g.attributes.position, d = new Float32Array(p.count); for (let i = 0; i < p.count; i++) d[i] = Math.max(0, WATER - groundH(p.getX(i), p.getZ(i))) ; g.setAttribute('depth', new T.BufferAttribute(d, 1)); const w = new T.Mesh(g, m); w.position.y = WATER; w.receiveShadow = true; w.renderOrder = 1; sc.add(w); return w; };
  mk(-1100, 206, 700, 330, 130, 40); mk(-3600, 206, -1100, 330, 8, 12); mk(700, 206, 3600, 330, 8, 12); mk(-3600, 330, 3600, 3600, 50, 40); mk(LAG - 8, -400, 900, 80, 60, 50); mk(900, -3600, 3600, 80, 3, 4); mk(LAG - 8, -3600, 900, -400, 4, 4); mk(-235, RIV[0] - 8, LAG - 8, RIV[1] + 8, 90, 14); return m;
}

// ------------------------------------------------------------------ ciel vivant : soleil, nuages, étoiles
export class Sky {
  constructor(scene, renderer) {
    this.u = { ...CIEL, uB2: B2, sun: { value: new T.Vector3(0, 1, 0) }, uTime: U.uTime, top: { value: new T.Color() }, hor: { value: new T.Color() }, glow: { value: new T.Color() }, night: U.uNight };
    this.mat = new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, fog: false, uniforms: this.u, vertexShader: 'varying vec3 d; void main(){ d=normalize(position); vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.); gl_Position=p.xyww; }',
      fragmentShader: `varying vec3 d; uniform vec3 sun,top,hor,glow; uniform float uTime,night,uCiK; uniform sampler2D uCi; ${NOISE_T} float fb(vec2 p){float a=0.,k=.5;for(int i=0;i<5;i++){a+=nz(p)*k;p=p*2.03+17.;k*=.5;}return a;}
      void main(){ vec3 v=normalize(d); float h=max(v.y,0.); vec3 c=mix(hor,top,pow(h,.48)); float s=max(dot(v,sun),0.); c+=glow*(pow(s,5.)*.32+pow(s,48.)*.55)*(1.-night); 
        float disc=smoothstep(.99955,.9998,dot(v,sun)); c+=vec3(26.,22.,16.)*disc*(1.-night)*step(0.,v.y);
        vec3 mo=normalize(vec3(.42,.62,-.5)); c+=night*(vec3(.85,.9,1.)*smoothstep(.9993,.99955,dot(v,mo))*2.2+vec3(.10,.13,.22)*pow(max(dot(v,mo),0.),60.));
        vec2 g=floor(v.xz/(abs(v.y)+.35)*190.); float st=step(.9955,hh(g))*smoothstep(.04,.3,v.y); c+=night*st*(.5+.5*sin(uTime*2.+hh(g+3.)*40.))*vec3(.9,.95,1.)*.9;
        if(uCiK>.5){ if(v.y>0.){ vec2 q=vec2(atan(v.z,v.x)*.159155+uTime*.00022,asin(min(v.y,1.))*.31831); float a=texture2D(uCi,vec2(q.x,.501+q.y*.998)).r, l=texture2D(uCi,vec2(q.x,q.y*.998)).r; l=clamp((l-.52)*2.1,0.,1.); vec3 so=hor*.58+top*.16, ec=(vec3(.93,.925,.92)+glow*(.02+.55*pow(s,6.)))*(1.-night*.965); c=mix(c,mix(so,ec,l),a*smoothstep(0.,.03,v.y)*(.94-night*.3)); } }
        else if(v.y>.012){ vec2 p=v.xz/(v.y+.16)*1.05+vec2(uTime*.004,uTime*.0015); float n=fb(p*1.6), m=smoothstep(.50,.80,n+.06*fb(p*7.)); float n2=fb(p*1.6+sun.xz*.10); float lit=clamp((n-n2)*3.2+.62,0.,1.); vec3 cl=mix(hor*.62+top*.12,vec3(1.03,1.0,.97)*(1.-night*.97)+glow*.30*(1.-night),lit); c=mix(c,cl,m*smoothstep(.012,.13,v.y)*.86); }
        gl_FragColor=vec4(c,1.); }` });
    this.mesh = new T.Mesh(new T.SphereGeometry(1, 40, 24), this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 60; /* dessiné en dernier : seulement là où rien ne le cache */ scene.add(this.mesh);
    this.sun = new T.DirectionalLight('#fff', 3); this.sun.castShadow = true; scene.add(this.sun, this.sun.target); this.hemi = new T.HemisphereLight('#cfe0ff', '#8c7050', .5); scene.add(this.hemi); this.scene = scene; scene.fog = new T.Fog('#c5d3dc', 90, 620);
    this.pm = new T.PMREMGenerator(renderer); this.es = new T.Scene(); this.em = new T.Mesh(this.mesh.geometry, this.mat); this.em.frustumCulled = false; this.es.add(this.em); this.eg = new T.Mesh(new T.CircleGeometry(60, 24).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ color: '#7d6a52' })); this.eg.position.y = -1.2; this.es.add(this.eg); { const m = new T.Mesh(new T.BoxGeometry(), new T.MeshBasicMaterial({ side: T.BackSide, depthWrite: false, depthTest: false })); m.scale.setScalar(1e-4); m.frustumCulled = false; this.es.add(m); /* garde vivant le programme que three.js refait à chaque reflet */ const f = this.pm._allocateTargets.bind(this.pm); this.pm._allocateTargets = () => { const r = this.rt ||= f(); r.scissorTest = true; return r; }; /* le ciel se reflète toujours dans la même image : aucun à-coup quand l'heure avance */ } this.envT = -9; this.rt = null;
  }
  shadow(size, half) { const s = this.sun.shadow; s.mapSize.set(size, size); s.map?.dispose(); s.map = null; const c = s.camera; c.left = c.bottom = -half; c.right = c.top = half; c.near = 5; c.far = 260; c.updateProjectionMatrix(); s.bias = -.0004; s.normalBias = .05; s.radius = 2.2; this.half = half; this.size = size; }
  /** h : heure 0-24 */
  set(h, focus, inside) {
    const a = (h - 6) / 12 * Math.PI, e = Math.sin(a), day = ss(-.06, .30, e), dusk = ss(-.16, .06, e) * (1 - ss(.10, .48, e)); U.uNight.value = 1 - ss(-.10, .12, e); const n = U.uNight.value;
    const S = this.u.sun.value.set(Math.cos(a) * .82, Math.max(e, -.2) * .95 + .02, -.30 + .62 * Math.abs(Math.cos(a))).normalize(); const L = (o, p, q, r) => o.setRGB(...[0, 1, 2].map(i => p[i] * day + q[i] * dusk * (1 - day * .4) + r[i] * n));
    L(this.u.top.value, [.17, .37, .70], [.20, .20, .38], [.014, .026, .080]); L(this.u.hor.value, [.70, .78, .84], [.98, .50, .22], [.075, .085, .15]); L(this.u.glow.value, [.9, .72, .45], [1.5, .55, .16], [0, 0, 0]);
    const f = this.scene.fog.color; f.copy(this.u.hor.value).lerp(this.u.top.value, .18); this.scene.fog.near = 90 - n * 40; this.scene.fog.far = 640 - n * 180; if (VILLE.on) { this.scene.fog.near = 130 - n * 60; this.scene.fog.far = 1250 - n * 450; f.lerp(this.u.top.value, n * .62); }
    const l = this.sun, d = n > .97 ? P3.set(.42, .62, -.5).normalize() : P3.copy(S); if (d.y < .13) { d.y = .13; d.normalize(); } l.color.setRGB(1, .93 - dusk * .30 - n * .1, .82 - dusk * .46 + n * .35); l.intensity = inside ? 0 : 3.5 * Math.max(day, dusk * .85) * (1 - n) + n * .85; this.hemi.intensity = inside ? .5 : .30 + .28 * day + n * .75; this.hemi.color.setRGB(.75 + dusk * .2, .84 - dusk * .1, 1 - dusk * .12);
    const tx = this.half * 2 / this.size; if (focus) { const x = Math.round(focus.x / tx / 4) * tx * 4, z = Math.round(focus.z / tx / 4) * tx * 4; l.target.position.set(x, 0, z); l.position.set(x + d.x * 120, d.y * 120, z + d.z * 120); }
    if (Math.abs(h - this.envT) > .22) { this.envT = h; this.eg.material.color.setRGB(.30 * day + .20 * dusk + .012, .245 * day + .11 * dusk + .012, .18 * day + .06 * dusk + .016); this.scene.environment = this.pm.fromScene(this.es, 0, .1, 100).texture; }
    this.scene.environmentIntensity = inside ? .55 + n * 1.5 : .72 + n * 1.5;
  }
}
