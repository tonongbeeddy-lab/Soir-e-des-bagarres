// Pièces du Baron (assets/baron.*) : maillages affinés et versions allégées pour le lointain. Usage : node tools/build_lod_baron.mjs <dossier avec baron.json et baron.bin> <chemin meshoptimizer>
import fs from 'fs';
const [,, A, M] = process.argv, { MeshoptSimplifier: S } = await import(M + '/meshopt_simplifier.js'); await S.ready;
const TY = { uint16: Uint16Array, int16: Int16Array, uint8: Uint8Array, int8: Int8Array }, H = JSON.parse(fs.readFileSync(A + '/baron.json')), b = fs.readFileSync(A + '/baron.bin'), get = ([o, n, t]) => new TY[t](b.buffer.slice(b.byteOffset + o, b.byteOffset + o + n * TY[t].BYTES_PER_ELEMENT));
const out = [], nom = { Uint16Array: 'uint16', Int16Array: 'int16', Uint8Array: 'uint8', Int8Array: 'int8' }; let off = 0;
const put = a => { const p = (4 - off % 4) % 4; if (p) { out.push(Buffer.alloc(p)); off += p; } const o = off, q = Buffer.from(a.buffer, a.byteOffset, a.byteLength); out.push(q); off += q.length; return [o, a.length, nom[a.constructor.name]]; };
const simp = (pos, idx, r, err) => Uint16Array.from(S.simplify(Uint32Array.from(idx), Float32Array.from(pos, v => v / 1e4), 3, Math.floor(idx.length * r / 3) * 3, err)[0]);
const R = { M_debardeur: [.62, .22, .07], C_bandana: [.6, .2, .08], A_baron: [.85, .35, .12] };   // garder, loin, très loin
H.lodB = [0]; { const e = H.parts.corps_B, t = get(e.tri), p = get(e.pos.M4), m = get(H.masksB.debardeur_baskets), i = []; for (let k = 0; k < t.length / 3; k++) if (m[k >> 3] >> (k & 7) & 1) i.push(t[k * 3], t[k * 3 + 1], t[k * 3 + 2]); H.lodB = [0, simp(p, i, .17, .03), simp(p, i, .05, .1)]; console.log('corps', i.length / 3, H.lodB[1].length / 3, H.lodB[2].length / 3); }
for (const [n, e] of Object.entries(H.parts)) {
  if (R[n]) {
    const [r0, r1, r2] = R[n], p = get(e.pos.M4), i = simp(p, get(e.idx), r0, .0015), l1 = simp(p, i, r1, .03), l2 = simp(p, i, r2, .1), m = new Map(), g = []; for (const k of i) if (!m.has(k)) { m.set(k, g.length); g.push(k); }
    const t = (a, c) => { const v = get(a), o = new v.constructor(g.length * c); g.forEach((k, q) => { for (let j = 0; j < c; j++) o[q * c + j] = v[k * c + j]; }); return put(o); }, f = a => put(Uint16Array.from(a, k => m.get(k)));
    H.parts[n] = { n: g.length, uv: t(e.uv, 2), pos: { M4: t(e.pos.M4, 3) }, nrm: { M4: t(e.nrm.M4, 3) }, si: t(e.si, 4), sw: t(e.sw, 4), idx: f(i), lod: f(l1), lod2: f(l2) }; console.log(n, e.n, '->', g.length, 'sommets,', i.length / 3, l1.length / 3, l2.length / 3, 'triangles');
  } else for (const k of Object.keys(e)) { if (Array.isArray(e[k])) e[k] = put(get(e[k])); else if (typeof e[k] === 'object') for (const c in e[k]) e[k][c] = put(get(e[k][c])); }
}
for (const k in H.masksB) H.masksB[k] = put(get(H.masksB[k])); H.lodB = H.lodB.map(a => a && put(a));
fs.writeFileSync(A + '/baron.bin', Buffer.concat(out)); fs.writeFileSync(A + '/baron.json', JSON.stringify(H)); console.log('octets', off);
