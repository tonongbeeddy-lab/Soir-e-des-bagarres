// Page du créateur : les règles Firestore décident seules qui a le droit de lire ces chiffres.
import CFG from './compte-config.js';
import { ouvre, connecte, erreur, interne, jourBenin } from './compte.js';
const $ = s => document.querySelector(s), PAGE = 50, LIGNE = 4 * 60e3, nf = new Intl.NumberFormat('fr-FR'), N = n => nf.format(Math.round(n));
const fait = (t, txt, cl) => { const e = document.createElement(t); if (txt != null) e.textContent = txt; if (cl) e.className = cl; return e; };
export const duree = s => { const m = Math.round(s / 60); return s > 0 && s < 60 ? 'moins d’1 min' : m < 60 ? `${m} min` : `${N(Math.floor(m / 60))} h ${String(m % 60).padStart(2, '0')}`; };
const quand = t => { if (!t) return ''; const d = t.toDate(), j = jourBenin(+d), h = d.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit', timeZone: 'Africa/Porto-Novo' }); return j === jourBenin() ? `aujourd’hui à ${h}` : j === jourBenin(Date.now() - 864e5) ? `hier à ${h}` : `le ${d.toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Africa/Porto-Novo' })}`; };
const MODE = { histoire: 'Histoire', missions: 'Missions', balade: 'Balade', course: 'Course' };
let F, db, nbj = 14, tri = 'derniere', liste = [], suite = null, tour = 0;

const agrege = async (q, champ) => (await F.getAggregate(q, { r: champ ? F.sum(champ) : F.count() })).data().r || 0;
async function chiffres() {
  const J = F.collection(db, 'joueurs'), A = F.collection(db, 'jours', jourBenin(), 'joueurs');
  const [ligne, inscrits, visites, temps, aj, av] = await Promise.all([agrege(F.query(J, F.where('derniere', '>', new Date(Date.now() - LIGNE)))), agrege(J), agrege(J, 'visites'), agrege(J, 'secondes'), agrege(A), agrege(A, 'visites')]);
  const tuile = (v, l, s, cl) => { const d = fait('div'); d.append(fait('b', v), fait('span', l, cl)); if (s) d.append(fait('small', s)); return d; };
  $('#chiffres').replaceChildren(tuile(N(ligne), 'En train de jouer', '', 'vif'), tuile(N(inscrits), inscrits > 1 ? 'Joueurs' : 'Joueur', `${N(aj)} aujourd’hui`), tuile(N(visites), visites > 1 ? 'Visites' : 'Visite', `${N(av)} aujourd’hui`), tuile(duree(temps), 'Temps joué au total'), tuile(duree(visites ? temps / visites : 0), 'Durée moyenne d’une visite'));
}
const rond = m => { if (m <= 4) return 4; const p = 10 ** Math.floor(Math.log10(m)); return [1, 2, 3, 4, 5, 6, 8, 10].map(k => k * p).find(k => k >= m && k % 2 === 0); };
function barres(titre, L, val, dit) {
  const W = 480, H = 190, g = 44, b = 24, h = 10, max = rond(Math.max(...L.map(val))), pas = (W - g) / L.length, w = Math.min(24, pas - 2), y = v => H - b - v / max * (H - b - h), S = (t, a, txt) => { const e = document.createElementNS('http://www.w3.org/2000/svg', t); for (const k in a) e.setAttribute(k, a[k]); if (txt != null) e.textContent = txt; return e; };
  const s = S('svg', { viewBox: `0 0 ${W} ${H}`, role: 'group', 'aria-label': titre }); for (const v of [0, max / 2, max]) s.append(S('line', { x1: g, x2: W, y1: y(v), y2: y(v) }), S('text', { x: g - 8, y: y(v) + 5, 'text-anchor': 'end' }, N(v)));
  const saut = Math.ceil(L.length / 7); L.forEach((d, i) => { const x = g + pas * i + (pas - w) / 2, v = val(d), top = y(v), r = Math.min(4, w / 2, H - b - top), G = S('g', { class: 'barre', tabindex: 0, role: 'img', 'aria-label': `${d.nom} : ${dit(d)}` }); if (v > 0) G.append(S('path', { d: `M${x} ${H - b}V${top + r}q0 ${-r} ${r} ${-r}h${w - 2 * r}q${r} 0 ${r} ${r}V${H - b}z` })); G.append(S('rect', { x: g + pas * i, y: h, width: pas, height: H - b - h }));
    const montre = () => { const q = $('#bulle'), c = G.getBoundingClientRect(); q.replaceChildren(fait('b', dit(d)), fait('span', d.nom)); q.hidden = false; q.style.left = Math.max(8, Math.min(innerWidth - q.offsetWidth - 8, c.left + c.width / 2 - q.offsetWidth / 2)) + 'px'; q.style.top = Math.max(8, c.top - q.offsetHeight - 4) + 'px'; }, cache = () => { $('#bulle').hidden = true; }; G.addEventListener('pointerenter', montre); G.addEventListener('focus', montre); G.addEventListener('pointerleave', cache); G.addEventListener('blur', cache); s.append(G);
    if ((L.length - 1 - i) % saut === 0) s.append(S('text', { x: Math.min(W - 14, x + w / 2), y: H - 5, 'text-anchor': 'middle' }, d.court)); });
  const f = fait('div'); f.append(fait('h3', titre), s); return f;
}
async function jours() {
  const t0 = ++tour, L = Array.from({ length: nbj }, (_, i) => { const t = Date.now() - (nbj - 1 - i) * 864e5, j = jourBenin(t), d = new Date(j + 'T12:00:00Z'); return { j, nom: d.toLocaleDateString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long', timeZone: 'UTC' }), court: d.toLocaleDateString('fr-FR', { day: 'numeric', month: 'numeric', timeZone: 'UTC' }) }; });
  for (const b of $('#periode').children) b.classList.toggle('sel', +b.dataset.j === nbj);
  await Promise.all(L.map(async d => { const c = F.collection(db, 'jours', d.j, 'joueurs'); [d.n, d.v, d.s] = await Promise.all([agrege(c), agrege(c, 'visites'), agrege(c, 'secondes')]); })); if (t0 !== tour) return;
  $('#graphes').replaceChildren(barres('Joueurs différents', L, d => d.n, d => `${N(d.n)} joueur${d.n > 1 ? 's' : ''}`), barres('Minutes jouées', L, d => d.s / 60, d => duree(d.s)));
  $('#jours tbody').replaceChildren(...L.slice().reverse().map(d => { const r = fait('tr'); r.append(fait('td', d.nom), fait('td', N(d.n)), fait('td', N(d.v)), fait('td', duree(d.s))); return r; }));
}
function montre() {
  const c = $('#cherche').value.trim().toLowerCase(), L = liste.filter(j => !c || `${j.nom} ${j.email}`.toLowerCase().includes(c));
  $('#liste').replaceChildren(...L.map(j => { const l = fait('li'), v = j.visites || 0; l.append(fait('b', j.nom), fait('span', duree(j.secondes || 0), 't'), fait('span', j.email, 'm'), fait('span', `${N(v)} visite${v > 1 ? 's' : ''}`, 'v'), fait('span', [`Vu ${quand(j.derniere)}`, `inscrit ${quand(j.premiere)}`, MODE[j.mode] && MODE[j.mode] + (j.chapitre ? `, chapitre ${j.chapitre}` : ''), j.appareil].filter(Boolean).join(' · '), 'd')); return l; }));
  $('#vide').textContent = L.length ? '' : !liste.length ? 'Personne n’a encore joué. Les joueurs apparaîtront ici dès leur première connexion.' : suite ? 'Aucun résultat parmi les joueurs affichés. Touche « Voir plus de joueurs » pour chercher plus loin.' : 'Aucun joueur ne correspond à cette recherche.'; $('#plus').hidden = !suite;
}
async function joueurs(plus) {
  for (const b of $('#tri').children) b.classList.toggle('sel', b.dataset.t === tri); const t = tri, s = await F.getDocs(F.query(F.collection(db, 'joueurs'), F.orderBy(t, 'desc'), ...(plus && suite ? [F.startAfter(suite)] : []), F.limit(PAGE))); if (t !== tri) return;
  const n = s.docs.map(d => d.data()); liste = plus ? liste.concat(n) : n; suite = n.length === PAGE ? s.docs.at(-1) : null; montre();
}
const porte = (m, b) => { $('#tableau').hidden = $('#refaire').hidden = true; $('#porte').hidden = false; $('#maj').textContent = ''; $('#message').textContent = m; $('#entrer').hidden = !b; if (b) $('#entrer').textContent = b; };
const garde = f => async (...a) => { try { await f(...a); } catch (e) { console.warn(e); $('#maj').textContent = 'Lecture impossible. Vérifie ta connexion, puis touche Actualiser.'; } };
async function tout(u) {
  try { await Promise.all([chiffres(), jours(), joueurs()]); } catch (e) { console.warn(e); if (e.code === 'permission-denied') return porte(`Le compte ${u.email} n’est pas le compte admin. Connecte-toi avec l’autre compte.`, 'Changer de compte'); if ($('#tableau').hidden) return porte(e.code === 'resource-exhausted' ? 'La limite gratuite du jour est atteinte. Les chiffres reviendront demain.' : 'Les chiffres n’ont pas pu être lus. Vérifie ta connexion, puis recharge la page.'); throw e; }
  $('#porte').hidden = true; $('#tableau').hidden = $('#refaire').hidden = false; $('#maj').textContent = 'Mis à jour à ' + new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
}
async function demarre() {
  if (!CFG) return porte('Les comptes ne sont pas activés dans cette version du jeu.'); if (interne()) return porte('Google ne permet pas la connexion dans cette application. Ouvre cette page dans Chrome ou Safari.');
  let auth; ({ F, auth, db } = await ouvre(CFG)); let moi = null;
  F.onAuthStateChanged(auth, u => { moi = u; $('#sortir').hidden = !u; if (!u) return porte('Connecte-toi avec ton compte admin pour voir tes joueurs.', 'Se connecter avec Google'); porte('Lecture des chiffres'); garde(tout)(u); });
  $('#entrer').onclick = async () => { $('#entrer').disabled = true; try { await connecte(); } catch (e) { console.warn(e.code || e); $('#message').textContent = erreur(e) || 'Connecte-toi avec ton compte admin pour voir tes joueurs.'; } $('#entrer').disabled = false; };
  $('#sortir').onclick = () => F.signOut(auth); $('#refaire').onclick = garde(() => tout(moi)); $('#cherche').oninput = montre; $('#plus').onclick = garde(() => joueurs(true));
  $('#periode').onclick = garde(async e => { const j = +e.target.dataset.j; if (j && j !== nbj) { nbj = j; await jours(); } }); $('#tri').onclick = garde(async e => { const t = e.target.dataset.t; if (t && t !== tri) { tri = t; await joueurs(); } });
}
demarre();
