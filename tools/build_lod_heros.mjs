// Versions allégées des pièces du héros (sous-ensembles d'index). Usage : node tools/build_lod_heros.mjs <dossier avec heros.json et heros.bin> <chemin meshoptimizer>
import fs from 'fs';
const [,, A, M] = process.argv, { MeshoptSimplifier: S } = await import(M + '/meshopt_simplifier.js'); await S.ready;
const H = JSON.parse(fs.readFileSync(A + '/heros.json')), bin = fs.readFileSync(A + '/heros.bin'), T = { uint16: Uint16Array, int16: Int16Array, uint8: Uint8Array, int8: Int8Array };
const get = ([o, n, t]) => new T[t](bin.buffer.slice(bin.byteOffset + o, bin.byteOffset + o + n * T[t].BYTES_PER_ELEMENT)), add = []; let off = bin.length;
const put = a => { const p = (4 - off % 4) % 4; if (p) { add.push(Buffer.alloc(p)); off += p; } const o = off, b = Buffer.from(a.buffer, a.byteOffset, a.byteLength); add.push(b); off += b.length; return [o, a.length, 'uint16']; };
const simp = (e, idx, r, err) => Uint16Array.from(S.simplify(Uint32Array.from(idx), Float32Array.from(get(Object.values(e.pos)[0]), v => v / 1e4), 3, Math.floor(idx.length * r / 3) * 3, err)[0]);
const brins = (i, t, k) => i.filter((_, n) => (n / (t * 3) | 0) % k === 0);   // une tresse sur k
for (const [n, r] of [['C_durag', .22], ['A_bandes', .3], ['M_torse', .22]]) { const e = H.parts[n], i = simp(e, get(e.idx), .6, .003); e.idx = put(i); e.lod = put(simp(e, i, r, .03)); e.lod2 = put(simp(e, i, r * .3, .1)); console.log(n, i.length / 3, e.lod[1] / 3, e.lod2[1] / 3); }
for (const n of ['H_vanilles', 'H_nuque']) { const e = H.parts[n], i = get(e.idx); e.lod = put(simp(e, brins(i, 114, 2), .5, .05)); e.lod2 = put(simp(e, brins(i, 114, 3), .25, .15)); console.log(n, i.length / 3, e.lod[1] / 3, e.lod2[1] / 3); }
{ const e = H.parts.corps_H, t = get(e.tri), b = get(H.masksH.torse_baskets), i = []; for (let k = 0; k < t.length / 3; k++) if (b[k >> 3] >> (k & 7) & 1) i.push(t[k * 3], t[k * 3 + 1], t[k * 3 + 2]); H.lodH = [0, put(simp(e, i, .16, .03)), put(simp(e, i, .05, .1))]; console.log('corps', i.length / 3, H.lodH[1][1] / 3, H.lodH[2][1] / 3); }
fs.writeFileSync(A + '/heros.bin', Buffer.concat([bin, ...add])); fs.writeFileSync(A + '/heros.json', JSON.stringify(H));
