// Versions allégées (vues de loin) des véhicules et de la ville. Usage : node tools/build_lod_pack.mjs assets <chemin meshoptimizer>
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
const [, , dir, mo] = process.argv; const { MeshoptSimplifier: S } = await import(pathToFileURL(path.resolve(mo, 'meshopt_simplifier.js'))); await S.ready;
const PO = (process.env.POIDS || '.05,.05,.05,.15,.15,.15,.1,.1,.15,.2').split(',').map(Number); // normale, couleur, rugosité, métal, teinte, lumière
const TY = { uint16: Uint16Array, uint32: Uint32Array, int16: Int16Array };
for (const f of ['vehicules', 'ville', 'engins', 'lieux', 'faune', 'rail', 'extra', 'sapin', 'pain'].filter(f => fs.existsSync(`${dir}/${f}.bin`))) {
  const h = JSON.parse(fs.readFileSync(`${dir}/${f}.json`)), raw = fs.readFileSync(`${dir}/${f}.bin`), parts = [raw.subarray(0, h._base?.[0] ?? raw.length)]; const base = parts[0].length; let off = base; delete h._base;
  for (const [k, e] of Object.entries(h)) {
    delete e.lod; delete e.lod2; if (/^(int_|a_|d_|p_|pelouse|heliport|obus|coffre|algue|herbe|colis|pagaie|poteau|panneau|lampadaire|banc|zem_roue|etoile|raie|meduse|module|drapeau|grand_panneau)/.test(k) || /_(roue|porte|vitre|porte_vitre|v|rotor|fan|canon|tourelle|helice)$/.test(k)) continue;
    const ab = raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.length), [po, pn, pt] = e.pos, q = new TY[pt](ab, po, pn), p = Float32Array.from(q, v => v * e.s), [io, n, it] = e.idx, idx = Uint32Array.from(new TY[it](ab, io, n));
    const veg = /cocotier|palmier|raphia|arbre|manguier|buisson|massif/.test(k), T = Math.floor(n / 3 * (veg ? .4 : /aeroport/.test(k) ? .6 : /^im_|arche|palais|stade|hangar|tour|concession|nautique/.test(k) ? .28 : .22)) * 3;
    let out = veg ? S.simplifySloppy(idx, p, 3, null, T, .2)[0] : S.simplify(idx, p, 3, T, /aeroport/.test(k) ? .004 : /^im_|arche|palais|stade|aeroport|hangar|tour|concession|nautique/.test(k) ? .022 : .03, /^im_|arche|palais|etal|pilotis|conteneur/.test(k) ? ['Prune'] : [])[0]; if (veg && out.length < T * .4) out = S.simplify(idx, p, 3, T, .5)[0];
    const pose = (nom, l) => { const a = it === 'uint32' ? Uint32Array.from(l) : Uint16Array.from(l); while (off % 4) { parts.push(Buffer.alloc(1)); off++; } e[nom] = [off, a.length, it]; const b = Buffer.from(a.buffer); parts.push(b); off += b.length; console.log(k, nom, n / 3, '->', a.length / 3); };
    // décor : simplification qui respecte les couleurs, les matières et les arêtes ; lod2 sert au loin
    if (/^(ville|lieux|rail|extra|sapin|pain)$/.test(f)) { const c = Float32Array.from(new Uint8Array(ab, e.col[0], e.col[1]), v => v / 255), N = Float32Array.from(new Int8Array(ab, e.nrm[0], e.nrm[1]), v => v / 127), R = new Uint8Array(ab, e.prp[0], e.prp[1]), m = p.length / 3, A = new Float32Array(m * 10); for (let i = 0; i < m; i++) { for (let j = 0; j < 3; j++) { A[i * 10 + j] = N[i * 3 + j]; A[i * 10 + 3 + j] = c[i * 3 + j]; } A[i * 10 + 6] = R[i * 4] / 255; A[i * 10 + 7] = R[i * 4 + 1] / 255; A[i * 10 + 8] = R[i * 4 + 2] > 127 ? 1 : 0; A[i * 10 + 9] = R[i * 4 + 3] ? 1 : 0; }
      const ech = S.getScale(p, 3), im = /^im_/.test(k), petit = /^(etal|pilotis|conteneur|chaises|barils)/.test(k) && k !== 'etal_pain', [M1, M2] = (process.env.CM || (im ? '8,24' : petit ? '3,10' : '5,0')).split(',').map(v => v / 100); // écart permis, en mètres
      const allege = (part, m) => S.simplifyWithAttributes(idx, p, 3, A, 10, PO, null, Math.floor(n / 3 * part) * 3, m / ech, ['Prune', 'Permissive'])[0]; if (!veg) out = allege(.15, M1); if (veg || im || petit) { pose('lod', out); pose('lod2', veg ? S.simplify(idx, p, 3, Math.floor(n / 3 * .14) * 3, .05, ['Prune'])[0] : allege(.08, M2)); continue; } }
    pose('lod', out);
  }
  fs.writeFileSync(`${dir}/${f}.bin`, Buffer.concat(parts)); fs.writeFileSync(`${dir}/${f}.json`, JSON.stringify({ _base: [base], ...h }));
}
