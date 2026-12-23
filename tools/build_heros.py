"""Le héros, sculpté dans Blender : corps d'athlète (M3), barbe, bonnet, petites tresses, bandages et jogging ; torse nu ou habillé.

Usage : python tools/build_heros.py <dossier makehuman-data/package> <sortie> [image des tatouages]
Écrit heros.json / heros.bin et les textures peau_H, visage_H, pec_H, tatou_*, barbe, bandes, C_durag et M_torse.
Les tenues d'homme existantes sont réajustées sur lui : mêmes sommets que le lot commun, seules les positions sont écrites.
"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _d)
SOURCE = open(_d + '/build_humans.py').read()
exec(compile(SOURCE[:SOURCE.index("# ---------------------------------------------------------------- ce que chaque gilet")], 'build_humans.py', 'exec'))
SUITE = SOURCE[SOURCE.index("def top4(W):"):]; exec(SUITE[:SUITE.index("\nfor name, p in")])
from heros_muscles import muscles, st, g as cloche
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
rng = np.random.default_rng(12)

# ================================================================ morphologie
def both(n): return T('armslegs/l-' + n) + T('armslegs/r-' + n)
V = V0 + macro('male', 'young', 'max', 'average')
V = V + T('torso/torso-vshape-more') * .55 + T('torso/torso-muscle-pectoral-incr') * .55 + T('torso/torso-muscle-dorsi-incr') * .6 + T('stomach/stomach-tone-incr') * .8 + T('stomach/stomach-pregnant-decr') * .55 \
      + both('upperarm-muscle-incr') * .75 + both('upperarm-shoulder-muscle-incr') * .7 + both('lowerarm-muscle-incr') * .6 + both('upperleg-muscle-incr') * .3 + both('lowerleg-muscle-incr') * .3
V = V + CALME + Fv(cheek_volume_deflate=.25, cheek_bones_out=.35, chin_width_max=.35, chin_height_max=.1, chin_prominent_more=.2, chin_bones_out=.35, nose_scale_horiz_incr=.18, nose_flaring_incr=.2, nose_volume_potato=.15, mouth_lowerlip_volume_inflate=.22, mouth_upperlip_volume_inflate=.35, mouth_scale_horiz_incr=.25, forehead_scale_vert_more=.15) \
      + E(mouth_corner_puller=.62, eye_LR_slit=.10, eyebrows_LR_extern_up=.2)
J = joints(V); BQ4, UQ4 = bf[:, 1:5], bf[:, 6:10]; nq = len(BQ4)
BR = [BI[x + s] for s in 'LR' for x in ('uarm', 'farm', 'hand', 'fing1', 'fing2', 'thumb')]

# --- une passe de Catmull-Clark : buste et bras gardent la version fine, le reste ses sommets d'origine
ed = np.sort(np.concatenate([BQ4[:, [i, (i + 1) % 4]] for i in range(4)]), 1); UE, inv = np.unique(ed, axis=0, return_inverse=True); inv = inv.reshape(-1).reshape(4, nq).T
cnt = np.bincount(inv.reshape(-1), minlength=len(UE)); NT = NV + len(UE) + nq; EI = NV + inv; CI = NV + len(UE) + np.arange(nq)
def lin(X): return np.concatenate([X, X[UE].mean(1), X[BQ4].mean(1)])
def catmull(X):
    fp, em = X[BQ4].mean(1), X[UE].mean(1); ef = np.zeros_like(em); np.add.at(ef, inv.reshape(-1), np.repeat(fp, 4, 0)); ef /= cnt[:, None]; ep = np.where((cnt == 2)[:, None], (em + ef) / 2, em)
    F_, R_, v1, v2 = np.zeros_like(X), np.zeros_like(X), np.zeros(NV), np.zeros(NV); np.add.at(F_, BQ4.reshape(-1), np.repeat(fp, 4, 0)); np.add.at(v1, BQ4.reshape(-1), 1)
    for k in (0, 1): np.add.at(R_, UE[:, k], em); np.add.at(v2, UE[:, k], 1)
    v = np.maximum(v1, 3)[:, None]; Y = (F_ / np.maximum(v1, 1)[:, None] + 2 * R_ / np.maximum(v2, 1)[:, None] + (v - 3) * X) / v; b = v1 == 0; b[UE[cnt != 2].reshape(-1)] = True; Y[b] = X[b]; return np.concatenate([Y, ep, fp])
buste = WB[:, [BI[b] for b in ('hips', 'spine', 'chest', 'clavL', 'clavR', 'uarmL', 'uarmR', 'farmL', 'farmR')]].sum(1); wT = np.clip(lin(buste) * 1.6 - .5, 0, 1); WT = lin(WB); Pl = lin(V); P0 = Pl * (1 - wT[:, None]) + catmull(V) * wT[:, None]
FQ = np.concatenate([np.stack([BQ4[:, i], EI[:, i], CI, EI[:, (i + 3) % 4]], 1) for i in range(4)]); FT = quads_to_tris(FQ); N0 = vnormals(P0, FT)
relief = lambda P, N, W: muscles(P, N, W, J, BI, W[:, BR].sum(1))
hv = relief(P0, N0, WT) * wT; PH = P0 + N0 * hv[:, None]; NH = vnormals(PH, FT); VH = V.copy(); VH[:NV] = PH[:NV]
# corps pour les vêtements : muscles adoucis, points d'appui des tissus déplacés avec la peau
Vc = VH.copy(); nb_ = adj(BODYTRI, NV); u_ = np.unique(BODYTRI); tr_ = np.clip(WB[:, [BI[b] for b in ('hips', 'spine', 'chest', 'clavL', 'clavR')]].sum(1), 0, 1)[u_, None]
for i in range(16): Vc[u_] += ((nb_ @ Vc)[u_] - Vc[u_]) * .5 * (1 if i < 3 else tr_)     # le tissu tend un pont au-dessus des creux du torse
n_ = vnormals(Vc, BODYTRI)[u_]; k_ = np.clip(((VH - Vc)[u_] * n_).sum(1), 0, .4)[:, None]; Vc[u_] += n_ * (k_ + .015)
y_ = Vc[u_][:, 1]; Vc[u_, 2] -= np.clip(Vc[u_][:, 2], 0, 2) * .10 * np.exp(-((y_ - 1.7) / .8) ** 2) * tr_[:, 0]      # ventre plat
dl = Vc - V; aide = np.setdiff1d(np.arange(NV), u_); kd = cKDTree(V[u_]); di, ii = kd.query(V[aide], k=4); ww = 1 / (di + .05); ww /= ww.sum(1, keepdims=True); Vc[aide] = V[aide] + (dl[u_[ii]] * ww[..., None]).sum(1) * (di[:, :1] < 1.2)
BODY['M3'] = Vc
gy = PARTS['S_baskets'].posf(V)[:, 1].min(); print('taille', round((V[:13380, 1].max() - gy) * .1, 3), 'épaules', round(np.ptp(VH[u_][VH[u_][:, 1] > 5.9][:, 0]) * .1, 2), 'tour de taille ~', round(np.ptp(VH[u_][abs(VH[u_][:, 1] - 3) < .1][:, 0]) * .1, 2))

# ================================================================ atlas : le bras tatoué (.066, .262, .138) prend la place des jambes, toujours couvertes ; corps [0,0,.5], visage [.5,.75,.25] à gauche, pectoral tatoué [.75,.75,.25]
CV, CP, CB = (.5, .75, .25), (.75, .75, .25), (.066, .262, .138); VIS = (.752, .383, .262); PEC = (-2.52, 4.62, 2.5)   # découpe du visage dans l'image MakeHuman ; du pectoral dans la pose de repos
uc = UV[UQ4].copy(); uc[..., 1] = 1 - uc[..., 1]                    # par coin, v vers le bas
uf = np.stack([np.stack([uc[:, i], (uc[:, i] + uc[:, (i + 1) % 4]) / 2, uc.mean(1), (uc[:, i] + uc[:, (i + 3) % 4]) / 2], 1) for i in range(4)])   # (4, nq, 4, 2)
fin = wT[BQ4].mean(1) > .5; fin &= P0[BQ4][:, :, 1].mean(1) > 1.5
vois = np.zeros(len(UE), bool); vois[inv[fin].reshape(-1)] = True
in_v = ((uc[..., 0] > VIS[0]) & (uc[..., 0] < VIS[0] + VIS[2]) & (uc[..., 1] > VIS[1]) & (uc[..., 1] < VIS[1] + VIS[2])).all(1) & (WB[BQ4][..., BI['head']].mean(1) > .3)
xp = (PH[BQ4][..., 0] - PEC[0]) / PEC[2]; yp = 1 - (PH[BQ4][..., 1] - PEC[1]) / PEC[2]; in_p = fin & ((xp > .012) & (xp < .985) & (yp > .012) & (yp < .988)).all(1) & (NH[BQ4][..., 2] > .30).all(1)
def bras_(P):
    """Autour du bras gauche : avancée (0 épaule, 1 coude) et angle en degrés (0 devant, 90 dehors)."""
    a, e = J[BI['uarmL']], J[BI['farmL']]; ax = (e - a) / np.linalg.norm(e - a); f = np.array([0, 0, 1.]) - ax * ax[2]; f /= np.linalg.norm(f); o = np.cross(ax, f); o *= np.sign(o[0]); q = P - a; return q @ ax / np.linalg.norm(e - a), np.degrees(np.arctan2(q @ o, q @ f))
BT, BA = (-.14, 1.10), (-30, 205)      # partie du bras rangée dans sa propre case
tb_, ab_ = bras_(PH[BQ4]); ab_ = np.where(ab_ < -80, ab_ + 360, ab_); ub, vb = (tb_ - BT[0]) / BT[1], (ab_ - BA[0]) / BA[1]; in_b = fin & (WB[BQ4][..., BI['uarmL']] > .45).all(1) & ((ub > .01) & (ub < .99) & (vb > .01) & (vb < .99)).all(1) & ~in_p
case = np.where(in_v, 1, np.where(in_p, 2, np.where(in_b, 3, 0))); print('faces fines', fin.sum(), 'visage', in_v.sum(), 'pectoral', in_p.sum(), 'bras', in_b.sum())
def versatlas(u, c, P):
    """Coordonnées de l'atlas entier (v vers le bas) selon la case."""
    if c == 1: return np.stack([CV[0] + (u[..., 0] - VIS[0]) / VIS[2] * CV[2], CV[1] + (u[..., 1] - VIS[1]) / VIS[2] * CV[2]], -1)
    if c == 2: return np.stack([CP[0] + (P[..., 0] - PEC[0]) / PEC[2] * CP[2], CP[1] + (1 - (P[..., 1] - PEC[1]) / PEC[2]) * CP[2]], -1)
    if c == 3: t, a = bras_(P); a = np.where(a < -80, a + 360, a); return np.stack([CB[0] + (t - BT[0]) / BT[1] * CB[2], CB[1] + (a - BA[0]) / BA[1] * CB[2]], -1)
    return u * .5
# triangles du corps cachés, tenue par tenue
cache = WB[:, [BI['hips'], BI['spine'], BI['thighL'], BI['thighR']]].sum(1) > .5; hid = cache & (V0[:, 1] > -9); MQ = {}
for k in [*OUTFIT['M'], 'torse']:
    for sh_ in ('baskets', 'cuir'):
        if k == 'torse': vq = ~(PARTS['S_' + sh_].delv | ((V[:, 1] < 1.62) & (WB[:, BR].sum(1) < .5)))[BQ4].any(1)
        else: d_ = PARTS[f'M_{k}'].delv | PARTS[f'S_{sh_}'].delv | hid; t = ~d_[btr].any(1); vq = t[:nq] | t[nq:]
        if k in ('tee', 'salopette'):   # le bras continue sous la manche courte, qui bâille sur lui
            for _ in range(2): m_ = np.zeros(NV, bool); m_[BQ4[vq & (WB[BQ4][..., [BI['uarmL'], BI['uarmR']]].sum(-1).mean(1) > .5)].reshape(-1)] = True; vq = vq | (m_[BQ4].any(1) & (WB[BQ4][..., [BI['uarmL'], BI['uarmR']]].sum(-1).mean(1) > .6))
        MQ[f'{k}_{sh_}'] = vq
voir = np.any(list(MQ.values()), 0)
TV, TU, TM, TC, TP = [], [], [], [], []     # sommets, uv atlas, uv MakeHuman, case, quadrilatère parent
for q in np.where(voir)[0]:
    c = case[q]
    if fin[q]:
        for i in range(4):
            v = FQ[i * nq + q]; m = uf[i, q]; a = versatlas(m, c, PH[v])
            for t in ((0, 1, 2), (0, 2, 3)): t = list(t); TV.append(v[t]); TU.append(a[t]); TM.append(m[t]); TC.append(c); TP.append(q)
    else:
        o = [q_ for i in range(4) for q_ in ([(BQ4[q, i], uc[q, i])] + ([(EI[q, i], (uc[q, i] + uc[q, (i + 1) % 4]) / 2)] if vois[inv[q, i]] else []))]
        if len(o) == 4: L_ = [(o[0], o[1], o[2]), (o[0], o[2], o[3])]
        else: ce = (CI[q], uc[q].mean(0)); L_ = [(ce, o[i], o[(i + 1) % len(o)]) for i in range(len(o))]
        for t in L_: v = np.array([x[0] for x in t]); m = np.array([x[1] for x in t]); TV.append(v); TU.append(versatlas(m, c, PH[v])); TM.append(m); TC.append(c); TP.append(q)
TV, TU, TM, TC, TP = map(np.array, (TV, TU, TM, TC, TP)); M = {k: m[TP] for k, m in MQ.items()}

# ================================================================ textures de peau
IMP = np.asarray(Image.open(_d + '/../assets/peau_M.webp').convert('RGB')).astype(float) / 255
def cible(n): return np.abs(T(n)).sum(1)
lev = cible('mouth/mouth-lowerlip-volume-inflate') + cible('mouth/mouth-upperlip-volume-inflate'); lev = lin(np.clip(lev / np.percentile(lev[lev > 0], 70), 0, 1)[:, None])[:, 0]
mam = np.abs(T('breast/nipple-size-max')).sum(1) > 0; cm = P0[:NV][mam & (V[:, 0] > 0)].mean(0)
def barbe_m(P):
    """Forme de la barbe : 0 à 1, dessinée sur le visage (favoris, mâchoire, menton, moustache)."""
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; e = .035
    haut = np.interp(z, [.42, .58, .76, .88, 1.02, 1.18, 1.36, 1.50, 1.62], [8.2, 9.35, 9.35, 8.42, 8.17, 8.05, 8.0, 7.96, 7.88]); bas = np.interp(z, [.3, .55, .9, 1.3, 1.6], [8.3, 7.85, 7.52, 7.38, 7.34]); a = st(haut + e, haut - e, y) * st(bas - .10, bas + .10, y) * st(.36, .50, z) * (1 - .55 * st(8.55, 9.05, y))
    coin = st(.60, .54, x) * st(.37, .44, x) * st(8.27, 8.19, y) * st(7.7, 7.8, y) * st(1.1, 1.2, z)            # du coin des lèvres à la mâchoire
    mou = st(.50, .42, x) * st(8.185 + .02 * 0, 8.215, y + .07 * x) * st(8.335, 8.30, y + .13 * x) * st(1.3, 1.4, z); so = st(.16, .10, x) * st(7.95, 7.91, y) * st(1.3, 1.4, z)
    return np.maximum.reduce([a, coin, mou * .92, so])
def bake(c, S, x0, y0, taille):
    """Attributs interpolés pour une case de l'atlas."""
    m = TC == c; tv = TV[m]; uv = (TU[m] - [x0, y0]) / taille; uv = np.stack([uv[..., 0], 1 - uv[..., 1]], -1); idx = np.arange(len(tv) * 3).reshape(-1, 3)
    A = np.concatenate([P0, N0, WT[:, BR].sum(1)[:, None], WT[:, [BI['head']]], hv[:, None], lev[:, None], wT[:, None]], 1)[tv]; A = np.concatenate([A, TM[m]], -1)
    return raster(uv.reshape(-1, 2), idx, A, S)
def bruit(S, s): n = gaussian_filter(rng.normal(size=(S, S)), s); return n / n.std()
sens = lambda a, sx, sy: gaussian_filter(a, (sy, sx))
def peau(c, S, x0, y0, taille, nom, qn=90):
    A = bake(c, S, x0, y0, taille); P, N, wa, wh, h, lv, wt, uvm = A[..., :3], A[..., 3:6], A[..., 6], A[..., 7], A[..., 8], A[..., 9], A[..., 10], A[..., 11:13]; sh = P.shape[:2]; f = lambda X: X.reshape(-1, X.shape[-1])
    base = np.stack([map_coordinates(IMP[..., k], [uvm[..., 1] * 1024 - .5, uvm[..., 0] * 1024 - .5], order=3, mode='nearest') for k in range(3)], -1); corps_ = (uvm[..., 0] < .62) & (uvm[..., 1] < .80); q = st(.60, .635, uvm[..., 0]); q = np.where(uvm[..., 1] > .80, 1, q)[..., None]
    neutre = np.array([.5, .5, .5]); gr = (base @ [.3, .59, .11])[..., None]; base = gr * np.array([1.03, 1, .96]) + (base - gr) * .45; col = neutre + (base - neutre) * np.where(corps_[..., None], .25, .85)
    W_ = np.zeros((P[..., 0].size, len(BONES))); W_[:, BI['uarmL']] = wa.reshape(-1); H_ = relief(f(P), f(N) / np.maximum(np.linalg.norm(f(N), axis=1, keepdims=True), 1e-6), W_).reshape(sh) * wt
    dm = {0: 13.3e-3, 1: 3.6 / S, 2: PEC[2] / S, 3: 3.0 / S}[c]; k = .16 / dm                                          # dm par pixel, à peu près
    H_ = gaussian_filter(H_, .055 / dm)
    creux = np.clip((gaussian_filter(H_, k) - H_) * 4.2, -.25, 1); ch = np.array([.62, .80, .88])                   # les creux tirent vers le rouge sombre
    col = col * (1 - np.clip(creux, 0, 1)[..., None] * ch * .62) * (1 + np.clip(-creux, 0, 1)[..., None] * .35)
    col = col * (1 + bruit(S, 1.2)[..., None] * .012 + bruit(S, .10 / dm)[..., None] * np.array([.020, .028, .030]) + bruit(S, .6 / dm)[..., None] * np.array([.022, .030, .034]))
    r = np.hypot(np.abs(P[..., 0]) - cm[0], P[..., 1] - cm[1]) * np.where(N[..., 2] > .2, 1, 9); ar = st(.150, .105, r + bruit(S, .02 / dm) * .006); col = col * (1 - ar[..., None] * np.array([.34, .46, .48])); 
    d = gaussian_filter(H_ - h, .05 / dm) * .8 + ar * .008 + .012 * st(.045, .02, r)
    # veines : avant-bras, biceps, bas-ventre
    v = bruit(S, .30 / dm); ve = np.exp(-(v / .055) ** 2) * st(.3, .8, wa) * st(5.9, 5.3, P[..., 1]); ve = gaussian_filter(ve, .012 / dm); d = d + ve * .011; col = col * (1 - ve[..., None] * np.array([.05, .02, .0]))
    po = bruit(S, .9 if c else .7) - bruit(S, 2.0) * .6; d = d + po * (.0008)
    if c == 1:                                                                                                          # visage : lèvres, pommettes, grain
        ax_, y_ = np.abs(P[..., 0]), P[..., 1]; L_ = np.maximum(st(.45, .8, lv), .4 * st(.36, .31, ax_) * st(8.16, 8.13, y_) * st(8.03, 8.06, y_) * st(1.2, 1.3, P[..., 2]))[..., None]; g_ = col @ np.array([.3, .59, .11]); col = col * (1 - L_) + (g_[..., None] * np.array([1.02, .78, .74])) * L_
        d = d + st(.3, .8, lv) * sens(rng.normal(size=sh), 6, .8) * .012; e = gaussian_filter(col, (1.4, 1.4, 0)); col = np.clip(col + (col - e) * .8, 0, 1) * (1 + po[..., None] * .012)
    Image.fromarray((np.clip(col, 0, 1) * 255).round().astype(np.uint8)).save(f'{OUT}/{nom}.webp', quality=qn, method=6)
    # relief fin, en unités de surface
    dP = [np.linalg.norm(np.gradient(P, axis=a), axis=-1) for a in (1, 0)]
    gx = np.gradient(d, axis=1) / np.clip(dP[0], dm * .4, dm * 3); gy_ = np.gradient(d, axis=0) / np.clip(dP[1], dm * .4, dm * 3); lim = 1.2; nm = np.stack([-np.clip(gx, -lim, lim), np.clip(gy_, -lim, lim), np.ones(sh)], -1); nm /= np.linalg.norm(nm, axis=-1, keepdims=True)
    Image.fromarray(((nm * .5 + .5) * 255).round().astype(np.uint8)).save(f'{OUT}/{nom}_n.webp', quality=68, method=6); return A
if 'GEO' not in os.environ:
    A0 = peau(0, 1024, 0, 0, .5, 'peau_H'); A1 = peau(1, 512, *CV, 'visage_H'); A2 = peau(2, 512, *CP, 'pec_H', 88); A3 = peau(3, 384, *CB, 'bras_H', 88)
    np.savez(OUT + '/cartes.npz', A0=A0.astype(np.float32), A1=A1.astype(np.float32), A2=A2.astype(np.float32), A3=A3.astype(np.float32))
print('peau faite', flush=True)
exec(compile(open(_d + '/heros_pieces.py').read(), 'heros_pieces.py', 'exec'))
