# Suite de build_filles.py : tresses collées et vanilles, bonnet côtelé, sacs, bijoux, téléphone.
def ecris(n, R, F, W, uv, **k):
    """Pièce entière : positions par corps, triangles, poids, coordonnées d'image."""
    b0 = list(R)[0]; e = H['parts'][n] = {'n': len(uv), 'uv': put(np.round(uv * 4096).astype(np.int16)), 'pos': {}, 'nrm': {}, 'idx': put(np.asarray(F).astype(np.uint16)), **k}; peaux(e, W); return e
def reper(p):
    """Repère glissant le long d'un chemin."""
    t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; u = np.cross(t[0], [0.31, .2, 1.]); u /= np.linalg.norm(u); U = []
    for q in t: u = u - q * (u @ q); u /= np.linalg.norm(u); U.append(u)
    U = np.array(U); return t, U, np.cross(t, U)
def reech(p, n): l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s = np.linspace(0, l[-1], n); return np.stack([np.interp(s, l, p[:, k]) for k in range(3)], 1)

# ================================================================ nattes : 14 tresses collées, puis des vanilles qui tombent jusqu'à la mâchoire
NS, NA = 18, 6; tete1 = np.zeros(len(BONES)); tete1[BI['head']] = 1
OREILg = OREIL[OREIL < 13380]
def oreille(V): q = V[OREILg]; return q[q[:, 0] > 0] if (q[:, 0] > 0).any() else q * [-1, 1, 1]
def tube(p, r, tour, plat=0., bout=.25):
    """Corde à deux brins : section qui tourne le long du chemin."""
    t, U, V_ = reper(p); n = len(p); s = np.linspace(0, 1, n)[:, None]; a = np.arange(NA + 1) / NA * 2 * np.pi; tw = s * tour * 2 * np.pi; rr = r * (1 + .34 * np.cos(2 * (a[None] - tw))) * np.where(s > .93, bout + (1 - s) / .07 * (1 - bout), 1); P = p[:, None] + U[:, None] * (np.cos(a) * rr)[..., None] + V_[:, None] * (np.sin(a) * rr)[..., None]
    return P.reshape(-1, 3), np.stack([np.tile(a / 2 / np.pi, n), (.52 + .5 * (tw - a[None]) / 2 / np.pi - .05).reshape(-1)], 1)
ng = np.random.default_rng(5); RAC = [(f, PSI_AR, .22) for f in RANGS] + [(math.radians(x), ps, of) for ps, xs, of in ((-42, np.linspace(-70, 70, 11), .22), (-66, np.linspace(-66, 66, 10), .15), (-90, np.linspace(-60, 60, 10), .09), (-112, np.linspace(-46, 46, 9), .05)) for x in xs]; ALEA = ng.normal(size=(len(RAC), 4))
def vanille(V, k, c, t, corps_t, ez, chin):
    ph, ps, of = RAC[k]; al = ALEA[k]; ph = ph * (1 if k < len(RANGS) else .94) + al[0] * .02 * (k >= len(RANGS)); (c, t) = bas_(V) if k < len(RANGS) else (c, t); d = dirs(ph, math.radians(ps + al[1] * 2 * (k >= len(RANGS)))); q = t.ray_cast(Vector(c + d * 3), Vector(-d), 3); p = np.array(q[0]) if q[0] is not None else c + d; n = np.array(q[1]) if q[0] is not None else d; cible_ = chin - .02 + al[2] * .10 - .10 * math.cos(ph * 1.2) * (ps < -60); co_ = st(math.radians(35), math.radians(70), abs(ph)); of = of * (1 - .55 * co_); v = n * (.8 - .45 * co_) + np.array([d[0] * .1, .10 if ps > -30 else 0, -.45]); v /= np.linalg.norm(v); P = [p - n * .03]; pas = .07
    for i in range(70):
        v = v * .80 + np.array([al[3] * .008, -.30, 0]); v /= np.linalg.norm(v); p = p + v * pas; p[0] *= .992 if i > 6 else 1; q = corps_t.find_nearest(Vector(p)); s = (p - np.array(q[0])) @ np.array(q[1]); m = min(.085 + of, .085 + i * .05)
        if s < m: p = p + np.array(q[1]) * (m - s) * .7
        if abs(p[0]) > .45: lim = ez - .06 - .05 * max(0, .85 - abs(p[0])); p[2] = min(p[2], p[2] + (lim - p[2]) * .5) if p[2] > lim and p[1] < c[1] + .45 else p[2]
        P.append(p)
        if p[1] < cible_: break
    P = np.array(P); 
    for _ in range(3): P[1:-1] = (P[:-2] + P[1:-1] * 2 + P[2:]) / 4
    return reech(P, NS + 1)
def nattes(V):
    c, t = tete_(V); hv = (WB[btr][..., [BI['head'], BI['neck'], BI['chest']]].sum(-1).min(1) > .5) & (V[btr].mean(1)[:, 1] > c[1] - 3); corps_t = tree(V, btr[hv]); ez = oreille(V)[:, 2].min(); q = V[TETEm]; chin = q[(q[:, 2] > .8) & (np.abs(q[:, 0]) < .2)][:, 1].min(); P, U = [], []
    for f in RANGS: p, n = rang(V, f, 40, .018); p = reech(p, NS + 1); p[0] -= n[0] * .05; a, b = tube(p, .046 * np.r_[.35, .7, np.ones(NS - 1)][:, None], 6, bout=1.); P.append(a); U.append(b)
    for k in range(len(RAC)): L = vanille(V, k, c, t, corps_t, ez, chin); a, b = tube(L, .078, 8.5); P.append(a); U.append(b)
    return np.concatenate(P), np.concatenate(U)
Rn = {b: nattes(BODY[b]) for b in FT_}; nb_ = len(RANGS) + len(RAC); f_ = np.array([t for s in range(NS) for i in range(NA) for o, h in ((s * (NA + 1), (s + 1) * (NA + 1)),) for t in ((o + i, h + i, h + i + 1), (o + i, h + i + 1, o + i + 1))]); Fn = np.concatenate([f_ + k * (NS + 1) * (NA + 1) for k in range(nb_)])
def oriente(P, F, pas):
    """Retourne les triangles si la pièce est à l'envers (bloc par bloc)."""
    F = F.copy(); n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); m = P[F].mean(1)
    for a in range(0, len(F), pas): s = slice(a, a + pas); c = P[np.unique(F[s])].mean(0); F[s] = F[s][:, ::-1] if (n[s] * (m[s] - c)).sum() < 0 else F[s]
    return F
v1 = Rn['F1'][0]; k0 = v1[f_]; ax_ = v1.reshape(nb_, NS + 1, NA + 1, 3)[0][:, :-1].mean(1); nn_ = np.cross(k0[:, 1] - k0[:, 0], k0[:, 2] - k0[:, 0]); mi = k0.mean(1) - ax_[np.repeat(np.arange(NS), NA * 2)]
if (nn_ * mi).sum() < 0: Fn = Fn[:, ::-1]
def norm_corde(P):   # couture lissée
    N = vnormals(P, Fn).reshape(nb_, NS + 1, NA + 1, 3); s = N[:, :, 0] + N[:, :, -1]; s /= np.linalg.norm(s, axis=-1, keepdims=True) + 1e-9; N[:, :, 0] = N[:, :, -1] = s; return N.reshape(-1, 3)
e = ecris('H_nattes', Rn, Fn, np.tile(tete1, (len(v1), 1)), np.clip(Rn['F1'][1], 0, 5.95 * 1.), brin=NS * NA * 2); [pose(e, b, Rn[b][0], norm_corde(Rn[b][0])) for b in FT_]; print('nattes', len(v1), len(Fn))

# ================================================================ bonnet de laine à revers
def bonnet():
    na = 72; az = np.arange(na) / na * 2 * np.pi; R = {}
    for b in FT_:
        V = BODY[b]; c, t = tete_(V); el0 = np.radians(-1 + 30 * np.clip(np.cos(az), 0, 1) ** 1.3 - 26 * np.clip(-np.cos(az), 0, 1)); rows = []
        def pt(el, of):
            d = np.stack([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)], 1); r = []
            for q in d: h = t.ray_cast(Vector(c + q * 3), Vector(-q), 3); r.append(3 - h[3] if h[0] is not None else np.nan)
            r = np.array(r); i = np.arange(na); ok = ~np.isnan(r); r = np.interp(i, i[ok], r[ok], period=na) if ok.any() else np.ones(na); 
            for _ in range(3): r = np.maximum(r, (np.roll(r, 1) + np.roll(r, -1)) / 2)
            return c + d * (r + of)[:, None]
        h_ = math.radians(33); co = np.abs(np.sin(az)) ** 4 * .07
        for u, of in ((.10, .02), (0, .05), (-.03, .13), (.06, .20), (.3, .235), (.6, .235), (.88, .225), (.98, .18), (.96, .12), (1.02, .125)): rows.append(pt(el0 + h_ * u, of + co * (u < .9)))
        for v in np.linspace(.10, 1, 12):
            el = (el0 + h_) * (1 - v) + (np.pi / 2 - .02) * v; rows.append(pt(el, (.135 + .16 * math.sin(v * 1.57))) + np.array([0, .05 * v ** 3, -.10 * v ** 2]))
        R[b] = np.concatenate(rows)
    nr = len(R['F1']) // na; F = gridF(na, nr); m = R['F1'][F]; n = np.cross(m[:, 1] - m[:, 0], m[:, 2] - m[:, 0]); c = tete_(BODY['F1'])[0]; s = (F // na >= 10).all(1)
    if (n * (m.mean(1) - c))[s].sum() < 0: F = F[:, ::-1]
    g = Vet('C_bonnet', FT_); g.add(R, F, np.tile(tete1, (len(R['F1']), 1)), 1, 0); C0 = tete_(BODY['F1'])[0]
    def dessin(sh, z, h, P, a, k, bd, N, S):
        q = P - C0; an = np.arctan2(q[..., 0], q[..., 2]); el = np.arctan2(q[..., 1], np.hypot(q[..., 0], q[..., 2])); nb = np.where(el > 1.15, 24, 48); c_ = np.cos(an * nb); mail = np.cos(el * 95 + np.cos(an * nb * 2) * 1.2); chine = gaussian_filter(np.random.default_rng(8).normal(size=(S, S)), .9); chine /= chine.std(); return sh * (.93 + .085 * c_ + .035 * mail * (c_ > 0)) + chine * .022, z, h + c_ * 1.5 + mail * .35 * (c_ > -.2)
    return g.fini(512, dessin, .05)
q = bonnet(); e = H['parts']['C_bonnet'] = {'n': len(q.src), 'uv': put(np.round(np.clip(q.uv, 0, 1) * 4096).astype(np.int16)), 'pos': {}, 'nrm': {}, 'idx': put(q.idx.astype(np.uint16))}; peaux(e, q.W); [pose(e, b, *q.pos(b)) for b in FT_]

# ================================================================ accessoires : couleurs prises dans une petite palette (js/humains.js, PALETTE)
COUL = {k: i for i, k in enumerate(['cuir', 'cuir2', 'metal', 'perle', 'rouge', 'coque', 'verre', 'noir', 'or'])}
class Acc:
    def __init__(s): s.P, s.F, s.W, s.U = [], [], [], []; s.n = 0
    def met(s, P, F, W, col): s.P.append(P); s.F.append(np.asarray(F) + s.n); s.W.append(W if W.ndim == 2 else np.tile(W, (len(P), 1))); k = COUL[col]; s.U.append(np.tile([(k % 4 + .5) / 4, 1 - (k // 4 + .5) / 4], (len(P), 1))); s.n += len(P)
    def boite(s, c, A, h, col, W, e=.30, nu=16, nv=9):
        """Boîte arrondie : centre, axes, demi-tailles."""
        g = lambda x, p: np.sign(x) * np.abs(x) ** p; u = np.arange(nu) / nu * 2 * np.pi; v = np.linspace(-np.pi / 2, np.pi / 2, nv); q = np.stack([np.outer(g(np.cos(v), e), g(np.cos(u), e)), np.outer(g(np.sin(v), e), np.ones(nu)), np.outer(g(np.cos(v), e), g(np.sin(u), e))], -1).reshape(-1, 3); P = np.asarray(c) + (q * h) @ np.asarray(A); s.met(P, oriente(P, gridF(nu, nv), 10 ** 6), W, col)
    def ruban(s, p, larg, ep, W, col, dirl):
        """Lanière : largeur le long de dirl, section rectangulaire."""
        n = len(p); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); l = dirl - t * (t @ dirl)[:, None] if dirl.ndim == 1 else dirl; l /= np.linalg.norm(l, axis=1, keepdims=True); o = np.cross(t, l); P = np.stack([p + l * a * larg / 2 + o * b * ep / 2 for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))], 1).reshape(-1, 3); F = gridF(4, n); F2 = F.copy(); m = P[F]; nn = np.cross(m[:, 1] - m[:, 0], m[:, 2] - m[:, 0]); mm = m.mean(1) - p[np.minimum(F.min(1) // 4, n - 1)]; F = F[:, ::-1] if (nn * mm).sum() < 0 else F; s.met(P, F, W, col)
    def ecrit(s, n, b): P, F, W, U = np.concatenate(s.P), np.concatenate(s.F), np.concatenate(s.W), np.concatenate(s.U); e = ecris(n, {b: P}, F, W, U); pose(e, b, P, vnormals(P, F)); print(n, len(P), len(F))
def os_(**k): w = np.zeros(len(BONES)); [w.__setitem__(BI[n], v) for n, v in k.items()]; return w
def tronc_(b, tenue):
    """Surface du buste habillé, sans les bras."""
    q = pickle.load(open(f'{CACHE}/f_{tenue}.pkl', 'rb')); src, W, raw = q[1], q[4], q[6]; aw = np.zeros(len(raw[0][b])); aw[src] = arm(W); f = raw[1][(aw[raw[1]] < .3).all(1)]; return Multi([tree(raw[0][b], f), tree(BODY[b], BODYTRI[(arm(WB)[BODYTRI] < .3).all(1)])])
def bandouliere(A, b, tenue, ep_, ha, larg):
    """Lanière tendue d'une épaule à la hanche opposée : contour du buste dans un plan incliné, puis corde tendue."""
    from scipy.spatial import ConvexHull
    t = tronc_(b, tenue); d = ep_ - ha; d /= np.linalg.norm(d); z = np.array([0, 0, 1.]); c = (ep_ + ha) / 2; c[2] = .2; Q = []
    for a in np.linspace(0, 2 * np.pi, 90, endpoint=False):
        r = d * math.cos(a) + z * math.sin(a); h = t.ray_cast(Vector(c + r * 5), Vector(-r), 5)
        if h[0] is not None: Q.append([(np.array(h[0]) - c) @ d, h[0][2] - c[2]])
    Q = np.array(Q); Q = Q[ConvexHull(Q).vertices]; l = np.concatenate([Q, Q[:1]]); m = Q.mean(0); l = l + (l - m) / np.linalg.norm(l - m, axis=1, keepdims=True) * .055; p = c + np.outer(l[:, 0], d) + np.outer(l[:, 1], z); p = reech(p, 64); vs = np.where((arm(WB) < .3) & (np.arange(len(WB)) < 13380))[0]; dd, ii = cKDTree(BODY[b][vs]).query(p, k=12); W = WB[vs][ii].mean(1); W /= W.sum(1, keepdims=True); A.ruban(p, larg, .035, np.repeat(W, 4, 0), 'cuir', np.cross(d, z)); k = p @ d; return p[k.argmin()], p
def lobe(V, s): q = oreille(V); l = q[q[:, 1] < q[:, 1].min() + .10]; c = l.mean(0); c[0] = l[:, 0].max() + .01; return c * [s, 1, 1]
I3 = np.eye(3)
def sac(A, c, h, incl, W, rabat='cuir2'):
    """Petit sac : corps, rabat, boucle, anneaux."""
    a = math.radians(incl); B = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); A.boite(c, B, h, 'cuir', W, .34); A.boite(c + B[2] * h[2] * .18 + [0, h[1] * .34, 0], B, h * [1.04, .70, 1.0], rabat, W, .34); A.boite(c + B[2] * h[2] * 1.2 + [0, -h[1] * .22, 0], B, np.array([.085, .06, .03]), 'metal', W, .3, 10, 7)
    for x in (-1, 1): A.boite(c + B[0] * h[0] * .82 * x + [0, h[1] * 1.10, 0], B, np.array([.05, .09, .03]), 'metal', W, .6, 8, 6)

# vendeuse : puces d'oreilles, petit sac noir à la hanche droite
b, A, V = 'F4', Acc(), BODY['F4']; J = J0[b]; y_ep = J[BI['uarmL']][1]
[A.boite(lobe(V, s), I3, np.array([.05, .05, .05]), 'perle', tete1, 1., 8, 7) for s in (1, -1)]
bas_, p = bandouliere(A, b, 'robe_polo', np.array([.95, y_ep + .5, .2]), np.array([-2.35, .75, .2]), .11); q = p[(p[:, 0] < -1.2) & (p[:, 2] > .6)]; q = q[np.abs(q[:, 1] - 1.15).argmin()]; h = tronc_(b, 'robe_polo').ray_cast(Vector((-3.4, .75, 4.0)), Vector(np.array([.55, 0, -.83])), 9); c = np.array(h[0]) + np.array([-.55, 0, .83]) * .24; sac(A, c, np.array([.50, .42, .20]), -33.5, os_(hips=.8, thighR=.2)); [A.ruban(reech(np.array([q_, c + [x, .45, 0]]), 5), .07, .03, np.tile(os_(hips=1), (20, 1)), 'cuir', np.array([.8, 0, .6])) for q_, x in ((q, .0),)]; A.ecrit('A_vendeuse', b)
# actrice : sac plus grand, pendentif, boucles d'oreilles qui pendent, téléphone dans la main gauche
b, A, V = 'F3', Acc(), BODY['F3']; J = J0[b]; y_ep = J[BI['uarmL']][1]
for s in (1, -1): l = lobe(V, s); A.boite(l, I3, np.array([.042, .042, .042]), 'perle', tete1, 1., 8, 7); A.boite(l + [s * .01, -.11, 0], I3, np.array([.010, .07, .010]), 'metal', tete1, 1., 5, 5); A.boite(l + [s * .015, -.22, 0], I3, np.array([.058, .062, .058]), 'noir', tete1, 1., 9, 8)
bas_, p = bandouliere(A, b, 'camo', np.array([1.0, y_ep + .5, .2]), np.array([-2.35, 1.45, .2]), .13); c = bas_ + np.array([-.20, -.60, .12]); h = tronc_(b, 'camo').ray_cast(Vector((-5, c[1], c[2])), Vector((1, 0, 0)), 6); c[0] = min(c[0], h[0][0] - .27) if h[0] is not None else c[0]; sac(A, c, np.array([.66, .58, .26]), -82, os_(hips=.85, thighR=.15))
t = tronc_(b, 'camo'); L = []
for u in np.linspace(-1, 1, 41): h = t.ray_cast(Vector((u * .42, 4.92 + .84 * abs(u) ** 1.15, 4)), Vector((0, 0, -1)), 6); L.append(np.array(h[0]) + [0, 0, .035])
L = np.array(L); L[1:-1] = (L[:-2] + L[1:-1] * 2 + L[2:]) / 4; wc = os_(chest=1); A.ruban(L, .028, .028, np.tile(wc, (len(L) * 4, 1)), 'metal', np.array([0, .3, 1.])); m = L[20]; A.boite(m + [0, -.14, .03], I3, np.array([.105, .15, .03]), 'metal', wc, .45, 12, 8); A.boite(m + [0, -.12, .055], I3, np.array([.075, .085, .02]), 'rouge', wc, .4, 12, 8)
hd = J[BI['handL']]; f2, f5 = jpos(V, 'finger2-1.L'), jpos(V, 'finger5-1.L'); a = (f2 + f5) / 2 - hd; a /= np.linalg.norm(a); l = f2 - f5; l -= a * (l @ a); l /= np.linalg.norm(l); n = np.cross(a, l); n *= np.sign(n @ np.array([-1, -.5, 0])); hw = os_(handL=1); B = np.stack([l, a, np.cross(l, a)]); c = (f2 + f5) / 2 + a * .42 + n * .24 + l * .12
A.boite(c, B, np.array([.74, .36, .045]), 'coque', hw, .22, 16, 8); A.boite(c + n * .03, B, np.array([.70, .33, .035]), 'verre', hw, .22, 16, 8); o = c - n * .05 + l * .50 + a * .13; A.boite(o, B, np.array([.18, .17, .02]), 'metal', hw, .3, 12, 7); [A.boite(o - n * .02 + l * x + a * y, B, np.array([.062, .062, .025]), 'noir', hw, .9, 10, 6) for x, y in ((.08, .07), (.08, -.07), (-.07, 0))]
A.ecrit('A_actrice', b)
