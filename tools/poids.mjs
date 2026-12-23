// node tools/poids.mjs : js/poids.js donne la taille et l'empreinte de chaque fichier du démarrage (barre de chargement et copie gardée sur le téléphone). Le 1 final : téléchargé après l'accueil.
import { readFileSync, writeFileSync, readdirSync } from 'node:fs'; import { createHash } from 'node:crypto';
const TARD = readFileSync('js/humains.js', 'utf8').match(/TARD = \[(.*?)\]/)[1].match(/\w+/g), tard = f => f === 'humains2.txt' || f.startsWith('faune.') || TARD.includes(f.replace(/^[MF]_|(_n)?\.webp$/g, ''));
const P = {}; for (const f of readdirSync('assets').sort()) if (/\.(txt|json|webp)$/.test(f)) { const b = readFileSync('assets/' + f); P[f] = [b.length, createHash('sha1').update(b).digest('hex').slice(0, 10), ...tard(f) ? [1] : []]; }
writeFileSync('js/poids.js', '// Fait par tools/poids.mjs, à refaire quand un fichier de assets/ change.\nexport default {\n' + Object.entries(P).map(([f, v]) => `  '${f}': ${JSON.stringify(v)}`).join(',\n') + '\n};\n');
const mo = k => (Object.values(P).filter(v => !v[2] === !k).reduce((s, v) => s + v[0], 0) / 1e6).toFixed(2) + ' Mo'; console.log(Object.keys(P).length + ' fichiers, accueil ' + mo(0) + ', ensuite ' + mo(1));
