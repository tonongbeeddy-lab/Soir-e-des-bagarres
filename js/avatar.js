// « Ton visage dans le jeu » : lit une photo du joueur sur son appareil et en tire des proportions, une teinte de peau et une coiffure.
// Rien n'est envoyé : les outils de lecture (vendor/mediapipe) tournent dans le navigateur, et la photo est oubliée dès la fin de la lecture.
import { redresse } from './visage.js';
import { SKINS } from './humains.js';
const D = new URL('../vendor/mediapipe/', import.meta.url).href, cl = (v, a, b) => v < a ? a : v > b ? b : v, hyp = Math.hypot; let outils;
const charge = () => outils ||= (async () => {
  const V = await import('../vendor/mediapipe/vision.js'), f = { wasmLoaderPath: D + 'vision_wasm.js', wasmBinaryPath: D + 'vision_wasm.wasm' }, o = (m, r) => ({ baseOptions: { modelAssetPath: D + m, delegate: 'CPU' }, runningMode: 'IMAGE', ...r });
  const visage = await V.FaceLandmarker.createFromOptions(f, o('visage.task', { numFaces: 2, outputFaceBlendshapes: true })), cheveux = await V.ImageSegmenter.createFromOptions(f, o('cheveux.tflite', { outputCategoryMask: true, outputConfidenceMasks: false })); return { visage, cheveux };
})().catch(e => { outils = null; throw e; });
/** Télécharge les outils à l'avance (environ 7 Mo, une seule fois). */
export const prepare = () => { charge().catch(() => { }); };
/** Rend la mémoire du téléphone une fois le visage fait. */
export function range() { const o = outils; outils = null; o?.then(({ visage, cheveux }) => { visage.close(); cheveux.close(); }).catch(() => { }); }

const lum = c => .3 * c[0] + .59 * c[1] + .11 * c[2], rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), hex = c => '#' + c.map(v => Math.round(cl(v, 0, 255)).toString(16).padStart(2, '0')).join('');
const RAMPE = SKINS.filter(s => s !== '#945731').map(rgb).sort((a, b) => lum(a) - lum(b));
/** Teinte de peau naturelle pour une clarté donnée (0 à 255). */
export function teint(l) { l = cl(l, lum(RAMPE[0]), lum(RAMPE.at(-1))); let i = 1; while (lum(RAMPE[i]) < l && i < RAMPE.length - 1) i++; const a = RAMPE[i - 1], b = RAMPE[i], t = (l - lum(a)) / (lum(b) - lum(a)); const r = a.map((v, c) => v + (b[c] - v) * t), g = lum(r); return hex(r.map(v => v + (g - v) * .16)); }
export const clarte = h => lum(rgb(h));

const FAUTE = { aucun: 'Je ne vois pas de visage. Mets-toi bien de face, avec de la lumière devant toi.', plusieurs: 'Il y a plusieurs visages. Prends une photo avec toi uniquement.', loin: 'Ton visage est trop petit sur la photo. Rapproche-toi un peu.', tourne: 'Ton visage est tourné. Regarde bien droit vers l’appareil.', image: 'Cette photo ne s’ouvre pas. Essaie avec une autre.', reseau: 'Impossible de charger l’outil. Vérifie ta connexion, puis réessaie.' };
const non = k => Object.assign(Error(FAUTE[k]), { clair: 1 });
async function ouvre(f) { try { const i = await createImageBitmap(f, { imageOrientation: 'from-image' }).catch(async () => { const u = URL.createObjectURL(f), m = new Image(); m.src = u; try { await m.decode(); } finally { URL.revokeObjectURL(u); } return m; }), k = Math.min(1, 1400 / Math.max(i.width, i.height)), c = document.createElement('canvas'); c.width = Math.round(i.width * k); c.height = Math.round(i.height * k); c.getContext('2d', { willReadFrequently: true }).drawImage(i, 0, 0, c.width, c.height); i.close?.(); return c; } catch { throw non('image'); } }
const pause = () => new Promise(r => setTimeout(r, 40));

/** Photo (File) → { vis, skin, hair, vol, barbe }. Lève une erreur dont le message est à montrer au joueur. */
export async function lit(fichier) {
  const c = await ouvre(fichier); let O; try { O = await charge(); } catch (e) { console.warn(e); throw non('reseau'); } await pause();
  const g = c.getContext('2d'), W = c.width, H = c.height; try {
    const r = O.visage.detect(c), T = r.faceLandmarks.map(l => l.map(q => [q.x * W, q.y * H, q.z * W])), large = p => hyp(p[454][0] - p[234][0], p[454][1] - p[234][1]); if (!T.length) throw non('aucun'); T.sort((a, b) => large(b) - large(a)); if (T[1] && large(T[1]) > large(T[0]) * .55) throw non('plusieurs');
    const P = T[0], L = large(P); if (L < 80) throw non('loin'); const g1 = hyp(P[1][0] - P[234][0], P[1][1] - P[234][1]), g2 = hyp(P[1][0] - P[454][0], P[1][1] - P[454][1]); if (Math.max(g1, g2) / Math.min(g1, g2) > 2.1) throw non('tourne');
    await pause(); const p = redresse(P, W, H), id = p.reduce((h, v) => (h * 31 + v) | 0, 7).toString(36), coif = coiffure(O.cheveux, c, P, L);
    const zone = (k, s = .022) => { const n = Math.max(2, Math.round(L * s)), d = g.getImageData(Math.round(P[k][0]) - n, Math.round(P[k][1]) - n, 2 * n, 2 * n).data, l = []; for (let i = 0; i < d.length; i += 4) if (d[i + 3]) l.push(lum([d[i], d[i + 1], d[i + 2]])); l.sort((a, b) => a - b); return l[l.length >> 1] || 0; };
    // la peau brille sous la lumière : on garde une valeur basse parmi les joues, le front et le nez
    const j = [50, 280, 205, 425, 101, 330, 151, 108, 337, 4].map(k => zone(k)).sort((a, b) => a - b), l = j[3], joue = (zone(207) + zone(427)) / 2, poil = Math.min((zone(165, .012) + zone(391, .012)) / 2, (zone(170) + zone(395)) / 2 * 1.15) / Math.max(1, joue);
    return { vis: { id, p, front: coif.front }, skin: teint(214 * (l / 255) ** 1.7), hair: coif.hair, vol: coif.vol, barbe: poil < .42 ? 'courte' : '' };
  } finally { c.width = c.height = 0; }
}
/** Hauteur, largeur et ligne des cheveux, comparées à la tête du modèle. */
function coiffure(S, c, P, L) {
  const N = 384, v = document.createElement('canvas'); v.width = v.height = N; const cx = (P[234][0] + P[454][0]) / 2, cy = (P[10][1] + P[152][1]) / 2 - L * .2, w = L * 2.4, a = Math.atan2(P[152][0] - P[10][0], P[152][1] - P[10][1]);
  const g = v.getContext('2d'); g.fillStyle = '#888'; g.fillRect(0, 0, N, N); g.translate(N / 2, N / 2); g.rotate(a); g.scale(N / w, N / w); g.drawImage(c, -cx, -cy); // tête remise droite
  const s = S.segment(v), k = s.categoryMask, m = k.getAsUint8Array().slice(); s.close?.(); const cm = w / N / L * 13.7, vers = p => { const u = p[0] - cx, t = p[1] - cy; return [(u * Math.cos(a) - t * Math.sin(a)) * N / w + N / 2, (u * Math.sin(a) + t * Math.cos(a)) * N / w + N / 2]; };
  const F = vers(P[10]), M = vers(P[152]), O = (vers(P[33])[1] + vers(P[263])[1]) / 2, B = (F[1] + O) / 2, col = x => { let h = -1, b = -1; for (let y = 0; y < O; y++) if (m[y * N + x]) { if (h < 0) h = y; b = y; } return [h, b]; };
  const haut = [], ligne = []; for (let x = Math.round(F[0] - 1.6 / cm); x <= F[0] + 1.6 / cm; x++) { const [h, b] = col(x); if (h >= 0) { haut.push(F[1] - h); ligne.push(F[1] - b); } } const med = l => l.sort((p, q) => p - q)[l.length >> 1] || 0;
  let bas = 0, n = 0; for (let y = Math.round(M[1] - 1.5 / cm); y < Math.min(N, M[1] + 5 / cm); y++) for (let x = 0; x < N; x++) if (m[y * N + x] && Math.abs(x - M[0]) > 5.5 / cm) bas++; /* sur les côtés : la barbe ne compte pas */ for (const q of m) n += !!q;
  if (haut.length < 6 || n * cm * cm < 12) return { hair: 'ras', vol: 1.2, front: 0 };
  let l0 = N, l1 = 0; for (let y = Math.round(F[1]); y < B; y++) for (let x = 0; x < N; x++) if (m[y * N + x]) { l0 = Math.min(l0, x); l1 = Math.max(l1, x); }
  // crâne du modèle : 6,7 cm au-dessus du haut du front, 14,4 cm de large ; de près, le sommet paraît plus bas qu'il n'est
  const e = Math.max(med(haut) * cm * 1.2 - 6.7, ((l1 - l0) * cm * 1.08 - 14.4) / 2), vol = cl(Math.round((e + .3) * 10) / 10, .5, 4.5), front = cl((med(ligne) * cm - 2.7) / 100, -.012, .012);
  return { hair: bas * cm * cm > 14 ? 'tresses' : e < .25 ? 'ras' : e > 4.2 ? 'afro' : 'court', vol, front: Math.round(front * 1e4) / 1e4 };
}
