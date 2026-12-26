// Compte Google et temps de jeu. Sans réglages Firebase (compte-config.js vide), rien n'est chargé ni enregistré.
import CFG from './compte-config.js';
const $ = s => document.querySelector(s), LOT = 120, PLAFOND = 300, NOUVELLE = 30 * 60e3; // envoi toutes les 2 min ; une visite recommence après 30 min d'absence
const lit = k => { try { return JSON.parse(localStorage.getItem('gib_' + k)); } catch { return null; } }, ecrit = (k, v) => { try { localStorage.setItem('gib_' + k, JSON.stringify(v)); } catch { } };
let F, auth, db, moi = null, etat = () => ({}), sec = 0, vu = 0, fiche = null, envoi = null, prochain = 0, local = null; // local : dernier compte connu, pour jouer sans internet
export const suivi = f => { etat = f; };

export async function ouvre(cfg = CFG) {
  F = await import('../vendor/firebase.min.js'); const app = F.initializeApp(cfg); auth = F.getAuth(app); db = F.getFirestore(app); auth.languageCode = 'fr';
  if (cfg.emulateur) { F.connectAuthEmulator(auth, 'http://127.0.0.1:9099', { disableWarnings: true }); F.connectFirestoreEmulator(db, '127.0.0.1', 8085); }
  return { F, auth, db };
}
export const jourBenin = (t = Date.now()) => new Date(t + 3600e3).toISOString().slice(0, 10); // Cotonou : UTC+1 toute l'année
export const connecte = () => { const g = new F.GoogleAuthProvider(); g.setCustomParameters({ prompt: 'select_account' }); return F.signInWithPopup(auth, g); };
export const erreur = e => ({ 'auth/popup-closed-by-user': '', 'auth/cancelled-popup-request': '', 'auth/user-cancelled': '', 'auth/popup-blocked': 'Ton navigateur a bloqué la fenêtre Google. Autorise les fenêtres pop-up, puis réessaie.', 'auth/network-request-failed': 'Pas de connexion internet. Vérifie ton réseau, puis réessaie.', 'auth/unauthorized-domain': 'Cette adresse n’est pas encore autorisée dans Firebase (Authentication, Paramètres, Domaines autorisés).', 'auth/operation-not-allowed': 'La connexion Google n’est pas encore activée dans Firebase.' })[e.code] ?? 'La connexion n’a pas marché. Réessaie dans un instant.';
// Google refuse la connexion dans les navigateurs internes (Facebook, TikTok, Instagram…) : on propose le vrai navigateur.
export const interne = (ua = navigator.userAgent) => /FBAN|FBAV|FB_IAB|Instagram|TikTok|musical_ly|Bytedance|Snapchat|Line\/|; wv\)/i.test(ua) || /iPhone|iPod/.test(ua) && !/Safari\//.test(ua) && !navigator.standalone;

async function envoie() {
  if (!navigator.onLine) return;
  if (!moi || envoi) return envoi; const u = moi, n = Math.min(PLAFOND, Math.floor(sec));
  return envoi = (async () => {
    try {
      const ref = F.doc(db, 'joueurs', u.uid); if (!fiche) { const s = await F.getDoc(ref); fiche = { neuf: !s.exists(), der: s.exists() ? s.data().derniere?.toMillis() || 0 : 0 }; }
      const visite = fiche.neuf || Date.now() - fiche.der > NOUVELLE ? 1 : 0, e = etat(), t = F.serverTimestamp(), c = { derniere: t, visites: F.increment(visite), secondes: F.increment(n) }, b = F.writeBatch(db);
      b.set(ref, { ...c, nom: (u.displayName || 'Sans nom').slice(0, 100), email: u.email, appareil: matchMedia('(pointer:coarse)').matches ? 'téléphone' : 'ordinateur', ...(fiche.neuf ? { premiere: t, mode: '', chapitre: 0 } : {}), ...(n ? { mode: e.mode || '', chapitre: e.chapitre | 0 } : {}) }, { merge: true });
      b.set(F.doc(db, 'jours', jourBenin(), 'joueurs', u.uid), c, { merge: true }); await b.commit(); if (u !== moi) return; sec -= n; garde(); fiche = { neuf: false, der: Date.now() }; prochain = sec >= LOT ? Date.now() + 3000 : 0;
    } catch (x) { console.warn('Temps de jeu non enregistré, nouvel essai dans une minute.', x.code || x); fiche = null; prochain = Date.now() + 60e3; } finally { envoi = null; }
  })();
}
/** Le temps joué sans internet reste sur l'appareil, rangé par compte, et part dès que le réseau revient. */
const garde = () => { const c = lit('compte'); if (c?.uid) ecrit('temps', { ...lit('temps'), [c.uid]: Math.floor(sec) }); };
function bat() { const t = performance.now(), d = Math.min(2, (t - vu) / 1000); vu = t; if (!moi && !local || document.hidden) return; if (etat().actif) { const a = Math.floor(sec / 10); sec += d; if (Math.floor(sec / 10) !== a) garde(); } if (moi && navigator.onLine && sec >= LOT && Date.now() > prochain) envoie(); }

async function demarre() {
  let battu = false;
  const b = document.body, box = $('#connexion'), bt = $('#google'), msg = $('#cnx-msg'), qui = $('#quiest'); b.classList.add('sanscompte'); box.hidden = false;
  if (interne()) { msg.textContent = 'Google ne permet pas la connexion dans cette application. Ouvre le jeu dans Chrome ou Safari.'; if (/Android/.test(navigator.userAgent)) { bt.lastChild.textContent = 'Ouvrir dans Chrome'; bt.onclick = () => { location.href = `intent://${location.host}${location.pathname}#Intent;scheme=https;package=com.android.chrome;end`; }; } else { msg.textContent = 'Google ne permet pas la connexion dans cette application. Copie le lien, ouvre Safari, puis colle le lien en haut.'; bt.lastChild.textContent = 'Copier le lien'; bt.onclick = async () => { const l = location.origin + location.pathname; try { await navigator.clipboard.writeText(l); bt.lastChild.textContent = 'Lien copié'; } catch { msg.textContent = 'Ouvre Safari et écris cette adresse : ' + l; } }; } return; }
  const entre = nom => { b.classList.remove('sanscompte'); box.hidden = true; qui.hidden = false; $('#quinom').textContent = nom; };
  // sans internet, le dernier compte connecté sur cet appareil suffit : on n'attend pas Google
  const c = lit('compte'); if (c && lit('hors')) { const ouvreLocal = () => { if (moi || local) return; local = c; sec = lit('temps')?.[c.uid] || 0; vu = performance.now(); entre(c.nom); }; navigator.onLine ? setTimeout(ouvreLocal, 4000) : ouvreLocal(); setInterval(bat, 1000); battu = true; }
  bt.disabled = true; try { await ouvre(); } catch (e) { console.error(e); msg.textContent = 'La connexion n’a pas pu se charger. Recharge la page.'; return; }
  bt.onclick = async () => { bt.disabled = true; msg.textContent = ''; try { await connecte(); } catch (e) { console.warn(e.code || e); msg.textContent = erreur(e); } bt.disabled = false; };
  F.onAuthStateChanged(auth, u => { bt.disabled = false; if (!u && local && !navigator.onLine) return; moi = u; fiche = null; prochain = 0; if (u) { if (local?.uid !== u.uid) sec = lit('temps')?.[u.uid] || 0; ecrit('compte', { uid: u.uid, nom: u.displayName || u.email }); entre(u.displayName || u.email); envoie(); } else { sec = 0; ecrit('compte', null); b.classList.add('sanscompte'); box.hidden = false; qui.hidden = true; } local = null; });
  $('#sortir').onclick = async () => { if (!navigator.onLine) { $('#quinom').textContent = 'internet est nécessaire pour changer de compte'; return; } await envoie(); F.signOut(auth); };
  vu = performance.now(); if (!battu) setInterval(bat, 1000); document.addEventListener('visibilitychange', () => { if (document.hidden) { garde(); if (moi && navigator.onLine && sec >= 5) envoie(); } });
}
if (CFG && document.querySelector('#connexion')) demarre();
