"""Deux personnages sculptés dans Blender : l'actrice de l'histoire (corps F3) et la vendeuse de pain de la place de l'Amazone (corps F4).

Usage : python tools/build_filles.py <dossier makehuman-data/package> <sortie>
Écrit filles.json / filles.bin et leurs textures (visages, crâne natté, F_robe_polo, F_camo, C_bonnet, chaussures, accessoires).
La robe polo et l'ensemble camouflage sont aussi coupés pour les corps F1 et F2 : toutes les joueuses peuvent les porter.
"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _d)
SOURCE = open(_d + '/build_humans.py').read()
exec(compile(SOURCE[:SOURCE.index("# ---------------------------------------------------------------- ce que chaque gilet")], 'build_humans.py', 'exec'))
SUITE = SOURCE[SOURCE.index("def top4(W):"):]; exec(SUITE[:SUITE.index("\nfor name, p in")])
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
rng = np.random.default_rng(21); st = ss
def both(n): return T('armslegs/l-' + n) + T('armslegs/r-' + n)
def yeux2(**k): return sum((w * (T('eyes/l-eye-' + n.replace('_', '-')) + T('eyes/r-eye-' + n.replace('_', '-'))) for n, w in k.items()), np.zeros((NV, 3)))
def tete(**k): return sum((w * T('head/head-' + n.replace('_', '-')) for n, w in k.items()), np.zeros((NV, 3)))
bosse = lambda d, s: np.exp(-(d / s) ** 2)

# ================================================================ silhouettes
ed_ = np.unique(np.sort(np.concatenate([bf[:, [1, 2]], bf[:, [2, 3]], bf[:, [3, 4]], bf[:, [4, 1]]]), 1), axis=0)
TRONC = np.clip(WB[:, [BI[b] for b in ('hips', 'spine', 'chest', 'thighL', 'thighR')]].sum(1), 0, 1)
def galbe(V, taille, creux, arriere, haut, hanche, buste):
    """Sculpture du buste : taille resserrée, puis volumes des hanches et de l'arrière en champs lisses."""
    J = joints(V); hj = J[BI['thighL']]; hy = hj[1]; wy = J[BI['spine']][1] + .45; k = bosse(V[:, 1] - wy, .95) * TRONC
    V[:, 0] *= 1 - taille * k; V[:, 2] -= (V[:, 2] - J[BI['spine']][2]) * creux * k; cz = hj[2]
    for sx in (1, -1):
        d = V - np.array([sx * .80, hy - .30, cz - 1.05]); r2 = (d[:, 0] / 1.15) ** 2 + (d[:, 1] / 1.45) ** 2 + (d[:, 2] / 1.45) ** 2
        w = np.exp(-r2 * .8) * TRONC * np.clip((cz + .25 - V[:, 2]) / 1.0, 0, 1) ** 1.2; V[:, 2] -= arriere * w; V[:, 1] += haut * w
    k = bosse(V[:, 1] - (hy - .75), 1.7) * TRONC * np.clip(np.abs(V[:, 0]) / 1.2, 0, 1) ** 1.5; V[:, 0] *= 1 + hanche * k
    m = (np.clip((V[:, 1] - (hy - 3.2)) / .8, 0, 1) * np.clip((wy + .9 - V[:, 1]) / .8, 0, 1) * TRONC)[:, None] * .5
    for it in range(14):
        A = np.zeros_like(V); n = np.zeros(NV)
        for i, j in ((0, 1), (1, 0)): np.add.at(A, ed_[:, i], V[ed_[:, j]]); np.add.at(n, ed_[:, i], 1)
        D = np.where(n[:, None] > 0, A / np.maximum(n, 1)[:, None] - V, 0); V = V + D * m * (1 if it % 2 == 0 else -.92)
    return buste_simple(V, buste)
def corps_(poids, fesses, cuisses, mollets, bras):
    return V0 + macro('female', 'young', 'average', 'average') * (1 - poids) + macro('female', 'young', 'average', 'max') * poids + T('buttocks/buttocks-volume-incr') * fesses + T('hip/hip-scale-horiz-incr') * fesses * .5 + T('hip/hip-scale-depth-incr') * fesses * .26 \
        + both('upperleg-fat') * cuisses + both('upperleg-scale-horiz-incr') * cuisses * .45 + both('upperleg-scale-depth-incr') * cuisses * .6 + both('lowerleg-fat') * mollets + both('upperarm-fat') * bras + T('stomach/stomach-tone-incr') * .9 + CALME
def nez(**k): return Fv(**{'nose_' + a: b for a, b in k.items()})
def bouche(**k): return Fv(**{'mouth_' + a: b for a, b in k.items()})
# ---- visages : mesures relevées sur les images, puis les réglages du visage sont résolus pour les atteindre
def _m(n, q): a = np.abs(T(n)).sum(1); return np.where(a > np.percentile(a[a > 0], q))[0]
LEVm, NEZm = np.union1d(_m('mouth/mouth-lowerlip-volume-inflate', 45), _m('mouth/mouth-upperlip-volume-inflate', 45)), _m('nose/nose-flaring-incr', 50); CILS = PARTS['cils']; TETEm = np.unique(btr); TETEm = TETEm[WB[TETEm, BI['head']] > .5]
def mesures(V):
    """Écart des yeux, largeurs œil, nez, bouche ; hauteur des lèvres ; œil-nez, œil-bouche, bouche-menton ; largeur du visage aux yeux et à la bouche (dm)."""
    e = joints(V)[BI['eyeL']]; c = CILS.posf(V)[np.unique(CILS.tris0)]; c = c[c[:, 0] > 0]; L, N, q = V[LEVm], V[NEZm], V[TETEm]; m = L[:, 1].mean(); de_ = lambda y: 2 * q[(np.abs(q[:, 1] - y) < .1) & (q[:, 2] > .35)][:, 0].max()
    return np.array([e[0] * 2, np.ptp(c[:, 0]), np.ptp(N[:, 0]), np.ptp(L[:, 0]), np.ptp(L[:, 1]), e[1] - N[:, 1].min(), e[1] - m, m - q[(q[:, 2] > .8) & (np.abs(q[:, 0]) < .2)][:, 1].min(), de_(e[1]), de_(m)])
REGL = {}
for a_, l_ in (('nose', 'scale-vert-decr scale-vert-incr scale-horiz-decr scale-horiz-incr width3-max width3-min flaring-incr flaring-decr trans-vert-down trans-vert-up'), ('mouth', 'scale-horiz-incr scale-horiz-decr scale-vert-incr scale-vert-decr trans-up trans-down upperlip-volume-inflate lowerlip-volume-inflate upperlip-height-max upperlip-height-min lowerlip-height-max lowerlip-height-min'),
               ('chin', 'height-min height-max width-min width-max triangle bones-in bones-out jaw-drop-less'), ('head', 'scale-horiz-less scale-horiz-more scale-vert-less oval round')):
    for n_ in l_.split(): REGL[a_ + '-' + n_] = T(f'{a_}/{a_}-{n_}')
for n_ in 'move-out move-in size-big size-small move-up move-down'.split(): REGL['eye-' + n_] = T('eyes/l-eye-' + n_) + T('eyes/r-eye-' + n_)
for n_ in 'volume-deflate volume-inflate bones-in bones-out inner-deflate'.split(): REGL['cheek-' + n_] = T('cheek/l-cheek-' + n_) + T('cheek/r-cheek-' + n_)
def ajuste(V, but, style):
    from scipy.optimize import lsq_linear
    V = V + style; m0 = mesures(V); K = list(REGL); A = np.stack([(mesures(V + REGL[k] * .5) - m0) / .5 for k in K], 1); sig = np.array([.02, .02, .02, .025, .02, .02, .025, .025, .05, .06]); r = lsq_linear(np.concatenate([A / sig[:, None], np.eye(len(K)) * .9]), np.concatenate([(but - m0) / sig, np.zeros(len(K))]), (0, 1.1)); D = style + sum(w * REGL[k] for k, w in zip(K, r.x))
    print({k: round(w, 2) for k, w in zip(K, r.x) if w > .05}); return D
NU_ = V0 + macro('female', 'young', 'average', 'average') * .85 + macro('female', 'young', 'average', 'max') * .15 + CALME
# l'actrice : ovale doux, grands yeux en amande, lèvres pleines ; la vendeuse : visage plus rond, petit nez retroussé, front bombé
VIS3 = ajuste(NU_, np.array([.68, .345, .355, .475, .245, .425, .64, .40, 1.46, 1.24]), Fv(cheek_bones_out=.25, cheek_volume_inflate=.22, neck_scale_horiz_less=.4) + nez(point_up=.15) + bouche(cupidsbow_incr=.6, trans_backward=.35) + yeux2(corner2_up=.45) + E(mouth_corner_puller=.12, eye_LR_slit=.18))
VIS4 = ajuste(NU_, np.array([.665, .335, .345, .43, .255, .405, .61, .37, 1.50, 1.32]), Fv(forehead_nubian_more=.3, cheek_volume_inflate=.3, neck_scale_horiz_less=.35) + nez(point_up=.35, curve_concave=.3) + bouche(cupidsbow_incr=.4, trans_backward=.2) + yeux2(corner2_up=.3) + E(eye_LR_slit=.16, mouth_corner_puller=.06))
BODY['F3'] = galbe(corps_(.12, .85, .55, .15, .1) + VIS3, .16, .13, .34, .06, .09, .40)
BODY['F4'] = galbe(corps_(.34, 1.45, 1.05, .5, .42) + VIS4, .20, .18, .80, .12, .11, .42)
def silhouette(V, tete, ep, hx, tx):
    """Tête un peu plus grande et épaules plus étroites, comme sur les images."""
    J = joints(V); w = np.clip(sum(WB[:, BI[k]] for k in ('head', 'eyeL', 'eyeR')), 0, 1)[:, None]; P = V + (V - (J[BI['head']] + [0, -.15, .1])) * w * tete; x = np.abs(V[:, 0]); k = np.maximum(arm(WB), st(.7, 1.9, x) * st(3.4, 4.9, V[:, 1])); P[:, 0] -= np.sign(V[:, 0]) * ep * k * st(0, .6, x); y = V[:, 1]; c_ = 1 - st(.05, .5, arm(WB)); P[:, 0] *= 1 - c_ * (hx * st(2.7, 1.5, y) * st(-7.0, -1.0, y) + tx * bosse(y - 2.95, .8)); return P
BODY['F3'] = silhouette(BODY['F3'], .11, .26, .14, .07); BODY['F4'] = silhouette(BODY['F4'], .13, .22, .12, .02)
BODYTRI_ = np.unique(BODYTRI)
def tour(V, y): q = V[BODYTRI_][(TRONC[BODYTRI_] > .6) & (np.abs(V[BODYTRI_][:, 1] - y) < .12)]; return round(np.ptp(q[:, 0]), 2), round(np.ptp(q[:, 2]), 2)
FILLES = ['F3', 'F4']; FT_ = ['F1', 'F2', 'F3', 'F4']; GY = {}
for b in FT_:
    V = BODY[b]; J0[b] = joints(V); J = J0[b]; GY[b] = PARTS['S_baskets'].posf(V)[:, 1].min(); print(b, np.round(mesures(V), 2), 'taille', round((V[:13380, 1].max() - GY[b]) * .1, 3), 'buste', tour(V, J[BI['chest']][1] + 1.2), 'taille', tour(V, J[BI['spine']][1] + .45), 'hanches', tour(V, J[BI['thighL']][1] - .4))

# ================================================================ écriture
blob = bytearray(); H = {'bodies': {}, 'parts': {}, 'masks': {}}
def put(a):
    while len(blob) % 4: blob.append(0)
    o = len(blob); blob.extend(a.tobytes()); return [o, int(a.size), str(a.dtype)]
def pose(e, b, P, N): e['pos'][b] = put(np.round((P - [0, GY[b], 0]) * 1000).astype(np.int16)); e['nrm'][b] = put(np.round(N * 127).astype(np.int8))
def peaux(e, W): i4, w4 = top4(W); e['si'] = put(i4); e['sw'] = put(w4)
for b in FILLES:
    V = BODY[b]; J = J0[b]; C = canon(J, {s: jpos(V, 'finger2-1.' + s) for s in 'LR'}, {s: jpos(V, 'finger5-1.' + s) for s in 'LR'}); H['bodies'][b] = {'joints': np.round((J - [0, GY[b], 0]) * .1, 5).tolist(), 'canon': [np.round(C[x], 6).tolist() for x in BONES]}
for name in ['corps', 'F_tee', 'S_baskets', 'S_sandales', 'yeux', 'cils', 'dents', 'H_tresses']:
    if name in ('S_sandales', 'H_tresses'): continue
    p = body if name == 'corps' else PARTS[name]; sel = body.keep if p is body else slice(None); e = H['parts'][name] = {'pos': {}, 'nrm': {}}
    for b in FILLES: P, N = p.pos(b); pose(e, b, P[sel], N[sel])
for f in ('filles_visages', 'filles_habits', 'filles_pieces'):
    if os.path.exists(f'{_d}/{f}.py') and f not in os.environ.get('SANS', ''): exec(compile(open(f'{_d}/{f}.py').read(), f + '.py', 'exec')); print(f, 'fait', flush=True)
open(OUT + '/filles.bin', 'wb').write(bytes(blob)); json.dump(H, open(OUT + '/filles.json', 'w'), separators=(',', ':')); print('octets', len(blob))
