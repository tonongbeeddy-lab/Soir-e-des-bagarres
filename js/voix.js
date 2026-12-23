// Voix enregistrées par le joueur : voix/liste.json donne, pour chaque numéro de réplique, le fichier et sa durée.
// Elles sont lues par fetch puis jouées dans le même circuit que les bruitages : une balise <audio> serait bloquée sur certaines pages (claude.ai) et sur iPhone.
import { baisse, circuit } from './son.js';
let liste = {}, cours = null, vol = 1, gain = null; const octets = new Map(), sons = new Map();
const lit = id => { let q = octets.get(id); if (!q) { q = fetch('voix/' + liste[id][0]).then(r => { if (!r.ok) throw Error('voix ' + id + ' : ' + r.status); return r.arrayBuffer(); }); q.catch(() => octets.delete(id)); octets.set(id, q); } return q; };
const rang = k => k[0] === 'i' ? 0 : k[0] === 'g' ? 1 : 2;
/** Charge la liste, puis toutes les voix en tâche de fond (environ 2 Mo), l'ouverture (i) et les bandits (g) d'abord : aucune ne part en retard. */
export async function charge() {
  try { const r = await fetch('voix/liste.json'); if (!r.ok) return; liste = await r.json(); } catch { return; }
  const file = Object.keys(liste).sort((a, b) => rang(a) - rang(b) || (a < b ? -1 : 1)), suite = async () => { for (let id; id = file.shift();) await lit(id).catch(() => { }); }; suite(); suite(); suite();
}
const decode = async (id, A) => { let b = sons.get(id); if (!b) { b = await A.decodeAudioData((await lit(id)).slice(0)); sons.set(id, b); if (sons.size > 12) sons.delete(sons.keys().next().value); } return b; };
export const volume = v => { vol = v; if (gain) gain.gain.value = v * 1.5; };
export function tais() { if (!cours) return; const c = cours; cours = null; try { c.s?.stop(); } catch { } baisse(false); }
/** Joue la voix et rend sa durée en secondes, ou 0 si elle n'existe pas. La musique baisse pendant qu'elle parle. */
export function dire(id) {
  tais(); const v = id && liste[id], K = circuit(); if (!v) return 0; if (!K) return v[1]; const { A, sortie } = K, c = cours = {}; if (!gain) { gain = A.createGain(); gain.connect(sortie); volume(vol); }
  (async () => { if (A.state !== 'running') await A.resume(); const b = await decode(id, A); if (cours !== c) return; const s = c.s = A.createBufferSource(); s.buffer = b; s.connect(gain); s.onended = () => { if (cours === c) tais(); }; baisse(true); s.start(); })().catch(e => { console.warn('Voix muette :', id, e); if (cours === c) tais(); }); return v[1];
}
let cris = 0;
/** Un cri dans la rue : d = distance en mètres, cote = -1 (gauche) à 1 (droite). Il ne coupe jamais une réplique. Rend sa durée, ou 0. */
export function crie(id, d = 0, cote = 0) {
  const v = liste[id], K = circuit(); if (!v || !K || cours || cris > 1 || d > 60) return 0; const { A, sortie } = K; cris++;
  (async () => { const b = await decode(id, A); if (cours) { cris--; return; } const s = A.createBufferSource(), g = A.createGain(), f = A.createBiquadFilter(), k = 1 / (1 + (d / 14) ** 2); s.buffer = b; s.playbackRate.value = .97 + Math.random() * .06; g.gain.value = vol * 1.6 * k; f.type = 'lowpass'; f.frequency.value = 1400 + 15000 * k; let n = s.connect(f).connect(g); if (A.createStereoPanner) { const c = A.createStereoPanner(); c.pan.value = Math.max(-.8, Math.min(.8, cote)); n = n.connect(c); } n.connect(sortie); s.onended = () => { cris--; }; s.start(); })().catch(() => { cris--; }); return v[1];
}
