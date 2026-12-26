// Jeu hors ligne : ce fichier sert la copie téléchargée par le joueur (js/hors.js) quand internet manque. Mis à la racine par tools/site.mjs.
// Avec internet, une page neuve prend toujours la version en ligne ; si c'est la même que la copie, elle se charge depuis le téléphone.
const COPIE = 'gangster-hors', ASSETS = 'gangster-assets', ACTIF = '__actif', MODE = new Map(); // page ouverte -> 'copie' ou 'reseau'
const url = c => new URL(c, self.registration.scope).href;
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
let liste, lu = 0;
/** Liste des fichiers de la copie : { version, f: { chemin: [taille, empreinte] } }. Relue souvent : js/hors.js la remplace après une mise à jour. */
async function copie() { if (!liste || Date.now() - lu > 3000) { const r = await (await caches.open(COPIE)).match(url(ACTIF)); liste = r ? await r.json() : null; lu = Date.now(); } return liste; }
async function garde(chemin) {
  chemin ||= 'index.html'; const l = await copie(), v = l?.f[chemin]; if (!v) return null;
  return await (await caches.open(COPIE)).match(url(chemin + '?h=' + v[1])) || await (await caches.open(ASSETS)).match(url(chemin + '?v=' + v[1])) || null;
}
/** Les lecteurs de musique demandent des morceaux de fichier. */
async function morceau(q, r) {
  const m = /^bytes=(\d*)-(\d*)$/.exec(q.headers.get('range') || ''); if (!r || !m || !m[1] && !m[2]) return r; const b = await r.blob(), n = b.size, a = m[1] ? +m[1] : Math.max(0, n - +m[2]), z = m[1] && m[2] ? Math.min(+m[2], n - 1) : n - 1;
  if (a > z) return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${n}` } }); return new Response(b.slice(a, z + 1), { status: 206, headers: { 'Content-Type': r.headers.get('Content-Type') || '', 'Content-Range': `bytes ${a}-${z}/${n}`, 'Content-Length': String(z + 1 - a), 'Accept-Ranges': 'bytes' } });
}
const absent = () => new Response('', { status: 404 });
async function page(e) {
  const id = e.resultingClientId, l = await copie(), local = async () => { const r = l && await garde('index.html'); if (r) MODE.set(id, 'copie'); return r; }; if (MODE.size > 30) MODE.delete(MODE.keys().next().value);
  try {
    // réseau trop lent : après 5 s, la copie du téléphone prend le relais
    const r = await (l ? Promise.race([fetch(e.request), new Promise((_, no) => setTimeout(() => no(Error('lent')), 5000))]) : fetch(e.request)); if (!r.ok) { if (r.status >= 500) return await local() || r; return r; }
    const v = /name="version" content="(\w+)"/.exec(await r.clone().text())?.[1]; MODE.set(id, l && v === l.version ? 'copie' : 'reseau'); return r;
  } catch (x) { const c = await local(); if (c) return c; throw x; }
}
async function fichier(e, chemin) {
  const q = e.request, mode = MODE.get(e.clientId); if (mode === 'copie') { const r = await garde(chemin); if (r) return morceau(q, r); }
  try { return await fetch(q); } catch (x) { const r = mode === 'reseau' ? null : await garde(chemin); if (r) return morceau(q, r); if (await copie()) return absent(); throw x; }
}
self.addEventListener('fetch', e => {
  const q = e.request, u = new URL(q.url), base = new URL(self.registration.scope); if (q.method !== 'GET' || u.origin !== base.origin || !u.pathname.startsWith(base.pathname)) return;
  let c = decodeURIComponent(u.pathname.slice(base.pathname.length)); if (c === 'hors-ligne.json' || c === 'sw.js' || c.startsWith('admin') || c.startsWith('__/') || u.searchParams.has('h')) return;
  if (q.mode === 'navigate') { if (c === '' || c === 'index.html') e.respondWith(page(e)); return; } e.respondWith(fichier(e, c));
});
