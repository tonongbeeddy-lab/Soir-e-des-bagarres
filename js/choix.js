// Dialogues à choix : la discussion continue tant que le joueur n'appuie pas sur « Partir ». Scène du bar et prise d'otage.
import { BAR, BAVARDE } from './histoire.js';
import { INT, volume, floorY } from './monde.js';
import * as Voix from './voix.js';
import * as Club from './club.js';
const { sin, cos, hypot, atan2, PI, random } = Math; let X, G, p, naya; export const S = { otage: null, piege: 0 };
export function installe(ctx) { X = ctx; G = X.G; p = G.p; X.$('#choix').addEventListener('pointerdown', e => e.stopPropagation()); X.$('#choix').addEventListener('click', e => { e.stopPropagation(); const b = e.target.closest('button'); if (b) prend(b.dataset.n); }); addEventListener('keydown', e => { if (G.dial?.arbre && /Digit[1-4]/.test(e.code)) { const b = X.$('#choix').children[+e.code[5] - 1]; if (b) prend(b.dataset.n); } }); }
const boutons = l => { if (l.length) document.exitPointerLock?.(); X.$('#choix').innerHTML = l.map(([t, n], i) => `<button data-n="${n}"${n === 'partir' ? ' class="partir"' : ''}><kbd>${i + 1}</kbd>${t}</button>`).join(''); };
export function commence(arbre, h, fin) { X.talk([arbre.a.q], h); Object.assign(G.dial, { arbre, fin, n: 'a' }); noeud('a'); }
function noeud(k) { const d = G.dial, N = d.arbre[k]; d.n = k; d.l = [N.q]; d.i = 0; d.dit = 0; X.line(); d.suite = N.fin ? null : N.auto; boutons(N.fin ? [] : [...N.r.map((r, i) => [r[0], i]), ['Partir', 'partir']]); if (N.fin) d.issue = N.fin; }
function prend(n) { const d = G.dial; if (!d?.arbre || d.dit || d.issue) return; X.Son.jouer.ui(); if (n === 'partir') { if (d.arbre === BAR && (d.n === 'h' || d.n === 'h2')) return noeud('non'); return ferme(); } const r = d.arbre[d.n].r[+n]; d.dit = 1; boutons([]); d.l = [['moi', 'neutre', r[0], r[2]]]; d.i = 0; X.line(); d.suite = r[1]; }
function ferme() { const d = G.dial, f = d?.fin, i = d?.issue; boutons([]); if (d) { d.l = [d.l[0]]; d.i = 0; d.arbre = null; d.t = 9; X.nextLine(); } if (i) f?.(i); else f?.('partir'); }
export function pas() { const d = G.dial; if (d.issue) { if (d.t > d.dur + .5) ferme(); } else if (d.dit ? d.t > d.dur + .25 : d.t > d.dur + 4.5) noeud(d.suite); }

// ------------------------------------------------------------------ Naya au bar
/** À l'entrée du bar : la femme attend, et engage la conversation dans le chapitre 1. */
export function entre() {
  const [x, y, z] = INT.club, piege = X.attendu('bar'); S.piege = 0; if (X.save.mode === 'histoire' && !piege && X.save.chap > 0) { naya = null; return; }
  naya = X.perso('naya', x - .9, z + 3.2, 0, 'club'); naya.arme = false; naya.play('pistolet', false); naya.play('hanches', true); naya.emote('joie'); if (piege) G.later(1.5, () => { if (p.inside === 'club' && !G.dial) commence(BAR, naya, issue); });
}
export function sort() { if (naya) { X.hide(naya); naya.arme = false; naya.play('pistolet', false); naya = null; } }
export function action() { if (!naya?.on || S.otage || S.piege || hypot(p.x - naya.x, p.z - naya.z) > 2.1) return null; return ['Parler à Naya', () => commence(X.attendu('bar') ? BAR : BAVARDE, naya, X.attendu('bar') ? issue : null)]; }
const flics = []; function police(l, inside) { for (const [x, z, r] of l) { let h = flics.find(h => !h.on); if (!h) { h = G.crowd.wrap(new X.Human(X.randomLook('police'), { lod: 1, size: 512 }), 'perso'); h.lock = 1; flics.push(h); } G.crowd.place(h, x, z, r); h.kind = 'perso'; h.st = 'pose'; h.cd = 1e9; h.arme = true; h.inside = inside || null; if (inside) { h.y = INT.club[1]; h.root.position.set(x, h.y, z); h.root.rotation.y = r; } h.play('pistolet', true); h.emote('colere'); } }
const chasse = () => { for (const h of flics) if (h.on) { X.hide(h); h.arme = false; h.inside = null; } };
function issue(k) {
  const [x, y, z] = INT.club; if (k === 'partir') { X.toast('Naya t’attend toujours près de l’entrée.', 3); return; } S.piege = 1;
  if (k === 'police') { X.Son.jouer.porte(); police([[x - 1.3, z + 5, PI], [x + 1.2, z + 4.9, PI + .3], [x + .1, z + 5.3, PI]], 'club'); p.h.play('mains', true); p.h.emote('peur'); p.yaw = 0; X.C.yaw = 0; X.toast('Elle t’a vendu à la police !', 3); G.later(2.6, () => { p.h.play('mains', false); X.finish('arret'); G.later(3.2, chasse); }); return; }
  // elle sort un pistolet : trois secondes et demie pour réagir
  naya.play('hanches', false); naya.arme = true; naya.play('pistolet', true); naya.emote('colere'); naya.yaw = atan2(p.x - naya.x, p.z - naya.z); p.h.emote('peur'); X.Son.jouer.recharge(); G.menu = 1; document.exitPointerLock?.(); const c = X.$('#urgence'); c.classList.add('on'); c.innerHTML = '<i></i><button data-u="otage">Attraper un otage</button><button data-u="mains">Lever les mains</button><button data-u="prie">La supplier</button>'; let fini = 0; const clef = e => { const i = ['Digit1', 'Digit2', 'Digit3'].indexOf(e.code); if (i >= 0) va(['otage', 'mains', 'prie'][i]); };
  const va = u => { if (fini) return; fini = 1; G.menu = 0; c.classList.remove('on'); c.innerHTML = ''; removeEventListener('keydown', clef); if (u !== 'otage') { X.Son.jouer.pistolet(1); X.C.shake = .6; p.hp = 0; naya.recoil = 1; S.piege = 0; X.finish('ko'); return; } prendOtage(); };
  c.onclick = e => { const b = e.target.closest('button'); if (b) va(b.dataset.u); }; addEventListener('keydown', clef); G.later(3.6, () => va('rien'));
}
function prendOtage() {
  let o = null, bd = 1e9; Club.C_.l.forEach((h, i) => { if (i < 2 || !h.on) return; const d = hypot(h.x - p.x, h.z - p.z); if (d < bd) { bd = d; o = h; } }); if (!o) return; S.otage = o; o.layers = {}; o.sitY = null; o.play('mains', true); o.emote('peur'); o.y = p.y; p.arme = Object.keys(X.save.armes).find(k => X.ARMES[k].cat === 'poing') || p.arme; p.h.emote('colere'); X.C.yaw = p.yaw = 0; X.C.pitch = .1; X.C.init = 0; p.x = INT.club[0]; p.z = INT.club[2] + 1.1; p.vx = p.vz = 0; naya.x = p.x - 2.1; naya.z = p.z + 2; naya.root.position.set(naya.x, naya.y, naya.z); const r = BAR.dehors.q; Voix.dire(r[3]); G.bubble(p, r[2], 3); X.toast('Tu tiens un otage. Avance vers la sortie, dans le dos de Naya !', 5); X.but('Sors du bar avec l’otage.'); for (const h of Club.C_.l) if (h !== o) { h.emote('peur'); if (h.layers.danse) { h.play('danse', false); h.play('mains', true); } }
}
export const action2 = () => S.otage ? (p.inside ? (hypot(p.x - INT.club[0], p.z - INT.club[2] - 5.4) < 1.7 ? ['Sortir avec l’otage', () => X.goOut()] : null) : ['Relâcher l’otage', relache]) : null;
/** Dehors : la police encercle, mais ne tire pas tant que l'otage est là. */
export function dehors() { const o = S.otage; if (!o) return; o.inside = null; o.on = true; const d = G.door, s = sin(d.r), c = cos(d.r); police([[-4, 6.2], [0, 8], [4, 6.2]].map(([a, b]) => [d.x + s * b + c * a, d.z + c * b - s * a, d.r + PI])); X.but('Éloigne-toi des policiers, puis relâche l’otage.'); X.toast('Ils ne tireront pas tant que tu tiens l’otage.', 4); S.dist = 0; }
function relache() { const o = S.otage; S.otage = null; o.play('mains', false); o.emote('peur', 6); o.kind = 'perso'; o.st = 'va'; const a = p.yaw + PI; o.to = [o.x - sin(a) * 18, o.z - cos(a) * 18]; o.pace2 = 5; G.later(5, () => { if (!p.inside) X.hide(o); }); chasse(); X.but(''); const q = G.humans.filter(h => h.kind === 'police' && !h.on).slice(0, 2); for (const h of q) { G.crowd.place(h, G.door.x + sin(G.door.r) * 6 + random() * 3, G.door.z + cos(G.door.r) * 6 + random() * 3); h.st = 'attaque'; h.arme = true; h.cd = 2.5; } p.heat = 70; p.alert = 3; p.seen = 0; G.copDelay = 2; X.toast('Otage libre. Fuis !', 3); S.piege = 0; G.fait('bar'); }
export function abandon() { if (S.otage) { S.otage.play('mains', false); X.hide(S.otage); S.otage = null; } chasse(); S.piege = 0; const c = X.$('#urgence'); c.classList.remove('on'); boutons([]); }
export function vie(dt) { const o = S.otage; if (naya?.on && naya.arme && !G.dial) { naya.yaw = atan2(p.x - naya.x, p.z - naya.z); naya.root.rotation.y = naya.yaw; } if (!o) return; if (p.ko) return abandon(); const s = sin(p.yaw), c = cos(p.yaw); o.x = p.x + s * .42 + c * .10; o.z = p.z + c * .42 - s * .10; o.y = p.y; o.yaw = p.yaw; o.vx = o.vz = 0; o.st = 'pose'; o.root.position.set(o.x, o.y, o.z); o.root.rotation.set(0, o.yaw, 0); o.speed = p.speed; for (const h of flics) if (h.on && !h.inside) { h.yaw = atan2(p.x - h.x, p.z - h.z); h.root.rotation.y = h.yaw; } if (p.veh || !p.inside && hypot(p.x - G.door.x, p.z - G.door.z) > 34) relache(); }
export { floorY, volume };
