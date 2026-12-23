// Voix enregistrées par le joueur : voix/liste.json donne, pour chaque numéro de réplique, le fichier et sa durée.
import { baisse } from './son.js';
let liste = {}, cles = [], cours = null, vol = 1; const cache = new Map();
export async function charge() { try { const r = await fetch('voix/liste.json'); if (r.ok) { liste = await r.json(); cles = Object.keys(liste).sort(); } } catch { } }
export const volume = v => { vol = v; if (cours) cours.volume = Math.min(1, v); };
export function tais() { if (cours) { cours.pause(); cours = null; baisse(false); } }
// Chaque voix est chargée d'avance avec les trois suivantes, pour partir sans retard même en 4G
function prend(id) { let a = cache.get(id); if (!a) { a = new Audio('voix/' + liste[id][0]); a.preload = 'auto'; a.onended = () => { if (cours === a) tais(); }; cache.set(id, a); if (cache.size > 24) { const k = cache.keys().next().value; if (cache.get(k) !== cours) cache.delete(k); } } return a; }
/** Joue la voix et rend sa durée en secondes, ou 0 si elle n'existe pas. La musique baisse pendant qu'elle parle. */
export function dire(id) { tais(); const v = id && liste[id]; if (!v) return 0; const a = cours = prend(id); a.currentTime = 0; a.volume = Math.min(1, vol * 1.15); a.play().then(() => { if (cours === a) baisse(true); }).catch(() => { }); const i = cles.indexOf(id); for (let k = 1; k < 4; k++) if (cles[i + k]) prend(cles[i + k]); return v[1]; }
