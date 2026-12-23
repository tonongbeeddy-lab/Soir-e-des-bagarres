// node tools/bin_texte.mjs [retour] : assets/*.bin -> *.txt (base64), ou l'inverse avec « retour ».
// Le jeu lit les .txt : tous les hébergeurs les servent, alors que certains bloquent les .bin.
import fs from 'node:fs';
for (const n of ['humains', 'afi', 'vehicules', 'ville', 'engins', 'armes', 'lieux', 'saut', 'faune', 'rail', 'extra', 'sapin']) {
  const f = `assets/${n}`;
  if (process.argv[2] === 'retour') fs.writeFileSync(f + '.bin', Buffer.from(fs.readFileSync(f + '.txt', 'latin1'), 'base64'));
  else fs.writeFileSync(f + '.txt', fs.readFileSync(f + '.bin').toString('base64'));
}
