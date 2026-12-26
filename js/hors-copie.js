// Tâche de fond de js/hors.js : télécharge ce qui manque, vérifie chaque fichier, puis bascule d'un coup sur la nouvelle liste.
const COPIE = 'gangster-hors', ASSETS = 'gangster-assets', ACTIF = '__actif', sha = async b => [...new Uint8Array(await crypto.subtle.digest('SHA-1', b))].map(v => v.toString(16).padStart(2, '0')).join('').slice(0, 10);
onmessage = async ({ data: { base, discret } }) => { try { postMessage({ version: await copie(base, discret) }); } catch (e) { postMessage({ faute: String(e.message || e), place: e.place || 0 }); } };
async function copie(base, discret) {
  const url = c => new URL(c, base).href, range = (c, v) => v[2] ? [ASSETS, url(c + '?v=' + v[1])] : [COPIE, url(c + '?h=' + v[1])], attend = t => new Promise(r => setTimeout(r, t));
  const r = await fetch(url('hors-ligne.json') + '?t=' + Date.now(), { cache: 'no-store' }); if (!r.ok) throw Error('liste ' + r.status); const l = await r.json(), C = {}, la = new Set(), reste = []; let fait = 0, total = 0, dit = 0;
  for (const k of [COPIE, ASSETS]) { C[k] = await caches.open(k); for (const q of await C[k].keys()) la.add(q.url); }
  for (const [c, v] of Object.entries(l.f)) { total += v[0]; const [k, u] = range(c, v); if (la.has(u)) fait += v[0]; else reste.push([c, v, k, u]); }
  const montre = () => { if (Date.now() - dit > 150) { dit = Date.now(); postMessage({ part: fait / total }); } }; postMessage({ part: fait / total });
  const place = await navigator.storage?.estimate?.().catch(() => null), besoin = total - fait; if (place?.quota && place.quota - place.usage < besoin * 1.1) throw Object.assign(Error('place'), { place: 1 });
  const un = async () => { for (let q; q = reste.shift();) { const [c, v, k, u] = q; for (let essai = 0; ; essai++) try {
    const r = await fetch(url(c === 'index.html' ? '' : c), { cache: essai ? 'reload' : 'no-cache' }); if (!r.ok) throw Error(c + ' : ' + r.status); const b = await r.arrayBuffer(); if (b.byteLength !== v[0] || await sha(b) !== v[1]) throw Error('version différente : ' + c);
    await C[k].put(u, new Response(b, { headers: { 'Content-Type': r.headers.get('Content-Type') || '' } })); fait += v[0]; montre(); break;
  } catch (e) { if (essai === 3 || e.name === 'QuotaExceededError') { reste.length = 0; throw e.name === 'QuotaExceededError' ? Object.assign(Error('place'), { place: 1 }) : e; } await attend(800 * 2 ** essai); } } };
  await Promise.all(Array.from({ length: discret ? 2 : 5 }, un)); await C[COPIE].put(url(ACTIF), new Response(JSON.stringify(l), { headers: { 'Content-Type': 'application/json' } }));
  const bons = new Set([url(ACTIF), ...Object.entries(l.f).map(([c, v]) => range(c, v)[1])]); for (const q of await C[COPIE].keys()) if (!bons.has(q.url)) await C[COPIE].delete(q); return l.version;
}
