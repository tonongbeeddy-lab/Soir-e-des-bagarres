// Voix enregistrées par le joueur : voix/liste.json donne, pour chaque numéro de réplique, le fichier et sa durée.
let liste = {}, cours = null, vol = 1;
export async function charge() { try { const r = await fetch('voix/liste.json'); if (r.ok) liste = await r.json(); } catch { } }
export const volume = v => { vol = v; if (cours) cours.volume = Math.min(1, v); };
export function tais() { if (cours) { cours.pause(); cours = null; } }
/** Joue la voix et rend sa durée en secondes, ou 0 si elle n'existe pas. */
export function dire(id) { tais(); const v = id && liste[id]; if (!v) return 0; const a = cours = new Audio('voix/' + v[0]); a.volume = Math.min(1, vol * 1.15); a.play().catch(() => { }); return v[1]; }
