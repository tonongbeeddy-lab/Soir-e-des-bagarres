// Ouverture de la 3D : plusieurs essais, du plus beau au plus simple, puis une explication claire si le téléphone refuse.
const COMMUN = { alpha: true, depth: true, stencil: false, premultipliedAlpha: true, preserveDrawingBuffer: false, failIfMajorPerformanceCaveat: false };
const ESSAIS = [{ antialias: true, powerPreference: 'high-performance' }, { antialias: true, powerPreference: 'default' }, { antialias: false, powerPreference: 'default' }, { antialias: false, powerPreference: 'low-power' }];
const PAUSES = [0, 700, 1500, 3000];
let raison = '';
/** Rend le contexte WebGL 2 de la toile, ou null. Un refus peut être passager (mémoire prise par d'autres onglets, carte graphique qui redémarre) : on insiste quelques secondes. */
export async function ouvre(toile, dit) {
  const note = e => { raison = e.statusMessage || raison; }; toile.addEventListener('webglcontextcreationerror', note);
  try {
    for (const [i, ms] of PAUSES.entries()) { if (ms) { dit(i === 1 ? 'Préparation de la 3D' : 'La 3D tarde à démarrer, nouvel essai'); await new Promise(r => setTimeout(r, ms)); }
      for (const o of ESSAIS) { let c = null; try { c = toile.getContext('webgl2', { ...COMMUN, ...o }); } catch (e) { raison = e.message; } if (c && !c.isContextLost()) return c; } }
    return null;
  } finally { toile.removeEventListener('webglcontextcreationerror', note); }
}
/** Écran d'aide : ce qui bloque et quoi faire. */
export function explique() {
  const ua = navigator.userAgent, ancien = (() => { try { return !!document.createElement('canvas').getContext('webgl'); } catch { return false; } })(), appli = /FBAN|FBAV|Instagram|WhatsApp|TikTok|musical_ly|BytedanceWebview|Snapchat|; wv\)/i.test(ua), pc = !/Android|iPhone|iPad|Mobile/i.test(ua);
  const l = []; if (appli) l.push('Ouvre le lien dans <b>Chrome</b>, pas dans l’application où tu l’as reçu.');
  l.push(pc ? 'Dans les réglages du navigateur, active « <b>accélération graphique</b> ».' : 'Ferme les <b>autres onglets</b> et les autres applications, puis appuie sur Réessayer.');
  if (!pc) l.push('Si ça ne suffit pas, <b>redémarre le téléphone</b>.'); l.push(/iPhone|iPad/.test(ua) ? 'Mets à jour <b>iOS</b> dans Réglages.' : pc ? 'Mets à jour le <b>navigateur</b>.' : 'Mets à jour <b>Chrome</b> dans le Play Store.'); l.push('Essaie avec un <b>autre navigateur</b>, par exemple Firefox.');
  const d = document.createElement('section'); d.id = 'sans3d'; d.setAttribute('role', 'alert'); d.style.cssText = 'position:fixed;inset:0;z-index:9999;display:grid;place-items:center;padding:18px;background:rgba(12,8,6,.86);overflow:auto;color:#fff3dc;font:500 19px/1.35 "Barlow Condensed",sans-serif';
  d.innerHTML = `<div style="max-width:460px;width:100%;background:#1d130d;border-radius:18px;padding:22px 22px 18px;box-sizing:border-box"><h2 style="margin:0 0 8px;font-size:27px;line-height:1.1">La 3D ne démarre pas ici</h2><p style="margin:0 0 10px">${ancien ? 'Ce téléphone ou ce navigateur ne propose qu’une ancienne version de la 3D. Le jeu a besoin de la nouvelle (WebGL 2).' : 'Le navigateur a refusé d’ouvrir la 3D. Souvent, c’est la mémoire qui est pleine.'}</p><ol style="margin:0 0 16px;padding-left:22px">${l.map(t => `<li style="margin:0 0 7px">${t}</li>`).join('')}</ol><button type="button" style="width:100%;min-height:50px;border:0;border-radius:12px;background:#ff9d00;color:#1d130d;font:700 21px 'Barlow Condensed',sans-serif">Réessayer</button><p id="sans3dt" style="margin:12px 0 0;font-size:14px;opacity:.65;word-break:break-word"></p></div>`;
  d.querySelector('#sans3dt').textContent = 'Détail à envoyer si ça bloque encore : ' + [(ua.match(/Android [\d.]+|OS [\d_]+ like/) || [''])[0], (ua.match(/(Firefox|SamsungBrowser|OPR|EdgA?|CriOS|Chrome)\/\d+/) || [''])[0], ancien ? 'WebGL 1 seulement' : 'aucun WebGL', raison.slice(0, 160)].filter(Boolean).join(' · ');
  d.querySelector('button').onclick = () => location.reload(); document.body.append(d); d.querySelector('button').focus();
}
