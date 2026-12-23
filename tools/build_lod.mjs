// Versions allégées des personnages (sous-ensembles d'index). Usage : node build_lod.mjs <dossier assets> <chemin meshoptimizer>
import fs from 'fs';
const [,, A, M] = process.argv;
const { MeshoptSimplifier: S } = await import(M + '/meshopt_simplifier.js'); await S.ready;
const H = JSON.parse(fs.readFileSync(A + '/humains.json')); let bin = fs.readFileSync(A + '/humains.bin');
const T = { uint16: Uint16Array, int16: Int16Array, uint8: Uint8Array, int8: Int8Array };
const get = ([o, n, t]) => new T[t](bin.buffer.slice(bin.byteOffset + o, bin.byteOffset + o + n * T[t].BYTES_PER_ELEMENT));
const add = []; let off = bin.length;
const put = a => { const p = (4 - off % 4) % 4; if (p) { add.push(Buffer.alloc(p)); off += p; } const o = off; const b = Buffer.from(a.buffer, a.byteOffset, a.byteLength); add.push(b); off += b.length; return [o, a.length, 'uint16']; };
const simp = (e, idx, r, err) => { const b = Object.keys(e.pos)[0]; const P = Float32Array.from(get(e.pos[b]), v => v / 1e4);
  const [out] = S.simplify(Uint32Array.from(idx), P, 3, Math.floor(idx.length * r / 3) * 3, err); return Uint16Array.from(out); };
const R = { S_sandales: .35, M_plongee: .4, F_plongee: .4, M_costume: .3, F_robe_soir: .3, F_robe_boheme: .26, F_robe_ete: .32, F_robe_droite: .25, F_robe_noire: .3, F_jean: .35, M_x_blazer: .22, F_x_blazer: .22, M_x_manteau: .22, F_x_manteau: .22, M_x_gilet: .3, F_x_gilet: .3, M_x_doudoune: .4, F_x_doudoune: .4, M_chemise: .22, C_casquette: .15, H_tresses: .35, dents: 0 };
for (const [n, e] of Object.entries(H.parts)) if (e.idx) { const r = R[n] ?? .5; if (r) { const i = get(e.idx); const s = simp(e, i, r, .02); e.lod = put(s); e.lod2 = put(simp(e, i, r * .3, .08)); console.log(n, i.length / 3, s.length / 3); } }
H.lodMasks = {}; H.lod2Masks = {}; for (const [k, m] of Object.entries(H.masks)) { const tri = get(H.parts.corps.tri), bits = get(m), i = []; for (let t = 0; t < tri.length / 3; t++) if (bits[t >> 3] >> (t & 7) & 1) i.push(tri[t * 3], tri[t * 3 + 1], tri[t * 3 + 2]); const s = simp(H.parts.corps, i, .22, .03); H.lodMasks[k] = put(s); H.lod2Masks[k] = put(simp(H.parts.corps, i, .08, .1)); console.log(k, i.length / 3, s.length / 3); }
fs.writeFileSync(A + '/humains.bin', Buffer.concat([bin, ...add])); fs.writeFileSync(A + '/humains.json', JSON.stringify(H));
