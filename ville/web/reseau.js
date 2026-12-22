// Jeu en ligne. Firebase (compte Google + base temps réel) si config.js est rempli ;
// ?local=1 relie plusieurs onglets du même navigateur, pour essayer sans serveur.
import { FIREBASE } from './config.js';
const V = 'https://www.gstatic.com/firebasejs/10.12.2/';
export class Reseau {
  constructor() { this.actif = false; this.mode = new URLSearchParams(location.search).has('local') ? 'local' : FIREBASE.apiKey ? 'google' : null; this.dernier = 0; }
  async connecter() { // renvoie le prénom du joueur
    if (this.mode === 'local') { this.id = 'o' + Math.random().toString(36).slice(2, 9); this.canal = new BroadcastChannel('lagune'); this.canal.onmessage = e => { const m = e.data; if (m.a && m.a !== this.id) return; this.#recu(m); }; addEventListener('pagehide', () => this.canal.postMessage({ k: 'depart', id: this.id })); return null; }
    const [A, U, D] = await Promise.all(['app', 'auth', 'database'].map(m => import(`${V}firebase-${m}.js`))); this.D = D;
    const app = A.initializeApp(FIREBASE), au = U.getAuth(app); au.languageCode = 'fr'; const r = await U.signInWithPopup(au, new U.GoogleAuthProvider());
    this.id = r.user.uid; this.db = D.getDatabase(app); return (r.user.displayName || 'Joueur').split(' ')[0];
  }
  async entrer() {
    this.actif = true; if (this.canal) return; const D = this.D, r = D.ref(this.db, 'joueurs/' + this.id); this.moi = r; await D.onDisconnect(r).remove();
    const tous = D.ref(this.db, 'joueurs'), f = s => { if (s.key !== this.id) this.#recu({ k: 'etat', id: s.key, d: s.val() }); }; D.onChildAdded(tous, f); D.onChildChanged(tous, f); D.onChildRemoved(tous, s => this.#recu({ k: 'depart', id: s.key }));
    const bu = D.ref(this.db, 'bulles'), vu = {}, g = s => { const v = s.val(); if (s.key !== this.id && v && vu[s.key] !== v.t && Date.now() - v.t < 9000) { vu[s.key] = v.t; this.#recu({ k: 'bulle', id: s.key, d: v.m }); } }; D.onChildAdded(bu, g); D.onChildChanged(bu, g);
    D.onChildAdded(D.ref(this.db, 'coups/' + this.id), s => { this.#recu({ k: 'coup', id: s.val().de, d: s.val().d }); D.remove(s.ref); });
  }
  #recu(m) { if (this.actif) this['sur_' + m.k]?.(m.id, m.d); }
  etat(d, t) { if (!this.actif || t - this.dernier < .12) return; this.dernier = t; if (this.canal) this.canal.postMessage({ k: 'etat', id: this.id, d }); else this.D.set(this.moi, d).catch(() => {}); }
  bulle(m) { if (!this.actif) return; if (this.canal) this.canal.postMessage({ k: 'bulle', id: this.id, d: m }); else this.D.set(this.D.ref(this.db, 'bulles/' + this.id), { m, t: Date.now() }).catch(() => {}); }
  coup(id, d) { if (!this.actif) return; if (this.canal) this.canal.postMessage({ k: 'coup', id: this.id, a: id, d }); else this.D.push(this.D.ref(this.db, 'coups/' + id), { de: this.id, d }).catch(() => {}); }
}
