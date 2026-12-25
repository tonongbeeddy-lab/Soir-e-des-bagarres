// Tokpa-tokpa : les fourgons de Cotonou. L'apprenti, accroché derrière, appelle les clients ; on monte et on choisit où aller.
import { floorY } from './monde.js';
import { APPRENTIS } from './ia.js';
import { APPRENTI } from './histoire.js';
import * as Intro from './intro.js';
import * as Voyage from './voyage.js';
import * as Ganhi from './ganhi.js';
import * as Marina from './marina.js';
import { UNIV } from './calavi.js';
const { sin, cos, hypot, atan2, max, min, random, PI } = Math, pick = l => l[random() * l.length | 0], PRIX = 200, T = Object.fromEntries(APPRENTI.map(l => [l[3], l[2]]));
let X, G, p, crieur = null, t0 = 0, muet = 0, parle = null, trajet = 0;
export const installe = c => { X = c; G = c.G; p = G.p; };
const GA = Ganhi.VILLE, MA = Marina.VILLE;
/** nom, ce qu'on y trouve, ville, x, z (repère de la ville) */
const OU = [['Ganhi', 'Le marché, la cathédrale, les bureaux', GA, -62, 262], ['Tokpa', 'Le grand marché Dantokpa et sa gare', GA, -62, -352], ['Akpakpa', 'De l’autre côté du pont', GA, 392, -112], ['Saint-Michel', 'Le grand carrefour', GA, -158, -178], ['Marina', 'L’esplanade des Amazones, le Sofitel', MA, 5, 25], ['Calavi', 'L’université d’Abomey-Calavi', null, UNIV[0], UNIV[1]], ['Glo', 'Glo-Djigbé, bientôt', 0]];
const libre = () => !p.veh && !p.inside && !p.act && !p.espace && !p.para && !p.train && !p.under && !trajet && !Voyage.E.route, tk = v => v.k === 'tokpa' && !v.epave && v.hp > 0 && (v.gare || v.ai && v.driver >= 0 && !v.ai.cop);
const proche = r => { let b = null, m = r; for (const v of G.garage.list) if (tk(v)) { const a = v.x - sin(v.yaw) * 1.5, c = v.z - cos(v.yaw) * 1.5, d = min(hypot(v.x - p.x, v.z - p.z), hypot(a - p.x, c - p.z)); if (d < m && Math.abs(v.y - p.y) < 2) { m = d; b = v; } } return b; };
export function action() {
  if (!libre()) return null; const v = proche(4.6); if (!v || Math.abs(v.v) > 2) return null; return ['Monter dans le tokpa-tokpa', () => {
    if (p.alert) return X.toast('L’apprenti : « Pas avec la police derrière toi, grand ! »', 3); if (G.mis && !Voyage.E.on) return X.toast('Termine d’abord ta mission, puis reviens.', 3); if (v.ai) v.ai.arret = 30; dit(v, 't04', 1);
    X.open(X.tete('Tokpa-tokpa', '« Hé, tu vas où ? » ' + X.fmt(PRIX)) + '<div class="liste">' + OU.map(([n, t, c], i) => `<div class="art"><h3>${n}</h3><p>${t}</p>${c === 0 ? '<button disabled>Bientôt</button>' : `<button data-t="${i}">J’y vais</button>`}</div>`).join('') + '</div>');
    X.panel.onclick = e => { const b = e.target.closest('[data-t]'); if (!b) return; X.close(); part(v, OU[+b.dataset.t]); };
  }];
}
function part(v, [nom, , c, x, z]) {
  if (v.ai) v.ai.arret = 0; const ici = Voyage.E.on, cap = 0, ou = c === GA ? [...Ganhi.trottoir(x, z), cap] : [x, z, cap];
  if (c !== ici) return Voyage.voyage(c, 0, { ou, prix: PRIX, mot: 'Tokpa-tokpa', film: false }); const prix = min(PRIX, max(0, X.save.argent)); if (prix) X.money(-prix);
  const la = () => { Object.assign(p, { x: ou[0], z: ou[1] + (c?.Z0 || 0), yaw: cap, vx: 0, vz: 0, speed: 0 }); p.y = floorY(p.x, p.z); p.h.root.visible = true; X.C.yaw = p.yaw; X.C.init = 0; X.toast('« ' + nom + ' ! Descends, chef ! »', 3); };
  if (!c) return X.fade(la); trajet = 1; const w = G.garage.add('tokpa', p.x, p.z, v.yaw); w.rgb = v.rgb; w.keep = 1; w.film = 1; G.traffic.equipe(w); w.app = v.app || [0, 3]; w.driver = G.garage.R.car[0];
  const pose = (x, z) => { G.traffic.enVoie(w, x, z); p.h.root.visible = false; suit(); }, suit = () => { const a = w.local([0, 0, -9]); p.x = a.x; p.z = a.z; p.y = w.y; p.vx = p.vz = 0; }, vue = (o, q) => (k, t) => { const l = o.map((e, i) => e + (q[i] - e) * k), a = w.local(l), b = w.local([0, 1.3, -1.2]); return [a.x, a.y, a.z, b.x, b.y, b.z, 52]; };
  X.fade(() => Intro.joue([{ d: 4.4, texte: 'En route pour ' + nom, va: () => { pose(p.x, p.z); dit(w, 't09', 1); }, vie: suit, cam: vue([2.6, 2.3, -9.5], [3.4, 1.7, -7]) }, { d: 4.2, texte: nom, va: () => { pose(ou[0], ou[1] + c.Z0); dit(w, nom === 'Akpakpa' ? 't08' : nom === 'Tokpa' ? 't07' : 't06', 1); }, vie: suit, cam: vue([-3.6, 1.5, 9], [-3, 2.2, 6.5]) }],
    () => { w.keep = 0; w.film = 0; trajet = 0; la(); }));
}
/** L'apprenti crie : la bulle et la voix partent de l'arrière du fourgon. */
function dit(v, id, force) { const a = v.voixT ||= {}, i = v.app?.length > 1 && random() < .5 ? -1 : 1; a.i = i; bouge(v); parle = v; muet = 2.2; if (force) G.bubble(a, T[id], 2.6); else G.bubble(a, T[id], 3); if (!G.crie(a, T[id]) && v.ai && !G.cine && !force) { G.honk(v); G.later(.28, () => G.honk(v)); } } // sans voix enregistrée : deux coups de klaxon
const bouge = v => { const a = v.local([v.voixT.i * .7, .45, -2.95]); v.voixT.x = a.x; v.voixT.y = a.y; v.voixT.z = a.z; };
const APPEL = ['t01', 't04', 't02', 't03', 't05', 't06', 't01', 't05'];
export function vie(dt) {
  if (parle) bouge(parle); muet -= dt; if ((t0 -= dt) > 0) return; t0 = .3; const v0 = p.veh; if (Voyage.E.route || p.inside || p.espace || G.cine) return cache();
  if (v0?.k === 'tokpa' && v0.app) { if (muet < -9 && random() < .06) dit(v0, pick(['t02', 't03', 't06', 't09'])); return cache(); }
  for (const v of G.garage.list) { if (v.k !== 'tokpa' || !v.app || v.epave || v === crieur?.v) continue; v.cri = (v.cri || 0) - .3; const d = hypot(v.x - p.x, v.z - p.z); if (d > 24 || !tk(v)) continue;
    if (muet < -.4 && v.cri <= 0 && d < 13.5) { v.cri = v.gare ? 11 + random() * 9 : 7 + random() * 7; dit(v, v.dernier = pick(APPEL.filter(q => q !== v.dernier))); }
    if (v.ai && libre() && !p.alert && d < 20 && p.speed < 6 && !(v.ai.pause > G.t)) { const f = (p.x - v.x) * sin(v.yaw) + (p.z - v.z) * cos(v.yaw); if (f > 0 && f < 12 && Math.abs((p.x - v.x) * cos(v.yaw) - (p.z - v.z) * sin(v.yaw)) < 11) { v.ai.pause = G.t + 40; v.ai.arret = 6.5; } } }
  // à la gare, un apprenti descend et vient te chercher
  let b = null, m = 55; if (Voyage.E.on === GA && !v0) for (const v of G.garage.list) if (v.gare && !v.epave) { const d = hypot(v.x - p.x, v.z - p.z); if (d < m) { m = d; b = v; } } if (!b) return cache(); const h = crieur ||= cree(); if (h.v !== b || !h.on) { h.v = b; const a = b.local([1.75, 0, -2.0]); G.crowd.place(h, a.x, a.z, b.yaw + PI / 2); h.st = 'pose'; h.cd = 1e9; h.play('appelle', true, 5); h.emote('joie', 0, .7); h.t = 1; }
  const d = hypot(h.x - p.x, h.z - p.z); if (d < 20) h.yaw = atan2(p.x - h.x, p.z - h.z); if ((h.t -= .3) < 0 && d < 16 && muet < 0) { h.t = 5 + random() * 5; const id = pick(APPEL); muet = 2.2; h.talk = 2; G.bubble(h, T[id], 3); G.crie(h, T[id]); }
}
const cache = () => { if (crieur?.on) X.hide(crieur); }, cree = () => { const h = G.crowd.wrap(new X.Human({ ...APPRENTIS[2][0], top: '#1f4f9a', hat: 'casquette', hatColor: '#e2b32c' }, { lod: X.qualite === 'bas' ? 1 : 0, size: X.qualite === 'bas' ? 512 : 1024 }), 'perso'); h.lock = h.fixe = 1; h.nom = 'Apprenti'; return h; };
