"""Visages fins : nouvelle tête F5 sculptée dans Blender, peaux de visage de tous les corps MakeHuman, cils un par un, cheveux longs et lisses, iris.

Usage : python tools/build_tetes.py <dossier makehuman-data/package> <sortie> [corps à peindre…]
Écrit tetes.json / tetes.bin, visage_<corps>.webp et visage_<corps>_n.webp, lisses.webp, yeux.webp.
tools/tetes.npz garde la sculpture : sommets des corps F3, F4 et F5, et 478 points du visage attachés aux triangles de la peau
(la même topologie sert à tous les corps, donc les mêmes points tombent au bon endroit sur chacun).
"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__)); src_h = open(_d + '/build_humans.py').read(); exec(compile(src_h[:src_h.index('# ---------------------------------------------------------------- pièces')], 'build_humans.py', 'exec'))
exec(src_h[src_h.index('def quads_to_tris'):src_h.index("for b in ('F1', 'F2'): BODY[b]")]); exec(src_h[src_h.index("for b in ('F1', 'F2'): BODY[b]"):src_h.index('PARTS = {}')]); exec(src_h[src_h.index('def top4(W):'):src_h.index("\nfor name, p in")])
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, distance_transform_edt
bf = FA[FA[:, 5] == 0]; btr, btu = quads_to_tris(bf[:, 1:5]), quads_to_tris(bf[:, 6:10]); HD = WB[:, [BI['head'], BI['eyeL'], BI['eyeR']]].sum(1)
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); bosse = lambda d, s: np.exp(-(d / s) ** 2)
Z = np.load(_d + '/tetes.npz'); GY = {}
for k, b in enumerate(('F3', 'F4', 'F5')): BODY[b] = Z[b].astype(float) / 32767 * 16; GY[b] = float(Z['GY'][k])
semelle = proxy('clothes', 'shoes06', 'S_baskets', push=.015)
for b in ('M1', 'M2', 'F1', 'F2'): GY[b] = semelle.posf(BODY[b])[:, 1].min()
yeuxP, sourP, dentsP = proxy('eyes', 'Low-Poly', 'yeux'), proxy('eyebrows', 'eyebrow001', 'sourcils'), proxy('teeth', 'Teeth_Base', 'dents')
# le héros (M3) et le Baron (M4) ont leur propre maillage : on retrouve leurs sommets de visage par leurs coordonnées d'image
OEIL, ARCADE = {}, {}
for b, n in (('M3', 'heros'), ('M4', 'baron')):
    j = json.load(open(f'{_d}/../assets/{n}.json')); B_ = open(f'{_d}/../assets/{n}.bin', 'rb').read(); lit = lambda t: np.frombuffer(B_, t[2], t[1], t[0]); c = j['parts']['corps_' + n[0].upper()]
    uv = lit(c['uv']).reshape(-1, 2) / c.get('ue', 4096); P = lit(c['pos'][b]).reshape(-1, 3) / 1000; cu = UV[btu]; q = np.stack([.5 + (cu[..., 0] - .752) / .262 * .25, .75 + ((1 - cu[..., 1]) - .383) / .262 * .25], -1); m = ((q[..., 0] > .5) & (q[..., 0] < .75) & (q[..., 1] > .75) & (q[..., 1] < 1)).all(1) & (HD[btr].mean(1) > .3)
    d, i = cKDTree(uv).query(q[m].reshape(-1, 2)); print(b, 'écart des coordonnées', d.max().round(5)); V = np.full((NV, 3), 0.); su = np.unique(btr[m]); V[btr[m].reshape(-1)] = P[i]; re_ = np.setdiff1d(np.unique(btr), su); G = BODY['M1']; di, ii = cKDTree(G[su]).query(G[re_], k=6); ww = 1 / (di + .01); ww /= ww.sum(1, keepdims=True); V[re_] = G[re_] + ((V[su] - G[su])[ii] * ww[..., None]).sum(1); BODY[b] = V; GY[b] = 0.; OEIL[b] = np.array(j['bodies'][b]['joints'][BI['eyeL']]) * 10; ARCADE[b] = lit(j['parts']['sourcils']['pos'][b]).reshape(-1, 3) / 1000; TRI_ = globals().setdefault('TRIS', {}); TRI_[b] = (btr[m], btu[m])
oeil_ = lambda V: next((OEIL[b] for b in OEIL if V is BODY[b]), None) if any(V is BODY[b] for b in OEIL) else joints(V)[BI['eyeL']]
points = lambda V: (V[Z['PT']] * Z['PW'][..., None]).sum(1)
for f in ('tetes_peau', 'tetes_poils'): exec(compile(open(f'{_d}/{f}.py').read(), f + '.py', 'exec'))
VEUT = sys.argv[3:]

# ================================================================ écriture
blob = bytearray(); H = {'bodies': {}, 'parts': {}}
def put(a):
    while len(blob) % 4: blob.append(0)
    o = len(blob); blob.extend(a.tobytes()); return [o, int(a.size), str(a.dtype)]
def pose(e, b, P, N): e['pos'][b] = put(np.round((P - [0, GY[b], 0]) * 1000).astype(np.int16)); e['nrm'][b] = put(np.round(N * 127).astype(np.int8))
V = BODY['F5']; J = joints(V); C = canon(J, {s: jpos(V, 'finger2-1.' + s) for s in 'LR'}, {s: jpos(V, 'finger5-1.' + s) for s in 'LR'}); H['bodies']['F5'] = {'joints': np.round((J - [0, GY['F5'], 0]) * .1, 5).tolist(), 'canon': [np.round(C[x], 6).tolist() for x in BONES]}
e = H['parts']['corps'] = {'pos': {}, 'nrm': {}}; pose(e, 'F5', V[Z['src']], vnormals(V, btr)[Z['src']])
for p in (yeuxP, dentsP): e = H['parts'][p.name] = {'pos': {}, 'nrm': {}}; P = p.posf(V); pose(e, 'F5', P[p.src], vnormals(P, p.tris0)[p.src])

# ---- cils : attachés aux mêmes triangles de paupière sur tous les corps
RV, RW, OF, FC = cils_(BODY['F5'], points(BODY['F5'])); W4 = (WB[RV] * RW[..., None]).sum(1); i4, w4 = top4(W4); D = np.stack([(d[RV] * RW[..., None]).sum(1) for d in EMO.values()]) * .1
e = H['parts']['cils3'] = {'n': len(RV), 'uv': put(np.full((len(RV), 2), 2048, np.int16)), 'si': put(i4), 'sw': put(w4), 'pos': {}, 'nrm': {}, 'idx': put(FC.astype(np.uint16)), 'ev': put(np.arange(len(RV), dtype=np.uint16)), 'ed': put(np.round(D * 100000).clip(-32767, 32767).astype(np.int16))}
for b in ('F1', 'F2', 'F3', 'F4', 'F5', 'M1', 'M2', 'M3', 'M4'): V = BODY[b]; pose(e, b, (V[RV] * RW[..., None]).sum(1) + OF * (.62 if b[0] == 'M' else {'F5': 1, 'F3': .95}.get(b, .82)), np.tile([0, .3, .95], (len(RV), 1)))
print('cils', len(RV), len(FC))

# ---- cheveux longs et lisses, versions allégées comprises
e = None
for b in ('F5', 'F1', 'F2', 'F3', 'F4'):
    V = BODY[b]; P, F, uv, N, sr = cheveux_lisses(V); J = joints(V); NC, NS = COUCHES
    if e is None:
        y0, y1 = J[BI['head']][1] - .75, J[BI['neck']][1] - .7; k = st(y0, y1, P[:, 1]) * .85; W = np.zeros((len(P), len(BONES))); W[:, BI['head']] = 1 - k; W[:, BI['chest']] = k; i4, w4 = top4(W)
        def mailles(couches, pas):
            """triangles d'une version allégée : certaines couches, un segment sur « pas »"""
            F_ = []; o = 0
            for ci, n in enumerate(NC):
                for s in (1, -1):
                    for i in range(n):
                        if ci in couches:
                            q = list(range(0, NS - 1, pas)) + [NS - 1]
                            for a, c in zip(q[:-1], q[1:]): A, B = o + a * 2, o + c * 2; F_ += [(A, A + 1, B), (A + 1, B + 1, B)] if s < 0 else [(A, B, A + 1), (A + 1, B, B + 1)]
                        o += NS * 2
            return np.array(F_, np.uint16)
        e = H['parts']['H_lisses'] = {'n': len(P), 'uv': put(np.round(np.stack([uv[:, 0], 1 - uv[:, 1]], 1) * 4096).astype(np.int16)), 'si': put(i4), 'sw': put(w4), 'pos': {}, 'nrm': {}, 'idx': put(F.astype(np.uint16)), 'lod': put(mailles((0, 1), 2)), 'lod2': put(mailles((0,), 4))}; print('cheveux', len(P), len(F), e['lod'][1] // 3, e['lod2'][1] // 3)
    pose(e, b, P, N)
im = image_cheveux(); Image.fromarray((np.clip(im, 0, 1) * 255).round().astype(np.uint8)).save(OUT + '/lisses.webp', quality=86, alpha_quality=90, method=6, exact=True)
Image.fromarray((np.clip(planche(), 0, 1) * 255).round().astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(OUT + '/yeux.webp', quality=86, method=6)
open(OUT + '/tetes.bin', 'wb').write(bytes(blob)); json.dump(H, open(OUT + '/tetes.json', 'w'), separators=(',', ':')); print('octets', len(blob))

# ================================================================ peaux de visage
def arc(V, dy=0, ep=(.036, .054, .052, .044, .031, .010), pente=0):
    """tracé des sourcils : suit l'arcade du corps (maillage de sourcils MakeHuman)"""
    e = oeil_(V); ip = 2 * e[0]; P = next((ARCADE[b] for b in ARCADE if V is BODY[b]), None); P = sourP.posf(V) if P is None else P; P = P[P[:, 0] > 0]; x, y = P[:, 0] / ip, (P[:, 1] - e[1]) / ip; g = np.linspace(x.min() + .03, x.max() - .02, 6); yy = [y[np.abs(x - a) < .09].mean() for a in g]
    return dict(x=g.tolist(), y=(np.array(yy) + dy + pente * np.linspace(1, -1, 6) - np.array([0, 0, 0, 0, .004, .03])).tolist(), e=list(ep))
FEM, HOM = dict(ep=(.028, .042, .040, .033, .022, .008)), dict(ep=(.040, .058, .060, .052, .036, .014))
STYLES = {
    'F5': dict(levre=[.47, .355, .42], trait=.62, fard=.40, sang=.7, cerne=.8, contour=.7, grains=6, sourcil=dict(x=[.17, .30, .45, .62, .78, .93], y=[.285, .300, .326, .352, .345, .290], e=[.033, .050, .050, .042, .030, .010], n=1150, l=.092, fond=.60)),
    'F3': dict(levre=[.50, .33, .40], trait=.30, fard=.34, sang=.7, contour=.6, grains=4, sourcil=dict(n=900, l=.085, fond=.55, **arc(BODY['F3'], pente=.012, **FEM))),
    'F4': dict(levre=[.46, .32, .38], trait=.12, fard=.22, sang=.7, contour=.4, grains=5, sourcil=dict(n=850, l=.085, fond=.50, **arc(BODY['F4'], pente=.010, **FEM))),
    'F1': dict(levre=[.47, .36, .41], trait=.15, fard=.22, sang=.6, contour=.5, grains=5, sourcil=dict(n=850, l=.085, fond=.50, **arc(BODY['F1'], pente=.016, **FEM))),
    'F2': dict(levre=[.46, .37, .41], fard=.12, cils=.8, sang=.6, cerne=1.2, contour=.4, grains=9, sourcil=dict(n=800, l=.085, fond=.42, **arc(BODY['F2'], pente=.016, **FEM))),
    'M1': dict(levre=[.45, .405, .42], fard=.06, cils=.45, sang=.5, cerne=1.1, contour=.5, pores=1.35, grains=6, rase=.16, sourcil=dict(n=1150, l=.105, fond=.42, **arc(BODY['M1'], pente=.010, **HOM))),
    'M2': dict(levre=[.44, .40, .41], fard=.08, cils=.45, sang=.6, cerne=1.6, contour=.6, pores=1.5, grains=11, rase=.24, relief=1.2, sourcil=dict(n=950, l=.11, fond=.34, **arc(BODY['M2'], pente=.008, **HOM))),
    'M3': dict(levre=[.46, .395, .41], fard=.08, cils=.6, sang=.6, cerne=.9, contour=.6, pores=1.2, grains=4, rase=.05, sourcil=dict(n=1250, l=.10, fond=.50, **arc(BODY['M3'], pente=.006, **HOM))),
    'M4': dict(levre=[.44, .39, .41], fard=.08, cils=.45, sang=.7, cerne=1.4, contour=.6, pores=1.5, grains=8, rase=.05, relief=1.2, sourcil=dict(n=1150, l=.105, fond=.42, **arc(BODY['M4'], pente=.006, **HOM)))}
for b, s in STYLES.items():
    if VEUT and b not in VEUT: continue
    if b in OEIL: base = np.asarray(Image.open(f"{_d}/visage_{'H' if b == 'M3' else 'B'}_nu.webp").convert('RGB').resize((1024, 1024), Image.BICUBIC)).astype(float) / 255
    else: i = Image.open(f'{_d}/../assets/peau_{b[0]}.webp').convert('RGB'); w, h = i.size; base = np.asarray(i.transform((1024, 1024), Image.EXTENT, (VIS[0] * w, VIS[1] * h, (VIS[0] + VIS[2]) * w, (VIS[1] + VIS[2]) * h), Image.BICUBIC)).astype(float) / 255; base[:, int(.94 * 1024):] = base[:, int(.94 * 1024) - 1:int(.94 * 1024)]
    c, n, _ = peindre(BODY[b], points(BODY[b]), s, base); T_ = {'F5': 768}.get(b, 512)
    nom_ = 'visage_' + {'M3': 'H', 'M4': 'B'}.get(b, b)
    for a, nom, q in ((c, nom_, 88), (n, nom_ + '_n', 82)): Image.fromarray((np.clip(a, 0, 1) * 255).round().astype(np.uint8)).resize((T_, T_), Image.LANCZOS).save(f'{OUT}/{nom}.webp', quality=q, method=6)
    print('visage', b, flush=True)

# ---- bord du cou : le trait blanc laissé par l'image d'origine entre le cou et la mâchoire est repris par la peau voisine (à refaire après build_humans.py)
if 'cou' in VEUT:
    V = BODY['M1']; VIS = (0, 0, 1); u, w = UV[btu][..., 0], 1 - UV[btu][..., 1]; f_ = ((u > .752) & (w > .383) & (w < .645)).all(1); _, ok = raster(btr[~f_], btu[~f_], V, 1024); d, nn = distance_transform_edt(~ok, return_indices=True); yy, xx = np.mgrid[0:1024, 0:1024]; b_ = ~ok & (d < 5) & (xx > .74 * 1024) & (yy > .37 * 1024) & (yy < .66 * 1024)
    du = distance_transform_edt(ok); q_ = distance_transform_edt(du < 3, return_distances=False, return_indices=True); z_ = b_ | (ok & (du < 3) & (xx > .74 * 1024) & (yy > .37 * 1024) & (yy < .66 * 1024))
    for s in 'MF': a = np.asarray(Image.open(f'{_d}/../assets/peau_{s}.webp').convert('RGB')).copy(); a[z_] = a[q_[0], q_[1]][z_]; Image.fromarray(a).save(f'{OUT}/peau_{s}.webp', quality=90, method=6); print('cou', s, int(z_.sum()))
