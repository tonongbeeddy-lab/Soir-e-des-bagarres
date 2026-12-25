// Salon VIP de l'Egidio Club : le videur garde la porte, le passe s'achète ou se gagne, et à l'intérieur tout est offert.
// Danseuses et invités en tenue de soirée, bar, patron qui vend des secrets et confie des courses. Modèle : tools/build_vip.py.
import * as T from 'three';
import { Human, SKINS } from './humains.js';
import * as W from './monde.js';
import * as Club from './club.js';
import { GEO, META, loadPack, packMat, U } from './pack.js';
import { CAURIS } from './missions.js';
const { sin, cos, hypot, atan2, PI, random, min, max, exp, floor, round } = Math, pick = a => a[random() * a.length | 0];
export const PRIX = 100000, GAGNE = 5, S = { l: [], pose: null, danse: 0, job: null, pret: 0, videur: null }; let X, G, p, grp, plan, boules, halo, attente = null;
const [OX, OY, OZ] = W.INT.vip, [CX, CY, CZ] = W.INT.club, PORTE = [8.55, 5.9], D = o => ({ sex: 'F', body: 'F1', skin: SKINS[1], face: 0, hair: 'tresses', shoes: 'sandales', shoeColor: '#141416', hat: null, hatColor: '#141416', over: null, ...o, bottom: o.bottom || o.top }), H = o => ({ sex: 'M', body: 'M1', skin: SKINS[1], face: 0, outfit: 'costume', top: '#141417', bottom: '#141417', accent: '#efe8d8', shoes: 'cuir', shoeColor: '#1a1512', hair: 'ras', hat: null, hatColor: '#222222', ...o });
const VIDEUR = H({ body: 'M2', skin: '#432619', face: 4, accent: '#141417' });
// [tenue, place assise n° ou [x, z, cap], pose, geste, rôle] : les téléphones modestes n'affichent que les premiers
const GENS = [
  [D({ face: 5, skin: '#6f432c', hair: 'vanilles', outfit: 'robe_lacets', top: '#141417', accent: '#a3243c' }), [0, -5.55, 0], 'hanches', null, 'bar'],
  [H({ body: 'M2', skin: '#5a3423', face: 6, top: '#4a0f1c', bottom: '#141417', accent: '#c9a24a', hat: 'beret', hatColor: '#141417' }), 4, 'assis', 'parle', 'patron'],
  [D({ face: 2, skin: '#7d4e33', outfit: 'strass', top: '#a01019', accent: '#e6ebf2', shoeColor: '#a01019' }), [-.75, -.75, .35], 'danse', null, 'danse'], [D({ body: 'F2', face: 7, skin: '#5a3423', hair: 'vanilles', outfit: 'ondule', top: '#f0eee9', accent: '#121215' }), [.85, .1, -.5], 'danse', null, 'danse'],
  [D({ face: 3, skin: '#8a5637', hair: 'afro', outfit: 'robe_lacets', top: '#141417', accent: '#a3243c' }), 3, 'assis', 'parle'], [D({ body: 'F2', face: 1, skin: '#432619', outfit: 'strass', top: '#141417', accent: '#e6ebf2' }), [-.1, 1.0, PI + .2], 'danse', null, 'danse'],
  [H({ face: 2, skin: '#7d4e33', outfit: 'chemise', top: '#1d1a24', bottom: '#141417' }), 1, 'assis', 'parle'], [D({ face: 6, skin: '#6f432c', hair: 'ras', outfit: 'ondule', top: '#e08a96', accent: '#121215' }), 2, 'assis', 'telephone'],
  [D({ body: 'F2', face: 4, skin: '#6f432c', hair: 'vanilles', outfit: 'ondule', top: '#141417', accent: '#141417', shoeColor: '#c9a15a' }), 9, 'assis', 'parle'], [H({ body: 'M2', face: 1, skin: '#5a3423', top: '#e9e4d6', bottom: '#e9e4d6', accent: '#141417' }), 10, 'assis', 'parle'],
  [D({ face: 0, skin: '#5a3423', outfit: 'robe_soir', top: '#b5893a', shoeColor: '#b5893a' }), [2.9, -.2, -1.6], 'hanches'], [H({ face: 5, skin: '#432619', top: '#0f2a4d', bottom: '#0f2a4d' }), 12, 'assis', 'telephone']];
const nb = () => X.qualite === 'bas' ? 7 : X.qualite === 'moyen' ? 10 : 12;
const missions = () => (X.save.mission || 0) + (X.save.chap || 0), entree = () => { const d = W.portes.filter(d => d.k === 'club').sort((a, b) => hypot(a.x + 245, a.z - 138) - hypot(b.x + 245, b.z - 138))[0]; return [d.ox, d.oz]; };
export function installe(c) { X = c; G = X.G; p = G.p; Club.C_.plus = charge; }
/** Le modèle arrive après la grande salle, sans la faire attendre. */
export const charge = () => attente ||= (async () => { await loadPack('vip'); construit(); S.pret = 1; if (p.inside === 'club') enClub(); })().catch(e => { console.warn('vip', e); attente = null; });
function construit() {
  plan = META.vip_salle; W.INTBOX.vip = plan.box; grp = new T.Group(); grp.visible = false; X.int.add(grp); const mat = packMat({ grain: .06, lisse: true }); mat.userData.tint = { value: new T.Vector4(1, 1, 1, 0) };
  const m = new T.Mesh(GEO.vip_salle, mat); m.position.set(OX, OY, OZ); grp.add(m); const d = new T.Mesh(GEO.vip_porte, mat); d.position.set(CX + PORTE[0], CY, CZ + PORTE[1]); d.rotation.y = PI; Club.C_.grp.add(d); halo = Club.lueurs(plan.halos, grp, W.INT.vip); Club.etoile(plan.spots, grp, W.INT.vip);
  Club.C_.box ||= W.INTBOX.club; W.INTBOX.club = [...Club.C_.box, [PORTE[0] - .8, 5.05, .08, .5], [PORTE[0] + .8, 5.05, .08, .5]];
  // reflets de la boule à facettes : des points de lumière tournent sur les murs, le sol et le plafond
  boules = new T.Mesh(new T.BoxGeometry(11.7, 3.5, 11.2).translate(0, 1.78, -.75), new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.BackSide, blending: T.AdditiveBlending, uniforms: { t: U.uTime, b: { value: 0 } }, vertexShader: 'varying vec3 q; void main(){ q=position-vec3(0.,2.7,-.2); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: `varying vec3 q; uniform float t,b; float h(vec2 p){ return fract(sin(dot(p,vec2(41.3,289.1)))*4375.5); }
    void main(){ vec3 d=normalize(q); float a=atan(d.z,d.x)+t*.22, e=asin(d.y), n=max(6.,floor(26.*cos(floor(e*9.)/9.))); vec2 g=vec2(a/6.2832*n,e*9.), i=floor(g), f=fract(g)-.5; i.x=mod(i.x,n); float k=h(i), r=length(f*vec2(1.,.8)); float s=smoothstep(.17,.03,r)*step(.45,k)*(.55+.45*sin(t*1.7+k*40.)); vec3 c=k<.65?vec3(1.,.10,.30):k<.85?vec3(.50,.14,1.):vec3(1.,.70,.35); gl_FragColor=vec4(c*s*(.20+.40*b)/(1.+dot(q,q)*.035),1.); }` })); boules.position.set(OX, OY, OZ); boules.renderOrder = 4; boules.frustumCulled = false; grp.add(boules);
}
const cree = (L, size = 512) => { const h = G.crowd.wrap(new Human(L, { lod: X.qualite === 'haut' ? 0 : 1, size }), 'perso'); h.on = false; h.lock = 1; h.root.visible = false; return h; };
const met = (h, o, x, y, z, r, i) => { Object.assign(h, { on: true, x, y, z, yaw: r, inside: i, lock: 1, st: 'pose', kind: 'perso', down: false, dead: false, layers: {}, sitY: null, marche: 0, muet: false, cd: 1e9 }); h.root.position.set(x, y, z); h.root.rotation.set(0, r, 0); h.root.visible = true; h.emote('joie', 0, .7); };

// ------------------------------------------------------------------ dans la grande salle : la porte et le videur
/** Le joueur entre dans le club. */
export function enClub() { if (!S.pret) return; const h = S.videur ||= cree(VIDEUR); met(h, 0, CX + PORTE[0] - 1.45, CY, CZ + 5.15, PI + .25, 'club'); h.play('bras', true, 99); h.emote('neutre'); S.dit = 0; }
export function horsClub() { if (S.videur) { S.videur.on = false; S.videur.root.visible = false; } }
const dit = (h, t, d = 3.4) => { h.look2 = 1; G.bubble(h, t, d); };
export function actionClub() {
  const h = S.videur; if (!h?.on || Club.C_.peur || hypot(p.x - CX - PORTE[0], p.z - CZ - 4.9) > 1.6 && hypot(p.x - h.x, p.z - h.z) > 1.7) return null;
  if (X.save.vip) return ['Entrer au salon VIP', entrer]; const cadeau = missions() >= GAGNE;
  if (cadeau) return ['Recevoir le passe VIP', () => { passe(); dit(h, 'Tu as fait tes preuves. Le patron t’offre le passe.', 4); }];
  if (!S.dit) return ['Parler au videur', () => { S.dit = 1; h.once?.('parle', 1.6); dit(h, `C’est privé. Le passe coûte ${X.fmt(PRIX)}, ou réussis ${GAGNE} missions et il est à toi.`, 5); }];
  return ['Acheter le passe VIP · ' + X.fmt(PRIX), () => { if (X.save.argent < PRIX) { X.Son.jouer.rate?.(); return dit(h, `Il te manque ${X.fmt(PRIX - X.save.argent)}. Reviens avec l’argent, ou après ${GAGNE - missions()} mission${GAGNE - missions() > 1 ? 's' : ''}.`, 4.5); } X.money(-PRIX); passe(); dit(h, 'Bienvenue chez les grands.', 3); }];
}
function passe() { X.save.vip = 1; X.persist(); X.Son.jouer.mission(); p.h.emote('joie', 4); X.toast('Passe VIP obtenu ! Il est à toi pour toujours.', 4); }

// ------------------------------------------------------------------ le salon
async function entrer() {
  if (G.fading || S.ouvre) return; S.ouvre = 1; if (S.l.length < nb()) { G.fading = 1; X.toast('Le videur t’ouvre…', 20); while (S.l.length < nb()) { S.l.push(cree(GENS[S.l.length][0])); await new Promise(r => setTimeout(r, 0)); } G.fading = 0; X.toast('', .01); } S.ouvre = 0; if (p.inside !== 'club' || p.ko) return;
  X.fade(() => { Club.sort(); X.sortNaya(); horsClub(); arrive('vip', OX, OY, OZ + 4.0, PI); grp.visible = true; S.pose = null; S.danse = 0;
    S.l.forEach((h, i) => { const [, o, q, plus] = GENS[i]; if (i >= nb()) return; if (typeof o === 'number') { const [x, y, z, r] = plan.places[o]; met(h, 0, OX + x, OY, OZ + z, r, 'vip'); h.play('assis', true, 99); h.sitY = y; } else { met(h, 0, OX + o[0], OY, OZ + o[1], o[2], 'vip'); h.play(q, true, 99); } if (plus) h.play(plus, true, 99); if (plus === 'telephone' || q === 'danse') h.muet = true; });
    G.later(.9, () => { if (p.inside !== 'vip') return; X.toast('Salon VIP : tout est offert. Le patron est assis à gauche.', 4.5); const j = S.job; if (j?.st === 1) X.but('Donne la mallette au patron.'); }); });
}
function arrive(k, x, y, z, r) { p.inside = k; Object.assign(p, { x, y, z, vx: 0, vz: 0, yaw: r, speed: 0, cool: .4 }); X.C.yaw = r; X.C.pitch = .08; X.C.init = 0; X.C.real = null; G.hidden = 0; X.Son.jouer.porte(); }
function retour() { X.fade(() => { cache(); arrive('club', CX + PORTE[0], CY, CZ + 4.5, PI); Club.entre(); X.entreNaya(); enClub(); }); }
function cache() { leve(); danser(0); for (const h of S.l) { h.on = false; h.root.visible = false; } if (grp) grp.visible = false; }
/** Le joueur quitte le club, est arrêté ou tombe : tout se range. */
export function sort() { cache(); horsClub(); }
const danser = b => { if (!b && !S.danse) return; if (b) leve(); S.danse = b; p.h.play('danse', !!b, 7); p.h.emote(b ? 'joie' : 'neutre', 0, 1); };
function assieds(i) { const [x, y, z, r] = plan.places[i]; danser(0); S.pose = { x: p.x, z: p.z, but: [OX + x, OZ + z] }; Object.assign(p, { x: OX + x, z: OZ + z, yaw: r, vx: 0, vz: 0, speed: 0 }); p.h.play('assis', true, 9); p.h.sitY = y; p.h.emote('joie', 4); X.toast('Installe-toi bien. Bouge pour te relever.', 2.6); }
function leve() { if (!S.pose) return; p.h.play('assis', false, 9); p.h.sitY = null; p.x = S.pose.x; p.z = S.pose.z; p.vx = p.vz = 0; S.pose = null; }
export const assis = () => S.pose;
let vT = 3; export function vie(dt, l0, l1) {
  const t = U.uTime.value, v = X.Son.niveau?.(), b = v == null ? exp(-(t * 2.05 % 1) * 2.2) : v; boules.material.uniforms.b.value = b; halo.material.uniforms.b.value = b;
  l0.position.set(OX + sin(t * .5) * 1.6, OY + 3.0, OZ - .2 + cos(t * .5) * 1.6); l0.color.setHSL(.86 + .10 * sin(t * .35), .85, .62); l0.intensity = 13 + b * 12; l0.distance = 13; l1.position.set(p.x * .8 + OX * .2, OY + 3.0, p.z * .8 + OZ * .2 + .5); l1.color.set('#ffc793'); l1.intensity = 8.5; l1.distance = 11;
  if (S.pose) { if (p.speed > .7 || p.ko) leve(); else { [p.x, p.z] = S.pose.but; p.vx = p.vz = 0; } } if (S.danse && p.speed > .4) danser(0);
  for (const h of S.l) if (h.on && h.layers.danse) h.root.rotation.y = h.yaw + sin(t * .55 + h.seed) * .55; if ((vT -= dt) < 0) { vT = 3 + random() * 6; X.Son.jouer.verre?.(.5); }
}
/** Dehors : la course du patron. */
export function dehors(dt) {
  const j = S.job; if (!j) return; j.t -= dt; if (j.t <= 0 || p.ko || p.alert > 3) { S.job = null; X.but(''); X.toast(j.t <= 0 ? 'Trop tard. Le patron est déçu.' : 'La course du patron est perdue.', 4); X.Son.jouer.rate?.(); if (G.wp && hypot(G.wp[0] - j.x, G.wp[1] - j.z) < 2) G.wp = null; return; }
  if (j.st === 0 && !p.inside && !p.espace && hypot(p.x - j.x, p.z - j.z) < 7 && (!p.veh || !p.veh.m?.fly && hypot(p.veh.vx, p.veh.vz) < 8)) { j.st = 1; [j.x, j.z] = entree(); G.wp = [j.x, j.z]; X.Son.jouer.argent(); X.toast('Mallette récupérée. Ramène-la au salon VIP !', 4); if (j.chaud) { p.heat = max(p.heat, 34); p.alert = max(p.alert, 1); p.seen = 0; G.later(1.5, () => X.toast('La police surveillait la mallette !', 3)); } }
  const s = max(0, j.t | 0); if (s !== j.s) { j.s = s; X.but(`${j.st ? 'Ramène la mallette au salon VIP' : 'Récupère la mallette : ' + j.nom} · ${s / 60 | 0}:${String(s % 60).padStart(2, '0')}`); }
}
const LIEUX = [['l’Étoile Rouge', -100, -168], ['le marché Dantokpa', 178, -76], ['la gare de Cotonou-Nord', -280, -408], ['le port', 205, 192], ['le stade de l’Amitié', -470, 14], ['la place de l’Amazone', 0, 190]];
function course() { const l = LIEUX.filter(a => a[0] !== S.der), a = pick(l); S.der = a[0]; S.job = { st: 0, nom: a[0], x: a[1], z: a[2], t: 330, chaud: random() < .5 }; G.wp = [a[1], a[2]]; }
const SECRETS = ['Au fond de la grande fosse, à 10 000 mètres, il y a une épave. Prends le sous-marin.', 'Au Sofitel, une chambre te rend toute ta santé.', 'Les petits du ghetto te jettent des pièces si tu danses bien.', 'Les banques ferment vite leur coffre. Si tu braques, sors avant l’alarme.', 'Quand la police te suit, change de quartier et reste hors de vue.'];
function secret(h) { const l = CAURIS.map(([x, z], i) => [i, x, z]).filter(a => !X.save.cauris.includes(a[0])); if (!l.length || S.job) return dit(h, pick(SECRETS), 5); const [i, x, z] = l.sort((a, b) => hypot(a[1] + 245, a[2] - 138) - hypot(b[1] + 245, b[2] - 138))[0]; void i; G.wp = [x, z]; dit(h, 'Un cauri est caché en ville. Je te marque l’endroit sur la carte. Garde ça pour toi.', 5); X.toast('Cauri caché : suis le repère violet', 4); }
export function action() {
  if (S.pose) return ['Se lever', leve]; const x = p.x - OX, z = p.z - OZ; if (hypot(x, z - 4.4) < 1.15) return ['Retourner dans la salle', retour]; if (S.danse) return ['Arrêter de danser', () => danser(0)];
  const pat = S.l[1]; if (pat?.on && hypot(p.x - pat.x, p.z - pat.z) < 2.3) {
    const j = S.job; if (j?.st === 1) return ['Donner la mallette', () => { S.job = null; G.wp = null; X.but(''); X.money(45000); X.Son.jouer.mission(); p.h.emote('joie', 4); pat.emote('joie', 5); dit(pat, 'Du beau travail. Voilà ta part : ' + X.fmt(45000) + '.', 4); X.persist(); S.tour = 1; }];
    if (S.tour) return ['Demander une info secrète', () => { S.tour = 0; secret(pat); }]; if (j) return ['Demander une info secrète', () => secret(pat)];
    return ['Demander une mission spéciale', () => { S.tour = 1; if (G.mis?.steps && X.save.mode === 'histoire') return dit(pat, 'Finis d’abord ce que tu as commencé. Après, on parlera affaires.', 4); course(); pat.once?.('parle', 1.6); dit(pat, `Une mallette m’attend : ${S.job.nom}. Rapporte-la ici en moins de six minutes : ${X.fmt(45000)} pour toi.`, 6); }];
  }
  if (Math.abs(x) < 2.6 && z < -2.95 && z > -4.2) return ['Champagne de la maison · offert', () => { p.hp = 100; p.armor = max(p.armor, 50); p.h.emote('joie', 4); X.Son.jouer.verre?.(1); dit(S.l[0], pick(['À ta santé ! C’est la maison qui offre.', 'Pour toi, toujours la meilleure bouteille.', 'Cul sec, chef ?']), 3); X.toast('Santé au maximum, et un peu de protection', 2.6); }];
  if (hypot(x, z + .2) < 1.75) return ['Danser', () => danser(1)];
  const h = S.l.find((h, i) => i > 1 && h.on && hypot(h.x - p.x, h.z - p.z) < 1.5); let s = -1, m = 1.45; plan.places.forEach(([a, , b], i) => { if (S.l.some((h, k) => h.on && GENS[k][1] === i)) return; const d = hypot(a - x, b - z); if (d < m) { m = d; s = i; } });
  if (s >= 0 && (!h || m < hypot(h.x - p.x, h.z - p.z))) return ['S’asseoir', () => assieds(s)];
  if (h) return ['Saluer', () => { if (!h.sitY) h.once('mains', .9); p.h.once('mains', .9); h.emote('joie', 3); dit(h, pick(['Enfin un vrai VIP !', 'Tu danses ou tu regardes ?', 'Ici, on est entre nous.', 'Belle soirée, non ?', 'Goûte le champagne, il est offert.', 'Le patron parle souvent de toi.']), 3); }]; return null;
}
