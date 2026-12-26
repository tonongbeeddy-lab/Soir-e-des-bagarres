// Taxi-brousse : le voyage entre Cotonou et les autres villes. Chaque ville est téléchargée et construite seulement quand on y va la première fois.
// Une ville = { nom, Z0, packs, V, construit, RES, DIRE, MAP, feuille, TAXI, ARRIVEE, NOMS, sol, pieds, vue, depose, entre, sort, film, vie, bruit }.
import * as T from 'three';
import { loadPack } from './pack.js';
import * as W from './monde.js';
import { completes } from './humains.js';
import { reseau, SAY } from './ia.js';
import * as Savalou from './savalou.js';
import * as PortoNovo from './portonovo.js';
import * as Marina from './marina.js';
import * as Ganhi from './ganhi.js';
const { hypot, min, max, PI } = Math, H2 = PI / 2;
export const VILLES = [Savalou.VILLE, PortoNovo.VILLE, Marina.VILLE, Ganhi.VILLE], GARE = [-88, 163.4, H2], E = { on: null, route: 0 }; let X, G, p, garde = null, monde0, ecran;
const PRIX = 1500, uni = (c, rough = .6, metal = 0) => new T.MeshStandardMaterial({ color: c, roughness: rough, metalness: metal });
export const portes = () => W.portes.filter(d => E.on ? Math.abs(d.z - E.on.Z0) < 1200 : d.z > -3000), taxi = () => E.on ? E.on.TAXI : GARE;
export function installe(c) {
  X = c; G = c.G; p = G.p; for (const v of VILLES) v.installe(c); Marina.VILLE.passe = () => passage(Ganhi.VILLE); Ganhi.VILLE.passe = () => passage(Marina.VILLE); const [x, z, r] = GARE, m = W.textPlane(4.6, 1.7, 1024, (g, a, b) => { g.fillStyle = '#e2b32c'; g.fillRect(0, 0, a, b); g.strokeStyle = '#1c1d21'; g.lineWidth = 12; g.strokeRect(14, 14, a - 28, b - 28); g.fillStyle = '#1c1d21'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '800 170px "Barlow Condensed",sans-serif'; g.fillText('TAXI-BROUSSE', a / 2, b * .4); g.font = '700 92px "Barlow Condensed",sans-serif'; g.fillText('Porto-Novo · Savalou', a / 2, b * .76); }, .2);
  m.position.set(x + 7.6, 3, z + 3); m.rotation.y = PI; c.world.add(m); const pied = uni('#4a4d50', .5, .5), pg = new T.CylinderGeometry(.07, .07, 3, 8).translate(0, 1.5, 0); for (const s of [1, -1]) { const q = new T.Mesh(pg, pied); q.position.set(x + 7.6 + s * 2, 0, z + 3.1); c.world.add(q); W.addPole(x + 7.6 + s * 2, z + 3.1, .12, 4); } const v = G.garage.add('minibus', x, z, r, '#e2b32c'); v.parked = true; v.keep = 1;
}
const pres = () => { const [x, z] = taxi(); return hypot(p.x - x, p.z - z) < 5.2; };
export function action() {
  if (p.veh || p.inside || E.route || !pres()) return null; return ['Prendre le taxi-brousse', () => {
    if (p.alert) return X.toast('Le chauffeur ne prend pas quelqu’un que la police cherche.', 3); if (G.mis && !E.on) return X.toast('Termine d’abord ta mission, puis reviens. En mode Balade, tu peux voyager quand tu veux.', 4.5);
    const l = [[-1, 'Cotonou', 'La grande ville au bord de l’océan'], ...VILLES.map((v, i) => [i, v.nom, v.mot])].filter(([i]) => (VILLES[i] || null) !== E.on); X.open(X.tete('Taxi-brousse', 'Où va-t-on ? ' + X.fmt(PRIX)) + '<div class="liste">' + l.map(([i, n, t]) => `<div class="art"><h3>${n}</h3><p>${t}</p><button data-v="${i}">Partir</button></div>`).join('') + '</div>');
    X.panel.onclick = e => { const b = e.target.closest('[data-v]'); if (!b) return; X.close(); voyage(VILLES[+b.dataset.v] || null); };
  }];
}
const dit = k => { ecran.lastElementChild.firstElementChild.style.width = Math.round(k * 100) + '%'; };
/** o : { ou: [x, z, cap] point d'arrivée, garde: le véhicule vient avec toi, prix, mot, film: false }. */
export async function voyage(c, offert, o = {}) {
  if (E.route || c === E.on) return; E.route = 1; G.fading = true; X.el.fondu.classList.add('on'); const prix = offert ? 0 : min(o.prix ?? PRIX, max(0, X.save.argent)); if (!ecran) { ecran = document.createElement('div'); ecran.id = 'voyage'; ecran.innerHTML = '<b></b><span></span><i><u></u></i>'; document.body.append(ecran); } ecran.children[0].textContent = c ? 'En route pour ' + c.nom : 'Retour à Cotonou'; ecran.children[1].textContent = o.mot ? o.mot + (prix ? ' · ' + X.fmt(prix) : '') : prix ? 'Taxi-brousse · ' + X.fmt(prix) : 'Le chauffeur te prend gratuitement'; dit(.05); await new Promise(r => setTimeout(r, 380)); ecran.classList.add('on'); let ok = !!c;
  try {
    if (c && !c.V.pret) { await Promise.race([Promise.all(c.packs.map(n => pack(n))), new Promise((_, no) => setTimeout(() => no(Error('trop long')), 90000))]); dit(.12); for (let i = 0; i < 100 && !completes(); i++) await new Promise(r => setTimeout(r, 150)); G.attend = 1; await c.construit(X.qualite, k => dit(.12 + k * .55)); for (const q of c.V.parc()) q.m.parcours = [q.lo, q.lo2]; }
    if (prix) X.money(-prix); const av = o.garde && p.veh; if (av) { G.garage.remove(av); } bascule(c); if (av) amene(av, c, o.ou); else if (o.ou && c) pose(c, ...o.ou); else if (o.ou) { Object.assign(p, { x: o.ou[0], z: o.ou[1], yaw: o.ou[2] }); p.y = W.floorY(p.x, p.z); } else if (c) pose(c, ...c.ARRIVEE, -.6); else { Object.assign(p, { x: GARE[0] + 5, z: GARE[1] - 1, yaw: 2.6 }); p.y = W.floorY(p.x, p.z); } c?.vue(p.x, p.z); X.C.yaw = p.yaw; X.C.init = 0; X.C.real = null; if (c && !c.V.pret) { await X.chauffe(c.V.g, k => dit(.67 + k * .3)); c.V.pret = 1; } G.attend = 0; dit(1); await new Promise(r => setTimeout(r, 420)); // quelques images derrière l'écran : tout est prêt quand il se lève
    X.repos();
  } catch (e) { console.warn('voyage', e); X.toast('Le taxi n’a pas pu partir : la connexion est trop faible. Réessaie.', 4); ok = false; }
  G.attend = 0; ecran.classList.remove('on'); X.el.fondu.classList.remove('on'); G.fading = false; E.route = 0; X.persist(); if (ok && o.film !== false) c.film((...a) => pose(c, ...a));
}
const lus = {}, pack = n => lus[n] ||= loadPack(n).catch(e => { delete lus[n]; throw e; });
/** Le véhicule du joueur le suit de l'autre côté. */
function amene(v, c, [x, z, r]) { const s = max(4, Math.min(12, Math.abs(v.v))); Object.assign(v, { x, z: z + (c?.Z0 || 0), yaw: r, vx: Math.sin(r) * s, vz: Math.cos(r) * s, v: s, w: 0, roll: 0, pitch: 0, keep: 1 }); v.y = W.floorY(v.x, v.z, 1); G.garage.list.push(v); p.veh = v; Object.assign(p, { x: v.x, z: v.z, yaw: r }); }
/** Deux quartiers voisins : on passe au bout de la rue, à pied ou au volant. */
const passage = c => { if (E.route || p.act || p.para || p.veh?.m.fly) return; voyage(c, 1, { ou: c.ENTREE, garde: 1, film: false, mot: p.veh ? 'Le boulevard continue' : 'À pied' }); };
/** Télécharge d'avance le quartier d'à côté. */
export const avance = c => { if (!c.V.pret && !c.V.av) { c.V.av = 1; Promise.all(c.packs.map(n => pack(n))).catch(() => { c.V.av = 0; }); } };
/** Passe d'une ville à l'autre (null : Cotonou) : véhicules, rues, carte et phrases des passants. */
export function bascule(c) {
  const o = E.on; if (c === o) return; const g = G.garage; if (o) { o.autos = g.list.filter(v => !v.ai); o.V.on = 0; o.V.g.visible = false; o.V.g.removeFromParent(); o.sort?.(); } else { garde = g.list; monde0 = SAY.parle; }
  if (c) { X.world.removeFromParent(); X.scene.add(c.V.g); } else X.scene.add(X.world); // la ville quittée n'est plus parcourue à chaque image
  E.on = c; W.VILLE.on = c ? c.code || 1 : 0; G.wp = null; G.aide = null; p.veh = null; reseau(c ? c.RES : null); X.plan(c ? c.MAP : null, c?.feuille());
  if (c) { Object.assign(W.VILLE, { sol: c.sol, pieds: c.pieds, vue: c.vue, nature: c.nature, lampes: c.lampes || [] }); c.V.on = 1; c.V.g.visible = true; if (!c.autos) { const a = g.list = []; c.depose(); a[0].keep = 1; c.autos = a; } g.list = c.autos; X.scene.fog.near = 130; X.scene.fog.far = 1250; SAY.parle = c.DIRE; c.entre?.(); } else { g.list = garde || g.list; garde = null; SAY.parle = monde0; }
  for (const h of G.humans) if ((h.kind === 'civ' || h.kind === 'police') && h.on && !h.lock) { h.on = false; h.root.visible = false; } G.lp = null; G.lpT = 0; p.vx = p.vz = 0;
}
/** Retour immédiat (prison, histoire, nouvelle partie). */
export const rentre = () => { if (E.on) bascule(null); };
export function pose(c, x, z, yaw, vu = true) { Object.assign(p, { x, z: z + c.Z0, yaw, vx: 0, vz: 0, vy: 0, speed: 0 }); p.y = c.pieds(p.x, p.z); p.h.root.visible = vu; }
export const montre = dehors => { for (const v of VILLES) if (v.V.g) v.V.g.visible = dehors && v === E.on; };
export function vie(dt) { const c = E.on; if (!c) return; c.vie(dt); if (c === Marina.VILLE && p.x > 150) avance(Ganhi.VILLE); if (p.inside) return; const o = p.veh || p, [x0, z0, x1, z1] = c.bord, x = max(x0, min(x1, o.x)), z = max(z0, min(z1, o.z - c.Z0)) + c.Z0; if (x !== o.x || Math.abs(z - o.z) > .01) { o.x = x; o.z = z; o.vx *= .5; o.vz *= .5; if ((c.V.dit = (c.V.dit || 0) - dt) < 0) { c.V.dit = 6; X.toast(c.loin, 2.5); } } else if (c.V.dit > 0) c.V.dit -= dt; }
/** Bruit d'eau : distance, comme pour la mer. */
export const bruit = () => E.on.bruit();
