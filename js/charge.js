// Téléchargement des fichiers du démarrage : tout part dès l'ouverture de la page, l'avancement est compté en octets,
// (d'abord ce qui sert à l'accueil, le reste quand js/jeu.js le demande) et une copie reste sur l'appareil pour que les visites suivantes démarrent sans rien retélécharger.
import POIDS from './poids.js';
const NOM = 'gangster-assets', somme = k => Object.values(POIDS).reduce((s, v) => s + ((v[2] || 0) === k ? v[0] : 0), 0), total = somme(0), apres = somme(1), enCours = new Map(); let lu = 0, luApres = 0, reste = false, coffre;
const ouvreCoffre = () => coffre ||= (async () => { try { return await caches.open(NOM); } catch { return null; } })(), cle = f => new URL(`assets/${f}?v=${POIDS[f][1]}`, location.href).href;
let haut = 0;
/** Avancement affiché, de 0 à 1 : la balle glisse jusque-là en « duree » secondes, même si le jeu est occupé à autre chose. */
export function barre(x, duree = .45) { const t = document.querySelector('#tir'); if (!t || x < haut) return; haut = x; t.style.setProperty('--dur', duree + 's'); t.style.setProperty('--p', x); const n = Math.round(x * 100); t.querySelector('#pct').textContent = n + ' %'; t.setAttribute('aria-valuenow', n); if (x >= 1) t.classList.add('fini'); }
const plus = (n, f) => { if (POIDS[f][2] === 2) return; if (POIDS[f][2]) { luApres += n; if (reste) barre(.9 * Math.min(1, luApres / apres)); } else { lu += n; barre(.8 * Math.min(1, lu / total)); } };
/** Remet la balle en route pour la fin du téléchargement, quand on lance une partie avant qu'elle soit arrivée. */
export function reprise() { reste = true; haut = 0; document.querySelector('#tir').classList.remove('fini'); barre(.9 * Math.min(1, luApres / apres), .1); }
async function telecharge(f) {
  const [poids] = POIDS[f]; for (let essai = 0; ; essai++) {
    let n = 0; try {
      const r = await fetch('assets/' + f, essai ? { cache: 'reload' } : {}); if (!r.ok) throw Error(f + ' : ' + r.status); if (!r.body) { const b = await r.blob(); plus(poids, f); return b; }
      const L = [], l = r.body.getReader(); for (; ;) { const { done, value } = await l.read(); if (done) break; L.push(value); n += value.length; plus(value.length, f); } if (n !== poids) console.warn('taille inattendue', f, n, poids); return new Blob(L, { type: r.headers.get('Content-Type') || '' });
    } catch (e) { plus(-n, f); if (essai === 4) throw e; await new Promise(r => setTimeout(r, 600 * 2 ** essai)); } // réseau coupé un instant : on reprend
  }
}
/** Rend le fichier de assets/ sous forme de Blob (une seule fois : il n'est pas gardé en mémoire). */
export function lis(f) { const q = enCours.get(f) || prend(f); enCours.delete(f); return q; }
async function prend(f) {
  const c = await ouvreCoffre(); if (c) try { const r = await c.match(cle(f)); if (r) { const b = await r.blob(); if (b.size === POIDS[f][0]) { plus(b.size, f); return b; } } } catch { }
  const b = await telecharge(f); if (c) c.put(cle(f), new Response(b)).catch(() => { }); return b;
}
/** Oublie les copies des anciennes versions. Si le jeu est gardé pour jouer sans internet, js/hors.js s'en charge (force) une fois sa copie à jour. */
export async function menage(force) { try { if (!force && localStorage.getItem('gib_hors')) return; } catch { } const c = await ouvreCoffre(); if (!c) return; try { const bons = new Set(Object.keys(POIDS).map(cle)); for (const r of await c.keys()) if (!bons.has(r.url)) await c.delete(r); } catch { } }
export const image = async f => { const u = URL.createObjectURL(await lis(f)), i = new Image(); try { await new Promise((ok, no) => { i.onload = ok; i.onerror = () => no(Error('image ' + f)); i.src = u; }); return i; } finally { URL.revokeObjectURL(u); } };
for (const f in POIDS) if (!POIDS[f][2]) { const q = prend(f); q.catch(() => { }); enCours.set(f, q); }
