// Pièces des filles (assets/filles.*) : maillages affinés, sommets inutiles retirés, versions allégées pour le lointain.
// Usage : node tools/build_lod_filles.mjs <dossier avec filles.json et filles.bin> <chemin meshoptimizer> [filles | boite]
import fs from 'fs';
const [,, A, M, NOM = 'filles'] = process.argv, { MeshoptSimplifier: S } = await import(M + '/meshopt_simplifier.js'); await S.ready;
const TY = { uint16: Uint16Array, int16: Int16Array, uint8: Uint8Array, int8: Int8Array }, lire = d => { const H = JSON.parse(fs.readFileSync(d + '.json')), b = fs.readFileSync(d + '.bin'); return [H, ([o, n, t]) => new TY[t](b.buffer.slice(b.byteOffset + o, b.byteOffset + o + n * TY[t].BYTES_PER_ELEMENT))]; };
const [H, get] = lire(A + '/' + NOM), [B, getB] = lire('assets/humains'), out = []; let off = 0; const nom = { Uint16Array: 'uint16', Int16Array: 'int16', Uint8Array: 'uint8', Int8Array: 'int8' };
const put = a => { const p = (4 - off % 4) % 4; if (p) { out.push(Buffer.alloc(p)); off += p; } const o = off, b = Buffer.from(a.buffer, a.byteOffset, a.byteLength); out.push(b); off += b.length; return [o, a.length, nom[a.constructor.name]]; };
const simp = (pos, idx, r, err) => Uint16Array.from(S.simplify(Uint32Array.from(idx), Float32Array.from(pos, v => v / 1e4), 3, Math.floor(idx.length * r / 3) * 3, err)[0]), brins = (i, t, k) => i.filter((_, n) => (n / (t * 3) | 0) % k === 0);
// [garder, loin, très loin] ; brins : triangles par tresse, une sur deux puis une sur trois au loin
const R = { F_robe_polo: [.62, .22, .07], F_camo: [.62, .22, .07], F_ondule: [.55, .2, .07], F_strass: [.55, .2, .07], F_robe_lacets: [.55, .2, .07], F_ventre: [1, .4, .2], S_claquettes: [.5, .2, .08], S_tresse: [.5, .2, .08], C_bonnet: [.6, .2, .08], H_nattes: [1, .4, .2], A_vendeuse: [.8, .3, .1], A_actrice: [.8, .3, .1] };
for (const [n, e] of Object.entries(H.parts)) {
  const fin = { n: e.n, pos: {}, nrm: {} }; let g = null;
  if (e.idx) {
    const [r0, r1, r2] = R[n], P = get(Object.values(e.pos)[0]), br = e.brin; let i = get(e.idx); if (r0 < 1) i = simp(P, i, r0, .002);
    const l1 = br ? simp(P, brins(i, br, 2), r1, .05) : simp(P, i, r1, .03), l2 = br ? simp(P, brins(i, br, 3), r2, .15) : simp(P, i, r2, .1), m = new Map(); g = []; for (const k of i) if (!m.has(k)) { m.set(k, g.length); g.push(k); }
    const f = a => Uint16Array.from(a, k => m.get(k)); fin.n = g.length; fin.idx = put(f(i)); fin.lod = put(f(l1)); fin.lod2 = put(f(l2)); console.log(n, e.n, '->', g.length, 'sommets,', i.length / 3, l1.length / 3, l2.length / 3, 'triangles');
  }
  const t = (a, c) => { const v = get(a); if (!g) return put(v); const o = new v.constructor(g.length * c); g.forEach((k, q) => { for (let j = 0; j < c; j++) o[q * c + j] = v[k * c + j]; }); return put(o); };
  for (const b in e.pos) { fin.pos[b] = t(e.pos[b], 3); fin.nrm[b] = t(e.nrm[b], 3); } if (e.uv) fin.uv = t(e.uv, 2); if (e.si) { fin.si = t(e.si, 4); fin.sw = t(e.sw, 4); } if (!e.idx) delete fin.n; H.parts[n] = fin;
}
const tri = getB(B.parts.corps.tri), P1 = getB(B.parts.corps.pos.F1); H.lodMasks = {}; H.lod2Masks = {};
for (const k in H.masks) { const b = get(H.masks[k]), i = []; for (let t = 0; t < tri.length / 3; t++) if (b[t >> 3] >> (t & 7) & 1) i.push(tri[t * 3], tri[t * 3 + 1], tri[t * 3 + 2]); H.masks[k] = put(b); H.lodMasks[k] = put(simp(P1, i, .22, .03)); H.lod2Masks[k] = put(simp(P1, i, .08, .1)); }
fs.writeFileSync(`${A}/${NOM}.bin`, Buffer.concat(out)); fs.writeFileSync(`${A}/${NOM}.json`, JSON.stringify(H)); console.log('octets', off);
