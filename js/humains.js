// Personnages : assemblage (corps + vêtements), couleurs, squelette, démarche, émotions du visage.
import * as T from 'three';
import { binaire, legere } from './pack.js';
import { image, lis } from './charge.js';
import { deforme, repere } from './visage.js';
import { ombre } from './chair.js';

const TY = { uint16: Uint16Array, int16: Int16Array, uint8: Uint8Array, int8: Int8Array };
const D = Math.PI / 180;
let H, BIN; const IMG = {}, BINS = {};
const get = ([o, n, t, b]) => new TY[t](b ? BINS[b] : BIN, o, n);
// corps du héros (M3), de l'actrice (F3) et de la vendeuse (F4) : données propres dans assets/heros.* et assets/filles.*. Le quatrième nombre d'un tableau dit de quel fichier il vient.
const marque = (o, b) => { if (Array.isArray(o) && o.length === 3 && TY[o[2]]) o.push(b); else if (o && typeof o === 'object') for (const v of Object.values(o)) marque(v, b); return o; };
const de = (e, c, b) => get(e[c][b] || e[c][b[0] + 1] || e[c].M1);
/** Coiffure dessinée sur une tête d'homme : passage à la tête d'une femme (échelle et décalage par axe), relevé sur l'afro qui existe pour les deux. */
const recale = {}, recadre = b => recale[b] ||= (() => { const e = H.parts.H_afro, p = de(e, 'pos', 'M1'), q = de(e, 'pos', b), n = e.n, r = []; for (let k = 0; k < 3; k++) { let a = 0, c = 0, u = 0, v = 0; for (let i = 0; i < n; i++) { a += p[i * 3 + k] / n; c += q[i * 3 + k] / n; } for (let i = 0; i < n; i++) { const d = p[i * 3 + k] - a; u += d * (q[i * 3 + k] - c); v += d * d; } r.push([u / v, (c - a * u / v) / 1e4]); } return r; })();
// têtes à part (F3 l'actrice, F4 la vendeuse, F5 Maya) ; visages fins : peau peinte à part, plus nette, sourcils poil à poil (tools/build_tetes.py)
const FILLE = b => b === 'F3' || b === 'F4' || b === 'F5', FIN = b => b[0] === 'F' || b === 'M1' || b === 'M2', SCULPTE = { M3: 'H', M4: 'B' };   // corps sculptés à part : le héros et le Baron (assets/baron.*), avec leurs propres peaux

const img = n => image(n + '.webp').then(i => IMG[n] = i);
export const OUTFITS = { M: ['torse', 'tee', 'chemise', 'raye', 'pull', 'veste', 'costume', 'salopette', 'plongee'], F: ['tee', 'tailleur', 'short', 'robe_soir', 'robe_ete', 'robe_droite', 'robe_boheme', 'robe_noire', 'robe_polo', 'jean', 'camo', 'ondule', 'strass', 'robe_lacets', 'plongee'] };
const DEUX = ['camo', 'ondule', 'strass'];   // en deux pièces : une bande de ventre se voit
// gilets et manteaux : portés par-dessus ces tenues
export const DESSUS = { gilet: ['tee', 'chemise', 'raye', 'pull', 'tailleur'], doudoune: ['tee', 'chemise', 'raye', 'pull', 'tailleur', 'short'], blazer: ['tee', 'chemise', 'raye', 'pull', 'tailleur', 'short', 'robe_droite'], manteau: ['tee', 'chemise', 'raye', 'pull', 'costume', 'tailleur', 'robe_droite'] };
export const overOf = L => DESSUS[L.over]?.includes(L.outfit) ? L.over : null;
const lisJson = n => lis(n + '.json').then(async b => JSON.parse(await b.text()));
/** Pièces du héros : positions ajoutées aux tenues communes, ou pièces entières. */
const ajoute = P => { for (const [n, e] of Object.entries(P)) { const c = H.parts[n]; if (c) { Object.assign(c.pos, e.pos); Object.assign(c.nrm, e.nrm); } else H.parts[n] = e; } };
export async function loadHumans() {
  let HE; const js = lisJson;
  await Promise.all([js('humains').then(j => H = j), binaire('humains').then(b => BIN = b), js('heros').then(j => HE = marque(j, 'heros')), binaire('heros').then(b => BINS.heros = b),
    ...['peau_M', 'peau_F', 'peau_M_n', 'peau_F_n', 'yeux', 'sourcils', 'cils', 'dents', 'S_baskets', 'S_cuir', 'S_sandales', ...HEROS, ...toutes().filter(n => !fichier(n)).flatMap(n => [n, n + '_n'])].map(img)]); Object.assign(H.bodies, HE.bodies); H.masksH = HE.masksH;
  H.lodH = HE.lodH; ajoute(HE.parts);
}
const HEROS = ['peau_H', 'visage_H', 'pec_H', 'bras_H'].flatMap(n => [n, n + '_n']).concat('visage_F1', 'visage_F1_n', 'visage_F2', 'visage_F2_n', 'visage_M1', 'visage_M1_n', 'visage_M2', 'visage_M2_n', 'tatou_lion', 'tatou_corps', 'tatou_bras', 'barbe_peau', 'barbe', 'C_durag', 'M_torse', 'M_torse_n'), FILLES = ['visage_F5', 'visage_F5_n', 'lisses', 'visage_F3', 'visage_F3_n', 'visage_F4', 'visage_F4_n', 'crane_F4', 'S_claquettes', 'S_claquettes_n', 'S_tresse', 'S_tresse_n', 'C_bonnet', 'C_bonnet_n'], BARON = ['peau_B', 'visage_B', 'pec_B', 'bras_B', 'M_debardeur'].flatMap(n => [n, n + '_n']).concat('barbe_B', 'C_bandana');
// Tenues téléchargées après l'accueil (tools/serre.py et tools/poids.mjs lisent cette liste). En attendant, une tenue proche les remplace, puis chacun se change.
export const TARD = ['x_gilet', 'x_doudoune', 'x_blazer', 'x_manteau', 'robe_boheme', 'robe_soir', 'robe_noire', 'robe_droite', 'robe_polo', 'camo', 'ondule', 'strass', 'robe_lacets', 'costume', 'salopette', 'raye', 'tailleur', 'plongee'];
const toutes = () => ['M', 'F'].flatMap(s => [...OUTFITS[s].filter(o => o !== 'torse'), ...Object.keys(DESSUS).map(o => 'x_' + o)].map(o => `${s}_${o}`)), fichier = n => TARD.includes(n.slice(2)), attente = []; let complet = false;
/** Cette tenue arrive-t-elle après l'accueil ? */
/** Un habit retiré pendant que la carte graphique prépare ses programmes est jeté après : le jeter avant fait échouer la préparation. */
export const chantier = { n: 0, l: [], fini() { if (!--this.n) for (const f of this.l.splice(0)) f(); } }; const jette = f => { if (chantier.n) chantier.l.push(f); else f(); };
const NEUF = { hair: ['nattes', 'lisse'], hat: 'bonnet', shoes: ['claquettes', 'tresse'] };   // coiffure, bonnet et sandales du lot « filles »
export const tardive = L => TARD.includes(L.outfit) || !!overOf(L) || FILLE(L.body) || L.body === 'M4' || NEUF.hair.includes(L.hair) || L.hat === NEUF.hat || NEUF.shoes.includes(L.shoes);
const enAttente = L => !complet && tardive(L), proche = L => L.body === 'M4' ? { ...L, body: 'M2', outfit: 'tee', barbe: 'pleine', hat: 'durag', acc: null } : ({ ...L, over: null, acc: null, body: FILLE(L.body) ? 'F1' : L.body, hair: NEUF.hair.includes(L.hair) ? 'vanilles' : L.hair, hat: L.hat === NEUF.hat ? null : L.hat, shoes: NEUF.shoes.includes(L.shoes) ? 'sandales' : L.shoes, outfit: !TARD.includes(L.outfit) ? L.outfit : L.sex === 'M' ? 'chemise' : /robe/.test(L.outfit) ? 'robe_ete' : 'tee' });
export async function loadTenues() {
  await Promise.all([binaire('humains2', BIN), Promise.all([lisJson('filles'), binaire('filles'), ...FILLES.map(img)]).then(([j, b]) => { BINS.filles = b; const F = marque(j, 'filles'); ajoute(F.parts); for (const k of ['bodies', 'masks', 'lodMasks', 'lod2Masks']) Object.assign(H[k], F[k]); return Promise.all([lisJson('boite'), binaire('boite')]); }).then(([j, b]) => { BINS.boite = b; const B = marque(j, 'boite'); ajoute(B.parts); for (const k of ['masks', 'lodMasks', 'lod2Masks']) Object.assign(H[k], B[k]); }), Promise.all([lisJson('tetes'), binaire('tetes')]).then(([j, b]) => { BINS.tetes = b; const F = marque(j, 'tetes'); ajoute(F.parts); Object.assign(H.bodies, F.bodies); }), Promise.all([lisJson('baron'), binaire('baron'), ...BARON.map(img)]).then(([j, b]) => { BINS.baron = b; const B = marque(j, 'baron'); ajoute(B.parts); Object.assign(H.bodies, B.bodies); H.masksB = B.masksB; H.lodB = B.lodB; }), lisJson('herost').then(j => ajoute(marque(j, 'herost').parts)), binaire('herost').then(b => BINS.herost = b), ...toutes().filter(fichier).flatMap(n => [n, n + '_n']).map(img)]); complet = true;
}
/** Chacun met sa vraie tenue, un par un pour ne pas saccader. */
export async function change() { for (const f of attente.splice(0)) { f(); await new Promise(r => setTimeout(r, 120)); } }
/** Toutes les tenues sont-elles arrivées ? */
export const completes = () => complet;
/** Refait f quand toutes les tenues sont là, si celle-ci manque encore. */
export const quandPrete = (L, f) => { if (enAttente(L)) attente.push(f); };

// ------------------------------------------------------------------ tissus : pagnes originaux dessinés par le code
const PALETTE = ['#17171a', '#202024', '#b9bcc2', '#ece7dc', '#a3161f', '#8d9198', '#0c0d11', '#131316', '#c9a24a'];   // accessoires : cuir, métal, perle, téléphone…
const PLATES = ['sandales', 'claquettes', 'tresse'], SEMELLE = { cuir: [40, 30, 24], sandales: [176, 138, 96], claquettes: [52, 50, 42], tresse: [104, 74, 50] };
export const WAX = [
  { n: 'Soleil', c: ['#0d2f6e', '#f2a516', '#f5e9cf', '#c4341c'] }, { n: 'Lagune', c: ['#0b5d63', '#f3c33c', '#eaf3ea', '#112f3b'] },
  { n: 'Piment', c: ['#a51f1b', '#f6b52a', '#1c1720', '#fbf0d8'] }, { n: 'Forêt', c: ['#14532d', '#e8b321', '#f4f0df', '#7a1f18'] },
  { n: 'Nuit', c: ['#241344', '#e9582b', '#f7d9a0', '#3f86c4'] }, { n: 'Indigo', c: ['#17255e', '#e9eef6', '#5f8fd0', '#0b1230'] }];
const waxC = {};
/** Toiles de camouflage dessinées par le code : numéros à partir de 50. */
export const CAMOS = [{ n: 'Camouflage vert', c: ['#46562b', '#a59a2c', '#17190f', '#2f3d20'] }, { n: 'Camouflage sable', c: ['#9c8459', '#cbb887', '#4a3a26', '#6f6040'] }, { n: 'Camouflage police', c: ['#2a4688', '#8c9fc6', '#121a38', '#46659f'], fige: 1 }];
export const nomTissu = i => (i >= 50 ? CAMOS[i - 50] : WAX[i]).n;
function camo({ c }, g, S) { // taches allongées, sans raccord
  const N = 64, al = (s => () => (s = s * 16807 % 2147483647) / 2147483647)(77), gr = Array.from({ length: 3 }, () => Float32Array.from({ length: N * N }, al)), d = g.createImageData(S, S), col = c.map(hex), li = t => t * t * (3 - 2 * t);
  const br = (k, x, y, fx, fy) => { x *= fx / S; y *= fy / S; const i = x | 0, j = y | 0, u = li(x - i), v = li(y - j), q = (a, b) => gr[k][(b % fy) * N + a % fx]; return (q(i, j) * (1 - u) + q(i + 1, j) * u) * (1 - v) + (q(i, j + 1) * (1 - u) + q(i + 1, j + 1) * u) * v; };
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const h = k => br(k, x, y, 5, 10) * .62 + br(k, x, y, 11, 20) * .28 + br(k, x, y, 24, 40) * .10, f = col[h(2) > .60 ? 2 : h(1) > .57 ? 1 : h(0) > .56 ? 3 : 0], o = (y * S + x) * 4; d.data[o] = f[0]; d.data[o + 1] = f[1]; d.data[o + 2] = f[2]; d.data[o + 3] = 255; } g.putImageData(d, 0, 0);
}
export function waxCanvas(i) {
  if (waxC[i]) return waxC[i];
  const S = 256, cv = document.createElement('canvas'); cv.width = cv.height = S; const g = cv.getContext('2d'); if (i >= 50) { camo(CAMOS[i - 50], g, S); return waxC[i] = cv; } const { c } = WAX[i];
  g.fillStyle = c[0]; g.fillRect(0, 0, S, S); const N = 4, s = S / N;
  for (let y = -1; y <= N; y++) for (let x = -1; x <= N; x++) {
    const px = (x + .5 + (y & 1) * .5) * s, py = (y + .5) * s; g.save(); g.translate(px, py); g.lineWidth = 2.4;
    if (i % 3 === 0) { for (let r = 28; r > 3; r -= 6) { g.beginPath(); g.arc(0, 0, r, 0, 7); g.fillStyle = c[1 + (r / 6 | 0) % 3]; g.fill(); } g.strokeStyle = c[1]; for (let a = 0; a < 16; a++) { g.rotate(Math.PI / 8); g.beginPath(); g.moveTo(0, 29); g.lineTo(0, 35); g.stroke(); } }
    else if (i % 3 === 1) { for (let a = 0; a < 8; a++) { g.rotate(Math.PI / 4); g.beginPath(); g.ellipse(0, 17, 7, 14, 0, 0, 7); g.fillStyle = c[1 + a % 2]; g.fill(); g.strokeStyle = c[3]; g.stroke(); } g.beginPath(); g.arc(0, 0, 6, 0, 7); g.fillStyle = c[3]; g.fill(); }
    else { for (let k = 4; k > 0; k--) { g.beginPath(); g.moveTo(0, -k * 8.5); g.lineTo(k * 7, 0); g.lineTo(0, k * 8.5); g.lineTo(-k * 7, 0); g.closePath(); g.fillStyle = c[k % 4]; g.fill(); } g.fillStyle = c[1]; for (const [a, b] of [[32, 0], [-32, 0]]) { g.beginPath(); g.arc(a, b, 4, 0, 7); g.fill(); } }
    g.restore();
  }
  return waxC[i] = cv;
}
const waxPx = {}; const waxData = i => waxPx[i] ||= waxCanvas(i).getContext('2d').getImageData(0, 0, 256, 256).data;
const hex = h => { const n = parseInt(h.slice(1), 16); return [n >> 16, n >> 8 & 255, n & 255]; };

// Zones de l'atlas : [x, y, taille] en fraction
const CELL = { corps: [0, 0, .5], tenue: [.5, 0, .5], shoe: [0, .5, .25], H_afro: [.25, .5, .25], yeux: [0, .75, .25], sourcils: [.25, .75, .125], cils: [.375, .75, .125], dents: [.25, .875, .125], H_tresses: [.375, .875, .125], hat: [.5, .5, .25], sur: [.75, .5, .25], visage: [.5, .75, .25], pec: [.75, .75, .25], bras: [.066, .262, .138], tout: [0, 0, 1], crane: [.31, .08, .19, .37] }, VIS = [.752, .383, .262];   // case du visage du héros dans l'image de peau
const px = (im, s, t = s) => { const c = document.createElement('canvas'); c.width = s; c.height = t; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0, s, t); const d = g.getImageData(0, 0, s, t); c.width = c.height = 1; return d; };

function atlas(L, S) {
  const cv = document.createElement('canvas'); cv.width = cv.height = S; const g = cv.getContext('2d');
  const at = (k) => { return CELL[k].map(v => Math.round(v * S)); };
  const k = hex(L.skin).map(v => v / 255 * 2), peau = (im, cell) => { const [x, y, s, t] = at(cell), d = px(IMG[im], s, t), a = d.data; for (let i = 0; i < a.length; i += 4) { a[i] *= k[0]; a[i + 1] *= k[1]; a[i + 2] *= k[2]; a[i + 3] = 255; } g.putImageData(d, x, y); };
  const M3 = SCULPTE[L.body], encre = (im, x, y, w, h) => { g.globalCompositeOperation = 'multiply'; g.drawImage(IMG[im], x, y, w, h); g.globalCompositeOperation = 'source-over'; };
  peau('peau_' + (M3 || L.sex), 'corps'); if (FIN(L.body)) peau('visage_' + L.body, 'visage'); if (L.body === 'F4') peau('crane_F4', 'crane');
  if (M3) { for (const c of ['bras', 'visage', 'pec']) peau(`${c}_${M3}`, c); if (L.vis) levres(g, ...at('visage'), k); if (M3 === 'H' && L.tatou !== '') { encre('tatou_corps', 0, 0, S * .375, S * .1875); encre('tatou_bras', ...at('bras'), at('bras')[2]); encre('tatou_lion', ...at('pec'), at('pec')[2]); } }
  if (L.barbe && L.sex === 'M') { if (M3) g.drawImage(IMG.barbe_peau, ...at('visage'), at('visage')[2]); else g.drawImage(IMG.barbe_peau, ...at('visage'), at('visage')[2]); }
  const over = overOf(L), fonce = (c, k) => typeof c === 'number' ? c : '#' + hex(c).map(v => Math.min(255, v * k | 0).toString(16).padStart(2, '0')).join('');
  if (over) teint('sur', `${L.sex}_x_${over}`, [null, L.overColor || '#23262e', over === 'gilet' ? fonce(L.overColor || '#23262e', .72) : fonce(L.overColor || '#23262e', .8), over === 'doudoune' ? '#c9ccd0' : '#2a211b']);
  else if (L.acc) { const [x, y, s] = at('sur'); PALETTE.forEach((c, i) => { g.fillStyle = c; g.fillRect(x + i % 4 * s / 4, y + (i >> 2) * s / 4, s / 4, s / 4); }); }
  teint('tenue', `${L.sex}_${L.outfit}`, [null, L.top, L.bottom, L.accent || (L.outfit === 'ondule' ? fonce(typeof L.top === 'number' ? '#5b3218' : L.top, .10) : L.outfit === 'strass' ? '#e6ebf2' : L.outfit === 'robe_lacets' ? '#a3243c' : L.outfit.startsWith('robe') ? fonce(typeof L.top === 'number' ? '#5b3218' : L.top, .6) : '#e8e2d4')]);
  function teint(cell, im, Z) { // ombrage du tissu x couleur ou pagne
    const [x, y, s] = at(cell), d = px(IMG[im], s), a = d.data, ech = L.outfit.startsWith('robe') ? 2.2 : L.outfit === 'camo' ? 2 : 1.35;
    const fl = Z.map(z => z == null ? null : typeof z === 'number' ? waxData(z) : hex(z)), wx = Z.map(z => typeof z === 'number');
    for (let i = 0, p = 0; i < a.length; i += 4, p++) {
      const sh = a[i] / 255 / .75, z = Math.max(1, Math.min(3, 255 - a[i + 3])), f = fl[z]; let r, v, b;
      if (wx[z]) { const u = ((p % s) / s * 512 * ech & 255), w = ((p / s | 0) / s * 512 * ech & 255), q = (w * 256 + u) * 4; r = f[q]; v = f[q + 1]; b = f[q + 2]; } else [r, v, b] = f;
      a[i] = r * sh; a[i + 1] = v * sh; a[i + 2] = b * sh; a[i + 3] = 255;
    }
    g.putImageData(d, x, y);
    if (cell === 'tenue' && L.badge && L.outfit === 'tee') { g.fillStyle = L.badge; g.font = `700 ${s * .055}px sans-serif`; g.textAlign = 'center'; g.fillText(L.word || 'POLICE', x + s * .55, y + s * .17); g.fillText(L.word || 'POLICE', x + s * .165, y + s * .15); }
  }
  { const [x, y, s] = at('shoe'), d = px(IMG['S_' + L.shoes], s), a = d.data, c = [[0, 0, 0], hex(L.shoeColor), SEMELLE[L.shoes] || [232, 230, 224], L.shoes === 'tresse' ? hex(L.shoeColor) : [225, 222, 214]];
    for (let i = 0; i < a.length; i += 4) { const sh = a[i] / 255 / .75, f = c[Math.max(1, Math.min(3, 255 - a[i + 3]))]; a[i] = f[0] * sh; a[i + 1] = f[1] * sh; a[i + 2] = f[2] * sh; a[i + 3] = 255; } g.putImageData(d, x, y); }
  for (const k of ['yeux', 'sourcils', 'cils', 'dents']) { const [x, y, s] = at(k); g.clearRect(x, y, s, s); if (k === 'sourcils') { g.fillStyle = '#0c0908'; g.fillRect(x, y, s, s); continue; } g.drawImage(IMG[k], x, y, s, s); if (k === 'yeux' && L.body !== 'F5') { g.globalCompositeOperation = 'multiply'; g.fillStyle = L.oeil || '#a37f68'; for (const [u, v] of [[.708, .298], [.291, .711]]) { g.beginPath(); g.arc(x + u * s, y + v * s, .114 * s, 0, 7); g.fill(); } g.globalCompositeOperation = 'source-over'; } }   // iris plus foncé que celui de Maya
  if (L.hair === 'lisse') lisses(g, ...at('H_afro'), L); else if (L.barbe === 'grosse' || L.barbe === 'pleine' && L.hair !== 'afro' || L.outfit === 'torse') { const [x, y, s] = at('H_afro'); g.clearRect(x, y, s, s); g.drawImage(L.barbe === 'grosse' ? IMG.barbe_B : IMG.barbe, x, y, s, s); } else { const [x, y, s] = at('H_afro'), d = g.createImageData(s, s), a = d.data, c = hex(L.hairColor || '#1b1411'); for (let i = 0; i < a.length; i += 4) { const q = i / 4, u = q % s, v = q / s | 0, n = .55 + .5 * Math.sin(u * .9 + 5 * Math.sin(v * .5)) * Math.sin(v * .8 + 4 * Math.sin(u * .37)) + Math.random() * .7; a[i] = c[0] * n; a[i + 1] = c[1] * n; a[i + 2] = c[2] * n; a[i + 3] = 255; } g.putImageData(d, x, y); }
  if (L.hair === 'court') boucles(g, ...at('H_tresses'), hex(L.hairColor || '#120e0c')); else { const [x, y, s] = at('H_tresses'); g.fillStyle = L.hairColor || '#17110e'; g.fillRect(x, y, s, s); g.fillStyle = 'rgba(255,255,255,.07)'; for (let i = 0; i < 24; i++) g.fillRect(x, y + i * s / 24, s, s / 60); }
  if (L.hat === 'bandana') g.drawImage(IMG.C_bandana, ...at('hat'), at('hat')[2]); else if (L.hat === 'bonnet') teint('hat', 'C_bonnet', [null, L.hatColor || '#a9abb0', '#fff', '#fff']); else if (L.hat === 'durag') { teint('hat', 'C_durag', [null, L.hatColor || '#141416', L.hatColor || '#141416', L.hatLogo || '#efe9da']); } else { const [x, y, s] = at('hat'); if (typeof L.hatColor === 'number') { const w = waxCanvas(L.hatColor); g.drawImage(w, 0, 0, 256, 256, x, y, s, s); } else { g.fillStyle = L.hatColor || '#222'; g.fillRect(x, y, s, s); } }
  const t = legere(new T.CanvasTexture(cv)); t.flipY = false; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t;
}
/** Lèvres du joueur : moins rouges que celles du héros, proches de sa peau. */
function levres(g, x, y, s, k) { const d = g.getImageData(x, y, s, s), a = d.data, r0 = k[0] / Math.max(.05, k[1]); for (let i = 0; i < a.length; i += 4) { const q = a[i] / Math.max(4, a[i + 1]) / r0, t = ss(1.08, 1.35, q) * .85; if (t > 0) { const l = a[i] * .3 + a[i + 1] * .59 + a[i + 2] * .11, m = l / (k[0] * .3 + k[1] * .59 + k[2] * .11); a[i] += (k[0] * m * 1.06 - a[i]) * t; a[i + 1] += (k[1] * m * .96 - a[i + 1]) * t; a[i + 2] += (k[2] * m - a[i + 2]) * t; } } g.putImageData(d, x, y); }
/** Petites boucles serrées, sans raccord ; la transparence donne la hauteur de chaque mèche. */
function boucles(g, x, y, s, c) {
  const n = 22, e = s / n, d = g.createImageData(s, s), a = d.data, P = Array.from({ length: n * n }, () => [Math.random(), Math.random(), .75 + Math.random() * .5, Math.random() * 6.3]);
  for (let j = 0; j < s; j++) for (let i = 0; i < s; i++) { const u = i / e, v = j / e, cu = u | 0, cv = v | 0; let h = 0, t = 1; for (let q = -1; q < 2; q++) for (let p = -1; p < 2; p++) { const [ox, oy, r, w] = P[(cv + q + n) % n * n + (cu + p + n) % n], dx = u - cu - p - ox, dy = v - cv - q - oy, l = Math.hypot(dx, dy), k = 1.16 - l * 1.05 / r; if (k > h) { h = k; t = .72 + .5 * Math.sin(l * 9 + Math.atan2(dy, dx) + w); } } const o = (j * s + i) * 4; h = Math.min(1, Math.max(.16, h)); for (let k = 0; k < 3; k++) a[o + k] = Math.min(255, c[k] * (.55 + 1.15 * t)); a[o + 3] = h * 255; }
  g.putImageData(d, x, y);
}
/** Couleurs des mèches : [côté droit, côté gauche] ; null garde la teinte d'origine (turquoise, bleu roi). */
export const MECHES = { turquoise: [null, null], rouge: ['#5e1220', '#8a2f16'], miel: ['#8a5a2c', '#5f3a1e'], violet: ['#43205f', '#7a2a5c'] };
/** Cheveux longs : trois colonnes de mèches (couleur de base, deux couleurs de mèches). Sans mèches colorées, la base sert partout. */
function lisses(g, x, y, s, L) {
  const c = document.createElement('canvas'); c.width = c.height = s; const q = c.getContext('2d', { willReadFrequently: true }), C2 = MECHES[L.meches], m = C2 ? 1 : 0; q.drawImage(IMG.lisses, 0, 0, s, s);
  if (!m) for (const k of [1, 2]) { q.clearRect(k * s / 3, 0, s / 3, s); q.drawImage(IMG.lisses, 0, 0, IMG.lisses.width / 3, IMG.lisses.height, k * s / 3, 0, s / 3, s); }
  const d = q.getImageData(0, 0, s, s), a = d.data, B = [[27, 22, 21], [11.5, 69, 71], [18, 25.5, 102]], lin = h => h && hex(h), v = [lin(L.hairColor), m && lin(C2[0]), m && lin(C2[1])];
  if (v.some(Boolean)) for (let i = 0; i < a.length; i += 4) {
    const z = m ? Math.min(2, (i / 4 % s) * 3 / s | 0) : 0, w = v[z], r = v[0]; if (z && w) { const h = Math.max(a[i + 1], a[i + 2]), t = Math.min(1, Math.max(0, (h - a[i]) / (h + 1) * 1.35)), l = h / Math.max(...B[z]); for (let k = 0; k < 3; k++) a[i + k] = Math.min(255, a[i + k] * (r ? r[k] / B[0][k] : 1) * (1 - t) + w[k] * l * t); }   // la racine garde la couleur de base
    else if (r && !z) for (let k = 0; k < 3; k++) a[i + k] = Math.min(255, a[i + k] * r[k] / B[0][k]);
  }
  g.putImageData(d, x, y); c.width = c.height = 1;
}
const nCache = {};
function atlasN(L, S) {
  const ov = overOf(L), M3 = SCULPTE[L.body], k = [L.body, L.outfit, ov, S, PLATES.indexOf(L.shoes), L.hat === 'bonnet'].join(); if (nCache[k]) return nCache[k];
  const cv = document.createElement('canvas'); cv.width = cv.height = S; const g = cv.getContext('2d'); g.fillStyle = '#8080ff'; g.fillRect(0, 0, S, S);
  g.drawImage(IMG[`peau_${M3 || L.sex}_n`], 0, 0, S / 2, S / 2); if (M3) for (const c of ['bras', 'visage', 'pec']) { const [x, y, s] = CELL[c]; g.drawImage(IMG[`${c}_${M3}_n`], x * S, y * S, s * S, s * S); } if (FIN(L.body)) g.drawImage(IMG[`visage_${L.body}_n`], S * .5, S * .75, S / 4, S / 4); g.drawImage(IMG[`${L.sex}_${L.outfit}_n`], S / 2, 0, S / 2, S / 2); if (ov) g.drawImage(IMG[`${L.sex}_x_${ov}_n`], S * .75, S * .5, S / 4, S / 4);
  if (IMG[`S_${L.shoes}_n`]) g.drawImage(IMG[`S_${L.shoes}_n`], 0, S * .5, S / 4, S / 4); if (L.hat === 'bonnet') g.drawImage(IMG.C_bonnet_n, S * .5, S * .5, S / 4, S / 4);
  const t = legere(new T.CanvasTexture(cv)); t.flipY = false; return nCache[k] = t;
}

const HAT = { casquette: 'C_casquette', beret: 'C_beret', foulard: 'C_foulard', afro: 'H_afro', tresses: 'H_tresses', durag: 'C_durag', vanilles: 'H_vanilles', nattes: 'H_nattes', bonnet: 'C_bonnet', bandana: 'C_bandana' };
const gCache = {}, Z6 = [0, 0, 0, 0, 0, 0];
const bodyTri = (k, M3) => { const t = get(H.parts[M3 ? 'corps_' + M3 : 'corps'].tri), b = get(M3 ? H['masks' + M3][k.slice(2)] : H.masks[k]), r = []; for (let i = 0; i < t.length / 3; i++) if (b[i >> 3] >> (i & 7) & 1) r.push(t[i * 3], t[i * 3 + 1], t[i * 3 + 2]); return r; };
/** Ligne des cheveux : hauteur au-dessus du haut du front selon l'angle (0 devant, 180 derrière), relevée sur la peau du jeu. */
const LIGNE = [[0, .026], [24, .021], [36, .002], [48, -.012], [60, -.036], [76, -.048], [90, -.036], [104, -.058], [118, -.090], [181, -.100]];
function cuir(B, x, y, z) {
  const dy = y - B.y, dz = z - B.z + .1, f = Math.abs(Math.atan2(x, dz)) / D; if (dy < -.125 || Math.abs(x) > (f < 106 ? .0735 : .0785) && dy < .004) return null; let k = 1; while (LIGNE[k][0] < f) k++; const [a, h] = LIGNE[k - 1], [b, i] = LIGNE[k], d = dy - h - (i - h) * (f - a) / (b - a); if (d < -.026) return null;
  const l = Math.hypot(x, dy + .02, dz) || 1, n = [x / l, (dy + .02) / l, dz / l], p = Math.acos(Math.min(1, Math.max(-1, n[1]))), c = Math.hypot(x, dz) || 1; return { w: ss(-.006, .022, d) * (.42 + .58 * ss(-.095, .012, dy)), e: d, d: n, u: p * x / c * 1.9, v: p * dz / c * 1.9 };
}
const TY0 = { M: 1.42, F: 1.32 }, orb = {};   // sous cette hauteur, le visage du joueur ne change rien
/** Centre et rayon des yeux d'un corps. */
const orbites = b => orb[b] ||= (() => { const p = de(H.parts.yeux, 'pos', b), n = H.parts.yeux.n, o = {}; let r = 0; for (const [s, g] of [['L', 1], ['R', -1]]) { const c = [1e9, 1e9, 1e9], d = [-1e9, -1e9, -1e9]; for (let i = 0; i < n; i++) if (p[i * 3] * g > 0) for (let k = 0; k < 3; k++) { c[k] = Math.min(c[k], p[i * 3 + k] / 1e4); d[k] = Math.max(d[k], p[i * 3 + k] / 1e4); } r = (d[1] - c[1]) / 2; o[s] = [(c[0] + d[0]) / 2, (c[1] + d[1]) / 2, d[2] - r]; } o.r = r; return o; })();
function geometry(L, lod) {
  const key = [L.body, L.outfit, L.shoes, L.hair, L.hat, overOf(L), L.acc, L.barbe, FILLE(L.body) ? 0 : L.face || 0, lod, L.vis?.id, !!H.parts.cils3, L.hair === 'court' ? L.vol ?? 1.6 : ''].join(); if (gCache[key]) return gCache[key];
  const vi = L.vis && deforme(L.body, L.vis, orbites(L.body));
  const mk = `${L.sex}_${L.outfit}_${L.sex === 'M' && L.shoes === 'sandales' ? 'cuir' : PLATES.includes(L.shoes) ? 'sandales' : L.shoes}`, M3 = SCULPTE[L.body], nu = H['lod' + M3], list = [M3 ? ['corps_' + M3, 'tout', lod && nu && (L.outfit === 'torse' || M3 === 'B') ? get(nu[lod]) : bodyTri(mk, M3)] : ['corps', 'corps', lod ? get([0, H.lodMasks, H.lod2Masks][lod][mk]) : bodyTri(mk)], [`${L.sex}_${L.outfit}`, 'tenue'], ['S_' + L.shoes, 'shoe'], ['yeux', 'yeux']];
  if (FIN(L.body)) { const t = list[0][2], uv = get(H.parts.corps.uv), f = i => { const u = uv[i * 2] / 4096, v = 1 - uv[i * 2 + 1] / 4096; return u > VIS[0] && u < VIS[0] + VIS[2] && v > VIS[1] && v < VIS[1] + VIS[2]; }, a = [], b = []; for (let i = 0; i < t.length; i += 3) (f(t[i]) && f(t[i + 1]) && f(t[i + 2]) ? a : b).push(t[i], t[i + 1], t[i + 2]); list[0][2] = b; list.push(['corps', 'visage', a]); }   // visage à part, plus fin
  if (DEUX.includes(L.outfit)) list.push(['F_ventre', 'corps']); if (L.acc && !overOf(L)) list.push(['A_' + L.acc, 'sur']); const over = overOf(L), bit = over ? 1 << H.dessus.indexOf(over) : 0, robe = L.outfit.startsWith('robe'), fk = FILLE(L.body) || vi ? 0 : (L.face || 0) % (H.visages + 1); if (over) list.push([`${L.sex}_x_${over}`, 'sur']);
  if (!lod) list.push(H.parts.cils3 ? ['cils3', 'sourcils'] : ['cils', 'cils'], ['dents', 'dents']);
  if (L.hair === 'vanilles') list.push([L.hat ? 'H_nuque' : 'H_vanilles', 'H_tresses']); else if (L.hair === 'nattes') { if (!L.hat) list.push(['H_nattes', 'H_tresses']); } else if (L.hair === 'lisse') { if (!L.hat) list.push(['H_lisses', 'H_afro']); } else if (HAT[L.hair] && !(L.hat && L.hair === 'afro')) list.push([HAT[L.hair], HAT[L.hair]]);
  if (L.barbe === 'pleine' && L.sex === 'M' && L.hair !== 'afro') list.push(['barbe', 'H_afro']); if (L.barbe === 'grosse') list.push(['barbe_B', 'H_afro']); if (L.outfit === 'torse') list.push(['A_bandes', 'H_afro']);
  if (HAT[L.hat]) list.push([HAT[L.hat], 'hat']);
  const P = [], N = [], U = [], SI = [], SW = [], IX = [], R = [], EV = [], FL = [], crane = L.hair === 'court' && !L.hat && repere(L.body), CR = new Map(); let nv = 0, craneIX = 0;
  for (const [pn, cell, mask] of list) {
    const e = H.parts[pn], idx = mask || get((lod === 2 && e.lod2) || (lod && e.lod) || e.idx), cv = bit && (e.cv || e['cv' + L.sex]) ? get(e.cv || e['cv' + L.sex]) : null, pos = de(e, 'pos', L.body), nr = de(e, 'nrm', L.body), uv = get(e.uv), si = get(e.si), sw = get(e.sw);
    const map = new Int32Array(e.n).fill(-1), [cx, cy, cs] = CELL[cell], v0 = nv, ro = cell === 'visage' ? .558 : pn === 'H_lisses' ? .93 : pn === 'cils3' ? .86 : cell === 'corps' ? .56 : cell === 'tout' ? .552 : cell === 'H_afro' ? .92 : cell === 'yeux' ? .08 : cell === 'shoe' ? .5 : cell === 'dents' ? .3 : cell === 'sur' ? (L.acc && !over ? .46 : over === 'doudoune' ? .5 : .84) : L.outfit === 'plongee' ? .42 : L.outfit === 'robe_soir' ? .46 : L.outfit === 'strass' ? .5 : .86, y0 = robe && L.outfit !== 'robe_polo' && L.outfit !== 'robe_lacets' && cell === 'tenue' ? 1.0 : over === 'manteau' && cell === 'sur' ? .95 : 0;
    const rc = L.sex === 'F' && /^H_(vanilles|nuque)$/.test(pn) && !e.pos[L.body] && !e.pos.F1 ? recadre(L.body) : null; let fm = null; if (fk && e.fv) { const fv = get(e.fv), fd = get(e.fd), fn = get(e.fn), n = fv.length; fm = new Map(); for (let q = 0; q < n; q++) { const o = ((fk - 1) * n + q) * 3; fm.set(fv[q], [fd[o] / 1e5, fd[o + 1] / 1e5, fd[o + 2] / 1e5, fn[o] / 127, fn[o + 1] / 127, fn[o + 2] / 127]); } }
    let c3 = 0, skip = false, enc = 0; const col = L.sex === 'F' && /^(tee|jean|short)$/.test(L.outfit) ? H.bodies[L.body].joints[H.bones.indexOf('neck')][1] : 0; const sous = cell === 'shoe' && !PLATES.includes(L.shoes) && (L.sex === 'M' || L.outfit === 'tee') && L.outfit !== 'plongee', cheville = H.bodies[L.body].joints[H.bones.indexOf('footL')];
    for (const i of idx) {
      if (cv && c3 % 3 === 0) skip = cv[idx[c3]] & cv[idx[c3 + 1]] & cv[idx[c3 + 2]] & bit; c3++; if (skip) continue;
      if (map[i] < 0) { map[i] = nv++; const m = fm?.get(i) || Z6, py = rc ? pos[i * 3 + 1] / 1e4 * rc[1][0] + rc[1][1] : pos[i * 3 + 1] / 1e4; let qx = pos[i * 3] / 1e4, qz = pos[i * 3 + 2] / 1e4; if (rc) { qx = qx * rc[0][0] + rc[0][1]; qz = qz * rc[2][0] + rc[2][1]; }
        if (sous && py > .11) { const a = Math.min(1, (py - .11) / .035) * .34, s = Math.sign(qx); qx += (s * cheville[0] - qx) * a; qz += (cheville[2] - .01 - qz) * a; } // tige de la chaussure sous le pantalon
        if (col && cell === 'corps') { const c = .005 * ss(.045, .07, Math.abs(qx)) * ss(col - .10, col - .06, py); qx -= nr[i * 3] / 127 * c; qz -= nr[i * 3 + 2] / 127 * c; if (c) enc = nr[i * 3 + 1] / 127 * c; else enc = 0; } else enc = 0;   // la peau reste sous l'encolure
        let qy = py - enc; if (crane && list[0][0] === pn) { const c = cuir(crane, qx, py, qz); if (c) CR.set(map[i], c); } if (vi && (py > TY0[L.sex])) [qx, qy, qz] = vi.sur(pn, qx, py, qz);
        P.push(qx + m[0], qy + m[1], qz + m[2]); N.push(nr[i * 3] / 127 + m[3], nr[i * 3 + 1] / 127 + m[4], nr[i * 3 + 2] / 127 + m[5]); FL.push(y0 ? Math.min(1, Math.max(0, (y0 - py) / .9)) : 0);
        const ue = e.ue || 4096; let u = uv[i * 2] / ue, w = uv[i * 2 + 1] / ue; if (cell === 'H_tresses') w /= 6; if (cell === 'tout') w = 1 - w; if (cell === 'visage') { u = (u - VIS[0]) / VIS[2]; w = 1 - (1 - w - VIS[1]) / VIS[2]; } u = Math.min(.996, Math.max(.004, u)); w = Math.min(.996, Math.max(.004, w));
        U.push(cx + u * cs, cy + (1 - w) * cs); for (let k = 0; k < 4; k++) { SI.push(si[i * 4 + k]); SW.push(sw[i * 4 + k] / 255); } R.push(cell === 'tout' && u > .5 && u < .75 && w < .25 ? .558 : ro); }
      IX.push(map[i]);
    }
    if (pn === list[0][0]) craneIX = IX.length; else if (cell === 'hat' && L.sex === 'M' && /casquette|beret|foulard/.test(L.hat)) avance(P, v0, IX, craneIX, repere(L.body));
    if (e.ev) { const ev = get(e.ev), ed = get(e.ed), n = ev.length; for (let q = 0; q < n; q++) if (map[ev[q]] >= 0) EV.push([map[ev[q]], ed, n, q]); }
  }
  if (crane) { // cheveux courts et crépus : plusieurs peaux fines autour du crâne, de moins en moins fournies vers l'extérieur
    const nb = [11, 6, 4][lod], ep = (L.vol ?? 1.6) / 100, tri = []; for (let i = 0; i < craneIX; i += 3) if (CR.has(IX[i]) && CR.has(IX[i + 1]) && CR.has(IX[i + 2])) tri.push(IX[i], IX[i + 1], IX[i + 2]);
    for (let c = 1; c <= nb; c++) { const t = c / nb, m2 = new Map(); for (const i of tri) { let j = m2.get(i); if (j === undefined) { m2.set(i, j = nv++); const q = CR.get(i), o = ep * t * q.w * (1.06 - .2 * Math.max(0, q.d[1]) ** 3 + .06 * Math.sin(q.d[0] * 9 + 1) * Math.sin(q.d[2] * 8) + .05 * Math.sin(q.d[2] * 13 + q.d[0] * 5)) + .0012, l = Math.hypot(N[i * 3], N[i * 3 + 1], N[i * 3 + 2]) || 1, n = [0, 1, 2].map(k => N[i * 3 + k] / l * .35 + q.d[k] * .65);
      for (let k = 0; k < 3; k++) { P.push(P[i * 3 + k] + n[k] * o); N.push(n[k]); } U.push(q.u, q.v); FL.push(0); R.push(2 + .10 + .70 * t ** .9 + Math.max(0, .006 - q.e) * 62); for (let k = 0; k < 4; k++) { SI.push(SI[i * 4 + k]); SW.push(SW[i * 4 + k]); } } IX.push(j); } }
  }
  const g = new T.BufferGeometry(), F = (a, n) => new T.Float32BufferAttribute(a, n);
  g.setAttribute('position', F(P, 3)); g.setAttribute('normal', F(N, 3)); g.setAttribute('uv', F(U, 2)); g.setAttribute('rough', F(R, 1)); g.setAttribute('flot', F(FL, 1));
  g.setAttribute('skinIndex', new T.Uint16BufferAttribute(SI, 4)); g.setAttribute('skinWeight', F(SW, 4)); g.setIndex(IX);
  g.morphTargetsRelative = true; g.morphAttributes.position = H.emotions.map((_, k) => { const a = new Float32Array(nv * 3); for (const [v, ed, n, q] of EV) for (let c = 0; c < 3; c++) a[v * 3 + c] = ed[(k * n + q) * 3 + c] / 1e5; return F(a, 3); });
  g.boundingSphere = new T.Sphere(new T.Vector3(0, .9, 0), 1.6); return gCache[key] = g;
}
/** Couvre-chef avancé juste assez pour que le front ne le traverse pas. P : sommets, le chapeau commence au rang v0. */
function avance(P, v0, IX, n, h) {
  if (!h) return;
  const cy = h.y - .03, cz = h.z - .10, A = 40, B = 20, G = new Float32Array(A * B), q = i => { const x = P[i * 3], y = P[i * 3 + 1] - cy, z = P[i * 3 + 2] - cz, r = Math.hypot(x, y, z); return [Math.floor((Math.atan2(x, z) / Math.PI + 1) / 2 * A * .9999), Math.floor((y / r + 1) / 2 * B * .9999), r, z]; };
  for (let k = 0; k < n; k++) { const i = IX[k]; if (P[i * 3 + 1] < cy) continue; const [a, b, r] = q(i); if (r > G[b * A + a]) G[b * A + a] = r; }
  let d = 0; for (let i = v0; i < P.length / 3; i++) { if (P[i * 3 + 1] < cy) continue; const [a, b, r, z] = q(i); if (z / r > .6 && G[b * A + a]) d = Math.max(d, G[b * A + a] + .004 - r); }
  d = Math.min(d, .02); for (let i = v0; i < P.length / 3; i++) P[i * 3 + 2] += d * ss(-.06, .07, P[i * 3 + 2] - cz);
}
const roughPatch = u => s => {
  s.uniforms.uJ = u;
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float rough; attribute float flot; uniform vec4 uJ; varying float vR;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvR=rough; if(flot>0.){ float a=atan(position.x,position.z-.02); float o=sin(a*3.+uJ.x*6.283-flot*2.6)*uJ.y+sin(a*5.-uJ.w*2.1+flot*3.)*(.35*uJ.y+.05); transformed+=normalize(vec3(position.x,0.,position.z-.02))*flot*flot*(o*.034+uJ.y*.012); transformed.z-=flot*flot*uJ.y*.035; }');
  // peau : lumière qui traverse légèrement aux bords (teinte chaude) + velouté
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vR;').replace('#include <map_fragment>', `if(vR>2.){ vec2 h=vMapUv*1.7; vec4 c=textureGrad(map,vec2(.375,.875)+.125*(.02+.96*fract(h)),dFdx(h)*.12,dFdy(h)*.12); float t=vR-2.; if(c.a<t) discard; diffuseColor=vec4(c.rgb*mix(.30,1.5,smoothstep(.1,.85,t))*mix(.55,1.35,c.a),1.); } else {
#include <map_fragment>
}`).replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nif(vR>2.){ material.specularColor*=.22; material.specularF90*=.25; }').replace('#include <normal_fragment_maps>', 'if(vR<=2.){\n#include <normal_fragment_maps>\n}').replace('#include <roughnessmap_fragment>', 'float roughnessFactor=vR>2.?.88:vR>.5505&&vR<.5535?.43:vR;')
    .replace('#include <opaque_fragment>', 'float sk=step(.55,vR)*step(vR,.57); float fr=pow(1.-saturate(dot(normal,normalize(vViewPosition))),3.); outgoingLight+=sk*fr*diffuseColor.rgb*vec3(.55,.28,.18)*.35*length(irradiance);\n#include <opaque_fragment>'); ombre(s, T);
};
export function material(L, S) {
  const m = new T.MeshStandardMaterial({ map: atlas(L, S), normalMap: atlasN(L, SCULPTE[L.body] && S >= 2048 ? 2048 : 1024), normalScale: new T.Vector2(.8, -.8), alphaTest: .4, roughness: 1, envMapIntensity: .8, side: L.hair === 'lisse' || L.outfit.startsWith('robe') || DEUX.includes(L.outfit) || overOf(L) ? T.DoubleSide : T.FrontSide });
  m.userData.uJ = { value: new T.Vector4() }; m.onBeforeCompile = roughPatch(m.userData.uJ); m.customProgramCacheKey = () => 'humain'; return m;
}

export const SKINS = ['#2f1b12', '#432619', '#5a3423', '#6f432c', '#8a5a3c', '#a97350', '#c99a78', '#e4bfa3', '#945731'];
export const EMOTIONS = ['neutre', 'joie', 'colere', 'peur', 'tristesse', 'surprise', 'douleur', 'degout'];

// ------------------------------------------------------------------ squelette
function rig(body, vis) {
  const B = H.bodies[body], n = H.bones.length, C = B.canon.map(c => new T.Matrix3().set(...c[0], ...c[1], ...c[2])), J = B.joints.map(j => new T.Vector3(...j)), dv = vis && deforme(body, vis, orbites(body)), bones = {}, arr = [], inv = [], rest = [];
  if (dv) for (const s of 'LR') { const j = J[H.bones.indexOf('eye' + s)], d = dv.oeil[s].d; j.x += d[0]; j.y += d[1]; j.z += d[2]; }
  for (let i = 0; i < n; i++) {
    const b = new T.Bone(), p = H.parents[i]; b.name = H.bones[i]; bones[b.name] = b; arr.push(b);
    if (p >= 0) { b.position.copy(J[i]).sub(J[p]).applyMatrix3(C[p]); arr[p].add(b); } else b.position.copy(J[i]);
    rest.push(b.position.clone());
    const Ci = new T.Matrix4().setFromMatrix3(C[i]).transpose(); // C^-1
    inv.push(new T.Matrix4().makeTranslation(J[i].x, J[i].y, J[i].z).multiply(Ci).invert());
  }
  return { arr, bones, inv, rest };
}

// ------------------------------------------------------------------ courbes de marche (cycle complet, degrés)
const G = {
  walk: { hip: [27, 24, 15, 5, -5, -12, -6, 13, 25, 29], knee: [4, 14, 17, 10, 6, 13, 38, 61, 50, 16], ank: [1, -6, 3, 7, 10, 5, -16, -7, 1, 3], toe: [12, 2, 0, 0, 8, 28, 22, 4, 4, 10] },
  run: { hip: [36, 32, 16, -3, -19, -21, -3, 25, 46, 45], knee: [17, 36, 38, 25, 15, 34, 78, 108, 86, 40], ank: [4, 13, 19, 9, -14, -24, -12, 0, 5, 5], toe: [5, 0, 0, 10, 28, 15, 5, 5, 5, 5] },
};
const cyc = (a, p) => { p = (p % 1 + 1) % 1 * 10; const i = p | 0, f = p - i, g = k => a[(k + 10) % 10], p0 = g(i - 1), p1 = g(i), p2 = g(i + 1), p3 = g(i + 2); return p1 + .5 * f * (p2 - p0 + f * (2 * p0 - 5 * p1 + 4 * p2 - p3 + f * (3 * (p1 - p2) + p3 - p0))); };
const mix = (a, b, t) => a + (b - a) * t, cl = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, ss = (a, b, v) => { v = cl((v - a) / (b - a)); return v * v * (3 - 2 * v); };

// Poses superposées. P(os, x, y, z) en degrés ; t = temps de la pose ; h = personnage.
const LR = (P, b, x, y, z) => { P(b + 'L', x, y, z); P(b + 'R', x, -y, -z); };
const grip = (P, s, k = 1) => { const g = s === 'L' ? -1 : 1; P('fing1' + s, 0, 0, 72 * k * g); P('fing2' + s, 0, 0, 92 * k * g); P('thumb' + s, 34 * k, 52 * k * g, 0); };
export const POSES = {
  repos(P, t, h) { const b = Math.sin(t * 1.7 + h.seed), w = Math.sin(t * .37 + h.seed * 3); P('spine', 1 + b * .6, w * 1.5, w * 1.2); P('chest', 1 + b * 1.1, w * 1, -w * 1.4); LR(P, 'clav', 0, 0, b * .8);
    P('uarmL', 3 + b, 0, 7); P('uarmR', 3 + b * .8, 0, -7); P('farmL', -14 - b, 0, 0); P('farmR', -13, 0, 0); LR(P, 'fing1', 0, 0, -14); LR(P, 'fing2', 0, 0, -20); P('thighL', -3 - w * 2, 7, 2.5 + w); P('thighR', -1 + w * 2, -7, -2.5 + w); P('shinL', 5 + w * 4, 0, 0); P('shinR', 4 - w * 4, 0, 0); P('footL', -2 - w * 2, 0, -3); P('footR', -3 + w * 2, 0, 3); P('head', 0, w * 5, 0); },
  pistolet(P, t, h) { const r = h.recoil; P('chest', 2 - r * 5, 14, 0); P('uarmR', -86 - r * 9 + h.aimPitch, -6, 4); P('farmR', -7 - r * 14, 0, 0); P('handR', -r * 16, 0, 0); P('uarmL', -78 - r * 7 + h.aimPitch, 0, -26); P('farmL', -34 - r * 8, 0, 0); grip(P, 'R', .8); grip(P, 'L', .7); P('head', 3, -12, 3); },
  fusil(P, t, h) { const r = h.recoil; P('chest', 4 - r * 6, -26, 0); P('uarmR', -48 + h.aimPitch * .8, 0, -34); P('farmR', -98 + r * 8, -30, 0); P('uarmL', -80 + h.aimPitch, 0, 2); P('farmL', -30 - r * 5, 0, 0); grip(P, 'R', .8); grip(P, 'L', .95); P('head', 8, 22, 8); },
  garde(P, t) { const b = Math.sin(t * 5) * 2; P('spine', 8, 0, 0); P('chest', 6, -18, 0); P('uarmL', -62 + b, 0, 10); P('farmL', -100, 0, 0); P('uarmR', -48 - b, 0, -14); P('farmR', -118, 0, 0); grip(P, 'L'); grip(P, 'R'); P('thighL', -24, 8, 6); P('thighR', 8, -14, -9); P('shinL', 26, 0, 0); P('shinR', 22, 0, 0); P('footL', -4, 0, 0); P('footR', -22, 0, 0); P('head', 4, 16, 0); },
  direct(P, t) { const k = ss(.02, .12, t) * (1 - ss(.2, .42, t)); POSES.garde(P, t); P('chest', 8, -18 + 42 * k, 0); P('spine', 9, 14 * k, 0); P('uarmR', mix(-48, -92, k), 0, mix(-14, 8, k)); P('farmR', mix(-118, -6, k), 0, 0); P('clavR', 0, 14 * k, 0); },
  crochet(P, t) { const a = ss(0, .1, t) * (1 - ss(.12, .2, t)), k = ss(.1, .22, t) * (1 - ss(.28, .5, t)); POSES.garde(P, t); P('chest', 6, -18 + 22 * a - 48 * k, 0); P('spine', 8, -20 * k, 0); P('uarmL', -68, 0, 10 + 55 * a + 40 * k); P('farmL', -100 + 25 * k, 0, 0); },
  pied(P, t) { const a = ss(0, .14, t) * (1 - ss(.38, .6, t)), k = ss(.12, .24, t) * (1 - ss(.3, .44, t)); POSES.garde(P, t); P('spine', 8 - 20 * a, 0, 0); P('thighR', 8 - 98 * a, -8, -6); P('shinR', 22 + 62 * a - 76 * k, 0, 0); P('footR', -22 * (1 - a), 0, 0); P('thighL', -8, 6, 4); P('shinL', 14, 0, 0); P('footL', -6, 0, 0); },
  lame(P, t) { const a = ss(0, .14, t) * (1 - ss(.16, .28, t)), k = ss(.15, .3, t) * (1 - ss(.36, .6, t)); POSES.garde(P, t); P('chest', 6 + 10 * k, -10 - 40 * a + 44 * k, 0); P('uarmR', -70 - 80 * a + 25 * k, 0, -40 * a + 26 * k); P('farmR', -70 + 55 * k, 0, 0); },
  volant(P, t, h) { const s = h.steer * 24; P('hips', -8, 0, 0); P('spine', 4, 0, 0); P('chest', 4, s * .1, 0); P('uarmL', -52 - s, 0, 6); P('farmL', -46 + s * .4, 0, 0); P('uarmR', -52 + s, 0, -6); P('farmR', -46 - s * .4, 0, 0); grip(P, 'L', .8); grip(P, 'R', .8); LR(P, 'thigh', -80, 0, 9); LR(P, 'shin', 68, 0, 0); P('footL', 5, 0, 0); P('footR', 10, 0, 0); P('head', -2, -s * .5, 0); },
  // apprenti de tokpa-tokpa, debout sur le marchepied arrière : une main sur la barre, l'autre appelle les clients
  accroche(P, t, h) { const b = Math.sin(t * 5 + h.seed) * 5; P('hips', 2, 10, -9); P('spine', 2, 8, -4); P('chest', -2, 10, -3); P('head', 0, 26, 4); P('uarmL', -104, 0, 30); P('farmL', -34, 0, 0); grip(P, 'L', .95); P('uarmR', -34 + b, 0, -58); P('farmR', -58 - b, 0, 0); P('handR', -10 + b, 0, 0); P('thighL', -4, 0, 8); P('shinL', 9, 0, 0); P('footL', -5, 0, 0); P('thighR', -16, 0, 2); P('shinR', 30, 0, 0); P('footR', -8, 0, 0); },
  accroche2(P, t, h) { const b = Math.sin(t * 5 + h.seed) * 5; P('hips', 2, -10, 9); P('spine', 2, -8, 4); P('chest', -2, -10, 3); P('head', 0, -26, -4); P('uarmR', -104, 0, -30); P('farmR', -34, 0, 0); grip(P, 'R', .95); P('uarmL', -118 + b, 0, 44); P('farmL', -36 - b, 0, 0); P('handL', -10 + b, 0, 0); P('thighR', -4, 0, -8); P('shinR', 9, 0, 0); P('footR', -5, 0, 0); P('thighL', -16, 0, -2); P('shinL', 30, 0, 0); P('footL', -8, 0, 0); },
  passager(P, t) { P('hips', -10, 0, 0); P('spine', 5, 0, 0); LR(P, 'thigh', -82, 0, 8); LR(P, 'shin', 80, 0, 0); LR(P, 'uarm', -24, 0, 6); LR(P, 'farm', -58, 0, 0); LR(P, 'fing1', 0, 0, -20); },
  moto(P, t, h) { const s = h.steer * 14; P('hips', 10, 0, 0); P('spine', 10, 0, 0); P('chest', 6, s * .3, 0); P('uarmL', -50 - s, 0, 13); P('farmL', -32 + s, 0, 0); P('uarmR', -50 + s, 0, -13); P('farmR', -32 - s, 0, 0); grip(P, 'L', .8); grip(P, 'R', .8); LR(P, 'thigh', -70, 0, 17); LR(P, 'shin', 82, 0, 0); LR(P, 'foot', -4, 0, 0); P('head', -18, 0, 0); },
  pagaie(P, t, h) { const w = Math.sin(t * 2.6) * cl(h.oar), v = Math.cos(t * 2.6) * cl(h.oar); P('hips', -4, 0, 0); P('spine', 12 + 12 * w, -14 + 8 * v, 0); P('chest', 6, -10 * w, 0); P('uarmR', -62 - 34 * w, 0, -16); P('farmR', -34 + 16 * w, 0, 0); P('uarmL', -92 - 26 * w, 0, -34); P('farmL', -46, 0, 0); grip(P, 'L'); grip(P, 'R'); LR(P, 'thigh', -84, 0, 12); LR(P, 'shin', 96, 0, 0); },
  saut(P, t) { P('spine', 8, 0, 0); P('uarmL', -46, 0, 34); P('uarmR', -30, 0, -38); LR(P, 'farm', -46, 0, 0); P('thighL', -58, 0, 4); P('shinL', 66, 0, 0); P('thighR', -14, 0, -4); P('shinR', 48, 0, 0); LR(P, 'foot', 22, 0, 0); },
  nage(P, t) { const a = t * 3.4; P('hips', 72, Math.sin(a) * 14, 0); P('chest', -8, 0, 0); P('head', -46, 0, 0); P('uarmL', -100 - 80 * Math.sin(a), 0, 14 + 12 * Math.cos(a)); P('uarmR', -100 + 80 * Math.sin(a), 0, -14 + 12 * Math.cos(a)); P('farmL', -20 - 25 * Math.max(0, Math.cos(a)), 0, 0); P('farmR', -20 - 25 * Math.max(0, -Math.cos(a)), 0, 0); P('thighL', 18 * Math.sin(a * 2), 0, 3); P('thighR', -18 * Math.sin(a * 2), 0, -3); LR(P, 'shin', 14, 0, 0); LR(P, 'foot', 50, 0, 0); },
  mains(P, t, h) { const b = Math.sin(t * 9 + h.seed) * 2; P('spine', 6, 0, 0); LR(P, 'uarm', -128 + b, 0, 26); LR(P, 'farm', -44, 0, 0); LR(P, 'thigh', -8, 0, 5); LR(P, 'shin', 16, 0, 0); LR(P, 'foot', -8, 0, 0); },
  parle(P, t, h) { const a = Math.sin(t * 2.1 + h.seed), b = Math.sin(t * 3.3 + h.seed * 2); P('uarmR', -28 - 14 * a, 0, -12 - 6 * b); P('farmR', -72 - 22 * b, 20 * a, 0); P('handR', -10 + 14 * a, 0, 0); P('uarmL', -8 - 12 * Math.max(0, b), 0, 9); P('farmL', -34 - 34 * Math.max(0, b), 0, 0); P('chest', 2, 4 * a, 0); P('head', 3 * b, 6 * a, 2 * b); },
  // concert : filmer bras levé, chanter au micro, jouer du clavier
  filme(P, t, h) { const b = Math.sin(t * 1.3 + h.seed); P('uarmR', -122 + b, 0, 4); P('farmR', -26, 0, 0); P('handR', -8, 0, 0); grip(P, 'R', .5); P('uarmL', -10, 0, 12); P('farmL', -38, 20, 0); P('head', -9, -6, 0); P('chest', -3, 0, 0); P('thighL', -4, 5, 5); P('thighR', -6, -5, -5); LR(P, 'shin', 8, 0, 0); LR(P, 'foot', -4, 0, 0); },
  chante(P, t, h) { const a = Math.sin(t * 1.63 + h.seed), b = Math.sin(t * .54 + h.seed), c = Math.sin(t * 5.45); P('uarmR', -44 + 2 * a, 0, -22); P('farmR', -122, -34, 0); P('handR', 10, 0, 0); grip(P, 'R', .85); P('uarmL', -62 - 52 * b + 6 * c, 0, 26 + 10 * a); P('farmL', -36 - 18 * a, 0, 0); LR(P, 'fing1', 0, 0, -8); grip(P, 'R', .85); P('hips', 3, 8 * a, 3 * a); P('chest', 3 + 2 * c, -6 * a, 0); P('head', -4 + 3 * c, 5 * a, 0); P('thighL', -12 - 4 * c, 6, 8); P('thighR', -10 + 4 * c, -6, -8); LR(P, 'shin', 18, 0, 0); LR(P, 'foot', -8, 0, 0); },
  clavier(P, t, h) { const a = Math.sin(t * 6.8 + h.seed), b = Math.sin(t * 3.4); P('spine', 8, 0, 0); P('chest', 6, 5 * b, 0); P('head', 10 + 5 * a, 4 * b, 0); P('uarmL', -26 + 3 * a, 0, 10 + 4 * b); P('farmL', -62, 0, 0); P('uarmR', -26 - 3 * a, 0, -10 + 4 * b); P('farmR', -62, 0, 0); LR(P, 'fing1', 0, 0, 14); LR(P, 'thigh', -6, 0, 5); LR(P, 'shin', 12, 0, 0); },
  telephone(P, t) { P('uarmR', -38, 0, -28); P('farmR', -138, 10, 0); grip(P, 'R', .7); P('head', 5, -4, -9); },
  charge(P) { LR(P, 'uarm', -10, 0, 9); P('uarmR', -168, 0, -8); P('farmR', -38, 0, 0); P('chest', -2, 0, 0); },
  danse(P, t, h) { const a = Math.sin(t * 6.2 + h.seed), b = Math.sin(t * 3.1 + h.seed); P('hips', 6, 14 * b, 7 * a); P('spine', 6, -12 * b, -6 * a); P('chest', 4, -10 * b, 5 * a); P('uarmL', -55 - 24 * a, 0, 30); P('farmL', -86 + 16 * b, 0, 0); P('uarmR', -55 + 24 * a, 0, -30); P('farmR', -86 - 16 * b, 0, 0); P('thighL', -26 - 14 * a, 6, 10); P('shinL', 38 + 16 * a, 0, 0); P('thighR', -26 + 14 * a, -6, -10); P('shinR', 38 - 16 * a, 0, 0); P('footL', -12, 0, 0); P('footR', -12, 0, 0); P('head', 6 * a, 0, 5 * b); },
  chute(P, t) { const k = ss(0, .55, t), r = ss(.35, .8, t); P('hips', -86 * k, 8 * k, 5 * k); P('spine', -6 + 10 * r, 6, 4); P('chest', -4, 0, 6); P('head', 10 - 18 * r, 24 * r, 0); P('uarmL', -50 * (1 - r), 0, 62 * k); P('farmL', -34 * k, 0, 0); P('uarmR', -70 * (1 - r) + 10, 0, -44 * k); P('farmR', -62 * k, 0, 0); P('thighL', -36 * k * (1 - r) - 12 * r, 0, 9); P('shinL', 46 * k * (1 - .5 * r), 0, 0); P('thighR', -14 * k, 0, -13); P('shinR', 20 * k, 0, 0); LR(P, 'foot', 24 * k, 0, 0); },
  palme(P, t, h) { const v = .35 + .65 * cl(h.effort ?? 1), a = t * (2.6 + 3.2 * v), k = Math.sin(a), q = Math.sin(a - 1.1), z = Math.sin(t * 1.1); P('hips', 78, 0, 0); P('spine', -4 + z * 2, 0, 0); P('chest', -8, 0, 0); P('head', -34, 0, 0); LR(P, 'uarm', 16 + z * 5, 0, 14); LR(P, 'farm', -26 - z * 5, 0, 0); P('thighL', -4 + 22 * v * k, 0, 3); P('thighR', -4 - 22 * v * k, 0, -3); P('shinL', 12 + 16 * v * Math.max(0, -q), 0, 0); P('shinR', 12 + 16 * v * Math.max(0, q), 0, 0); LR(P, 'foot', 52, 0, 0); },
  flotte(P, t) { const a = t * 2.4, k = Math.sin(a), c = Math.cos(a); P('hips', 12, 0, 0); P('spine', 4, 0, 0); P('chest', 2, k * 5, 0); P('head', -10, 0, 0); P('uarmL', -46 + 8 * c, 0, 34 + 16 * k); P('farmL', -38, 0, 0); P('uarmR', -46 - 8 * c, 0, -34 - 16 * k); P('farmR', -38, 0, 0); P('thighL', -28 + 16 * k, 0, 8); P('shinL', 44 - 18 * k, 0, 0); P('thighR', -28 - 16 * k, 0, -8); P('shinR', 44 + 18 * k, 0, 0); LR(P, 'foot', 36, 0, 0); },
  libre(P, t, h) { const v = Math.sin(t * 9) * 1.6, w = Math.sin(t * 1.3) * 4; P('hips', 80, 0, 0); P('spine', -10, 0, 0); P('chest', -14, 0, w * .4); P('head', -38, w, 0); P('uarmL', -34 + v, 0, 74); P('farmL', -72 + v, 0, 0); P('uarmR', -34 - v, 0, -74); P('farmR', -72 - v, 0, 0); P('thighL', 16 + v * .5, 0, 17); P('thighR', 16 - v * .5, 0, -17); P('shinL', 52 + w, 0, 0); P('shinR', 52 - w, 0, 0); LR(P, 'foot', 30, 0, 0); },
  voile(P, t, h) { const b = h.brk || 0, m = h.vir || 0, w = Math.sin(t * 1.2) * 3, l = b * 50 + Math.max(0, -m) * 40, r = b * 50 + Math.max(0, m) * 40; P('spine', -3, 0, 0); P('head', -4, m * -18, 0); P('uarmL', -158 + l, 0, 14); P('farmL', -34 - l * .9, 0, 0); P('uarmR', -158 + r, 0, -14); P('farmR', -34 - r * .9, 0, 0); grip(P, 'L', 1); grip(P, 'R', 1); P('thighL', -20 + w - b * 14, 0, 5); P('thighR', -14 - w - b * 14, 0, -5); P('shinL', 26 + w, 0, 0); P('shinR', 20 - w, 0, 0); LR(P, 'foot', 26, 0, 0); },
  bras(P, t, h) { const b = Math.sin(t * 1.5 + h.seed); P('uarmL', -26 + b, 0, 3); P('farmL', -92, 58, 0); P('uarmR', -31 + b, 0, -3); P('farmR', -84, -60, 0); LR(P, 'fing1', 0, 0, -24); P('chest', -3 + b * .6, 0, 0); P('thighL', -2, 5, 3); P('thighR', -9, -14, -5); P('shinR', 13, 0, 0); },
  porte(P, t) { const b = Math.sin(t * 1.4) * 1.5; P('uarmL', -138 + b, 0, 34); P('farmL', -62 - b, 0, 0); P('head', -3, 0, 0); P('chest', -4, 0, 0); },
  vend(P, t, h) { const b = Math.sin(t * 1.4 + h.seed), w = Math.sin(t * .31 + h.seed); P('uarmR', -48 + b, 0, -1); P('farmR', -36, 0, 0); P('handR', 6, 0, 0); grip(P, 'R', .55); P('uarmL', 4, 0, 8); P('farmL', -12, 0, 0); P('hips', 0, 3, -3); P('spine', 2, 0, 3); P('chest', 0, 4 + b, 0); P('thighL', -2, 5, 3); P('thighR', -11, -6, -3); P('shinR', 19, 0, 0); P('footR', -7, 0, 0); P('head', 2, 10 * w, 0); },
  poings(P, t, h) { const b = Math.sin(t * 1.5 + h.seed); P('uarmL', 3 + b, -35, 44); P('farmL', -111 - b, 88, 0); P('uarmR', 3 + b, 35, -44); P('farmR', -111 - b, -88, 0); grip(P, 'L', 1.15); grip(P, 'R', 1.15); LR(P, 'clav', 0, 0, 3 + b); P('chest', -3 + b, 0, 0); P('head', 3, 0, 0); P('thighL', -4, 8, 7); P('thighR', -4, -8, -7); P('shinL', 7, 0, 0); P('shinR', 7, 0, 0); },
  // Afi aux retrouvailles : elle ouvre les bras en courant, passe les bras autour du cou ; lui la tient par la taille
  elance(P) { LR(P, 'uarm', -62, 0, 34); LR(P, 'farm', -30, 0, 0); P('chest', -4, 0, 0); P('head', -6, 0, 0); },
  enlace(P, t, h) { const b = Math.sin(t * 1.6) * 1.2, k = h.clos || 0; P('hips', 3, 0, 0); P('spine', 4, 0, 0); P('chest', 3 + b * .5, 0, 0); P('head', mix(2, -12, k), 0, 15 * k); P('uarmL', -61 + b, -56, 55); P('farmL', -81, -27, 0); P('handL', -11, 0, -15); P('uarmR', -55 + b, 56, -59); P('farmR', -84, -9, 0); P('handR', 14, 0, 31); LR(P, 'fing1', 0, 0, -8); LR(P, 'thigh', -3, 0, 2); P('shinL', 5, 0, 0); P('shinR', 5 + 46 * k, 0, 0); LR(P, 'foot', 16, 0, 0); },
  etreint(P, t, h) { const b = Math.sin(t * 1.4) * 1.2, k = h.clos || 0; P('spine', 3, 0, 0); P('chest', 4 + b * .5, 0, 0); P('head', mix(6, 16, k), 0, 15 * k); P('uarmL', -28 + b, -44, 15); P('farmL', -41, 61, 0); P('handL', -18, 0, -8); P('uarmR', -22 - b, 42, -24); P('farmR', -63, -57, 0); P('handR', -14, 0, -3); LR(P, 'fing1', 0, 0, -8); P('thighL', -5, 5, 4); P('thighR', 3, -6, -4); LR(P, 'shin', 6, 0, 0); LR(P, 'foot', -4, 0, 0); },
  hanches(P, t, h) { const b = Math.sin(t * 1.4 + h.seed); P('uarmL', 14, 0, 40 + b); P('farmL', -74, 62, 0); P('uarmR', 4 + b, 0, -9); P('farmR', -18, 0, 0); P('hips', 0, 4, 4); P('spine', 0, 0, -4); P('thighL', -2, 6, 1); P('thighR', -10, -10, -7); P('shinR', 16, 0, 0); },
  epaule(P, t, h) { const r = h.recoil; P('chest', 3 - r * 7, -20, 0); P('uarmR', -62 + h.aimPitch * .8, 0, -20); P('farmR', -92 + r * 8, -10, 0); P('uarmL', -72 + h.aimPitch, 0, -8); P('farmL', -48, 0, 0); grip(P, 'R', .8); grip(P, 'L', .6); P('head', 4, 10, 4); },
  lancer(P, t) { const a = ss(0, .22, t) * (1 - ss(.24, .36, t)), k = ss(.22, .36, t) * (1 - ss(.5, .75, t)); P('chest', 4 - 12 * a + 14 * k, -34 * a + 30 * k, 0); P('spine', -6 * a + 8 * k, 0, 0); P('uarmR', -40 - 120 * a - 70 * k, 0, -26 * a); P('farmR', -40 - 60 * a + 26 * k, 0, 0); P('uarmL', -30 - 40 * a, 0, 14); P('farmL', -40, 0, 0); grip(P, 'R', a); },
  couche(P, t, h) { const q = h.aise || 0; P('hips', -88, 0, 0); P('spine', 4, 0, 0); P('chest', 4, 0, 0); P('head', 6, 0, 0); LR(P, 'thigh', 4, 0, 14); LR(P, 'shin', 84, 0, 0); LR(P, 'foot', -6, 0, 0); LR(P, 'uarm', -84 + q * 34, 0, 26 + q * 26); LR(P, 'farm', -10 - q * 74, 0, 0); grip(P, 'L'); grip(P, 'R'); },
  bronze(P, t, h) { const b = Math.sin(t * 1.3 + h.seed), g = h.seed % 2 > 1; P('hips', -58, 0, 0); P('spine', 5 + b * .6, 0, 0); P('chest', 4 + b, 0, 0); P('head', 14, 8 * Math.sin(t * .3 + h.seed), 0); P(g ? 'thighL' : 'thighR', -66, 0, g ? 5 : -5); P(g ? 'shinL' : 'shinR', 78, 0, 0); P(g ? 'thighR' : 'thighL', -26, 0, g ? -5 : 5); P(g ? 'shinR' : 'shinL', 5, 0, 0); LR(P, 'foot', 14, 0, 0); P('uarmL', 8, 0, 20); P('farmL', -34, 0, 0); P('uarmR', 6, 0, -18); P('farmR', -46, 30, 0); grip(P, 'L', .5); grip(P, 'R', .5); }, // allongé sur un transat
  squat(P, t, h) { const q = h.aise || 0; P('spine', 4 + q * 20, 0, 0); P('chest', 2 + q * 10, 0, 0); P('head', -2 - q * 20, 0, 0); LR(P, 'thigh', -4 - q * 88, 0, 9); LR(P, 'shin', 8 + q * 98, 0, 0); LR(P, 'foot', -4 - q * 12, 0, 0); LR(P, 'uarm', 30, 0, 44); LR(P, 'farm', -128, 0, 0); grip(P, 'L'); grip(P, 'R'); },
  curl(P, t, h) { const a = h.aise ?? cl(Math.sin(t * 2.1) * .7 + .5), b = h.aise ?? cl(-Math.sin(t * 2.1) * .7 + .5); P('uarmL', 2 - 10 * a, 0, 9); P('farmL', -14 - 116 * a, 0, 0); P('uarmR', 2 - 10 * b, 0, -9); P('farmR', -14 - 116 * b, 0, 0); P('chest', -3 * a, 0, 0); grip(P, 'L'); grip(P, 'R'); LR(P, 'thigh', -4, 0, 6); LR(P, 'shin', 8, 0, 0); LR(P, 'foot', -4, 0, 0); },
  pedale(P, t) { const a = t * 6, p = s => { const q = a + (s ? Math.PI : 0); return [-62 + 24 * Math.sin(q), 66 - 30 * Math.sin(q + .9)]; }, [l1, l2] = p(0), [r1, r2] = p(1); P('hips', 14, 0, Math.sin(a) * 2); P('spine', 12, 0, 0); P('chest', 8, 0, 0); P('head', -20, 0, 0); P('thighL', l1, 0, 4); P('shinL', l2, 0, 0); P('thighR', r1, 0, -4); P('shinR', r2, 0, 0); LR(P, 'uarm', -62, 0, 6); LR(P, 'farm', -22, 0, 0); grip(P, 'L'); grip(P, 'R'); },
  joue(P, t, h) { const a = Math.sin(t * 7 + h.seed) * 4, b = Math.sin(t * 5.1 + h.seed * 2) * 4; P('spine', 8, 0, 0); P('chest', 4, 0, 0); P('head', 12, 0, 0); P('uarmL', -30 + a, 0, 8); P('farmL', -62 - a * 2, 20, 0); P('uarmR', -32 + b, 0, -8); P('farmR', -58 - b * 2, -16, 0); LR(P, 'fing1', 0, 0, -20); P('thighL', -6, 4, 4); P('shinL', 10, 0, 0); P('thighR', 4, -6, -4); P('shinR', 6, 0, 0); },
  // Godomey : planche, cigarette et figures de breakdance
  skate(P, t, h) { const q = h.aise ?? .4, b = Math.sin(t * 1.9 + h.seed) * 4; P('hips', 6 + 10 * q, 0, 0); P('spine', 6 + 12 * q, 14, 0); P('chest', 2 + 6 * q, 22, b * .3); P('head', -10 - 14 * q, 44, 0); LR(P, 'thigh', -16 - 62 * q, 6, 15); LR(P, 'shin', 26 + 74 * q, 0, 0); LR(P, 'foot', -10 - 14 * q, 0, -9); P('uarmL', -18 - b, 0, 38 + 26 * q + b); P('farmL', -26 - 10 * q, 0, 0); P('uarmR', -12 + b, 0, -34 - 30 * q + b); P('farmR', -34, 0, 0); LR(P, 'fing1', 0, 0, -16); },
  fume(P, t) { const c = t % 6.4, k = ss(0, .7, c) * (1 - ss(1.7, 2.5, c)); P('uarmR', mix(-14, -46, k), 0, mix(-10, -10, k)); P('farmR', mix(-46, -132, k), mix(0, -40, k), 0); P('handR', mix(-8, 8, k), 0, 0); P('fing1R', 0, 0, 16); P('fing2R', 0, 0, 26); P('thumbR', 18, 24, 0); P('head', mix(-2, 5, k) - 12 * ss(1.9, 2.4, c) * (1 - ss(3, 3.8, c)), -5 * k, 0); },
  adosse(P, t, h) { const b = Math.sin(t * 1.3 + h.seed); P('hips', -5, 0, 0); P('spine', -3 + b, 0, 0); P('chest', 4, 0, 0); P('uarmL', 10, 0, 10); P('farmL', -52, 30, 0); P('thighL', -8, 5, 3); P('shinL', 4, 0, 0); P('thighR', -46, -4, -4); P('shinR', 88, 0, 0); P('footR', 20, 0, 0); },
  appelle(P, t, h) { const a = Math.sin(t * 7 + h.seed); P('uarmR', -118, 0, -30); P('farmR', -58 + 10 * a, 0, 16 * a); P('handR', 0, 0, 18 * a); P('uarmL', 14, 0, 40); P('farmL', -74, 62, 0); P('hips', 0, 4, 4); P('spine', 0, 0, -5); P('head', 2, 0, 5); P('thighR', -10, -8, -6); P('shinR', 16, 0, 0); },
  tape(P, t, h) { const a = Math.abs(Math.sin(t * 5.2 + h.seed)), b = Math.sin(t * 5.2 + h.seed); P('spine', 5, 0, 0); P('chest', 3, 5 * b, 0); P('uarmL', -26, 0, 6 + 10 * a); P('farmL', -92, 46 - 24 * a, 0); P('uarmR', -26, 0, -6 - 10 * a); P('farmR', -92, -46 + 24 * a, 0); P('head', 5 * a, 6 * b, 0); LR(P, 'thigh', -8 - 7 * a, 0, 5); LR(P, 'shin', 16 + 13 * a, 0, 0); LR(P, 'foot', -8 - 6 * a, 0, 0); },
  toprock(P, t) { const a = Math.sin(t * 5.2), b = Math.cos(t * 5.2), l = Math.max(0, a), r = Math.max(0, -a); P('hips', 10, 26 * a, 5 * a); P('spine', 10, -14 * a, 0); P('chest', 6, -24 * a, 0); P('head', -8, 14 * a, 0); P('thighL', -10 - 52 * l + 10 * r, 14 * l, 4 - 20 * l); P('shinL', 24 + 26 * l, 0, 0); P('footL', -14 + 10 * l, 0, 0); P('thighR', -10 - 52 * r + 10 * l, -14 * r, -4 + 20 * r); P('shinR', 24 + 26 * r, 0, 0); P('footR', -14 + 10 * r, 0, 0); P('uarmL', -46 + 26 * a, 0, 52 - 60 * r); P('farmL', -62 - 30 * r, 40 * r, 0); P('uarmR', -46 - 26 * a, 0, -52 + 60 * l); P('farmR', -62 - 30 * l, -40 * l, 0); P('handL', 10 * b, 0, 0); },
  sixpas(P, t) { const a = t * 7.8, s = Math.sin(a), c = Math.cos(a); P('hips', -46, 0, 10 * s); P('spine', 14, 10 * s, 0); P('chest', 8, 0, 0); P('head', 26, 0, 0); P('thighL', -58 - 34 * s, 0, 12 + 12 * c); P('shinL', 46 + 42 * s, 0, 0); P('thighR', -58 + 34 * s, 0, -12 + 12 * c); P('shinR', 46 - 42 * s, 0, 0); LR(P, 'foot', 6, 0, 0); P('uarmL', 58 + 14 * c, 0, 26); P('farmL', -6, 0, 0); P('handL', -60, 0, 0); P('uarmR', 58 - 14 * c, 0, -26); P('farmR', -6, 0, 0); P('handR', -60, 0, 0); },
  coupole(P, t) { const a = Math.sin(t * 7.8) * 10; P('hips', -112, 0, 12 + a * .6); P('spine', 18, 0, 0); P('chest', 14, 0, 0); P('head', 34, 0, 0); P('thighL', -58 + a, 0, 42); P('shinL', 8, 0, 0); P('thighR', -58 - a, 0, -42); P('shinR', 8, 0, 0); LR(P, 'foot', 30, 0, 0); LR(P, 'uarm', -34, 0, 30); LR(P, 'farm', -96, 0, 0); grip(P, 'L'); grip(P, 'R'); },
  gel(P, t) { const b = Math.sin(t * 9) * 1.2; P('hips', 158 + b, 0, 14); P('spine', -6, 0, 8); P('chest', -4, 10, 6); P('head', -26, 0, 0); P('uarmR', -160, 0, -14); P('farmR', -10, 0, 0); P('handR', -62, 0, 0); P('uarmL', -138, 0, 34); P('farmL', -34, 0, 0); P('handL', -50, 0, 0); P('thighL', -62, 0, 20); P('shinL', 104, 0, 0); P('thighR', 26, 0, -26); P('shinR', 48, 0, 0); LR(P, 'foot', 26, 0, 0); },
  toupie(P, t) { const a = Math.sin(t * 5) * 8; P('hips', 180, 0, 0); P('spine', 0, 0, 0); P('chest', 2, 0, 0); P('head', 4, 0, 0); P('thighL', -10 + a, 0, 46); P('shinL', 16, 0, 0); P('thighR', -10 - a, 0, -46); P('shinR', 16, 0, 0); LR(P, 'foot', 34, 0, 0); LR(P, 'uarm', -120, 0, 46); LR(P, 'farm', -66, 0, 0); LR(P, 'hand', -40, 0, 0); },
  // statues et personnages assis de Savalou
  cavalier(P) { P('hips', 4, 0, 0); P('chest', -6, 0, 0); P('head', -8, 0, 0); LR(P, 'thigh', -52, 0, 34); LR(P, 'shin', 62, 0, 0); LR(P, 'uarm', -150, 0, 30); LR(P, 'farm', -22, 0, 0); grip(P, 'L'); grip(P, 'R'); },
  herbe(P) { P('hips', -14, 0, 0); P('spine', 18, 0, 0); P('chest', 14, 0, 0); P('head', 4, 0, 0); LR(P, 'thigh', -122, 0, 14); LR(P, 'shin', 92, 0, 0); LR(P, 'foot', 14, 0, 0); LR(P, 'uarm', -56, 0, 6); LR(P, 'farm', -40, 0, 0); },
  genoux(P) { P('spine', 16, 0, 0); P('chest', 10, 0, 0); P('head', 14, 0, 0); LR(P, 'thigh', -42, 0, 8); LR(P, 'shin', 126, 0, 0); LR(P, 'foot', 30, 0, 0); LR(P, 'uarm', -40, 0, 4); LR(P, 'farm', -70, 0, 0); },
  hache(P) { P('chest', -4, -8, 0); P('head', -6, 0, 0); P('uarmR', -168, 0, -16); P('farmR', -14, 0, 0); grip(P, 'R'); P('uarmL', -10, 0, 16); P('farmL', -64, 0, 0); grip(P, 'L'); P('thighL', -14, 6, 5); P('shinL', 12, 0, 0); P('thighR', 8, -8, -5); P('shinR', 8, 0, 0); },
  pousse(P) { P('spine', 8, 0, 0); P('head', -14, 0, 0); LR(P, 'uarm', -146, 0, 10); LR(P, 'farm', -16, 0, 0); P('thighL', -52, 0, 6); P('shinL', 46, 0, 0); P('thighR', 20, 0, -6); P('shinR', 8, 0, 0); P('footR', 24, 0, 0); },
  leve(P) { P('chest', -6, 0, 0); P('head', -6, 0, 0); LR(P, 'uarm', -148, 0, 34); LR(P, 'farm', -34, 0, 0); grip(P, 'L'); grip(P, 'R'); },
  assis(P) { P('hips', -6, 0, 0); P('spine', 8, 0, 0); LR(P, 'thigh', -84, 0, 10); LR(P, 'shin', 86, 0, 0); LR(P, 'uarm', -30, 0, 8); LR(P, 'farm', -50, 0, 0); },
};
const BASEONLY = { skate: 1, toprock: 1, sixpas: 1, coupole: 1, gel: 1, toupie: 1, cavalier: 1, herbe: 1, genoux: 1, hache: 1, pousse: 1, leve: 1, volant: 1, passager: 1, moto: 1, pagaie: 1, nage: 1, palme: 1, flotte: 1, libre: 1, voile: 1, chute: 1, saut: 1, assis: 1, danse: 1, couche: 1, bronze: 1, pedale: 1 }; // remplacent la marche
const E3 = new T.Euler(), Q = new T.Quaternion(), Q2 = new T.Quaternion(), V = new T.Vector3(), V2 = new T.Vector3();

/** Un passant caché ne fait plus calculer ses soixante os à chaque image. */
const cache = function (f) { if (this.visible || f) T.Group.prototype.updateMatrixWorld.call(this, f); };
export class Human {
  constructor(look, { lod = 1, size = 512, mat } = {}) {
    this.root = new T.Group(); this.root.updateMatrixWorld = cache; this.seed = Math.random() * 20; const al = (a, b) => a + (b - a) * Math.random(); this.gait = { pas: al(.92, 1.10), bras: al(.65, 1.35), bassin: al(.7, 1.5), tor: al(.75, 1.25), dos: al(-2.5, 4), pied: al(0, 7), coude: al(-12, 8) }; this.scale = 1; this.n = H.bones.length;
    this.pose = new Float32Array(this.n * 3); this.tmp = new Float32Array(this.n * 3); this.tw = new Float32Array(this.n);
    this.layers = {}; this.phase = Math.random(); this.speed = 0; this.t = this.seed; this.recoil = 0; this.aimPitch = 0; this.steer = 0; this.oar = 0; this.lean = 0; this.turn = 0; this.hipY = null;
    this.emo = new Float32Array(H.emotions.length); this.mood = 'neutre'; this.moodK = 1; this.flash = null; this.blinkT = 2; this.talk = 0; this.look = null; this.lookYaw = 0; this.lookPitch = 0; this.sac = [0, 0, 0];
    this.setLook(look, lod, size, mat);
  }
  /** Change le niveau de détail sans toucher au squelette ni aux couleurs. */
  setLod(k) { if (k === this.lod) return; this.lod = k; this.mesh.geometry = geometry(this.L, k); this.porteOmbre(k < 2 || this.lod0 === 2); }
  /** De près, l'ombre est dessinée par un double léger, invisible à l'image. */
  porteOmbre(v) { const d = this.double; if (d) d.castShadow = d.visible = v && !this.lod; this.mesh.castShadow = v && !(d && !this.lod); }
  setLook(L, lod, size, mat) {
    if (L.sex === 'M' && L.hair === 'lisse') L = { ...L, hair: 'court' };   // coiffure taillée pour les têtes de femmes seulement
    if (enAttente(L)) { const v = L; L = proche(v); attente.push(() => { if (this.L === L && this.root.parent) { this.setLook(v, this.lod0, size, mat); } }); }
    this.L = L; this.lod = this.lod0 = lod; this.ample = { robe_soir: 5, robe_ete: 8, robe_boheme: 6, robe_droite: 1, robe_noire: 2 }[L.outfit] || (overOf(L) === 'manteau' ? 6 : overOf(L) ? 3 : 0); if (FILLE(L.body) && L.body !== 'F5') this.ample += L.body === 'F4' ? 5 : 3; if (L.body === 'M3') this.ample += 2; if (L.body === 'M4') this.ample += 9; if (this.mesh) { this.mesh.removeFromParent(); if (!this.sharedMat) { const m = this.mat; jette(() => { m.map.dispose(); m.dispose(); }); } }
    this.rig = rig(L.body, L.vis); this.b = this.rig.bones; this.mat = mat || material(L, size); this.sharedMat = !!mat;
    const m = new T.SkinnedMesh(geometry(L, lod), this.mat); m.add(this.rig.arr[0]); m.bind(new T.Skeleton(this.rig.arr, this.rig.inv), new T.Matrix4()); m.castShadow = true; m.frustumCulled = true; m.boundingSphere = new T.Sphere(new T.Vector3(0, .9, 0), 1.9); m.receiveShadow = !lod;
    this.mesh = m; this.root.add(m); this.double = null; if (!lod) { const o = this.double = new T.SkinnedMesh(geometry(L, 2), this.mat); o.bind(m.skeleton, new T.Matrix4()); o.boundingSphere = m.boundingSphere; let n; o.onBeforeRender = (r, s, c, g) => { n = g.drawRange.count; g.drawRange.count = 0; }; o.onAfterRender = (r, s, c, g) => { g.drawRange.count = n; }; m.add(o); this.porteOmbre(true); } const J = H.bodies[L.body].joints, id = n => J[H.bones.indexOf(n)], d = (a, b) => Math.hypot(...id(a).map((v, i) => v - id(b)[i]));
    this.Lt = d('thighL', 'shinL'); this.Ls = d('shinL', 'footL'); this.ah = id('footL')[1]; this.hip0 = id('hips')[1] - id('thighL')[1]; this.rootBone = this.rig.arr[0]; this.hipZ = id('hips')[2];
    this.idx = Object.fromEntries(H.bones.map((b, i) => [b, i])); this.root.scale.setScalar(this.scale);
  }
  play(name, on = true, rate = 9) { const l = this.layers[name] ||= { w: 0, t: 0 }; if (on && !l.on) l.t = 0; l.on = on; l.rate = rate; return l; }
  once(name, dur) { const l = this.play(name, true, 22); l.t = 0; l.dur = dur; }
  emote(m, dur = 0, k = 1) { if (dur) this.flash = { m, t: dur, k }; else { this.mood = m; this.moodK = k; } }
  update(dt, speed = 0) {
    this.t += dt; const P = this.pose, n = this.n, I = this.idx; P.fill(0);
    this.speed += (speed - this.speed) * (1 - Math.exp(-dt * 9)); const v = this.speed, mv = ss(.05, .9, v), rn = ss(2.2, 4.6, v);
    const amp = mix(mix(.55, 1.08, cl(v / 1.7)), mix(.86, 1.12, cl((v - 3) / 4)), rn), stride = mix(mix(.95, 1.62, cl(v / 1.8)), mix(2.4, 4.1, cl((v - 3) / 4.5)), rn); const gt = this.gait; this.phase = (this.phase + dt * v / (stride * mix(gt.pas, 1, rn))) % 1;
    const set = (b, x, y, z) => { const i = I[b] * 3; P[i] = x; P[i + 1] = y; P[i + 2] = z; }, add = (b, x, y, z, k) => { const i = I[b] * 3; P[i] = mix(P[i], x, k); P[i + 1] = mix(P[i + 1], y, k); P[i + 2] = mix(P[i + 2], z, k); };
    POSES.repos(set, this.t, this);
    if (mv > .001) {
      const g = (c, p) => mix(cyc(G.walk[c], p), cyc(G.run[c], p), rn), p = this.phase, TAU = Math.PI * 2, fem = this.L.sex === 'F' ? 1.5 : 1;
      for (const [s, q, sg] of [['L', p, 1], ['R', p + .5, -1]]) {
        add('thigh' + s, -g('hip', q) * amp - rn * 4, sg * 4, sg * mix(.5, 0, rn), mv); add('shin' + s, g('knee', q) * mix(1, amp, rn), 0, 0, mv); add('foot' + s, -g('ank', q), sg * (2 + gt.pied * (1 - rn)), 0, mv); add('toe' + s, -g('toe', q), 0, 0, mv);
        const o = Math.sin(TAU * (q + .27)); // bras opposé à la jambe, léger retard du coude
        add('uarm' + s, mix(6 + o * 19 * amp * gt.bras, 14 + o * 40, rn), 0, sg * mix(8, 13, rn), mv); add('farm' + s, mix(-17 + gt.coude * .5 + Math.sin(TAU * (q + .21)) * 9 * gt.bras, -88 + Math.sin(TAU * (q + .2)) * 16, rn), 0, 0, mv); add('hand' + s, 0, 0, 0, mv); add('clav' + s, 0, sg * o * -4, 0, mv);
        add('fing1' + s, 0, 0, -sg * mix(20, 62, rn), mv); add('fing2' + s, 0, 0, -sg * mix(28, 78, rn), mv);
      }
      const c = Math.cos(TAU * p), s1 = Math.sin(TAU * p), s2 = Math.sin(TAU * 2 * p);
      add('hips', mix(2, 8, rn) + this.lean * 9, -c * 6 * amp * gt.tor, (s1 * 3.4 * fem * gt.bassin * (1 - rn * .5)) + this.turn * 8, mv); add('spine', mix(2 + gt.dos, 7, rn) + s2 * 1, c * 6 * amp * gt.tor, -s1 * 3 * fem, mv); add('chest', mix(1, 4, rn), c * 7 * amp, -s1 * 1.2 - this.turn * 3, mv); add('head', mix(-3 - gt.dos * .7, -12, rn) - s2 * 1.2, -c * 6 * amp, -this.turn * 4, mv);
    }
    if (this.ample) { P[I.uarmL * 3 + 2] += this.ample * (1 - rn * .6); P[I.uarmR * 3 + 2] -= this.ample * (1 - rn * .6); }
    const uJ = this.mat.userData.uJ; if (uJ) uJ.value.set(this.phase, Math.min(1.3, v * .55), 0, this.t);
    let legs = 1;
    for (const k in this.layers) {
      const l = this.layers[k]; if (l.dur && l.t > l.dur) { l.on = false; l.dur = 0; } l.t += dt; l.w += ((l.on ? 1 : 0) - l.w) * (1 - Math.exp(-dt * (l.rate || 9))); if (l.w < .004) { if (!l.on) delete this.layers[k]; continue; }
      const full = BASEONLY[k]; if (full) { legs *= 1 - l.w; if (l.w > .001) for (let i = 0; i < n * 3; i++) P[i] *= 1 - l.w * .999; }
      const lg = 1 - mv; POSES[k]((b, x, y, z) => { let w = l.w; if (!full && /^(thigh|shin|foot|toe)/.test(b)) w *= lg; if (full) { const i = I[b] * 3; P[i] += x * l.w; P[i + 1] += y * l.w; P[i + 2] += z * l.w; } else add(b, x, y, z, w); }, l.t, this);
    }
    this.recoil *= Math.exp(-dt * 13);
    // regard : la tête et les yeux suivent un point
    let ty = 0, tp = 0; if (this.look) { V.copy(this.look); this.root.worldToLocal(V); V.y -= 1.62; ty = Math.atan2(V.x, V.z) / D; tp = -Math.atan2(V.y, Math.hypot(V.x, V.z)) / D; if (Math.abs(ty) > 105) ty = tp = 0; }
    const kk = 1 - Math.exp(-dt * 6); this.lookYaw += (cl(ty, -68, 68) - this.lookYaw) * kk; this.lookPitch += (cl(tp, -30, 30) - this.lookPitch) * kk;
    P[I.neck * 3 + 1] += this.lookYaw * .3; P[I.head * 3 + 1] += this.lookYaw * .5; P[I.head * 3] += this.lookPitch * .6;
    if ((this.sac[2] -= dt) < 0) this.sac = [(Math.random() - .5) * 9, (Math.random() - .5) * 5, .4 + Math.random() * 1.8];
    for (const e of ['eyeL', 'eyeR']) { P[I[e] * 3] = this.sac[1] + this.lookPitch * .4; P[I[e] * 3 + 1] = this.sac[0] + cl(ty - this.lookYaw * .8, -24, 24) * .8; }
    // bassin posé sur l'appui le plus bas : le poids du corps se lit dans la hanche
    let low = 1e9; for (const s of 'LR') { const a = -P[I['thigh' + s] * 3] * D, k = P[I['shin' + s] * 3] * D, f = -P[I['foot' + s] * 3] * D; const b = a - k, c = b + f, ky = -this.Lt * Math.cos(a) * Math.cos(P[I['thigh' + s] * 3 + 2] * D) - this.Ls * Math.cos(b); low = Math.min(low, ky - this.ah * Math.cos(c) + Math.sin(c) * -.05, ky - this.ah * Math.cos(c) + Math.sin(c) * .13); }
    let hy = -low + this.hip0; if (rn > 0 && legs > .5) hy += rn * mv * Math.max(0, Math.sin(Math.PI * 4 * (this.phase + .06))) * .055;
    const f = this.layers.chute; if (f) hy = mix(hy, .14, ss(.05, .5, f.t) * f.w); if (this.sitY != null) hy = mix(this.sitY, hy, legs);
    this.hipY = this.hipY == null ? hy : this.hipY + (hy - this.hipY) * (1 - Math.exp(-dt * 24)); const hb = this.rootBone; hb.position.set(Math.sin(this.phase * Math.PI * 2 + .4) * .018 * mv * (1 - rn) * legs, this.hipY, this.hipZ);
    const A = this.rig.arr; for (let i = 0; i < n; i++) A[i].quaternion.setFromEuler(E3.set(P[i * 3] * D, P[i * 3 + 1] * D, P[i * 3 + 2] * D, 'XYZ'));
    this.face(dt);
  }
  face(dt) {
    if (this.flash && (this.flash.t -= dt) < 0) this.flash = null; const m = this.flash?.m || this.mood, k = this.flash?.k ?? this.moodK, E = H.emotions, e = this.emo;
    this.blinkT -= dt; if (this.blinkT < -.16) this.blinkT = 1.2 + Math.random() * 4.2; const bl = this.blinkT < 0 ? Math.sin(Math.PI * cl(-this.blinkT / .16)) : 0; const dead = this.layers.chute?.t > .8 && this.dead;
    const sp = this.talk > 0 ? 1 : 0; this.talk -= dt; const a = sp * Math.max(0, Math.sin(this.t * 13 + Math.sin(this.t * 5) * 2)), o = sp * Math.max(0, Math.sin(this.t * 8.3 + 1));
    for (let i = 0; i < E.length; i++) { const n = E[i]; if (n === 'blink') { e[i] = dead ? 1 : Math.max(this.clos || 0, bl * (m === 'surprise' || m === 'peur' ? 1.25 : 1)); continue; } let g = 0; if (m === 'neutre' && n === 'joie') g = .09 + .07 * Math.sin(this.seed * 7) + .05 * Math.sin(this.t * .23 + this.seed); if (n === m) g = k * (.92 + .08 * Math.sin(this.t * 1.9)) * (sp ? .7 : 1); if (n === 'parleA') g = a; if (n === 'parleO') g = this.clos ? this.clos * (.38 + .14 * Math.sin(this.t * 3.1)) : o * .7; e[i] += (g - e[i]) * (1 - Math.exp(-dt * (n[0] === 'p' && n[1] === 'a' ? 22 : 9))); }
    const inf = this.mesh.morphTargetInfluences; for (let i = 0; i < E.length; i++) inf[i] = e[i];
  }
  hand(s, v) { return this.b['hand' + s].getWorldPosition(v || new T.Vector3()); }
}
const pick = a => a[Math.random() * a.length | 0], poils = L => { if (L.sex === 'M' && !L.barbe) { const r = Math.random(); L.barbe = r < .24 ? 'pleine' : r < .56 ? 'courte' : ''; if (L.hair === 'ras' && Math.random() < .16) L.hair = 'vanilles'; } return L; };
/** Un passant, un agent ou un bandit au hasard. */
export const randomLook = kind => poils(unLook(kind));
function unLook(kind) {
  const sex = kind ? 'M' : Math.random() < .5 ? 'M' : 'F', tir = Math.random(), body = sex + (tir < .62 ? sex === 'F' && tir < .16 ? 5 : 1 : 2), skin = SKINS[Math.random() < .93 ? Math.random() * 5 | 0 : 6];
  if (kind === 'police') return { sex, body: 'M1', skin, face: Math.random() * 8 | 0, outfit: 'chemise', top: 52, bottom: 52, shoes: 'cuir', shoeColor: '#15120f', hair: 'ras', hat: 'beret', hatColor: '#0e1626' };
  if (kind === 'zem') return { sex, body, skin, face: Math.random() * 8 | 0, outfit: 'tee', top: '#f0b90f', bottom: pick(['#33415c', '#4a4238', '#20242c']), shoes: 'baskets', shoeColor: '#2c2c30', hair: 'ras', hat: Math.random() < .5 ? 'casquette' : null, hatColor: '#26272b' };
  if (kind === 'gang') return { sex, body: 'M1', skin, face: Math.random() * 8 | 0, outfit: pick(['tee', 'veste']), top: pick(['#7a1414', '#1b1b1f']), bottom: '#20222a', shoes: 'baskets', shoeColor: '#b11d1d', hair: 'ras', hat: pick(['casquette', 'casquette', 'durag', 'durag', null]), hatColor: pick(['#8a1010', '#141416']), hatLogo: '#8a1010' };
  if (kind === 'chic') return civil('M', body, skin, true);
  return civil(sex, body, skin, Math.random() < .55);
}
const UNI = ['#e9e4d8', '#c9402e', '#2f6fa8', '#d9a02b', '#3d7a4b', '#7d3f73', '#26292f', '#f2f0ea', '#8fa9c4', '#a8b59a', '#c98f86'], SOIR = ['#7a1020', '#0f2a4d', '#0e4a3a', '#141418', '#5a1f4f', '#b5893a', '#8e2f4f'], CHIC = ['#1f2430', '#33415c', '#4a4038', '#5b5f66', '#23262b', '#6b5138'], TRENCH = ['#b89b72', '#26292f', '#6a5a48', '#3b4658', '#7c2430'], DOU = ['#1f3a5f', '#b3261e', '#23262b', '#2f5d46', '#d08a1e', '#5d6470'], JEAN = ['#4b6a94', '#2b3a55', '#6f6554', '#25272d', '#8a7a5f'];
/** Passants : moitié tenues de ville européennes (robes, blazers, gilets, costumes), moitié pagnes et tenues locales. */
function civil(sex, body, skin, ville) {
  const w = Math.random() * WAX.length | 0, face = Math.random() * 8 | 0, wax = Math.random() < .75, plain = pick(UNI), den = pick(JEAN), base = { sex, body, skin, face };
  if (sex === 'F') {
    const hair = pick(['tresses', 'tresses', 'afro', 'ras', 'lisse']), fin = o => ({ ...base, hair, hat: null, shoes: 'sandales', shoeColor: pick(['#1c1a1c', '#8a5a34', '#d8c9ae', '#7a1a24']), ...o });
    const robe = pick(['robe_ete', 'robe_ete', 'robe_droite', 'robe_boheme', 'robe_soir']);
    if (ville) {
      const r = Math.random(); if (r < .55) { const c = robe === 'robe_soir' ? pick(SOIR) : pick([...UNI, ...SOIR]); return fin({ outfit: robe, top: c, bottom: c, over: robe === 'robe_droite' && Math.random() < .5 ? 'blazer' : null, overColor: pick(CHIC) }); }
      return fin({ outfit: 'tee', top: pick(['#f2f0ea', '#e9e4d8', '#26292f', '#8fa9c4', '#c98f86']), bottom: den, over: pick(['blazer', 'gilet', 'manteau', 'doudoune', 'blazer', null]), overColor: pick(Math.random() < .5 ? CHIC : TRENCH), shoes: pick(['baskets', 'cuir', 'baskets']) });
    }
    if (Math.random() < .5) return fin({ outfit: robe === 'robe_soir' ? 'robe_boheme' : robe, top: w, bottom: w, hat: Math.random() < .5 ? 'foulard' : null, hatColor: w });
    const o = pick(['tailleur', 'tailleur', 'tee', 'short']); return fin({ outfit: o, top: wax ? w : plain, bottom: wax && o === 'tailleur' ? w : den, accent: '#efe8d8', hat: Math.random() < .4 ? 'foulard' : null, hatColor: wax ? w : pick(['#8f1f2a', '#1f4f7a']), shoes: o === 'tailleur' ? 'sandales' : 'baskets' });
  }
  const hair = Math.random() < .15 ? 'afro' : 'ras', fin = o => ({ ...base, hair, hat: Math.random() < .16 ? 'casquette' : null, hatColor: pick(['#222', '#9b2020', '#e8e4da']), shoes: Math.random() < .6 ? 'baskets' : 'cuir', shoeColor: pick(['#2a4d8f', '#b9b3a6', '#23232a', '#8c2f22', '#5a3823']), accent: '#efe8d8', ...o });
  if (ville) {
    const r = Math.random(), c = pick(CHIC); if (r < .28) return fin({ outfit: 'costume', top: c, bottom: c, accent: pick(['#e8ecf2', '#cfd9e6', '#f2efe8']), hat: null, shoes: 'cuir', shoeColor: pick(['#1a1512', '#4a2c1a']), over: Math.random() < .2 ? 'manteau' : null, overColor: pick(TRENCH) });
    if (r < .52) return fin({ outfit: 'chemise', top: pick(['#f2f0ea', '#8fa9c4', '#e6d9c8', '#c9d4df']), bottom: pick(['#33363d', '#5a4c3c', '#25304a']), over: 'gilet', overColor: c, hat: null, shoes: 'cuir', shoeColor: '#3a2417' });
    if (r < .72) return fin({ outfit: pick(['pull', 'tee', 'raye']), top: plain, bottom: den, over: 'doudoune', overColor: pick(DOU) });
    if (r < .86) return fin({ outfit: pick(['tee', 'chemise', 'pull']), top: pick(['#f2f0ea', '#26292f', '#8fa9c4']), bottom: den, over: 'blazer', overColor: c, hat: null });
    return fin({ outfit: pick(['pull', 'veste', 'raye']), top: plain, bottom: den });
  }
  const o = pick(['tee', 'chemise', 'raye', 'chemise', 'salopette', 'pull']); return fin({ outfit: o, top: wax && o !== 'salopette' ? w : plain, bottom: wax && o === 'chemise' && Math.random() < .5 ? w : den });
}

/** Silhouette figée dans une pose (conducteurs, passagers) : géométrie simple à répéter en grand nombre. */
/** Version très légère d'une silhouette figée : sommets regroupés par petits cubes, même tampon, autre liste de triangles. */
export function reduit(g, pas = .055) {
  const p = g.attributes.position.array, u = g.attributes.uv, x = g.index.array, n = p.length / 3, M = new Map(), rep = new Uint32Array(n), D = []; for (let i = 0; i < n; i++) { const k = [0, 1, 2].map(j => Math.floor(p[i * 3 + j] / pas)), c = k.join() + '|' + Math.floor(u.getX(i) * 12) + ',' + Math.floor(u.getY(i) * 12), d = k.reduce((s, q, j) => s + (p[i * 3 + j] - (q + .5) * pas) ** 2, 0); let e = M.get(c); if (e === undefined) { M.set(c, e = D.length); D.push([d, i]); } else if (d < D[e][0]) D[e] = [d, i]; rep[i] = e; }
  const o = [], vu = new Set(); for (let i = 0; i < x.length; i += 3) { const a = D[rep[x[i]]][1], b = D[rep[x[i + 1]]][1], c = D[rep[x[i + 2]]][1]; if (a === b || b === c || a === c) continue; const k = [a, b, c].sort((q, r) => q - r).join(); if (vu.has(k)) continue; vu.add(k); o.push(a, b, c); } return new T.BufferAttribute(n > 65535 ? new Uint32Array(o) : new Uint16Array(o), 1);
}
export function baked(look, pose, opt = {}) {
  const h = opt.h || new Human(look, { lod: opt.lod ?? 2, size: opt.size || 256 }); if (opt.h) h.setLod(opt.lod); h.sitY = opt.debout ? null : 0; h.play(pose, true, 99); for (const q of opt.plus || []) h.play(q, true, 99); if (opt.steer) h.steer = opt.steer; for (let i = 0; i < 30; i++) { h.seed = 0; h.update(.05, 0); } h.root.updateMatrixWorld(true); h.mesh.skeleton.update();
  const g0 = h.mesh.geometry, g = new T.BufferGeometry(), p = g0.attributes.position, P = new Float32Array(p.count * 3), v = new T.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); h.mesh.applyBoneTransform(i, v); v.toArray(P, i * 3); }
  g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('uv', g0.attributes.uv); g.setAttribute('rough', g0.attributes.rough); g.setIndex(g0.index); g.computeVertexNormals(); return { geo: g, mat: h.mat, h };
}
