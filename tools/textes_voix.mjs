// Écrit voix/TEXTES.md : toutes les phrases à enregistrer, par personnage. node tools/textes_voix.mjs
import fs from 'node:fs'; import { INTRO, HISTOIRE, BAR, BAVARDE, REPLIQUES, POURSUITE, PERSOS_H } from '../js/histoire.js'; import { MISSIONS, PERSOS } from '../js/missions.js';
const nom = k => k === 'bandit' ? 'Un bandit' : k === 'zem' ? 'Le zémidjan' : k === 'moi' ? 'TOI (le héros)' : (PERSOS[k] || PERSOS_H[k]).nom, EM = { joie: 'joyeux', colere: 'en colère', peur: 'effrayé, tendu', tristesse: 'triste', surprise: 'surpris', neutre: 'calme', degout: 'dégoûté' }, L = [], vu = new Set(), a = (s, l) => { if (!vu.has(l[3])) { vu.add(l[3]); L.push([s, l]); } };
INTRO.forEach(l => a('Histoire · Scène d’ouverture', l)); Object.values(POURSUITE).forEach(l => a('Histoire · La poursuite', l)); for (const c of HISTOIRE) for (const s of c.steps) s.say?.forEach(l => a('Histoire · ' + c.t, l));
for (const [t, A] of [['La femme du bar', BAR], ['Bavardage au bar (facultatif)', BAVARDE]]) for (const n of Object.values(A)) { a(t, n.q); n.r?.forEach(r => a(t, ['moi', 'neutre', r[0], r[2]])); }
for (const l of Object.values(REPLIQUES)) a('Prison, banque, course, espace', l);
let i = 0; for (const c of MISSIONS) for (const s of c.steps) s.say?.forEach(l => { l[3] ??= 'm' + String(++i).padStart(2, '0'); a('Missions · ' + c.t, l); });
let o = '# Phrases à enregistrer\n\nUn fichier par phrase, nommé avec le numéro (exemple : `h01.mp3`). Les phrases sans fichier restent en texte.\n', p = ''; for (const [s, [w, e, t]] of L) { const id = [...L].find(x => x[1][2] === t && x[0] === s)[1][3]; if (s !== p) o += `\n## ${p = s}\n\n`; o += `- **${id}** · ${nom(w)} (${EM[e]}) : « ${t} »\n`; }
fs.writeFileSync('voix/TEXTES.md', o); console.log(L.length, 'phrases');
