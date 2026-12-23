// Prépare la version à mettre en ligne, avec les comptes Google :  node tools/site.mjs DOSSIER [reglages.json]
// Les réglages Firebase (tools/firebase.json : apiKey, authDomain, projectId) ne sont pas des secrets ; ce sont les règles Firestore qui protègent les données.
import { cpSync, mkdirSync, readFileSync, writeFileSync, readdirSync, statSync, existsSync } from 'node:fs';
import { join } from 'node:path';
const [, , dest, conf = 'tools/firebase.json'] = process.argv; if (!dest) throw 'Dossier manquant'; if (existsSync(dest) && readdirSync(dest).length) throw `${dest} n'est pas vide`;
const c = JSON.parse(readFileSync(conf)); for (const k of ['apiKey', 'authDomain', 'projectId']) if (!c[k]) throw `${k} manque dans ${conf}`;
mkdirSync(dest, { recursive: true }); for (const f of ['index.html', 'admin.html', 'CREDITS.md', 'css', 'js', 'vendor', 'voix', 'sons', 'assets']) cpSync(f, join(dest, f), { recursive: true, filter: s => !/\.bin$|TEXTES\.md$|[\\/][CFMS]_[^\\/]*\.png$/.test(s) });
writeFileSync(join(dest, 'js/compte-config.js'), `export default ${JSON.stringify(c)};\n`);
writeFileSync(join(dest, 'index.html'), readFileSync('index.html', 'utf8').replace(/<meta name="claude:search"[^>]*>\n/, ''));
let n = 0, o = 0; const va = d => { for (const f of readdirSync(d)) { const p = join(d, f), s = statSync(p); if (s.isDirectory()) va(p); else { n++; o += s.size; if (s.size > 25 * 2 ** 20) throw `${p} dépasse 25 Mo (limite de Cloudflare Pages)`; } } }; va(dest); console.log(`${n} fichiers, ${(o / 1e6).toFixed(1)} Mo`);
