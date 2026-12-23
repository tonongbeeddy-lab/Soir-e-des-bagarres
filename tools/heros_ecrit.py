# Suite de build_heros.py : tenues recoupées sur lui, puis écriture de heros.json et heros.bin.
if 'GEO' not in os.environ:
    print('pièces faites', flush=True)
# gilets, manteaux et combinaison : mêmes coupes que pour M1, posées sur M3 à la place de M2
RC = OUT + '/recoupes.pkl'
if not os.path.exists(RC):
    O2, OUT = OUT, OUT + '/recoupe'; os.makedirs(OUT, exist_ok=True); garde = BODY['M2'], J0['M2'], ENV['M2'], ENVT['M2'], dict(PARTS); BODY['M2'] = Vc; J0['M2'] = J; ENV['M2'] = envelope('M2'); ENVT['M2'] = envT('M2'); del BODY['M3']; r = {}
    for k in [f'M_x_{o}' for o in OVERS] + ['M_plongee']:
        F_ = garde[4][k].raw[1]; JOBS[k](); PP, F2 = PARTS[k].raw; assert (F2 == F_).all(), k; r[k] = PP['M2']; print('recoupe', k, flush=True)
    BODY['M2'], J0['M2'], ENV['M2'], ENVT['M2'] = garde[:4]; BODY['M3'] = Vc; PARTS.clear(); PARTS.update(garde[4]); OUT = O2; pickle.dump(r, open(RC, 'wb'))
for k, P in pickle.load(open(RC, 'rb')).items(): PARTS[k].raw[0]['M3'] = P

blob = bytearray(); H = {'bodies': {}, 'parts': {}, 'masksH': {}}
def put(a):
    while len(blob) % 4: blob.append(0)
    o = len(blob); blob.extend(a.tobytes()); return [o, int(a.size), str(a.dtype)]
REF = json.load(open(_d + '/../assets/humains.json')); RB = open(_d + '/../assets/humains.bin', 'rb').read()
GY = {b: PARTS['S_baskets'].posf(BODY[b])[:, 1].min() for b in ('M1', 'M2', 'M3')}
C = canon(J, {s: jpos(V, 'finger2-1.' + s) for s in 'LR'}, {s: jpos(V, 'finger5-1.' + s) for s in 'LR'}); H['bodies']['M3'] = {'joints': np.round((J - [0, GY['M3'], 0]) * .1, 5).tolist(), 'canon': [np.round(C[x], 6).tolist() for x in BONES]}
def pose(e, b, P, N): e['pos'][b] = put(np.round((P - [0, GY[b], 0]) * 1000).astype(np.int16)); e['nrm'][b] = put(np.round(N * 127).astype(np.int8))
def peaux(e, W): i4, w4 = top4(W); e['si'] = put(i4); e['sw'] = put(w4)

# --- pièces communes : positions de M3 seulement (même topologie que assets/humains)
for name in [f'M_{k}' for k in OUTFIT['M']] + [f'M_x_{o}' for o in OVERS] + ['S_baskets', 'S_cuir', 'yeux', 'sourcils', 'cils', 'dents', 'C_casquette', 'C_beret', 'C_foulard', 'H_afro', 'H_tresses']:
    p = PARTS[name]; r = REF['parts'][name]
    if name in ('yeux', 'sourcils', 'cils', 'dents'): BODY['_'] = VH.copy(); BODY['_'][13380:] = V[13380:]; P, N = p.pos('_'); del BODY['_']
    elif name[:2] in ('C_', 'H_'): B = BODY; BODY = {b: (Vc if b == 'M3' else B[b]) for b in ('M1', 'M3')}; head_part(name, {'C_casquette': cap, 'C_beret': beret, 'C_foulard': wrap, 'H_afro': afro, 'H_tresses': braids}[name]); P, N = PARTS[name].pos('M3'); PARTS[name] = p; BODY = B
    else: P, N = p.pos('M3')
    assert len(P) == r['n'], name; o, n, _ = r['pos']['M1']; a = np.frombuffer(RB, np.int16, n, o).reshape(-1, 3); P1 = p.pos('M1')[0] - [0, GY['M1'], 0]; assert np.abs(P1 * 1000 - a).max() < 3, (name, np.abs(P1 * 1000 - a).max())
    e = H['parts'][name] = {'pos': {}, 'nrm': {}}; pose(e, 'M3', P, N)

# --- corps du héros : ses propres sommets, triangles cachés tenue par tenue
key = np.concatenate([TV.reshape(-1, 1), np.round(TU.reshape(-1, 2) * 16384).astype(int)], 1); uq, iv = np.unique(key, axis=0, return_inverse=True); iv = iv.reshape(-1, 3); sv = uq[:, 0]
vu = np.any(list(M.values()), 0); us = np.unique(iv[vu]); rm = -np.ones(len(uq), int); rm[us] = np.arange(len(us)); sv = sv[us]; print('corps du héros : sommets', len(us), 'triangles', vu.sum(), 'torse nu', M['torse_baskets'].sum())
e = H['parts']['corps_H'] = {'n': len(us), 'ue': 16384, 'uv': put(uq[us][:, 1:].astype(np.int16)), 'pos': {}, 'nrm': {}, 'tri': put(rm[iv[vu]].astype(np.uint16))}; peaux(e, WT[sv]); pose(e, 'M3', PH[sv], NH[sv])
for k, m in M.items(): H['masksH'][k] = put(np.packbits(m[vu], bitorder='little'))
cvb = np.zeros(NV, np.uint8)
for q, o in enumerate(OVERS):
    u = np.unique(BODYTRI); r = np.zeros(NV, bool); r[u] = cover(f'M_x_{o}', 'M')(BODY['M1'][u], vnormals(BODY['M1'], BODYTRI)[u]); cvb |= (r << q).astype(np.uint8)
cvl = np.concatenate([cvb, cvb[UE[:, 0]] & cvb[UE[:, 1]], np.bitwise_and.reduce(cvb[BQ4], 1)]); e['cv'] = put(cvl[sv])
def morphes(e, base, src, P_, tri_, nr0):
    """Émotions et variantes de visage, reportées depuis les sommets d'origine."""
    D = np.stack([base(d)[src] for d in EMO.values()]) * .1; k = np.where(np.abs(D).max((0, 2)) > 2e-5)[0]; e['ev'] = put(k.astype(np.uint16)); e['ed'] = put(np.round(D[:, k] * 1e5).clip(-32767, 32767).astype(np.int16))
    D = np.stack([base(d)[src] for d in VISAGES]) * .1; NR = np.stack([vnormals(P_ + base(d), tri_)[src] - nr0[src] for d in VISAGES]); k = np.where(np.abs(D).max((0, 2)) > 4e-5)[0]
    e['fv'] = put(k.astype(np.uint16)); e['fd'] = put(np.round(D[:, k] * 1e5).clip(-32767, 32767).astype(np.int16)); e['fn'] = put(np.round(NR[:, k] * 127).clip(-127, 127).astype(np.int8))
morphes(e, lin, sv, PH, FT, NH)

# --- barbe
nB = len(bsrc); e = H['parts']['barbe'] = {'n': nB, 'uv': put(np.round(np.stack([BU[:, 0], 1 - BU[:, 1]], 1) * 4096).astype(np.int16)), 'pos': {}, 'nrm': {}, 'idx': put(BI_.astype(np.uint16)), 'lod': put(BI_[len(inv_):2 * len(inv_)].astype(np.uint16)), 'lod2': put(BI_[len(inv_):2 * len(inv_)][::1].astype(np.uint16))}; peaux(e, WB[bsrc])
for b in ('M1', 'M2', 'M3'): P, N = barbe_pos(VH if b == 'M3' else BODY[b]); pose(e, b, P, N)
morphes(e, lambda d: d, bsrc, V, btr, vnormals(V, btr)); print('barbe', nB, len(BI_))

# --- bonnet, tresses, bandages, jogging
def piece(name, f, bs, W=None):
    res = {b: f(b) for b in bs}; P0_, F, uv = res[bs[0]][:3]; e = H['parts'][name] = {'n': len(P0_), 'uv': put(np.round(np.clip(uv, -7.9, 7.9) * 4096).astype(np.int16)), 'pos': {}, 'nrm': {}, 'idx': put(F.astype(np.uint16))}
    peaux(e, res[bs[0]][3] if len(res[bs[0]]) > 3 else np.eye(len(BONES))[[BI['head']] * len(P0_)])
    for b in bs: P, F_ = res[b][:2]; assert F_.shape == F.shape; pose(e, b, P, vnormals(P, F_))
    print(name, len(P0_), len(F)); return res
MB = ['M1', 'M2', 'M3']; B3 = {**{b: BODY[b] for b in MB}, 'M3': VH}
def couture(P, F, nu, nr):   # normales continues à la couture arrière du bonnet
    return P
piece('C_durag', lambda b: bonnet_(B3[b]), MB); piece('H_vanilles', lambda b: vanilles(B3[b], 64, False), MB); piece('H_nuque', lambda b: vanilles(B3[b], 22, True), MB)
JB = {b: joints(BODY[b]) for b in ('M1', 'M2')}; JB['M3'] = J; P_, F_, u_b, W_b = poignets(VH, J); piece('A_bandes', lambda b: (P_, F_, np.stack([u_b[:, 0], 1 - u_b[:, 1]], 1), W_b), ['M3'])
p = PARTS['M_torse']; e = H['parts']['M_torse'] = {'n': len(p.src), 'uv': put(np.round(np.clip(p.uv, 0, 1) * 4096).astype(np.int16)), 'pos': {}, 'nrm': {}, 'idx': put(p.idx.astype(np.uint16))}; peaux(e, p.W); P, N = p.pos('M3'); pose(e, 'M3', P, N); print('jogging', len(p.src), len(p.idx))
# deux lots : ce qu'il faut à l'accueil, et les tenues téléchargées ensuite (liste TARD de js/humains.js)
import re
TARD = set(re.findall(r"'(\w+)'", re.search(r'TARD = \[(.*?)\]', open(_d + '/../js/humains.js').read())[1])); brut = bytes(blob)
def lot(nom, h):
    b2 = bytearray()
    def copie(o):
        if isinstance(o, list) and len(o) == 3 and isinstance(o[2], str):
            while len(b2) % 4: b2.append(0)
            n = len(b2); b2.extend(brut[o[0]:o[0] + o[1] * np.dtype(o[2]).itemsize]); return [n, o[1], o[2]]
        return [copie(v) for v in o] if isinstance(o, list) else {k: copie(v) for k, v in o.items()} if isinstance(o, dict) else o
    h = copie(h); open(f'{OUT}/{nom}.bin', 'wb').write(bytes(b2)); json.dump(h, open(f'{OUT}/{nom}.json', 'w'), separators=(',', ':')); print(nom, len(b2))
tard = {k: v for k, v in H['parts'].items() if k[2:] in TARD}; lot('herost', {'parts': tard}); lot('heros', {**H, 'parts': {k: v for k, v in H['parts'].items() if k not in tard}})
