// La voie de Godomey : les dames du bord de route, devant l'entrée du quartier. Elles interpellent le joueur, les passants et les voitures.
// Toutes adultes et habillées : on discute, on offre un verre, rien d'autre.
import * as T from 'three';
import * as W from './monde.js';
import { ZONES } from './ia.js';
const { sin, cos, atan2, hypot, abs, min, max, PI, random, exp } = Math, pick = a => a[random() * a.length | 0], dit = {}, phrase = a => { let t; do t = pick(a); while (t === dit[a[0]]); return dit[a[0]] = t; }, tour = a => { a = (a + PI) % (2 * PI); return (a < 0 ? a + 2 * PI : a) - PI; };
export const S = { l: [] }, SITE = [318.5, 121]; let X, G, p;
const D = (body, skin, face, hair, outfit, top, o) => ({ sex: 'F', body, skin, face, hair, outfit, top, bottom: top, accent: '#efe8d8', shoes: 'sandales', shoeColor: '#141416', hat: null, hatColor: '#141416', over: null, ...o });
// [tenue, x, z, pose d'attente], par ordre d'importance : les téléphones modestes n'affichent que les premières
const QUI = [
  [D('F1', '#6f432c', 2, 'vanilles', 'robe_lacets', '#141417', { accent: '#a3243c' }), 315.2, 114.6, 'hanches'], [D('F2', '#5a3423', 5, 'tresses', 'strass', '#a01019', { accent: '#e6ebf2', shoeColor: '#a01019' }), 314.9, 127.4, 'hanches'],
  [D('F1', '#8a5637', 1, 'afro', 'ondule', '#e08a96', { accent: '#121215' }), 316.4, 116.0, 'telephone'], [D('F2', '#432619', 6, 'vanilles', 'robe_droite', '#b5893a'), 316.1, 128.9, 'bras'],
  [D('F1', '#7d4e33', 7, 'tresses', 'ondule', '#f0eee9', { accent: '#121215' }), 315.0, 107.2, 'hanches'], [D('F2', '#6f432c', 3, 'nattes', 'jean', '#e9e4d8', { bottom: '#4b6a94' }), 315.3, 135.6, 'hanches'],
  [D('F1', '#5a3423', 4, 'ras', 'robe_soir', '#0e4a3a', { shoeColor: '#b5893a' }), 319.6, 124.6, 'parle'], [D('F2', '#7d4e33', 0, 'afro', 'strass', '#141417', { accent: '#e6ebf2' }), 320.5, 123.7, 'bras'],
  [D('F1', '#432619', 5, 'nattes', 'robe_ete', '#c9402e'), 316.3, 105.9, 'telephone'], [D('F2', '#8a5637', 2, 'vanilles', 'short', '#141418', { bottom: '#6f6554', shoes: 'baskets', shoeColor: '#b11d1d' }), 316.6, 137.0, 'bras'],
  [D('F1', '#6f432c', 6, 'afro', 'robe_droite', '#0f2a4d', { shoeColor: '#d8c9ae' }), 315.1, 99.4, 'hanches'], [D('F2', '#5a3423', 1, 'tresses', 'robe_noire', '#7a1a24'), 315.2, 143.2, 'hanches'],
];
const nb = () => X.qualite === 'bas' ? 7 : X.qualite === 'moyen' ? 10 : 12;
const APPEL = ['Chéri, viens ! C’est pas cher, tu vois non ?', 'Viens te relaxer un peu, chéri.', 'Hé, beau gosse ! Tu passes comme ça ?', 'Tu as l’air fatigué. Viens te reposer.', 'Mon joli, la nuit est longue. Viens causer.', 'Faut pas avoir peur, je mords pas !', 'Chéri, c’est pas cher aujourd’hui !', 'Regardez-moi ce monsieur ! Viens ici.', 'Eh patron, tu m’oublies déjà ?'],
  SOEUR = ['Ma sœur, ça va ? Jolie tenue !', 'Hé, ma belle ! Viens causer un peu.', 'Fais attention à toi dans le quartier, hein.', 'Ma chérie, tu cherches quelqu’un ?'],
  AUTO = ['Chéri, gare-toi, on va causer !', 'Belle voiture ! Tu m’emmènes faire un tour ?', 'Baisse la vitre, beau gosse !', 'Hé, le chauffeur ! Viens te relaxer !'],
  PASSANT = ['Tonton, viens ! C’est pas cher.', 'Hé, monsieur ! Tu passes sans saluer ?', 'Chéri, viens te relaxer !', 'Toi là-bas, viens voir !'], REP = ['Non merci, on m’attend.', 'Une autre fois !', 'Je suis pressé, hein.', 'Ma femme me regarde !'],
  ADIEU = ['Tu pars déjà ?', 'Reviens me voir, hein !', 'Radin !', 'Je t’attends ici, chéri !'], ALERTE = ['La police ! On bouge !', 'Cachez-vous !', 'Oh ! Ça va chauffer !'],
  POTIN = ['Bois ça, ça va te remettre. L’Egidio Club, c’est là que ça chauffe la nuit.', 'Tu es gentil, toi. On m’a dit qu’il y a une épave tout au fond de la mer.', 'Merci, chéri. Au Sofitel, tu peux prendre une chambre pour dormir au calme.', 'À ta santé ! Les petits d’en face te jettent des pièces si tu danses bien.', 'Merci hein. Le métier est dur, mais ce soir tu m’as fait rire.'];
export function installe(c) { X = c; G = X.G; p = G.p; ZONES.push([317.5, 98, 324, 146]); for (const z of [106, 121, 136]) W.lampPos.push([317, z]); }
function cree() { const [L, x, z, q] = QUI[S.l.length], h = G.crowd.wrap(new X.Human(L, { lod: 1, size: 512 }), 'perso'); Object.assign(h, { dame: 1, lx: x, lz: z, q, lock: 1, on: false, pace2: 1.25 }); h.root.visible = false; S.l.push(h); }
const poses = h => { for (const k of ['hanches', 'bras', 'telephone', 'parle']) h.play(k, h.st === 'pose' && k === (h.vise ? h.q === 'bras' ? 'bras' : 'hanches' : h.q), 4); };
function place(h) { G.crowd.place(h, h.lx, h.lz, -PI / 2 + (h.q === 'parle' ? PI * .75 : (random() - .5) * .6)); h.kind = 'perso'; h.st = 'pose'; h.cap = h.yaw; h.cd = 1e9; h.vise = 0; h.parle_ = 0; h.root.scale.setScalar(.95 + (h.seed * 7.3 % 1) * .08); h.emote('joie', 0, .45); poses(h); }
const rentre = h => { if (hypot(h.x - h.lx, h.z - h.lz) < .5) return; h.to = [h.lx, h.lz]; h.st = 'va'; h.dep = G.t; h.then = () => poses(h); poses(h); };
const face = (h, x, z, dt) => { h.yaw += tour(atan2(x - h.x, z - h.z) - h.yaw) * (1 - exp(-dt * 5)); };
/** Une dame appelle : elle lève le bras, sourit, parle. */
function appelle(h, t, d = 3) { h.once('appelle', 2.4); h.emote('joie', 3.5, .9); G.crowd.say(h, t, d); S.der = h; }
let cT = 0, sT = 2, la = false;
export function vie(dt) {
  const d0 = hypot(p.x - SITE[0], p.z - SITE[1]), ici = !p.inside && !p.espace && !W.VILLE.on && d0 < 120;
  if (!ici) { if (la) for (const h of S.l) { h.on = false; h.root.visible = false; } la = false; return; } la = true;
  if ((cT -= dt) < 0) { cT = .3; if (S.l.length < nb() && d0 < 105) cree(); for (const h of S.l) { const e = hypot(h.lx - p.x, h.lz - p.z); if (!h.on && e < 85 && (!h.ko || G.t - h.ko > 60)) { h.ko = 0; place(h); } else if (h.on && h.down) { h.ko ||= G.t; if (G.t - h.ko > 25 && !G.inView(h.x, h.z)) { h.on = false; h.root.visible = false; } } } }
  const v = p.veh, vit = v ? hypot(v.vx, v.vz) : p.speed, danger = p.alert > 0 || p.aimT > .1 && p.arme !== 'poings', libre = !G.dial && !G.cine && G.mode === 'jeu'; let pr = null, prd = 1e9;
  for (const h of S.l) {
    if (!h.on || h.down) continue; const d = hypot(p.x - h.x, p.z - h.z);
    if (danger && d < 26 && h.st !== 'fuite') { h.st = 'fuite'; h.tm = 6 + random() * 3; h.fx = p.x; h.fz = p.z; h.vise = 0; poses(h); h.emote('peur', 6); if (random() < .4) G.crowd.say(h, phrase(ALERTE), 2.4); continue; }
    if (h.st === 'marche') { rentre(h); if (h.st === 'marche') h.st = 'pose'; } if (h.st === 'fuite' || danger) continue;
    if (h.st === 'va' && !h.vise && G.t - h.dep > 40 && !G.inView(h.x, h.z)) place(h); // coincée derrière un grillage
    // le joueur passe : la plus proche s'avance, les autres le suivent des yeux
    const voit = d < (v ? 13 : 10) && vit < 9 && libre; if (voit !== !!h.vise) { h.vise = voit ? 1 : 0; poses(h); if (!voit) { if (h.parle_ && d < 16 && random() < .5) G.crowd.say(h, phrase(ADIEU), 2.2); h.parle_ = 0; rentre(h); } }
    if (voit) { if (h.st === 'pose') face(h, p.x, p.z, dt); h.look2 = 1; h.look = (h._l ||= new T.Vector3()).set(p.x, p.y + 1.6, p.z); if (d < prd) { prd = d; pr = h; } } else if (h.st === 'pose') { h.look2 = 0; if (h.ap && G.t < h.ap.t) face(h, h.ap.o.x, h.ap.o.z, dt); else h.yaw += tour(h.cap - h.yaw) * (1 - exp(-dt * 2)); }
  }
  if (pr && pr.st === 'pose' && prd > 2.3 && prd < 7 && vit < 2.5 && hypot(pr.x - pr.lx, pr.z - pr.lz) < 2.6) { const k = min(1.6, prd - 1.9) / prd, c = sin(pr.seed * 5) > 0 ? .8 : -.8, nx = (p.z - pr.z) / prd, nz = (pr.x - p.x) / prd, x = pr.x + (p.x - pr.x) * k + nx * c, z = pr.z + (p.z - pr.z) * k + nz * c; /* un pas de côté : on voit son visage derrière l'épaule du joueur */ if (x > 312.6) { pr.to = [x, z]; pr.st = 'va'; pr.then = () => poses(pr); } }
  if ((sT -= dt) > 0 || !libre || danger) return;
  if (pr) { sT = 2.6 + random() * 2.2; const l = S.l.filter(h => h.vise && h.on && !h.down && h !== S.der && G.inView(h.x, h.z)), h = !pr.parle_ && G.inView(pr.x, pr.z) ? pr : l.length ? pick(l) : pr; h.parle_ = 1; appelle(h, phrase(v ? AUTO : p.h.L.sex === 'F' ? SOEUR : APPEL)); return; }
  sT = 1.5; if (d0 > 45) return; const l = S.l.filter(h => h.on && !h.down && h.st === 'pose' && hypot(h.x - p.x, h.z - p.z) < 26); if (!l.length) return; const h = pick(l); let o = G.crowd.l.find(o => o.on && !o.down && o.kind === 'civ' && o.L.sex === 'M' && o.st !== 'fuite' && hypot(o.x - h.x, o.z - h.z) < 9); const pieton = !!o; o ||= G.garage.list.find(c => c.ai && !c.ai.cop && !c.ai.air && hypot(c.x - h.x, c.z - h.z) < 14); if (!o) return;
  sT = 4 + random() * 4; h.ap = { o, t: G.t + 3 }; appelle(h, phrase(pieton ? PASSANT : AUTO)); if (pieton && random() < .6) G.later(2.2, () => { if (o.on && !o.down) G.crowd.say(o, phrase(REP), 2.2); });
}
export function action() {
  if (p.veh || p.inside || !la || p.alert) return null; const h = S.l.filter(h => h.on && !h.down && h.st !== 'fuite').map(h => [hypot(h.x - p.x, h.z - p.z), h]).sort((a, b) => a[0] - b[0])[0]; if (!h || h[0] > 2.4) return null; const o = h[1], suite = () => { o.play('parle', true, 5); G.later(3.4, () => o.play('parle', false, 5)); sT = 5; o.parle_ = 1; };
  if (o.verre > G.t) return ['Offrir un verre · ' + X.fmt(2000), () => { if (X.save.argent < 2000) return G.crowd.say(o, 'Ton portefeuille est vide, chéri. Reviens après.', 3); X.money(-2000); X.Son.jouer.argent(); o.verre = 0; p.hp = 100; p.h.emote('joie', 4); o.emote('joie', 5); suite(); G.crowd.say(o, phrase(POTIN), 5); X.toast('Tu te reposes un moment : santé au maximum', 2.6); }];
  return ['Parler', () => { o.verre = G.t + 14; p.h.once('parle', 1.4); suite(); G.crowd.say(o, pick(['Bonsoir, moi c’est Rosine. Tu m’offres un verre ?', 'Assieds-toi, chéri. Un verre et on cause ?', 'Enfin quelqu’un de poli ! Tu paies à boire ?']), 4); }];
}
