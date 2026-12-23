// Versions allégées (vues de loin) des véhicules et de la ville. Usage : node tools/build_lod_pack.mjs assets <chemin meshoptimizer>
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
const [, , dir, mo] = process.argv; const { MeshoptSimplifier: S } = await import(pathToFileURL(path.resolve(mo, 'meshopt_simplifier.js'))); await S.ready;
const TY = { uint16: Uint16Array, uint32: Uint32Array, int16: Int16Array };
for (const f of ['vehicules', 'ville', 'engins', 'lieux', 'faune', 'rail', 'extra'].filter(f => fs.existsSync(`${dir}/${f}.bin`))) {
  const h = JSON.parse(fs.readFileSync(`${dir}/${f}.json`)), raw = fs.readFileSync(`${dir}/${f}.bin`), parts = [raw.subarray(0, h._base?.[0] ?? raw.length)]; const base = parts[0].length; let off = base; delete h._base;
  for (const [k, e] of Object.entries(h)) {
    delete e.lod; if (/^(int_|a_|d_|p_|pelouse|heliport|obus|coffre|algue|herbe|colis|pagaie|poteau|panneau|lampadaire|banc|zem_roue|amazone|avion|etoile|raie|meduse|module|drapeau|grand_panneau)/.test(k) || /_(roue|porte|vitre|porte_vitre|v|rotor|fan|canon|tourelle|helice)$/.test(k)) continue;
    const ab = raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.length), [po, pn, pt] = e.pos, q = new TY[pt](ab, po, pn), p = Float32Array.from(q, v => v * e.s), [io, n, it] = e.idx, idx = Uint32Array.from(new TY[it](ab, io, n));
    const veg = /cocotier|palmier|raphia|arbre|manguier|buisson|massif/.test(k), T = Math.floor(n / 3 * (veg ? .4 : /aeroport/.test(k) ? .6 : /^im_|arche|palais|stade|hangar|tour|concession|nautique/.test(k) ? .28 : .22)) * 3;
    let out = veg ? S.simplifySloppy(idx, p, 3, null, T, .2)[0] : S.simplify(idx, p, 3, T, /aeroport/.test(k) ? .004 : /^im_|arche|palais|stade|aeroport|hangar|tour|concession|nautique/.test(k) ? .022 : .03, /^im_|arche|palais|etal|pilotis|conteneur/.test(k) ? ['Prune'] : [])[0]; if (veg && out.length < T * .4) out = S.simplify(idx, p, 3, T, .5)[0];
    const a = n / 3 > 0 && it === 'uint32' ? Uint32Array.from(out) : Uint16Array.from(out); while (off % 4) { parts.push(Buffer.alloc(1)); off++; } e.lod = [off, a.length, it]; const b = Buffer.from(a.buffer); parts.push(b); off += b.length; console.log(k, n / 3, '->', a.length / 3);
  }
  fs.writeFileSync(`${dir}/${f}.bin`, Buffer.concat(parts)); fs.writeFileSync(`${dir}/${f}.json`, JSON.stringify({ _base: [base], ...h }));
}
