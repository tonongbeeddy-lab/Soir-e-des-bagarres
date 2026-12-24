# Suite de build_baron.py : bandana, casque, barbe, écriture.
import bisect
HD, CT, TOP = scalp(V); CT = np.array([0, TOP - 1.10, .08]); tt = tree(NU, btr[(WB[btr][..., BI['head']].min(1) > .5)]); YO = J[BI['eyeL']][1]; tete1 = np.eye(len(BONES))[BI['head']]
OREIL = np.where(np.abs(T('ears/l-ear-trans-vert-down')).sum(1) + np.abs(T('ears/r-ear-trans-vert-down')).sum(1) > .02)[0]; OREIL = OREIL[OREIL < 13380]; crane = tree(NU, btr[(WB[btr][..., BI['head']].min(1) > .5) & ~np.isin(btr, OREIL).any(1)])
CRt = btr[(WB[btr][..., BI['head']].min(1) > .5) & ~np.isin(btr, OREIL).any(1)]; CRv = np.unique(CRt)
# ================================================================ bandana : tissu tendu sur le crâne, nœud derrière à droite, deux pans
AN = math.pi + 1.0                                                      # direction du nœud (derrière, vers sa droite)
def bandana():
    nu, nv = 88, 30; P, U = [], []; tm = 2.05
    bord = lambda a: YO + .25 + .03 * math.sin(a) * (math.cos(a) > 0) - .62 * ((1 - math.cos(a)) / 2) ** 1.3
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu + 1):
            a = i / nu * 2 * math.pi + AN; d2 = np.array([math.sin(a), 0, math.cos(a)]); yb = bord(a); lim = math.atan2(1., yb - CT[1])
            for _ in range(6): d_ = d2 * math.sin(lim) + np.array([0, math.cos(lim), 0]); q = rayon(crane, CT, d_, 3); r = np.linalg.norm(q - CT) if q is not None else 1.; lim = math.atan2(math.sqrt(max(r * r - (yb - CT[1]) ** 2, .1)), yb - CT[1])
            th = lim * v ** .95 + .001; d_ = d2 * math.sin(th) + np.array([0, math.cos(th), 0]); q = rayon(crane, CT, d_, 3); r = np.linalg.norm(q - CT) if q is not None else 1.; e = min(i, nu - i) / nu
            pl = .020 * math.sin(v * 21 + 3 * math.cos(a - AN) + 1.2 * math.sin(a * 3)) * st(.35, .75, v) + .024 * math.sin(e * 60 + v * 4) * math.exp(-(e / .16) ** 2) * st(.3, .8, v); P.append(CT + d_ * (r + .062 + .02 * math.sin(math.pi * v) + pl)); U.append((.5 + math.sin(a) * th / tm * .49, .5 - math.cos(a) * th / tm * .49))
    P = np.array(P).reshape(nv + 1, nu + 1, 3); P[:, -1] = P[:, 0]
    for _ in range(3): Q = np.concatenate([P[:, -2:-1], P, P[:, 1:2]], 1); R = (Q[:, :-2] + Q[:, 2:] + Q[:, 1:-1] * 2) / 4; R[1:-1] = (R[:-2] + R[2:] + R[1:-1] * 2) / 4; P = P * .5 + R * .5
    plein = tree(NU, btr[WB[btr][..., BI['head']].min(1) > .5]); sh_ = P.shape
    for _ in range(3):      # rien de la tête ne perce le tissu ; il passe au-dessus du haut de l'oreille
        for j in range(1, nv + 1):
            for i in range(nu + 1):
                q = P[j, i]; h = crane.find_nearest(Vector(q)); nn = np.array(h[1]); g_ = (q - np.array(h[0])) @ nn
                if g_ < .055: P[j, i] = q + nn * (.055 - g_)
        Q = np.concatenate([P[:, -2:-1], P, P[:, 1:2]], 1); R = (Q[:, :-2] + Q[:, 2:] + Q[:, 1:-1] * 2) / 4; P = np.maximum(np.linalg.norm(R - CT, axis=-1, keepdims=True), np.linalg.norm(P - CT, axis=-1, keepdims=True)) * (P - CT) / np.maximum(np.linalg.norm(P - CT, axis=-1, keepdims=True), 1e-6) + CT; P[:, -1] = P[:, 0]
    P[0] = P[0].mean(0); U = np.array(U).reshape(nv + 1, nu + 1, 2); ourl = P[-1] + (CT * [1, 0, 1] + [0, 1, 0] * P[-1] - P[-1]) * .06; P = np.concatenate([P, (P[-1] + [0, -.012, 0])[None] * .5 + (P[-1] * .5)[None], ourl[None]]); U = np.concatenate([U, U[-1:], U[-1:]]); nr = nv + 3; P, U = P.reshape(-1, 3), U.reshape(-1, 2)
    F = np.array([t for j in range(nr - 1) if j != nv for i in range(nu) for A_ in (j * (nu + 1) + i,) for t in ((A_, A_ + nu + 1, A_ + nu + 2), (A_, A_ + nu + 2, A_ + 1))]); F = dehors(P, F, CT); X = [(P, F, U)]
    d = np.array([math.sin(AN), 0, math.cos(AN)]); l = np.array([d[2], 0, -d[0]]); q = P.reshape(nr, nu + 1, 3)[int(nv * .47), 0]; c = q + d * .11 + np.array([0, .05, 0])
    def boule(c, h, B, p=1.):   # nœud : coussins plissés
        u = np.linspace(0, 2 * np.pi, 21); w = np.linspace(-np.pi / 2, np.pi / 2, 11); r = 1 + .10 * np.sin(u * 5)[None] * np.cos(w)[:, None]; s = np.stack([np.cos(w)[:, None] * np.cos(u)[None] * r, np.sin(w)[:, None] * np.ones(21)[None], np.cos(w)[:, None] * np.sin(u)[None] * r], -1).reshape(-1, 3); K = c + (s * h) @ B; f = np.array([t for j in range(10) for i in range(20) for A_ in (j * 21 + i,) for t in ((A_, A_ + 21, A_ + 22), (A_, A_ + 22, A_ + 1))]); X.append((K, dehors(K, f, c), np.stack([.06 + .10 * np.tile(u, 11) / 6.3, .06 + .10 * np.repeat(w, 21) / 3.2 + .05], 1)))
    B = np.stack([l, [0, 1, 0], d]); boule(c + [0, .02, 0], np.array([.21, .18, .15]), B)
    for s, up in ((-1, .9), (1, -.1)):      # pans : l'un se relève au-dessus du nœud, l'autre retombe
        path = []; p = c + l * s * .10; v = l * s * .6 + d * .45 + np.array([0, up, 0])
        for k in range(9): path.append(p.copy()); v = v * .82 + np.array([0, -.12 if s < 0 else -.30, 0]); p = p + v / np.linalg.norm(v) * .085; h = crane.find_nearest(Vector(p)); nn = np.array(h[1]); g_ = (p - np.array(h[0])) @ nn; p = p + nn * max(0, .12 - g_)
        path = np.array(path); K, UU = [], []
        for k, q in enumerate(path):
            tn = path[min(k + 1, 8)] - path[max(k - 1, 0)]; tn /= np.linalg.norm(tn); o = np.cross(tn, d); o /= np.linalg.norm(o); la = np.interp(k, [0, 2, 6, 8], [.07, .19, .25, .10])
            for e_ in (.012, -.012):
                for w in np.linspace(-1, 1, 7): K.append(q + o * w * la + d * (e_ + .035 * math.sin(w * 4 + k * .7) * min(1, k / 3))); UU.append((.88 + w * .09, .06 + .14 * k / 8 + (0 if s < 0 else .74)))
        K = np.array(K); f = []
        for k in range(8):
            for b in (0, 7):
                for i in range(6): A_ = k * 14 + b + i; t = [(A_, A_ + 14, A_ + 15), (A_, A_ + 15, A_ + 1)]; f += t if b == 0 else [x[::-1] for x in t]
        X.append((K, np.array(f), np.array(UU)))
    P, F, U, o = [], [], [], 0
    for a, b, c in X: P.append(a); F.append(b + o); U.append(c); o += len(a)
    return np.concatenate(P), np.concatenate(F), np.concatenate(U), len(X[0][0])
Bp, Bf, Bu, nB0 = bandana()
def tissu(S=512, k=3):
    """Bleu nuit, cachemires blancs, points : image dessinée par le code."""
    Z = S * k; im = Image.new('RGB', (Z, Z), (25, 29, 66)); d = ImageDraw.Draw(im); r = np.random.default_rng(12); bl = (206, 208, 220)
    def goutte(x, y, L, an_, s):
        t = np.linspace(0, 2 * np.pi, 60); 
        def f(q): rr = q * L; X = rr * .55 * np.sin(t) * np.sin(t / 2) ** 1.1 + rr * .30 * ((1 + np.cos(t)) / 2) ** 3 * s; Y = -rr * np.cos(t) * .8; return [(x + a * math.cos(an_) - b * math.sin(an_), y + a * math.sin(an_) + b * math.cos(an_)) for a, b in zip(X, Y)]
        w = max(2, int(L * .07)); d.line(f(1.) + f(1.)[:1], fill=bl, width=w); d.line(f(.72), fill=bl, width=max(1, w // 2)); d.polygon(f(.42), fill=bl); e = f(1.22)
        for q in e[::4]: d.ellipse([q[0] - w * .7, q[1] - w * .7, q[0] + w * .7, q[1] + w * .7], fill=bl)
    pts = []
    for _ in range(4000):
        q = r.uniform(.03, .97, 2)
        if all(np.hypot(*(q - o)) > .102 for o in pts): pts.append(q); goutte(q[0] * Z, q[1] * Z, r.uniform(.025, .035) * Z, r.uniform(0, 6.28), r.choice([-1, 1]))
    for _ in range(900):
        q = r.uniform(.01, .99, 2)
        if min(np.hypot(*(q - o)) for o in pts) > .052: x, y = q * Z; w = Z * .0022; d.ellipse([x - w, y - w, x + w, y + w], fill=bl)
    im = np.asarray(im.resize((S, S), Image.LANCZOS)).astype(float) / 255; ao = occl(Bp, Bf, [crane]); N = vnormals(Bp, Bf); m = raster(np.stack([Bu[:, 0], 1 - Bu[:, 1]], 1), Bf, ao[:, None][Bf], S); sh = .72 + .34 * np.clip(m[..., 0] / np.percentile(ao, 80), 0, 1.05); y, x = np.mgrid[0:S, 0:S]; sh = sh * (1 + .05 * np.sin(x * 2.1) * np.sin(y * 2.1) + r.normal(size=(S, S)) * .03); Image.fromarray(((im * sh[..., None]).clip(0, 1) * 255).round().astype(np.uint8)).save(OUT + '/C_bandana.webp', quality=88, method=6)
tissu(); print('bandana', len(Bp), len(Bf))

# ================================================================ casque audio, boucle de ceinture : couleurs de la palette (js/humains.js)
COUL = {k: i for i, k in enumerate(['cuir', 'cuir2', 'metal', 'perle', 'rouge', 'coque', 'verre', 'noir', 'or'])}; AP, AF, AW, AU = [], [], [], []
def met(P, F, W, col): o = sum(map(len, AP)); AP.append(P); AF.append(np.asarray(F) + o); AW.append(np.tile(W, (len(P), 1))); k = COUL[col]; AU.append(np.tile([(k % 4 + .5) / 4, 1 - (k // 4 + .5) / 4], (len(P), 1)))
def tour_(c, B, prof, col, n=30, plis=0):
    """Solide de révolution aplati : profil (rayon, hauteur le long de B[2])."""
    a = np.arange(n) / n * 2 * np.pi; P = np.concatenate([c + np.outer(np.cos(a) * r * (1 + plis * np.cos(a * n / 2)), B[0]) + np.outer(np.sin(a) * r * (1 + plis * np.cos(a * n / 2)), B[1]) + B[2] * h for r, h in prof]); met(P, dehors(P, gridF(n, len(prof)), c + B[2] * np.mean([h for _, h in prof])), tete1, col)
def barre(p, l, o, la, ep, col, W):
    """Lame : largeur la le long de l, épaisseur ep le long de o."""
    k = [(1, .4), (.8, 1), (-.8, 1), (-1, .4), (-1, -.4), (-.8, -1), (.8, -1), (1, -.4)]; P = np.stack([p + l * a * np.reshape(la, (-1, 1)) + o * b * np.reshape(ep, (-1, 1)) for a, b in k], 1).reshape(-1, 3); F = gridF(8, len(p)); n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = F[:, ::-1] if (n * (P[F].mean(1) - p[np.minimum(F.min(1) // 8, len(p) - 1)])).sum() < 0 else F; met(P, F, W, col)
tb = Multi([tree(Bp, Bf), tt]); cen = {}
for s in (1, -1):
    q = NU[OREIL]; q = q[q[:, 0] * s > 0]; c = q.mean(0); c = np.array([0, c[1] + .02, c[2] - .02]); xo = np.abs(q[:, 0]).max(); q = NU[CRv]; xs = np.abs(q[(np.hypot(q[:, 1] - c[1], q[:, 2] - c[2]) < .46) & (q[:, 0] * s > 0)][:, 0]).max(); c[0] = s * max(xs - .02, xo - .17); print('écouteur', np.round(c, 2), 'crâne', round(xs, 2), 'oreille', round(xo, 2))
    n = np.array([s, .06, .10 * 1]); n /= np.linalg.norm(n); up = np.array([0, 1, -.10]); up -= n * (up @ n); up /= np.linalg.norm(up); B = np.stack([np.cross(up, n) * .335, up * .43, n]); cen[s] = (c, B)
    tour_(c, B, [(.60, .0), (.86, -.02), (1.0, .05), (1.03, .12), (.99, .19), (.80, .22)], 'cuir', 40, .012)                       # coussinet
    tour_(c, B, [(.80, .20), (.96, .20), (.985, .25), (.96, .34), (.88, .41), (.70, .455), (.40, .475), (.02, .478)], 'cuir2', 36); tour_(c, B, [(.965, .225), (.995, .235), (.995, .255), (.965, .265)], 'coque', 36); tour_(c, B * np.array([[.17], [.13], [1]]), [(1, .47), (1, .483), (.7, .486), (.02, .486)], 'coque', 16)
CA = [cen[s][0] + cen[s][1][1] * .95 + cen[s][1][2] * .27 for s in (1, -1)]; hz = .16; pts = []
for f in np.linspace(0, 1, 41):      # arceau : ellipse qui passe juste au-dessus du bandana
    a_ = math.pi * f; pts.append((math.cos(a_), math.sin(a_)))
yh = max((rayon(tb, np.array([x, CT[1], hz]), np.array([0, 1., 0]), 3)[1] for x in (-.2, 0, .2))) + .075; y0 = CA[0][1]; xm = CA[0][0]; R_ = np.array([[xm * (abs(c) ** .78) * np.sign(c), y0 + (yh - y0) * s_ ** .80, CA[0][2] + (hz - CA[0][2]) * s_] for c, s_ in pts])
for i, q in enumerate(R_):
    d = q - CT * [1, 1, 0] - [0, 0, q[2]]; d /= np.linalg.norm(d); h = rayon(tb, np.array([0, CT[1], q[2]]), d, 3); R_[i] = q + d * max(0, (np.linalg.norm(h - [0, CT[1], q[2]]) if h is not None else 0) + .065 - np.linalg.norm(q - [0, CT[1], q[2]]))
for _ in range(4): R_[1:-1] = (R_[:-2] + R_[1:-1] * 2 + R_[2:]) / 4
tn = np.gradient(R_, axis=0); tn /= np.linalg.norm(tn, axis=1, keepdims=True); lz = np.tile([0, 0, 1.], (41, 1)); lz -= tn * (tn * lz).sum(1, keepdims=True); lz /= np.linalg.norm(lz, axis=1, keepdims=True); o_ = np.cross(tn, lz); f = np.abs(np.linspace(-1, 1, 41)); la = np.interp(f, [0, .6, .8, 1], [.165, .15, .10, .085]); barre(R_, lz, o_, la, np.interp(f, [0, .7, 1], [.062, .055, .034]), 'cuir', tete1); i_ = slice(9, 32); s_ = np.sign((o_[20] * (R_[20] - CT)).sum()); barre(R_[i_] - o_[i_] * s_ * .055, lz[i_], o_[i_], la[i_] * .82, np.full(23, .035), 'cuir2', tete1)
for i0_ in (slice(3, 8), slice(33, 38)): barre(R_[i0_] + o_[i0_] * s_ * .012, lz[i0_], o_[i0_], la[i0_] * 1.08, np.full(5, .034), 'cuir2', tete1)
for s in (1, -1):        # étriers : de l'arceau au milieu de l'écouteur
    c, B = cen[s]; e = R_[0 if s > 0 else -1]
    for k in (1, -1): p = np.array([e, c + B[1] * .93 + B[0] * .52 * k + B[2] * .30, c + B[1] * .55 + B[0] * .96 * k + B[2] * .30, c + B[1] * .08 + B[0] * 1.06 * k + B[2] * .29]); p = np.stack([np.interp(np.linspace(0, 3, 10), range(4), p[:, j]) for j in range(3)], 1); p[1:-1] = (p[:-2] + p[1:-1] + p[2:]) / 3; barre(p, np.tile(B[2], (10, 1)), np.cross(np.gradient(p, axis=0), B[2]) / np.linalg.norm(np.cross(np.gradient(p, axis=0), B[2]), axis=1, keepdims=True), np.full(10, .045), np.full(10, .022), 'coque' if 0 else 'cuir2', tete1)
def tube_(p, r, col, W, ferme=False, n=8):
    p = np.asarray(p); t = np.roll(p, -1, 0) - np.roll(p, 1, 0) if ferme else np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); o = p.mean(0) - ax0; o /= np.linalg.norm(o); u = np.cross(t, o); u /= np.linalg.norm(u, axis=1, keepdims=True); w = np.cross(t, u); a = np.arange(n) / n * 2 * np.pi; P = (p[:, None] + r * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * w[:, None])).reshape(-1, 3); m = len(p); F = gridF(n, m)
    if ferme: F = np.concatenate([F, np.array([t_ for i in range(n) for A_, B_, i2 in ((n * (m - 1), 0, (i + 1) % n),) for t_ in ((A_ + i, B_ + i, B_ + i2), (A_ + i, B_ + i2, A_ + i2))])])
    q = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = F[:, ::-1] if (q * (P[F].mean(1) - p[(F[:, 0] // n)])).sum() < 0 else F; met(P, F, W, col)
g_ = lambda x, p: np.sign(x) * np.abs(x) ** p; u = np.arange(28) / 28 * 2 * np.pi; ab, vb = A1_ + .10 * g_(np.cos(u), .45), .46 + .56 * g_(np.sin(u), .45); tube_(ceint(ab, vb, .150), .030, 'metal', Wce, True)
for v_ in (.30, .64): tube_(ceint(np.linspace(A1_ + .10, A1_ - .11, 8), np.full(8, v_), .150 + .02 * np.sin(np.linspace(0, 3.14, 8))), .019, 'metal', Wce)
AP, AF, AW, AU = np.concatenate(AP), np.concatenate(AF), np.concatenate(AW), np.concatenate(AU); print('casque et boucle', len(AP), len(AF))

# ================================================================ grosse barbe : coques de boucles de plus en plus clairsemées
PR = lin(VREF); bm = np.clip(barbe_m(VREF[:NV]) * st(YO + .02, YO - .12, V[:, 1]), 0, 1); lv0 = lev[:NV]; ok = (bm[btr].max(1) > .25) & (WB[btr][..., BI['head']].min(1) > .12) & (lv0[btr].max(1) < .75) & (V[btr][:, :, 2].min(1) > .25) & in_v[np.r_[np.arange(nq), np.arange(nq)]]
NC = 7; bt, btuv = btr[ok], btu[ok]; k_, inv_ = np.unique(np.stack([bt.reshape(-1), btuv.reshape(-1)], 1), axis=0, return_inverse=True); inv_ = inv_.reshape(-1, 3); nb0 = len(k_); src0 = k_[:, 0]; bsrc = np.tile(src0, NC); coq = np.repeat(np.arange(NC), nb0)
uvb = UV[k_[:, 1]]; uvb = np.stack([(uvb[:, 0] - VIS[0]) / VIS[2], ((1 - uvb[:, 1]) - VIS[1]) / VIS[2]], 1); lo_, hi_ = uvb.min(0), uvb.max(0); uvn = (uvb - lo_) / (hi_ - lo_); TUI = [0, 0, 0, 1, 1, 2, 3]; coin_ = np.array([[0, 0], [.5, 0], [0, .5], [.5, .5]]); BU = np.concatenate([np.clip(uvn, .008, .992) * .5 + coin_[TUI[c]] for c in range(NC)])
yr, zr, xr = VREF[:, 1], VREF[:, 2], np.abs(VREF[:, 0]); mou_ = st(8.12, 8.20, yr) * st(1.2, 1.35, zr) * st(.55, .42, xr); ep = .05 + .15 * st(8.55, 8.0, yr) + .17 * st(7.95, 7.60, yr) * st(.8, 1.35, zr) - .13 * st(7.62, 7.42, yr) * st(1.25, .8, zr); ep = (ep * (1 - mou_) + .085 * mou_) * np.clip(bm * 1.5, 0, 1) ** .7
NL = vnormals(V, btr); nbh = adj(btr, NV)
for _ in range(10): NL = nbh @ NL
for _ in range(5): ep = np.where(bm > 0, (nbh @ ep) * .6 + ep * .4, ep)
NL /= np.linalg.norm(NL, axis=1, keepdims=True) + 1e-9; dir_ = NL + np.array([0, -.25, .06]) * st(8.3, 7.7, yr)[:, None]; niv = np.array([.0, .35, .66, .76, .85, .93, 1.]); bou = np.random.default_rng(9).normal(size=NV); bou = nbh @ bou; bou /= bou.std()
def barbe_pos(P): q = P[bsrc] + dir_[bsrc] * (ep[bsrc] * (.10 + .90 * niv[coq]) * (1 + .09 * bou[bsrc] * niv[coq]) + .006)[:, None]; n = NL[bsrc]; return q, n
BIx = np.concatenate([inv_ + nb0 * c for c in range(NC)])
def boucles(S=512):
    h_ = S // 2; mb = raster(np.stack([uvn[:, 0], 1 - uvn[:, 1]], 1), inv_, bm[src0][:, None][inv_], h_)[..., 0]; cov = Image.new('L', (h_, h_)); dc = ImageDraw.Draw(cov); [dc.polygon([tuple(p * h_) for p in uvn[t]], fill=255) for t in inv_]; mb = mb * (np.asarray(cov) > 0); r = np.random.default_rng(3); ti = np.zeros((S, S, 4), np.uint8); K = 4
    for c, (dens, seuil) in enumerate(((3000, .22), (2700, .40), (1900, .52), (1150, .62))):
        im = Image.new('L', (h_ * K, h_ * K), 0); lu = Image.new('L', (h_ * K, h_ * K), 60); d, dl = ImageDraw.Draw(im), ImageDraw.Draw(lu)
        for _ in range(dens):     # petites boucles en spirale
            x, y = r.uniform(0, h_ * K, 2); ra = r.uniform(3.2, 6.5) * K / 2; a0 = r.uniform(0, 6.28); s = r.choice([-1, 1]); t = np.linspace(0, r.uniform(2.6, 5.6), 14); q = [(x + ra * (1 - .06 * k) * math.cos(a0 + s * k) + .5 * k * K / 2, y + ra * (1 - .06 * k) * math.sin(a0 + s * k) + 1.0 * k * K / 2) for k in t]; w = int(r.integers(4, 7)); d.line(q, fill=255, width=w); dl.line(q, fill=int(r.integers(35, 150)), width=max(2, w - 2))
        al = np.asarray(im.resize((h_, h_), Image.BOX)) / 255.; lu = np.asarray(lu.resize((h_, h_), Image.BOX)) / 255.; fond = 1.0 if c == 0 else 0.; a = np.maximum(al, fond * st(.30, .55, mb + r.normal(size=mb.shape) * .06)) * st(seuil - .18, seuil + .16, mb + (al - .5) * .16); y0, x0 = (c // 2) * h_, (c % 2) * h_; co = np.array([30, 25, 23]) * (.35 + 1.9 * lu[..., None] * (.6 + .4 * al[..., None])) * (.62 + .16 * c); ti[y0:y0 + h_, x0:x0 + h_, :3] = co.clip(3, 110); ti[y0:y0 + h_, x0:x0 + h_, 3] = (a.clip(0, 1) * 255)
    Image.fromarray(ti, 'RGBA').save(OUT + '/barbe_B.webp', quality=86, alpha_quality=88, method=6, exact=True)
boucles(); print('barbe', len(bsrc), len(BIx))

# ================================================================ écriture
blob = bytearray(); H = {'bodies': {}, 'parts': {}, 'masksB': {}}
def put(a):
    while len(blob) % 4: blob.append(0)
    o = len(blob); blob.extend(a.tobytes()); return [o, int(a.size), str(a.dtype)]
GYB = PARTS['S_baskets'].posf(Vc)[:, 1].min(); C = canon(J, {s: jpos(V, 'finger2-1.' + s) for s in 'LR'}, {s: jpos(V, 'finger5-1.' + s) for s in 'LR'}); H['bodies']['M4'] = {'joints': np.round((J - [0, GYB, 0]) * .1, 5).tolist(), 'canon': [np.round(C[x], 6).tolist() for x in BONES]}
def pose(e, P, N): e['pos']['M4'] = put(np.round((P - [0, GYB, 0]) * 1000).astype(np.int16)); e['nrm']['M4'] = put(np.round(N * 127).astype(np.int8))
def peaux(e, W): i4, w4 = top4(W); e['si'] = put(i4); e['sw'] = put(w4)
for name in ('S_baskets', 'S_cuir', 'yeux', 'sourcils', 'cils', 'dents'): BODY['_'] = NU if name[0] != 'S' else Vc; P, N = PARTS[name].pos('_'); del BODY['_']; e = H['parts'][name] = {'pos': {}, 'nrm': {}}; pose(e, P, N)
key = np.concatenate([TV.reshape(-1, 1), np.round(TU.reshape(-1, 2) * 16384).astype(int)], 1); uq, iv = np.unique(key, axis=0, return_inverse=True); iv = iv.reshape(-1, 3); sv = uq[:, 0]; vu = np.any(list(M.values()), 0); us = np.unique(iv[vu]); rm = -np.ones(len(uq), int); rm[us] = np.arange(len(us)); sv = sv[us]; print('corps', len(us), vu.sum())
e = H['parts']['corps_B'] = {'n': len(us), 'ue': 16384, 'uv': put(uq[us][:, 1:].astype(np.int16)), 'pos': {}, 'nrm': {}, 'tri': put(rm[iv[vu]].astype(np.uint16))}; peaux(e, WT[sv]); pose(e, PH[sv], NH[sv]); H['masksB']['debardeur_baskets'] = put(np.packbits(M['debardeur_baskets'][vu], bitorder='little'))
def emotions(e, base, src): D = np.stack([base(d)[src] for d in EMO.values()]) * .1; k = np.where(np.abs(D).max((0, 2)) > 2e-5)[0]; e['ev'] = put(k.astype(np.uint16)); e['ed'] = put(np.round(D[:, k] * 1e5).clip(-32767, 32767).astype(np.int16))
emotions(e, lin, sv)
def ecris(n, P, N, F, uv, W): e = H['parts'][n] = {'n': len(P), 'uv': put(np.round(np.clip(uv, 0, 1) * 4096).astype(np.int16)), 'pos': {}, 'nrm': {}, 'idx': put(np.asarray(F).astype(np.uint16))}; peaux(e, W); pose(e, P, N); return e
P, N = barbe_pos(NU); e = ecris('barbe_B', P, N, BIx, np.stack([BU[:, 0], 1 - BU[:, 1]], 1), WB[bsrc]); emotions(e, lambda d: d, bsrc); cq = lambda *k: put(np.concatenate([inv_ + nb0 * c for c in k]).astype(np.uint16)); e['lod'] = cq(1, 3, 5); e['lod2'] = cq(3)
Nb = vnormals(Bp, Bf); q = Nb[:nB0].reshape(-1, 89, 3); s = q[:, 0] + q[:, -1]; q[:, 0] = q[:, -1] = s / (np.linalg.norm(s, axis=1, keepdims=True) + 1e-9); q[0] = [0, 1, 0]; ecris('C_bandana', Bp, Nb, Bf, np.stack([Bu[:, 0], 1 - Bu[:, 1]], 1), np.tile(tete1, (len(Bp), 1))); ecris('A_baron', AP, vnormals(AP, AF), AF, AU, AW); P, N = pt.pos('M3'); ecris('M_debardeur', P, N, pt.idx, pt.uv, pt.W)
open(OUT + '/baron.bin', 'wb').write(bytes(blob)); json.dump(H, open(OUT + '/baron.json', 'w'), separators=(',', ':')); print('octets', len(blob))
