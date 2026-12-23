"""Corps d'Afi, sculpté dans Blender : silhouette très ronde, taille marquée, habillée (tee-shirt et jean), longues tresses.

Usage : python tools/build_afi.py <dossier makehuman-data/package> <sortie>
Reprend la topologie de build_humans.py : seuls les sommets propres à Afi sont écrits (assets/afi.*).
"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__))
SOURCE = open(_d + '/build_humans.py').read()
exec(compile(SOURCE[:SOURCE.index("# ---------------------------------------------------------------- ce que chaque gilet")], 'build_humans.py', 'exec'))
SUITE = SOURCE[SOURCE.index("def top4(W):"):]; exec(SUITE[:SUITE.index("\nfor name, p in")])

def both(n): return T('armslegs/l-' + n) + T('armslegs/r-' + n)
V = V0 + macro('female', 'young', 'average', 'average') * .55 + macro('female', 'young', 'average', 'max') * .45
V = V + T('buttocks/buttocks-volume-incr') * 1.5 + T('hip/hip-scale-horiz-incr') * .75 + T('hip/hip-scale-depth-incr') * .4 \
      + both('upperleg-fat') * 1.25 + both('upperleg-scale-horiz-incr') * .6 + both('upperleg-scale-depth-incr') * .8 \
      + both('lowerleg-fat') * .6 + both('upperarm-fat') * .5 + T('stomach/stomach-tone-incr') * .9 + CALME
# visage à elle : pommettes douces, lèvres pleines, menton fin
V = V + Fv(cheek_volume_inflate=.45, cheek_bones_out=.35, chin_width_min=.45, chin_triangle=.3, mouth_lowerlip_volume_inflate=.55, mouth_upperlip_volume_inflate=.55, nose_scale_horiz_decr=.35, nose_point_width_less=.3) \
      + E(mouth_corner_puller=.22, eyebrows_LR_extern_up=.15)
J = joints(V); hj = J[BI['thighL']]; hy = hj[1]; ys = J[BI['spine']][1]; ch = J[BI['chest']][1]
trunk = np.clip(WB[:, [BI['hips'], BI['spine'], BI['chest'], BI['thighL'], BI['thighR']]].sum(1), 0, 1)
g = lambda d, s: np.exp(-(d / s) ** 2)
# sculpture : taille resserrée, puis volumes des hanches et de l'arrière en champs lisses
wy = ys + .45; k = g(V[:, 1] - wy, .95) * trunk
V[:, 0] *= 1 - .21 * k; V[:, 2] -= (V[:, 2] - J[BI['spine']][2]) * .20 * k
cz = hj[2]
for sx in (1, -1):
    c = np.array([sx * .80, hy - .30, cz - 1.05]); d = V - c; r2 = (d[:, 0] / 1.15) ** 2 + (d[:, 1] / 1.45) ** 2 + (d[:, 2] / 1.45) ** 2
    w = np.exp(-r2 * .8) * trunk * np.clip((cz + .25 - V[:, 2]) / 1.0, 0, 1) ** 1.2; V[:, 2] -= .82 * w; V[:, 1] += .12 * w
k = g(V[:, 1] - (hy - .75), 1.7) * trunk * np.clip(np.abs(V[:, 0]) / 1.2, 0, 1) ** 1.5; V[:, 0] *= 1 + .12 * k
# lissage local de la jonction taille-hanches-cuisses
ed = np.unique(np.sort(np.concatenate([bf[:, [1, 2]], bf[:, [2, 3]], bf[:, [3, 4]], bf[:, [4, 1]]]), 1), axis=0)
m = (np.clip((V[:, 1] - (hy - 3.2)) / .8, 0, 1) * np.clip((wy + .9 - V[:, 1]) / .8, 0, 1) * trunk)[:, None] * .5
for it in range(14):
    A = np.zeros_like(V); n = np.zeros(NV)
    for i, j in ((0, 1), (1, 0)): np.add.at(A, ed[:, i], V[ed[:, j]]); np.add.at(n, ed[:, i], 1)
    D = np.where(n[:, None] > 0, A / np.maximum(n, 1)[:, None] - V, 0); V = V + D * m * (1 if it % 2 == 0 else -.92)
V = buste_simple(V, .44); F1 = BODY['F1']; BODY['F3'] = V
Vh = V[np.unique(btr)]; tr = trunk[np.unique(btr)] > .6
def tour(y):
    q = Vh[tr & (np.abs(Vh[:, 1] - y) < .12)]; return round(q[:, 0].max() - q[:, 0].min(), 2), round(q[:, 2].max() - q[:, 2].min(), 2)
print('largeur, profondeur (dm) : poitrine', tour(ch + 1.2), 'taille', tour(wy), 'hanches', tour(hy - .2), tour(hy - .6))

# son short en jean est recoupé sur elle
OUTB = OUT; OUT = OUT + '/afi_t'; os.makedirs(OUT, exist_ok=True); FB.append('F3') if 'F3' not in FB else None; JEAN1 = PARTS['F_jean']; JOBS['jean'](); OUT = OUTB; JP3 = PARTS['F_jean'].raw; assert (JP3[1] == JEAN1.raw[1]).all(); PARTS['F_jean'] = JEAN1; JEAN1.raw[0]['F3'] = JP3[0]['F3']
blob = bytearray(); H = {'bodies': {}, 'parts': {}}
def put(a):
    while len(blob) % 4: blob.append(0)
    o = len(blob); blob.extend(a.tobytes()); return [o, int(a.size), str(a.dtype)]
gy = PARTS['S_baskets'].posf(V)[:, 1].min(); J = joints(V)
C = canon(J, {s: jpos(V, 'finger2-1.' + s) for s in 'LR'}, {s: jpos(V, 'finger5-1.' + s) for s in 'LR'})
H['bodies']['F3'] = {'joints': np.round((J - [0, gy, 0]) * .1, 5).tolist(), 'canon': [np.round(C[x], 6).tolist() for x in BONES]}
print('taille', round((V[:13380, 1].max() - gy) * .1, 3))
# tresses longues, jusqu'au milieu du dos
tp = PARTS['H_tresses']; Pt, Ft, _ = braids(V, L=(3.3, 4.4), jeu=.27); Nt = vnormals(Pt, Ft); tp.pos = lambda b: (Pt[tp.src], Nt[tp.src])
jn = J[BI['neck']][1]; Yt = Pt[tp.src][:, 1]; Wt = np.zeros((len(Yt), len(BONES))); k = np.clip((jn + .45 - Yt) / .9, 0, 1); q = np.clip((ch + .8 - Yt) / 1.6, 0, 1) * .6
Wt[:, BI['head']] = 1 - k; Wt[:, BI['chest']] = k * (1 - q); Wt[:, BI['spine']] = k * q
for name in ['corps', 'F_tee', 'F_jean', 'S_baskets', 'H_tresses', 'yeux', 'sourcils', 'cils', 'dents']:
    p = body if name == 'corps' else PARTS[name]; sel = body.keep if p is body else slice(None); P, N = p.pos('F3'); P = (P[sel] - [0, gy, 0]) * .1; N = N[sel]
    e = H['parts'][name] = {'n': len(P), 'pos': put(np.round(P * 10000).astype(np.int16)), 'nrm': put(np.round(N * 127).astype(np.int8))}
    if name == 'H_tresses': i4, w4 = top4(Wt); e['si'] = put(i4); e['sw'] = put(w4)
    print(name, len(P))
REF = json.load(open(_d + '/../assets/humains.json')); RB = open(_d + '/../assets/humains.bin', 'rb').read(); g1 = PARTS['S_baskets'].posf(F1)[:, 1].min()
for name in H['parts']:   # même topologie que le lot commun ?
    r = REF['parts'][name]; assert r['n'] == H['parts'][name]['n'], name
    if name == 'H_tresses': continue
    p = body if name == 'corps' else PARTS[name]; o, n, _ = r['pos']['F1']; a = np.frombuffer(RB, np.int16, n, o).reshape(-1, 3); P = p.pos('F1')[0]; P = (P[body.keep] if p is body else P) - [0, g1, 0]
    assert np.abs(P * 1000 - a).max() < 2, name
open(OUT + '/afi.bin', 'wb').write(bytes(blob)); json.dump(H, open(OUT + '/afi.json', 'w'), separators=(',', ':')); print('octets', len(blob))
