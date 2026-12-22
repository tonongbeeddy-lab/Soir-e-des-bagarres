// La ville : rues, immeubles, intérieurs, arbres, mer, aérodrome et collisions.
import * as THREE from 'three';
export const RUES = [-108, -36, 36, 108], LARGE = 12, PISTE = { x0: -170, x1: 170, z: -178, l: 24 };
const rnd = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(4217);
const C = new THREE.Color();
const rgb = h => { C.set(h); return [C.r, C.g, C.b]; };

// ---------- textures peintes
function toile(n, f, rep = true) {
  const c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d'); f(g, n);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
function grain(g, n, base, amp, taches = 60, ombre = .05) {
  g.fillStyle = base; g.fillRect(0, 0, n, n);
  for (let i = 0; i < taches; i++) { const x = rnd() * n, y = rnd() * n, r = n * (.04 + rnd() * .16);
    for (const ox of [-n, 0, n]) for (const oy of [-n, 0, n]) { if (x + ox + r < 0 || x + ox - r > n || y + oy + r < 0 || y + oy - r > n) continue; const k = g.createRadialGradient(x + ox, y + oy, 0, x + ox, y + oy, r); k.addColorStop(0, `rgba(${i % 2 ? '255,245,225' : '40,28,18'},${ombre * (.5 + rnd())})`); k.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = k; g.fillRect(x + ox - r, y + oy - r, 2 * r, 2 * r); } }
  const d = g.getImageData(0, 0, n, n); for (let i = 0; i < d.data.length; i += 4) { const v = (rnd() - .5) * amp; d.data[i] += v; d.data[i + 1] += v; d.data[i + 2] += v; } g.putImageData(d, 0, 0);
}
const ENSEIGNES = [['ARMURERIE LE FAUCON', '#1d2126', '#f2b632'], ['BOUTIQUE STYLE EUROPE', '#c2185b', '#ffffff'], ['SALLE DE FÊTE L’ÉTOILE', '#3b1a6e', '#ffd84a'], ['POLICE', '#12306e', '#ffffff'], ['HÔPITAL DU LAC', '#ffffff', '#c62828'], ['PHARMACIE DU LAC', '#0c7a43', '#ffffff'],
  ['CHEZ MARIAM  Alimentation', '#e8a317', '#4a1c05'], ['COIFFURE ÉLÉGANCE', '#ef7a9a', '#3a0a1c'], ['MAQUIS LE PALMIER', '#a63a1e', '#fff2cf'], ['GARAGE DOSSOU', '#23507d', '#ffe27a'], ['BOULANGERIE SOLEIL', '#f7e3b0', '#8a3a0c'], ['CYBER ÉTOILE', '#103a4a', '#7be0ff'],
  ['QUINCAILLERIE MODERNE', '#d8431f', '#ffffff'], ['AÉRODROME DE LA LAGUNE', '#e9edf2', '#12306e'], ['PHOTO STUDIO KOFFI', '#222222', '#ff9f43'], ['TAILLEUR EXPRESS', '#2e6b55', '#ffffff']];
function matieres() {
  const M = {}, S = (n, o) => (M[n] = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9, envMapIntensity: .5, ...o }));
  S('enduit', { map: toile(512, (g, n) => { grain(g, n, '#e9e6df', 14, 70, .05); for (let i = 0; i < 20; i++) { const x = rnd() * n, l = n * (.1 + rnd() * .5), k = g.createLinearGradient(0, 0, 0, l); k.addColorStop(0, 'rgba(70,55,40,.06)'); k.addColorStop(1, 'rgba(70,55,40,0)'); g.fillStyle = k; g.fillRect(x, 0, 2 + rnd() * 9, l); } }) });
  S('beton', { map: toile(512, (g, n) => { grain(g, n, '#c9c5bc', 24, 80, .07); g.strokeStyle = 'rgba(40,35,30,.28)'; g.lineWidth = 2; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * n / 4, 0); g.lineTo(i * n / 4, n); g.moveTo(0, i * n / 4); g.lineTo(n, i * n / 4); g.stroke(); } }) });
  S('asphalte', { map: toile(512, (g, n) => { grain(g, n, '#56565a', 34, 50, .09); g.strokeStyle = 'rgba(20,20,22,.5)'; g.lineWidth = 1.4; for (let i = 0; i < 7; i++) { let x = rnd() * n, y = rnd() * n; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 9; k++) g.lineTo(x += (rnd() - .5) * 50, y += (rnd() - .4) * 50); g.stroke(); } }) });
  S('terre', { map: toile(512, (g, n) => { grain(g, n, '#b5764b', 26, 110, .09); for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(${rnd() > .5 ? '90,52,30' : '214,170,130'},.5)`; g.beginPath(); g.arc(rnd() * n, rnd() * n, .8 + rnd() * 2.2, 0, 7); g.fill(); } }) });
  S('sable', { map: toile(512, (g, n) => grain(g, n, '#e3c99a', 18, 90, .05)) });
  S('herbe', { map: toile(512, (g, n) => { grain(g, n, '#6d8240', 22, 80, .09); for (let i = 0; i < 2600; i++) { g.strokeStyle = ['rgba(120,146,62,.6)', 'rgba(70,92,36,.6)', 'rgba(170,160,90,.4)'][i % 3]; const x = rnd() * n, y = rnd() * n; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (rnd() - .5) * 5, y - 4 - rnd() * 6); g.stroke(); } }) });
  S('tole', { metalness: .35, roughness: .55, map: toile(256, (g, n) => { for (let x = 0; x < n; x++) { const v = 165 + 62 * Math.sin(x / n * Math.PI * 16); g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(x, 0, 1, n); } for (let i = 0; i < 24; i++) { g.fillStyle = `rgba(140,70,30,${rnd() * .22})`; g.fillRect(rnd() * n, rnd() * n, 5 + rnd() * 36, 8 + rnd() * 60); } }) });
  S('carreau', { roughness: .35, map: toile(256, (g, n) => { grain(g, n, '#e4ddd0', 9, 24, .05); g.strokeStyle = 'rgba(90,80,70,.6)'; g.lineWidth = 3; g.strokeRect(0, 0, n / 2, n / 2); g.strokeRect(n / 2, n / 2, n / 2, n / 2); g.strokeRect(0, 0, n, n); }) });
  S('bois', { roughness: .6, map: toile(256, (g, n) => { grain(g, n, '#b98d61', 14, 10, .05); for (let i = 0; i < 90; i++) { g.strokeStyle = `rgba(70,38,16,${.08 + rnd() * .22})`; const y = rnd() * n; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(n * .3, y + rnd() * 8 - 4, n * .6, y + rnd() * 8 - 4, n, y); g.stroke(); } }) });
  S('tissu', { map: toile(128, (g, n) => { grain(g, n, '#dddddd', 34, 8, .05); }) });
  S('peint', { roughness: .55 }); S('metal', { roughness: .35, metalness: .8 }); S('lampe', { emissive: 0xffe2b0, emissiveIntensity: .9 });
  S('verre', { roughness: .06, metalness: .5, envMapIntensity: 1.5 });
  S('vitre', { roughness: .05, metalness: .3, transparent: true, opacity: .28, depthWrite: false });
  S('ecran', { roughness: .1, emissive: 0x2a5cff, emissiveIntensity: .5 });
  S('neon', { emissive: 0xffffff, emissiveIntensity: .4, roughness: .4 });
  const c = document.createElement('canvas'); c.width = 1024; c.height = ENSEIGNES.length * 128; const g = c.getContext('2d');
  ENSEIGNES.forEach(([t, f, e], i) => { g.fillStyle = f; g.fillRect(0, i * 128, 1024, 128); g.strokeStyle = e; g.lineWidth = 6; g.strokeRect(12, i * 128 + 12, 1000, 104); g.fillStyle = e; let px = 76; do g.font = `900 ${px--}px "Arial Narrow", Arial, sans-serif`; while (g.measureText(t).width > 940); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, 512, i * 128 + 68); });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; S('enseigne', { map: t, roughness: .5, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: .18 });
  return M;
}

export class Monde {
  constructor(scene) {
    this.scene = scene; this.M = matieres(); this.tas = new Map(); this.grille = new Map(); this.rampes = []; this.plans = []; this.lieux = {}; this.arbres = []; this.mangues = [];
    this.o = { x: 0, y: 0, z: 0, r: 0 };
    this.#sols(); this.#ville(); this.#aerodrome(); this.#plage(); this.#rue(); this.#fondre(); this.#vegetation(); this.#ciel();
  }
  // ---------- outils de construction (repère local tourné par quarts de tour)
  loc(x, z) { const { r } = this.o; const [a, b] = r === 0 ? [x, z] : r === 1 ? [z, -x] : r === 2 ? [-x, -z] : [-z, x]; return [a + this.o.x, b + this.o.z]; }
  sac(m, x, z) { const k = m + '|' + Math.floor((x + 36) / 72) + '|' + Math.floor((z + 36) / 72); let s = this.tas.get(k); if (!s) this.tas.set(k, s = { m, p: [], n: [], u: [], c: [], i: [] }); return s; }
  boite(x0, x1, y0, y1, z0, z1, m = 'enduit', col = '#fff', { solide = true, ech = 3, bas = 1, uv = null } = {}) {
    const [ax, az] = this.loc(x0, z0), [bx, bz] = this.loc(x1, z1); y0 += this.o.y; y1 += this.o.y;
    const X0 = Math.min(ax, bx), X1 = Math.max(ax, bx), Z0 = Math.min(az, bz), Z1 = Math.max(az, bz);
    if (m) {
      const s = this.sac(m, (X0 + X1) / 2, (Z0 + Z1) / 2), k = rgb(col);
      const F = [[[X1, Z1], [X1, Z0], 1, 0, 0], [[X0, Z0], [X0, Z1], -1, 0, 0], [[X0, Z1], [X1, Z1], 0, 0, 1], [[X1, Z0], [X0, Z0], 0, 0, -1]];
      for (const [a, b, nx, ny, nz] of F) {
        const i = s.p.length / 3, l0 = nx ? -a[1] * nx : a[0] * nz, l1 = nx ? -b[1] * nx : b[0] * nz;
        s.p.push(a[0], y0, a[1], b[0], y0, b[1], b[0], y1, b[1], a[0], y1, a[1]);
        for (let q = 0; q < 4; q++) { s.n.push(nx, ny, nz); const f = q < 2 ? bas : 1; s.c.push(k[0] * f, k[1] * f, k[2] * f); }
        if (uv !== null) { const v0 = 1 - (uv + 1) / ENSEIGNES.length, v1 = 1 - uv / ENSEIGNES.length; s.u.push(0, v0, 1, v0, 1, v1, 0, v1); } else s.u.push(l0 / ech, y0 / ech, l1 / ech, y0 / ech, l1 / ech, y1 / ech, l0 / ech, y1 / ech);
        s.i.push(i, i + 1, i + 2, i, i + 2, i + 3);
      }
      for (const [y, ny] of [[y1, 1], [y0, -1]]) {
        if (ny < 0 && y0 < .3) continue; const i = s.p.length / 3; s.p.push(X0, y, Z1, X1, y, Z1, X1, y, Z0, X0, y, Z0);
        for (let q = 0; q < 4; q++) { s.n.push(0, ny, 0); s.c.push(...k); } s.u.push(X0 / ech, -Z1 / ech, X1 / ech, -Z1 / ech, X1 / ech, -Z0 / ech, X0 / ech, -Z0 / ech);
        ny > 0 ? s.i.push(i, i + 1, i + 2, i, i + 2, i + 3) : s.i.push(i, i + 2, i + 1, i, i + 3, i + 2);
      }
    }
    if (solide) this.mur3({ x0: X0, x1: X1, y0, y1, z0: Z0, z1: Z1 });
  }
  mur3(b) { for (let i = Math.floor(b.x0 / 12); i <= Math.floor(b.x1 / 12); i++) for (let j = Math.floor(b.z0 / 12); j <= Math.floor(b.z1 / 12); j++) { const k = i * 1000 + j; (this.grille.get(k) || this.grille.set(k, []).get(k)).push(b); } }
  geo(g, x, y, z, m, col, ry = 0, sx = 1, sy = 1, sz = 1) {
    const [X, Z] = this.loc(x, z), s = this.sac(m, X, Z), k = rgb(col), M = new THREE.Matrix4().compose(new THREE.Vector3(X, y + this.o.y, Z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, ry + this.o.r * Math.PI / 2, 0)), new THREE.Vector3(sx, sy, sz));
    g = g.clone().applyMatrix4(M); const i0 = s.p.length / 3, n = g.attributes.position.count;
    s.p.push(...g.attributes.position.array); s.n.push(...g.attributes.normal.array); s.u.push(...g.attributes.uv.array); for (let i = 0; i < n; i++) s.c.push(...k);
    if (g.index) for (const i of g.index.array) s.i.push(i0 + i); else for (let i = 0; i < n; i++) s.i.push(i0 + i);
  }
  rampe(x0, x1, z0, z1, ya, yb) { // monte de ya (x0) à yb (x1), dans le repère local
    const [ax, az] = this.loc(x0, z0), [bx, bz] = this.loc(x1, z1), sx = this.o.r % 2 === 0, inv = sx ? bx < ax : bz < az;
    this.rampes.push({ x0: Math.min(ax, bx), x1: Math.max(ax, bx), z0: Math.min(az, bz), z1: Math.max(az, bz), sx, a: (inv ? yb : ya) + this.o.y, b: (inv ? ya : yb) + this.o.y });
  }
  // mur percé : axe 'x' (z fixe) ou 'z' (x fixe) ; trous = [début, fin, bas, haut, 'porte'|'fenetre']
  mur(ax, f, a, b, y, h, trous, col, ep = .1, m = 'enduit') {
    const B = (u0, u1, v0, v1, mm = m, c = col, e = ep, s = true) => ax === 'x' ? this.boite(u0, u1, v0, v1, f - e, f + e, mm, c, { solide: s }) : this.boite(f - e, f + e, v0, v1, u0, u1, mm, c, { solide: s });
    let u = a;
    for (const [p, q, v0, v1, t] of trous) {
      if (p > u) B(u, p, y, y + h); if (v0 > 0) B(p, q, y, y + v0); if (v1 < h) B(p, q, y + v1, y + h); u = q;
      if (t === 'fenetre') { B(p, q, y + v0, y + v1, 'vitre', '#a8c8d8', .015); for (const w of [p, (p + q) / 2 - .025, q - .05]) B(w, w + .05, y + v0, y + v1, 'peint', '#f3f1ea', .04, false); B(p, q, y + v0 - .05, y + v0, 'peint', '#f3f1ea', ep + .06, false); B(p, q, y + v1 - .05, y + v1, 'peint', '#f3f1ea', .04, false); }
      else { B(p - .08, p, y, y + v1 + .08, 'bois', '#7a4a28', ep + .03, false); B(q, q + .08, y, y + v1 + .08, 'bois', '#7a4a28', ep + .03, false); B(p, q, y + v1, y + v1 + .08, 'bois', '#7a4a28', ep + .03, false); }
    }
    if (u < b) B(u, b, y, y + h);
  }
  enseigne(i, x, y, z, l = 6, h = .75) { this.boite(x - l / 2, x + l / 2, y, y + h, z, z + .1, 'enseigne', '#fff', { solide: false, uv: i }); }
  // plaque de dalle avec trémie d'escalier (contre le mur du fond)
  dalle(W, D, y, m = 'carreau', trou = true, col = '#fff') {
    const zb = -D / 2 + 1.55, e = .2, o = { ech: 1.6 };
    if (!trou) return this.boite(-W / 2, W / 2, y - e, y, -D / 2, D / 2, m, col, o);
    this.boite(-W / 2, W / 2, y - e, y, zb, D / 2, m, col, o); this.boite(-W / 2, -W / 2 + 1.5, y - e, y, -D / 2, zb, m, col, o); this.boite(-W / 2 + 6.5, W / 2, y - e, y, -D / 2, zb, m, col, o);
  }
  escalier(W, D, y, h) {
    const x0 = -W / 2 + 1.5, z0 = -D / 2 + .1, z1 = -D / 2 + 1.5, n = 16;
    for (let i = 0; i < n; i++) { const x = x0 + 5 * i / n; this.boite(x, x0 + 5 * (i + 1) / n, y + Math.max(0, h * (i + 1) / n - .38), y + h * (i + 1) / n, z0, z1, 'beton', '#d8d0c4', { solide: false }); }
    this.rampe(x0, x0 + 5, z0, z1, y, y + h);
    this.boite(x0 + 4.75, x0 + 4.95, y, y + h - .6, z0, z1, 'enduit', '#d9cfc0');
    for (let i = 0; i <= 8; i++) { const x = x0 + 5 * i / 8, yy = y + h * i / 8; this.boite(x - .02, x + .02, yy, yy + .95, z1 - .02, z1 + .02, 'metal', '#444', { solide: false }); }
    this.boite(x0 + .3, x0 + 5, y, y + h - .25, z1, z1 + .04, null);
  }
  garde(W, D, y) { const x0 = -W / 2 + 1.5, z = -D / 2 + 1.56; this.boite(x0, x0 + 4.4, y, y + 1, z - .02, z + .05, null); this.boite(x0, x0 + 4.4, y + .95, y + 1, z - .02, z + .05, 'metal', '#444', { solide: false }); for (let i = 0; i <= 10; i++) this.boite(x0 + i * .44 - .015, x0 + i * .44 + .015, y, y + .95, z, z + .03, 'metal', '#444', { solide: false }); }

  // ---------- bâtiments
  maison(n, col) { // maison où l'on entre, n niveaux + terrasse sur le toit
    const W = 13, D = 11, h = 3.2, mi = ['#f2e8d5', '#dfe9e6', '#f0dcd0', '#e6e2f0'];
    this.boite(-W / 2 - .3, W / 2 + .3, 0, .12, -D / 2 - .3, D / 2 + 1.6, 'beton', '#cfc8bc');
    for (let k = 0; k < n; k++) {
      const y = .12 + k * h, f = (a, b) => [a, b, .95, 2.35, 'fenetre'];
      if (k) this.dalle(W, D, y);
      this.mur('x', D / 2, -W / 2, W / 2, y, h, k ? [f(-5, -3), [-.7, .7, 0, 2.4, 'porte'], f(3, 5)] : [f(-5, -3), [-.7, .7, 0, 2.4, 'porte'], f(3, 5)], col);
      this.mur('x', -D / 2, -W / 2, W / 2, y, h, [f(3, 5)], col);
      this.mur('z', -W / 2, -D / 2, D / 2, y, h, [f(0, 2)], col); this.mur('z', W / 2, -D / 2, D / 2, y, h, [f(-3, -1), f(2, 4)], col);
      this.escalier(W, D, y, h); if (k) this.garde(W, D, y);
      this.mur('z', 1.2, -1.5, D / 2 - .1, y, h - .2, [[-.6, .7, 0, 2.3, 'porte']], mi[k % 4], .07);
      this.boite(-W / 2 + .3, .9, y + h - .28, y + h - .24, -1, 4.9, 'lampe', '#fff6e4', { solide: false });
      if (k) { this.boite(-3, 3, y - .2, y, D / 2, D / 2 + 1.5, 'beton', '#d8d0c4'); for (const [a, b, c, d] of [[-3, 3, D / 2 + 1.42, D / 2 + 1.5], [-3, -2.92, D / 2, D / 2 + 1.5], [2.92, 3, D / 2, D / 2 + 1.5]]) this.boite(a, b, y, y + 1, c, d, 'enduit', '#f4efe4'); }
      this.meubles(k, y);
    }
    const y = .12 + n * h; this.dalle(W, D, y, 'beton', true, '#cbbfae'); this.garde(W, D, y);
    for (const [a, b, c, d] of [[-W / 2, W / 2, D / 2 - .1, D / 2 + .1], [-W / 2, W / 2, -D / 2 - .1, -D / 2 + .1], [-W / 2 - .1, -W / 2 + .1, -D / 2, D / 2], [W / 2 - .1, W / 2 + .1, -D / 2, D / 2]]) this.boite(a, b, y, y + 1.05, c, d, 'enduit', col);
    this.geo(new THREE.CylinderGeometry(.7, .7, 1.5, 18), 4.6, y + 1.55, -3.6, 'peint', '#2b2b2e'); this.boite(3.9, 5.3, y, y + .8, -4.3, -2.9, 'beton', '#bdb4a6');
    this.plan(W, D, '#d9a441'); this.portes ??= []; const [px, pz] = this.loc(0, D / 2 + 2.4); this.portes.push([px, pz]);
  }
  meubles(k, y) {
    const b = (x0, x1, y0, y1, z0, z1, m, c, s = true) => this.boite(x0, x1, y + y0, y + y1, z0, z1, m, c, { solide: s, ech: 1 });
    if (k % 2 === 0) { // salon et cuisine
      const c = ['#7a3b2e', '#2f5d62', '#5b4a8a'][k % 3]; b(-6.2, -5.3, .1, .45, .2, 2.9, 'tissu', c); b(-6.35, -6.05, .1, .95, .2, 2.9, 'tissu', c); b(-6.2, -5.3, .1, .65, -.05, .2, 'tissu', c); b(-6.2, -5.3, .1, .65, 2.9, 3.15, 'tissu', c);
      b(-4.2, -3.2, .38, .45, .9, 2.2, 'bois', '#8a5a34'); for (const [u, v] of [[-4.15, .95], [-3.3, .95], [-4.15, 2.1], [-3.3, 2.1]]) b(u, u + .06, 0, .38, v, v + .06, 'bois', '#5a3820', false);
      b(-5.6, -2, .005, .015, .1, 3, 'tissu', '#a5402d', false); b(.62, 1.08, 0, .5, 1.6, 3.6, 'bois', '#6a4428'); b(.95, 1.02, .7, 1.75, 1.7, 3.5, 'ecran', '#101828', false);
      b(5.6, 6.35, 0, .9, -4.6, -1.2, 'bois', '#e8e2d6'); b(5.55, 6.38, .9, .95, -4.65, -1.15, 'beton', '#3a3a3c'); b(5.6, 6.35, 0, 1.85, -.9, -.1, 'metal', '#dfe3e6'); b(3, 4.8, .72, .78, 1.6, 2.7, 'bois', '#9a6a40'); b(3.7, 4.1, 0, .72, 2, 2.3, 'bois', '#5a3820');
      for (const [u, v] of [[2.5, 1.95], [4.95, 1.95]]) { b(u, u + .42, .42, .47, v, v + .42, 'bois', '#7a5030'); b(u + (u > 4 ? .38 : 0), u + (u > 4 ? .42 : .04), .47, .95, v, v + .42, 'bois', '#7a5030', false); b(u + .04, u + .38, 0, .42, v + .04, v + .38, 'bois', '#5a3820', false); }
    } else { // chambres
      for (const [x, z, c] of [[-6.2, 1.2, '#3a6ea5'], [4.2, .5, '#b5475a']]) { b(x, x + 2.1, .1, .35, z, z + 1.7, 'bois', '#6a4428'); b(x + .05, x + 2.05, .35, .55, z + .05, z + 1.65, 'tissu', '#f4f1ea'); b(x + .7, x + 2.08, .5, .6, z + .02, z + 1.68, 'tissu', c, false); for (const w of [.2, .95]) b(x + .1, x + .55, .55, .67, z + w, z + w + .55, 'tissu', '#ffffff', false); b(x - .05, x + .05, 0, 1.1, z, z + 1.7, 'bois', '#5a3820', false); }
      b(-2.6, -.9, 0, 2.1, 4.75, 5.35, 'bois', '#7a5030'); b(1.4, 3, 0, 2.1, 4.75, 5.35, 'bois', '#8a6040'); b(2, 3.4, .72, .77, -.9, -.2, 'bois', '#9a6a40'); b(2.05, 2.12, 0, .72, -.85, -.25, 'bois', '#5a3820', false); b(3.28, 3.35, 0, .72, -.85, -.25, 'bois', '#5a3820', false);
    }
  }
  immeuble(W, D, n, col, ens) { // façade détaillée, non visitable
    const h = 3.3, H = n * h + .5, z = D / 2, clair = '#f4efe4';
    this.boite(-W / 2, W / 2, 0, H, -D / 2, D / 2, 'enduit', col, { bas: .8 }); this.boite(-W / 2 - .12, W / 2 + .12, H, H + .16, -D / 2 - .12, D / 2 + .12, 'beton', '#d9d2c5'); this.boite(-W / 2, W / 2, H + .16, H + .8, D / 2 - .2, D / 2, 'enduit', col); this.boite(-W / 2, W / 2, H + .16, H + .8, -D / 2, -D / 2 + .2, 'enduit', col);
    this.boite(-W / 2 - .05, W / 2 + .05, 0, .5, -D / 2 - .05, D / 2 + .05, 'beton', '#9c8c7c', { solide: false });
    const nb = Math.floor(W / 3), pas = W / nb;
    for (let k = 0; k < n; k++) for (let i = 0; i < nb; i++) {
      const x = -W / 2 + pas * (i + .5), y = k * h + .4;
      if (!k && ens != null) { // boutique : rideau de fer ou vitrine
        const ouv = (i + n) % 2; this.boite(x - 1.2, x + 1.2, .12, 2.7, z, z + .06, ouv ? 'verre' : 'tole', ouv ? '#26343c' : ['#5a7a8a', '#8a5a3a', '#4a6a4a'][i % 3], { solide: false, ech: 1.2 }); this.boite(x - 1.3, x + 1.3, 2.7, 2.85, z, z + .12, 'peint', clair, { solide: false }); continue;
      }
      for (const [zz, s] of [[z, 1], [-z, -1]]) {
        const q = (a, b, c, d, e, m, cc) => this.boite(a, b, c, d, s > 0 ? zz : zz - e, s > 0 ? zz + e : zz, m, cc, { solide: false });
        q(x - .7, x + .7, y + .75, y + 2.3, .04, 'peint', clair); q(x - .62, x - .03, y + .83, y + 2.22, .055, 'verre', '#22313a'); q(x + .03, x + .62, y + .83, y + 2.22, .055, 'verre', '#22313a'); q(x - .8, x + .8, y + .66, y + .75, .14, 'beton', '#e0d9cc');
        if (s > 0 && k && (i + k) % 3 === 0) { q(x - 1.2, x + 1.2, y - .1, y, 1.1, 'beton', '#d8d0c4'); q(x - 1.2, x + 1.2, y + .9, y + .96, 1.1, 'metal', '#3a3a3c'); for (let w = 0; w <= 12; w++) this.boite(x - 1.2 + w * .19, x - 1.17 + w * .19, y, y + .9, z + 1.06, z + 1.1, 'metal', '#3a3a3c', { solide: false }); }
        else if ((i * 7 + k * 3) % 5 === 1) { q(x + .1, x + .85, y + .1, y + .6, .32, 'peint', '#e8e8e4'); }
      }
    }
    for (let k = 0; k < n; k++) for (const s of [-1, 1]) for (let i = 0; i < Math.floor(D / 4); i++) { const zz = -D / 2 + 2 + i * 4, x = s * W / 2, y = k * h + .4; this.boite(Math.min(x, x + s * .04), Math.max(x, x + s * .04), y + .75, y + 2.3, zz - .6, zz + .6, 'peint', clair, { solide: false }); this.boite(Math.min(x, x + s * .055), Math.max(x, x + s * .055), y + .83, y + 2.22, zz - .52, zz + .52, 'verre', '#22313a', { solide: false }); }
    if (ens != null) { this.enseigne(ens, 0, 2.95, z + .1, Math.min(W - 1, 8), .8); this.boite(-W / 2 + .3, W / 2 - .3, 2.86, 2.92, z, z + 1.5, 'tole', ['#c24a32', '#2f7a68', '#d9a02f'][n % 3], { solide: false, ech: 1 }); }
    if (n > 2) this.geo(new THREE.CylinderGeometry(.8, .8, 1.6, 18), W / 4, H + 1.4, 0, 'peint', '#26262a'); this.plan(W, D, '#8d8779');
  }
  case_(col) { // petite maison à toit de tôle
    const W = 11, D = 9; this.boite(-W / 2, W / 2, 0, 3, -D / 2, D / 2, 'enduit', col, { bas: .78 });
    const g = new THREE.BufferGeometry(), a = W / 2 + .7, b = D / 2 + .8, y = 2.95, t = 4.6; g.setAttribute('position', new THREE.Float32BufferAttribute([-a, y, b, a, y, b, a, t, 0, -a, t, 0, a, y, -b, -a, y, -b, -a, t, 0, a, t, 0, -a + .7, 3, D / 2, -a + .7, 3, -D / 2, -a + .7, t - .1, 0, a - .7, 3, -D / 2, a - .7, 3, D / 2, a - .7, t - .1, 0, -a, y, b, a, y, b, a, t, 0, -a, t, 0, a, y, -b, -a, y, -b, -a, t, 0, a, t, 0], 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 6, 0, 6, 2, 0, 2, 0, 0, 6, 0, 6, 2, 0, 2, 0, 0, 1, 0, .5, 1, 0, 0, 1, 0, .5, 1, 0, 0, 6, 0, 6, 2, 0, 2, 0, 0, 6, 0, 6, 2, 0, 2], 2)); g.setIndex([0, 1, 2, 0, 2, 3, 4, 5, 6, 4, 6, 7, 8, 10, 9, 11, 13, 12, 14, 16, 15, 14, 17, 16, 18, 20, 19, 18, 21, 20]); g.computeVertexNormals(); this.geo(g, 0, 0, 0, 'tole', ['#c98a6a', '#b8b4ac', '#a86a4a'][Math.floor(rnd() * 3)]);
    for (const x of [-3.4, 3.4]) { this.boite(x - .7, x + .7, 1, 2.3, D / 2, D / 2 + .05, 'peint', '#f3efe6', { solide: false }); this.boite(x - .6, x + .6, 1.08, 2.22, D / 2, D / 2 + .07, 'verre', '#22313a', { solide: false }); for (const s of [-1, 1]) this.boite(x + s * 1.05 - .35, x + s * 1.05 + .35, 1, 2.3, D / 2, D / 2 + .06, 'bois', '#3f7a86', { solide: false }); }
    this.boite(-.55, .55, 0, 2.25, D / 2, D / 2 + .07, 'bois', '#7a4a28', { solide: false }); this.boite(-1.6, 1.6, 0, .14, D / 2, D / 2 + 1.7, 'beton', '#cfc8bc'); this.plan(W, D, '#a87a5a');
  }
  magasin(ens, col, type) { // grande pièce ouverte sur la rue : armurerie ou vêtements
    const W = 14, D = 12, h = 3.6; this.boite(-W / 2 - .2, W / 2 + .2, 0, .12, -D / 2 - .2, D / 2 + 1.4, 'beton', '#cfc8bc'); this.boite(-W / 2, W / 2, .12, .14, -D / 2, D / 2, 'carreau', type ? '#f6e6ea' : '#8e8a84', { solide: false, ech: 1.6 });
    this.mur('x', D / 2, -W / 2, W / 2, .12, h, [[-6, -1.6, .3, 2.7, 'fenetre'], [-1, 1, 0, 2.6, 'porte'], [1.6, 6, .3, 2.7, 'fenetre']], col); this.mur('x', -D / 2, -W / 2, W / 2, .12, h, [], col); this.mur('z', -W / 2, -D / 2, D / 2, .12, h, [], col); this.mur('z', W / 2, -D / 2, D / 2, .12, h, [], col);
    this.boite(-W / 2, W / 2, h + .12, h + .35, -D / 2, D / 2, 'enduit', col); this.boite(-W / 2, W / 2, h + .35, h + 1.5, D / 2 - .2, D / 2, 'enduit', col); this.enseigne(ens, 0, h + .3, D / 2 + .01, 10, 1.1);
    for (const x of [-4, 0, 4]) this.boite(x - .1, x + .1, h, h + .08, -4, 4, 'lampe', '#ffffff', { solide: false });
    const b = (x0, x1, y0, y1, z0, z1, m, c, s = true) => this.boite(x0, x1, .12 + y0, .12 + y1, z0, z1, m, c, { solide: s, ech: 1 });
    b(-3.5, 3.5, 0, 1, -2.8, -2, 'bois', type ? '#f2f0ec' : '#5a3a22'); b(-3.6, 3.6, 1, 1.05, -2.9, -1.9, type ? 'beton' : 'verre', type ? '#fff' : '#30383c');
    if (!type) { b(-6, 6, .5, 3, -5.9, -5.8, 'bois', '#6a4830', false); for (let i = 0; i < 9; i++) for (let k = 0; k < 3; k++) { const x = -5 + i * 1.25, y = 1.1 + k * .65; b(x - .4, x + .35, y, y + .05, -5.8, -5.72, 'metal', '#26282c', false); b(x - .42, x - .25, y - .12, y + .03, -5.8, -5.74, 'bois', '#7a4a28', false); } for (const s of [-1, 1]) { b(s * 6.2 - .5, s * 6.2 + .5, 0, .9, -1, 4, 'bois', '#4a3020'); b(s * 6.2 - .5, s * 6.2 + .5, .9, 1.1, -1, 4, 'vitre', '#cfe0ea'); } }
    else { const T = ['#e8b23a', '#2f6fb0', '#c8322c', '#3a8a5a', '#f0f0f0', '#22252b', '#ef7a9a', '#8a4ab0']; for (const s of [-1, 1]) for (const z of [-3.5, 0, 3.2]) { b(s * 5 - 1, s * 5 + 1, 1.55, 1.59, z - .02, z + .02, 'metal', '#aaa', false); for (const u of [-1, .97]) b(s * 5 + u, s * 5 + u + .03, 0, 1.55, z - .02, z + .02, 'metal', '#aaa', false); this.boite(s * 5 - 1, s * 5 + 1, .12, 1.2, z - .2, z + .2, null); for (let i = 0; i < 12; i++) b(s * 5 - .9 + i * .15, s * 5 - .82 + i * .15, .75, 1.5, z - .22, z + .22, 'tissu', T[(i + (z | 0) + 8) % 8], false); } }
    this.lieu(type ? 'vetements' : 'armurerie', 0, -.8); this.lieu(type ? 'vendeuse' : 'vendeur', 0, -3.7); this.plan(W, D, type ? '#ef7a9a' : '#d23b2f');
  }
  salleFete() {
    const W = 34, D = 20, h = 6.5; this.boite(-W / 2 - .3, W / 2 + .3, 0, .12, -D / 2 - .3, D / 2 + 2.5, 'beton', '#cfc8bc'); this.boite(-W / 2, W / 2, .12, .14, -D / 2, D / 2, 'carreau', '#4a4058', { solide: false, ech: 2 });
    const c = '#6a4a9c'; this.mur('x', D / 2, -W / 2, W / 2, .12, h, [[-2, 2, 0, 3.2, 'porte']], c); this.mur('x', -D / 2, -W / 2, W / 2, .12, h, [], c); this.mur('z', -W / 2, -D / 2, D / 2, .12, h, [], c); this.mur('z', W / 2, -D / 2, D / 2, .12, h, [], c);
    this.boite(-W / 2, W / 2, h + .12, h + .4, -D / 2, D / 2, 'beton', '#5a5064'); this.boite(-W / 2 - .2, W / 2 + .2, h + .2, h + 1.6, D / 2 - .2, D / 2 + .1, 'enduit', '#f2c230'); this.enseigne(2, 0, h - 1.2, D / 2 + .12, 13, 1.5);
    for (const x of [-15, -11, -7, 7, 11, 15]) { this.geo(new THREE.CylinderGeometry(.3, .34, h, 16), x, h / 2 + .1, D / 2 + .5, 'enduit', '#f4efe4'); this.boite(x - .3, x + .3, 0, h, D / 2 + .2, D / 2 + .8, null); }
    const b = (x0, x1, y0, y1, z0, z1, m, cc, s = true) => this.boite(x0, x1, .12 + y0, .12 + y1, z0, z1, m, cc, { solide: s, ech: 1 });
    b(-8, 8, 0, .4, -9.8, -5.6, 'bois', '#2a2030'); b(-2, 2, .4, 1.4, -8, -7.2, 'metal', '#24242a'); b(-1.6, -.4, 1.4, 1.46, -7.9, -7.3, 'ecran', '#111'); b(.4, 1.6, 1.4, 1.46, -7.9, -7.3, 'ecran', '#111');
    for (const x of [-6.5, 6.5]) { b(x - .9, x + .9, .4, 3.2, -9, -7.6, 'peint', '#141416'); for (const y of [.9, 1.8, 2.6]) this.geo(new THREE.TorusGeometry(.34, .07, 8, 22), x, .5 + y, -7.58, 'metal', '#777'); }
    b(-7.5, 7.5, 1.8, 5.2, -9.85, -9.75, 'ecran', '#20104a', false);
    this.piste = { carres: [] }; const [px, pz] = this.loc(0, 0); this.piste.x = px; this.piste.z = pz;
    b(12, 13, 0, 1.1, -7, 4, 'bois', '#3a2418'); b(11.9, 13.1, 1.1, 1.16, -7.1, 4.1, 'beton', '#ddd'); b(16, 16.8, 0, 2.6, -7, 4, 'bois', '#2a1a12'); for (let i = 0; i < 36; i++) this.geo(new THREE.CylinderGeometry(.04, .05, .32, 8), 16 - .1, .12 + [1.1, 1.75, 2.35][i % 3], -6.6 + (i / 3 | 0) * .85, 'verre', ['#2f7a3a', '#a8642a', '#c8d8e0'][i % 3]);
    for (let i = 0; i < 6; i++) { const x = i % 2 ? -14 : -10.5, z = -6 + (i >> 1) * 5; this.geo(new THREE.CylinderGeometry(.6, .6, .05, 22), x, .95, z, 'bois', '#e8dcc8'); this.geo(new THREE.CylinderGeometry(.05, .25, .8, 12), x, .52, z, 'metal', '#888'); this.boite(x - .5, x + .5, .12, .95, z - .5, z + .5, null); }
    this.lieu('bar', 11, -1); this.lieu('fete', 0, 1); this.lieu('dj', 0, -8.7); this.plan(W, D, '#a45ae0');
  }
  administ(ens, col, nom, n) { this.immeuble(28, 15, n, col); this.enseigne(ens, 0, 3.1, 7.6, 9, 1.2); this.boite(-4, 4, 2.9, 3.05, 7.5, 10.4, 'beton', '#eee8dc'); for (const x of [-3.7, 3.7]) this.boite(x - .15, x + .15, 0, 2.9, 10, 10.3, 'beton', '#eee8dc'); this.boite(-1.6, 1.6, .1, 2.6, 7.5, 7.6, 'verre', '#1c2a32', { solide: false }); this.lieu(nom, 0, 12.2); }
  lieu(n, x, z) { const [X, Z] = this.loc(x, z); this.lieux[n] = new THREE.Vector3(X, .15, Z); this.lieux[n].r = this.o.r * Math.PI / 2; }
  plan(W, D, c) { const t = this.o.r % 2; this.plans.push([this.o.x - (t ? D : W) / 2, this.o.z - (t ? W : D) / 2, t ? D : W, t ? W : D, c]); }
  poser(x, z, r, y = .12) { this.o = { x, y, z, r }; }

  // ---------- plan de la ville
  #sols() {
    const p = (x0, x1, z0, z1, y, m, col, ech = 5) => { this.boite(x0, x1, y - .02, y, z0, z1, m, col, { solide: false, ech }); };
    for (let x = -1400; x < 1400; x += 80) for (let z = -1472; z < 128; z += 80) if (x < -160 || x >= 160 || z < -112) p(x, x + 80, z, z + 80, -.05, 'herbe', '#d9cda6', 9); for (let x = -160; x < 160; x += 40) for (let z = -112; z < 128; z += 40) p(x, x + 40, z, z + 40, -.03, 'terre', '#fff', 6);
    for (const r of RUES) { for (let t = -114; t < 114; t += 12) { p(r - 6, r + 6, t, t + 12, .02, 'asphalte', '#fff', 6); if (!RUES.some(q => t >= q - 6 && t < q + 6)) p(t, t + 12, r - 6, r + 6, .02, 'asphalte', '#fff', 6); } }
    for (const r of RUES) for (let i = 0; i < 3; i++) {
      const a = RUES[i] + 6, b = RUES[i + 1] - 6;
      for (let t = a + 6; t < b - 6; t += 5) { p(r - .08, r + .08, t, t + 2.4, .035, 'peint', '#e8e4d4'); p(t, t + 2.4, r - .08, r + .08, .035, 'peint', '#e8e4d4'); }
      for (let k = 0; k < 9; k++) for (const e of [a + 1, b - 3.4]) { const u = r - 5 + k * 1.2; p(u, u + .55, e, e + 2.4, .035, 'peint', '#eeeae0'); p(e, e + 2.4, u, u + .55, .035, 'peint', '#eeeae0'); }
    }
    for (const x of [-72, 0, 72]) for (const z of [-72, 0, 72]) { this.boite(x - 30, x + 30, 0, .12, z - 30, z + 30, 'beton', '#d8d0c2', { ech: 4 }); p(x - 26.5, x + 26.5, z - 26.5, z + 26.5, .135, x || z ? 'terre' : 'herbe', '#fff', 6); }
  }
  #ville() {
    const T = ['#e8c98a', '#d98f6a', '#9fc0b4', '#efe6d2', '#b8c4d8', '#e6b0a0', '#cfd0a4', '#f0d8b8'], c = () => T[Math.floor(rnd() * T.length)];
    const lot = (bx, bz, i, f) => { const nord = i < 3; this.poser(bx + (i % 3 - 1) * 18.5, bz + (nord ? -17 : 17), nord ? 2 : 0); f(); };
    const m = n => () => this.maison(n, c()), I = (n, e) => () => this.immeuble(15 + rnd() * 2, 14, n, c(), e), K = () => this.case_(c());
    const B = { '-72,-72': [m(2), I(4, 6), K, I(3, 9), m(3), I(5, 11)], '72,72': [I(3, 7), m(2), I(5, 10), K, m(3), I(2, 8)], '-72,72': [K, I(4, 12), m(2), m(2), K, I(3, 14)], '0,72': [I(6, 5), m(3), I(3, 15), I(2, 8), K, m(2)] };
    for (const k in B) { const [x, z] = k.split(',').map(Number); B[k].forEach((f, i) => lot(x, z, i, f)); }
    this.poser(-72, 13.5, 0); this.salleFete(); [m(2), I(4, 10), K].forEach((f, i) => lot(-72, 0, i, f));
    lot(72, 0, 3, () => this.magasin(0, '#4a5058', 0)); lot(72, 0, 5, () => this.magasin(1, '#f4b8c8', 1)); lot(72, 0, 4, I(4, 5)); [I(3, 6), m(3), I(5, 14)].forEach((f, i) => lot(72, 0, i, f));
    this.poser(-10, -55.5, 0); this.administ(3, '#c9d4e6', 'commissariat', 3); lot(0, -72, 5, m(2)); [I(4, 12), I(6, 11), m(2)].forEach((f, i) => lot(0, -72, i, f));
    this.poser(62, -55.5, 0); this.administ(4, '#f2f0ea', 'hopital', 4); lot(72, -72, 5, K); [m(2), I(3, 7), K].forEach((f, i) => lot(72, -72, i, f));
    // place centrale : allées, monument original (étoile et vagues), étals
    this.poser(0, 0, 0, .135); this.boite(-26, 26, 0, .02, -1.8, 1.8, 'carreau', '#d9b48f', { solide: false, ech: 1.5 }); this.boite(-1.8, 1.8, 0, .02, -26, 26, 'carreau', '#d9b48f', { solide: false, ech: 1.5 });
    this.geo(new THREE.CylinderGeometry(6, 6.3, .5, 40), 0, .25, 0, 'beton', '#e6ddcc'); this.geo(new THREE.CylinderGeometry(5.4, 5.4, .04, 40), 0, .5, 0, 'verre', '#3a90a8'); this.geo(new THREE.CylinderGeometry(1, 1.8, 3.4, 8), 0, 1.7, 0, 'beton', '#d9cbb4');
    const st = new THREE.Shape(); for (let i = 0; i < 10; i++) { const r = i % 2 ? .75 : 1.8, a = i * Math.PI / 5 + Math.PI / 2; st[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } this.geo(new THREE.ExtrudeGeometry(st, { depth: .4, bevelSize: .08, bevelThickness: .08 }), 0, 5.1, -.2, 'metal', '#f2b632');
    this.boite(-5.3, 5.3, 0, 1, -5.3, 5.3, null); this.boite(-1.2, 1.2, 0, 7, -1.2, 1.2, null);
    for (const [x, z, k] of [[-18, -16, 0], [-10, -17, 1], [10, -17, 2], [18, -16, 3]]) { this.boite(x - 1.7, x + 1.7, .75, .85, z - .8, z + .8, 'bois', '#9a6a40'); this.boite(x - 1.7, x + 1.7, 0, .75, z - .8, z + .8, null); for (const [u, v] of [[-1.7, -1], [1.7, -1], [-1.7, 1], [1.7, 1]]) this.boite(x + u - .04, x + u + .04, 0, 2.5, z + v - .04, z + v + .04, 'bois', '#6a4428'); this.boite(x - 2, x + 2, 2.5, 2.56, z - 1.3, z + 1.3, 'tissu', ['#d8432f', '#2f8a6a', '#e8a62f', '#3a6ab8'][k], { solide: false }); for (let i = 0; i < 40; i++) this.geo(new THREE.SphereGeometry(.09, 8, 6), x - 1.5 + (i % 10) * .33, .93, z - .55 + (i / 10 | 0) * .34, 'peint', ['#e8862a', '#d8342a', '#e8c832', '#6aa03a'][(i / 10 + k | 0) % 4]); }
    for (const [x, z, r] of [[-9, 9, 0], [9, 9, 0], [-14, 3.4, 0], [14, 3.4, 0]]) { this.boite(x - 1, x + 1, .42, .48, z - .22, z + .22, 'bois', '#a87848'); this.boite(x - 1, x + 1, .5, .95, z + .2, z + .26, 'bois', '#a87848'); for (const u of [-.8, .8]) this.boite(x + u - .05, x + u + .05, 0, .42, z - .18, z + .22, 'metal', '#333'); }
    this.lieu('manger', -10, -15.3); this.lieu('place', 0, 12);
  }
  #aerodrome() {
    this.poser(0, 0, 0, 0); const { x0, x1, z, l } = PISTE, p = (a, b, c, d, y, m, col, ech = 6) => this.boite(a, b, y - .02, y, c, d, m, col, { solide: false, ech });
    p(x0, x1, z - l / 2, z + l / 2, .02, 'asphalte', '#ddd'); p(-90, -20, z + l / 2, -126, .015, 'beton', '#cfcabf'); p(-40, -32, -126, -112, .012, 'asphalte', '#fff');
    for (let x = x0 + 24; x < x1 - 24; x += 14) p(x, x + 7, z - .25, z + .25, .035, 'peint', '#f2f0e8'); for (const e of [x0 + 4, x1 - 16]) for (let k = 0; k < 8; k++) p(e, e + 12, z - 10 + k * 2.7, z - 8.8 + k * 2.7, .035, 'peint', '#f2f0e8'); for (const s of [-1, 1]) p(x0, x1, z + s * (l / 2 - .6) - .15, z + s * (l / 2 - .6) + .15, .034, 'peint', '#f2f0e8');
    for (let x = x0; x <= x1; x += 20) for (const s of [-1, 1]) this.geo(new THREE.SphereGeometry(.16, 8, 6), x, .16, z + s * (l / 2 + .6), 'lampe', '#ffe9a8');
    // hangar ouvert
    const W = 24, D = 18; this.poser(-78, -140, 1, 0); this.boite(-W / 2, W / 2, 0, 7, -D / 2, -D / 2 + .2, 'tole', '#9fb4c4', { ech: 1.5 }); for (const s of [-1, 1]) this.boite(s * W / 2 - .1, s * W / 2 + .1, 0, 7, -D / 2, D / 2, 'tole', '#9fb4c4', { ech: 1.5 }); this.boite(-W / 2 - .4, W / 2 + .4, 7, 7.25, -D / 2 - .3, D / 2 + .6, 'tole', '#7a8c9a', { ech: 1.5 }); this.boite(-W / 2, W / 2, 5.6, 7, D / 2 - .1, D / 2 + .1, 'tole', '#c84a32', { ech: 1.5 }); this.plan(W, D, '#6a90b0');
    this.poser(10, -134, 2, 0); this.immeuble(26, 10, 1, '#eef0f2'); this.enseigne(13, 0, 2.6, 5.1, 12, 1.1); this.poser(28, -134, 2, 0); this.boite(-2, 2, 0, 11, -2, 2, 'enduit', '#eef0f2'); this.boite(-3, 3, 11, 13.4, -3, 3, 'verre', '#22313a'); this.boite(-3.3, 3.3, 13.4, 13.8, -3.3, 3.3, 'peint', '#c84a32');
    this.lieux.avion = new THREE.Vector3(-48, 0, -150); this.lieux.hangar = new THREE.Vector3(-78, 0, -140);
  }
  #plage() {
    this.poser(0, 0, 0, 0); this.boite(-1400, 1400, -.05, .015, 124, 172, 'sable', '#fff', { solide: false, ech: 7 });
    for (let i = 0; i < 14; i++) { const x = -100 + i * 15.5, z = 134 + rnd() * 8; this.geo(new THREE.CylinderGeometry(.03, .03, 2.4, 6), x, 1.2, z, 'bois', '#d8c0a0'); this.geo(new THREE.ConeGeometry(1.7, .55, 14, 1, true), x, 2.4, z, 'tissu', ['#d8432f', '#f2f0ea', '#2f7ab0', '#e8b23a'][i % 4]); this.boite(x + .5, x + 1.1, .25, .32, z - .9, z + .9, 'tissu', '#f4efe4'); this.boite(x + .5, x + 1.1, 0, .25, z - .1, z + .1, 'bois', '#8a6a48'); }
    this.boite(-6, 6, 0, .3, 128, 134, 'bois', '#a87848'); this.boite(-6.4, 6.4, 3, 3.1, 127.6, 134.4, 'tole', '#c98a6a', { solide: false }); for (const [x, z] of [[-6, 128], [6, 128], [-6, 134], [6, 134]]) this.boite(x - .1, x + .1, 0, 3, z - .1, z + .1, 'bois', '#6a4428'); this.boite(-4, 4, .3, 1.3, 128.4, 129, 'bois', '#7a5030'); this.enseigne(8, 0, 2.2, 134.1, 6, .75);
    this.lieux.plage = new THREE.Vector3(0, 0, 146);
    const N = toile(256, (g, n) => { const d = g.createImageData(n, n); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const a = x / n * 6.283, b = y / n * 6.283, i = (y * n + x) * 4; d.data[i] = 128 + 26 * Math.sin(a * 3 + b * 2) + 22 * Math.sin(a * 7 - b * 5) + 14 * Math.sin(a * 13 + b * 11); d.data[i + 1] = 128 + 26 * Math.cos(b * 4 + a) + 22 * Math.cos(b * 9 - a * 6) + 14 * Math.sin(b * 15 + a * 10); d.data[i + 2] = 235; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); });
    N.colorSpace = THREE.NoColorSpace; N.anisotropy = 8; N.repeat.set(75, 38); this.vagues = N; const e = new THREE.Mesh(new THREE.PlaneGeometry(2800, 1400), new THREE.MeshStandardMaterial({ color: 0x1f6f86, roughness: .12, metalness: .15, normalMap: N, normalScale: new THREE.Vector2(.28, .28), envMapIntensity: 1.1 })); e.rotation.x = -Math.PI / 2; e.position.set(0, .04, 162 + 700); this.scene.add(e);
    const ec = new THREE.Mesh(new THREE.PlaneGeometry(2800, 3), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: .5, roughness: .8 })); ec.rotation.x = -Math.PI / 2; ec.position.set(0, .06, 162); this.scene.add(ec); this.ecume = ec;
  }
  #rue() { // lampadaires, poteaux électriques et câbles
    this.poser(0, 0, 0, 0); const fils = [];
    for (const x of [-72, 0, 72]) for (const z of [-72, 0, 72]) {
      for (const [u, v, r] of [[-15, 29.2, 0], [15, 29.2, 0], [-15, -29.2, 2], [15, -29.2, 2]]) { const s = v > 0 ? 1 : -1; this.boite(x + u - .06, x + u + .06, 0, 6.2, z + v - .06, z + v + .06, 'metal', '#5a6066'); this.boite(x + u - .05, x + u + .05, 6.1, 6.2, Math.min(z + v, z + v + s * 1.8), Math.max(z + v, z + v + s * 1.8), 'metal', '#5a6066', { solide: false }); this.boite(x + u - .12, x + u + .12, 6.02, 6.12, z + v + s * 1.4 - .25, z + v + s * 1.4 + .25, 'lampe', '#fff', { solide: false }); }
      for (const s of [-1, 1]) for (const v of [-24, 0, 24]) { const X = x + s * 29.3; this.boite(X - .1, X + .1, 0, 8, z + v - .1, z + v + .1, 'bois', '#6a5a4a'); this.boite(X - .9, X + .9, 7.3, 7.42, z + v - .06, z + v + .06, 'bois', '#6a5a4a', { solide: false }); if (v < 24) for (const o of [-.8, 0, .8]) for (let k = 0; k < 10; k++) for (const q of [k, k + 1]) fils.push(X + o, 7.45 - 1.1 * (q / 10) * (1 - q / 10) * 2, z + v + 24 * q / 10); }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(fils, 3)); this.scene.add(new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0x17171a })));
  }
  #fondre() {
    for (const s of this.tas.values()) {
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(s.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(s.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(s.u, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(s.c, 3)); g.setIndex(s.i);
      const m = new THREE.Mesh(g, this.M[s.m]); m.receiveShadow = true; m.castShadow = !/vitre|sable|herbe|terre|asphalte/.test(s.m); this.scene.add(m);
    } this.tas.clear();
  }
  #vegetation() {
    // palmier : tronc courbe et palmes découpées
    const P = [], N = [], K = [], I = [], add = (a, b, c, d, k) => { const i = P.length / 3; P.push(...a, ...b, ...c, ...d); const n = new THREE.Vector3().subVectors(new THREE.Vector3(...b), new THREE.Vector3(...a)).cross(new THREE.Vector3().subVectors(new THREE.Vector3(...d), new THREE.Vector3(...a))).normalize(); if (n.y < 0 && k[1] > k[0]) n.negate(); for (let q = 0; q < 4; q++) { N.push(n.x, n.y, n.z); K.push(...k); } I.push(i, i + 1, i + 2, i, i + 2, i + 3); };
    const ax = y => .9 * (y / 8) ** 2, H = 8;
    for (let k = 0; k < 14; k++) for (let j = 0; j < 9; j++) { const y0 = H * k / 14, y1 = H * (k + 1) / 14, r0 = .24 - .11 * k / 14 + .02, r1 = .24 - .11 * (k + 1) / 14, a = j / 9 * 6.283, b = (j + 1) / 9 * 6.283, c = k % 2 ? [.30, .23, .17] : [.36, .28, .20]; add([ax(y0) + Math.cos(b) * r0, y0, Math.sin(b) * r0], [ax(y0) + Math.cos(a) * r0, y0, Math.sin(a) * r0], [ax(y1) + Math.cos(a) * r1, y1, Math.sin(a) * r1], [ax(y1) + Math.cos(b) * r1, y1, Math.sin(b) * r1], c); }
    for (let f = 0; f < 17; f++) { const a = f * 2.4, up = .15 + (f % 4) * .28, L = 3.3 + rnd() * .7, dx = Math.cos(a), dz = Math.sin(a), pt = t => { const r = L * t * .93; return [ax(H) + dx * r, H + up * r * 1.1 - 2.6 * t * t * (1.25 - up * .6), dz * r]; }; const n = 20;
      for (let s = 1; s < n; s++) { const t = s / n, p = pt(t), q = pt(t + .045), l = .95 * Math.sin(Math.PI * Math.min(1, t * .85 + .12)) ** .7, g = .8 + rnd() * .45; for (const w of [-1, 1]) { const e = [p[0] - dz * w * l + dx * l * .5, p[1] - l * .42, p[2] + dx * w * l + dz * l * .5]; add(p, q, [e[0] + dx * .03, e[1], e[2] + dz * .03], e, [.115 * g, .20 * g, .045 * g]); } } }
    for (let i = 0; i < 6; i++) { const s = new THREE.SphereGeometry(.15, 8, 6).toNonIndexed(), a = i * 1.05, o = P.length / 3; for (let k = 0; k < s.attributes.position.count; k++) { P.push(s.attributes.position.getX(k) + ax(H) + Math.cos(a) * .28, s.attributes.position.getY(k) + H - .25, s.attributes.position.getZ(k) + Math.sin(a) * .28); N.push(s.attributes.normal.getX(k), s.attributes.normal.getY(k), s.attributes.normal.getZ(k)); K.push(.25, .2, .05); I.push(o + k); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); g.setIndex(I);
    const libre = (x, z, r) => !this.plans.some(([a, b, w, d]) => x > a - r && x < a + w + r && z > b - r && z < b + d + r);
    const pal = [], mg = []; for (let i = 0; i < 46; i++) { const x = -150 + i * 6.7 + rnd() * 4, z = 122 + rnd() * 22; if (Math.abs(x - 32) > 9) pal.push([x, z]); } for (let i = 0; i < 40; i++) { const s = i % 2 ? 1 : -1; pal.push([s * (122 + rnd() * 34), -110 + rnd() * 225]); } for (let i = 0; i < 60; i++) pal.push([(rnd() - .5) * 700, -230 - rnd() * 260]);
    for (const [x, z] of [[-20, 20], [20, 20], [-20, 6], [20, 6], [-22, -6], [22, -6], [-6, 22], [6, 22], [-5, -22], [5, -22]]) (Math.abs(x) > 15 && z > 0 ? mg : pal).push([x, z]);
    for (const x of [-72, 0, 72]) for (const z of [-72, 0, 72]) if (x || z) for (const [u, v] of [[-9, 0], [9, 2], [-26, 0], [26, 0], [0, 1]]) if (libre(x + u, z + v, 2)) (u % 2 ? mg : pal).push([x + u, z + v]);
    for (let i = 0; i < 90; i++) mg.push([(rnd() - .5) * 900, -215 - rnd() * 420]);
    const semer = (g, m, L, r, ech) => { const M = new THREE.InstancedMesh(g, m, L.length), X = new THREE.Object3D(); L.forEach(([x, z], i) => { X.position.set(x, 0, z); X.rotation.y = rnd() * 6.28; X.scale.setScalar(ech + rnd() * .35); X.updateMatrix(); M.setMatrixAt(i, X.matrix); if (r && Math.abs(x) < 170 && z > -240) this.mur3({ x0: x - r, x1: x + r, y0: 0, y1: 6, z0: z - r, z1: z + r }); }); M.castShadow = M.receiveShadow = true; M.frustumCulled = false; this.scene.add(M); return M; };
    this.palmes = semer(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .75, side: THREE.DoubleSide, envMapIntensity: .6 }), pal, .25, .85);
    // manguier : tronc et houppier de feuilles
    const f = toile(256, (g, n) => { g.clearRect(0, 0, n, n); for (let i = 0; i < 46; i++) { g.save(); g.translate(n * (.2 + rnd() * .6), n * (.2 + rnd() * .6)); g.rotate(rnd() * 6.28); const v = rnd(); g.fillStyle = `rgb(${50 + v * 50},${80 + v * 60},${26 + v * 20})`; g.beginPath(); g.ellipse(0, n * .08, n * .035, n * .12, 0, 0, 7); g.fill(); g.strokeStyle = 'rgba(200,210,140,.35)'; g.beginPath(); g.moveTo(0, -n * .03); g.lineTo(0, n * .19); g.stroke(); g.restore(); } }, false);
    const q = [], qn = [], qu = [], qi = []; for (let i = 0; i < 230; i++) { const a = rnd() * 6.283, b = Math.acos(1 - 1.55 * rnd()), r = 2.5 * (.72 + rnd() * .34), c = new THREE.Vector3(Math.sin(b) * Math.cos(a) * r, 4.2 + Math.cos(b) * r * .8, Math.sin(b) * Math.sin(a) * r), n = c.clone().sub(new THREE.Vector3(0, 3.4, 0)).normalize(), t = new THREE.Vector3(rnd() - .5, rnd() - .5, rnd() - .5).cross(n).normalize(), u = n.clone().cross(t), o = q.length / 3, s = .75 + rnd() * .4; for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const p = c.clone().addScaledVector(t, x * s).addScaledVector(u, y * s); q.push(p.x, p.y, p.z); qn.push(n.x, n.y, n.z); qu.push((x + 1) / 2, (y + 1) / 2); } qi.push(o, o + 1, o + 2, o, o + 2, o + 3); }
    const h = new THREE.BufferGeometry(); h.setAttribute('position', new THREE.Float32BufferAttribute(q, 3)); h.setAttribute('normal', new THREE.Float32BufferAttribute(qn, 3)); h.setAttribute('uv', new THREE.Float32BufferAttribute(qu, 2)); h.setIndex(qi);
    const etat = 4217; const F = semer(h, new THREE.MeshStandardMaterial({ map: f, alphaTest: .4, side: THREE.DoubleSide, roughness: .8, envMapIntensity: .5 }), mg, 0, .9), tr = new THREE.InstancedMesh(new THREE.CylinderGeometry(.16, .34, 4, 9).translate(0, 2, 0), new THREE.MeshStandardMaterial({ color: 0x4e3a2a, roughness: 1 }), mg.length), X = new THREE.Matrix4();
    mg.forEach(([x, z], i) => { F.getMatrixAt(i, X); tr.setMatrixAt(i, X); if (Math.abs(x) < 170 && z > -240) this.mur3({ x0: x - .3, x1: x + .3, y0: 0, y1: 3, z0: z - .3, z1: z + .3 }); }); tr.castShadow = true; tr.frustumCulled = false; this.scene.add(tr);
  }
  #ciel() {
    this.ciel = new THREE.Mesh(new THREE.SphereGeometry(1200, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { s: { value: new THREE.Vector3(.55, .5, .62).normalize() } }, vertexShader: 'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader: `varying vec3 d;uniform vec3 s;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      float b(vec2 p){float a=.5,r=0.;for(int i=0;i<5;i++){r+=a*n(p);p=p*2.03+7.;a*=.5;}return r;}
      void main(){vec3 v=normalize(d);float y=max(v.y,0.);vec3 c=mix(vec3(.80,.80,.76),vec3(.42,.58,.76),pow(y,.45));c=mix(c,vec3(.13,.30,.62),smoothstep(.2,1.,y));
      if(v.y>.02){vec2 p=v.xz/(v.y+.12);float k=smoothstep(.5,.78,b(p*1.5));vec3 w=mix(vec3(.72,.74,.78),vec3(1.05,1.02,.97),smoothstep(.4,.9,b(p*1.5+s.xz*.18)+.28));c=mix(c,w,k*smoothstep(.02,.2,v.y)*.85);}
      float m=max(dot(v,s),0.);c+=vec3(1.,.85,.6)*(pow(m,900.)*4.+pow(m,10.)*.16);gl_FragColor=vec4(c,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }` })); this.ciel.frustumCulled = false; this.ciel.renderOrder = -1; this.scene.add(this.ciel);
  }
  // ---------- physique
  sol(x, z, y) {
    let h = -.0, l = this.grille.get(Math.floor(x / 12) * 1000 + Math.floor(z / 12)); if (l) for (const b of l) if (x > b.x0 && x < b.x1 && z > b.z0 && z < b.z1 && b.y1 <= y + .45 && b.y1 > h) h = b.y1;
    for (const r of this.rampes) if (x >= r.x0 && x <= r.x1 && z >= r.z0 && z <= r.z1) { const t = r.sx ? (x - r.x0) / (r.x1 - r.x0) : (z - r.z0) / (r.z1 - r.z0), v = r.a + (r.b - r.a) * t; if (v <= y + .5 && v > h) h = v; }
    return h;
  }
  pousser(p, r, haut = 1.7, marche = .45) { // sort un cercle des murs ; renvoie vrai s'il a touché
    let t = false; const i = Math.floor(p.x / 12), j = Math.floor(p.z / 12);
    for (let a = i - 1; a <= i + 1; a++) for (let c = j - 1; c <= j + 1; c++) { const l = this.grille.get(a * 1000 + c); if (l) for (const b of l) {
      if (b.y1 <= p.y + marche || b.y0 >= p.y + haut) continue; const cx = Math.max(b.x0, Math.min(p.x, b.x1)), cz = Math.max(b.z0, Math.min(p.z, b.z1)); let dx = p.x - cx, dz = p.z - cz, d = Math.hypot(dx, dz); if (d >= r) continue; t = true;
      if (d > 1e-5) { p.x = cx + dx / d * r; p.z = cz + dz / d * r; } else { const q = [p.x - b.x0, b.x1 - p.x, p.z - b.z0, b.z1 - p.z], m = Math.min(...q), k = q.indexOf(m); if (k === 0) p.x = b.x0 - r; else if (k === 1) p.x = b.x1 + r; else if (k === 2) p.z = b.z0 - r; else p.z = b.z1 + r; } } }
    return t;
  }
  rayon(o, d, max) { // distance du premier mur
    let best = max; const vus = new Set();
    for (let t = 0; t <= max + 6; t += 6) { const i = Math.floor((o.x + d.x * t) / 12), j = Math.floor((o.z + d.z * t) / 12);
      for (let a = i - 1; a <= i + 1; a++) for (let c = j - 1; c <= j + 1; c++) { const k = a * 1000 + c; if (vus.has(k)) continue; vus.add(k); const l = this.grille.get(k); if (l) for (const b of l) {
        let u = 0, v = best; for (const [s, e, x, y] of [[o.x, d.x, b.x0, b.x1], [o.y, d.y, b.y0, b.y1], [o.z, d.z, b.z0, b.z1]]) { if (Math.abs(e) < 1e-7) { if (s < x || s > y) { v = -1; break; } continue; } let m = (x - s) / e, n = (y - s) / e; if (m > n) [m, n] = [n, m]; if (m > u) u = m; if (n < v) v = n; if (u > v) break; } if (u <= v && v >= 0 && u < best) best = u; } } if (t > best) break; }
    if (d.y < 0) best = Math.min(best, Math.max(0, -o.y / d.y)); return best;
  }
  animer(t) { this.vagues.offset.set(t * .012, t * .02); this.ecume.position.z = 161.5 + Math.sin(t * .6) * 1.3; this.ecume.material.opacity = .35 + .25 * Math.sin(t * .6 + 1); }
}
