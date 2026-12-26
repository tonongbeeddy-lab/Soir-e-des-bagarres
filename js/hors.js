// Jouer sans internet : télécharge tout le jeu une seule fois sur l'appareil, puis le garde à jour. tools/sw.js sert cette copie quand le réseau manque.
// hors-ligne.json (fait par tools/site.mjs) donne la version et la liste des fichiers ; sans lui (essais, artéfact), le bouton n'apparaît pas.
import CFG from './compte-config.js';
import { menage } from './charge.js';
const $ = s => document.querySelector(s), COPIE = 'gangster-hors', ACTIF = '__actif', url = c => new URL(c, document.baseURI).href;
const lit = k => { try { return JSON.parse(localStorage.getItem('gib_' + k)); } catch { return null; } }, ecrit = (k, v) => { try { v == null ? localStorage.removeItem('gib_' + k) : localStorage.setItem('gib_' + k, JSON.stringify(v)); } catch { } };
const possible = !!CFG && 'serviceWorker' in navigator && 'caches' in window && isSecureContext, IOS = /iPhone|iPad|iPod/.test(navigator.userAgent) || navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1, icone = () => matchMedia('(display-mode: standalone),(display-mode: fullscreen)').matches || navigator.standalone;
const E = { etat: 'vide', part: 0, mo: 0, faute: '' }; let invite = null;
/** La copie est-elle complète sur cet appareil ? */
export const pret = () => possible && !!lit('hors');
/** Internet répond-il vraiment ? (le téléphone peut se croire connecté) */
export async function reseau() { if (!navigator.onLine) return false; try { return (await fetch(url('hors-ligne.json') + '?t=' + Date.now(), { cache: 'no-store', signal: AbortSignal.timeout(5000) })).ok; } catch { return false; } }
/** Le téléchargement tourne à côté du jeu (js/hors-copie.js) : l'image reste fluide et la copie ne ralentit pas. */
const telecharge = discret => new Promise((ok, no) => {
  const w = new Worker(url('js/hors-copie.js')); w.onerror = () => { w.terminate(); no(Error('copie')); };
  w.onmessage = async ({ data: d }) => { if (d.part != null) { E.part = d.part; return dessine(); } w.terminate(); if (d.faute) return no(Object.assign(Error(d.faute), { place: d.place })); ecrit('hors', d.version); await menage(1); ok(); }; w.postMessage({ base: url('./'), discret });
});
/** Premier téléchargement, ou mise à jour discrète quand une nouvelle version est en ligne. */
async function lance(discret) {
  if (E.etat === 'cours') return; E.etat = 'cours'; E.discret = discret; E.faute = ''; dessine();
  try { if (!discret) navigator.storage?.persist?.().catch(() => { }); await navigator.serviceWorker.register(url('sw.js'), { scope: url('./') }); await telecharge(discret); E.etat = 'pret'; if (!discret) fiche(); }
  catch (e) { console.warn('Copie hors ligne :', e); E.etat = pret() ? 'pret' : 'vide'; if (!discret) E.faute = e.place ? 'Pas assez de place sur le téléphone. Libère environ 60 Mo, puis réessaie.' : 'Téléchargement coupé. Touche le bouton pour reprendre où il s’est arrêté.'; }
  dessine();
}
// ------------------------------------------------------------------ bouton de l'accueil et mode d'emploi
let boite, bt; const txt = (n, s) => { if (n.textContent !== s) n.textContent = s; };
function dessine() {
  if (!boite) return; const p = Math.floor(E.part * 100), c = E.etat === 'cours' && !E.discret; boite.dataset.etat = c ? 'cours' : E.etat === 'vide' ? 'vide' : 'pret'; bt.style.setProperty('--p', c ? E.part : 0); bt.disabled = c;
  txt(bt.querySelector('b'), c ? `Téléchargement ${p} %` : E.etat === 'vide' ? 'Jouer sans internet' : 'Prêt sans internet'); txt(bt.querySelector('span'), E.faute || (c ? 'Garde le jeu ouvert. Tu peux déjà jouer.' : E.etat === 'vide' ? `Télécharge le jeu une fois (environ ${E.mo} Mo)` : 'Le jeu est sur ton téléphone'));
}
/** Explique comment ouvrir le jeu sans internet. */
function fiche() {
  const f = $('#horsfiche'), s = icone() ? '<li>Ferme le jeu quand tu veux.</li><li>Rouvre-le avec son icône, même en mode avion.</li>' : IOS ? '<li>Garde l’adresse du jeu dans tes favoris.</li><li>Rouvre-la dans Safari, même en mode avion.</li><li>Joue au moins une fois par semaine, sinon Safari efface le jeu et il faut le retélécharger.</li>' : invite ? '<li>Touche « Mettre l’icône » juste en dessous.</li><li>Ouvre le jeu avec cette icône, même en mode avion.</li>' : '<li>Ouvre le menu du navigateur (les trois points).</li><li>Choisis « Ajouter à l’écran d’accueil ».</li><li>Ouvre le jeu avec cette icône, même en mode avion.</li>';
  f.innerHTML = `<div><h2>Le jeu est prêt sans internet</h2><ol>${s}</ol><p>Balade, Nouveau Cotonou, Missions et Course marchent sans internet, avec toutes les villes et l’espace. L’Histoire demande une connexion.</p><nav>${invite && !IOS ? '<button class="ok" data-icone>Mettre l’icône</button>' : ''}<button data-non>Fermer</button></nav></div>`; f.hidden = false;
  f.onclick = async e => { if (e.target.closest('[data-icone]')) { const i = invite; invite = null; f.hidden = true; i?.prompt(); } else if (e.target === f || e.target.closest('[data-non]')) f.hidden = true; };
}
addEventListener('beforeinstallprompt', e => { e.preventDefault(); invite = e; });
/** Prévient dans le menu qu'un mode demande internet. Rend vrai si le mode peut partir. */
export async function permis(mode) { if (mode !== 'histoire' || !pret() && navigator.onLine || await reseau()) return true; const n = $('#horsnote'); n.textContent = 'L’Histoire demande internet. Joue en Balade, Missions ou Course en attendant.'; n.hidden = false; clearTimeout(permis.t); permis.t = setTimeout(() => { n.hidden = true; }, 5000); return false; }
async function demarre() {
  // sur iPhone, pas de fiche d'installation : l'icône garde l'ouverture dans Safari, où la connexion Google est sûre
  boite = $('#hors'); if (!possible || !boite) return; if (!IOS) { const m = document.createElement('link'); m.rel = 'manifest'; m.href = 'jeu.webmanifest'; document.head.append(m); } bt = boite.querySelector('button'); E.etat = pret() ? 'pret' : 'vide';
  let l = null; try { const r = await fetch(url('hors-ligne.json') + '?t=' + Date.now(), { cache: 'no-store', signal: AbortSignal.timeout(8000) }); if (r.ok) l = await r.json(); } catch { }
  if (l) E.mo = l.mo; else if (!pret()) return; boite.hidden = false; dessine(); bt.onclick = () => E.etat === 'pret' ? fiche() : lance();
  if (pret() && !await (await caches.open(COPIE)).match(url(ACTIF))) { ecrit('hors', null); E.etat = 'vide'; dessine(); } // le navigateur a effacé la copie
  if (pret() && l) { navigator.serviceWorker.register(url('sw.js'), { scope: url('./') }).catch(() => { }); if (l.version !== lit('hors')) { while (document.body.classList.contains('charge')) await new Promise(r => setTimeout(r, 1000)); await new Promise(r => setTimeout(r, 15e3)); lance(1); } }
}
demarre();
